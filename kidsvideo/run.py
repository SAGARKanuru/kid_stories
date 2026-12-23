"""Render (and optionally upload) every episode that hasn't been uploaded yet.

    python -m kidsvideo.run                      # render + upload all pending episodes
    python -m kidsvideo.run --no-upload          # render only
    python -m kidsvideo.run --episode episodes/2026-10-07
"""
import argparse
import json
import os
import subprocess
import sys
from pathlib import Path

from . import ROOT
from .check import validate
from .render import load_config, render_episode


def pending_episodes():
    eps = sorted(p.parent for p in (ROOT / "episodes").glob("*/story.json"))
    return [e for e in eps if not (e / "upload.json").exists()]


def record_history(ep: Path, story: dict, info: dict | None):
    path = ROOT / "data" / "history.json"
    hist = json.loads(path.read_text()) if path.exists() else []
    hist.append({"date": story.get("date", ep.name), "title": story["title"], "theme": story.get("theme", ""), "learning": story.get("learning", ""),
                 "moral": story["moral"], "cast": sorted({pl["id"] for sc in story["scenes"] for pl in sc.get("characters", [])}),
                 "summary": story["description"], "video": (info or {}).get("url")})
    path.write_text(json.dumps(hist, indent=1))


def commit_record(ep: Path):
    """Save the upload record to the repo right away, so a later timeout can never cause a re-upload."""
    if os.environ.get("GITHUB_ACTIONS") != "true":
        return
    run = lambda *a: subprocess.run(["git", *a], cwd=ROOT, capture_output=True, text=True)
    run("config", "user.name", "kids-story-bot")
    run("config", "user.email", "kids-story-bot@users.noreply.github.com")
    run("add", "data/history.json", str(ep / "upload.json"))
    if run("diff", "--cached", "--quiet").returncode == 0:
        return
    run("commit", "-m", f"Record uploaded episode {ep.name} [skip ci]")
    err = ""
    for i in range(5):
        r = run("push", "origin", "HEAD:main")
        if r.returncode == 0:
            return
        err = (r.stderr or r.stdout)[-300:]
        p = run("pull", "--rebase", "--autostash", "-q", "origin", "main")
        if p.returncode != 0:
            err += " | " + (p.stderr or p.stdout)[-300:]
            run("rebase", "--abort")
        import time
        time.sleep(3 * (i + 1))
    print(f"::warning::could not push the upload record for {ep.name}: {err}")


def commit_files(paths: list, message: str):
    if os.environ.get("GITHUB_ACTIONS") != "true":
        return
    run = lambda *a: subprocess.run(["git", *a], cwd=ROOT, capture_output=True, text=True)
    run("config", "user.name", "kids-story-bot")
    run("config", "user.email", "kids-story-bot@users.noreply.github.com")
    run("add", *[str(p) for p in paths])
    if run("diff", "--cached", "--quiet").returncode == 0:
        return
    run("commit", "-m", message)
    for i in range(5):
        if run("push", "origin", "HEAD:main").returncode == 0:
            return
        if run("pull", "--rebase", "--autostash", "-q", "origin", "main").returncode != 0:
            run("rebase", "--abort")
        import time
        time.sleep(3 * (i + 1))
    print(f"::warning::could not push: {message}")


def add_short(ep: Path, story: dict, cfg: dict, info: dict):
    """Upload the episode's Short and note it in upload.json. A failed Short never fails the episode."""
    from .upload import upload_short, UploadLimit
    try:
        sh = upload_short(ep, story, cfg, info["url"])
        info["short"] = sh
        (ep / "upload.json").write_text(json.dumps(info, indent=2))
        commit_record(ep)
    except UploadLimit:
        print(f"::warning title=YouTube daily limit::Short for {ep.name} will upload on the next run.")
    except Exception as e:
        print(f"::warning title={ep.name} Short failed::{str(e)[:300]}")


def _old_story(date: str):
    """story.json of an episode, from the repo or (if its folder was deleted) from git history."""
    p = ROOT / "episodes" / date / "story.json"
    if p.exists():
        return json.loads(p.read_text())
    if not load_config()["youtube"].get("shorts_backfill_from_history", False):
        return None  # only episodes whose folder is still in the repo
    rel = f"episodes/{date}/story.json"
    git = lambda *a: subprocess.run(["git", *a], cwd=ROOT, capture_output=True, text=True)
    sha = git("rev-list", "-n", "1", "HEAD", "--", rel).stdout.strip()
    if not sha:
        return None
    r = git("show", f"{sha}^:{rel}")
    return json.loads(r.stdout) if r.returncode == 0 and r.stdout else None


