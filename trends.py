import os, requests
from datetime import datetime, timedelta, timezone

def find_topic(language="en"):
    key = os.getenv("YOUTUBE_API_KEY", "").strip()
    if not key:
        return None
    query = "animated short story" if language == "en" else "qisqa animatsion hikoya"
    try:
        r = requests.get("https://www.googleapis.com/youtube/v3/search",
            params={"part":"snippet","q":query,"type":"video","order":"viewCount","publishedAfter":(datetime.now(timezone.utc)-timedelta(days=30)).strftime("%Y-%m-%dT%H:%M:%SZ"),"maxResults":10,"key":key},
            timeout=30)
        r.raise_for_status()
        items = r.json().get("items", [])
        if not items:
            return None
        return items[0]["snippet"]["title"]
    except Exception as e:
        print(f"Trend lookup skipped: {e}")
        return None
