import json,unittest
from pathlib import Path
try: import jsonschema
except ImportError: jsonschema=None
ROOT=Path(__file__).resolve().parents[1]
class T(unittest.TestCase):
 @unittest.skipIf(jsonschema is None,"optional jsonschema dependency absent")
 def test_sample(self):
  jsonschema.Draft202012Validator(json.loads((ROOT/"schema/fitness.schema.json").read_text())).validate(json.loads((ROOT/"schema/sample_data.json").read_text()))
if __name__=="__main__": unittest.main()