def backfill_shorts(cfg, limit: int) -> int:
    """Make and upload Shorts for older episodes that don't have one yet, newest first, `limit` per run.
    Progress is kept in data/shorts.json (and in the episode's upload.json when its folder still exists)."""
    import shutil
    from .upload import UploadLimit, upload_short
    hist_path, state_path = ROOT / "data" / "history.json", ROOT / "data" / "shorts.json"
    hist = json.loads(hist_path.read_text()) if hist_path.exists() else []
    state = json.loads(state_path.read_text()) if state_path.exists() else {}
    made = 0
    for h in sorted(hist, key=lambda x: x.get("date", ""), reverse=True):
        if made >= limit:
            break
        date, url = h.get("date", ""), h.get("video")
        if not url or (date in state and not state[date].get("retry")):
            continue
        up = ROOT / "episodes" / date / "upload.json"
        if up.exists() and json.loads(up.read_text()).get("short"):
            continue
        story = _old_story(date)
        if not story:
            continue  # not available (folder deleted); can be switched on later
        work = ROOT / "backfill" / date
        work.mkdir(parents=True, exist_ok=True)
        (work / "story.json").write_text(json.dumps(story))
        print(f"▶ Making the Short for {date}: {story['title']}")
        try:
            meta = render_episode(work)
            if not meta.get("short"):
                raise RuntimeError("no Short was produced")
            sh = upload_short(work, story, cfg, url)
            sh["full"] = url
            state[date] = sh
            if up.exists():
                info = json.loads(up.read_text())
                info["short"] = sh
                up.write_text(json.dumps(info, indent=2))
            made += 1
        except UploadLimit:
            print("::warning title=YouTube daily limit::More Shorts will upload on the next run.")
            break
        except Exception as e:
            print(f"::warning title={date} Short failed::{str(e)[:300]}")
            state[date] = {"failed": str(e)[:200], "retry": True}
        finally:
            shutil.rmtree(work, ignore_errors=True)
            state_path.write_text(json.dumps(state, indent=1, sort_keys=True))
            commit_files([state_path] + ([up] if up.exists() else []), f"Short for {date} [skip ci]")
    left = sum(1 for h in hist if h.get("video") and (ROOT / "episodes" / h["date"] / "story.json").exists()
               and (h.get("date") not in state or state[h["date"]].get("retry"))
               and not ((ROOT / "episodes" / h["date"] / "upload.json").exists()
                        and json.loads((ROOT / "episodes" / h["date"] / "upload.json").read_text()).get("short")))
    print(f"Shorts backfill: {made} made this run, {left} older episodes still to go")
    return made


def uploads_today() -> int:
    """Episodes uploaded today (India time), from their upload.json files."""
    from datetime import datetime, timedelta, timezone
    ist = timezone(timedelta(hours=5, minutes=30))
    today = datetime.now(ist).date()
    n = 0
    for f in (ROOT / "episodes").glob("*/upload.json"):
        try:
            at = json.loads(f.read_text()).get("uploaded_at", "")
            if at and datetime.fromisoformat(at.replace("Z", "+00:00")).astimezone(ist).date() == today:
                n += 1
        except Exception:
            pass
    return n


def pending_shorts(cfg) -> list:
    """Episodes already on YouTube (since shorts were switched on) that still have no Short."""
    since = str(cfg["youtube"].get("shorts_from", "9999"))
    out = []
    for f in sorted((ROOT / "episodes").glob("*/upload.json")):
        ep = f.parent
        try:
            info = json.loads(f.read_text())
        except Exception:
            continue
        if ep.name >= since and not info.get("short") and info.get("url"):
            out.append(ep)
    return out


def next_short_slot(cfg) -> str | None:
    """Next free publish time from youtube.minis_publish_at (India time), skipping slots already booked."""
    from datetime import datetime, timedelta, timezone
    slots = cfg["youtube"].get("minis_publish_at") or []
    if not slots:
        return None
    ist = timezone(timedelta(hours=5, minutes=30))
    booked = set()
    for u in (ROOT / "minis").glob("*/upload.json"):
        pa = json.loads(u.read_text()).get("publish_at")
        if pa:
            booked.add(datetime.fromisoformat(pa.replace("Z", "+00:00")).astimezone(ist).strftime("%Y-%m-%d %H:%M"))
    now = datetime.now(ist)
    day = now.date()
    for _ in range(30):
        for hm in sorted(slots):
            h, m = (int(x) for x in hm.split(":"))
            t = datetime(day.year, day.month, day.day, h, m, tzinfo=ist)
            if t - now >= timedelta(minutes=20) and t.strftime("%Y-%m-%d %H:%M") not in booked:
                return t.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        day += timedelta(days=1)
    return None


