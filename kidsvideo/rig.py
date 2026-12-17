"""Rigged 2D characters: breathing, head motion, blinking, lip-sync, walking, hopping."""
import json
import math
import random

from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageOps

from . import ROOT, emotions, svgtools

TINTS = {
    "day": (1.0, 1.0, 1.0),
    "morning": (1.02, 0.99, 0.95),
    "sunset": (1.05, 0.9, 0.8),
    "night": (0.62, 0.68, 0.92),
    "indoor": (1.02, 0.97, 0.9),
}


def load_character(cid: str, extra: dict | None = None) -> dict:
    if extra and cid in extra:
        return extra[cid]
    path = ROOT / "characters" / f"{cid}.json"
    if not path.exists():
        path = ROOT / "characters" / "retired" / f"{cid}.json"
    if not path.exists():
        raise FileNotFoundError(f"character '{cid}' not found in characters/")
    return json.loads(path.read_text())


def _tint(img: Image.Image, tint) -> Image.Image:
    if tint == (1.0, 1.0, 1.0):
        return img
    r, g, b, a = img.split()
    r = r.point(lambda v: min(255, int(v * tint[0])))
    g = g.point(lambda v: min(255, int(v * tint[1])))
    b = b.point(lambda v: min(255, int(v * tint[2])))
    return Image.merge("RGBA", (r, g, b, a))


OUTLINE = (70, 45, 60, 200)


def _outline(img: Image.Image, px: int) -> Image.Image:
    """Cartoon ink outline: dilate the alpha and put a dark rim behind the artwork."""
    if px < 1:
        return img
    a = img.getchannel("A").point(lambda v: 255 if v > 40 else 0)
    k = 2 * px + 1
    grown = a.filter(ImageFilter.MaxFilter(k if k % 2 else k + 1)).filter(ImageFilter.GaussianBlur(0.6))
    rim = Image.new("RGBA", img.size, OUTLINE)
    rim.putalpha(grown)
    rim.alpha_composite(img)
    return rim


