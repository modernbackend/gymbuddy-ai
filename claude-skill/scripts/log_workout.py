"""Append a simple workout session."""
import argparse,json
from common import load,save,today
def main():
 p=argparse.ArgumentParser(); p.add_argument("--date",default=today()); p.add_argument("--duration",type=int); p.add_argument("--name",default="Workout"); p.add_argument("--exercise",action="append",default=[]); p.add_argument("--notes",default=""); a=p.parse_args()
 d=load(); row={"date":a.date,"session_type":a.name,"duration_minutes":a.duration,"exercises":[{"name":x,"sets":[]} for x in a.exercise],"notes":a.notes,"provenance":"user-reported"}; d["workout_sessions"].append(row); save(d); print(json.dumps(row))
if __name__=="__main__": main()
