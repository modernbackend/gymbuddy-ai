"""Append a body metric with explicit provenance."""
import argparse, json
from common import transaction, today

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--date")
    p.add_argument("--metric", required=True, choices=["weight", "body_fat", "waist", "chest", "hip", "arm", "thigh", "resting_hr", "height"])
    p.add_argument("--value", type=float)
    p.add_argument("--unit")
    p.add_argument("--provenance", choices=["user-reported", "estimated", "missing"])
    a = p.parse_args()
    if not a.unit:
        raise SystemExit("Unit is required; value was not saved")
    provenance = a.provenance or ("user-reported" if a.value is not None else "missing")
    if a.value is None and provenance != "missing":
        raise SystemExit("Missing value must use provenance=missing")
    with transaction() as d:
        row = {"date": a.date or today(d["profile"].get("timezone")),
               "metric": a.metric, "value": a.value, "unit": a.unit,
               "provenance": provenance}
        d["body_metrics"].append(row)
    print(json.dumps(row))

if __name__ == "__main__":
    main()
