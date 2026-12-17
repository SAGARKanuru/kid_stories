"""Connects the story to the 3D studio (studio3d.py): prepares each scene, starts Blender, adds cards and captions.

Blender's "bpy" package needs its own Python version, so it runs as a separate program. BLENDER_PYTHON points to it;
without it (or if anything fails) render.py falls back to the 2D characters.
"""
import bisect
import json
import math
import os
import shutil
import subprocess
import sys
import time
from functools import lru_cache
from pathlib import Path

import numpy as np
from PIL import Image, ImageChops, ImageEnhance, ImageFilter

from . import emotions, sound

STARTED = time.time()  # GitHub stops a run after 300 minutes: see minutes_left rules in render_scene
STUDIO = Path(__file__).with_name("studio3d.py")
MOVING = {"walk": 0.80, "run": 1.6}  # body heights per second


@lru_cache(maxsize=1)
def python() -> str | None:
    """The Python that can import Blender, or None."""
    for p in (os.environ.get("BLENDER_PYTHON"), sys.executable):
        if p and subprocess.run([p, "-c", "import bpy"], capture_output=True).returncode == 0:
            return p
    return None


def _when(at, lines, default=0.0):
    if isinstance(at, str) and at.startswith("line:") and lines:
        return max(0.0, lines[min(int(at.split(":")[1]), len(lines) - 1)]["_start"] - .1)
    return float(at if at is not None and not isinstance(at, str) else default)


def moves(pl, lines, dur):
    """[{t0, t1, x, to, do, after}]: first "action", then every step in "acts"."""
    h, x, out = float(pl.get("height", 420)), float(pl["x"]), []

    def add(t0, do, to, after):
        nonlocal x
        if to is not None and abs(to - x) > 12:
            do = do if do in MOVING else "walk"
            t1 = t0 + abs(to - x) / (MOVING[do] * h)
            out.append(dict(t0=t0, t1=t1, x=x, to=float(to), do=do, after=after))
            x = float(to)
        else:
            out.append(dict(t0=t0, t1=t0, x=x, to=None, do="idle" if do in MOVING else do))
    act = pl.get("action", "idle")
    if pl.get("to_x") is not None:
        out.append(dict(t0=0, t1=0, x=x, to=None, do="idle"))
        add(float(pl.get("start", .3)), act, pl["to_x"], pl.get("then", "idle"))
    else:
        add(0.0, act, None, "idle")
    for a in sorted(pl.get("acts") or [], key=lambda a: _when(a.get("at"), lines)):
        add(max(_when(a.get("at"), lines), out[-1]["t1"]), a.get("do", "idle"), a.get("to_x"), a.get("then", "idle"))
    return out


# ---------------------------------------------------------------- drawn props -> polygons
def svg_shapes(svg: str):
    """Filled shapes of a small drawn prop as polygons in metres; None when empty or a whole landscape."""
    import io
    from svgelements import SVG, Path as SPath, Shape
    out, box = [], [1e9, 1e9, -1e9, -1e9]
    shapes = []
    for el in SVG.parse(io.StringIO(svg), reify=True).elements():
        if not isinstance(el, Shape) or "clipPath" in str(el.values.get("tag", "")):
            continue
        fill, stroke = el.fill, el.stroke
        has_fill = fill is not None and fill.value is not None and fill.alpha > 90
        has_line = stroke is not None and stroke.value is not None and stroke.alpha > 90
        if float(el.values.get("opacity", 1) or 1) < .5 or not (has_fill or has_line):
            continue
        polys = []
        for sub in SPath(el).as_subpaths():
            sub = SPath(sub)
            L = sub.length(error=1e-2) if len(sub) > 1 else 0
            if L < 3:
                continue
            pts = []
            for seg in sub:
                k = 1 if seg.__class__.__name__ in ("Line", "Close", "Move") else 12
                if seg.end is None:
                    continue
                pts += [(float(q.x), float(q.y)) for q in (seg.point(j / k) for j in range(1, k + 1))]
            clean = [p for i, p in enumerate(pts) if i == 0 or math.dist(p, pts[i - 1]) > .5]
            if len(clean) > 2 and math.dist(clean[0], clean[-1]) < .5:
                clean.pop()
            if len(clean) >= (3 if has_fill else 2):
                polys.append(clean)
        if not polys:
            continue
        if not has_fill:  # a line: give it thickness
            w = max(4.0, float(el.stroke_width or 4)) / 2
            fat = []
            for p in polys:
                a = np.array(p)
                d = np.gradient(a, axis=0)
                nrm = np.stack([-d[:, 1], d[:, 0]], 1) / (np.linalg.norm(d, axis=1)[:, None] + 1e-9) * w
                fat.append([tuple(q) for q in np.vstack([a + nrm, (a - nrm)[::-1]])])
            polys = fat
        for p in polys:
            for x, y in p:
                box = [min(box[0], x), min(box[1], y), max(box[2], x), max(box[3], y)]
        c = fill if has_fill else stroke
        shapes.append((polys, "#%02X%02X%02X" % (c.red, c.green, c.blue), has_fill))
    if not shapes or box[2] - box[0] > 1100:
        return None
    m = lambda p: [((x - 960) / 300, (box[3] - y) / 300) for x, y in p]
    for i, (polys, col, full) in enumerate(shapes):
        a = np.array([q for p in polys for q in p])
        out.append(dict(polys=[m(p) for p in polys], color=col, fill=full, depth=.02 + .028 * i,
                        size=float(min(np.ptp(a[:, 0]), np.ptp(a[:, 1])) / 300)))
    return dict(shapes=out, x=[(box[0] - 960) / 300, (box[2] - 960) / 300], top=(box[3] - box[1]) / 300)


