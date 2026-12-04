"""Local JSON persistence helpers."""
import json, os
from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo

def home():
    p=Path(os.environ.get("GYMBUDDY_HOME",Path.home()/".gymbuddy-ai")); p.mkdir(parents=True,exist_ok=True); return p
def path(): return home()/"data.json"
def today(tz="Asia/Kolkata"): return datetime.now(ZoneInfo(tz)).date().isoformat()
def empty():
    return {"schema_version":"1.0.0","profile":{"timezone":"Asia/Kolkata","weight_unit":"kg","length_unit":"cm"},"attendance":[],"workout_sessions":[],"meals":[],"body_metrics":[],"lifestyle_daily":[],"goals":[],"plans":[],"metadata":{"storage_location":str(path())}}
def load():
    p=path()
    if not p.exists(): return empty()
    with p.open(encoding="utf-8") as f: return json.load(f)
def save(d):
    p=path(); tmp=p.with_suffix(".tmp"); d.setdefault("metadata",{})["updated_at"]=datetime.now().astimezone().isoformat()
    with tmp.open("w",encoding="utf-8") as f: json.dump(d,f,indent=2,ensure_ascii=False); f.write("\n")
    tmp.replace(p)
