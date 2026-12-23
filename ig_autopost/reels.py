"""Scheduled Reels for Super Deals India (the Baggu ad series and the Dealu: The Art of Deals series).

Stages (run by GitHub Actions, see .github/workflows/reels.yml):
  python -m ig_autopost.reels prepare   -> picks the earliest due, not-yet-posted row of
                                           content/reels_calendar.csv and renders that episode
  python -m ig_autopost.reels publish   -> uploads the video to Instagram as a Reel (and to the
                                           Facebook Page as a Reel), records it in posts/reels_posted.json
  python -m ig_autopost.reels publish --dry-run  -> uploads to Instagram and waits for processing,
                                           but never publishes anything (safe test)

The video is uploaded straight from the runner (resumable upload), so it never needs a public URL.
"""
import argparse
import csv
import json
import os
import shutil
import subprocess
import sys
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path

import requests

BASE = Path(__file__).resolve().parent.parent
CALENDAR = BASE / "content" / "reels_calendar.csv"
POSTED = BASE / "posts" / "reels_posted.json"
SERIES = BASE / "reels" / "series"
PREBUILT = BASE / "reels" / "dealu"  # finished Dealu episodes, posted as they are (no render step)
WORK = BASE / "reels" / "build"
STATE = WORK / "pending.json"
IST = timezone(timedelta(hours=5, minutes=30))

API_VERSION = os.environ.get("IG_API_VERSION") or "v24.0"
GRAPH = f"https://graph.facebook.com/{API_VERSION}"
RUPLOAD_IG = f"https://rupload.facebook.com/ig-api-upload/{API_VERSION}"
RUPLOAD_FB = f"https://rupload.facebook.com/video-upload/{API_VERSION}"


# ------------------------------------------------------------------ helpers
def today_ist():
    return datetime.now(IST).strftime("%Y-%m-%d")


def load_posted():
    return json.loads(POSTED.read_text(encoding="utf-8")) if POSTED.exists() else {}


def save_posted(posted):
    POSTED.parent.mkdir(parents=True, exist_ok=True)
    POSTED.write_text(json.dumps(posted, ensure_ascii=False, indent=2), encoding="utf-8")


def load_rows():
    with open(CALENDAR, encoding="utf-8", newline="") as f:
        return [r for r in csv.DictReader(f) if r.get("date", "").strip()]


def caption_of(row):
    # In the CSV, "||" marks a line break (keeps every row on one line)
    return "\n".join(part.strip() for part in row["caption"].split("||")).strip()


def set_output(name, value):
    out = os.environ.get("GITHUB_OUTPUT")
    if out:
        with open(out, "a") as f:
            f.write(f"{name}={value}\n")


def _check(r, what):
    if r.status_code >= 400:
        raise RuntimeError(f"{what} error {r.status_code}: {r.text}")
    return r.json()


def _token():
    return os.environ["IG_ACCESS_TOKEN"]


# ------------------------------------------------------------------ prepare
def posted_episodes(posted=None):
    posted = load_posted() if posted is None else posted
    return {v.get("episode") for v in posted.values()}


def pick_row(date, force_date=False):
    """The row to post now: the given date if forced, else the earliest due row not posted yet.
    A row counts as posted when its episode is in posts/reels_posted.json."""
    done = posted_episodes()
    rows = load_rows()
    if force_date:
        same_day = [r for r in rows if r["date"].strip() == date]
        return next((r for r in same_day if r["episode"].strip() not in done), same_day[0] if same_day else None)
    due = sorted((r for r in rows if r["date"].strip() <= date and r["episode"].strip() not in done
                  and not r["episode"].strip().startswith("promo")),  # promo rows post only via --episode
                 key=lambda r: r["date"])
    return due[0] if due else None


# Scheduled runs post only inside this IST window. GitHub can start a scheduled run hours late,
# so several cron times are set and any run outside the window simply waits for the next one.
WINDOW_IST = (19, 30, 23, 59)          # Mon-Fri: 7:30 PM to midnight
WINDOW_IST_WEEKEND = (20, 30, 23, 59)  # Sat-Sun: 8:30 PM to midnight


