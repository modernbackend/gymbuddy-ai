"""Strength analytics and explicit unit conversions."""
def epley_1rm(load, reps):
    if load < 0 or reps < 1:
        raise ValueError("load >= 0 and reps >= 1 required")
    return load * (1 + reps / 30)

def session_tonnage(sets):
    return sum(float(s.get("load") or 0) * int(s.get("reps") or 0)
               for s in sets if s.get("set_type", "working") == "working")

def rolling_average(values, window=3):
    if window < 1:
        raise ValueError("window must be positive")
    return [sum(values[max(0, i-window+1):i+1]) /
            len(values[max(0, i-window+1):i+1]) for i in range(len(values))]

def is_pr(load, reps, previous):
    return not previous or load > max(previous)

def convert_weight(value, source, target):
    if source == target:
        return value
    if source == "kg" and target == "lb":
        return value * 2.2046226218
    if source == "lb" and target == "kg":
        return value / 2.2046226218
    raise ValueError("Weight units must be kg or lb")
