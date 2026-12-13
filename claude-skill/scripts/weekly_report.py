"""Seven-day attendance, volume, PR and weight report."""
from datetime import date, timedelta
from collections import defaultdict
from common import load as load_data, today

def consistency(attended, planned):
    return round(100 * attended / planned, 1) if planned else 0.0

def attendance_streak(att):
    by_date = {x["date"]: x["status"] for x in att}
    run = best = 0
    previous = None
    for raw in sorted(by_date):
        day = date.fromisoformat(raw)
        if by_date[raw] != "attended":
            run = 0
        elif previous is None or day - previous == timedelta(days=1):
            run += 1
        else:
            run = 1
        best = max(best, run)
        previous = day
    return {"current": run, "best": best}

def report(d=None, end=None):
    d = d or load_data()
    end = date.fromisoformat(end or today(d["profile"].get("timezone")))
    start = end - timedelta(days=6)
    lo, hi = start.isoformat(), end.isoformat()
    att = [x for x in d["attendance"] if lo <= x["date"] <= hi]
    sessions = [x for x in d["workout_sessions"] if lo <= x["date"] <= hi]
    planned = sum(x["status"] in ("planned", "attended", "missed") for x in att)
    attended = sum(x["status"] == "attended" for x in att)
    volume, previous_best, period_best = defaultdict(float), {}, {}
    for workout in d["workout_sessions"]:
        for exercise in workout.get("exercises", []):
            for item in exercise.get("sets", []):
                load, reps = item.get("load"), item.get("reps")
                if load is None or reps is None or item.get("set_type", "working") != "working":
                    continue
                group = exercise.get("muscle_group", "unspecified")
                key = (exercise["name"], int(reps))
                if lo <= workout["date"] <= hi:
                    volume[group] += float(load) * int(reps)
                    period_best[key] = max(period_best.get(key, 0), float(load))
                elif workout["date"] < lo:
                    previous_best[key] = max(previous_best.get(key, 0), float(load))
    prs = {name + " x " + str(reps): value for (name, reps), value in period_best.items()
           if value > previous_best.get((name, reps), -1)}
    weights = [x["value"] for x in d["body_metrics"]
               if x["metric"] == "weight" and x.get("value") is not None and lo <= x["date"] <= hi]
    return {"start": lo, "end": hi, "attended": attended, "planned": planned,
            "consistency_percent": consistency(attended, planned),
            "attendance_streak": attendance_streak(att), "sessions": len(sessions),
            "muscle_group_tonnage": dict(volume), "personal_records": prs,
            "weight_readings": weights,
            "weight_average_7d": sum(weights) / len(weights) if weights else None}

if __name__ == "__main__":
    import json
    print(json.dumps(report(), indent=2))