def in_window(now=None):
    now = now or datetime.now(IST)
    w = WINDOW_IST_WEEKEND if now.weekday() >= 5 else WINDOW_IST
    start = now.replace(hour=w[0], minute=w[1], second=0, microsecond=0)
    end = now.replace(hour=w[2], minute=w[3], second=0, microsecond=0)
    return start <= now <= end


def prepare(date, force_date=False, episode=None):
    if episode:  # one-off post of a named row (e.g. promo_website), at once, outside the daily limit
        row = next((r for r in load_rows() if r["episode"].strip() == episode), None)
        if not row:
            raise SystemExit(f"No calendar row for episode {episode}")
        if episode in posted_episodes(load_posted()):
            print(f"{episode} is already posted."); set_output("ready", "false"); return
        return _prepare_row(row)
    # scheduled runs and undated triggers (e.g. the old cron-job.org 1 PM call) wait for the window;
    # a manual run with a date posts at once
    if not force_date and not in_window():
        print(f"Outside the posting window ({datetime.now(IST):%H:%M} IST). Nothing posted; the next run will post.")
        set_output("ready", "false")
        return
    if not force_date:  # scheduled runs and the cron-job.org 1 PM trigger: at most one Reel per day
        today = datetime.now(IST).strftime("%Y-%m-%d")
        if any(str(v.get("posted_at", "")).startswith(today) and not str(v.get("episode", "")).startswith("promo")
               for v in load_posted().values()):
            print("A Reel was already posted today; a missed Reel waits for tomorrow.")
            set_output("ready", "false")
            return
    row = pick_row(date, force_date)
    if not row:
        print(f"No Reel due on {date} (or all due Reels are already posted).")
        set_output("ready", "false")
        return
    _prepare_row(row)


