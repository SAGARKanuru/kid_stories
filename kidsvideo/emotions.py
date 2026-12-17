"""Faces that act the same feeling as the voice.

Every narration line has an "emotion" ("sad, tiny voice", "shocked, then giggling"). The voice acts it and this module
turns the same words into a face: eyes, eyelids, eyebrows, mouth, tears, sweat, hearts... Lines with "then" change face
in the middle. Friends who are listening react too.

Optional fine control in story.json:
  line:      "face": "sad"                        this speaker's face (instead of reading "emotion")
             "faces": {"chintu": "scared"}        faces of other characters during this line
  character: "mood": "sad"                        face while somebody else is talking, for the whole scene
"""
import re
from functools import lru_cache

import numpy as np
from PIL import Image

from . import svgtools

FACES = ("neutral", "happy", "laugh", "love", "proud", "sad", "worried", "scared", "shock", "angry", "curious",
         "sleepy", "cheeky", "sorry")

# earliest word in the description wins
WORDS = {
    "laugh": "laugh|giggl|chuckl|belly|hysteric",
    "sad": "sad|cry|crying|tears|sniff|sob|despair|heartbroken|disappointed|lonely|hurt|upset",
    "scared": "scared|panic|afraid|terrified|frighten|shiver|trembling with|nervous|spooky|suspens|squealing|chattering",
    "worried": "worried|worry|uh-oh|anxious|alarmed|urgent|tense|pleading|hiding the trouble|dizzy",
    "shock": "shock|surpris|amazed|gasp|startled|baffled|stunned|jaw|realising|realizing|eureka|wow",
    "angry": "angry|cross|grumpy|outraged|stomping|annoyed|furious|bossy|eye-rolling|rolling her eyes|firm",
    "sleepy": "sleep|yawn|dozing|drows|tired",
    "sorry": "sorry|shy|ashamed|embarrass|apolog|guilty|honest|slipping",
    "love": "love|loving|warm|tender|heartfelt|touched|grateful|kind|caring|full of care|forgiv|cosy|hug",
    "proud": "proud|brave|confident|triumphant|heroic|determined|show-off|showing off|flexing|grand|bold|sure",
    "curious": "curious|question|puzzl|confus|think|thoughtful|wonder|searching|asking|sneaky, curious|clue|riddle|quiz",
    "cheeky": "cheeky|sheepish|sneaky|naughty|teas|mischie|playful|pretend|tiptoe",
    "happy": "happy|overjoy|excit|cheer|joy|delight|thrilled|smil|beaming|jolly|bright|hopeful|relieved|sing|hungry|dreamy|"
             "bounc|squawky|twinkl|silly|funny|booming",
}
_RX = {k: re.compile(r"(?<![a-z])(?:" + v + ")") for k, v in WORDS.items()}
_TEXT = [("laugh", r"हा हा|ही ही|हे हे|हो हो"), ("sorry", r"सॉरी|माफ़|माफ"), ("scared", r"ब्र्र|बचाओ|भूत"),
         ("sad", r"रो रह|उदास"), ("shock", r"\?!|!\?|अरे|ओह"), ("happy", r"वाह|शाबाश|हुर्रे|मज़ा|थैंक|में-में"),
         ("curious", r"\?"), ("happy", r"!")]

# how a listening friend looks
REACT = {"laugh": "happy", "love": "happy", "proud": "happy", "sad": "worried", "scared": "scared", "angry": "worried",
         "sleepy": "neutral", "cheeky": "curious", "sorry": "neutral"}

# the backup voices cannot act by themselves: (speed %, pitch Hz) for each feeling
VOICE = {"happy": (4, 14), "laugh": (5, 18), "love": (-5, 4), "proud": (0, 8), "sad": (-13, -14), "worried": (-3, 6),
         "scared": (6, 22), "shock": (4, 26), "angry": (2, -8), "curious": (-3, 12), "sleepy": (-16, -18),
         "cheeky": (0, 10), "sorry": (-9, -6)}
SAY = {"neutral": "friendly", "laugh": "laughing", "love": "warm and loving", "shock": "shocked and surprised",
       "sorry": "sorry and shy", "cheeky": "cheeky and playful"}


