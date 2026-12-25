#!/usr/bin/env python3
"""Find NEW YouTube channels whose Shorts are already getting big views.

Uses only public data from the official YouTube Data API v3, shown exactly as YouTube returns it.
No scores and no calculated metrics. Python 3.9+, standard library only.

  python find_new_shorts_channels.py --check
  python find_new_shorts_channels.py -q "ai" -q "ai story" --days 14 --max-channel-age 120

API key: YOUTUBE_API_KEY environment variable, or the first line of ~/.claude/youtube_api_key.txt
"""
import argparse
import json
import os
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timedelta, timezone

API = "https://www.googleapis.com/youtube/v3/"
HOME = os.path.join(os.path.expanduser("~"), ".claude")
KEY_FILE = os.path.join(HOME, "youtube_api_key.txt")
USAGE_FILE = os.path.join(HOME, "new_shorts_channels_usage.json")
LIMITS = {"search": 100, "other": 10000}  # free daily quota: search calls / units for everything else
SHORT_MAX = 180  # Shorts can be up to 3 minutes
KEEP_DAYS = 30   # saved YouTube data is deleted after this
STEM = "new_shorts_channels"
LATIN = {"en", "pt", "es", "fr", "de", "it", "nl"}


class ApiError(Exception):
    pass


class QuotaStop(Exception):
    pass


def now():
    return datetime.now(timezone.utc)


def quota_day():
    """YouTube resets the quota at midnight Pacific time."""
    try:
        from zoneinfo import ZoneInfo
        return datetime.now(ZoneInfo("America/Los_Angeles")).strftime("%Y-%m-%d")
    except Exception:  # Windows without tzdata
        return (now() - timedelta(hours=8)).strftime("%Y-%m-%d")


def read_json(path, default):
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return default


def write_json(path, data):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=1)


def usage():
    d = read_json(USAGE_FILE, {})
    return d if d.get("day") == quota_day() else {"day": quota_day(), "search": 0, "other": 0}


def charge(endpoint):
    bucket = "search" if endpoint == "search" else "other"
    d = usage()
    if d[bucket] >= LIMITS[bucket]:
        raise QuotaStop(f"free daily limit reached ({bucket}: {d[bucket]}/{LIMITS[bucket]})")
    d[bucket] += 1
    os.makedirs(HOME, exist_ok=True)
    write_json(USAGE_FILE, d)


def api_key():
    key = os.environ.get("YOUTUBE_API_KEY", "").strip()
    if not key and os.path.exists(KEY_FILE):
        with open(KEY_FILE, encoding="utf-8-sig") as f:
            key = f.readline().strip()
    if not key:
        sys.exit(f"NO KEY: set YOUTUBE_API_KEY or save your key in {KEY_FILE} (steps in the README).")
    return key


def api(endpoint, **params):
    query = urllib.parse.urlencode({k: v for k, v in params.items() if v is not None})
    # the key goes in a header, so it never shows up in a URL or an error message
    req = urllib.request.Request(API + endpoint + "?" + query, headers={"X-Goog-Api-Key": api_key()})
    charge(endpoint)
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        body = e.read().decode("utf-8", "replace")
        if "quotaExceeded" in body or "rateLimitExceeded" in body:
            raise QuotaStop("YouTube says the quota for this key is used up") from None
        try:
            body = json.loads(body)["error"]["message"]
        except (ValueError, KeyError, TypeError):
            pass
        raise ApiError(f"HTTP {e.code} on {endpoint}: {body[:300]}") from None
    except urllib.error.URLError as e:
        raise ApiError(f"no connection on {endpoint}: {e.reason}") from None


def by_id(endpoint, ids):
    ids, out = list(dict.fromkeys(ids)), {}
    for i in range(0, len(ids), 50):
        d = api(endpoint, part="snippet,statistics,contentDetails", id=",".join(ids[i:i + 50]), maxResults=50)
        out.update((x["id"], x) for x in d.get("items", []))
    return out


