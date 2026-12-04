# GymBuddy AI

Privacy-first open-source conversational fitness trainer for Claude Skills and Custom GPTs. Log workouts, meals, body metrics, lifestyle and attendance; adapt plans and review progress.

> Not medical advice. No diagnosis or medication advice. Stop training and seek professional assessment for chest pain, fainting, severe/sharp pain or eating-disorder concerns.

## Quick start

**Claude:** install `claude-skill/` as a skill. Python 3.10+; local data defaults to `~/.gymbuddy-ai/data.json` (override with `GYMBUDDY_HOME`). Run `python claude-skill/scripts/self_check.py`.

**GPT:** paste `gpt/INSTRUCTIONS.md`, add `gpt/knowledge/`, and configure Actions from `gpt/openapi.yaml`. You must provide an HTTPS API matching the contract; no hosted backend ships in v0.1.

Optional XLSX uses openpyxl; GPT may use Code Interpreter if enabled, otherwise export CSV/JSON or run the local script.

| Feature | Claude | GPT |
|---|---|---|
| Persistence | Local JSON | User-supplied Actions API |
| Logging/reports | Local scripts | Actions endpoints |
| Spreadsheet | Optional local openpyxl | Code Interpreter or local script |
| Connectors | User-enabled LLM connectors | User-enabled LLM connectors |

No telemetry, ads, accounts or automatic uploads. Notion and Google Calendar are opt-in mirrors; local storage remains authoritative. No timers or push reminders.

## Roadmap
Wearables, Apple Health/Google Fit, photo-based food estimation, mobile/web apps, push reminders and hosted backend are out of scope for v0.1.

See docs, examples and CONTRIBUTING.md. Apache-2.0; LICENSE is unchanged.
