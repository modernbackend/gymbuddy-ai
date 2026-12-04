import unittest
def kg_to_lb(x): return x*2.2046226218
def cm_to_in(x): return x/2.54
class T(unittest.TestCase):
 def test_kg(self): self.assertAlmostEqual(kg_to_lb(10),22.0462,places=3)
 def test_cm(self): self.assertAlmostEqual(cm_to_in(180),70.8661,places=3)
