"""Keep every character (and prop) completely visible on a phone.

The writer places characters on a 1920x1080 stage. This module measures the real artwork and then shrinks and moves
the whole group (characters + small props together) so nobody is cut off at the sides or hidden behind the captions.

  * Shorts (9:16): only the middle ~608 units of the stage are seen; YouTube's buttons cover the right edge.
  * Long videos (16:9): characters are a bit smaller and stand above the caption bar.
"""
import re
from functools import lru_cache

from . import svgtools

MID = 1.12                    # = render.OVERSCAN["mid"]: the stage is drawn this much bigger than the picture
# what must contain everybody, in picture units (1920x1080): left, right, feet line, biggest character scale
SAFE = {True: (684.0, 1214.0, 798.0, 0.84), False: (130.0, 1790.0, 868.0, 0.86)}
ROOM = 1.10                   # extra width for swaying, dancing and laughing


@lru_cache(maxsize=256)
def _bbox(svg: str, w: int, h: int, vw: int, vh: int):
    b = svgtools.render(svg, w, h, vw, vh).getchannel("A").point(lambda v: 255 if v > 90 else 0).getbbox()
    return b


def _art(ch, facing):
    """(left, right, top) of the drawn character as fractions of its box, measured from the feet centre."""
    vw, vh = ch["viewbox"]
    bs = [b for b in (_bbox(ch["parts"][k], int(vw), int(vh), int(vw), int(vh)) for k in ("body", "head")) if b]
    if not bs:
        return -0.5 * vw / vh, 0.5 * vw / vh, 1.0
    x0, x1 = min(b[0] for b in bs), max(b[2] for b in bs)
    l, r = (x0 - vw / 2) / vh, (x1 - vw / 2) / vh
    if facing == "left":
        l, r = -r, -l
    return l, r, 1 - min(b[1] for b in bs) / vh


def _facing(pl):
    if pl.get("action") == "walk" and "to_x" in pl:
        return "right" if pl["to_x"] > pl["x"] else "left"
    return pl.get("facing", "right")


def _boxes(chars, characters):
    out = []
    for pl in chars:
        l, r, top = _art(characters[pl["id"]], _facing(pl))
        h, y = pl.get("height", 420), pl.get("y", 900)
        x = pl["to_x"] if pl.get("action") == "walk" and "to_x" in pl else pl["x"]
        out.append((x + l * h * ROOM, y - top * h, x + r * h * ROOM, y))
    return out


def _props(scene):
    """Box of the mid layer when it only holds small props; "ground" when it is a whole landscape; None if empty."""
    svg = (scene.get("layers") or {}).get("mid")
    if not svg:
        return None
    b = _bbox(svg, 480, 270, 1920, 1080)
    if not b:
        return None
    b = tuple(v * 4.0 for v in b)
    return "ground" if b[2] - b[0] > 1150 else b


def _move_svg(svg, k, dx, dy):
    """Scale and shift everything inside an <svg> drawing."""
    svg = re.sub(r"(<svg\b[^>]*>)", rf'\1<g transform="translate({dx:.2f} {dy:.2f}) scale({k:.4f})">', svg, count=1)
    i = svg.rfind("</svg>")
    return svg[:i] + "</g>" + svg[i:]


def fit(scene: dict, characters: dict) -> tuple[dict, tuple | None]:
    """(scene with everyone in view, box of the group in picture units). The given scene is not changed."""
    chars = [dict(pl) for pl in scene.get("characters", [])]
    if not chars:
        return scene, None
    for pl in chars:  # the 2D characters only know how to walk
        if pl.get("action") == "run" or (pl.get("to_x") is not None and pl.get("action") != "walk"):
            pl["action"] = "walk"
    vertical = bool(scene.get("_vertical"))
    left, right, floor, kmax = SAFE[vertical]
    to_stage = lambda x, y: (960 + (x - 960) / MID, 540 + (y - 540) / MID)
    (sl, sf), (sr, _) = to_stage(left, floor), to_stage(right, floor)
    props = _props(scene)
    new = dict(scene)
    if props == "ground":  # a drawn landscape must stay put: make each character smaller where it stands
        for pl in chars:
            pl["height"] = pl.get("height", 420) * kmax
    else:
        boxes = _boxes(chars, characters) + ([props] if props else [])
        x0, x1 = min(b[0] for b in boxes), max(b[2] for b in boxes)
        base = max(b[3] for b in boxes)
        k = min(kmax, (sr - sl) / max(1.0, x1 - x0))
        # stay where the writer wanted if that fits, otherwise slide just enough to fit
        cx = 960 + ((x0 + x1) / 2 - 960) * k if not vertical else (sl + sr) / 2
        half = (x1 - x0) * k / 2
        cx = min(max(cx, sl + half), sr - half)
        dx, dy = cx - (x0 + x1) / 2 * k, sf - base * k
        for pl in chars:
            pl["height"] = pl.get("height", 420) * k
            pl["y"] = pl.get("y", 900) * k + dy
            for key in ("x", "to_x"):
                if key in pl:
                    pl[key] = pl[key] * k + dx
        if props:
            new["layers"] = dict(scene["layers"], mid=_move_svg(scene["layers"]["mid"], k, dx, dy))
            props = (props[0] * k + dx, props[1] * k + dy, props[2] * k + dx, props[3] * k + dy)
    new["characters"] = chars
    boxes = _boxes(chars, characters) + ([props] if isinstance(props, tuple) else [])
    f = lambda v, c: c + (v - c) * MID
    return new, (f(min(b[0] for b in boxes), 960), f(min(b[1] for b in boxes), 540),
                 f(max(b[2] for b in boxes), 960), f(max(b[3] for b in boxes), 540))
