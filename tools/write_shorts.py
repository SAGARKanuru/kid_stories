"""Write today's 3 Hindi Shorts with the Claude API (needs the ANTHROPIC_API_KEY secret).

Creates minis/<date>-1 (twist adventure), -2 (scary Short), -3 (heart twist), each a story.json that
kidsvideo.run renders and uploads. Skips any that already exist.

    python tools/write_shorts.py            # today (India date)
    python tools/write_shorts.py 2026-12-14
"""
import json
import os
import re
import sys
import urllib.error
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import yaml  # noqa: E402

from kidsvideo import ROOT  # noqa: E402
from kidsvideo.check import validate  # noqa: E402

KINDS = {1: "twist adventure (for everyone, short_type 'twist'): a mission, mystery object, treasure or plan, then a "
            "surprise twist ending that flips everything AND reveals something true about people (friendship, family, "
            "kindness) - follow 'Twist Shorts' and 'Make it the best' in the rules",
         2: "scary Short (for everyone, short_type 'scary', music 'spooky', the hushed ghost-story narrator_gemini style "
            "from the rules): eerie night hook, dread that builds three times, a relief reveal, then ONE last chill in the "
            "final line that makes viewers want part 2 - real goosebumps but family-safe; follow 'Stories for everyone + "
            "a scary story every day' in the rules",
         3: "heart twist (for everyone, short_type 'twist'): it looks like one thing, the ending reveals a sweet or kind "
            "truth that parents and grandparents feel too, finishing on a warm, quotable line - follow 'Twist Shorts' and "
            "'Make it the best' in the rules"}
EXAMPLE_FILE = "minis/2026-12-19-1/story.json"  # the model twist Short (falls back to EXAMPLE below)

EXAMPLE = {
    "date": "2026-12-14-1", "format": "short", "short_type": "guess-who",
    "title": "Dabbe Mein Kaun Hai? 👀📦 Golu Ki Shararat #shorts",
    "thumbnail_text": "डिब्बे में कौन है?",
    "description": "Laddu ko mila ek hilta-dulta dabba! Andar kaun hai? Bachcho, aap batao!",
    "moral": "", "tags": ["hindi kahani", "kids learning", "animal sounds", "bacchon ki kahani", "hindi cartoon"],
    "hashtags": ["#HindiKahani", "#AnimalSounds"], "music": "playful",
    "cta": "कल नई पहेली! सब्सक्राइब करो!",
    "thumbnail": {"lines": ["डिब्बे में", "कौन है?"], "hero": "laddu", "expr": "shock",
                  "colors": ["#8BE8FF", "#1C6FE0"], "badge": "?",
                  "prop": "<path d=\"M1000 800 L1060 730 L1260 730 L1200 800Z\" fill=\"#E0A764\" stroke=\"#6E4217\" stroke-width=\"7\"/><rect x=\"1000\" y=\"800\" width=\"200\" height=\"150\" fill=\"#C98B4B\" stroke=\"#6E4217\" stroke-width=\"7\"/><ellipse cx=\"1070\" cy=\"860\" rx=\"22\" ry=\"26\" fill=\"#fff\"/><ellipse cx=\"1130\" cy=\"860\" rx=\"22\" ry=\"26\" fill=\"#fff\"/><circle cx=\"1074\" cy=\"862\" r=\"12\" fill=\"#1B0B05\"/><circle cx=\"1134\" cy=\"862\" r=\"12\" fill=\"#1B0B05\"/>"},
    "narrator_gemini": {"voice": "Leda", "style": "a warm, cheerful Indian storyteller didi talking to small children"},
    "scenes": [
        {"time_of_day": "day", "camera": "push_in", "ambience": "birds", "particles": "none", "transition": "fade",
         "background": "a sunny Indian village courtyard with a mango tree, a blue painted house and flower pots",
         "layers": {"mid": "<svg xmlns=\"http://www.w3.org/2000/svg\" viewBox=\"0 0 1920 1080\"><rect x=\"1040\" y=\"830\" width=\"170\" height=\"130\" rx=\"10\" fill=\"#C98B4B\"/><path d=\"M1040 830 L1125 790 L1210 830Z\" fill=\"#E0A764\"/></svg>"},
         "characters": [{"id": "laddu", "x": 850, "y": 955, "height": 430, "facing": "right", "action": "bounce"}],
         "sfx": [{"at": "line:0", "name": "knock"}],
         "narration": [
             {"speaker": "laddu", "emotion": "surprised", "text": "अरे! ये डिब्बा हिल क्यों रहा है?"},
             {"emotion": "playful, curious", "text": "बताओ बच्चों, अंदर कौन है?", "pause": 2.0}],
         "popups": [{"at": "line:1", "text": "?", "sub": "कौन है?", "shape": "none", "color": "#E8414E"}]},
        {"time_of_day": "day", "camera": "drift", "ambience": "birds", "particles": "confetti", "transition": "circleopen",
         "background": "a sunny Indian village courtyard with a mango tree, a blue painted house and flower pots",
         "characters": [{"id": "laddu", "x": 820, "y": 955, "height": 430, "facing": "right", "action": "laugh"},
                        {"id": "golu", "x": 1110, "y": 955, "height": 250, "facing": "left", "action": "hop", "enter": "pop"}],
         "sfx": [{"at": "line:0", "name": "pop"}, {"at": "line:1", "name": "bleat"}],
         "narration": [
             {"emotion": "excited reveal", "text": "टन टना! ये तो गोलू है!"},
             {"speaker": "golu", "emotion": "happy", "text": "में-में-में!"},
             {"speaker": "laddu", "emotion": "laughing", "text": "बकरी कहती है में-में! शाबाश!"}],
         "popups": [{"at": "line:1", "text": "में-में", "sub": "बकरी", "shape": "none", "color": "#3BA55C"}]}]}