def shade3d(img: Image.Image, strength: float = 1.0) -> Image.Image:
    """Give a flat cartoon part a soft, rounded 3D look: light from the top-left, gentle shading toward the
    bottom-right and the edges (like ambient occlusion), and a soft glossy rim highlight."""
    import numpy as np
    a = img.getchannel("A")
    bbox = a.getbbox()
    if not bbox:
        return img
    W, H = img.size
    size = max(bbox[2] - bbox[0], bbox[3] - bbox[1])
    r = max(2.0, size / 14)
    af = np.asarray(a, np.float32) / 255.0
    blur = np.asarray(a.filter(ImageFilter.GaussianBlur(r)), np.float32) / 255.0
    # edges darker, middle full: reads as a rounded surface
    rounding = np.clip(blur * 1.6 - 0.25, 0, 1)
    # directional light from the top-left of the part
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    nx = (xx - bbox[0]) / max(1, bbox[2] - bbox[0])
    ny = (yy - bbox[1]) / max(1, bbox[3] - bbox[1])
    direct = 1.10 - 0.30 * (0.45 * nx + 0.55 * ny)
    shade = (0.78 + 0.22 * rounding) * direct
    shade = 1 + (shade - 1) * strength
    # glossy rim highlight on the lit (top-left) inner edge
    d = max(1, int(r * 0.9))
    shifted = np.zeros_like(blur)
    shifted[d:, d:] = blur[:-d, :-d]
    hi = np.clip(blur - shifted, 0, 1) * af
    hi = np.asarray(Image.fromarray((hi * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(r * 0.35)),
                    np.float32) / 255.0
    rgb = np.asarray(img.convert("RGB"), np.float32)
    lum = (0.3 * rgb[..., 0] + 0.59 * rgb[..., 1] + 0.11 * rgb[..., 2]) / 255.0
    rgb = rgb * shade[..., None]
    # gloss: strong on light colours (skin, clothes), only a faint sheen on dark hair so it stays black
    gloss = np.clip(hi * 1.1 * strength, 0, 0.38) * (0.12 + 0.88 * np.clip(lum * 1.4, 0, 1))
    tint = np.where(lum[..., None] < 0.25, rgb * 0.6 + np.array([90, 95, 120], np.float32) * 0.4, 255.0)
    rgb = rgb + (tint - rgb) * gloss[..., None]
    out = Image.fromarray(np.clip(rgb, 0, 255).astype(np.uint8), "RGB").convert("RGBA")
    out.putalpha(a)
    return out


def _happy_eyes(closed: Image.Image) -> Image.Image:
    """Turn closed-eye arcs (smile-shaped) into happy upside-down arcs, eye by eye."""
    out = Image.new("RGBA", closed.size, (0, 0, 0, 0))
    a = closed.getchannel("A")
    bbox = a.getbbox()
    if not bbox:
        return out
    mid = (bbox[0] + bbox[2]) // 2
    for box in ((bbox[0], bbox[1], mid, bbox[3]), (mid, bbox[1], bbox[2], bbox[3])):
        piece = closed.crop(box)
        b = piece.getbbox()
        if not b:
            continue
        eye = piece.crop(b)
        out.alpha_composite(ImageOps.flip(eye), (box[0] + b[0], box[1] + b[1] - eye.height // 3))
    return out


def svgtools_part(svg, W, H, vb_w, vb_h, tint):
    im = svgtools.render(svg, W, H, vb_w, vb_h)
    a = im.getchannel("A")
    im = ImageEnhance.Color(im.convert("RGB")).enhance(1.15).convert("RGBA")
    im.putalpha(a)
    return _tint(im, tint)


class Sprite:
    """One character placed in one scene at a fixed size."""

    def __init__(self, char: dict, height_px: int, facing: str = "right", time_of_day: str = "day",
                 seed: int = 0):
        self.char = char
        vb_w, vb_h = char["viewbox"]
        self.s = height_px / vb_h
        W, H = max(1, round(vb_w * self.s)), max(1, round(vb_h * self.s))
        self.W, self.H = W, H
        parts = char["parts"]
        tint = TINTS.get(time_of_day, TINTS["day"])
        ol = max(2, round(H / 120))

        def r(name):  # a part's name, or SVG shapes
            return svgtools_part(parts.get(name, name), W, H, vb_w, vb_h, tint)

        ol = max(1, round(H / 200))  # thin, soft outline: reads as 3D rather than flat ink
        body = _outline(shade3d(r("body")), ol)
        head = _outline(shade3d(r("head")), ol)
        self._r, self._ol = r, ol
        self._plain = head                                   # head without eyes and mouth
        self._browless = head
        if char.get("brows"):                                # drawn eyebrows make room for acted ones
            parts = dict(parts, _browless=parts["head"].replace(char["brows"], ""))
            self._browless = _outline(shade3d(svgtools_part(parts["_browless"], W, H, vb_w, vb_h, tint)), ol)
        self._parts = parts
        shape = emotions.eye_shape(parts["eyes_open"])
        self.shape, self.rest = shape if shape else (None, "")
        self.glasses = 'fill="none" stroke' in self.rest and "circle" in self.rest
        mb = svgtools.render(parts["mouth_closed"], vb_w, vb_h, vb_w, vb_h).getchannel("A").getbbox()
        self.own_mouth = char.get("species", "").find("parrot") >= 0 or not mb or mb[2] - mb[0] < 12
        self.mouth_at = ((mb[0] + mb[2]) / 2, (mb[1] + mb[3]) / 2, max(12.0, (mb[2] - mb[0]) / 2)) if mb else (0, 0, 1)
        self.brow = "#F4F4F4" if "grandpa" in char.get("species", "") else "#1A1412"
        self.skin = "#C98B5A"
        if self.shape:
            cx, cy, rx, ry = self.shape[0]
            q = head.getpixel((min(W - 1, int(cx * self.s)), min(H - 1, int((cy + ry * 1.3) * self.s))))
            self.skin = "#%02X%02X%02X" % tuple(int(v * 0.93) for v in q[:3])
        self._cache = {}
        self.facing = facing
        bbox = head.getbbox() or (0, 0, W, H)
        m = int(0.08 * max(bbox[2] - bbox[0], bbox[3] - bbox[1]))
        bbox = (max(0, bbox[0] - m), max(0, bbox[1] - m), min(W, bbox[2] + m), min(H, bbox[3] + m))
        self.head_box, self.headtop = bbox, m
        self.pivot_vb = char.get("neck", [vb_w / 2, 0])[0]
        nx, ny = char.get("neck", [vb_w / 2, vb_h * 0.5])
        pivot = (nx * self.s - bbox[0], ny * self.s - bbox[1])
        self.head_origin = (bbox[0], bbox[1])
        if facing == "left":
            body = ImageOps.mirror(body)
            self.head_origin = (W - bbox[2], bbox[1])
            pivot = ((bbox[2] - bbox[0]) - pivot[0], pivot[1])
        self.body, self.pivot = body, pivot
        self.mirror = facing == "left"
        self.margin = int(0.28 * max(W, H))

        sw, sh = int(W * 0.66), max(6, int(H * 0.07))
        pad = int(W * 0.5)
        sh_img = Image.new("RGBA", (sw + 2 * pad, sh + 60), (0, 0, 0, 0))
        dr = ImageDraw.Draw(sh_img)
        # cast shadow falling to the right (light from the top-left)
        dr.ellipse((pad + sw * 0.25, 30, pad + sw * 1.55, 30 + sh * 0.9), fill=(25, 20, 45, 55))
        # dark contact shadow right under the feet
        dr.ellipse((pad, 30, pad + sw, 30 + sh), fill=(20, 15, 40, 120))
        self.shadow = sh_img.filter(ImageFilter.GaussianBlur(max(6, H / 45)))

        rnd = random.Random(seed)
        self.phase = rnd.random() * 6.28
        self.blinks = []
        t = rnd.uniform(0.6, 2.0)
        while t < 600:
            self.blinks.append(t)
            t += rnd.uniform(2.2, 5.0)

    def head(self, face: str, eye: str, mouth_open: bool) -> Image.Image:
        """The head with one expression (drawn once, then reused). eye: open | closed | happy."""
        key = (face, eye, mouth_open)
        if key in self._cache:
            return self._cache[key]
        acted = face != "neutral" and self.shape
        im = (self._browless if acted else self._plain).copy()
        r, p = self._r, self._parts
        if acted:
            im.alpha_composite(r(emotions.eyes_svg(face, self.shape, self.rest, self.skin, self.brow, self.glasses,
                                                   {"open": "", "closed": "blink", "happy": "joy"}[eye])))
        else:
            e = r("eyes_open" if eye == "open" else "eyes_closed")
            im.alpha_composite(_happy_eyes(e) if eye == "happy" else e)
        mouth = None if self.own_mouth or not acted else emotions.mouth_svg(face, *self.mouth_at, mouth_open)
        mouth = mouth or p["mouth_open" if mouth_open else "mouth_closed"]
        if acted and not self.own_mouth and face in ("happy", "laugh", "love"):  # a bigger smile
            mx, my, _ = self.mouth_at
            mouth = f'<g transform="translate({mx} {my}) scale(1.22) translate({-mx} {-my})">{mouth}</g>'
        im.alpha_composite(r(mouth))
        im = im.crop(self.head_box)
        if self.mirror:
            im = ImageOps.mirror(im)
        self._cache[key] = im
        return im

    def is_blinking(self, t: float) -> bool:
        for b in self.blinks:
            if b > t:
                return False
            if t - b < 0.14:
                return True
        return False

    def draw(self, layer: Image.Image, t: float, x: float, y: float, action: str = "idle",
             talking: float = 0.0, mouth_open: bool = False, offset=(0, 0), appear: float = 1.0,
             face: str = "neutral", since: float = 9.0):
        """Composite the character onto `layer` with feet at (x, y) in layer pixels.
        appear: 0..1 pop-in progress (1 = fully visible)."""
        H = self.H
        dy, tilt = 0.0, 0.0
        sx = sy = 1.0
        head_angle = 2.2 * math.sin(2 * math.pi * t / 3.3 + self.phase)
        breathe = 0.006 * H * math.sin(2 * math.pi * t / 2.6 + self.phase)
        happy = False

        def jump(freq, height):
            ph = (t * freq) % 1.0                      # 0..1 one jump cycle
            h = math.sin(math.pi * ph)                  # 0 ground, 1 top
            v = math.cos(math.pi * ph)                  # +up / -down speed
            # stretch while fast in the air, squash right at take-off/landing
            st = 0.07 * abs(v) * h * 3 if h > 0.12 else 0.0
            sq = 0.10 * (1 - h / 0.12) if h <= 0.12 else 0.0
            return -h * height * H, 1 - st * 0.6 + sq, 1 + st - sq

        if action == "bounce":
            dy, sx, sy = jump(0.85, 0.05)
            head_angle *= 1.6
            happy = True
        elif action == "hop":
            dy, sx, sy = jump(0.55, 0.14)
        elif action == "walk":
            dy = -abs(math.sin(math.pi * t * 3.0)) * 0.03 * H
            tilt = 2.0 * math.sin(math.pi * t * 3.0)
        elif action == "shake":
            tilt = 4.0 * math.sin(2 * math.pi * t * 7.0)
            head_angle += 5 * math.sin(2 * math.pi * t * 5.0)
            sy = 1 + 0.02 * math.sin(2 * math.pi * t * 7.0)
        elif action == "wobble":
            tilt = 9.0 * math.sin(2 * math.pi * t * 0.9)
            head_angle = -tilt * 1.3
            dy = -abs(math.sin(2 * math.pi * t * 0.9)) * 0.02 * H
        elif action == "dance":
            dy, sx, sy = jump(0.8, 0.06)
            tilt = 7.0 * math.sin(2 * math.pi * t * 0.8)
            head_angle = -tilt
            happy = True
        elif action == "spin":  # comic twirl: squash to a sliver and back, like turning around
            ph = (t * 0.7) % 1.0
            sx = max(0.08, abs(math.cos(2 * math.pi * ph)))
            dy = -abs(math.sin(2 * math.pi * ph)) * 0.05 * H
        elif action == "laugh":  # belly laugh
            dy, sx, sy = jump(2.2, 0.015)
            tilt = 3 * math.sin(2 * math.pi * t * 2.2)
            head_angle = -6 + 4 * math.sin(2 * math.pi * t * 4.4)
            happy = True
        elif action == "sleep":
            head_angle = 6 + 1.5 * math.sin(2 * math.pi * t / 4.0)
            breathe *= 2.2
        # the body acts the feeling too
        if face in ("sad", "sorry", "sleepy", "worried", "scared") and action != "sleep":
            calm = 0.25 if face != "scared" else 0.5  # no happy jumping with a sad face
            dy, sx, sy, happy = dy * calm, 1 + (sx - 1) * calm, 1 + (sy - 1) * calm, False
            head_angle *= 0.5
        droop = 0.0
        if face in ("sad", "sorry"):
            droop, head_angle = 0.022 * H, head_angle + 5
        elif face == "sleepy":
            droop, head_angle = 0.015 * H * (1 + math.sin(t * 1.6)), head_angle + 5 * math.sin(t * 1.6)
        elif face == "curious":
            head_angle += 7
        elif face == "proud":
            droop, head_angle = -0.008 * H, head_angle - 5
        elif face == "scared":
            x += 0.006 * H * math.sin(2 * math.pi * 11 * t)
        elif face == "shock" and since < 0.35:  # a little jump of surprise
            dy -= 0.05 * H * math.sin(math.pi * since / 0.35)
        elif face == "laugh":
            droop = 0.008 * H * math.sin(2 * math.pi * 3.2 * t)
        elif face == "angry":
            x += 0.004 * H * math.sin(2 * math.pi * 7 * t)
        if talking > 0:
            head_angle += talking * (3.5 * math.sin(2 * math.pi * t * 1.4) + 2.0 * math.sin(2 * math.pi * t * 3.1))
        if self.mirror:
            head_angle, tilt = -head_angle, -tilt
        if appear < 1.0:  # elastic pop-in
            q = max(0.0, appear)
            k = 1 + 2.7 * (q - 1) ** 3 + 1.7 * (q - 1) ** 2
            sx, sy = sx * max(0.01, k), sy * max(0.01, k)

        ox, oy = offset
        lift = min(1.0, -dy / (0.15 * H)) if dy < 0 else 0.0
        sh = self.shadow
        if lift > 0.02 or appear < 1:
            f = (1 - 0.35 * lift) * min(1.0, max(0.05, appear))
            sh = sh.resize((max(4, int(sh.width * f)), max(4, int(sh.height * f))))
        _paste(layer, sh, int(x - sh.width / 2 + ox), int(y - sh.height / 2 + oy))

        # compose the character on its own canvas, then squash/stretch around the feet
        m = self.margin
        cv = Image.new("RGBA", (self.W + 2 * m, H + 2 * m), (0, 0, 0, 0))
        body = self.body
        if abs(tilt) > 0.3:
            body = body.rotate(tilt, resample=Image.BICUBIC, center=(self.W / 2, H))
        cv.alpha_composite(body, (m, m))
        blink = self.is_blinking(t) or action == "sleep"
        blink = blink or (since < 0.09 and face != "shock")  # faces change behind a quick blink
        joy = (face == "laugh" or (face == "neutral" and happy and not talking)
               or (face in ("happy", "love") and not talking and (t + self.phase) % 3.4 < 1.7))
        head = self.head(face, "closed" if blink else "happy" if joy else "open", bool(mouth_open and action != "sleep"))
        if abs(head_angle) > 0.2:
            head = head.rotate(head_angle, resample=Image.BICUBIC, center=self.pivot)
        hx, hy = m + self.head_origin[0], m + self.head_origin[1] - int(breathe * 0.5) + int(droop)
        cv.alpha_composite(head, (hx, hy))
        if face not in ("neutral", "happy", "cheeky") and self.shape and appear >= 1:
            flip = (lambda v: self.W - v) if self.mirror else (lambda v: v)
            a, (px, py) = -math.radians(head_angle), (hx + self.pivot[0], hy + self.pivot[1])

            def turned(vx, vy):  # a point of the face after the head has tilted
                dx_, dy_ = m + flip(vx * self.s) - px, m + vy * self.s + (hy - m - self.head_origin[1]) - py
                return px + dx_ * math.cos(a) - dy_ * math.sin(a), py + dx_ * math.sin(a) + dy_ * math.cos(a)
            eyes = sorted((*turned(c[0], c[1]), c[2] * self.s) for c in self.shape)
            b = self.head_box
            top = turned(self.pivot_vb, (b[1] + self.headtop) / self.s)
            emotions.signs(cv, face, t, since, H, eyes, top, hx + (b[2] - b[0]) - self.headtop)
        feet_x, feet_y = m + self.W / 2, m + H
        if abs(sx - 1) > 0.004 or abs(sy - 1) > 0.004:
            nw, nh = max(1, int(cv.width * sx)), max(1, int(cv.height * sy))
            cv = cv.resize((nw, nh), Image.BILINEAR)
            feet_x, feet_y = feet_x * sx, feet_y * sy
        _paste(layer, cv, int(round(x - feet_x + ox)), int(round(y - feet_y + dy + breathe * 0.5 + oy)))


def _paste(dst: Image.Image, src: Image.Image, x: int, y: int):
    """alpha_composite that tolerates sprites partly outside the frame."""
    W, H = dst.size
    x0, y0 = max(0, x), max(0, y)
    x1, y1 = min(W, x + src.width), min(H, y + src.height)
    if x1 <= x0 or y1 <= y0:
        return
    crop = src.crop((x0 - x, y0 - y, x1 - x, y1 - y))
    dst.alpha_composite(crop, (x0, y0))
