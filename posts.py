import hashlib, os, pathlib, requests, yt_dlp

user = os.environ["TIKTOK_USER"].strip().lstrip("@")
token = os.environ["TELEGRAM_BOT_TOKEN"]
chat = os.environ["TELEGRAM_CHAT_ID"]
store = pathlib.Path("posts.txt")  # hashed IDs, so the public repo doesn't list the videos

opts = {"extract_flat": True, "playlistend": 10, "quiet": True, "no_warnings": True}
try:
    with yt_dlp.YoutubeDL(opts) as ydl:
        videos = ydl.extract_info(f"https://www.tiktok.com/@{user}", download=False)["entries"]
    videos = list(videos)
except Exception:
    raise SystemExit("Could not read TikTok posts")
if not videos:
    raise SystemExit("No posts returned")

first = not store.exists()
seen = [] if first else store.read_text().split()
for v in reversed(videos):
    key = hashlib.sha256(f"{token}:{v['id']}".encode()).hexdigest()
    if key in seen:
        continue
    if not first:
        r = requests.post(f"https://api.telegram.org/bot{token}/sendMessage", timeout=30,
            data={"chat_id": chat, "text": f"New post: https://www.tiktok.com/@{user}/video/{v['id']}"})
        if not r.ok:
            raise SystemExit(f"Telegram error {r.status_code}")
    seen.append(key)
    store.write_text("\n".join(seen[-100:]))
print("Posts checked")
