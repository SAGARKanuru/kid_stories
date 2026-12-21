"""Long compilation videos cut from the video library (kidsvideo.library):
Monday + Wednesday = funny video, Friday = scary video, each 4-6 minutes (always under 6 minutes).

The daily writer puts a plan in compilations/<date>/compilation.json:
    {"date": "2026-12-25", "kind": "scary", "minutes": 5.5,
     "title": "Purani Haveli Ka Raaz 👻 Poori Kahani | Scary Hindi Story",
     "description": "...", "tags": [...], "thumbnail": {... like a Short's, see STORY_SPEC.md ...},
     "items": ["chapters/2026-12-25-scary-01", "chapters/2026-12-25-scary-02", ...]}   # optional, in this order
After the listed items it fills up with library videos of the same kind (never used ones first, newest first,
then the least recently used favourites) until "minutes" is reached.

    python -m kidsvideo.compile check compilations/2026-12-25       # validate + draw thumbnail.jpg
    python -m kidsvideo.compile build compilations/2026-12-25 [--no-upload]
"""
import json
import subprocess
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

from . import ROOT, library, thumbs

KINDS = {"funny": ["funny"], "scary": ["scary", "spooky-funny"]}
CARD_S, INTRO_S, OUTRO_S = 2.0, 3.0, 4.0
MAX_S = 355  # owner's rule: every long video stays under 6 minutes
W, H, FPS = 1920, 1080, 24
ENC = ["-c:v", "libx264", "-preset", "veryfast", "-crf", "21", "-pix_fmt", "yuv420p", "-r", str(FPS),
       "-c:a", "aac", "-b:a", "160k", "-ar", "48000", "-ac", "2"]


def ist_today():
    return datetime.now(timezone(timedelta(hours=5, minutes=30))).strftime("%Y-%m-%d")


def as_story(plan: dict) -> dict:
    """A story-like dict for thumbs.make / upload.upload."""
    t = plan.get("thumbnail") or {}
    return {"date": plan["date"], "title": plan["title"], "description": plan.get("description", ""), "moral": "",
            "tags": plan.get("tags", []), "thumbnail": t, "format": "compilation",
            "scenes": [{"characters": [{"id": t.get("hero", "laddu"), "height": 420}]}]}


def problems(plan: dict) -> list[str]:
    errs = []
    for k in ("date", "kind", "title", "description", "tags", "thumbnail"):
        if not plan.get(k):
            errs.append(f"missing '{k}'")
    if plan.get("kind") not in KINDS:
        errs.append(f"kind must be one of {sorted(KINDS)}")
    if len(plan.get("title", "")) > 100:
        errs.append("title longer than 100 characters")
    if not 3 <= float(plan.get("minutes", 5.5)) <= 5.9:
        errs.append("minutes must be 3-5.9 (long videos stay under 6 minutes)")
    for it in plan.get("items", []):
        if not (ROOT / it / "story.json").exists():
            errs.append(f"item '{it}' has no story.json")
    errs += thumbs.problems(as_story(plan))
    return errs


# ---------------------------------------------------------------- choosing the videos
def choose(plan: dict, folder: Path) -> tuple[list[dict], list[str]]:
    """Library records in play order, plus the listed items that are not rendered yet."""
    recs = {r["folder"]: r for r in library.records()}
    target = min(float(plan.get("minutes", 5.5)) * 60, MAX_S)
    room = MAX_S - INTRO_S - OUTRO_S
    picked, missing, total = [], [], 0.0
    for it in plan.get("items", []):
        r = recs.get(it.rstrip("/"))
        if r and total + r["duration"] + CARD_S > room:
            print(f"  '{it}' left out: the video would be 6 minutes or longer")
        elif r:
            picked.append(r)
            total += r["duration"] + CARD_S
        else:
            missing.append(it)
    last_used = {}
    for f in sorted((ROOT / "compilations").glob("*/build_items.json")):
        if f.parent == folder:
            continue
        for n in json.loads(f.read_text()):
            last_used[n] = f.parent.name
    pool = [r for r in recs.values() if r["kind"] in KINDS[plan["kind"]] and r not in picked]
    fresh = sorted([r for r in pool if r["name"] not in last_used],
                   key=lambda r: (-int(r["date"].replace("-", "")[:8] or 0), r.get("series", ""), r.get("part", 0), r["name"]))
    old = sorted([r for r in pool if r["name"] in last_used], key=lambda r: (last_used[r["name"]], r["name"]))
    for r in fresh + old:
        if total >= target - 20:
            break
        if total + r["duration"] + CARD_S > min(target + 30, room):
            continue
        picked.append(r)
        total += r["duration"] + CARD_S
    return picked, missing


