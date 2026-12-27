#!/usr/bin/env python3
"""Collect public competitor data for an Instagram recon report.

Usage: collect.py --ig HANDLE --yt @HANDLE --tg CHANNEL [--out data.json]
Each option can be repeated. Only public pages are read; nothing is logged in to.
"""
import argparse, datetime, html, json, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor

UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/140 Safari/537.36"


def fetch(url):
    r = subprocess.run(["curl", "-sL", "-m", "40", "-A", UA, "-w", "\n%{http_code}", url],
                       capture_output=True, text=True, errors="ignore")
    body, _, code = r.stdout.rpartition("\n")
    return code, body


def text(s):
    s = re.sub(r"(?s)<(script|style|svg)\b.*?</\1>", " ", s)
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", s)))


def first(pattern, s):
    m = re.search(pattern, s)
    return m.group(1).strip() if m else None


def instagram(handle):
    code, body = fetch(f"https://igtrackr.com/profile/{handle}")
    t = text(body)
    out = {"handle": handle, "source": "igtrackr.com", "http": code}
    # Unknown profiles are served with @nasa's numbers as a demo. Never report those.
    if code != "200" or "Example: @nasa" in t:
        return {**out, "status": "no_data"}
    return {**out, "status": "ok",
            "followers": first(r"([\d.,]+[KM]?) Followers ↓", t),
            "posts": first(r"([\d.,]+[KM]?) Posts ↓", t),
            "snapshot": first(r"Saved snapshot from (\d+ \w+)", t),
            "engagement_rate": first(r"Engagement Rate ([\d.]+%)", t),
            "avg_likes": first(r"Average Likes ([\d.,]+[KM]?)", t),
            "avg_comments": first(r"Average Comments ([\d.,]+[KM]?)", t),
            "top_hooks": re.findall(r"“ (.{10,120}?) ” ([\d.]+K?) interactions", t)}


def youtube(handle):
    code, body = fetch(f"https://www.youtube.com/{handle}/about?hl=en")
    g = lambda k: first(rf'"{k}":"([^"]+)"', body)
    joined = first(r'"joinedDateText":\{"content":"([^"]+)"', body)
    return {"handle": handle, "http": code, "status": "ok" if joined else "no_data",
            "subscribers": g("subscriberCountText"), "views": g("viewCountText"),
            "videos": g("videoCountText"), "joined": joined,
            "links": sorted({u.replace("\\u0026", "&") for u in
                             re.findall(r'"link":\{"content":"([^"]+)"', body)})}


def telegram(name):
    code, body = fetch(f"https://t.me/s/{name}")
    t = text(body)
    subs = first(r"([\d.,  ]+[KM]?) subscribers", t)
    return {"channel": name, "http": code, "status": "ok" if subs else "no_data",
            "subscribers": subs,
            "about": html.unescape(first(r'og:description" content="([^"]*)"', body) or "")}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for k in ("ig", "yt", "tg"):
        p.add_argument(f"--{k}", action="append", default=[])
    p.add_argument("--out")
    a = p.parse_args()
    jobs = [("instagram", instagram, h.lstrip("@")) for h in a.ig]
    jobs += [("youtube", youtube, "@" + h.lstrip("@")) for h in a.yt]
    jobs += [("telegram", telegram, h.lstrip("@")) for h in a.tg]
    if not jobs:
        p.error("give at least one --ig, --yt or --tg")
    res = {"collected_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="minutes"),
           "instagram": [], "youtube": [], "telegram": []}
    with ThreadPoolExecutor(6) as ex:
        for (kind, _, _), r in zip(jobs, ex.map(lambda j: j[1](j[2]), jobs)):
            res[kind].append(r)
    out = json.dumps(res, ensure_ascii=False, indent=2)
    if a.out:
        open(a.out, "w", encoding="utf-8").write(out)
    print(out)


if __name__ == "__main__":
    sys.exit(main())
