"""Bold, clickable thumbnails: one huge face with a big expression, one bright object, 2-4 giant Hindi words.

Used for every story dated 2026-12-17 or later, and for older ones that have a "thumbnail" block
(16:9 for episodes, 9:16 for Shorts). Anything left out of the block is filled in automatically:

  "thumbnail": {
    "lines": ["घंटी", "जम गई?!"],                     # 1-3 short lines (default: thumbnail_text)
    "hero": "laddu", "expr": "shock",                 # shock | happy | sad | curious
    "friend": "golu", "friend_expr": "shock",         # optional second, smaller face
    "prop": "<path .../>",                            # SVG shapes in scene coordinates (default: scene's mid layer)
    "colors": ["#3FC6FF", "#1466D8"],                 # background: light centre, darker edge
    "badge": "?"                                      # optional big ? or !
  }

    python -m kidsvideo.thumbs minis/2026-12-16-1     # draw thumbnail.jpg for one story and look at it
"""
import hashlib
import json
import math
import re
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageEnhance, ImageFilter

from . import ROOT, rig, svgtools

NS = 'xmlns="http://www.w3.org/2000/svg"'
CAST3D_FROM = "2026-12-18"  # from this day the thumbnails show the 3D characters, like the videos
STYLE_FROM = "2026-12-17"  # older videos keep their thumbnail unless they have a "thumbnail" block
VERSION = 1  # raise to redraw and re-send every designed thumbnail
YELLOW, WHITE, INK = (255, 222, 38), (255, 255, 255), (38, 12, 66)


def designed(story) -> bool:
    return bool(story.get("thumbnail")) or story.get("date", "") >= STYLE_FROM


def _split(text):
    """The hook on two lines of about the same length (one word stays on one line)."""
    w = re.sub(r"[^\w\s\u0900-\u097F?!.,'-]", "", text).split()
    if len(w) < 2:
        return [" ".join(w) or "?!"]
    k = min(range(1, len(w)), key=lambda i: abs(len(" ".join(w[:i])) - len(" ".join(w[i:]))))
    return [" ".join(w[:k]), " ".join(w[k:])]


def problems(story) -> list[str]:
    """What is wrong with the "thumbnail" block (for kidsvideo.check)."""
    if story.get("date", "") < STYLE_FROM:
        return []
    t = story.get("thumbnail")
    if not isinstance(t, dict) or not t:
        return ["thumbnail: add the \"thumbnail\" block (lines, hero, expr, prop, colors) - see STORY_SPEC.md"]
    errs = []
    known = {p.stem for p in (ROOT / "characters").glob("*.json")} | set(story.get("new_characters") or {})
    for k in ("hero", "friend"):
        if t.get(k) and t[k] not in known:
            errs.append(f"thumbnail: unknown {k} '{t[k]}'")
    if not t.get("hero"):
        errs.append("thumbnail: choose the hero (the one huge face)")
    for k in ("expr", "friend_expr"):
        if t.get(k) and t[k] not in ("shock", "happy", "sad", "curious"):
            errs.append(f"thumbnail: {k} must be shock, happy, sad or curious")
    lines = t.get("lines") or []
    if not 1 <= len(lines) <= 3 or len(" ".join(lines).split()) > 5 or any(len(x) > 16 for x in lines):
        errs.append("thumbnail: lines must be 1-3 short lines (max 5 words in all, 16 characters a line)")
    if any(not re.search(r"[\u0900-\u097F0-9]", x) for x in lines):
        errs.append("thumbnail: write the lines in Hindi (Devanagari)")
    cols = t.get("colors")
    if cols and (len(cols) != 2 or any(not re.fullmatch(r"#[0-9A-Fa-f]{6}", c) for c in cols)):
        errs.append("thumbnail: colors must be two hex colours, like [\"#FFE25A\", \"#F0552B\"]")
    try:
        if t.get("prop3d") and not (ROOT / "assets" / "props3d" / f"{t['prop3d']}.webp").exists():
            errs.append(f"thumbnail: unknown prop3d '{t['prop3d']}'")
        if not t.get("prop3d") and not _prop(t.get("prop"), 400, 400):
            errs.append("thumbnail: prop must be one bright object drawn in SVG shapes (not a whole scene)")
    except Exception as e:
        errs.append(f"thumbnail: prop does not render: {e}")
    return errs


def _rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