def _one(words: str) -> str | None:
    if re.search(r"tears|sob|crying", words):
        return "sad"
    hits = [(m.start(), k) for k, rx in _RX.items() if (m := rx.search(words))]
    return min(hits)[1] if hits else None


def read(line: dict) -> list[str]:
    """The face(s) of one line: one, or two when the feeling changes ("worried, then giggling")."""
    if line.get("face") in FACES:
        return [line["face"]]
    if re.search(r"सॉरी|माफ़|माफ ", line.get("text", "")) and line.get("speaker"):
        return ["sorry"]
    out = [f for part in re.split(r"\bthen\b", line.get("emotion", "").lower())[:2] if (f := _one(part))]
    if not out:
        out = [next((f for f, rx in _TEXT if re.search(rx, line.get("text", ""))), "neutral")]
    return out


def for_voice(line: dict) -> str:
    """Acting direction for the voice, so that a line without "emotion" still sounds like its face."""
    if line.get("emotion"):
        return line["emotion"] + (f", {SAY.get(line['face'], line['face'])}" if line.get("face") in FACES else "")
    return ", then ".join(SAY.get(f, f) for f in read(line))


def voice_shift(emotion: str) -> tuple[int, int]:
    fs = [f for p in re.split(r"\bthen\b", (emotion or "").lower())[:1] if (f := _one(p))]
    return VOICE.get(fs[0], (0, 0)) if fs else (0, 0)


def _turn(text: str) -> float:
    """Where in the line (0..1) the feeling changes: the sentence break nearest the middle."""
    n = max(1, len(text))
    cuts = [m.end() / n for m in re.finditer(r"[।!?.…]+", text) if 0.2 < m.end() / n < 0.8]
    return min(cuts, key=lambda c: abs(c - 0.5)) if cuts else 0.5


def timeline(scene: dict, lines: list[dict], dur: float) -> dict:
    """{character id: [(start, face), ...]} for one scene; lines already have _start and _dur."""
    out = {}
    for pl in scene.get("characters", []):
        cid, ev = pl["id"], []
        mood = pl.get("mood") if pl.get("mood") in FACES else None
        for ln in lines:
            faces = read(ln)
            if ln.get("speaker") != cid:
                given = (ln.get("faces") or {}).get(cid)
                faces = [given] if given in FACES else [mood] if mood else [REACT.get(f, f) for f in faces]
            ev.append((max(0.0, ln["_start"] - 0.12), faces[0]))
            if len(faces) > 1:
                ev.append((ln["_start"] + ln["_dur"] * _turn(ln.get("text", "")), faces[1]))
        ev.sort(key=lambda e: e[0])
        if ev:
            ev[0] = (0.0, ev[0][1])  # the feeling is there from the first picture
        out[cid] = ev or [(0.0, mood or "neutral")]
    return out


def at(events, t: float) -> tuple[str, float]:
    """(face, seconds since it changed)"""
    cur = events[0] if events else (0.0, "neutral")
    for e in events:
        if e[0] <= t:
            cur = e
    return cur[1], (t - cur[0] if cur[0] > 0 else 9.0)


# ---------------------------------------------------------------- drawing
# eye size, pupil size, look (x, y), eyelid (cover 0..1, slant: + = sad, - = angry), brow (raise, slant, thickness)
LOOK = {
    "neutral": (1.0, 1.0, 0, 0, 0, 0, None),
    "happy": (1.06, 1.05, 0, 0, 0, 0, (0.30, 0.0)),
    "laugh": (1.0, 1.0, 0, 0, 0, 0, (0.38, 0.05)),
    "love": (1.05, 1.18, 0, 0, 0, 0, (0.22, 0.22)),
    "proud": (1.06, 1.05, 0, -0.10, 0.08, 0, (0.40, -0.10)),
    "sad": (1.04, 1.08, 0, 0.16, 0.26, 0.55, (0.12, 0.62)),
    "worried": (1.10, 0.92, 0.10, 0.0, 0.05, 0.3, (0.25, 0.50)),
    "scared": (1.24, 0.62, 0, 0, 0, 0, (0.40, 0.55)),
    "shock": (1.28, 0.66, 0, 0, 0, 0, (0.62, 0.0)),
    "angry": (1.02, 0.86, 0, 0.04, 0.26, -0.60, (-0.20, -0.62)),
    "curious": (1.10, 1.05, 0.16, -0.16, 0, 0, (0.30, "one")),
    "sleepy": (0.98, 0.95, 0, 0.20, 0.56, 0.1, (0.05, 0.15)),
    "cheeky": (1.04, 1.0, 0.28, 0, 0.12, -0.05, (0.20, "one")),
    "sorry": (1.0, 1.08, -0.16, 0.18, 0.18, 0.35, (0.15, 0.48)),
}
INK = "#6E2A1E"


