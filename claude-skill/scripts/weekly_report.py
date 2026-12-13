"""Seven-day attendance, volume, PR and weight report."""
from datetime import date,timedelta
from collections import defaultdict
from common import load,today
def consistency(attended,planned): return round(100*attended/planned,1) if planned else 0.0
def attendance_streak(att):
 by_date={x["date"]:x["status"] for x in att}; run=best=0; previous=None
 for raw in sorted(by_date):
  day=date.fromisoformat(raw)
  if by_date[raw]!="attended": run=0
  elif previous is None or day-previous==timedelta(days=1): run+=1
  else: run=1
  best=max(best,run); previous=day
 return {"current":run,"best":best}
def report(d=None,end=None):
 d=d or load(); end=date.fromisoformat(end or today(d["profile"].get("timezone"))); start=end-timedelta(days=6); lo,hi=start.isoformat(),end.isoformat()
 att=[x for x in d["attendance"] if lo<=x["date"]<=hi]; sessions=[x for x in d["workout_sessions"] if lo<=x["date"]<=hi]
 planned=sum(x["status"] in ("planned","attended","missed") for x in att); attended=sum(x["status"]=="attended" for x in att); volume=defaultdict(float); best={}
 for w in d["workout_sessions"]:
  for ex in w.get("exercises",[]):
   for s in ex.get("sets",[]):
    load,reps=s.get("load"),s.get("reps")
    if load is None or reps is None: continue
    if lo<=w["date"]<=hi and s.get("set_type","working")=="working": volume[ex.get("muscle_group","unspecified")]+=float(load)*int(reps)
    key=(ex["name"],int(reps)); best[key]=max(best.get(key,0),float(load))
 prs={name+" x "+str(reps):load for (name,reps),load in best.items()}
 weights=[x["value"] for x in d["body_metrics"] if x["metric"]=="weight" and x.get("value") is not None and lo<=x["date"]<=hi]
 return {"start":lo,"end":hi,"attended":attended,"planned":planned,"consistency_percent":consistency(attended,planned),"attendance_streak":attendance_streak(att),"sessions":len(sessions),"muscle_group_tonnage":dict(volume),"personal_records":prs,"weight_readings":weights,"weight_average_7d":sum(weights)/len(weights) if weights else None}
if __name__=="__main__":
 import json; print(json.dumps(report(),indent=2))
