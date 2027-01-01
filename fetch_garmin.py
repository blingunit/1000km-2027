import json
import os
from datetime import datetime, timezone
from garminconnect import Garmin

YEAR = 2027
GOAL_KM = 1000.0

def main():
    email = os.environ.get("GARMIN_EMAIL")
    password = os.environ.get("GARMIN_PASSWORD")

    if not email or not password:
        raise ValueError("GARMIN_EMAIL või GARMIN_PASSWORD puudub keskkonnamuutujatest!")

    print("Login sisse Garmin Connecti...")
    client = Garmin(email, password)
    client.login()

    start_date = f"{YEAR}-01-01"
    end_date = f"{YEAR}-12-31"

    print(f"Laen alla jalutuskäigud vahemikus {start_date} kuni {end_date}...")
    activities = client.get_activities_by_date(start_date, end_date, "walking")

    total_meters = 0.0
    walks = []

    for act in activities:
        distance_m = act.get("distance") or 0.0
        duration_s = act.get("duration") or 0.0
        start_local = act.get("startTimeLocal", "")
        date_str = start_local.split(" ")[0] if start_local else ""

        total_meters += distance_m
        walks.append({
            "date": date_str,
            "name": act.get("activityName") or "Jalutuskäik",
            "distance_km": round(distance_m / 1000.0, 2),
            "duration_min": round(duration_s / 60.0)
        })

    # Sorteeri uusimad ettepoole
    walks.sort(key=lambda x: x["date"], reverse=True)

    data = {
        "year": YEAR,
        "goal_km": GOAL_KM,
        "total_km": round(total_meters / 1000.0, 2),
        "walk_count": len(walks),
        "last_updated": datetime.now(timezone.utc).isoformat(),
        "recent_walks": walks[:15]
    }

    with open("data.json", "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

    print(f"Valmis! Kokku {data['total_km']} km ({data['walk_count']} jalutuskäiku).")

if __name__ == "__main__":
    main()

