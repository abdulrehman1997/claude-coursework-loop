#!/usr/bin/env python3
"""Lint a SESSION-STATE.md: at most 100 lines and every required heading present.

Usage: state_lint.py <SESSION-STATE.md>
Prints JSON {ok, lines, missing[], problems[]}. Exit 0 pass, 2 fail, 1 unreadable.
Headings match by case-insensitive prefix at any level (#, ##, ###).
"""
import json
import re
import sys

MAX_LINES = 100
REQUIRED = ["Goal", "What WORKED", "What did NOT work", "Not tried yet", "File states",
            "Decisions made", "Blockers & open questions", "Exact next step"]


def lint(text: str) -> dict:
    lines = text.splitlines()
    heads = [m.group(1).strip().lower() for m in (re.match(r"#{1,6}\s+(.*)", l) for l in lines) if m]
    missing = [r for r in REQUIRED if not any(h.startswith(r.lower()) for h in heads)]
    problems = [f"missing heading: {m}" for m in missing]
    if len(lines) > MAX_LINES:
        problems.append(f"{len(lines)} lines, cap is {MAX_LINES}: cut the oldest detail, the file is overwritten each save")
    return {"ok": not problems, "lines": len(lines), "missing": missing, "problems": problems}


def main(argv: list) -> int:
    if len(argv) != 1:
        print("usage: state_lint.py <SESSION-STATE.md>", file=sys.stderr)
        return 1
    try:
        with open(argv[0], encoding="utf-8") as f:
            result = lint(f.read())
    except OSError as e:
        print(f"state_lint: {e}", file=sys.stderr)
        return 1
    print(json.dumps({"file": argv[0], **result}, indent=2))
    return 0 if result["ok"] else 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