def search(q, a):
    ids, token = [], None
    after = (now() - timedelta(days=a.days)).strftime("%Y-%m-%dT%H:%M:%SZ")
    for _ in range(a.pages):
        d = api("search", part="id", q=q, type="video", maxResults=50, order="viewCount", publishedAfter=after,
                videoDuration="short", regionCode=a.region, relevanceLanguage=a.lang, pageToken=token)
        ids += [x["id"]["videoId"] for x in d.get("items", []) if x.get("id", {}).get("videoId")]
        token = d.get("nextPageToken")
        if not token:
            break
    return ids


def seconds(v):
    m = re.fullmatch(r"P(?:(\d+)D)?T?(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?", v["contentDetails"].get("duration") or "")
    if not m:
        return 0
    d, h, mi, s = (int(x or 0) for x in m.groups())
    return d * 86400 + h * 3600 + mi * 60 + s


def is_short(v):
    return 0 < seconds(v) <= SHORT_MAX


def views(x):
    return int(x.get("statistics", {}).get("viewCount", 0))


def right_language(v, lang):
    """Drop videos marked as another language, or (Latin-script languages) titled mostly in another alphabet."""
    sn = v["snippet"]
    for k in ("defaultAudioLanguage", "defaultLanguage"):
        declared = (sn.get(k) or "").lower()
        if declared and declared not in ("zxx", "und") and not declared.startswith(lang):
            return False
    letters = [c for c in sn.get("title", "") if c.isalpha()]
    if lang not in LATIN or not letters:
        return True
    return sum(c > "\u024f" for c in letters) / len(letters) < 0.2


def created(ch):
    return datetime.fromisoformat(ch["snippet"]["publishedAt"][:19] + "+00:00")


def video_info(v):
    return {"title": v["snippet"]["title"], "views": views(v), "published": v["snippet"]["publishedAt"][:10],
            "url": f"https://www.youtube.com/shorts/{v['id']}"}


def latest_shorts(ch, n):
    d = api("playlistItems", part="contentDetails", maxResults=20,
            playlistId=ch["contentDetails"]["relatedPlaylists"]["uploads"])
    vids = by_id("videos", [x["contentDetails"]["videoId"] for x in d.get("items", [])])
    shorts = sorted((v for v in vids.values() if is_short(v)), key=lambda v: v["snippet"]["publishedAt"], reverse=True)
    return [video_info(v) for v in shorts[:n]]


def channel_row(ch, shorts, a):
    st = ch["statistics"]
    found = sorted((v for v in shorts if v["snippet"]["channelId"] == ch["id"]), key=views, reverse=True)
    return {"channel": ch["snippet"]["title"], "channel_id": ch["id"],
            "url": f"https://www.youtube.com/channel/{ch['id']}", "created": ch["snippet"]["publishedAt"][:10],
            "subscribers": None if st.get("hiddenSubscriberCount") else int(st.get("subscriberCount", 0)),
            "total_views": views(ch), "videos": int(st.get("videoCount", 0)),
            "found_shorts": [video_info(v) for v in found[:3]], "latest_shorts": latest_shorts(ch, a.latest)}


def delete_old(out_dir):
    """Delete this tool's own reports once they are more than KEEP_DAYS old."""
    limit = (now() - timedelta(days=KEEP_DAYS)).strftime("%Y-%m-%d")
    for name in os.listdir(out_dir):
        m = re.fullmatch(r"(\d{4}-\d\d-\d\d)_\d{6}_" + STEM + r"\.(md|json)", name)
        if m and m.group(1) < limit:
            os.remove(os.path.join(out_dir, name))
    return limit


def cell(s):
    return re.sub(r"([\[\]])", r"\\\1", str(s)).replace("|", "/").replace("\n", " ")


