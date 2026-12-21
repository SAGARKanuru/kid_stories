"""Validate an episode and render a preview contact sheet (no audio, no network).

    python -m kidsvideo.check episodes/2026-10-07
"""
import json
import re
import sys
from pathlib import Path

from PIL import Image, ImageDraw

from . import ROOT, rig, sound, svgtools, thumbs
from .render import SceneRenderer, font, load_config, make_thumbnail

CAMERAS = {"pan_left", "pan_right", "push_in", "pull_out", "drift", "still"}
TODS = set(rig.TINTS)
PARTICLES = {"none", "fireflies", "sparkles", "leaves", "snow", "rain", "bubbles", "dust", "petals", "confetti"}
TRANSITIONS = {"fade", "fadeblack", "smoothleft", "smoothright", "circleopen", "dissolve", "wipeleft"}
ACTIONS = {"idle", "bounce", "hop", "walk", "sleep", "shake", "wobble", "dance", "spin", "laugh",
           "run", "jump", "sit", "wave", "clap", "point", "give", "eat", "cheer"}
PROPS = set("matka pot egg big_egg nest basket laddoo jalebi box gift ball table lantern diya book balloon apple mango guava "
            "orange tomato lemon banana carrot bat kite charpai bush rock flower_pot bicycle".split())
SHAPES = {"none", "circle", "square", "rectangle", "triangle", "star", "heart", "diamond"}
PARTS = ["body", "head", "eyes_open", "eyes_closed", "mouth_closed", "mouth_open"]


