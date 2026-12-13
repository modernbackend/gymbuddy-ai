"""Append a workout session with optional set-level logging."""
import argparse
import json
from pathlib import Path
from common import transaction, today
from strength_math import convert_weight

TYPES = {"warmup": "warm-up", "working": "working", "drop": "drop",
         "superset": "superset", "rest_pause": "rest-pause", "timed": "timed",
         "per_side": "working", "cardio": "cardio"}

def parse_set(value, target_unit, source_unit):
    parts = value.split(":")
    if len(parts) < 3 or len(parts) > 5 or not parts[0].strip():
        raise ValueError("Set must be exercise:weight:reps[:rpe][:type]")
    name, weight_text, reps_text = parts[:3]
    if not reps_text.strip():
        raise ValueError("Reps are required; no set was saved")
    try:
        reps = int(reps_text)
        weight = None if not weight_text.strip() else float(weight_text)
        rpe = None if len(parts) < 4 or not parts[3].strip() else float(parts[3])
    except ValueError as exc:
        raise ValueError("Weight, reps and RPE must be numeric") from exc
    kind = parts[4].strip().lower() if len(parts) == 5 and parts[4].strip() else "working"
    if kind not in TYPES:
        raise ValueError("Unsupported set type: " + kind)
    if reps < 1 or reps > 1000 or (weight is not None and (weight < 0 or weight > 1000)):
        raise ValueError("Weight must be 0-1000 and reps 1-1000")
    if rpe is not None and not 1 <= rpe <= 10:
        raise ValueError("RPE must be between 1 and 10")
    if weight is not None:
        weight = convert_weight(weight, source_unit, target_unit)
    row = {"set_type": TYPES[kind], "reps": reps, "load": weight,
           "provenance": "user-reported" if weight is not None else "missing",
           "reps_provenance": "user-reported",
           "load_provenance": "user-reported" if weight is not None else "missing",
           "rpe_provenance": "user-reported" if rpe is not None else "missing"}
    if weight is not None:
        row["load_unit"] = target_unit
    if rpe is not None:
        row["rpe"] = rpe
    if kind == "per_side":
        row["per_side"] = True
    return name.strip(), row

def muscle_group(name):
    source = Path(__file__).resolve().parents[1] / "references" / "exercise_library.md"
    for line in source.read_text(encoding="utf-8").splitlines():
        if line.startswith("| ") and not line.startswith("| Exercise"):
            cols = [x.strip() for x in line.strip("|").split("|")]
            if len(cols) >= 2 and cols[0].lower() == name.lower():
                return cols[1].lower()
    return "unspecified"

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--date", default=None)
    p.add_argument("--duration", type=int)
    p.add_argument("--name", default="Workout")
    p.add_argument("--exercise", action="append", default=[])
    p.add_argument("--set", dest="sets", action="append", default=[])
    p.add_argument("--weight-unit", choices=["kg", "lb"])
    p.add_argument("--notes", default="")
    p.add_argument("--plan-name")
    p.add_argument("--plan-session")
    a = p.parse_args()
    if a.duration is not None and a.duration < 0:
        raise SystemExit("Duration cannot be negative")
    with transaction() as d:
        target = d["profile"].get("weight_unit", "kg")
        source = a.weight_unit or target
        exercises = {x: {"name": x, "muscle_group": muscle_group(x), "sets": []}
                     for x in a.exercise}
        for raw in a.sets:
            try:
                name, item = parse_set(raw, target, source)
            except ValueError as exc:
                raise SystemExit(str(exc))
            exercises.setdefault(name, {"name": name, "muscle_group": muscle_group(name),
                                        "sets": []})["sets"].append(item)
        row = {"date": a.date or today(d["profile"].get("timezone")),
               "session_type": a.name, "exercises": list(exercises.values()),
               "notes": a.notes, "provenance": "user-reported"}
        if a.plan_name:
            row["plan_name"] = a.plan_name
        if a.plan_session:
            row["plan_session"] = a.plan_session
        if a.duration is not None:
            row["duration_minutes"] = a.duration
        d["workout_sessions"].append(row)
    print(json.dumps(row))

if __name__ == "__main__":
    main()
