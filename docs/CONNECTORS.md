# Optional Notion and Google Calendar connectors

Use only the user's existing LLM-native connectors (Claude MCP/connectors or ChatGPT connectors). No OAuth, API client, token handling or workspace identifiers are included. If a connector is unavailable, local tracking still works.

## Calendar
Use a dedicated calendar or FitCoach tag. Read availability before proposing sessions. Preview exact title/date/time/duration/workout summary and wait for confirmation before create/move/cancel. Compare planned and attended sessions only on request. Never touch unrelated events.

## Notion
Suggested databases: Workouts, Meals, Body Metrics, Weekly Reports, Goals; pages: FitCoach Wiki, Current Plan, PRs, Injuries and Notes. Match property names to schema. Look up by date/exercise before inserting; update rather than duplicate. Wiki is dated and append-only. Preview every write; routine auto-sync only after explicit opt-in. Local data is source of truth; reconcile conflicts before overwrite.

Never send health data to a connector not enabled and selected by the user. Never store tokens or private workspace IDs.