def eye_shape(eyes_svg: str):
    """((cx, cy, rx, ry) left, right) and the rest of the drawing (glasses, lashes), or None for special eyes."""
    whites = re.findall(r'<ellipse cx="([\d.]+)" cy="([\d.]+)" rx="([\d.]+)" ry="([\d.]+)" fill="#fff"\s*/>', eyes_svg)
    if len(whites) != 2:
        return None
    rest = re.sub(r'<(?:ellipse|circle)[^>]*fill="#(?:fff|2B1A12)"[^>]*/>', "", eyes_svg)
    eyes = sorted(tuple(float(v) for v in w) for w in whites)
    return eyes, rest


def eyes_svg(face: str, eyes, rest: str, skin: str, brow: str, glasses: bool, shut: str = "") -> str:
    """shut: "" open, "blink" closed, "joy" closed with a smile."""
    k, pk, lx, ly, lid, slant, br = LOOK[face]
    if glasses:
        k = min(k, 1.16)
    s = ""
    for side, (cx, cy, rx, ry) in zip((-1, 1), eyes):
        X, Y = rx * k, ry * k
        if shut:
            d = -0.55 if shut == "joy" else 0.45
            if face in ("laugh",) and shut == "joy" and not glasses:  # squeezed > <
                s += (f'<path d="M{cx - side * -X * .7:.1f} {cy - Y * .42:.1f} L{cx + side * -X * .55:.1f} {cy:.1f} '
                      f'L{cx - side * -X * .7:.1f} {cy + Y * .42:.1f}" stroke="#2B1A12" stroke-width="{rx * .30:.1f}" '
                      f'fill="none" stroke-linecap="round" stroke-linejoin="round"/>')
            else:
                s += (f'<path d="M{cx - X * .85:.1f} {cy + (ry * .2 if d < 0 else 0):.1f} Q{cx:.1f} {cy + 2 * d * Y:.1f} '
                      f'{cx + X * .85:.1f} {cy + (ry * .2 if d < 0 else 0):.1f}" stroke="#2B1A12" '
                      f'stroke-width="{rx * .30:.1f}" fill="none" stroke-linecap="round"/>')
        else:
            px, py = rx * 0.72 * pk, ry * 0.80 * pk
            ex, ey = cx + lx * rx + (0.08 * rx if not lx else 0), cy + ly * ry + 0.06 * ry
            cid = f"e{face}{'l' if side < 0 else 'r'}"
            s += (f'<defs><clipPath id="{cid}"><ellipse cx="{cx}" cy="{cy}" rx="{X:.1f}" ry="{Y:.1f}"/></clipPath></defs>'
                  f'<ellipse cx="{cx}" cy="{cy}" rx="{X:.1f}" ry="{Y:.1f}" fill="#fff"/><g clip-path="url(#{cid})">'
                  f'<ellipse cx="{ex:.1f}" cy="{ey:.1f}" rx="{px:.1f}" ry="{py:.1f}" fill="#2B1A12"/>'
                  f'<circle cx="{ex + px * .4:.1f}" cy="{ey - py * .42:.1f}" r="{rx * .30 * min(1, pk):.1f}" fill="#fff"/>'
                  f'<circle cx="{ex - px * .4:.1f}" cy="{ey + py * .45:.1f}" r="{rx * .15:.1f}" fill="#fff" opacity=".85"/>')
            if face in ("sad", "sorry"):  # wet, shining eyes
                s += (f'<ellipse cx="{cx}" cy="{cy + Y * .80:.1f}" rx="{X * .62:.1f}" ry="{Y * .20:.1f}" fill="#BFE6FF" '
                      f'opacity=".85"/>')
            if lid:
                top = cy - Y + 2 * Y * lid
                inner, outer = top - slant * Y * .55, top + slant * Y * .55  # sad: outer corners hang down
                a, b = (outer, inner) if side < 0 else (inner, outer)
                s += (f'<path d="M{cx - X - 4:.1f} {cy - Y - 6:.1f} H{cx + X + 4:.1f} V{b:.1f} L{cx - X - 4:.1f} {a:.1f}Z" '
                      f'fill="{skin}"/><path d="M{cx - X - 4:.1f} {a:.1f} L{cx + X + 4:.1f} {b:.1f}" stroke="#2B1A12" '
                      f'stroke-width="{rx * .16:.1f}"/>')
            s += "</g>"
    s += rest
    if br:
        up, sl = br
        for side, (cx, cy, rx, ry) in zip((-1, 1), eyes):
            one = sl == "one"
            lift = up + (0.42 if one and side > 0 else 0)
            tilt = (0.1 if side > 0 else -0.1) if one else sl
            y = cy - ry * (1.12 + lift) - (ry * 0.42 if glasses else 0)
            inner, outer = y - tilt * ry * .5, y + tilt * ry * .5  # worried: inner ends up; angry: inner ends down
            xi, xo = cx - side * rx * .82, cx + side * rx * .98
            s += (f'<path d="M{xi:.1f} {inner:.1f} Q{cx:.1f} {(inner + outer) / 2 - ry * .30:.1f} {xo:.1f} {outer:.1f}" '
                  f'stroke="#fff" stroke-opacity=".35" stroke-width="{rx * .50:.1f}" fill="none" stroke-linecap="round"/>' if
                  brow == "#1A1412" else "")
            s += (f'<path d="M{xi:.1f} {inner:.1f} Q{cx:.1f} {(inner + outer) / 2 - ry * .30:.1f} {xo:.1f} {outer:.1f}" '
                  f'stroke="{brow}" stroke-width="{rx * .34:.1f}" fill="none" stroke-linecap="round"/>')
    return s


