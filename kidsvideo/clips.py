"""Realistic Shorts from AI video clips you make yourself (Dreamina / Seedance, Google Flow / Veo, ...).

Each folder clips/<name>/ holds a short.json (written by the daily task, with a prompt per scene) and the clips
you upload into it (1.mp4, 2.mp4, ... - any .mp4/.mov/.webm, matched to scenes in file-name order).
When every scene has its clip, the pipeline adds voices, captions, a title and music, makes a 1080x1920 Short
and uploads it.

    python -m kidsvideo.clips clips/2026-12-03 --no-upload     # build clips/2026-12-03/short.mp4 only
"""
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

from . import ROOT, sound
from .render import font, load_config

W, H, FPS = 1080, 1920, 30
VIDEO_EXT = (".mp4", ".mov", ".webm", ".m4v", ".mkv")


def _videos(folder: Path) -> list[Path]:
    return sorted([p for p in folder.iterdir() if p.suffix.lower() in VIDEO_EXT and p.name != "short.mp4"],
                  key=lambda p: (len(p.stem), p.stem))


def _duration(p: Path) -> float:
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(p)],
                         capture_output=True, text=True).stdout.strip()
    return float(out or 0)


def _clip_audio(p: Path) -> np.ndarray:
    try:
        return sound.decode(p)
    except Exception:  # clip has no sound track
        return np.zeros(0, np.float32)


def ready_folders() -> list[Path]:
    """Folders with a short.json, all their clips, and no upload yet."""
    out = []
    for sj in sorted((ROOT / "clips").glob("*/short.json")):
        f = sj.parent
        if (f / "upload.json").exists():
            continue
        spec = json.loads(sj.read_text())
        need, have = len(spec.get("scenes", [])), len(_videos(f))
        if have == 0:
            continue
        if have < need:
            print(f"::notice title=Realistic Short {f.name}::waiting for clips - {have} of {need} uploaded")
            continue
        out.append(f)
    return out


def _voice_for(speaker, cfg):
    p = ROOT / "characters" / f"{speaker}.json"
    if speaker and p.exists():
        v = json.loads(p.read_text()).get("voice")
        if v:
            return v
    vc = cfg["voice"]
    return {"name": vc["narrator"], "rate": vc["rate"], "pitch": vc["pitch"], "shift": vc.get("shift", 0),
            "backup": vc.get("backup"), "gemini": vc.get("gemini")}


def _wrap(text, f, width):
    words, lines, cur = text.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if f.getlength(t) <= width or not cur:
            cur = t
        else:
            lines.append(cur)
            cur = w
    return lines + ([cur] if cur else [])


