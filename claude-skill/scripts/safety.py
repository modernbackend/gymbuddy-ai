"""Safety gates for calorie targets and red-flag language."""
import re

REFERRAL = ("Stop exercise or the diet change and seek prompt professional "
            "assessment. Severe or acute symptoms warrant urgent/emergency care.")
RED_FLAGS = (r"chest\s+pain", r"faint(?:ing|ed)", r"severe(?:\s+\w+)?\s+pain",
             r"sharp(?:\s+\w+)?\s+pain", r"purging", r"eating\s+disorder",
             r"starving\s+myself", r"anorexia", r"bulimia",
             r"self[- ]?induced\s+vomit", r"binge(?:ing)?\s+and\s+restrict")

def red_flag(text):
    return any(re.search(pattern, str(text or "").lower()) for pattern in RED_FLAGS)

def check_text(text):
    if red_flag(text):
        raise SystemExit(REFERRAL)

def check_calorie_target(target, sex):
    if target is None:
        return
    normalized = str(sex or "").lower().strip()
    floor = 1200 if normalized in ("female", "woman", "f") else 1500
    if float(target) < floor:
        raise SystemExit("Calorie target blocked below %d kcal/day. %s" % (floor, REFERRAL))

def check(text="", calorie_target=None, sex=None):
    check_text(text)
    check_calorie_target(calorie_target, sex)
