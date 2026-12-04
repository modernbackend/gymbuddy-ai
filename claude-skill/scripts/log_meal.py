"""Append meal; calories/macros are not fabricated."""
import argparse,json
from common import load,save,today
def main():
 p=argparse.ArgumentParser(); p.add_argument("--date",default=today()); p.add_argument("--type",default="meal"); p.add_argument("--food",action="append",required=True); a=p.parse_args()
 d=load(); row={"date":a.date,"meal_type":a.type,"foods":[{"name":x,"provenance":"user-reported"} for x in a.food]}; d["meals"].append(row); save(d); print(json.dumps(row))
if __name__=="__main__": main()
