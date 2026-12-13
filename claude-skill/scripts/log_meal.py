"""Append meal facts without fabricating nutrition values."""
import argparse
import json
from common import transaction, today
from safety import check

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--date")
    p.add_argument("--type", default="meal")
    p.add_argument("--food", action="append", required=True)
    p.add_argument("--provenance", choices=["user-reported", "estimated", "missing"], default="user-reported")
    p.add_argument("--confidence", choices=["low", "medium", "high"], default="low")
    p.add_argument("--calories-target", type=float)
    p.add_argument("--sex")
    p.add_argument("--notes", default="")
    a = p.parse_args()
    if any(not x.strip() for x in a.food):
        raise SystemExit("Food name is required; empty food entries are not saved")
    with transaction() as d:
        sex = a.sex or d["profile"].get("sex")
        check(" ".join(a.food) + " " + a.notes, a.calories_target, sex)
        row = {"date": a.date or today(d["profile"].get("timezone")),
               "meal_type": a.type,
               "foods": [{"name": x.strip(), "provenance": a.provenance,
                          "confidence": a.confidence} for x in a.food]}
        d["meals"].append(row)
    print(json.dumps(row))

if __name__ == "__main__":
    main()
