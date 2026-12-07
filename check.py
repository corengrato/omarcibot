import asyncio, os, pathlib, requests
from TikTokLive import TikTokLiveClient

user = os.environ["TIKTOK_USER"].strip().lstrip("@")
token = os.environ["TELEGRAM_BOT_TOKEN"]
chat = os.environ["TELEGRAM_CHAT_ID"]
state = pathlib.Path("state.txt")

def send(text):
    r = requests.post(f"https://api.telegram.org/bot{token}/sendMessage",
                      data={"chat_id": chat, "text": text}, timeout=30)
    if not r.ok:
        raise SystemExit(f"Telegram error {r.status_code}")

async def main():
    if os.environ.get("TEST") == "workflow_dispatch":
        send("Test: your TikTok LIVE checker can reach you.")
    # An error here fails the run and leaves the saved state unchanged
    live = await TikTokLiveClient(unique_id="@" + user).is_live()
    was = state.exists() and state.read_text().strip() == "live"
    if live and not was:
        send(f"@{user} is LIVE: https://www.tiktok.com/@{user}/live")
    state.write_text("live" if live else "offline")
    print("Check complete")

asyncio.run(main())
