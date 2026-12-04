import unittest
from datetime import date,timedelta
def consistency(attended,planned): return 0 if planned<=0 else round(100*attended/planned,1)
def streak(days):
 ds=sorted(set(date.fromisoformat(x) for x in days)); run=best=0; prev=None
 for x in ds:
  run=run+1 if prev and x-prev==timedelta(days=1) else 1; best=max(best,run); prev=x
 return run
class T(unittest.TestCase):
 def test_consistency(self): self.assertEqual(consistency(3,4),75)
 def test_streak(self): self.assertEqual(streak(["2026-01-01","2026-01-02","2026-01-03"]),3)
 def test_gap(self): self.assertEqual(streak(["2026-01-01","2026-01-03"]),1)
