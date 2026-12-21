"""Video library: every finished video is kept as an asset of the GitHub release "library", so that the long
compilation videos (Mon/Wed funny, Fri scary, each under 6 minutes; see kidsvideo.compile) can be cut from them later.

Each saved video has a small record in data/library/<name>.json (one file per video, so parallel jobs never clash):
    {"name": "minis-2026-12-21-4", "folder": "minis/2026-12-21-4", "kind": "funny", "aspect": "9:16",
     "duration": 41.2, "title": "...", "chapter_title": "...", "series": "", "part": 0, "date": "2026-12-21",
     "url": "https://github.com/<repo>/releases/download/library/minis-2026-12-21-4.mp4"}

    python -m kidsvideo.library status          # minutes in the library per kind
    python -m kidsvideo.library pending         # folders that still need rendering for the library
    python -m kidsvideo.library render 270      # render pending folders for ~270 minutes (GitHub Actions)
"""
import json
import os
import re
import subprocess
import sys
import urllib.error
import urllib.request
from pathlib import Path

from . import ROOT

TAG = "library"
DIR = ROOT / "data" / "library"
BACKFILL = ROOT / "data" / "library_backfill.txt"


def name_of(folder: Path) -> str:
    folder = Path(folder).resolve()
    return f"{folder.parent.name}-{folder.name}"


def kind_of(story: dict) -> str:
    """funny | scary | learning (what kind of compilation a video can go into)."""
    if story.get("kind"):
        return story["kind"]
    st = (story.get("short_type") or "").lower()
    if st == "scary" or story.get("format") == "scary":
        return "scary"
    if st == "spooky-funny":
        return "spooky-funny"
    if story.get("format") in ("mini", "short"):
        return "funny" if st in ("twist", "gag", "funny", "moral", "") else "learning"
    return "learning"


def clean_title(title: str) -> str:
    """'Golu Kahan Gaya?! 🐐😢 Laddu Ki Galti | Funny Hindi Cartoon #shorts' -> 'Golu Kahan Gaya?! Laddu Ki Galti'"""
    t = title.split("|")[0]
    t = re.sub(r"#\w+", "", t)
    t = re.sub(r"[^\w\s\u0900-\u097F?!.,'&:-]", "", t)
    return re.sub(r"\s+", " ", t).strip()


def records() -> list[dict]:
    out = []
    for f in sorted(DIR.glob("*.json")):
        try:
            out.append(json.loads(f.read_text()))
        except Exception:
            pass
    return out


def has(folder) -> bool:
    return (DIR / f"{name_of(folder)}.json").exists()


def duration(path) -> float:
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)],
                       capture_output=True, text=True)
    try:
        return float(r.stdout.strip())
    except ValueError:
        return 0.0


# ---------------------------------------------------------------- GitHub release
def _api(method, url, data=None, ctype="application/json"):
    tok = os.environ.get("GITHUB_TOKEN", "").strip()
    if not tok:
        raise RuntimeError("GITHUB_TOKEN is not set")
    req = urllib.request.Request(url, data=data, method=method, headers={
        "Authorization": f"Bearer {tok}", "Accept": "application/vnd.github+json", "Content-Type": ctype,
        "X-GitHub-Api-Version": "2022-11-28"})
    with urllib.request.urlopen(req, timeout=600) as r:
        body = r.read()
        return json.loads(body) if body else {}


def _repo():
    return os.environ.get("GITHUB_REPOSITORY", "SAGARKanuru/kid_stories")


def _release() -> dict:
    base = f"https://api.github.com/repos/{_repo()}/releases"
    try:
        return _api("GET", f"{base}/tags/{TAG}")
    except urllib.error.HTTPError as e:
        if e.code != 404:
            raise
    return _api("POST", base, json.dumps({
        "tag_name": TAG, "name": "Video library",
        "body": "Rendered videos kept for the long compilation videos (made automatically).",
        "prerelease": True}).encode())


def save(folder, story: dict, video: Path) -> dict | None:
    """Upload the finished video to the release and write data/library/<name>.json. Never raises."""
    folder = Path(folder)
    try:
        if not video or not Path(video).exists():
            return None
        name = name_of(folder)
        rel = _release()
        for a in rel.get("assets", []):
            if a["name"] == f"{name}.mp4":
                _api("DELETE", f"https://api.github.com/repos/{_repo()}/releases/assets/{a['id']}")
        up = rel["upload_url"].split("{")[0] + f"?name={name}.mp4"
        asset = _api("POST", up, Path(video).read_bytes(), "video/mp4")
        rec = {"name": name, "folder": str(folder.resolve().relative_to(ROOT)), "kind": kind_of(story),
               "aspect": "9:16" if story.get("format") in ("mini", "short") else "16:9",
               "duration": round(duration(video), 2), "title": story.get("title", ""),
               "chapter_title": story.get("chapter_title") or clean_title(story.get("title", "")),
               "series": story.get("series", ""), "part": int(story.get("part", 0) or 0),
               "date": str(story.get("date", folder.name))[:10], "url": asset["browser_download_url"]}
        DIR.mkdir(parents=True, exist_ok=True)
        (DIR / f"{name}.json").write_text(json.dumps(rec, indent=1, ensure_ascii=False) + "\n")
        print(f"  saved to the video library: {name} ({rec['kind']}, {rec['duration']:.0f}s)")
        return rec
    except Exception as e:
        print(f"::warning title=Video library::could not save {folder}: {type(e).__name__}: {str(e)[:300]}")
        return None