def _section(text, title):
    m = re.search(rf"^## {re.escape(title)}.*?(?=^## |\Z)", text, re.S | re.M)
    return m.group(0) if m else ""


def _context(date: str) -> str:
    spec = (ROOT / "STORY_SPEC.md").read_text()
    parts = [_section(spec, "Hindi Shorts-first"), _section(spec, "Story rules"),
             _section(spec, "Character placement") or "", _section(spec, "The cast")]
    trends = ROOT / "data" / "TRENDS.md"
    tr = trends.read_text()[:6000] if trends.exists() else ""
    recent = []
    for p in sorted((ROOT / "minis").glob("*/story.json"))[-45:]:
        try:
            recent.append(json.loads(p.read_text())["title"])
        except Exception:
            pass
    cast = []
    for p in sorted((ROOT / "characters").glob("*.json")):
        d = json.loads(p.read_text())
        cast.append(f"- {p.stem}: {d.get('personality', '')[:160]} | look: {str(d.get('look', ''))[:120]}")
    return ("\n\n".join(parts) + "\n\n## Current cast ids\n" + "\n".join(cast)
            + "\n\n## Today's trends (ideas only, never copy)\n" + tr
            + "\n\n## Our recent Short titles (do NOT repeat these ideas)\n" + "\n".join(recent[-45:]))


