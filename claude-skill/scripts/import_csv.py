"""Idempotent CSV import for Hevy, Strong, FitNotes and normalized exports."""
import argparse,csv,hashlib,json
from common import transaction
MAP={
"hevy":{"date":["Workout Date","Date"],"title":["Workout Name","Title"],"exercise":["Exercise Name","Exercise Title"],"reps":["Reps"],"weight":["Weight (kg)","Weight (lb)","Weight"],"rpe":["RPE"],"duration":["Duration (seconds)","Duration"],"distance":["Distance (meters)","Distance"]},
"strong":{"date":["Date","Workout Date"],"title":["Workout Name","Workout"],"exercise":["Exercise Name","Exercise"],"reps":["Reps"],"weight":["Weight","Weight (kg)","Weight (lb)"],"duration":["Seconds","Duration"],"distance":["Distance"]},
"fitnotes":{"date":["Date"],"title":["Workout","Workout Name"],"exercise":["Exercise"],"reps":["Reps"],"weight":["Weight","Weight (kg)","Weight (lb)"],"category":["Category"],"notes":["Notes"]}}
def val(row,keys):
 for k in keys:
  if k and str(row.get(k,"")).strip(): return str(row[k]).strip()
 return ""
def num(value,cast=float):
 try: return cast(value) if value else None
 except (TypeError,ValueError): return None
def import_rows(rows,fmt,data,columns=None):
 mapping=MAP.get(fmt,{})
 if fmt not in MAP and columns is None: raise ValueError("Unknown CSV format")
 def get(row,key): return val(row,[columns.get(key)] if columns else mapping.get(key,[]))
 seen={x.get("import_fingerprint") for w in data["workout_sessions"] for e in w.get("exercises",[]) for x in e.get("sets",[])}
 imported=skipped=0
 for row in rows:
  dt,title,exercise=get(row,"date"),get(row,"title") or "Imported",get(row,"exercise")
  if not dt or not exercise: skipped+=1; continue
  reps,load=num(get(row,"reps"),int),num(get(row,"weight"))
  item={"set_type":"working","reps":reps,"provenance":"user-reported" if reps is not None or load is not None else "missing"}
  if load is not None:
   item["load"]=load; item["load_unit"]="lb" if any("lb" in k.lower() for k in row) else data["profile"].get("weight_unit","kg")
  rpe=num(get(row,"rpe"))
  if rpe is not None and 1<=rpe<=10: item["rpe"]=rpe
  duration=num(get(row,"duration"),int); distance=num(get(row,"distance"))
  if duration is not None and duration>=0: item["duration_seconds"]=duration
  if distance is not None and distance>=0: item.update({"distance":distance,"distance_unit":"m"})
  fingerprint=hashlib.sha256(json.dumps([dt,title,exercise,item],sort_keys=True).encode()).hexdigest()
  if fingerprint in seen: skipped+=1; continue
  session=next((x for x in data["workout_sessions"] if x["date"]==dt and x.get("session_type")==title),None)
  if session is None:
   session={"date":dt,"session_type":title,"exercises":[],"provenance":"user-reported"}; data["workout_sessions"].append(session)
  ex=next((x for x in session["exercises"] if x["name"]==exercise),None)
  if ex is None:
   ex={"name":exercise,"sets":[]}
   if get(row,"category"): ex["muscle_group"]=get(row,"category")
   session["exercises"].append(ex)
  item["import_fingerprint"]=fingerprint; ex["sets"].append(item); seen.add(fingerprint); imported+=1
 return {"imported":imported,"skipped":skipped}
def main():
 p=argparse.ArgumentParser(); p.add_argument("file"); p.add_argument("--format",choices=["auto","hevy","strong","fitnotes","normalized"],default="auto"); p.add_argument("--date-column",default="date"); p.add_argument("--exercise-column",default="exercise"); p.add_argument("--reps-column",default="reps"); p.add_argument("--weight-column",default="weight"); a=p.parse_args()
 with open(a.file,encoding="utf-8-sig",newline="") as f: reader=csv.DictReader(f); rows=list(reader); headers=set(reader.fieldnames or [])
 fmt=a.format
 if fmt=="auto": fmt="hevy" if "Workout Date" in headers or "Exercise Title" in headers else "fitnotes" if "Category" in headers else "strong" if "Exercise Name" in headers else "normalized"
 columns={"date":a.date_column,"exercise":a.exercise_column,"reps":a.reps_column,"weight":a.weight_column} if fmt=="normalized" else None
 with transaction() as data: result=import_rows(rows,fmt,data,columns)
 print("CSV import complete: {imported} imported, {skipped} skipped".format(**result))
if __name__=="__main__": main()
