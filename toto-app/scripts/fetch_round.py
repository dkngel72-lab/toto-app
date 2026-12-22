import json
import os
from datetime import datetime, timezone, timedelta
from urllib.request import urlopen, Request

OUT_PATH = os.environ.get("OUT_PATH", "public/latest_round.json")
FEED_URL = os.environ.get("TOTO_SOURCE_URL", "").strip()
KST = timezone(timedelta(hours=9))

def fetch_remote(url: str):
    req = Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urlopen(req, timeout=20) as resp:
        return json.loads(resp.read().decode("utf-8"))

def main():
    now_kst = datetime.now(KST).isoformat()
    data = None

    if FEED_URL:
        try:
            data = fetch_remote(FEED_URL)
        except Exception as e:
            print(f"Remote fetch failed: {e}")

    if not isinstance(data, dict) or not data.get("round"):
        data = {
            "round": 151,
            "updated_at": now_kst,
            "source": "fallback-151",
            "matches": [],
        }
    else:
        data.setdefault("updated_at", now_kst)
        data.setdefault("source", "remote-feed")

    os.makedirs(os.path.dirname(OUT_PATH), exist_ok=True)
    with open(OUT_PATH, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

if __name__ == "__main__":
    main()
