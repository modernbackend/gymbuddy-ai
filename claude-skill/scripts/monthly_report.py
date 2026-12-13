"""Monthly trends with consistency, volume, PRs, streaks and rolling weight average."""
import calendar
from datetime import date, timedelta
from common import load as load_data, today
from weekly_report import consistency, attendance_streak

def report(d=None, month=None):
    d = d or load_data()
    month = month or today(d["profile"].get("timezone"))[:7]
    year, month_num = (int(x) for x in month.split("-"))
    month_end = date(year, month_num, calendar.monthrange(year, month_num)[1])
    week_start = month_end - timedelta(days=6)
    lo, hi = week_start.isoformat(), month_end.isoformat()
    metrics = [x for x in d["body_metrics"] if x["date"].startswith(month)]
    life = [x for x in d["lifestyle_daily"] if x["date"].startswith(month)]
    att = [x for x in d["attendance"] if x["date"].startswith(month)]
    planned = sum(x["status"] in ("planned", "attended", "missed") for x in att)
    attended = sum(x["status"] == "attended" for x in att)
    volume, previous_best, month_best = {}, {}, {}
    for workout in d["workout_sessions"]:
        for exercise in workout.get("exercises", []):
            for item in exercise.get("sets", []):
                load, reps = item.get("load"), item.get("reps")
                if load is None or reps is None or item.get("set_type", "working") != "working":
                    continue
                key = (exercise["name"], int(reps))
                if workout["date"].startswith(month):
                    group = exercise.get("muscle_group", "unspecified")
                    volume[group] = volume.get(group, 0) + float(load) * int(reps)
                    month_best[key] = max(month_best.get(key, 0), float(load))
                elif workout["date"] < month + "-01":
                    previous_best[key] = max(previous_best.get(key, 0), float(load))
    prs = {name + " x " + str(reps): value for (name, reps), value in month_best.items()
           if value > previous_best.get((name, reps), -1)}
    sleep = [x["sleep_hours"] for x in life if "sleep_hours" in x]
    weights = [x["value"] for x in metrics if x["metric"] == "weight" and x.get("value") is not None]
    week_weights = [x["value"] for x in d["body_metrics"]
                    if x["metric"] == "weight" and x.get("value") is not None and lo <= x["date"] <= hi]
    return {"month": month, "weight_readings": weights,
            "weight_average_month": sum(weights) / len(weights) if weights else None,
            "weight_average_7d": sum(week_weights) / len(week_weights) if week_weights else None,
            "workout_sessions": sum(x["date"].startswith(month) for x in d["workout_sessions"]),
            "attended": attended, "planned": planned,
            "consistency_percent": consistency(attended, planned),
            "attendance_streak": attendance_streak(att), "muscle_group_tonnage": volume,
            "personal_records": prs,
            "average_sleep_hours": sum(sleep) / len(sleep) if sleep else None}

if __name__ == "__main__":
    import json
    print(json.dumps(report(), indent=2))
