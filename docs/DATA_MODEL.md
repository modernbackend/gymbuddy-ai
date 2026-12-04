# Data model

Top-level entities: profile, attendance, workout_session, exercise_set, meal, body_metric, lifestyle_daily, goal and plan. Shared schema is authoritative. Every fact has provenance user-reported/estimated/missing; estimated food calories/macros also have low/medium/high confidence. Units explicit; ISO dates and timezone-aware timestamps. Never infer portion, load, injury status or demographics.
