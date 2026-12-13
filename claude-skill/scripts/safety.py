"""Safety gates shared by nutrition and workout planning."""
import re

REFERRAL = ("Stop the activity. This may need prompt professional assessment; "
            "seek urgent/emergency care for severe or acute symptoms.")
RED_FLAGS = (r"chest\\s+pain", r"faint(?:ing|ed)", r"severe\\s+pain",
             r"sharp\\s+pain", r"purging", r"binge(?:ing)?\\s+and\\s+restrict",
             r"eating\\s+disorder", r"self[- ]?induced\\s+vomit")

def red_flag(text):
    value = str(text or "").lower()
    return any(re.search(pattern, value) for pattern in RED_FLAGS)

def check_text(text):
    if red_flag(text):
        raise SystemExit(REFERRAL)

def check_calorie_target(target, sex):
    if target is None:
        return
    floor = {"female": 1200, "woman": 1200, "male": 1500, "man": 1500}.get(
        str(sex or "").strip().lower())
    if floor is not None and float(target) < floor:
        raise SystemExit("Calorie target blocked: do not set below %d kcal/day. %s" %
                         (floor, REFERRAL))

def check(text="", calorie_target=None, sex=None):
    check_text(text)
    check_calorie_target(calorie_target, sex)
