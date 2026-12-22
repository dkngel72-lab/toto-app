import json
import os
from datetime import datetime, timezone
from pathlib import Path
import requests

OUT_PATH = Path("public/latest_round.json")


def normalize_match(item: dict) -> dict:
    odds_1x2 = item.get("odds_1x2", {})
    h = float(odds_1x2.get("home", 2.0))
    d = float(odds_1x2.get("draw", 3.2))
    a = float(odds_1x2.get("away", 3.0))

    # 일반 강승/강패 판정 기준 (예: 1.65 이하 정배 강세)
    strong_side = None
    if h <= 1.65 and h < a:
        strong_side = "강승"
    elif a <= 1.65 and a < h:
        strong_side = "강패"

    # 1.66 ~ 2.25 중배당 구간 및 역배 후보 플래그
    in_mid_zone = any(1.66 <= x <= 2.25 for x in (h, d, a))
    upset_candidate = bool(item.get("upset_candidate", d >= 3.3 or max(h, a) >= 3.8))

    return {
        "id": str(item["id"]),
        "league": item.get("league", "리그"),
        "kickoff": item.get("kickoff", ""),
        "home": item["home"],
        "away": item["away"],
        "strong_side": strong_side,
        "in_mid_zone": in_mid_zone,
        "upset_candidate": upset_candidate,
        "odds_1x2": {"home": h, "draw": d, "away": a},
        "handicap": item.get("handicap", {"line": -1.0, "home": 2.15, "draw": 3.4, "away": 2.65}),
        "ou": item.get("ou", {"line": 2.5, "over": 1.9, "under": 1.9}),
    }


def fallback_round_151(round_no: int) -> dict:
    raw = [
        {
            "id": "151-01",
            "league": "EPL",
            "kickoff": "2026-12-26 21:30",
            "home": "아스널",
            "away": "브라이턴",
            "odds_1x2": {"home": 1.48, "draw": 4.2, "away": 6.1},
            "handicap": {"line": -1.0, "home": 2.18, "draw": 3.55, "away": 2.75},
        },
        {
            "id": "151-02",
            "league": "라리가",
            "kickoff": "2026-12-27 00:15",
            "home": "레알 마드리드",
            "away": "세비야",
            "odds_1x2": {"home": 1.42, "draw": 4.5, "away": 6.8},
            "handicap": {"line": -1.0, "home": 2.04, "draw": 3.65, "away": 2.95},
        },
        {
            "id": "151-03",
            "league": "분데스리가",
            "kickoff": "2026-12-27 23:30",
            "home": "라이프치히",
            "away": "프라이부르크",
            "odds_1x2": {"home": 1.92, "draw": 3.5, "away": 3.85},
            "handicap": {"line": -1.0, "home": 3.1, "draw": 3.7, "away": 1.95},
        },
        {
            "id": "151-04",
            "league": "세리에A",
            "kickoff": "2026-12-28 02:45",
            "home": "나폴리",
            "away": "볼로냐",
            "odds_1x2": {"home": 1.84, "draw": 3.4, "away": 4.2},
            "handicap": {"line": -1.0, "home": 2.95, "draw": 3.6, "away": 2.02},
        },
    ]
    return {
        "round": round_no,
        "updated_at": datetime.now(timezone.utc).isoformat(),
        "source": "fallback-151",
        "matches": [normalize_match(m) for m in raw],
    }


def main() -> None:
    round_no = int(os.getenv("ROUND_NO", "151"))
    feed_url = os.getenv("SOURCE_FEED_URL", "").strip()

    if feed_url:
        resp = requests.get(feed_url, timeout=20)
        resp.raise_for_status()
        payload = resp.json()
        payload["round"] = int(payload.get("round", round_no))
        payload["updated_at"] = datetime.now(timezone.utc).isoformat()
        payload["matches"] = [normalize_match(m) for m in payload.get("matches", [])]
    else:
        payload = fallback_round_151(round_no)

    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUT_PATH.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Saved {OUT_PATH} for round {payload['round']} ({len(payload['matches'])} matches)")


if __name__ == "__main__":
    main()