def mouth_svg(face: str, cx: float, cy: float, w: float, talking: bool) -> str | None:
    """Mouth for a feeling (w = half its width); None = keep the character's own smile."""
    sw = max(4.5, w * 0.17)
    line = lambda d: f'<path d="{d}" stroke="{INK}" stroke-width="{sw:.1f}" fill="none" stroke-linecap="round" stroke-linejoin="round"/>'
    P = lambda *a: " ".join(f"{v:.1f}" if isinstance(v, (int, float)) else v for v in a)
    hole = lambda d, extra="": f'<path d="{d}" fill="#7A1E2A" stroke="{INK}" stroke-width="{sw * .5:.1f}" stroke-linejoin="round"/>{extra}'
    oval = lambda rx, ry, dy=0: (f'<ellipse cx="{cx:.1f}" cy="{cy + dy:.1f}" rx="{rx:.1f}" ry="{ry:.1f}" fill="#6E1420" stroke="{INK}" '
                                 f'stroke-width="{sw * .6:.1f}"/><ellipse cx="{cx:.1f}" cy="{cy + dy + ry * .52:.1f}" rx="{rx * .62:.1f}" '
                                 f'ry="{ry * .32:.1f}" fill="#F27B80"/>')
    if face in ("sad", "worried", "sorry"):
        a = {"sad": 1.0, "worried": 0.62, "sorry": 0.45}[face]
        if talking:  # open, corners pulled down
            h = w * (0.95 if face == "sad" else 0.75)
            x = w * 0.86
            return hole(P("M", cx - x, cy + h * .55, "Q", cx - x * .7, cy - h * .55, cx, cy - h * .55, "Q", cx + x * .7, cy - h * .55,
                          cx + x, cy + h * .55, "Q", cx, cy + h * .22, cx - x, cy + h * .55, "Z"),
                        f'<ellipse cx="{cx:.1f}" cy="{cy + h * .16:.1f}" rx="{x * .42:.1f}" ry="{h * .16:.1f}" fill="#F27B80"/>')
        return line(P("M", cx - w * .85, cy + w * .38 * a, "Q", cx, cy - w * .62 * a, cx + w * .85, cy + w * .38 * a))
    if face == "scared":
        if talking:  # wobbly open mouth with teeth
            x, h = w * 0.95, w * 0.62
            return hole(P("M", cx - x, cy - h * .5, "Q", cx - x * .5, cy - h * .85, cx, cy - h * .5, "T", cx + x, cy - h * .5,
                          "L", cx + x * .9, cy + h * .6, "Q", cx + x * .4, cy + h * .95, cx, cy + h * .6, "T", cx - x * .9, cy + h * .6, "Z"),
                        f'<rect x="{cx - x * .78:.1f}" y="{cy - h * .42:.1f}" width="{x * 1.56:.1f}" height="{h * .32:.1f}" rx="3" fill="#fff"/>')
        q = w * 0.42
        return line(P("M", cx - 2 * q, cy + 2, "q", q * .5, -q * .9, q, 0, "t", q, 0, "t", q, 0, "t", q, 0))
    if face == "shock":
        return oval(w * .62, w * .86, w * .12) if talking else oval(w * .42, w * .55, w * .05)
    if face == "angry":
        if talking:
            x, h = w * .9, w * .62
            return hole(P("M", cx - x * .72, cy - h * .5, "H", cx + x * .72, "L", cx + x, cy + h * .6, "Q", cx, cy + h * .25, cx - x, cy + h * .6, "Z"),
                        f'<rect x="{cx - x * .64:.1f}" y="{cy - h * .44:.1f}" width="{x * 1.28:.1f}" height="{h * .32:.1f}" rx="3" fill="#fff"/>')
        return line(P("M", cx - w * .75, cy + w * .26, "Q", cx, cy - w * .22, cx + w * .75, cy + w * .26))
    if face == "curious":
        return oval(w * .36, w * .44) if talking else line(P("M", cx - w * .45, cy + w * .08, "Q", cx + w * .1, cy + w * .34, cx + w * .55, cy - w * .10))
    if face == "sleepy":
        return oval(w * .52, w * .78, w * .08) if talking else oval(w * .24, w * .26)
    if face in ("cheeky", "proud") and not talking:  # one-sided smile
        return line(P("M", cx - w * .7, cy + w * .02, "Q", cx + w * .15, cy + w * .58, cx + w * .95, cy - w * .26))
    return None


