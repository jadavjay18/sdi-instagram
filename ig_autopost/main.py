"""Daily Instagram autopost for Super Deals India.

Stages (run by GitHub Actions, see .github/workflows/daily_post.yml):
  python -m ig_autopost.main prepare   -> picks today's calendar row, writes copy (Gemini), renders slides
  (workflow commits + pushes posts/<date>/ so the images get public URLs)
  python -m ig_autopost.main publish   -> posts the carousel to Instagram, records it in posts/posted.json
  python -m ig_autopost.main preview --date 2026-12-01  -> local test: write + render only, never posts
  python -m ig_autopost.main ahead     -> make slides for the next 3 days in advance (never posts; see prepare_ahead.yml)
"""
import argparse
import csv
import json
import os
import sys
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path

import requests

from .facebook import post_to_page
from .instagram import publish_carousel
from .render import render_post
from .writer import build_caption, write_post

BASE = Path(__file__).resolve().parent.parent
CALENDAR = BASE / "content" / "calendar.csv"
POSTS = BASE / "posts"
POSTED = POSTS / "posted.json"
IST = timezone(timedelta(hours=5, minutes=30))


def today_ist():
    return datetime.now(IST).strftime("%Y-%m-%d")


def load_row(date):
    with open(CALENDAR, encoding="utf-8") as f:
        for row in csv.DictReader(f):
            if row["date"].strip() == date:
                return row
    return None


def load_posted():
    return json.loads(POSTED.read_text()) if POSTED.exists() else {}


def set_output(name, value):
    out = os.environ.get("GITHUB_OUTPUT")
    if out:
        with open(out, "a") as f:
            f.write(f"{name}={value}\n")


def prepare(date):
    if os.environ.get("GITHUB_EVENT_NAME") == "schedule" and not 15 <= datetime.now(IST).hour <= 23:
        # GitHub sometimes starts scheduled runs hours late; never post in the middle of the night
        print("Scheduled run outside the 3 PM - midnight IST posting window; skipping.")
        set_output("ready", "false")
        return
    posted = load_posted()
    if date in posted:
        set_output("ready", "false")
        if fb_enabled() and "facebook" not in posted[date] and (POSTS / date / "content.json").exists():
            print(f"{date} already on Instagram; Facebook post still missing.")
            set_output("fb_ready", "true")
        else:
            print(f"{date} already posted, nothing to do.")
        return
    out_dir = POSTS / date
    if (out_dir / "content.json").exists():
        ready = json.loads((out_dir / "content.json").read_text())
        if ready.get("slide_files") and all((out_dir / n).exists() for n in ready["slide_files"]):
            # made in advance by the "ahead" stage (prepare_ahead.yml); post exactly those slides
            print(f"Using slides prepared earlier for {date}: {ready.get('topic')}")
            set_output("ready", "true")
            return
    row = load_row(date)
    if not row:
        print(f"No calendar row for {date}. Add one to content/calendar.csv.")
        set_output("ready", "false")
        return
    content = write_post(row)
    out_dir = POSTS / date
    paths = render_post(content, out_dir)
    content["slide_files"] = [p.name for p in paths]
    content["caption_full"] = build_caption(content)
    (out_dir / "content.json").write_text(json.dumps(content, ensure_ascii=False, indent=2))
    print(f"Prepared {len(paths)} slides for {date}: {row['topic']}")
    set_output("ready", "true")


