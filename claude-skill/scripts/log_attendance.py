"""Log gym attendance with explicit field provenance."""
import argparse
import json
from common import transaction, today

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--date")
    p.add_argument("--status", choices=["attended", "missed", "rest", "planned"], default="attended")
    p.add_argument("--duration", type=int)
    p.add_argument("--provenance", choices=["user-reported", "estimated", "missing"], default="user-reported")
    a = p.parse_args()
    if a.duration is not None and a.duration < 0:
        raise SystemExit("Duration cannot be negative")
    with transaction() as d:
        row = {"date": a.date or today(d["profile"].get("timezone")),
               "status": a.status, "provenance": a.provenance,
               "status_provenance": a.provenance,
               "duration_provenance": a.provenance if a.duration is not None else "missing"}
        if a.duration is not None:
            row["duration_minutes"] = a.duration
        d["attendance"] = [x for x in d["attendance"] if x["date"] != row["date"]] + [row]
    print(json.dumps(row))

if __name__ == "__main__":
    main()
