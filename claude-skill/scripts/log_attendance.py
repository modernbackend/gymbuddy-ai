"""Log gym attendance."""
import argparse,json
from common import load,save,today
def main():
 p=argparse.ArgumentParser(); p.add_argument("--date",default=today()); p.add_argument("--status",choices=["attended","missed","rest","planned"],default="attended"); p.add_argument("--duration",type=int); a=p.parse_args()
 d=load(); row={"date":a.date,"status":a.status,"duration_minutes":a.duration,"provenance":"user-reported"}; d["attendance"]=[x for x in d["attendance"] if x["date"]!=a.date]+[row]; save(d); print(json.dumps(row))
if __name__=="__main__": main()