def process_minis(cfg, upload: bool, limit: int = 1) -> int:
    """30-second narrated story Shorts in minis/<date>/story.json ("format": "mini"): render, upload the Short only."""
    done = 0
    in_library = set()
    if not upload:  # uploads off: render each Short into the library once, never again on later runs
        from . import library
        in_library = {r.get("folder") for r in library.records()}
    for m in sorted((ROOT / "minis").glob("*/story.json")):
        ep = m.parent
        if (ep / "upload.json").exists() or done >= limit:
            continue
        if str(ep.resolve().relative_to(ROOT)) in in_library:
            continue
        story = json.loads(m.read_text())
        if story.get("format") not in ("mini", "short"):
            story["format"] = "mini"
        errs = validate(story)
        if errs:
            print(f"::warning title=Mini story {ep.name}::" + "; ".join(errs)[:400])
        print(f"▶ Mini story Short {ep.name}: {story['title']}")
        try:
            meta = render_episode(ep)
            if not meta.get("short"):
                raise RuntimeError("no Short was made")
            from . import library
            library.save(ep, story, Path(meta["short"]))
            commit_files([library.DIR], f"Video library: {ep.name} [skip ci]")
            if upload:
                from .upload import upload_short
                info = upload_short(ep, story, cfg, None, next_short_slot(cfg))
                (ep / "upload.json").write_text(json.dumps(info, indent=2))
                commit_files([ep / "upload.json"], f"Uploaded mini story {ep.name} [skip ci]")
            done += 1
        except Exception as e:
            if type(e).__name__ == "UploadLimit":
                print("::warning title=YouTube daily limit::mini story Short will upload on the next run")
                break
            print(f"::error title=Mini story {ep.name} failed::{type(e).__name__}: {str(e)[:400]}")
    return done


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--episode", help="episode folder (default: all pending in episodes/)")
    ap.add_argument("--no-upload", action="store_true")
    ap.add_argument("--max", type=int, default=int(os.environ.get("MAX_EPISODES", "3")),
                    help="most episodes to render+upload in one run (each = video + Short; YouTube allows ~6 uploads a day)")
    args = ap.parse_args()

    cfg = load_config()
    if not cfg["youtube"].get("upload", True):
        print("::notice title=Uploads are off::youtube.upload is false in config.yaml - rendering only, nothing goes to YouTube")
        args.no_upload = True
    eps =[Path(args.episode)] if args.episode else pending_episodes()[::-1]  # newest first, then the backlog
    # Channel rule: at most `videos_per_day` episodes (each = 1 video + its own Short) go up per India calendar day.
    per_day = int(cfg["youtube"].get("videos_per_day", 1))
    if not args.no_upload and not args.episode:
        left_today = per_day - uploads_today()
        if left_today <= 0:
            print(f"Daily limit reached ({per_day} video a day, India time): new episodes wait for tomorrow's run")
        args.max = max(0, min(args.max, left_today))
    summary = []
    failed = False
    rendered = 0
    if not args.no_upload and cfg["youtube"].get("delete_duplicates"):
        from .upload import remove_duplicates
        protect = set()
        for f in (ROOT / "episodes").glob("*/upload.json"):
            try:
                protect.add(json.loads(f.read_text())["video_id"])
            except Exception:
                pass
        titles = set()
        for f in (ROOT / "episodes").glob("*/story.json"):
            try:
                titles.add(json.loads(f.read_text())["title"][:100])
            except Exception:
                pass
        hist = ROOT / "data" / "history.json"
        if hist.exists():
            titles |= {h["title"][:100] for h in json.loads(hist.read_text()) if h.get("title")}
        try:
            gone = remove_duplicates(protect, titles)
            if gone:
                print(f"Removed {len(gone)} duplicate video(s) from the channel")
        except Exception as e:
            print(f"::warning::duplicate clean-up skipped: {str(e)[:200]}")
    for ep in eps:
        if not args.no_upload and not args.episode:
            from .upload import already_uploaded
            story = json.loads((ep / "story.json").read_text())
            try:
                found = already_uploaded(story)
            except Exception as e:
                print(f"::warning::could not check the channel for '{story['title']}': {str(e)[:200]}")
                found = None
            if found:
                (ep / "upload.json").write_text(json.dumps(found, indent=2))
                record_history(ep, story, found)
                commit_record(ep)
                print(f"✓ {ep.name} is already on YouTube ({found['url']}); recorded, not uploaded again")
                summary.append(f"| {ep.name} | {story['title']} | - | {found['url']} (already there) |")
                continue
        if rendered >= args.max:
            print(f"… {ep.name} left for the next run (limit {args.max} per run)")
            continue
        story = json.loads((ep / "story.json").read_text())
        errs = validate(story)
        soft = ("story is short", "missing 'learning'", "no learning popups", "too much narration", "add an \"emotion\"",
                "thumbnail:")
        hard = [e for e in errs if not e.startswith(soft)]
        if hard:
            print(f"✗ {ep.name}: story.json has problems:\n  - " + "\n  - ".join(hard))
            failed = True
            continue
        print(f"▶ Rendering {ep.name}: {story['title']}")
        stage = "render"
        try:
            meta = render_episode(ep)
            print(f"  video ready: {meta['duration']:.0f}s")
            from . import library
            library.save(ep, story, Path(meta["video"]))
            commit_files([library.DIR], f"Video library: {ep.name} [skip ci]")
            info = None
            if not args.no_upload:
                stage = "upload"
                from .upload import upload
                info = upload(ep, story, cfg)
                record_history(ep, story, info)
                commit_record(ep)
                if meta.get("short"):
                    add_short(ep, story, cfg, info)
            rendered += 1
        except BaseException as e:
            if type(e).__name__ == "UploadLimit":
                print(f"::warning title=YouTube daily limit::YouTube won't take more uploads today ({str(e)[:200]}). "
                      "The rest will upload on the next run.")
                break  # show the reason on the GitHub run page, then fail the run
            import traceback
            tb = traceback.format_exc().strip().splitlines()
            where = next((l.strip() for l in reversed(tb) if l.strip().startswith("File")), "")
            print(f"::error title={ep.name} {stage} failed::{type(e).__name__}: {str(e)[:500]} | {where}")
            raise
        summary.append(f"| {ep.name} | {story['title']} | {meta['duration']:.0f}s | {(info or {}).get('url', 'not uploaded')} |")
    shorts_made = 0
    if not args.episode and cfg["youtube"].get("minis", False):
        shorts_made += process_minis(cfg, upload=not args.no_upload,
                                     limit=int(cfg["youtube"].get("minis_per_run", 1)))
    if not args.episode and (cfg.get("compilations") or {}).get("enabled", True) and cfg["youtube"].get("upload", True):
        from .compile import process as compilations
        compilations(cfg, upload=not args.no_upload)
    if not args.episode and cfg["youtube"].get("realistic", {}).get("enabled", False):
        from .clips import process as realistic
        shorts_made += realistic(cfg, upload=not args.no_upload)
    backfill = int(cfg["youtube"].get("shorts_backfill_per_run", 0))
    if not args.no_upload and not args.episode and cfg["youtube"].get("shorts") and backfill > 0:
        shorts_made += backfill_shorts(cfg, backfill)
    if not args.no_upload and not args.episode and cfg["youtube"].get("playlists", True):
        from .playlists import sync
        budget = int(cfg["youtube"].get("playlist_adds_per_run", 100))
        try:
            uploads = 2 * len(summary) + shorts_made  # each upload uses ~1,650 of YouTube's ~10,000 daily units
            sync(max(5, min(budget, (9000 - 1650 * uploads) // 50)))
        except Exception as e:
            print(f"::warning::playlists not updated this run: {str(e)[:300]}")
        commit_files([ROOT / "data" / "playlists.json"], "Update playlist progress [skip ci]")
    if not args.no_upload and not args.episode:
        from . import thumbs
        try:
            changed = thumbs.sync()
            if changed:
                commit_files(changed, "Set designed thumbnails [skip ci]")
        except Exception as e:
            print(f"::warning title=Thumbnails::not updated this run: {str(e)[:300]}")
    if os.environ.get("GITHUB_STEP_SUMMARY") and summary:
        with open(os.environ["GITHUB_STEP_SUMMARY"], "a") as f:
            f.write("| Episode | Title | Length | YouTube |\n|---|---|---|---|\n" + "\n".join(summary) + "\n")
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
