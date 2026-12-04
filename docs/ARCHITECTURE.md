# Architecture

The shared JSON Schema defines canonical entities. Claude invokes local Python scripts and stores JSON under ~/.gymbuddy-ai (GYMBUDDY_HOME overrides). GPT uses instructions, knowledge and an OpenAPI Actions contract; a user-operated HTTPS API is required and is not shipped/hosted in v0.1.

Flow: conversational extraction -> validation -> provenance -> concise preview -> persistence -> reports/planning. Never fabricate missing facts. Connector integrations use existing LLM-native Notion/Calendar connectors only; no OAuth code.