def fetch(rec: dict, dest: Path) -> Path:
    dest = Path(dest)
    if not dest.exists():
        req = urllib.request.Request(rec["url"], headers={"User-Agent": "kidsvideo"})
        with urllib.request.urlopen(req, timeout=900) as r, open(dest, "wb") as f:
            while True:
                b = r.read(1 << 20)
                if not b:
                    break
                f.write(b)
    return dest


# ---------------------------------------------------------------- what still needs rendering
def pending() -> list[Path]:
    """chapters/* not in the library yet, then older folders listed in data/library_backfill.txt."""
    out = [p.parent for p in sorted((ROOT / "chapters").glob("*/story.json")) if not has(p.parent)]
    if BACKFILL.exists():
        for line in BACKFILL.read_text().splitlines():
            line = line.split("#")[0].strip()
            if line and (ROOT / line / "story.json").exists() and not has(ROOT / line):
                out.append(ROOT / line)
    return out


def minutes_by_kind() -> dict:
    tot = {}
    for r in records():
        tot[r["kind"]] = tot.get(r["kind"], 0) + r["duration"] / 60
    return {k: round(v, 1) for k, v in sorted(tot.items())}


def _dispatch(workflow: str):
    try:
        _api("POST", f"https://api.github.com/repos/{_repo()}/actions/workflows/{workflow}/dispatches",
             json.dumps({"ref": "main"}).encode())
        print(f"started {workflow}")
    except Exception as e:
        print(f"::warning::could not start {workflow}: {str(e)[:200]}")


def render_pending(budget_min: float = 270):
    """Render chapters/ and backfill folders (no YouTube upload) and keep them in the library."""
    import time
    from .check import validate
    from .render import render_episode
    from .run import commit_files
    t0, done = time.time(), 0
    todo = pending()
    print(f"{len(todo)} folder(s) to render for the video library")
    for folder in todo:
        if (time.time() - t0) / 60 > budget_min:
            print("time is up for this run; the rest continues in the next run")
            if os.environ.get("GITHUB_ACTIONS") == "true":
                _dispatch("library.yml")
            break
        story = json.loads((folder / "story.json").read_text())
        hard = [e for e in validate(story) if not e.startswith(("thumbnail:", "story is short", "missing 'learning'",
                                                                "no learning popups", "too much narration"))]
        if hard:
            print(f"::warning title=Library {folder.name}::" + "; ".join(hard)[:300])
            continue
        print(f"▶ Library: {folder.relative_to(ROOT)}: {story.get('title', '')}")
        try:
            meta = render_episode(folder)
        except Exception as e:
            print(f"::error title=Library {folder.name} failed::{type(e).__name__}: {str(e)[:300]}")
            continue
        video = meta.get("short") if story.get("format") in ("mini", "short") else meta.get("video")
        if save(folder, story, Path(video) if video else None):
            commit_files([DIR], f"Video library: {name_of(folder)} [skip ci]")
            done += 1
    print(f"rendered {done} video(s) for the library")
    if done and os.environ.get("GITHUB_ACTIONS") == "true" and any(
            not (f.parent / "upload.json").exists() for f in (ROOT / "compilations").glob("*/compilation.json")):
        _dispatch("render-and-upload.yml")  # a compilation may be waiting for these videos


def main():
    cmd = sys.argv[1] if len(sys.argv) > 1 else "status"
    if cmd == "status":
        print("Minutes in the video library:", minutes_by_kind() or "none yet")
        unused = {}
        used = set()
        for f in (ROOT / "compilations").glob("*/compilation.json"):
            if (f.parent / "upload.json").exists():
                used |= set(json.loads((f.parent / "build_items.json").read_text())
                            if (f.parent / "build_items.json").exists() else [])
        for r in records():
            if r["name"] not in used:
                unused[r["kind"]] = unused.get(r["kind"], 0) + r["duration"] / 60
        print("Never used in a compilation yet:", {k: round(v, 1) for k, v in unused.items()} or "none")
        print("Waiting to be rendered for the library:", [str(p.relative_to(ROOT)) for p in pending()])
    elif cmd == "render":
        render_pending(float(sys.argv[2]) if len(sys.argv) > 2 else 270)
    elif cmd == "pending":
        for p in pending():
            print(p.relative_to(ROOT))


if __name__ == "__main__":
    main()
