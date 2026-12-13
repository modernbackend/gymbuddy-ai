"""Monthly trends and training summary."""
from common import load,today
from weekly_report import consistency,attendance_streak
def report(d=None,month=None):
 d=d or load(); month=month or today(d["profile"].get("timezone"))[:7]; metrics=[x for x in d["body_metrics"] if x["date"].startswith(month)]; life=[x for x in d["lifestyle_daily"] if x["date"].startswith(month)]; att=[x for x in d["attendance"] if x["date"].startswith(month)]
 planned=sum(x["status"] in ("planned","attended","missed") for x in att); attended=sum(x["status"]=="attended" for x in att); volume={}; prs={}
 for w in d["workout_sessions"]:
  if not w["date"].startswith(month): continue
  for ex in w.get("exercises",[]):
   for s in ex.get("sets",[]):
    load,reps=s.get("load"),s.get("reps")
    if load is None or reps is None: continue
    if s.get("set_type","working")=="working":
     group=ex.get("muscle_group","unspecified"); volume[group]=volume.get(group,0)+float(load)*int(reps)
    prs[ex["name"]]=max(prs.get(ex["name"],0),float(load))
 sleep=[x["sleep_hours"] for x in life if "sleep_hours" in x]; weights=[x["value"] for x in metrics if x["metric"]=="weight" and x.get("value") is not None]
 return {"month":month,"weight_readings":weights,"weight_average_month":sum(weights)/len(weights) if weights else None,"workout_sessions":sum(x["date"].startswith(month) for x in d["workout_sessions"]),"attended":attended,"planned":planned,"consistency_percent":consistency(attended,planned),"attendance_streak":attendance_streak(att),"muscle_group_tonnage":volume,"personal_records":prs,"average_sleep_hours":sum(sleep)/len(sleep) if sleep else None}
if __name__=="__main__":
 import json; print(json.dumps(report(),indent=2))