def report(rows, a, note):
    d = usage()
    md = [f"# New Shorts channels: created in the last {a.max_channel_age} days", "",
          f"Searches: {', '.join(a.query)} · Shorts from the last {a.days} days with {a.min_views:,}+ views · "
          f"{len(rows)} channels · collected {now():%Y-%m-%d %H:%M} UTC",
          f"Used today by this tool: {d['search']}/100 searches, {d['other']}/10,000 other units", ""]
    if note:
        md += [f"**PARTIAL RESULT: {note}**", ""]
    if rows:
        md += ["| # | Channel | Created | Subscribers | Total views | Videos | Top Short found | Latest Shorts (views, newest first) |",
               "|---|---|---|---|---|---|---|---|"]
        for i, r in enumerate(rows, 1):
            top = r["found_shorts"][0]
            subs = "hidden" if r["subscribers"] is None else f"{r['subscribers']:,}"
            latest = " · ".join(f"[{s['views']:,}]({s['url']})" for s in r["latest_shorts"]) or "-"
            md.append(f"| {i} | [{cell(r['channel'])}]({r['url']}) | {r['created']} | {subs} | {r['total_views']:,} | "
                      f"{r['videos']:,} | [{cell(top['title'])}]({top['url']}) ({top['views']:,}) | {latest} |")
    else:
        md.append("No new channel passed the filters. Try other search terms first, then a lower --min-views.")
    md += ["", "Source: YouTube Data API. Public numbers as returned by YouTube, at the time above."]
    return "\n".join(md) + "\n"


def main():
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8")
    p = argparse.ArgumentParser(description="Find new YouTube channels with viral Shorts (public data only).")
    p.add_argument("-q", "--query", action="append", help="search term (repeat for more)")
    p.add_argument("--check", action="store_true", help="only test the API key")
    p.add_argument("--days", type=int, default=14, help="Shorts published in the last N days")
    p.add_argument("--max-channel-age", type=int, default=120, help="channel created in the last N days")
    p.add_argument("--min-views", type=int, default=1000000, help="minimum views of the Short")
    p.add_argument("--max-subs", type=int, default=0, help="maximum subscribers (0 = no limit)")
    p.add_argument("--pages", type=int, default=2, help="search calls per term, up to 50 results each")
    p.add_argument("--latest", type=int, default=5, help="latest Shorts shown per channel")
    p.add_argument("--sort", choices=["views", "newest"], default="views", help="total channel views or creation date")
    p.add_argument("--region", default="US")
    p.add_argument("--lang", default="en")
    p.add_argument("--any-lang", action="store_true", help="do not filter by language")
    p.add_argument("--include-seen", action="store_true", help="also show channels from earlier runs")
    p.add_argument("--out-dir", default="new-shorts-channels")
    a = p.parse_args()

    if a.check:
        api("videos", part="id", chart="mostPopular", maxResults=1)
        print("KEY OK: the YouTube Data API answered.")
        return
    if not a.query:
        p.error("give at least one search term with -q")

    os.makedirs(a.out_dir, exist_ok=True)
    limit = delete_old(a.out_dir)
    seen_path = os.path.join(a.out_dir, "seen_channels.json")
    seen = {k: d for k, d in read_json(seen_path, {}).items() if d >= limit}  # {channel id: date first shown}

    ids, rows, note = [], [], ""
    try:
        try:
            for q in a.query:
                ids += search(q, a)
        except QuotaStop as e:  # keep going with what was already found
            note = str(e)
        shorts = [v for v in by_id("videos", ids).values()
                  if is_short(v) and views(v) >= a.min_views and (a.any_lang or right_language(v, a.lang))]
        oldest = now() - timedelta(days=a.max_channel_age)
        for ch in by_id("channels", [v["snippet"]["channelId"] for v in shorts]).values():
            if created(ch) < oldest or (ch["id"] in seen and not a.include_seen):
                continue
            if a.max_subs and int(ch["statistics"].get("subscriberCount", 0)) > a.max_subs:
                continue
            try:
                rows.append(channel_row(ch, shorts, a))
            except ApiError as e:
                print(f"skipped {ch['id']}: {e}", file=sys.stderr)
    except QuotaStop as e:
        note = str(e)

    rows.sort(key=lambda r: r["created"] if a.sort == "newest" else r["total_views"], reverse=True)
    md = report(rows, a, note)
    base = os.path.join(a.out_dir, f"{now():%Y-%m-%d_%H%M%S}_{STEM}")
    write_json(base + ".json", rows)
    with open(base + ".md", "w", encoding="utf-8") as f:
        f.write(md)
    for r in rows:
        seen.setdefault(r["channel_id"], now().strftime("%Y-%m-%d"))
    write_json(seen_path, seen)
    print(md)
    print(f"Saved: {base}.md and .json", file=sys.stderr)


if __name__ == "__main__":
    try:
        main()
    except (ApiError, QuotaStop) as err:
        sys.exit(f"STOPPED: {err}")
