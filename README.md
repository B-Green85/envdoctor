# envdoctor
envdoctor is a small CLI tool that detects configuration drift between `.env` and `.env.example`.
It answers one simple question:

> “Are all required environment variables defined?”

This is intended to be boring, deterministic, and safe to run locally or in CI.

## What it does
- Parses `.env` and `.env.example` files
- Compares **keys only** (not values)
- Reports:
  - missing keys (defined in `.env.example` but not in `.env`)
  - extra keys (present in `.env` but not in `.env.example`)
- Exits non-zero if required keys are missing
- Supports human output and structured JSON output

## What it does *not* do
envdoctor deliberately does **not**:
- scan for secrets
- validate value formats or types
- auto-modify files
- access the network
- use AI or heuristics
Those concerns are out of scope for v0.1.

## Installation
Editable install (recommended for development):

    python3 -m pip install -e .

Or install into an environment:

    python3 -m pip install .
    python3 -m pip install .

## Usage
Run a check using default file names (.env and .env.example):

    envdoctor check

Specify paths explicitly:

    envdoctor check --env ./path/to/.env --example ./path/to/.env.example

JSON output (useful for CI or tooling):

    envdoctor check --json

## Exit codes
• 0 — no missing keys
• 1 — missing keys detected
• 2 — usage error or file not found
Extra keys alone do not cause a failure.

## Example
Given:

    .env.example
    FOO=
    BAR=

    .env
    FOO=123
    BAZ=999

Output:

    Missing keys (in .env.example but not in .env):
    - BAR

    Extra keys (in .env but not in .env.example):
    + BAZ

Exit code:
1