def validate(story: dict) -> list[str]:
    errs = []
    short = story.get("format") in ("mini", "short")
    for k in ("title", "description", "tags", "scenes") + (() if short else ("moral",)):
        if not story.get(k):
            errs.append(f"missing '{k}'")
    if len(story.get("title", "")) > 90:
        errs.append("title longer than 90 characters")
    extra = story.get("new_characters") or {}
    for cid, ch in extra.items():
        for p in PARTS:
            if p not in ch.get("parts", {}):
                errs.append(f"new character {cid} missing part {p}")
    known = {p.stem for p in (ROOT / "characters").glob("*.json")} | set(extra)
    retired = {p.stem for p in (ROOT / "characters" / "retired").glob("*.json")}
    used = {pl.get("id") for sc in story.get("scenes", []) for pl in sc.get("characters", [])}
    if story.get("date", "") >= "2026-11-14":
        for cid in sorted(used & retired - set(extra)):
            errs.append(f"'{cid}' has retired - use the current cast in characters/*.json")
    known |= retired
    if not story.get("chapter"):  # library chapters are never uploaded alone, so they need no thumbnail
        errs += thumbs.problems(story)
    words = 0
    for i, sc in enumerate(story.get("scenes", [])):
        tag = f"scene {i + 1}"
        if not sc.get("layers", {}).get("sky") and not sc.get("background"):
            errs.append(f"{tag}: needs a \"background\" description (or layers.sky)")
        for name, svg in sc.get("layers", {}).items():
            if name not in ("sky", "mid", "fore"):
                errs.append(f"{tag}: unknown layer '{name}'")
            _, warns = svgtools.sanitize(svg)
            for w in warns:
                errs.append(f"{tag}.{name}: {w} (not allowed)")
            if re.search(r"<text\b", svg):
                errs.append(f"{tag}.{name}: <text> in artwork is not allowed (captions are added automatically)")
            try:
                svgtools.render(svg, 192, 108)
            except Exception as e:
                errs.append(f"{tag}.{name}: SVG does not render: {e}")
        if sc.get("camera", "pan_right") not in CAMERAS:
            errs.append(f"{tag}: camera must be one of {sorted(CAMERAS)}")
        if sc.get("time_of_day", "day") not in TODS:
            errs.append(f"{tag}: time_of_day must be one of {sorted(TODS)}")
        if sc.get("particles", "none") not in PARTICLES:
            errs.append(f"{tag}: particles must be one of {sorted(PARTICLES)}")
        if sc.get("ambience", "none") not in sound.AMBIENCE_NAMES:
            errs.append(f"{tag}: ambience must be one of {sound.AMBIENCE_NAMES}")
        if sc.get("transition", "fade") not in TRANSITIONS:
            errs.append(f"{tag}: transition must be one of {sorted(TRANSITIONS)}")
        for ev in sc.get("sfx", []):
            if ev.get("name") not in sound.SFX_NAMES:
                errs.append(f"{tag}: sfx '{ev.get('name')}' must be one of {sound.SFX_NAMES}")
        for pl in sc.get("characters", []):
            if pl.get("id") not in known:
                errs.append(f"{tag}: unknown character '{pl.get('id')}'")
            if pl.get("action", "idle") not in ACTIONS:
                errs.append(f"{tag}: action '{pl.get('action')}' must be one of {sorted(ACTIONS)}")
            for a in pl.get("acts") or []:
                if a.get("do") not in ACTIONS:
                    errs.append(f"{tag}: acts 'do' '{a.get('do')}' must be one of {sorted(ACTIONS)}")
        for p in sc.get("props") or []:
            if p.get("id") not in PROPS or not isinstance(p.get("x"), (int, float)):
                errs.append(f"{tag}: each prop needs an x and an id from {sorted(PROPS)}")
        for pp in sc.get("popups", []):
            if not (pp.get("text") or pp.get("count") or pp.get("shape", "none") != "none"):
                errs.append(f"{tag}: popup needs text, count or shape")
            if pp.get("shape", "none") not in SHAPES:
                errs.append(f"{tag}: popup shape must be one of {sorted(SHAPES)}")
            if len(str(pp.get("text", ""))) > 14:
                errs.append(f"{tag}: popup text '{pp.get('text')}' is too long (max 14 chars; put more in 'sub')")
            if len(str(pp.get("sub", ""))) > 34:
                errs.append(f"{tag}: popup sub '{pp.get('sub')}' is too long (max 34 chars)")
            if int(pp.get("count", 0) or 0) > 10:
                errs.append(f"{tag}: popup count max is 10")
            if pp.get("sound") and pp["sound"] not in sound.SFX_NAMES:
                errs.append(f"{tag}: popup sound must be one of {sound.SFX_NAMES}")
        if not sc.get("narration"):
            errs.append(f"{tag}: needs narration lines")
        for ln in sc.get("narration", []):
            words += len(ln.get("text", "").split())
            if ln.get("speaker") and ln["speaker"] not in known:
                errs.append(f"{tag}: unknown speaker '{ln['speaker']}'")
            if ln.get("speaker") and ln["speaker"] not in {p.get("id") for p in sc.get("characters", [])}:
                errs.append(f"{tag}: speaker '{ln['speaker']}' talks but is not placed in the scene")
    mini = story.get("format") in ("mini", "short")
    if mini:
        n = sum(len(ln.get("text", "").split()) for sc in story.get("scenes", []) for ln in sc.get("narration", []))
        chapter = bool(story.get("chapter"))  # a library chapter for the long compilations (chapters/), 45-100 s
        if not 22 <= n <= (230 if chapter else 110):
            errs.append(f"Short has {n} words; keep it 30-90 words (~20-40 seconds)" if not chapter else
                        f"chapter has {n} words; keep it 80-220 words (~45-100 seconds)")
        if not 2 <= len(story.get("scenes", [])) <= (8 if chapter else 6):
            errs.append("a Short needs 2-6 scenes" if not chapter else "a chapter needs 2-8 scenes")
        if story.get("date", "") >= "2026-12-14":
            for i, sc in enumerate(story.get("scenes", [])):
                if not sc.get("background"):
                    errs.append(f"scene {i + 1}: add a \"background\" description (AI-painted background)")
                for pl in sc.get("characters", []):
                    xs = [pl["to_x"] if "to_x" in pl else pl.get("x", 960)]  # may walk or run in from outside
                    xs += [a["to_x"] for a in pl.get("acts") or [] if "to_x" in a and a.get("do") not in ("run", "walk")]
                    if any(not 690 <= x <= 1230 for x in xs):
                        errs.append(f"scene {i + 1}: {pl.get('id')} at x={xs} is outside the Short's picture "
                                    "(keep x between 690 and 1230)")
                for ln in sc.get("narration", []):
                    if not re.search(r"[\u0900-\u097F]", ln.get("text", "")):
                        errs.append(f"scene {i + 1}: write the line in Hindi (Devanagari): {ln.get('text', '')[:40]}")
        return errs
    scary = story.get("format") == "scary"  # Friday scary episode: a story, no learning topic or popups needed
    if not story.get("learning") and not scary:
        errs.append("missing 'learning' (what the episode teaches, e.g. 'counting to 5')")
    if not scary and not any(sc.get("popups") for sc in story.get("scenes", [])):
        errs.append("no learning popups: add 'popups' to at least 2 scenes")
    lines = [ln for sc in story.get("scenes", []) for ln in sc.get("narration", [])]
    if lines and story.get("date", "") >= "2026-12-02":
        spoken = sum(1 for ln in lines if ln.get("speaker"))
        if spoken / len(lines) < 0.55:
            errs.append(f"too much narration: only {spoken}/{len(lines)} lines are spoken by characters (need 60%+; "
                        "turn narrator lines into dialogue and reactions)")
        if sum(1 for ln in lines if ln.get("emotion")) < len(lines) * 0.4:
            errs.append("add an \"emotion\" to most character lines so the voices can act them")
    if story.get("date", "") >= "2026-12-08-2":  # Hinglish, hook-first, song-led format (STORY_SPEC "Channel format")
        for k in ("cold_open", "intro", "outro", "format"):
            if not story.get(k):
                errs.append(f"missing '{k}' (see 'Channel format' in STORY_SPEC.md)")
        if words > 420:
            errs.append(f"story is long ({words} words); the new format is 250-380 words (~2-3 minutes)")
        if story.get("date", "") < "2026-12-14" and any(re.search(r"[\u0900-\u097F]", ln.get("text", "")) for ln in lines):
            errs.append("Devanagari in narration: write Hindi in Roman script (the voices cannot read Devanagari)")
        if story.get("date", "") >= "2026-12-14" and any(not re.search(r"[\u0900-\u097F]", ln.get("text", ""))
                                                       for ln in lines):
            errs.append("write every line in Hindi (Devanagari script) - see 'Hindi Shorts-first' in STORY_SPEC.md")
    if words < 250:
        errs.append(f"story is short ({words} words); aim for 380-600 words (~3-4 minutes)")
    return errs


