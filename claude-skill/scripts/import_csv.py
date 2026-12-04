"""Import normalized CSV; inspect provider headers and map explicitly."""
import argparse,csv
from common import load,save
def main():
 p=argparse.ArgumentParser(); p.add_argument("file"); p.add_argument("--date-column",default="date"); p.add_argument("--exercise-column",default="exercise"); p.add_argument("--reps-column",default="reps"); p.add_argument("--weight-column",default="weight"); a=p.parse_args(); d=load()
 with open(a.file,encoding="utf-8-sig",newline="") as f:
  for row in csv.DictReader(f):
   dt=row[a.date_column]; session=next((x for x in d["workout_sessions"] if x["date"]==dt and x.get("session_type")=="Imported"),None)
   if session is None: session={"date":dt,"session_type":"Imported","exercises":[],"provenance":"user-reported"}; d["workout_sessions"].append(session)
   session["exercises"].append({"name":row[a.exercise_column],"sets":[{"set_type":"working","reps":int(row[a.reps_column]),"load":float(row[a.weight_column]),"load_unit":d["profile"].get("weight_unit","kg"),"provenance":"user-reported"}]})
 save(d); print("CSV import complete")
if __name__=="__main__": main()
