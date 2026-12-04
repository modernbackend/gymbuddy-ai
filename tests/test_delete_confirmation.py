import unittest
def may_delete(confirmed): return confirmed is True
class T(unittest.TestCase):
 def test_confirm(self): self.assertFalse(may_delete(False)); self.assertTrue(may_delete(True))
