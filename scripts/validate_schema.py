"""Validate the synthetic sample against the shared JSON Schema."""
import json
from pathlib import Path
from jsonschema import Draft202012Validator
ROOT=Path(__file__).resolve().parents[1]
schema=json.loads((ROOT/"schema/fitness.schema.json").read_text(encoding="utf-8"))
sample=json.loads((ROOT/"schema/sample_data.json").read_text(encoding="utf-8"))
errors=sorted(Draft202012Validator(schema).iter_errors(sample),key=lambda e:list(e.path))
if errors:
    for error in errors:
        print(f"{list(error.path)}: {error.message}")
    raise SystemExit(1)
print("Schema validation: PASS")
