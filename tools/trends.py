"""Trend scout: what kids' videos are getting the most views right now, and which of OUR videos do best.

Writes data/trends.json and data/TRENDS.md, which the daily story tasks read before writing new episodes.
Uses ~6 YouTube searches (100 quota units each) + a few cheap lookups: well under 1,000 of the 10,000 daily units.

    python tools/trends.py
"""
import json
import re
import sys
from collections import Counter
from datetime import datetime, timedelta, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from kidsvideo import ROOT  # noqa: E402
from kidsvideo.upload import _client, recent_uploads  # noqa: E402

QUERIES = [
    "kids story cartoon",
    "moral stories for kids",
    "funny cartoon for kids",
    "kids learning video",
    "bedtime story for kids",
    "3d animation kids shorts",
]
ADULT = re.compile(r"wedding|marriage|shaadi|shadi|dulhan|bahu|wife|wives|husband|pati|patni|girlfriend|boyfriend|"
                   r"romance|romantic|love story|kiss|crush|prank|police|horror|scary|ghost|bhoot|blood|gun|fight|"
                   r"saas|sasur|devar|bhabhi|jija|sali|drunk|daaru|\bedit\b|meme", re.I)
FACELESS = ["inspirational short story animation", "emotional story shorts", "small courage story shorts"]
STOP = set("""a an the and or of for to in on with is are be it this that my your our we you i at by from as kids kid
children child story stories cartoon cartoons video videos new episode full hd 2026 shorts short animation animated
english hindi part vs""".split())


def _dur(iso: str) -> int:
    m = re.match(r"PT(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?", iso or "")
    return sum(int(x or 0) * k for x, k in zip(m.groups(), (3600, 60, 1))) if m else 0


def _details(yt, ids):
    out = []
    for i in range(0, len(ids), 50):
        r = yt.videos().list(part="snippet,statistics,contentDetails,status", id=",".join(ids[i:i + 50])).execute()
        out += r.get("items", [])
    return out


def _row(v, now):
    sn, st = v["snippet"], v.get("statistics", {})
    pub = datetime.fromisoformat(sn["publishedAt"].replace("Z", "+00:00"))
    days = max((now - pub).total_seconds() / 86400, 0.25)
    views = int(st.get("viewCount", 0))
    secs = _dur(v["contentDetails"].get("duration"))
    return {"id": v["id"], "url": f"https://youtu.be/{v['id']}", "title": sn["title"], "channel": sn["channelTitle"],
            "views": views, "views_per_day": round(views / days), "likes": int(st.get("likeCount", 0)),
            "seconds": secs, "format": "short" if secs <= 180 else "long", "published": sn["publishedAt"][:10],
            "tags": sn.get("tags", [])[:12], "made_for_kids": bool(v.get("status", {}).get("madeForKids"))}


