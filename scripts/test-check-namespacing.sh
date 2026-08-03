#!/usr/bin/env bash
# Tests for check-namespacing.sh.
set -uo pipefail
CHECK="$(cd "$(dirname "$0")" && pwd)/check-namespacing.sh"
PASS=0; FAIL=0

run_case() {
  local name="$1" content="$2" expected="$3"
  local dir; dir="$(mktemp -d)"
  mkdir -p "$dir/plugins/coursework-loop/skills/demo"
  printf '%s' "$content" > "$dir/plugins/coursework-loop/skills/demo/SKILL.md"
  ( cd "$dir" && bash "$CHECK" ) >/dev/null 2>&1
  local actual=$?
  if [ "$actual" -eq "$expected" ]; then
    echo "ok   - $name"; PASS=$((PASS+1))
  else
    echo "FAIL - $name (expected $expected, got $actual)"; FAIL=$((FAIL+1))
  fi
  rm -r "$dir"
}

run_case "scoped skill ref passes"  'use the `coursework-loop:deck-pipeline` skill' 0
run_case "scoped agent ref passes"  'send it to `coursework-loop:rubric-grader`'    0
run_case "bare skill ref fails"     'hand off to the `deck-pipeline` skill'         1
run_case "bare agent ref fails"     'send it to the `rubric-grader` agent'          1
run_case "bare stop-slop fails"     'run `stop-slop` on all prose'                  1
run_case "own name in frontmatter"  'name: deck-pipeline'                           0
run_case "prose without backticks"  'the deck pipeline builds slides'               0
run_case "multiple refs, one bare"  'use `coursework-loop:stop-slop` and `doc-stylist`' 1
run_case "multi-line, bare on 2nd"  'line one is fine
then `fact-verifier` on line two'                                                   1

echo "---"; echo "passed: $PASS  failed: $FAIL"
[ "$FAIL" -eq 0 ]
