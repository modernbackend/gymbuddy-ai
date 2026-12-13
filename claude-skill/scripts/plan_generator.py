"""Generate equipment-aware plans; deloads are suggestions, never automatic."""
import argparse, json, re
from pathlib import Path
from common import transaction
from safety import check_text

S = {"full_body": [("A", ["Goblet squat", "Dumbbell bench press", "Seated cable row", "Romanian deadlift"]), ("B", ["Split squat", "Overhead press", "Lat pulldown", "Hip thrust"])],
     "upper_lower": [("Upper", ["Dumbbell bench press", "Row", "Overhead press", "Pulldown"]), ("Lower", ["Goblet squat", "Romanian deadlift", "Hip thrust"])],
     "PPL": [("Push", ["Chest press", "Overhead press", "Lateral raise"]), ("Pull", ["Pulldown", "Seated row", "Curl"]), ("Legs", ["Squat", "Leg curl", "Calf raise"])],
     "5x5": [("A", ["Squat", "Bench"]), ("B", ["Deadlift", "Overhead press", "Pulldown"])],
     "A/B/C/D": [("A", ["Squat", "Bench"]), ("B", ["Row", "RDL"]), ("C", ["Press", "Pulldown"]), ("D", ["Lunge", "Hip thrust"])]}
INJURY_RULES = {"back": ("deadlift", "romanian", "good morning", "back squat", "row", "bent"),
                "knee": ("squat", "lunge", "leg press", "step-up", "jump"),
                "shoulder": ("press", "raise", "dip", "upright row"),
                "wrist": ("push-up", "bench press", "curl", "front rack")}

def library():
    path = Path(__file__).resolve().parents[1] / "references" / "exercise_library.md"
    rows = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.startswith("| ") and not line.startswith("| Exercise"):
            cols = [x.strip() for x in line.strip("|").split("|")]
            if len(cols) >= 4 and cols[0] != "---":
                rows[cols[0].lower()] = (cols[1].lower(), cols[2].lower())
    return rows

def conflicts(name, injuries):
    text = name.lower()
    for injury in injuries:
        key = next((k for k in INJURY_RULES if k in injury.lower()), None)
        if key and any(term in text for term in INJURY_RULES[key]):
            return True
    return False

def personalise(exercises, equipment, injuries, catalog):
    selected = []
    for name in exercises:
        meta = catalog.get(name.lower())
        if conflicts(name, injuries):
            continue
        if equipment and meta and not any(x in meta[1] for x in equipment):
            continue
        selected.append(name)
    for name, (group, tags) in catalog.items():
        if len(selected) >= max(1, len(exercises)):
            break
        if conflicts(name, injuries) or (equipment and not any(x in tags for x in equipment)):
            continue
        if name.title() not in selected and name.title() not in [x.title() for x in selected]:
            selected.append(name.title())
    return selected

def deload_evidence(data):
    rpes = [s.get("rpe") for w in data["workout_sessions"] for e in w.get("exercises", [])
            for s in e.get("sets", []) if s.get("rpe") is not None]
    high = sum(float(x) >= 9 for x in rpes[-3:]) >= 2
    poor = any(x.get("sleep_hours", 24) < 5 for x in data["lifestyle_daily"][-3:])
    missed = sum(x.get("status") == "missed" for x in data["attendance"][-7:]) >= 2
    evidence = []
    if high: evidence.append("at least two of the last three recorded RPE values were >= 9")
    if poor: evidence.append("sleep below five hours was recorded in the last three lifestyle entries")
    if missed: evidence.append("at least two missed sessions were recorded in the last seven attendance entries")
    return evidence

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--split", choices=S, default="full_body")
    p.add_argument("--days", type=int, default=3)
    p.add_argument("--equipment", action="append", default=[])
    p.add_argument("--injuries", action="append", default=[])
    p.add_argument("--experience", choices=["beginner", "intermediate", "advanced"], default="beginner")
    p.add_argument("--reschedule", action="store_true")
    a = p.parse_args()
    if not 1 <= a.days <= 7:
        raise SystemExit("--days must be between 1 and 7")
    check_text(" ".join(a.injuries))
    catalog = library()
    with transaction() as d:
        equipment = [x.lower() for x in (a.equipment or d["profile"].get("equipment", []))]
        injuries = a.injuries or d["profile"].get("injuries_conditions", [])
        sessions = [{"name": n, "exercises": personalise(ex, equipment, injuries, catalog)}
                    for n, ex in S[a.split]]
        previous = next((x for x in reversed(d["plans"]) if x.get("split") == a.split), None)
        idx = int(previous.get("next_session_index", 0)) % len(sessions) if previous else 0
        if previous and not a.reschedule:
            completed = {x.get("plan_session") for x in d["workout_sessions"]
                         if x.get("plan_name") == previous.get("name")}
            while idx < len(sessions) and sessions[idx]["name"] in completed:
                idx = (idx + 1) % len(sessions)
        evidence = deload_evidence(d)
        row = {"name": "Starter " + a.split, "split": a.split,
               "sessions_per_week": a.days, "rotation_mode": True,
               "sessions": sessions, "next_session_index": idx,
               "experience_level": a.experience,
               "deload_suggestion": {"recommended": bool(evidence), "evidence": evidence},
               "progression_rule": "Add reps within range before small load increase; deload requires user confirmation."}
        d["plans"].append(row)
    print(json.dumps(row, indent=2))

if __name__ == "__main__":
    main()