def contact_sheet(story: dict, out: Path):
    extra = story.get("new_characters") or {}
    ids = {pl["id"] for sc in story["scenes"] for pl in sc.get("characters", [])}
    chars = {c: rig.load_character(c, extra) for c in ids}
    W, H = 960, 540
    n = len(story["scenes"])
    cols = 2
    rows = (n + cols - 1) // cols
    sheet = Image.new("RGB", (cols * W + (cols + 1) * 12, rows * (H + 50) + 12), (30, 30, 36))
    d = ImageDraw.Draw(sheet)
    f = font(28, "SemiBold")
    for i, sc in enumerate(story["scenes"]):
        pops = [dict(sc["popups"][0], _t0=0.0, _t1=99.0)] if sc.get("popups") else []
        r = SceneRenderer(sc, chars, W, H, 24, 12, {}, {}, i, camera_override="still", popups=pops)
        img = r.frame(36).convert("RGB")
        x, y = 12 + (i % cols) * (W + 12), 12 + (i // cols) * (H + 50)
        sheet.paste(img, (x, y))
        cast = ", ".join(pl["id"] for pl in sc.get("characters", []))
        d.text((x + 6, y + H + 8), f"Scene {i + 1} · {sc.get('time_of_day', 'day')} · {cast}", font=f, fill=(230, 230, 230))
    sheet.save(out, quality=88)


def main():
    ep = Path(sys.argv[1])
    story = json.loads((ep / "story.json").read_text())
    errs = validate(story)
    if errs:
        print("PROBLEMS:")
        for e in errs:
            print(" -", e)
    else:
        print("story.json is valid")
    contact_sheet(story, ep / "preview.jpg")
    make_thumbnail(story, {c: rig.load_character(c, story.get("new_characters") or {})
                           for c in {pl["id"] for sc in story["scenes"] for pl in sc.get("characters", [])}},
                   load_config(), ep / "thumbnail.jpg")
    print(f"preview: {ep / 'preview.jpg'}\nthumbnail: {ep / 'thumbnail.jpg'}")
    sys.exit(1 if errs else 0)


if __name__ == "__main__":
    main()
