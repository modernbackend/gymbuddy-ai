# Testing

Run `python -m unittest discover -s tests -v`, `python scripts/validate_schema.py`, Ruff and Gitleaks. CI runs these checks on pull requests. Tests use temporary `GYMBUDDY_HOME` directories and synthetic records; never commit personal fitness data.

The hardening tests cover set parsing, backup and validation, migration and timezone selection, plan filters/rotation/advisory deloads, calorie and red-flag gates, provider CSV idempotency, report calculations and deletion confirmation. XLSX requires optional `openpyxl`. Runtime schema validation uses optional `jsonschema`, with a minimal required-key/type fallback.
