"""Idempotent CSV import for Hevy, Strong, FitNotes and normalized exports."""
import argparse
import csv
import hashlib
import json
from common import transaction

MAP = {
    "hevy": {"date": ["Workout Date", "Date"], "title": ["Workout Name", "Title"],
             "exercise": ["Exercise Name", "Exercise Title"], "index": ["Set Order", "Set Index"],
             "reps": ["Reps"], "weight": ["Weight (kg)", "Weight (lb)", "Weight"],
             "rpe": ["RPE"], "duration": ["Duration (seconds)", "Duration"],
             "distance": ["Distance (meters)", "Distance"]},
    "strong": {"date": ["Date", "Workout Date"], "title": ["Workout Name", "Workout"],
               "exercise": ["Exercise Name", "Exercise"], "index": ["Set Order", "Set Index"],
               "reps": ["Reps"], "weight": ["Weight", "Weight (kg)", "Weight (lb)"],
               "duration": ["Seconds", "Duration"], "distance": ["Distance"]},
    "fitnotes": {"date": ["Date"], "title": ["Workout", "Workout Name"],
                 "exercise": ["Exercise"], "reps": ["Reps"], "weight": ["Weight", "Weight (kg)", "Weight (lb)"],
                 "category": ["Category"], "notes": ["Notes"]}}

def val(row, keys):
    for key in keys:
        if key and str(row.get(key, "")).strip():
            return str(row[key]).strip()
    return ""

def num(value, cast=float):
    try:
        return cast(value) if value else None
    except (TypeError, ValueError):
        return None

def muscle_group(name):
    from pathlib import Path
    source = Path(__file__).resolve().parents[1] / "references" / "exercise_library.md"
    for line in source.read_text(encoding="utf-8").splitlines():
        if line.startswith("| ") and not line.startswith("| Exercise"):
            cols = [x.strip() for x in line.strip("|").split("|")]
            if len(cols) >= 2 and cols[0].lower() == name.lower():
                return cols[1].lower()
    return "unspecified"

def import_rows(rows, fmt, data, columns=None, weight_unit=None):
    mapping = MAP.get(fmt, {})
    if fmt not in MAP and columns is None:
        raise ValueError("Unknown CSV format")
    def get(row, key):
        return val(row, [columns.get(key)] if columns else mapping.get(key, []))
    seen = {x.get("import_fingerprint") for w in data["workout_sessions"]
            for e in w.get("exercises", []) for x in e.get("sets", [])}
    imported, skipped, skipped_rows = 0, 0, []
    for row_number, row in enumerate(rows, start=2):
        dt = get(row, "date")
        if len(dt) >= 10 and dt[4:5] == "-" and dt[7:8] == "-":
            dt = dt[:10]
        title, exercise = get(row, "title") or "Imported", get(row, "exercise")
        if not dt or not exercise:
            skipped += 1
            skipped_rows.append(row_number)
            continue
        reps, raw_load = num(get(row, "reps"), int), num(get(row, "weight"))
        weight_header = next((k.lower() for k in row if "weight" in k.lower() and str(row[k]).strip()), "")
        source_unit = ("kg" if "(kg)" in weight_header else "lb" if "(lb)" in weight_header
                       else weight_unit)
        load = raw_load if source_unit in ("kg", "lb") else None
        set_index = num(get(row, "index"), int)
        if set_index is None:
            set_index = row_number - 1
        item = {"set_type": "working", "set_index": set_index, "reps": reps,
                "load": load,
                "provenance": "user-reported" if reps is not None else "missing",
                "reps_provenance": "user-reported" if reps is not None else "missing",
                "load_provenance": "user-reported" if load is not None else "missing"}
        if load is not None:
            item["load_unit"] = source_unit
        rpe = num(get(row, "rpe"))
        if rpe is not None and 1 <= rpe <= 10:
            item["rpe"] = rpe
            item["rpe_provenance"] = "user-reported"
        else:
            item["rpe_provenance"] = "missing"
        duration = num(get(row, "duration"), int)
        distance = num(get(row, "distance"))
        if duration is not None and duration >= 0:
            item["duration_seconds"] = duration
        if distance is not None and distance >= 0:
            unit_header = next((k.lower() for k in row if "distance" in k.lower()), "")
            unit = "m" if "meter" in unit_header else "km" if "(km)" in unit_header else "mi" if "(mi)" in unit_header else None
            if unit:
                item["distance"], item["distance_unit"] = distance, unit
        fingerprint = hashlib.sha256(json.dumps([dt, title, exercise, item],
                                                 sort_keys=True).encode()).hexdigest()
        if fingerprint in seen:
            skipped += 1
            skipped_rows.append(row_number)
            continue
        session = next((x for x in data["workout_sessions"]
                        if x["date"] == dt and x.get("session_type") == title), None)
        if session is None:
            session = {"date": dt, "session_type": title, "exercises": [],
                       "provenance": "user-reported"}
            data["workout_sessions"].append(session)
        ex = next((x for x in session["exercises"] if x["name"] == exercise), None)
        if ex is None:
            ex = {"name": exercise, "muscle_group": get(row, "category") or muscle_group(exercise),
                  "sets": []}
            session["exercises"].append(ex)
        item["import_fingerprint"] = fingerprint
        ex["sets"].append(item)
        seen.add(fingerprint)
        imported += 1
    return {"imported": imported, "skipped": skipped, "skipped_rows": skipped_rows}

def main():
    p = argparse.ArgumentParser()
    p.add_argument("file")
    p.add_argument("--format", choices=["auto", "hevy", "strong", "fitnotes", "normalized"], default="auto")
    p.add_argument("--date-column", default="date")
    p.add_argument("--exercise-column", default="exercise")
    p.add_argument("--reps-column", default="reps")
    p.add_argument("--weight-column", default="weight")
    p.add_argument("--weight-unit", choices=["kg", "lb"])
    a = p.parse_args()
    with open(a.file, encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        rows = list(reader)
        headers = set(reader.fieldnames or [])
    fmt = a.format
    if fmt == "auto":
        fmt = ("hevy" if "Workout Date" in headers or "Exercise Title" in headers
               else "fitnotes" if "Category" in headers
               else "strong" if "Exercise Name" in headers else "normalized")
    columns = ({"date": a.date_column, "exercise": a.exercise_column,
                "reps": a.reps_column, "weight": a.weight_column}
               if fmt == "normalized" else None)
    with transaction() as data:
        result = import_rows(rows, fmt, data, columns, a.weight_unit)
    print("CSV import complete: {imported} imported, {skipped} skipped; skipped rows: {skipped_rows}".format(**result))

if __name__ == "__main__":
    main()