def _prepare_row(row):
    ep = row["episode"].strip()
    posted = load_posted()
    if ep in posted_episodes(posted):
        print(f"{ep} is already posted.")
        set_output("ready", "false")
        return
    key = row["date"].strip()
    if key in posted:  # two Reels on one date: keep both records
        key = f"{key}_{ep}"
    WORK.mkdir(parents=True, exist_ok=True)
    prebuilt = (PREBUILT / f"{ep}.mp4").exists()
    if ep.startswith("dealu") or prebuilt:
        src = PREBUILT / f"{ep}.mp4"
        if not src.exists():
            raise FileNotFoundError(f"{src} is missing: upload it to reels/dealu/ first")
        print(f"Using the finished video {src.name} for {key}")
        video = WORK / f"SuperDealsIndia_{ep}.mp4"
        shutil.copyfile(src, video)
    else:
        print(f"Rendering {ep} for {key} ...")
        subprocess.check_call([sys.executable, "run.py", ep, "build"], cwd=SERIES)
        sys.path.insert(0, str(SERIES))
        import importlib
        filename = importlib.import_module(ep).FILENAME
        video = WORK / filename
        shutil.copyfile(SERIES / "out" / filename, video)
    repo = os.environ.get("GITHUB_REPOSITORY")
    public_url = (f"https://raw.githubusercontent.com/{repo}/main/reels/dealu/{ep}.mp4"
                  if repo and (ep.startswith("dealu") or prebuilt) else None)
    cover = PREBUILT / f"{ep}_cover.jpg"  # optional custom Reel cover, e.g. reels/dealu/dealu7_cover.jpg
    cover_url = (f"https://raw.githubusercontent.com/{repo}/main/reels/dealu/{ep}_cover.jpg"
                 if repo and cover.exists() else None)
    STATE.write_text(json.dumps({"date": key, "episode": ep, "video": str(video), "public_url": public_url,
                                 "cover_url": cover_url,
                                 "caption": caption_of(row),
                                 "thumb_offset_ms": int(row.get("thumb_offset_ms") or 14000)},
                                ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Ready: {video} ({video.stat().st_size // 1024} KB)")
    set_output("ready", "true")
    set_output("video", str(video))


# ------------------------------------------------------------------ Instagram
def ig_wait(container_id, timeout=900):
    start = time.time()
    while time.time() - start < timeout:
        info = _check(requests.get(f"{GRAPH}/{container_id}", params={
            "fields": "status_code,status", "access_token": _token()}, timeout=30), "Instagram status")
        code = info.get("status_code")
        if code == "FINISHED":
            return
        if code in ("ERROR", "EXPIRED"):
            raise RuntimeError(f"Instagram could not process the video: {info}")
        time.sleep(10)
    raise TimeoutError(f"Instagram still processing after {timeout}s (container {container_id})")


def _recent_media_ids(ig_id):
    try:
        data = _check(requests.get(f"{GRAPH}/{ig_id}/media", params={
            "fields": "id", "limit": 5, "access_token": _token()}, timeout=30), "Instagram media")
        return [m["id"] for m in data.get("data", [])]
    except Exception:
        return []


def _ig_container(extra, caption, thumb_offset_ms, cover_url=None):
    ig_id = os.environ["IG_USER_ID"]
    data = {"media_type": "REELS", "caption": caption, "share_to_feed": "true",
            "thumb_offset": str(thumb_offset_ms), "access_token": _token()}
    if cover_url:
        data["cover_url"] = cover_url
    data.update(extra)
    r = requests.post(f"{GRAPH}/{ig_id}/media", data=data, timeout=60)
    if r.status_code >= 400 and cover_url:  # a cover problem never blocks the Reel: fall back to thumb_offset
        print(f"::warning::Instagram refused the cover image ({r.status_code}); using thumb_offset instead")
        data.pop("cover_url")
        r = requests.post(f"{GRAPH}/{ig_id}/media", data=data, timeout=60)
    return _check(r, "Instagram create container")


def ig_upload(video, caption, thumb_offset_ms, public_url=None, cover_url=None):
    """Create a Reels container, upload the file and wait for processing. Returns the container id.
    Instagram's upload server sometimes answers 'ProcessingFailedError' for a good file, so each
    try starts a fresh container; after the direct uploads, a public URL (if any) is tried."""
    data = Path(video).read_bytes()
    last = None
    for attempt in range(3):
        try:
            res = _ig_container({"upload_type": "resumable"}, caption, thumb_offset_ms, cover_url)
            cid = res["id"]
            up = requests.post(res.get("uri") or f"{RUPLOAD_IG}/{cid}", headers={
                "Authorization": f"OAuth {_token()}", "offset": "0", "file_size": str(len(data)),
                "Content-Type": "application/octet-stream"}, data=data, timeout=300)
            _check(up, "Instagram video upload")
            ig_wait(cid)
            return cid
        except Exception as e:
            last = e
            print(f"::warning::Instagram upload try {attempt + 1} failed: {e}")
            time.sleep(30 * (attempt + 1))
    if public_url:
        print(f"Trying Instagram upload from the public URL {public_url}")
        cid = _ig_container({"video_url": public_url}, caption, thumb_offset_ms, cover_url)["id"]
        ig_wait(cid)
        return cid
    raise last


def ig_publish(cid):
    ig_id = os.environ["IG_USER_ID"]
    before = _recent_media_ids(ig_id)
    media_id = None
    for attempt in range(4):
        r = requests.post(f"{GRAPH}/{ig_id}/media_publish", data={
            "creation_id": cid, "access_token": _token()}, timeout=90)
        if r.status_code < 400:
            media_id = r.json()["id"]
            break
        transient = r.status_code >= 500 or '"is_transient":true' in r.text
        if not transient or attempt == 3:
            raise RuntimeError(f"Instagram publish error {r.status_code}: {r.text}")
        # Instagram sometimes publishes and still returns an error: check before retrying
        time.sleep(30)
        new_ids = [m for m in _recent_media_ids(ig_id) if m not in before]
        if new_ids:
            media_id = new_ids[0]
            break
    link = None
    try:
        link = _check(requests.get(f"{GRAPH}/{media_id}", params={
            "fields": "permalink", "access_token": _token()}, timeout=30), "Instagram permalink").get("permalink")
    except Exception as e:
        print(f"::warning::Posted, but could not read the link: {e}")
    return media_id, link


# ------------------------------------------------------------------ Facebook
def fb_page():
    """Return (page_id, page_access_token) for the Page linked to the Instagram account (or FB_PAGE_ID)."""
    want = os.environ.get("FB_PAGE_ID")
    ig_id = os.environ.get("IG_USER_ID")
    pages = _check(requests.get(f"{GRAPH}/me/accounts", params={
        "fields": "id,name,access_token,instagram_business_account", "limit": 50,
        "access_token": _token()}, timeout=30), "Facebook pages").get("data", [])
    for p in pages:
        linked = (p.get("instagram_business_account") or {}).get("id")
        if (want and p["id"] == want) or (not want and linked == ig_id):
            return p["id"], p["access_token"]
    if len(pages) == 1 and not want:
        return pages[0]["id"], pages[0]["access_token"]
    raise RuntimeError("Facebook Page not found for this token. Set FB_PAGE_ID or check the Page access.")


def fb_reel(video, caption):
    page_id, ptoken = fb_page()
    start = _check(requests.post(f"{GRAPH}/{page_id}/video_reels", data={
        "upload_phase": "start", "access_token": ptoken}, timeout=60), "Facebook reel start")
    vid = start["video_id"]
    data = Path(video).read_bytes()
    _check(requests.post(start.get("upload_url") or f"{RUPLOAD_FB}/{vid}", headers={
        "Authorization": f"OAuth {ptoken}", "offset": "0", "file_size": str(len(data))},
        data=data, timeout=300), "Facebook reel upload")
    _check(requests.post(f"{GRAPH}/{page_id}/video_reels", data={
        "upload_phase": "finish", "video_id": vid, "video_state": "PUBLISHED",
        "description": caption, "access_token": ptoken}, timeout=60), "Facebook reel publish")
    return vid, f"https://www.facebook.com/reel/{vid}"


def fb_enabled():
    return (os.environ.get("POST_TO_FACEBOOK") or "true").lower() != "false"


# ------------------------------------------------------------------ publish
def publish(dry_run=False):
    if not STATE.exists():
        print("Nothing prepared.")
        return
    job = json.loads(STATE.read_text(encoding="utf-8"))
    key = job["date"]
    posted = load_posted()
    if key in posted and "instagram" in posted[key]:
        print(f"{key} already on Instagram: {posted[key]['instagram']}")
    else:
        cid = ig_upload(job["video"], job["caption"], job["thumb_offset_ms"], job.get("public_url"), job.get("cover_url"))
        if dry_run:
            print(f"DRY RUN OK: Instagram accepted and processed {job['episode']} (container {cid}). "
                  "Nothing was published.")
            return
        media_id, link = ig_publish(cid)
        posted[key] = {"episode": job["episode"], "media_id": media_id, "instagram": link,
                       "posted_at": datetime.now(IST).isoformat(timespec="seconds")}
        save_posted(posted)
        print(f"Posted {job['episode']} to Instagram: {link}")
    if dry_run:
        return
    entry = posted[key]
    if fb_enabled() and "facebook" not in entry:
        try:  # a Facebook problem never undoes or blocks the Instagram Reel
            vid, flink = fb_reel(job["video"], job["caption"])
            entry["facebook"] = flink
            entry.pop("facebook_error", None)
            print(f"Posted {job['episode']} to Facebook: {flink}")
        except Exception as e:
            entry["facebook_error"] = str(e)[:500]
            print(f"::warning::Facebook Reel failed for {key}: {e}")
        posted[key] = entry
        save_posted(posted)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("stage", choices=["prepare", "publish"])
    ap.add_argument("--date", default=None, help="YYYY-MM-DD. With prepare: post exactly this calendar row.")
    ap.add_argument("--dry-run", action="store_true", help="publish: upload and check only, never post")
    ap.add_argument("--episode", default=None, help="prepare: post this calendar row's episode now (e.g. promo_website)")
    a = ap.parse_args()
    if a.stage == "prepare":
        prepare(a.date or today_ist(), force_date=bool(a.date), episode=a.episode)
    else:
        publish(dry_run=a.dry_run)
