import json
import os
from collections import defaultdict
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
    total_seconds = 0.0
    longest_km = 0.0
    walks = []
    monthly_km = [0.0] * 12
    daily_km = defaultdict(float)

    for act in activities:
        distance_m = act.get("distance") or 0.0
        duration_s = act.get("duration") or 0.0
        start_local = act.get("startTimeLocal", "")
        date_str = start_local.split(" ")[0] if start_local else ""

        dist_km = distance_m / 1000.0
        total_meters += distance_m
        total_seconds += duration_s
        if dist_km > longest_km:
            longest_km = dist_km

        if date_str and len(date_str) >= 7:
            try:
                month_idx = int(date_str[5:7]) - 1
                if 0 <= month_idx < 12:
                    monthly_km[month_idx] += dist_km
            except ValueError:
                pass
            daily_km[date_str] += dist_km

        walks.append({
            "date": date_str,
            "name": act.get("activityName") or "Jalutuskäik",
            "distance_km": round(dist_km, 2),
            "duration_min": round(duration_s / 60.0)
        })

    walks.sort(key=lambda x: x["date"], reverse=True)

    # Päevade kaupa kumulatiivne jada graafiku jaoks
    sorted_days = sorted(daily_km.keys())
    daily_series = []
    running_total = 0.0
    for d in sorted_days:
        running_total += daily_km[d]
        daily_series.append({
            "date": d,
            "km": round(daily_km[d], 2),
            "cumulative_km": round(running_total, 2)
        })

    data = {
        "year": YEAR,
        "goal_km": GOAL_KM,
        "total_km": round(total_meters / 1000.0, 2),
        "total_hours": round(total_seconds / 3600.0, 1),
        "longest_walk_km": round(longest_km, 2),
        "walk_count": len(walks),
        "active_days": len(daily_km),
        "monthly_km": [round(m, 2) for m in monthly_km],
        "daily_series": daily_series,
        "last_updated": datetime.now(timezone.utc).isoformat(),
        "recent_walks": walks[:15]
    }

    with open("data.json", "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

    print(f"Valmis! Kokku {data['total_km']} km ({data['walk_count']} jalutuskäiku).")

if __name__ == "__main__":
    main()
