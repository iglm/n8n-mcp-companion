"""CLI: inventory | validate | redact <workflow.json> [-o out.json]"""
import argparse, json, sys
from .core import inventory, validate, redact

def main(argv=None):
    p = argparse.ArgumentParser(prog="n8n-mcp-companion")
    p.add_argument("command", choices=["inventory", "validate", "redact"])
    p.add_argument("path")
    p.add_argument("-o", "--output")
    args = p.parse_args(argv)
    try:
        with open(args.path, encoding="utf-8") as fh:
            data = json.load(fh)
    except (OSError, json.JSONDecodeError) as exc:
        print(f"error: cannot read {args.path}: {exc}", file=sys.stderr)
        return 2
    if args.command == "inventory":
        print(json.dumps(inventory(data), indent=2, sort_keys=True))
        return 0
    if args.command == "validate":
        problems = validate(data)
        for problem in problems:
            print(f"PROBLEM: {problem}")
        print("valid" if not problems else f"{len(problems)} problem(s)")
        return 0 if not problems else 1
    text = json.dumps(redact(data), indent=2)
    if args.output:
        with open(args.output, "w", encoding="utf-8") as fh:
            fh.write(text + "\n")
    else:
        print(text)
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