def _claude(cfg, system, messages):
    key = os.environ["ANTHROPIC_API_KEY"].strip()
    body = json.dumps({"model": cfg.get("model", "claude-sonnet-5-5"), "max_tokens": 16000,
                       "system": system, "messages": messages}).encode()
    req = urllib.request.Request("https://api.anthropic.com/v1/messages", data=body, method="POST",
                                 headers={"x-api-key": key, "anthropic-version": "2023-06-01",
                                          "content-type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=600) as r:
            data = json.loads(r.read())
    except urllib.error.HTTPError as e:
        raise RuntimeError(f"Claude API {e.code}: {e.read()[:400]!r}") from None
    return "".join(b.get("text", "") for b in data.get("content", []) if b.get("type") == "text")


def _parse(text):
    m = re.search(r"```(?:json)?\s*(\{.*\})\s*```", text, re.S) or re.search(r"(\{.*\})", text, re.S)
    return json.loads(m.group(1))


def main():
    cfg_all = yaml.safe_load((ROOT / "config.yaml").read_text())
    wcfg = cfg_all.get("writer", {})
    if not os.environ.get("ANTHROPIC_API_KEY", "").strip():
        print("::notice title=Shorts writer::Add the ANTHROPIC_API_KEY secret to write the daily Hindi Shorts")
        return
    ist = timezone(timedelta(hours=5, minutes=30))
    date = sys.argv[1] if len(sys.argv) > 1 else datetime.now(ist).strftime("%Y-%m-%d")
    todo = [k for k in (1, 2, 3) if not (ROOT / "minis" / f"{date}-{k}" / "story.json").exists()]
    if not todo:
        print(f"Shorts for {date} already written")
        return
    kinds = dict(KINDS)
    try:
        example = json.loads((ROOT / EXAMPLE_FILE).read_text())
    except Exception:
        example = EXAMPLE
    system = ("You are a brilliant, original storyteller writing Hindi YouTube Shorts with surprise twist endings for "
              "everyone (kids, teens, parents and grandparents): funny, meaningful and, in the scary slot, truly spooky "
              "but family-safe. Before writing each one, pitch five premises to yourself and keep the freshest. "
              "Channel: "
              f"{cfg_all['channel_name']}, starring our own cast in the village Masti Nagar. You follow the rules "
              "exactly and answer with JSON only.\n\n" + _context(date))
    ask = (f"Write {len(todo)} Shorts for {date}: "
           + "; ".join(f"minis/{date}-{k} = {kinds[k]}" for k in todo)
           + ". Each one is a complete story.json like this example (same keys; set date to "
           f"'{date}-N'):\n```json\n{json.dumps(example, ensure_ascii=False)}\n```\n"
           "Rules: Hindi Devanagari in every narration text, cta and thumbnail_text; Roman-Hindi title with 1-2 emoji "
           "ending in #shorts; 2-4 scenes; 25-80 words in total; characters end between x 690 and 1230 (they may walk or run in from outside); every scene "
           "has an English 'background' (place only, no people or animals); only cast ids that exist; actions from: "
           "idle walk run jump hop bounce dance sit sleep wave clap cheer point give eat laugh shake wobble spin (walk/run need "
           "to_x; see 'Real 3D' in the rules, also for 'acts' and 3D 'props'); every line has an 'emotion'; sfx from: chime twinkle pop boing whoosh splash "
           "knock steps honk slide_up slide_down ding tada drumroll bonk zip jingle hiccup giggle bleat snore tummy "
           "whistle idea. Every Short needs a 'thumbnail' block (see 'Designed thumbnail' in the rules) with its own "
           "words, prop and colours. Make each idea fresh, surprising and easy to follow without sound, with a twist that "
           "also has heart (the scary one ends on a last chill instead). Every cta asks to subscribe with a reason; never "
           "ask for comments. "
           'Answer as {"shorts": [story, ...]} in the order asked.')
    messages = [{"role": "user", "content": ask}]
    text = _claude(wcfg, system, messages)
    shorts = _parse(text)["shorts"]
    problems = {}
    for k, st in zip(todo, shorts):
        st["format"], st["date"] = "short", f"{date}-{k}"
        errs = validate(st)
        if errs:
            problems[k] = errs
    if problems:  # one repair round
        messages += [{"role": "assistant", "content": text},
                     {"role": "user", "content": "Fix these problems and send all Shorts again in the same JSON form:\n"
                      + "\n".join(f"{date}-{k}: " + "; ".join(e) for k, e in problems.items())}]
        text = _claude(wcfg, system, messages)
        shorts = _parse(text)["shorts"]
    written = 0
    for k, st in zip(todo, shorts):
        st["format"], st["date"] = "short", f"{date}-{k}"
        errs = validate(st)
        if errs:
            print(f"::warning title=Short {date}-{k}::" + "; ".join(errs)[:300])
        d = ROOT / "minis" / f"{date}-{k}"
        d.mkdir(parents=True, exist_ok=True)
        (d / "story.json").write_text(json.dumps(st, indent=1, ensure_ascii=False) + "\n")
        print(f"::notice title=Short {date}-{k}::{st['title']}")
        written += 1
    print(f"wrote {written} Shorts")


if __name__ == "__main__":
    try:
        main()
    except RuntimeError as e:  # e.g. no API credit: the daily scheduled task writes the Shorts instead
        print(f"::warning title=Shorts writer::{str(e)[:300]}")