# ---------------------------------------------------------------- comic signs: tears, sweat, hearts...
DROP = '<path d="M50 6 Q84 54 84 68 A34 30 0 0 1 16 68 Q16 54 50 6Z" fill="#5CC4FF" stroke="#1E78C8" stroke-width="7"/><ellipse cx="38" cy="66" rx="8" ry="14" fill="#fff" opacity=".85"/>'
ICON = {
    "drop": DROP,
    "heart": '<path d="M50 90 C-12 44 14 8 36 14 Q46 17 50 30 Q54 17 64 14 C86 8 112 44 50 90Z" fill="#FF4D78" stroke="#A8123C" stroke-width="6"/><ellipse cx="30" cy="34" rx="8" ry="11" fill="#fff" opacity=".7"/>',
    "star": '<path d="M50 4 L62 37 L97 38 L69 59 L79 93 L50 73 L21 93 L31 59 L3 38 L38 37Z" fill="#FFD83A" stroke="#B87A00" stroke-width="6" stroke-linejoin="round"/>',
    "bang": '<g stroke-linecap="round" fill="none"><path d="M18 88 L6 40 M50 80 L50 14 M82 88 L94 40" stroke="#7A3B00" stroke-width="20"/><path d="M18 88 L6 40 M50 80 L50 14 M82 88 L94 40" stroke="#FFD83A" stroke-width="11"/></g>',
    "ask": '<g stroke-linecap="round" fill="none"><path d="M26 32 Q28 8 52 8 Q78 10 76 34 Q74 50 52 56 L52 68" stroke="#5A1A8A" stroke-width="24"/><path d="M52 90 v1" stroke="#5A1A8A" stroke-width="26"/><path d="M26 32 Q28 8 52 8 Q78 10 76 34 Q74 50 52 56 L52 68" stroke="#FFE24A" stroke-width="13"/><path d="M52 90 v1" stroke="#FFE24A" stroke-width="15"/></g>',
    "zed": '<g stroke-linecap="round" stroke-linejoin="round" fill="none"><path d="M18 18 H82 L18 82 H82" stroke="#243A9A" stroke-width="26"/><path d="M18 18 H82 L18 82 H82" stroke="#BFE0FF" stroke-width="13"/></g>',
    "anger": '<g stroke="#D81E2E" stroke-width="13" fill="none" stroke-linecap="round"><path d="M40 8 Q42 40 8 40 M60 8 Q58 40 92 40 M8 60 Q42 60 40 92 M92 60 Q58 60 60 92"/></g>',
}