# ---------------------------------------------------------------- pieces
def _background(W, H, colors, centre):
    """Bright two-colour sunburst with a glow behind the face."""
    c0, c1 = np.array(_rgb(colors[0]), np.float32), np.array(_rgb(colors[1]), np.float32)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    dx, dy = xx - centre[0], yy - centre[1]
    d = np.clip(np.hypot(dx, dy) / (0.75 * max(W, H)), 0, 1)[..., None]
    base = c0 * (1 - d) + c1 * d
    img = Image.fromarray(base.astype(np.uint8), "RGB")
    rays = ((np.floor((np.arctan2(dy, dx) + math.pi) / (2 * math.pi) * 28) % 2) * np.clip(1.15 - d[..., 0], 0, 1) * 80)
    ray = Image.fromarray(rays.astype(np.uint8), "L").filter(ImageFilter.GaussianBlur(1.5))
    img.paste((255, 255, 255), (0, 0), ray)
    glow = np.clip(1 - np.hypot(dx, dy) / (0.42 * max(W, H)), 0, 1) ** 1.5 * 170
    img.paste((255, 255, 235), (0, 0), Image.fromarray(glow.astype(np.uint8), "L"))
    return img.convert("RGBA")


def _sticker(im, px, colour=(255, 255, 255)):
    """Thick white cut-out edge plus a soft shadow, so the figure pops at phone size."""
    pad = px * 4
    cv = Image.new("RGBA", (im.width + 2 * pad, im.height + 2 * pad), (0, 0, 0, 0))
    cv.alpha_composite(im, (pad, pad))
    a = cv.getchannel("A").point(lambda v: 255 if v > 90 else 0)
    big = a.filter(ImageFilter.GaussianBlur(px * 0.62)).point(lambda v: min(255, max(0, (v - 14) * 12)))
    out = Image.new("RGBA", cv.size, (0, 0, 0, 0))
    sh = ImageChops.offset(big, px // 2, px).filter(ImageFilter.GaussianBlur(px)).point(lambda v: int(v * 0.5))
    out.paste(Image.new("RGBA", cv.size, (20, 8, 45, 255)), (0, 0), sh)
    edge = Image.new("RGBA", cv.size, colour + (255,))
    edge.putalpha(big)
    out.alpha_composite(edge)
    out.alpha_composite(cv)
    return out


def _about(svg, cx, cy, s, flip=False):
    return f'<g transform="translate({cx} {cy}) scale({s} {-s if flip else s}) translate({-cx} {-cy})">{svg}</g>'


def _centre(parts, name):
    """Middle of a drawn part, in the character's own coordinates."""
    vb = parts["_vb"]
    b = svgtools.render(parts[name], vb[0], vb[1], vb[0], vb[1]).getchannel("A").point(
        lambda v: 255 if v > 60 else 0).getbbox()
    return ((b[0] + b[2]) / 2, (b[1] + b[3]) / 2) if b else (vb[0] / 2, vb[1] * 0.4)


def _face(cid, expr, height, facing, extra=None):
    """The character with an exaggerated thumbnail expression."""
    ch = rig.load_character(cid, extra)
    vb_w, vb_h = ch["viewbox"]
    parts = dict(ch["parts"], _vb=(vb_w, vb_h))
    ex, ey = _centre(parts, "eyes_open")
    eye_s, mouth, mouth_s, flip = {"shock": (1.26, "mouth_open", 1.25, False),
                                   "curious": (1.16, "mouth_open", 1.0, False),
                                   "sad": (1.12, "mouth_closed", 1.15, cid not in ("mirchi", "golu")),
                                   }.get(expr, (1.1, "mouth_open", 1.2, False))
    if cid in ("chintu", "dadaji"):  # keep the eyes inside the glasses
        eye_s = min(eye_s, 1.16)
    if cid == "mirchi":
        mouth_s = 1.0
    mx, my = _centre(parts, mouth)
    k = height / vb_h
    W, H = round(vb_w * k), round(vb_h * k)
    r = lambda svg: svgtools.render(svg, W, H, vb_w, vb_h)
    im = rig.shade3d(r(parts["body"]))
    im.alpha_composite(rig.shade3d(r(parts["head"])))
    im.alpha_composite(r(_about(parts["eyes_open"], ex, ey, eye_s)))
    if expr == "shock" and cid not in ("mirchi", "golu"):  # a round "Oh!" mouth
        o = (f'<ellipse cx="{mx}" cy="{my}" rx="29" ry="34" fill="#6E1420" stroke="#3E0A12" stroke-width="4"/>'
             f'<ellipse cx="{mx}" cy="{my + 19}" rx="18" ry="11" fill="#F27B80"/>')
        im.alpha_composite(r(_about(o, mx, my - 4, 0.72 if cid == "dadaji" else 0.95)))
    else:
        im.alpha_composite(r(_about(parts[mouth], mx, my, mouth_s, flip)))
    a = im.getchannel("A")
    im = ImageEnhance.Contrast(ImageEnhance.Color(im.convert("RGB")).enhance(1.25)).enhance(1.05).convert("RGBA")
    im.putalpha(a)
    im = im.crop(im.getbbox())
    return im.transpose(Image.FLIP_LEFT_RIGHT) if facing == "left" else im


def _face3d(cid, expr, height, facing, extra=None):
    """The 3D character, zoomed in on the face: same size and place as the drawn one. None if there is no picture."""
    from . import render3d
    base = next((c for c in ("laddu", "chintu", "pinky", "dadaji") if cid.startswith(c)), cid)
    info = (extra or {}).get(cid)
    try:
        im = render3d.cutout(cid if info else base, expr, info) or (render3d.cutout(base, expr) if info else None)
    except Exception as e:
        print(f"  3D thumbnail face: {str(e)[:120]}")
        im = None
    if im is None:
        return None
    k = height * (1.34 if base in ("laddu", "chintu", "pinky", "dadaji") else 1.18) / im.height
    im = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)
    im = im.crop((0, 0, im.width, min(im.height, height)))
    return im.transpose(Image.FLIP_LEFT_RIGHT) if facing == "left" else im