# ---------------------------------------------------------------- pictures and clips
def _bg(colors):
    """The thumbnail's strong colour in the middle, fading to a much darker edge (white words stay readable)."""
    c0 = tuple(int(colors[1][i:i + 2], 16) for i in (1, 3, 5))
    c1 = tuple(int(v * 0.35) for v in c0)
    img = Image.new("RGB", (W, H), c1)
    glow = Image.new("L", (W, H), 0)
    ImageDraw.Draw(glow).ellipse((W * 0.15, -H * 0.2, W * 0.85, H * 1.2), fill=255)
    img.paste(Image.new("RGB", (W, H), c0), mask=glow.filter(ImageFilter.GaussianBlur(220)))
    return img.convert("RGBA")


def card(text: str, sub: str, colors, out: Path, dark=False):
    from .render import text_block
    img = _bg(colors)
    big = text_block(text, W - 360, 170, stroke=(20, 10, 40) if dark else (52, 30, 90))
    img.alpha_composite(big, ((W - big.width) // 2, (H - big.height) // 2 - (60 if sub else 0)))
    if sub:
        s = text_block(sub, W - 400, 84, fill=(255, 226, 92), stroke=(30, 20, 50))
        img.alpha_composite(s, ((W - s.width) // 2, (H + big.height) // 2 - 20))
    img.convert("RGB").save(out, quality=92)
    return out


def still_clip(png: Path, secs: float, out: Path):
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-loop", "1", "-t", f"{secs}", "-i", str(png),
                    "-f", "lavfi", "-t", f"{secs}", "-i", "anullsrc=r=48000:cl=stereo",
                    "-vf", f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},"
                           f"fade=t=in:st=0:d=0.3,fade=t=out:st={secs - 0.3:.2f}:d=0.3,setsar=1",
                    "-shortest", *ENC, str(out)], check=True)
    return out


def normalise(src: Path, aspect: str, out: Path):
    """Any library video -> 1920x1080; a 9:16 Short sits in the middle of a blurred copy of itself."""
    if aspect == "9:16":
        vf = (f"[0:v]split[a][b];[a]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},"
              f"boxblur=40:4,eq=brightness=-0.10:saturation=1.15[bg];[b]scale=-2:{H}[fg];"
              f"[bg][fg]overlay=(W-w)/2:0,setsar=1[v]")
    else:
        vf = f"[0:v]scale={W}:{H}:force_original_aspect_ratio=decrease,pad={W}:{H}:(ow-iw)/2:(oh-ih)/2,setsar=1[v]"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(src), "-filter_complex", vf, "-map", "[v]", "-map", "0:a",
                    *ENC, str(out)], check=True)
    return out


def _ts(s):
    s = int(s)
    return f"{s // 3600}:{s % 3600 // 60:02d}:{s % 60:02d}" if s >= 3600 else f"{s // 60}:{s % 60:02d}"


