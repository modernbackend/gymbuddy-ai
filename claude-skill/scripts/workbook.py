"""Optional XLSX export; install openpyxl (MIT)."""
from common import load,home
def main():
 try: from openpyxl import Workbook
 except ImportError as e: raise SystemExit("pip install openpyxl") from e
 d=load(); wb=Workbook(); ws=wb.active; ws.title="Instructions"; ws.append(["GymBuddy AI","Keep exports private"])
 specs={"Workout Log":["Date","Session","Exercise","Set","Reps","Load","Unit","RPE"],"Load Progression":["Date","Exercise","Load"],"Session Volume":["Date","Muscle group","Tonnage"],"Personal Records":["Exercise","Rep range","Best load"],"Nutrition":["Date","Meal","Food","Calories estimate","Protein g","Confidence"],"Body Metrics":["Date","Metric","Value","Unit"],"Attendance":["Date","Status","Duration minutes"]}
 for name,headers in specs.items(): wb.create_sheet(name).append(headers)
 for s in d["workout_sessions"]:
  for ex in s.get("exercises",[]):
   for i,x in enumerate(ex.get("sets",[]),1):
    wb["Workout Log"].append([s["date"],s.get("session_type"),ex["name"],i,x.get("reps"),x.get("load"),x.get("load_unit"),x.get("rpe")]); wb["Load Progression"].append([s["date"],ex["name"],x.get("load")])
 for m in d["meals"]:
  for x in m.get("foods",[]): wb["Nutrition"].append([m["date"],m["meal_type"],x["name"],x.get("calories_kcal"),x.get("protein_g"),x.get("confidence")])
 for x in d["body_metrics"]: wb["Body Metrics"].append([x["date"],x["metric"],x["value"],x.get("unit")])
 for x in d["attendance"]: wb["Attendance"].append([x["date"],x["status"],x.get("duration_minutes")])
 out=home()/"gymbuddy-export.xlsx"; wb.save(out); print(out)
if __name__=="__main__": main()