def main():
    yt = _client()
    now = datetime.now(timezone.utc)
    since = (now - timedelta(days=7)).strftime("%Y-%m-%dT%H:%M:%SZ")
    found = {}
    for q in QUERIES:
        try:
            r = yt.search().list(part="id", q=q, type="video", order="viewCount", publishedAfter=since,
                                 regionCode="IN", relevanceLanguage="en", safeSearch="strict", maxResults=50).execute()
        except Exception as e:
            print(f"::warning::search '{q}' failed: {str(e)[:200]}")
            continue
        for it in r.get("items", []):
            found.setdefault(it["id"]["videoId"], q)
    try:  # India's most popular videos in Film & Animation
        r = yt.videos().list(part="id", chart="mostPopular", regionCode="IN", videoCategoryId="1", maxResults=50).execute()
        for it in r.get("items", []):
            found.setdefault(it["id"], "trending: Film & Animation (IN)")
    except Exception as e:
        print(f"::warning::trending chart failed: {str(e)[:200]}")

    mine = {u["id"] for u in recent_uploads(yt, pages=2)}
    rows = []
    for v in _details(yt, [i for i in found if i not in mine]):
        if v["snippet"].get("liveBroadcastContent", "none") != "none":
            continue
        row = _row(v, now)
        row["found_by"] = found[v["id"]]
        rows.append(row)
    rows = [r for r in rows if not ADULT.search(r["title"] + " " + " ".join(r["tags"]))]
    kids = [r for r in rows if r["made_for_kids"]]
    if len(kids) < 15:  # not enough made-for-kids hits: top up with clean general cartoons
        kids += [r for r in rows if not r["made_for_kids"] and r["found_by"].startswith(("kids", "moral", "bedtime"))]
    rows = sorted(kids, key=lambda r: -r["views_per_day"])
    top = rows[:30]

    words = Counter()
    for r in top:
        for w in re.findall(r"[a-zA-Z]+", r["title"].lower()) + [t.lower() for t in r["tags"]]:
            if len(w) > 2 and w not in STOP:
                words[w] += 1
    shorts = sum(r["format"] == "short" for r in top)

    faceless, seen = [], set(found)
    for q in FACELESS:  # trending faceless narrated-story Shorts (any audience; adult themes filtered out)
        try:
            r = yt.search().list(part="id", q=q, type="video", videoDuration="short", order="viewCount",
                                 publishedAfter=since, regionCode="IN", safeSearch="strict", maxResults=25).execute()
            ids = [it["id"]["videoId"] for it in r.get("items", []) if it["id"]["videoId"] not in seen]
            seen |= set(ids)
            faceless += [_row(v, now) for v in _details(yt, ids)]
        except Exception as e:
            print(f"::warning::faceless search '{q}' failed: {str(e)[:200]}")
    faceless = sorted((r for r in faceless if not ADULT.search(r["title"] + " " + " ".join(r["tags"]))),
                      key=lambda r: -r["views_per_day"])[:15]

    ours = sorted((_row(v, now) for v in _details(yt, list(mine)[:100])), key=lambda r: -r["views_per_day"])

    data = {"updated": now.strftime("%Y-%m-%dT%H:%M:%SZ"), "trending": top,
            "hot_words": [w for w, _ in words.most_common(25)],
            "shorts_share": round(shorts / max(1, len(top)), 2),
            "faceless_stories": faceless, "our_best": ours[:10], "our_worst": ours[-5:]}
    (ROOT / "data" / "trends.json").write_text(json.dumps(data, indent=1, ensure_ascii=False))

    md = [f"# Kids' video trends ({now:%d %b %Y})\n",
          "Fastest-growing **made-for-kids** videos of the last 7 days in India (views per day). Use them for **ideas only**: "
          "topics, hooks, formats and title styles. Never copy a title, character, plot or footage.\n",
          f"**Hot words:** {', '.join(data['hot_words'])}\n",
          f"**Shorts in the top 30:** {shorts} of {len(top)}\n",
          "| # | Views/day | Length | Title | Channel |", "|---|---|---|---|---|"]
    for i, r in enumerate(top, 1):
        t = r["title"].replace("|", "/")
        md.append(f"| {i} | {r['views_per_day']:,} | {r['seconds'] // 60}:{r['seconds'] % 60:02d} | [{t}]({r['url']}) | {r['channel']} |")
    md += ["\n## Trending faceless story Shorts (narrated stories, any audience)\n",
           "Copy the FORMAT (hook line, struggle, turning point, payoff, 30 s), never the story.\n",
           "| Views/day | Length | Title | Channel |", "|---|---|---|---|"]
    md += [f"| {r['views_per_day']:,} | {r['seconds']}s | [{r['title'].replace('|', '/')}]({r['url']}) | {r['channel']} |"
           for r in faceless]
    md += ["\n## Our best videos (views per day)\n", "| Views/day | Views | Title |", "|---|---|---|"]
    md += [f"| {r['views_per_day']:,} | {r['views']:,} | [{r['title'].replace('|', '/')}]({r['url']}) |" for r in ours[:10]]
    md += ["\n## Our weakest recent videos\n"] + [f"- {r['title']} ({r['views']:,} views)" for r in ours[-5:]]
    (ROOT / "data" / "TRENDS.md").write_text("\n".join(md) + "\n")
    print(f"::notice title=Trends::{len(top)} trending videos; top: {top[0]['title'][:80] if top else '-'}; "
          f"hot words: {', '.join(data['hot_words'][:10])}")


if __name__ == "__main__":
    main()
