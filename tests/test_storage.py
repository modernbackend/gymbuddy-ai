import os,sys,tempfile,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"claude-skill"/"scripts"))
from common import empty,save,load,path
class StorageTests(unittest.TestCase):
 def test_atomic_save_load(self):
  with tempfile.TemporaryDirectory() as td:
   old=os.environ.get("GYMBUDDY_HOME"); os.environ["GYMBUDDY_HOME"]=td
   try:
    d=empty(); d["attendance"].append({"date":"2026-01-01","status":"attended"}); save(d)
    self.assertEqual(load()["attendance"][0]["status"],"attended")
    self.assertTrue(path().exists())
   finally:
    if old is None: os.environ.pop("GYMBUDDY_HOME",None)
    else: os.environ["GYMBUDDY_HOME"]=old
if __name__=="__main__": unittest.main()
