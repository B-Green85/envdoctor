"""envdoctor – detect .env configuration drift."""

import argparse
import json
import sys
from pathlib import Path


def parse_keys(path: Path) -> set[str]:
    """Return the set of keys defined in a .env-style file."""
    keys: set[str] = set()
    for line in path.read_text().splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        key, _, _ = line.partition("=")
        keys.add(key.strip())
    return keys


def check(env_path: Path, example_path: Path) -> dict:
    """Compare key sets and return a diff dict."""
    env_keys = parse_keys(env_path)
    example_keys = parse_keys(example_path)

    return {
        "missing_keys": sorted(example_keys - env_keys),
        "extra_keys": sorted(env_keys - example_keys),
    }


def format_human(result: dict) -> str:
    """Format the result as a human-readable string."""
    lines: list[str] = []

    if result["missing_keys"]:
        lines.append("Missing keys (in .env.example but not in .env):")
        for key in result["missing_keys"]:
            lines.append(f"  - {key}")

    if result["extra_keys"]:
        if lines:
            lines.append("")
        lines.append("Extra keys (in .env but not in .env.example):")
        for key in result["extra_keys"]:
            lines.append(f"  + {key}")

    if not lines:
        lines.append("No configuration drift detected.")

    return "\n".join(lines)


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(
        prog="envdoctor",
        description="Detect configuration drift between .env and .env.example.",
    )
    sub = parser.add_subparsers(dest="command")

    check_parser = sub.add_parser("check", help="Compare .env against .env.example")
    check_parser.add_argument(
        "--env", default=".env", help="Path to .env file (default: .env)"
    )
    check_parser.add_argument(
        "--example",
        default=".env.example",
        help="Path to .env.example file (default: .env.example)",
    )
    check_parser.add_argument(
        "--json", action="store_true", dest="json_output", help="Output as JSON"
    )

    args = parser.parse_args(argv)

    if args.command != "check":
        parser.print_help()
        sys.exit(2)

    env_path = Path(args.env)
    example_path = Path(args.example)

    if not env_path.is_file():
        print(f"Error: {env_path} not found", file=sys.stderr)
        sys.exit(2)

    if not example_path.is_file():
        print(f"Error: {example_path} not found", file=sys.stderr)
        sys.exit(2)

    result = check(env_path, example_path)

    if args.json_output:
        print(json.dumps(result, indent=2))
    else:
        print(format_human(result))

    sys.exit(1 if result["missing_keys"] else 0)


if __name__ == "__main__":
    main()