def _prop3d(pid, box_w, box_h):
    f = ROOT / "assets" / "props3d" / f"{pid}.webp"
    if not f.exists():
        return None
    im = Image.open(f).convert("RGBA")
    k = min(box_w / im.width, box_h / im.height)
    return im.resize((int(im.width * k), int(im.height * k)), Image.LANCZOS)


def _prop(svg, box_w, box_h):
    """Draw the object big: render, trim, scale to fit."""
    if not svg:
        return None
    if "<svg" not in svg:
        svg = f'<svg {NS} viewBox="0 0 1920 1080">{svg}</svg>'
    im = svgtools.render(svg, 3840, 2160, 1920, 1080)
    b = im.getchannel("A").point(lambda v: 255 if v > 70 else 0).getbbox()
    if not b or (b[2] - b[0]) > 3840 * 0.5:  # nothing there, or a whole landscape
        return None
    im = im.crop(b)
    k = min(box_w / im.width, box_h / im.height)
    im = im.resize((max(1, int(im.width * k)), max(1, int(im.height * k))), Image.LANCZOS)
    a = im.getchannel("A")
    im = ImageEnhance.Color(im.convert("RGB")).enhance(1.2).convert("RGBA")
    im.putalpha(a)
    return im


def _words(lines, box_w, box_h, tilt, align="center"):
    """Giant stacked words, yellow and white in turn, with a dark edge and an outer white edge."""
    from .render import font
    size = 400
    while size > 40:
        f = font(size, "ExtraBold")
        sw = size // 11
        boxes = [f.getbbox(l, stroke_width=sw) for l in lines]
        tw = max(b[2] - b[0] for b in boxes)
        pitch = size * 1.25
        th = pitch * (len(lines) - 1) + boxes[-1][3] - boxes[0][1]
        if tw <= box_w and th <= box_h:
            break
        size -= 4
    pad = 60
    ink = Image.new("RGBA", (int(tw) + 2 * pad, int(th) + 2 * pad), (0, 0, 0, 0))
    d = ImageDraw.Draw(ink)
    pos = []
    for i, b in enumerate(boxes):
        x = pad + (0 if align == "left" else (tw - (b[2] - b[0])) / 2)
        pos.append((x - b[0], pad - boxes[0][1] + i * pitch))
    for (x, yy), l in zip(pos, lines):
        d.text((x, yy), l, font=f, fill=INK, stroke_width=sw, stroke_fill=INK)
    for i, ((x, yy), l) in enumerate(zip(pos, lines)):
        d.text((x, yy), l, font=f, fill=WHITE if i % 2 else YELLOW)
    out = _sticker(ink, max(4, size // 24))
    return out.rotate(tilt, resample=Image.BICUBIC, expand=True) if tilt else out


def _place(img, im, cx, cy):
    """Paste centred at (cx, cy); parts outside the picture are cut off."""
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    lay.paste(im, (int(cx - im.width / 2), int(cy - im.height / 2)))
    img.alpha_composite(lay)


# ---------------------------------------------------------------- the thumbnail
def make(story, out, vertical=None):
    spec = story.get("thumbnail") or {}
    if vertical is None:
        vertical = story.get("format") in ("mini", "short")
    W, H = (1080, 1920) if vertical else (1280, 720)
    scenes = story["scenes"]
    sc = scenes[min(story.get("thumbnail_scene", 0), len(scenes) - 1)]
    cast = [c["id"] for c in sorted(sc.get("characters", []), key=lambda c: -c.get("height", 400))]
    hero = spec.get("hero") or (cast[0] if cast else "laddu")
    lines = spec.get("lines") or _split(story.get("thumbnail_text") or story["title"])
    extra = story.get("new_characters") or {}
    colors = spec.get("colors") or [["#FFD84A", "#FF6A2B"], ["#5BD6FF", "#1B62DA"], ["#8BEB6B", "#119A6A"],
                                    ["#FF9AC8", "#8A35D6"]][int(hashlib.sha1(story["title"].encode()).hexdigest(), 16) % 4]
    prop_svg = spec.get("prop") or (sc.get("layers") or {}).get("mid")
    if vertical:
        hx, hh, hb = spec.get("hero_x", 0.385), spec.get("hero_height", 1300), spec.get("hero_bottom", 2120)           # hero: centre x, height, feet below the picture
        text_box, text_at = (930, 520), (540, 400)
        prop_box, prop_at = (560, 560), (788, 1590)
        fx, fh, fb, px, badge_at = 0.83, 820, 1560, 13, (920, 880)
    else:
        hx, hh, hb = 0.745, 900, 945
        text_box, text_at = (640, 330), (352, 190)
        prop_box, prop_at = (390, 330), (250, 530)
        fx, fh, fb, px, badge_at = 0.455, 300, 712, 8, (1190, 120)
    new3d = story.get("date", "") >= CAST3D_FROM
    draw = lambda *a: (_face3d(*a) if new3d else None) or _face(*a)
    img = _background(W, H, colors, (W * hx, H * (0.58 if vertical else 0.5)))
    if spec.get("friend"):
        fh = spec.get("friend_height", fh)
        fr = _sticker(draw(spec["friend"], spec.get("friend_expr", "happy"), fh, "left" if vertical else "right", extra), px)
        _place(img, fr, W * spec.get("friend_x", fx), spec.get("friend_bottom", fb) - fh / 2)
    face = _sticker(draw(hero, spec.get("expr", "shock"), hh, "right" if vertical else "left", extra), px)
    _place(img, face, W * hx, hb - hh / 2)
    pr = (_prop3d(spec["prop3d"], *prop_box) if spec.get("prop3d") else None) or _prop(prop_svg, *prop_box)
    if pr:
        _place(img, _sticker(pr, px), *prop_at)
    if spec.get("badge"):
        b = _words([spec["badge"]], 260 if vertical else 170, 300 if vertical else 200, -12)
        _place(img, b, *badge_at)
    _place(img, _words(lines, *text_box, 3), *text_at)
    img.convert("RGB").save(out, quality=92)
    return out


# ---------------------------------------------------------------- YouTube
def _fingerprint(story):
    return hashlib.sha1(f'{VERSION}{json.dumps(story.get("thumbnail") or story.get("thumbnail_text"), sort_keys=True)}'.encode()).hexdigest()[:12]


def sync(limit=8):
    """Put the designed thumbnail on every already uploaded video that uses this style (see designed) and whose thumbnail on YouTube is missing or out of date. Returns the changed upload.json files."""
    from googleapiclient.errors import HttpError
    from googleapiclient.http import MediaFileUpload
    from .upload import _client
    changed, yt = [], None
    for f in sorted([*(ROOT / "minis").glob("*/story.json"), *(ROOT / "episodes").glob("*/story.json")], reverse=True):
        up = f.parent / "upload.json"
        story = json.loads(f.read_text())
        if not designed(story) or not up.exists() or len(changed) >= limit:
            continue
        info = json.loads(up.read_text())
        fp = _fingerprint(story)
        if info.get("thumbnail_set") == fp or not info.get("video_id"):
            continue
        out = make(story, f.parent / "thumbnail.jpg")
        yt = yt or _client()
        targets = [(info["video_id"], out)]
        if (info.get("short") or {}).get("video_id") and story.get("date", "") >= STYLE_FROM:
            targets.append((info["short"]["video_id"],  # the long episode's own Short: same design, upright
                            make(story, f.parent / "thumbnail_short.jpg", vertical=True)))
        ok = True
        for vid, pic in targets:
            try:
                yt.thumbnails().set(videoId=vid, media_body=MediaFileUpload(str(pic), mimetype="image/jpeg")).execute()
                print(f"  thumbnail set: https://youtu.be/{vid}")
            except HttpError as e:
                ok = False
                print(f"::warning title=Thumbnail {f.parent.name}::https://youtu.be/{vid} not set "
                      f"({e.resp.status}): {str(e)[:250]}")
        if not ok:  # try again on the next run
            continue
        info["thumbnail_set"] = fp
        up.write_text(json.dumps(info, indent=2))
        changed += [up] + [p for _, p in targets]
    return changed


if __name__ == "__main__":
    ep = Path(sys.argv[1])
    print(make(json.loads((ep / "story.json").read_text()), ep / "thumbnail.jpg"))
