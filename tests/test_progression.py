import unittest
def deload(rpes,sleep=None): return sum(x>=9 for x in rpes[-3:])>=2 or (sleep is not None and sleep<5 and len(rpes)>=2)
class T(unittest.TestCase):
 def test_trigger(self): self.assertTrue(deload([8,9,9.5]))
 def test_no_trigger(self): self.assertFalse(deload([8,9,7]))
if __name__=="__main__": unittest.main()
