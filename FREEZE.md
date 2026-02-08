# Freeze: envdoctor v0.1.0

Scope
- Compare .env and .env.example key sets (keys only, not values)
- Report missing_keys and extra_keys
- Exit codes:
  - 0: no missing keys
  - 1: missing keys found
  - 2: usage/file errors
- Output:
  - human-readable by default
  - --json for structured output

Non-goals (explicitly out of scope)
- secret scanning
- schema/type validation
- auto-fixing files
- network access / services
- AI/ML logic
