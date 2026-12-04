"""Monthly summary."""
from common import load,today
def report(d=None,month=None):
 d=d or load(); month=month or today()[:7]; metrics=[x for x in d["body_metrics"] if x["date"].startswith(month)]; life=[x for x in d["lifestyle_daily"] if x["date"].startswith(month)]
 return {"month":month,"weight_readings":[x for x in metrics if x["metric"]=="weight"],"workout_sessions":sum(x["date"].startswith(month) for x in d["workout_sessions"]),"average_sleep_hours":sum(x["sleep_hours"] for x in life if "sleep_hours" in x)/max(1,sum("sleep_hours" in x for x in life)) if life else None}
if __name__=="__main__":
 import json; print(json.dumps(report(),indent=2))