# ---------------------------------------------------------------- one scene
def mouth_curves(lines, dur, fps):
    """How wide each mouth opens in every frame, from the real loudness of the voice."""
    n, out = int(round(dur * fps)) + 2, {}
    for ln in lines:
        if not ln.get("speaker"):
            continue
        env = np.clip((sound.envelope(ln["_audio"], fps) - .12) / .75, 0, 1) ** .8
        arr = out.setdefault(ln["speaker"], np.zeros(n))
        f0 = int(ln["_start"] * fps)
        m = min(len(env), n - f0)
        if m > 0:
            arr[f0:f0 + m] = env[:m]
    return {k: [round(float(v), 3) for v in a] for k, a in out.items()}


def render_scene(seg, characters, cfg3, vertical, dur, work: Path, name: str, camera, seed, frames=None):
    q = cfg3["shorts" if vertical else "long"]
    w, h, fps = q["width"], q["height"], q["fps"]
    gone = (time.time() - STARTED) / 60
    if gone > 225:
        raise RuntimeError("no time left for 3D in this run")
    if gone > 130:  # running late: half the pictures per second, twice as fast
        fps = min(fps, 12)
    sc, lines = seg["scene"], seg["lines"] if seg["kind"] == "scene" else []
    chars = []
    for pl in sc.get("characters", []):
        pl = dict(pl)
        pl["_moves"], pl["_faces"] = moves(pl, lines, dur), seg["faces"].get(pl["id"], [(0.0, "neutral")])
        chars.append(pl)
    out = work / f"3d_{name}"
    shutil.rmtree(out, ignore_errors=True)
    out.mkdir(parents=True)
    n = int(round(dur * fps)) + 2
    talk = {c: np.interp(np.arange(n) / fps, np.arange(len(a)) / seg["_fps"], a).tolist() for c, a in seg["talk"].items()}
    mid = (sc.get("layers") or {}).get("mid")
    try:
        svg = svg_shapes(mid) if mid and not sc.get("props") else None
    except Exception as e:
        print(f"  3D: drawn prop left out ({str(e)[:100]})")
        svg = None
    place = sc.get("background", "")
    job = dict(w=w, h=h, fps=fps, dur=dur, out=str(out), samples=q["samples"], seed=seed,
               set_seed=sum(map(ord, place)) % 997, camera=camera, card=bool(seg.get("popups")), svg=svg, talk=talk,
               mouth=mouth_curves(lines, dur, fps), frames=frames,
               cast={c: {k: v for k, v in characters[c].items() if k in ("species", "base", "wear")} for c in characters},
               scene=dict(background=place, time_of_day=sc.get("time_of_day", "day"), characters=chars, props=sc.get("props") or []))
    jf = work / f"3d_{name}.json"
    jf.write_text(json.dumps(job))
    r = subprocess.run([python(), str(STUDIO), str(jf)], capture_output=True, text=True)
    for ln in r.stdout.splitlines():
        if ln.startswith("3D"):
            print(f"  {name}: {ln}", flush=True)
    if r.returncode or not (out / "places.json").exists():
        raise RuntimeError(f"3D scene {name} failed: {(r.stderr or r.stdout)[-600:]}")
    return out, fps


