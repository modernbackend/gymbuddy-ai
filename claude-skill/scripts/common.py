"""Local JSON persistence helpers with validation and process locking."""
import json, os, shutil, time
from contextlib import contextmanager
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

VERSION = "1.0.0"
REQUIRED = {"schema_version": str, "profile": dict, "attendance": list,
            "workout_sessions": list, "meals": list, "body_metrics": list,
            "lifestyle_daily": list, "goals": list, "plans": list}

def home():
    p = Path(os.environ.get("GYMBUDDY_HOME", Path.home() / ".gymbuddy-ai"))
    p.mkdir(parents=True, exist_ok=True)
    return p

def path():
    return home() / "data.json"

def today(tz=None):
    if tz is None:
        p = path()
        if p.exists():
            try:
                with p.open(encoding="utf-8") as f:
                    tz = json.load(f).get("profile", {}).get("timezone")
            except (OSError, ValueError):
                tz = None
    return datetime.now(ZoneInfo(tz or "Asia/Kolkata")).date().isoformat()

def empty():
    return {"schema_version": VERSION, "profile": {"timezone": "Asia/Kolkata",
            "weight_unit": "kg", "length_unit": "cm"}, "attendance": [],
            "workout_sessions": [], "meals": [], "body_metrics": [],
            "lifestyle_daily": [], "goals": [], "plans": [],
            "metadata": {"storage_location": str(path())}}

def migrate(data):
    version = data.get("schema_version")
    if version == VERSION:
        return data
    raise ValueError("Unsupported schema_version: " + str(version))

@contextmanager
def _lock(timeout=10):
    lock_path = path().with_suffix(".lock")
    deadline = time.monotonic() + timeout
    fd = None
    while fd is None:
        try:
            fd = os.open(str(lock_path), os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
            os.write(fd, str(os.getpid()).encode("ascii"))
        except FileExistsError:
            if time.monotonic() >= deadline:
                raise TimeoutError("Timed out waiting for GymBuddy data lock")
            time.sleep(0.05)
    try:
        yield
    finally:
        os.close(fd)
        try:
            lock_path.unlink()
        except FileNotFoundError:
            pass

def _load_unlocked():
    p = path()
    if not p.exists():
        return empty()
    with p.open(encoding="utf-8") as f:
        return migrate(json.load(f))

def load():
    with _lock():
        return _load_unlocked()

def validate(data):
    schema_path = Path(__file__).resolve().parents[2] / "schema" / "fitness.schema.json"
    try:
        import jsonschema
    except ImportError:
        print("Note: jsonschema unavailable; using minimal data validation.")
        if not isinstance(data, dict) or any(k not in data or not isinstance(data[k], t)
                                             for k, t in REQUIRED.items()):
            raise ValueError("Fitness data failed required-keys/types validation")
        if data["schema_version"] != VERSION:
            raise ValueError("Unsupported schema_version")
        return
    with schema_path.open(encoding="utf-8") as f:
        schema = json.load(f)
    jsonschema.Draft202012Validator(schema).validate(data)

def _save_unlocked(data):
    p = path()
    data.setdefault("metadata", {})["updated_at"] = datetime.now().astimezone().isoformat()
    validate(data)
    if p.exists():
        shutil.copy2(p, p.with_suffix(".json.bak"))
    tmp = p.with_suffix(".tmp")
    with tmp.open("w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
        f.write("\\n")
    tmp.replace(p)

def save(data):
    with _lock():
        _save_unlocked(data)

@contextmanager
def transaction():
    """Serialize the complete read-modify-write cycle."""
    with _lock():
        data = _load_unlocked()
        yield data
        _save_unlocked(data)