@lru_cache(maxsize=64)
def icon(name: str, px: int) -> Image.Image:
    return svgtools.render(f'<g transform="translate(5 5) scale(.9)">{ICON[name]}</g>', px, px, 100, 100)


def _put(cv, name, px, x, y, alpha=1.0, flip=False):
    im = icon(name, max(8, int(px) // 2 * 2))
    if flip:
        im = im.transpose(Image.FLIP_LEFT_RIGHT)
    if alpha < 0.99:
        a = im.getchannel("A").point(lambda v: int(v * max(0.0, alpha)))
        im = im.copy()
        im.putalpha(a)
    x, y = int(x - im.width / 2), int(y - im.height / 2)
    cx, cy = max(0, -x), max(0, -y)
    x2, y2 = min(im.width, cv.width - x), min(im.height, cv.height - y)
    if x2 > cx and y2 > cy:
        cv.alpha_composite(im.crop((cx, cy, x2, y2)), (x + cx, y + cy))


def signs(cv: Image.Image, face: str, t: float, since: float, H: int, eyes, top, side):
    """Draw moving tears, sweat, hearts... on the character's canvas.
    eyes: two (x, y, r) on the canvas, top: (x, y) of the top of the head, side: x of the head's right edge."""
    ph = lambda period, off=0.0: ((t / period) + off) % 1.0
    if face == "sad":
        for j, (x, y, r) in enumerate(eyes):
            q = ph(1.5, 0.5 * j)
            _put(cv, "drop", H * 0.075, x + (r * .35 if j else -r * .35), y + r * 1.15 + q * H * 0.15, 1 if q < .75 else (1 - q) * 4)
    elif face in ("worried", "scared", "sorry"):
        q = ph(1.6)
        _put(cv, "drop", H * 0.085, side - H * 0.01, eyes[1][1] - H * .10 + q * H * .09, 1 if q < .7 else (1 - q) / .3)
    elif face == "shock":
        pop = min(1.0, since / 0.18)
        _put(cv, "bang", H * 0.17 * (0.5 + 0.5 * pop) * (1 + 0.06 * np.sin(t * 14)), top[0], top[1] - H * 0.075)
    elif face == "angry":
        _put(cv, "anger", H * 0.13 * (1 + 0.12 * np.sin(t * 9)), side - H * 0.02, top[1] + H * 0.05)
    elif face == "love":
        for j, sx in enumerate((-1, 1, -1)):
            q = ph(2.1, j / 3)
            _put(cv, "heart", H * (0.07 + 0.02 * j), top[0] + sx * H * (.16 + .03 * j) + np.sin(t * 3 + j) * H * .015,
                 top[1] + H * .09 - q * H * .17, min(1, 4 * q, 2.5 * (1 - q)))
    elif face == "curious":
        _put(cv, "ask", H * 0.13, side - H * .03, top[1] + H * .02 + np.sin(t * 4) * H * .012)
    elif face == "sleepy":
        for j in range(3):
            q = ph(2.6, j / 3)
            _put(cv, "zed", H * (0.05 + 0.05 * q), side - H * .04 + q * H * .07, top[1] + H * .10 - q * H * .17, min(1, 5 * q, 3 * (1 - q)))
    elif face == "proud":
        for j, sx in enumerate((-1, 1)):
            a = 0.5 + 0.5 * np.sin(t * 5 + j * 2.4)
            _put(cv, "star", H * 0.075 * (.6 + .4 * a), top[0] + sx * H * .21, top[1] + H * (.04 + .04 * j), 0.35 + 0.65 * a)
    elif face == "laugh":  # happy tears flying off
        for j, (x, y, r) in enumerate(eyes):
            q = ph(0.9, 0.5 * j)
            s = 1 if j else -1
            _put(cv, "drop", H * 0.05, x + s * (r * 1.3 + q * H * .07), y - H * .02 + (q * q - q * .6) * H * .14, min(1, 3 * (1 - q)))