def _text_png(path: Path, text: str, size: int, y_frac: float, fill, box=None):
    """Full-frame transparent PNG with outlined text (and an optional rounded box behind it)."""
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    f = font(size, "Bold")
    lines = _wrap(text, f, W - 160)
    lh = int(size * 1.18)
    y0 = int(H * y_frac) - lh * len(lines) // 2
    if box:
        wmax = max(f.getlength(l) for l in lines)
        d.rounded_rectangle([(W - wmax) / 2 - 40, y0 - 24, (W + wmax) / 2 + 40, y0 + lh * len(lines) + 20],
                            radius=36, fill=box)
    for i, l in enumerate(lines):
        x = (W - f.getlength(l)) / 2
        d.text((x, y0 + i * lh), l, font=f, fill=fill, stroke_width=max(3, size // 12), stroke_fill=(30, 18, 50))
    img.save(path)


def build(folder: Path, cfg: dict) -> Path:
    spec = json.loads((folder / "short.json").read_text())
    scenes = spec.get("scenes") or [{} for _ in _videos(folder)]
    files = _videos(folder)
    rcfg = cfg["youtube"].get("realistic", {})
    keep = float(spec.get("keep_clip_audio", rcfg.get("keep_clip_audio", 0.6)))
    cache = folder / "build"
    cache.mkdir(exist_ok=True)
    mode = cfg["voice"].get("engine", "auto")

    tmp = Path(tempfile.mkdtemp())
    segs, starts, t = [], [], 0.0
    voices, clip_audio, captions = [], [], []
    for i, sc in enumerate(scenes):
        clip = folder / sc["file"] if sc.get("file") else files[i]
        d = _duration(clip)
        a = None
        if sc.get("say"):
            try:
                a = sound.speak(sc["say"], _voice_for(sc.get("speaker"), cfg), cache, mode, sc.get("emotion", ""))
            except Exception as e:
                print(f"  warning: voice failed ({str(e)[:150]}); using the backup voice")
                sound._STATE["gemini_ok"] = False
                fb = "edge" if sound.edge_available() else "kokoro"
                sound._STATE["force"] = fb
                try:
                    a = sound.speak(sc["say"], _voice_for(sc.get("speaker"), cfg), cache, fb)
                except Exception:
                    sound._STATE["force"] = "kokoro"
                    a = sound.speak(sc["say"], _voice_for(sc.get("speaker"), cfg), cache, "kokoro")
        seg_len = max(d, (len(a) / sound.SR + 0.7) if a is not None else 0)
        seg_len = min(seg_len, float(sc.get("max_seconds", 15)))
        hold = max(0.0, seg_len - d)
        out = tmp / f"seg{i:02d}.mp4"
        vf = (f"split[a][b];[a]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},boxblur=24:2[bg];"
              f"[b]scale={W}:{H}:force_original_aspect_ratio=decrease[fg];[bg][fg]overlay=(W-w)/2:(H-h)/2,"
              f"fps={FPS},setsar=1,format=yuv420p" + (f",tpad=stop_mode=clone:stop_duration={hold:.2f}" if hold else ""))
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(clip), "-vf", vf, "-an", "-t", f"{seg_len:.2f}",
                        "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", str(out)], check=True)
        segs.append(out)
        starts.append(t)
        clip_audio.append((t, _clip_audio(clip)[: int(seg_len * sound.SR)]))
        if a is not None:
            voices.append((t + 0.3, a))
            captions.append((t + 0.3, t + 0.3 + len(a) / sound.SR, sc["say"]))
        t += seg_len
    total = t
    print(f"  {len(segs)} clips, {total:.1f}s")

    # picture: join the clips, then overlay the title hook and captions
    lst = tmp / "list.txt"
    lst.write_text("".join(f"file '{s}'\n" for s in segs))
    joined = tmp / "joined.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(lst), "-c", "copy",
                    str(joined)], check=True)
    overlays = []
    hook = spec.get("hook") or spec["title"]
    _text_png(tmp / "hook.png", hook, 84, 0.13, (255, 236, 90), box=(0, 0, 0, 110))
    overlays.append((tmp / "hook.png", 0, min(3.0, total)))
    if spec.get("captions", True):
        for k, (a0, a1, txt) in enumerate(captions):
            p = tmp / f"cap{k}.png"
            _text_png(p, txt, 62, 0.80, (255, 255, 255), box=(0, 0, 0, 120))
            overlays.append((p, a0, a1))
    cta = spec.get("end_text", "Subscribe for more stories!")
    _text_png(tmp / "cta.png", cta, 72, 0.5, (255, 255, 255), box=(230, 60, 90, 210))
    overlays.append((tmp / "cta.png", max(0, total - 2.0), total))

    # sound: the clips' own sound (lowered under the voices), voices, and soft original music
    n = int(total * sound.SR) + sound.SR
    ca, vo = np.zeros(n, np.float32), np.zeros(n, np.float32)
    for s, a in clip_audio:
        sound.place(ca, a, s)
    for s, a in voices:
        sound.place(vo, a, s)
    duck = np.convolve((np.abs(vo) > 0.01).astype(np.float32), np.ones(sound.SR // 5) / (sound.SR // 5), "same")
    mix = ca * keep * (1 - 0.65 * np.clip(duck * 3, 0, 1)) + vo
    m = sound.music(total + 1, seed=abs(hash(folder.name)) % 10000, mood=spec.get("music", "playful"))
    mm = np.zeros(n, np.float32)
    sound.place(mm, m.mean(axis=1).astype(np.float32), 0)
    mix = mix + mm * float(rcfg.get("music_volume", 0.10))
    mix = mix / max(1.0, float(np.max(np.abs(mix))) / 0.95)
    wav = tmp / "mix.wav"
    sound.write_wav(wav, mix[: int(total * sound.SR)])

    args = ["ffmpeg", "-v", "error", "-y", "-i", str(joined)]
    for p, _, _ in overlays:
        args += ["-loop", "1", "-i", str(p)]
    args += ["-i", str(wav)]
    chain, last = [], "[0:v]"
    for k, (_, a0, a1) in enumerate(overlays):
        nxt = f"[v{k}]"
        chain.append(f"{last}[{k + 1}:v]overlay=0:0:shortest=1:enable='between(t,{a0:.2f},{a1:.2f})'{nxt}")
        last = nxt
    final = folder / "short.mp4"
    args += ["-filter_complex", ";".join(chain), "-map", last, "-map", f"{len(overlays) + 1}:a",
             "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-pix_fmt", "yuv420p",
             "-c:a", "aac", "-b:a", "192k", "-t", f"{total:.2f}", "-movflags", "+faststart", str(final)]
    subprocess.run(args, check=True)
    print(f"  realistic Short ready: {final} ({total:.0f}s)")
    if total > 180:
        print("::warning::longer than 3 minutes - YouTube will treat it as a normal video, not a Short")
    return final


def _commit(folder: Path, delete_clips: bool):
    if os.environ.get("GITHUB_ACTIONS") != "true":
        return
    run = lambda *a: subprocess.run(["git", *a], cwd=ROOT, capture_output=True, text=True)
    run("config", "user.name", "kids-story-bot")
    run("config", "user.email", "kids-story-bot@users.noreply.github.com")
    if delete_clips:  # keep the repo small: the clips are on YouTube now
        for v in _videos(folder):
            run("rm", "-q", "--cached", str(v))
    run("add", str(folder / "upload.json"))
    run("commit", "-m", f"Uploaded realistic Short {folder.name} [skip ci]")
    for i in range(5):
        if run("push", "origin", "HEAD:main").returncode == 0:
            return
        if run("pull", "--rebase", "--autostash", "-q", "origin", "main").returncode != 0:
            run("rebase", "--abort")
        import time
        time.sleep(3 * (i + 1))
    print(f"::warning::could not push the record for {folder.name}")


def next_slot(cfg: dict) -> str | None:
    """Next free daily publish time (config youtube.realistic.publish_at, India time), as UTC RFC 3339.
    Skips days that already have a scheduled realistic Short, and any time less than 30 minutes away."""
    from datetime import datetime, timedelta, timezone
    hhmm = str(cfg["youtube"].get("realistic", {}).get("publish_at") or "").strip()
    if not hhmm:
        return None
    ist = timezone(timedelta(hours=5, minutes=30))
    h, m = (int(x) for x in hhmm.split(":"))
    taken = set()
    for u in (ROOT / "clips").glob("*/upload.json"):
        try:
            pa = json.loads(u.read_text()).get("publish_at")
            if pa:
                taken.add(datetime.fromisoformat(pa.replace("Z", "+00:00")).astimezone(ist).date())
        except Exception:
            pass
    now = datetime.now(ist)
    day = now.date()
    while True:
        t = datetime(day.year, day.month, day.day, h, m, tzinfo=ist)
        if t - now >= timedelta(minutes=30) and day not in taken:
            return t.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        day += timedelta(days=1)


def process(cfg: dict, upload: bool = True) -> int:
    """Build and upload every ready clips folder. Returns how many were uploaded."""
    done = 0
    for f in ready_folders():
        print(f"▶ Realistic Short {f.name}")
        try:
            video = build(f, cfg)
            if not upload:
                continue
            from .upload import upload_clip_short
            info = upload_clip_short(video, json.loads((f / "short.json").read_text()), cfg, next_slot(cfg))
            (f / "upload.json").write_text(json.dumps(info, indent=2))
            _commit(f, bool(cfg["youtube"].get("realistic", {}).get("delete_clips_after_upload", True)))
            done += 1
        except Exception as e:
            if type(e).__name__ == "UploadLimit":
                print("::warning title=YouTube daily limit::realistic Short will upload on the next run")
                break
            print(f"::error title=Realistic Short {f.name} failed::{type(e).__name__}: {str(e)[:400]}")
    return done


if __name__ == "__main__":
    cfg = load_config()
    if len(sys.argv) > 1 and not sys.argv[1].startswith("-"):
        build(Path(sys.argv[1]), cfg)
    else:
        process(cfg, upload="--no-upload" not in sys.argv)