def build(folder: Path, upload: bool = True, cfg=None) -> dict | None:
    from .render import load_config
    cfg = cfg or load_config()
    folder = Path(folder)
    plan = json.loads((folder / "compilation.json").read_text())
    errs = problems(plan)
    if errs:
        print(f"::error title=Compilation {folder.name}::" + "; ".join(errs)[:400])
        return None
    picked, missing = choose(plan, folder)
    total = sum(r["duration"] + CARD_S for r in picked) + INTRO_S + OUTRO_S
    need = float((cfg.get("compilations") or {}).get("min_minutes", 4)) * 60
    if missing and plan.get("date", "") >= ist_today():
        print(f"… compilation {folder.name} waits: {len(missing)} listed videos are still being rendered")
        return None
    if total < min(need, float(plan.get("minutes", 5.5)) * 60 * 0.8):
        print(f"::warning title=Compilation {folder.name} waits::only {total / 60:.1f} min of {plan['kind']} videos in "
              f"the library (needs {need / 60:.0f}); it uploads as soon as there is enough")
        return None
    print(f"▶ Compilation {folder.name}: {plan['title']} ({len(picked)} videos, {total / 60:.1f} min)")
    work = folder / "build"
    work.mkdir(exist_ok=True)
    story = as_story(plan)
    thumbs.make(story, folder / "thumbnail.jpg", vertical=False)
    colors = plan["thumbnail"].get("colors") or ["#FFE680", "#7A2FD0"]
    dark = plan["kind"] == "scary"
    parts, chapters, t = [], [], 0.0
    parts.append(still_clip(folder / "thumbnail.jpg", INTRO_S, work / "intro.mp4"))
    t += INTRO_S
    for i, r in enumerate(picked, 1):
        title = r.get("chapter_title") or library.clean_title(r["title"])
        label = f"भाग {r['part']}" if r.get("series") and r.get("part") else f"कहानी {i}"
        chapters.append((0.0 if i == 1 else t, f"{label}: {title}"))
        parts.append(still_clip(card(label, title, colors, work / f"card{i}.png", dark), CARD_S, work / f"card{i}.mp4"))
        src = library.fetch(r, work / f"src{i}.mp4")
        parts.append(normalise(src, r.get("aspect", "9:16"), work / f"part{i}.mp4"))
        t += CARD_S + library.duration(work / f"part{i}.mp4")
        src.unlink(missing_ok=True)
    outro = card("सब्सक्राइब करो!", "हर दिन नई कहानी... कल फिर मिलेंगे!", colors, work / "outro.png", dark)
    parts.append(still_clip(outro, OUTRO_S, work / "outro.mp4"))
    (work / "list.txt").write_text("".join(f"file '{p.resolve()}'\n" for p in parts))
    out = folder / "video.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(work / "list.txt"),
                    "-c", "copy", "-movflags", "+faststart", str(out)], check=True)
    dur = library.duration(out)
    print(f"  compilation ready: {dur / 60:.1f} min")
    chap = "\n".join(f"{_ts(s)} {name}" for s, name in chapters)
    story["description"] = f"{plan['description']}\n\n⏱️ कहानियाँ:\n{chap}"
    (folder / "build_items.json").write_text(json.dumps([r["name"] for r in picked], indent=1))
    info = None
    if upload:
        from .upload import upload as yt_upload
        info = yt_upload(folder, story, cfg)
        info["duration"] = round(dur, 1)
        (folder / "upload.json").write_text(json.dumps(info, indent=2))
    return info or {"video": str(out), "duration": dur}


def pending() -> list[Path]:
    today = ist_today()
    return [f.parent for f in sorted((ROOT / "compilations").glob("*/compilation.json"))
            if not (f.parent / "upload.json").exists() and f.parent.name <= today]


def process(cfg, upload: bool) -> int:
    from .run import commit_files
    done = 0
    for folder in pending():
        try:
            info = build(folder, upload, cfg)
        except Exception as e:
            if type(e).__name__ == "UploadLimit":
                print("::warning title=YouTube daily limit::the compilation will upload on the next run")
                break
            print(f"::error title=Compilation {folder.name} failed::{type(e).__name__}: {str(e)[:400]}")
            continue
        if info and upload:
            commit_files([folder / "upload.json", folder / "build_items.json", folder / "thumbnail.jpg"],
                         f"Uploaded compilation {folder.name} [skip ci]")
            done += 1
            break  # one long video per run
    return done


def main():
    cmd, folder = sys.argv[1], Path(sys.argv[2])
    plan = json.loads((folder / "compilation.json").read_text())
    if cmd == "check":
        errs = problems(plan)
        print("PROBLEMS:\n - " + "\n - ".join(errs) if errs else "compilation.json is valid")
        thumbs.make(as_story(plan), folder / "thumbnail.jpg", vertical=False)
        picked, missing = choose(plan, folder)
        mins = sum(r["duration"] + CARD_S for r in picked) / 60
        print(f"library now gives {len(picked)} videos, {mins:.1f} min (target {plan.get('minutes', 5.5)}, always < 6);"
              f" not rendered yet: {missing or 'none'}")
        print(f"thumbnail: {folder / 'thumbnail.jpg'}")
        sys.exit(1 if errs else 0)
    elif cmd == "build":
        build(folder, upload="--no-upload" not in sys.argv)


if __name__ == "__main__":
    main()
