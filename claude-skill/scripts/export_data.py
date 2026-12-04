"""Export JSON or workout CSV."""
import argparse,csv,json
from common import load,home
def main():
 p=argparse.ArgumentParser(); p.add_argument("--format",choices=["json","csv"],default="json"); a=p.parse_args(); d=load(); out=home()/("export.json" if a.format=="json" else "workouts.csv")
 if a.format=="json": out.write_text(json.dumps(d,indent=2),encoding="utf-8")
 else:
  with out.open("w",newline="",encoding="utf-8") as f:
   w=csv.writer(f); w.writerow(["date","session","exercise","reps","load","unit","rpe"])
   for s in d["workout_sessions"]:
    for ex in s.get("exercises",[]):
     for x in ex.get("sets",[]): w.writerow([s["date"],s.get("session_type"),ex["name"],x.get("reps"),x.get("load"),x.get("load_unit"),x.get("rpe")])
 print(out)
if __name__=="__main__": main()
