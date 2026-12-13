"""Regression coverage for v0.1 hardening."""
import os,sys,tempfile,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
SCRIPTS=ROOT/"claude-skill"/"scripts"
sys.path.insert(0,str(SCRIPTS))
from common import empty,save,path,validate,migrate,today
from log_workout import parse_set
from plan_generator import library,personalise,next_session_index,deload_evidence
from safety import check,red_flag
from import_csv import import_rows
from weekly_report import report,consistency,attendance_streak
from monthly_report import report as monthly_report

class HardeningTests(unittest.TestCase):
 def env(self):
  td=tempfile.TemporaryDirectory(); old=os.environ.get("GYMBUDDY_HOME"); os.environ["GYMBUDDY_HOME"]=td.name
  self.addCleanup(lambda: (os.environ.pop("GYMBUDDY_HOME",None) if old is None else os.environ.__setitem__("GYMBUDDY_HOME",old),td.cleanup()))
  return td
 def test_set_valid(self):
  name,row=parse_set("Bench press:40:8:8:working","kg","kg"); self.assertEqual(name,"Bench press"); self.assertEqual(row["reps"],8)
 def test_set_negative_weight(self):
  with self.assertRaises(ValueError): parse_set("Bench:-1:8","kg","kg")
 def test_set_missing_reps(self):
  with self.assertRaises(ValueError): parse_set("Bench:40:","kg","kg")
 def test_missing_load_is_null_and_marked(self):
  _,row=parse_set("Bench::8","kg","kg"); self.assertIsNone(row["load"]); self.assertEqual(row["provenance"],"missing"); self.assertEqual(row["reps_provenance"],"user-reported")
 def test_backup_created(self):
  self.env(); d=empty(); save(d); d["profile"]["goal"]="strength"; save(d); self.assertTrue(path().with_suffix(".json.bak").exists())
 def test_schema_validation_failure(self):
  with self.assertRaises(Exception): validate({"schema_version":"1.0.0"})
 def test_migration_current_and_unknown(self):
  d=empty(); self.assertIs(migrate(d),d); d["schema_version"]="0.9.0"
  with self.assertRaises(ValueError): migrate(d)
 def test_profile_timezone(self):
  self.env(); d=empty(); d["profile"]["timezone"]="Pacific/Kiritimati"; save(d)
  from datetime import datetime
  from zoneinfo import ZoneInfo
  self.assertEqual(today(),datetime.now(ZoneInfo("Pacific/Kiritimati")).date().isoformat())
 def test_equipment_filter(self):
  result=personalise(["Cable fly","Barbell bench press"],["cable"],[],library()); self.assertIn("Cable fly",result); self.assertNotIn("Barbell bench press",result)
 def test_injury_exclusion(self):
  result=personalise(["Goblet squat","Dumbbell bench press"],[],["knee pain"],library()); self.assertNotIn("Goblet squat",result)
 def test_rotation_advance_and_reschedule(self):
  sessions=[{"name":"A"},{"name":"B"}]; previous={"next_session_index":0,"name":"P"}
  workouts=[{"plan_name":"P","plan_session":"A"}]
  self.assertEqual(next_session_index(previous,sessions,workouts),1)
  self.assertEqual(next_session_index(previous,sessions,workouts,True),0)
 def test_deload_is_evidence_only(self):
  d=empty(); d["workout_sessions"]=[{"date":"2026-01-01","exercises":[{"name":"Press","sets":[{"rpe":9},{"rpe":9}]}]}]
  self.assertTrue(deload_evidence(d)); self.assertEqual(d["plans"],[])
 def test_calorie_floor_block(self):
  with self.assertRaises(SystemExit): check(calorie_target=1499,sex="male")
  with self.assertRaises(SystemExit): check(calorie_target=1199,sex="female")
  check(calorie_target=1200,sex="female"); check(calorie_target=1600,sex="male")
 def test_red_flag_block(self):
  self.assertTrue(red_flag("sharp pain"))
  with self.assertRaises(SystemExit): check("chest pain during exercise")
 def test_csv_idempotent_hevy(self): self.csv_case("hevy",{"Workout Date":"2026-01-01","Workout Name":"A","Exercise Name":"Press","Reps":"8","Weight (kg)":"40"})
 def test_csv_idempotent_strong(self): self.csv_case("strong",{"Date":"2026-01-01","Workout Name":"A","Exercise Name":"Press","Reps":"8","Weight":"40"})
 def test_csv_idempotent_fitnotes(self): self.csv_case("fitnotes",{"Date":"2026-01-01","Workout":"A","Exercise":"Press","Reps":"8","Weight":"40","Category":"chest"})
 def test_identical_sets_keep_distinct_indices(self):
  d=empty(); rows=[{"Date":"2026-01-01","Workout Name":"A","Exercise Name":"Press","Set Order":"1","Reps":"8","Weight (kg)":"40"},{"Date":"2026-01-01","Workout Name":"A","Exercise Name":"Press","Set Order":"2","Reps":"8","Weight (kg)":"40"}]
  result=import_rows(rows,"strong",d); self.assertEqual(result["imported"],2)
 def test_ambiguous_weight_unit_is_not_guessed(self):
  d=empty(); import_rows([{"Date":"2026-01-01","Workout Name":"A","Exercise Name":"Press","Reps":"8","Weight":"40"}],"strong",d)
  item=d["workout_sessions"][0]["exercises"][0]["sets"][0]; self.assertIsNone(item["load"]); self.assertNotIn("load_unit",item)
 def csv_case(self,fmt,row):
  d=empty(); first=import_rows([row],fmt,d); second=import_rows([row],fmt,d)
  self.assertEqual(first["imported"],1); self.assertEqual(second["imported"],0); self.assertEqual(second["skipped"],1)
 def test_report_math(self):
  self.assertEqual(consistency(3,4),75.0)
  self.assertEqual(attendance_streak([{"date":"2026-01-01","status":"attended"},{"date":"2026-01-02","status":"rest"},{"date":"2026-01-03","status":"attended"}])["current"],1)
  self.assertEqual(attendance_streak([{"date":"2026-01-01","status":"attended"},{"date":"2026-01-02","status":"missed"},{"date":"2026-01-03","status":"attended"}])["current"],1)
  d=empty(); d["body_metrics"]=[{"date":"2026-01-01","metric":"weight","value":80},{"date":"2026-01-07","metric":"weight","value":82},{"date":"2026-01-25","metric":"weight","value":80},{"date":"2026-01-31","metric":"weight","value":82}]
  self.assertEqual(report(d,"2026-01-07")["weight_average_7d"],81)
  self.assertEqual(monthly_report(d,"2026-01")["weight_average_7d"],81)
 def test_csv_reports_skipped_row_numbers(self):
  result=import_rows([{}],"hevy",empty()); self.assertEqual(result["skipped"],1); self.assertEqual(result["skipped_rows"],[2])
if __name__=="__main__": unittest.main()