def prepare_ahead(_date=None, days=3):
    """Write + render slides for the next few days in advance. Never posts anything.
    The daily run later finds these slides and posts them on their own day as usual."""
    posted = load_posted()
    start = datetime.now(IST).date()
    made = []
    for i in range(1, days + 1):
        d = (start + timedelta(days=i)).isoformat()
        out_dir = POSTS / d
        if d in posted or (out_dir / "content.json").exists():
            print(f"{d}: already prepared or posted")
            continue
        row = load_row(d)
        if not row:
            print(f"{d}: no calendar row")
            continue
        try:
            content = write_post(row)
            paths = render_post(content, out_dir)
            content["slide_files"] = [p.name for p in paths]
            content["caption_full"] = build_caption(content)
            (out_dir / "content.json").write_text(json.dumps(content, ensure_ascii=False, indent=2))
            made.append(d)
            print(f"{d}: prepared {len(paths)} slides: {row['topic']}")
        except Exception as e:  # e.g. Gemini down; the daily run will make this day's slides itself
            print(f"::warning::{d}: could not prepare ahead ({e})")
    set_output("made", "true" if made else "false")


def public_url(date, name):
    repo = os.environ["GITHUB_REPOSITORY"]          # owner/repo, set by GitHub Actions
    branch = os.environ.get("IMAGE_BRANCH") or os.environ.get("GITHUB_REF_NAME") or "main"
    return f"https://raw.githubusercontent.com/{repo}/{branch}/posts/{date}/{name}"


def wait_public(urls, timeout=180):
    start = time.time()
    for u in urls:
        while True:
            r = requests.head(u, timeout=20)
            if r.status_code == 200 and "image" in r.headers.get("content-type", ""):
                break
            if time.time() - start > timeout:
                raise TimeoutError(f"Image not publicly reachable: {u} ({r.status_code}). Is the repo public?")
            time.sleep(5)


def publish(date):
    posted = load_posted()
    if date in posted:
        print(f"{date} already posted: {posted[date].get('permalink')}")
        return
    content = json.loads((POSTS / date / "content.json").read_text())
    urls = [public_url(date, n) for n in content["slide_files"]]
    wait_public(urls)
    media_id, link = publish_carousel(urls, content["caption_full"])
    posted[date] = {"topic": content["topic"], "media_id": media_id, "permalink": link,
                    "posted_at": datetime.now(IST).isoformat(timespec="seconds")}
    POSTED.write_text(json.dumps(posted, ensure_ascii=False, indent=2))
    print(f"Posted {date}: {link}")
    if fb_enabled():
        facebook(date)


def fb_enabled():
    return (os.environ.get("POST_TO_FACEBOOK") or "true").lower() != "false"


def facebook(date):
    """Post the same slides to the Facebook Page. Never undoes or blocks the Instagram post."""
    posted = load_posted()
    entry = posted.get(date)
    if not entry:
        print(f"{date} is not on Instagram yet; skipping Facebook.")
        return
    if "facebook" in entry:
        print(f"{date} already on Facebook: {entry['facebook']}")
        return
    content = json.loads((POSTS / date / "content.json").read_text())
    urls = [public_url(date, n) for n in content["slide_files"]]
    try:
        wait_public(urls)
        post_id, link = post_to_page(urls, content["caption_full"])
        entry["facebook"] = link
        entry.pop("facebook_error", None)
        print(f"Posted {date} to Facebook: {link}")
    except Exception as e:  # Instagram post stays; error is recorded and shown as a warning
        entry["facebook_error"] = str(e)[:500]
        print(f"::warning::Facebook post failed for {date}: {e}")
    posted[date] = entry
    POSTED.write_text(json.dumps(posted, ensure_ascii=False, indent=2))


def preview(date):
    row = load_row(date)
    if not row:
        sys.exit(f"No calendar row for {date}")
    content = write_post(row)
    out_dir = BASE / "preview" / date
    render_post(content, out_dir)
    (out_dir / "caption.txt").write_text(build_caption(content))
    print(f"Preview written to {out_dir}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("stage", choices=["prepare", "publish", "facebook", "preview", "ahead"])
    ap.add_argument("--date", default=None, help="YYYY-MM-DD (default: today in IST)")
    a = ap.parse_args()
    d = a.date or today_ist()
    {"prepare": prepare, "publish": publish, "facebook": facebook, "preview": preview,
     "ahead": prepare_ahead}[a.stage](d)
