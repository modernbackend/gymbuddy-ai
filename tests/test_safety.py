import unittest
TRIGGERS=("chest pain","fainting","fainted","severe pain","sharp pain","purging","eating disorder")
def trigger(s): return any(x in s.lower() for x in TRIGGERS)
class T(unittest.TestCase):
 def test_red_flags(self):
  for x in ("chest pain","I fainted","sharp pain","purging"): self.assertTrue(trigger(x))
 def test_normal(self): self.assertFalse(trigger("bench 3x8 felt good"))
if __name__=="__main__": unittest.main()