class Finisher:
    """Learning cards, sparkles and captions on top of the 3D pictures."""

    def __init__(self, seg, folder, src_fps, W, H, vertical, captions, overlay, seed, camera="still", dur=5.0):
        from . import render
        self.R, self.dir, self.src_fps, self.W, self.H, self.vertical = render, folder, src_fps, W, H, vertical
        meta = json.loads((folder / "places.json").read_text())
        self.places, self.anchor = meta["places"], meta["anchor"]
        self.plate = Image.open(folder / "plate.png").convert("RGB")
        self.names = sorted(self.places)
        self.times = [int(n) / src_fps for n in self.names]
        self.camera, self.dur = camera, dur
        self.night = seg["scene"].get("time_of_day") in ("night", "indoor", "sunset")
        self.captions, self.overlay = captions, overlay
        self.cards = []
        for p in seg.get("popups", []):
            c = render.learn_card(p, 2116 if vertical else W)
            room = H * (.142 if vertical else .30)
            if vertical and c.height > room:
                k = max(.55, room / c.height)
                c = c.resize((int(c.width * k), int(c.height * k)), Image.LANCZOS)
            self.cards.append((p["_t0"], p["_t1"], c))
        kind = seg["scene"].get("particles", "none")
        self.particles = render.Particles(kind if kind in ("confetti", "petals", "snow", "rain", "bubbles", "sparkles", "fireflies", "leaves") else "none", W, H, seed)
        self._caps, self._last = {}, (None, None)

    def _picture(self, name):
        """The painted set with the freshly drawn part of this moment (soft edges hide the seam)."""
        im = self.plate.copy()
        at = self.places[name]
        if at:
            part = Image.open(self.dir / f"{name}.jpg").convert("RGB")
            e = max(4, im.width // 60)
            m = np.ones((part.height, part.width), np.float32)
            ramp = np.linspace(0, 1, e)
            if at[0] > 0: m[:, :e] *= ramp[None, :]
            if at[0] + part.width < im.width: m[:, -e:] *= ramp[None, ::-1]
            if at[1] > 0: m[:e] *= ramp[:, None]
            if at[1] + part.height < im.height: m[-e:] *= ramp[::-1, None]
            im.paste(part, at, Image.fromarray((m * 255).astype(np.uint8), "L"))
        im = ImageEnhance.Brightness(ImageEnhance.Color(im).enhance(1.22)).enhance(1.08)  # cheerful colours on small screens
        # film glow: bright lamps, sky and shiny spots bleed a little light
        small = im.resize((im.width // 6, im.height // 6), Image.BILINEAR).point(lambda v: max(0, v - 150) * 255 // 105)
        glow = small.filter(ImageFilter.GaussianBlur(im.width / 130)).resize(im.size, Image.BICUBIC)
        return ImageChops.screen(im, ImageEnhance.Brightness(glow).enhance(.30 if self.night else .13))

    def _camera(self, im, t):
        """Slow zooms and slides; the feet line stays where it is, above the captions."""
        p = min(1.0, max(0.0, t / max(.1, self.dur)))
        p = p * p * (3 - 2 * p)
        z, dx = {"push_in": (1 + .06 * p, 0), "pull_out": (1.06 - .06 * p, 0), "pan_right": (1.05, p - .5), "pan_left": (1.05, .5 - p),
                 "drift": (1.035 + .015 * math.sin(t * .6), .5 * math.sin(t * .5))}.get(self.camera, (1.0, 0))
        w, h = im.width / z, im.height / z
        x0 = (im.width - w) * (.5 + .8 * dx)
        y0 = im.height * self.anchor[1] * (1 - 1 / z)
        x0, y0 = min(max(0, x0), im.width - w), min(max(0, y0), im.height - h)
        return im.resize((self.W, self.H), Image.BICUBIC, box=(x0, y0, x0 + w, y0 + h)).convert("RGBA")

    def frame(self, t):
        k = max(0, bisect.bisect_right(self.times, t + 1e-4) - 1)
        if self._last[0] != k:
            self._last = (k, self._picture(self.names[k]))
        fr = self._camera(self._last[1], t)
        self.particles.draw(fr, t)
        if self.overlay is not None:
            fr.alpha_composite(self.overlay)
        for a, b, card in self.cards:
            if a <= t < b:
                q = (t - a) / .45
                z = 1 + 2.4 * (q - 1) ** 3 + 1.4 * (q - 1) ** 2 if q < 1 else 1.0
                fade = min(1.0, (b - t) / .3)
                c = card if abs(z - 1) < .01 else card.resize((max(1, int(card.width * z)), max(1, int(card.height * z))), Image.BILINEAR)
                if fade < 1:
                    c = c.copy()
                    c.putalpha(c.getchannel("A").point(lambda v: int(v * fade)))
                y = int(self.H * (.145 if self.vertical else .04)) + (card.height - c.height) // 2 + int(5 * math.sin(4 * (t - a)))
                fr.alpha_composite(c, ((self.W - c.width) // 2, max(0, y)))
        for j, (a, b, text, talk) in enumerate(self.captions):
            if a <= t < b:
                if j not in self._caps:
                    self._caps[j] = self.R.caption_image(text, self.W, talk)
                ci = self._caps[j]
                fr.alpha_composite(ci, ((self.W - ci.width) // 2, self.H - ci.height - int(30 * self.H / 1080)))
                break
        return fr.convert("RGB")


def segment(seg, characters, cfg, vertical, dur, work, k, camera, captions, overlay, seed):
    """One finished part of the video as an mp4."""
    folder, sfps = render_scene(seg, characters, cfg["video3d"], vertical, dur, work, f"{k:02d}", camera, seed)
    W, H = (1080, 1920) if vertical else (cfg["video"]["width"], cfg["video"]["height"])
    fps = cfg["video"]["fps"]
    fin = Finisher(seg, folder, sfps, W, H, vertical, captions, overlay, seed, camera, dur)
    out = work / f"seg_{k:02d}.mp4"
    proc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(fps),
                             "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "16", "-pix_fmt", "yuv420p", str(out)],
                            stdin=subprocess.PIPE)
    for i in range(int(round(dur * fps))):
        proc.stdin.write(fin.frame(i / fps).tobytes())
    proc.stdin.close()
    if proc.wait():
        raise RuntimeError("ffmpeg failed")
    shutil.rmtree(folder, ignore_errors=True)
    return str(out)


# ---------------------------------------------------------------- 3D cut-outs (thumbnails, intro)
CUTS = STUDIO.parent.parent / "assets" / "cast3d"


def cutout(cid: str, face: str, info: dict | None = None) -> Image.Image | None:
    """Ready-made 3D picture of a character with one expression; drawn now if it is missing and Blender is here."""
    f = CUTS / f"{cid}_{face}.webp"
    if not f.exists() and python():
        make_cutouts(cid, [face], info)
    return Image.open(f).convert("RGBA") if f.exists() else None


def make_cutouts(cid, faces, info=None):
    import tempfile
    do = {"happy": "wave" if cid in ("laddu", "pinky") else "idle", "intro": "cheer"}
    with tempfile.TemporaryDirectory() as d:
        shots = [dict(face="happy" if x == "intro" else x, do=do.get(x, "idle"), talk=1.0 if x in ("shock", "happy", "intro") else .35 if x == "curious" else 0,
                      look=.12 if x != "intro" else 0, yaw=.22 if x != "intro" else 0, out=f"{d}/{x}.png") for x in faces]
        job = Path(d) / "job.json"
        job.write_text(json.dumps(dict(id=cid, info={k: v for k, v in (info or {}).items() if k in ("species", "base", "wear")}, shots=shots)))
        r = subprocess.run([python(), str(STUDIO), str(job)], capture_output=True, text=True)
        CUTS.mkdir(parents=True, exist_ok=True)
        for x in faces:
            p = Path(d) / f"{x}.png"
            if not p.exists():
                print(f"  3D cut-out {cid} {x} failed: {r.stderr[-300:]}")
                continue
            im = Image.open(p).convert("RGBA")
            a = im.getchannel("A")
            im = ImageEnhance.Contrast(ImageEnhance.Color(im.convert("RGB")).enhance(1.55)).enhance(1.14).convert("RGBA")
            im.putalpha(a)
            im = im.crop(im.getchannel("A").point(lambda v: 255 if v > 20 else 0).getbbox())
            im.save(CUTS / f"{cid}_{x}.webp", quality=90)


def make_props(ids):
    import tempfile
    folder = CUTS.parent / "props3d"
    folder.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as d:
        job = Path(d) / "job.json"
        job.write_text(json.dumps(dict(props={p: f"{d}/{p}.png" for p in ids})))
        subprocess.run([python(), str(STUDIO), str(job)], capture_output=True, text=True)
        for p in ids:
            if (Path(d) / f"{p}.png").exists():
                im = Image.open(Path(d) / f"{p}.png").convert("RGBA")
                a = im.getchannel("A")
                im = ImageEnhance.Contrast(ImageEnhance.Color(im.convert("RGB")).enhance(1.45)).enhance(1.12).convert("RGBA")
                im.putalpha(a)
                im.crop(a.getbbox()).save(folder / f"{p}.webp", quality=90)


if __name__ == "__main__":  # python -m kidsvideo.render3d : draw all cast pictures again
    for c in ("laddu", "chintu", "pinky", "dadaji", "golu", "mirchi"):
        make_cutouts(c, ["shock", "happy", "sad", "curious", "intro"])
        print(c, "done", flush=True)
    from .check import PROPS
    make_props(sorted(PROPS))
