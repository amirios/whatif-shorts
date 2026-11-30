"""Upload the OLDEST video marked "NOT published yet" in topics.md to YouTube (one per run).

Needs repo secrets YT_CLIENT_ID, YT_CLIENT_SECRET, YT_REFRESH_TOKEN (scope youtube.upload).
Flag files written for the other parts of the pipeline:
  .github/youtube_api_active  -> uploads come out PUBLIC; the Claude routine stops using Windsor.
  .github/youtube_api_locked  -> Google forced the upload to PRIVATE (API project not audited yet);
                                 this workflow stops uploading until the file is deleted.
"""
import os, re, sys, json, pathlib

ROOT = pathlib.Path(__file__).resolve().parents[2]
TOPICS = ROOT / "topics.md"
ACTIVE = ROOT / ".github/youtube_api_active"
LOCKED = ROOT / ".github/youtube_api_locked"
LINE = re.compile(r"^- \[x\] (?:\[([A-Z/]+)\] )?(.+?) \((\d{4}-\d\d-\d\d), video ready in (videos/\S+\.mp4) — NOT published yet\)\s*$")
EMOJI = {"SPACE": "🚀", "SIZE": "🐜", "TIME": "⏳", "OCEAN": "🌊", "HOME": "🚪", "NATURE": "🌿", "CITY/FUTURE": "🌆", "ANIMALS": "🐱"}
TAGS = {"SPACE": "space", "SIZE": "tiny", "TIME": "time", "OCEAN": "ocean", "HOME": "mystery", "NATURE": "nature", "CITY/FUTURE": "future", "ANIMALS": "animals"}


def out(k, v):
    if os.environ.get("GITHUB_OUTPUT"):
        with open(os.environ["GITHUB_OUTPUT"], "a") as f:
            f.write(f"{k}={v}\n")


def main():
    if LOCKED.exists():
        print("youtube_api_locked present: waiting for the API audit, nothing uploaded."); return
    need = ["YT_CLIENT_ID", "YT_CLIENT_SECRET", "YT_REFRESH_TOKEN"]
    if not all(os.environ.get(k) for k in need):
        print("YouTube secrets not set yet, nothing to do."); return
    lines = TOPICS.read_text().splitlines()
    idx = next((i for i, l in enumerate(lines) if LINE.match(l)), None)
    if idx is None:
        print("Queue empty."); return
    theme, question, date, path = LINE.match(lines[idx]).groups()
    theme = theme or ""
    video = ROOT / path
    if not video.exists():
        sys.exit(f"missing file {path}")

    from google.oauth2.credentials import Credentials
    from googleapiclient.discovery import build
    from googleapiclient.errors import HttpError
    from googleapiclient.http import MediaFileUpload

    creds = Credentials(None, refresh_token=os.environ["YT_REFRESH_TOKEN"], token_uri="https://oauth2.googleapis.com/token",
                        client_id=os.environ["YT_CLIENT_ID"], client_secret=os.environ["YT_CLIENT_SECRET"],
                        scopes=["https://www.googleapis.com/auth/youtube.upload"])
    yt = build("youtube", "v3", credentials=creds, cache_discovery=False)
    title = f"{question} {EMOJI.get(theme, '✨')} #shorts"[:100]
    extra = TAGS.get(theme, "scifi")
    body = {
        "snippet": {
            "title": title,
            "description": f"{question}\nWhat would you do? Tell me in the comments 👇\n\n#whatif #shorts #scifi #animation #3d #{extra}",
            "tags": ["what if", "shorts", "sci-fi", "animation", "3d", extra, "what if that happened"],
            "categoryId": "24",
        },
        "status": {"privacyStatus": "public", "selfDeclaredMadeForKids": False},
    }
    try:
        req = yt.videos().insert(part="snippet,status", body=body, media_body=MediaFileUpload(str(video), mimetype="video/mp4", resumable=True, chunksize=8 * 1024 * 1024))
        resp = None
        while resp is None:
            _, resp = req.next_chunk()
    except HttpError as e:
        txt = str(e)
        if any(r in txt for r in ("quotaExceeded", "uploadLimitExceeded", "rateLimitExceeded")):
            print("::warning::YouTube quota/limit reached, will retry next run:", txt[:300]); return
        raise
    vid = resp["id"]
    privacy = resp.get("status", {}).get("privacyStatus", "?")
    url = f"https://www.youtube.com/watch?v={vid}"
    print("uploaded", path, url, "privacy:", privacy)
    if privacy != "public":
        LOCKED.write_text(json.dumps({"video": path, "url": url, "privacy": privacy,
                                      "note": "Unaudited API project: YouTube forced the upload to private. Delete this file once the audit is approved."}, indent=1) + "\n")
        out("msg", f"YouTube API locked to private ({path}); waiting for audit")
        return  # keep the topics line as NOT published so Windsor can still post it publicly
    lines[idx] = lines[idx].replace(f"video ready in {path} — NOT published yet", url)
    TOPICS.write_text("\n".join(lines) + "\n")
    if not ACTIVE.exists():
        ACTIVE.write_text("YouTube uploads are done by .github/workflows/publish.yml\n")
    out("msg", f"Publish {path} -> {url}")


if __name__ == "__main__":
    main()
