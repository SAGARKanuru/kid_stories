"""AI-painted scene backgrounds (FLUX.1 schnell on Cloudflare Workers AI: free 10,000 neurons/day ~ 150+ images,
Apache-2.0 model, commercial use allowed).

A scene with  "background": "a sunny village lane with a mango tree and a blue house"  gets a painted 3D-movie-style
background instead of its hand-drawn SVG sky. Needs the GitHub secrets CF_ACCOUNT_ID and CF_API_TOKEN (Workers AI
permission). Without them, or if the service is down, the scene's SVG layers (or a plain sky) are used.
"""
import base64
import hashlib
import json
import os
import time
import urllib.error
import urllib.request
from pathlib import Path

MODEL = "@cf/black-forest-labs/flux-1-schnell"
STYLE = ("Background art for a bright 3D animated children's cartoon, Pixar and Disney style, soft warm cinematic "
         "lighting, vivid cheerful colours, rich detail, rounded friendly shapes, Indian village setting. ")
EMPTY = (" Wide establishing shot. The centre and the lower third are open, flat, empty ground where characters "
         "will stand. Absolutely no people, no children, no animals, no characters, no text, no letters, no logos, "
         "no watermark.")
_STATE = {"ok": None, "used": 0}


def available() -> bool:
    return bool(os.environ.get("CF_ACCOUNT_ID", "").strip() and os.environ.get("CF_API_TOKEN", "").strip())


def _call(prompt: str, seed: int) -> bytes:
    acct, tok = os.environ["CF_ACCOUNT_ID"].strip(), os.environ["CF_API_TOKEN"].strip()
    url = f"https://api.cloudflare.com/client/v4/accounts/{acct}/ai/run/{MODEL}"
    body = json.dumps({"prompt": prompt[:2000], "steps": 6, "seed": seed}).encode()
    req = urllib.request.Request(url, data=body, method="POST",
                                 headers={"Authorization": f"Bearer {tok}", "Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=120) as r:
        data = json.loads(r.read())
    img = (data.get("result") or {}).get("image")
    if not img:
        raise RuntimeError(str(data)[:300])
    return base64.b64decode(img)


def fetch(desc: str, time_of_day: str, seed: int, cache: Path) -> Path | None:
    """Painted background for one scene, cached by prompt. None if unavailable."""
    if not desc or not available() or _STATE["ok"] is False:
        return None
    light = {"night": "Night time, deep blue sky, glowing moon and stars, warm lamp light.",
             "sunset": "Golden-hour sunset, pink and orange sky.",
             "morning": "Fresh early morning, soft golden sunlight.",
             "indoor": "Cosy indoor room, warm light.",
             }.get(time_of_day, "Sunny daytime, blue sky with fluffy clouds.")
    prompt = f"{STYLE}{desc.strip().rstrip('.')}. {light}{EMPTY}"
    cache.mkdir(parents=True, exist_ok=True)
    out = cache / f"bg_{hashlib.sha1(f'{prompt}|{seed}'.encode()).hexdigest()[:16]}.jpg"
    if out.exists() and out.stat().st_size > 5000:
        return out
    last = None
    for attempt in range(3):
        try:
            out.write_bytes(_call(prompt, seed))
            _STATE["ok"] = True
            _STATE["used"] += 1
            return out
        except urllib.error.HTTPError as e:
            last = f"{e.code} {e.read()[:200]!r}"
            if e.code in (401, 403):  # bad token: stop trying for this run
                _STATE["ok"] = False
                break
            if e.code == 429 or "quota" in last.lower() or "neurons" in last.lower():
                _STATE["ok"] = False  # daily free allowance used up
                break
        except Exception as e:  # network hiccup
            last = str(e)[:200]
        time.sleep(4 * (attempt + 1))
    print(f"::warning title=Backgrounds::AI background failed ({last}); using the drawn scene instead")
    return None


def prepare(story: dict, cache: Path) -> int:
    """Fetch backgrounds for every scene that asks for one; stores the file path in scene['_bg']."""
    n = 0
    base = int(hashlib.sha1(story.get("title", "").encode()).hexdigest()[:6], 16)
    for i, sc in enumerate(story.get("scenes", [])):
        p = fetch(sc.get("background", ""), sc.get("time_of_day", "day"), base + i, cache)
        if p:
            sc["_bg"] = str(p)
            n += 1
    if story.get("scenes") and any(sc.get("background") for sc in story["scenes"]):
        if not available():
            print("::notice title=Backgrounds::Add the CF_ACCOUNT_ID and CF_API_TOKEN secrets to get AI-painted "
                  "backgrounds (free); using drawn scenes for now")
        else:
            print(f"::notice title=Backgrounds::{n} AI-painted backgrounds")
    return n
