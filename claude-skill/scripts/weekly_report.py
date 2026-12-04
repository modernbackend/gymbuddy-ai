"""Seven-day report from local records."""
from datetime import date,timedelta
from collections import defaultdict
from common import load,today
def report(d=None,end=None):
 d=d or load(); end=date.fromisoformat(end or today(d["profile"].get("timezone","Asia/Kolkata"))); start=end-timedelta(days=6); lo,hi=start.isoformat(),end.isoformat()
 att=[x for x in d["attendance"] if lo<=x["date"]<=hi]; sessions=[x for x in d["workout_sessions"] if lo<=x["date"]<=hi]; vol=defaultdict(float)
 for w in sessions:
  for ex in w.get("exercises",[]):
   for s in ex.get("sets",[]):
    if s.get("set_type","working")=="working" and "load" in s and "reps" in s: vol[ex.get("muscle_group","unspecified")]+=s["load"]*s["reps"]
 weights=[x["value"] for x in d["body_metrics"] if x["metric"]=="weight" and lo<=x["date"]<=hi]
 return {"start":lo,"end":hi,"attended":sum(x["status"]=="attended" for x in att),"planned":sum(x["status"] in ("planned","attended","missed") for x in att),"sessions":len(sessions),"muscle_group_tonnage":dict(vol),"weight_readings":weights,"weight_average_7d":sum(weights)/len(weights) if weights else None}
if __name__=="__main__":
 import json; print(json.dumps(report(),indent=2))
