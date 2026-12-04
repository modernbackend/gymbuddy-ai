"""Append body metric."""
import argparse,json
from common import load,save,today
def main():
 p=argparse.ArgumentParser(); p.add_argument("--date",default=today()); p.add_argument("--metric",required=True,choices=["weight","body_fat","waist","chest","hip","arm","thigh","resting_hr","height"]); p.add_argument("--value",required=True,type=float); p.add_argument("--unit",required=True); a=p.parse_args()
 d=load(); row={"date":a.date,"metric":a.metric,"value":a.value,"unit":a.unit,"provenance":"user-reported"}; d["body_metrics"].append(row); save(d); print(json.dumps(row))
if __name__=="__main__": main()
