import os
from datetime import datetime, timedelta, timezone

import feedparser
import requests
from twilio.rest import Client

CHANNEL_ID = "UCmEO_9hLHnZE1lvMNtPgDow"  # channelId feed kanału MaciekiKlocki
NOW = datetime.now(timezone.utc)
INTERVAL = timedelta(hours=1)

TWILIO_ACCOUNT_SID = os.environ["TWILIO_ACCOUNT_SID"]
TWILIO_USERNAME = os.environ["TWILIO_USERNAME"]
TWILIO_PASSWORD = os.environ["TWILIO_PASSWORD"]
TWILIO_FROM = os.environ["TWILIO_FROM"]
TWILIO_TO = os.environ["TWILIO_TO"]


def twilio(message: str) -> None:
    client = Client(
        username=TWILIO_USERNAME,
        password=TWILIO_PASSWORD,
        account_sid=TWILIO_ACCOUNT_SID,
    )
    response = client.messages.create(
        from_=TWILIO_FROM,
        to=TWILIO_TO,
        body=message,
    )
    print(f"[{NOW}] Sent using Twilio: {response.sid}. Error: {response.error_message}")
    if response.error_code:
        print(f"[{NOW}] Error ({response.error_code}): {response.error_message}")


def ntfy(message: str, topic: str) -> None:
    print(f"[{NOW}] {message}")
    requests.post(f"https://ntfy.sh/{topic}", data=message.encode(encoding="utf-8"))


def get_new_videos(channel_id: str, since: datetime) -> list[dict[str, str]]:
    feed = feedparser.parse(
        f"https://www.youtube.com/feeds/videos.xml?channel_id={channel_id}"
    )

    new_videos = []
    for entry in feed.entries:
        published = datetime.fromisoformat(
            entry.published  # type: ignore[reportArgumentType]
        )
        if published > since:
            new_videos.append(
                {
                    "title": entry.title,
                    "link": entry.link,
                    "type": "short" if "shorts" in entry.link else "film",
                    "published": published,
                }
            )

    return new_videos


if __name__ == "__main__":
    try:
        since = NOW - INTERVAL
        videos = get_new_videos(CHANNEL_ID, since=since)
    except Exception as e:
        ntfy(type(e).__name__, topic="MaciekiKlocki-errors")
        exit(1)
    if videos:
        for v in videos:
            msg = f"Nowy {v['type']}: {v['title']}"
            ntfy(msg, topic="MaciekiKlocki")
            twilio(msg)
    else:
        print(f"[{NOW}] Brak nowych filmów od {since}.")
