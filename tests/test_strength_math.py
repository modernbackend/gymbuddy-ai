import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"claude-skill"/"scripts"))
from strength_math import epley_1rm,session_tonnage,rolling_average,is_pr
class T(unittest.TestCase):
 def test_epley(self): self.assertAlmostEqual(epley_1rm(60,8),76)
 def test_tonnage(self): self.assertEqual(session_tonnage([{"load":60,"reps":8}]),480)
 def test_rolling(self): self.assertEqual(rolling_average([1,2,3,4]),[1,1.5,2,3])
 def test_pr(self): self.assertTrue(is_pr(60,8,[55,57.5])); self.assertFalse(is_pr(55,8,[55,57.5]))
if __name__=="__main__": unittest.main()
