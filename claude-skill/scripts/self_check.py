"""Runnable dependency-free smoke checks."""
from strength_math import epley_1rm,session_tonnage,rolling_average,is_pr
assert round(epley_1rm(60,8),1)==76.0
assert session_tonnage([{"load":60,"reps":8}])==480
assert rolling_average([1,2,3,4])==[1.0,1.5,2.0,3.0]
assert is_pr(60,8,[55,57.5]) and not is_pr(55,8,[55,57.5])
print("GymBuddy self-check: PASS")
