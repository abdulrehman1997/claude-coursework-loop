#!/usr/bin/env bash
# Tests for prepublish-check.sh. Each case builds a throwaway git repo,
# plants one offending file, writes its OWN .leakpatterns (hermetic - never
# depends on the real, gitignored .leakpatterns on the author's machine),
# and asserts the checker's exit code.
#
# All fixtures below use generic placeholders, not the author's real
# identifiers - this file is published, so it must never contain them.
set -uo pipefail
CHECK="$(cd "$(dirname "$0")" && pwd)/prepublish-check.sh"
PASS=0; FAIL=0

# Standard test pattern set, written as .leakpatterns into each temp repo
# unless a case is specifically testing pattern-loading behavior itself.
# Deliberately distinct strings from the real .leakpatterns.example so these
# tests can prove the file is actually being read, not just coincidentally
# passing.
STD_LEAKPATTERNS='A:youruniversity
A:\bYOURPROGRAM\b
A:@yourmailhost\.
A:10\.0\.0\.
A:yourvpnhost
A:yourgitserver
A:yourvectordb
A:/Users/[a-zA-Z]
A:~/Desktop/
A:\.local\b

B:yourfirstname
B:yourlastname'

# A second, distinctly-worded pattern set standing in for ".leakpatterns.example":
# used to prove fallback behavior and that .leakpatterns (when present) takes
# priority over it rather than the two being merged.
STD_EXAMPLE_PATTERNS='A:exampleonlymarker
A:/Users/[a-zA-Z]
A:~/Desktop/
A:\.local\b

B:placeholderfirstname
B:placeholderlastname'

# Writes .leakpatterns (or .leakpatterns.example) into a repo dir. Called
# AFTER `git add -A` in every case so the pattern file itself is never
# staged/tracked - exactly like the real, gitignored .leakpatterns behaves.
write_patterns() {
  local dir="$1" filename="$2" content="$3"
  printf '%s\n' "$content" > "$dir/$filename"
}

run_case() {
  local name="$1" content="$2" filename="$3" expected="$4"
  local dir; dir="$(mktemp -d)"
  ( cd "$dir" && git init -q && mkdir -p sub "$(dirname "$filename")" \
    && printf '%s' "$content" > "$filename" \
    && git add -A ) >/dev/null 2>&1
  write_patterns "$dir" ".leakpatterns" "$STD_LEAKPATTERNS"
  ( cd "$dir" && bash "$CHECK" ) >/dev/null 2>&1
  local actual=$?
  if [ "$actual" -eq "$expected" ]; then
    echo "ok   - $name"; PASS=$((PASS+1))
  else
    echo "FAIL - $name (expected exit $expected, got $actual)"; FAIL=$((FAIL+1))
  fi
  rm -rf "$dir"
}

# Plants an arbitrary number of files (pairs of path/content) in one repo,
# then asserts the checker's exit code. This is the multi-file counterpart
# of run_case: a single-file repo can never exercise a bug that only shows
# up once the tracked file list has more than one entry.
run_multi_case() {
  local name="$1" expected="$2"; shift 2
  local dir; dir="$(mktemp -d)"
  ( cd "$dir" && git init -q ) >/dev/null 2>&1
  while [ "$#" -gt 0 ]; do
    local fn="$1" content="$2"; shift 2
    ( cd "$dir" && mkdir -p "$(dirname "$fn")" && printf '%s' "$content" > "$fn" )
  done
  ( cd "$dir" && git add -A ) >/dev/null 2>&1
  write_patterns "$dir" ".leakpatterns" "$STD_LEAKPATTERNS"
  ( cd "$dir" && bash "$CHECK" ) >/dev/null 2>&1
  local actual=$?
  if [ "$actual" -eq "$expected" ]; then
    echo "ok   - $name"; PASS=$((PASS+1))
  else
    echo "FAIL - $name (expected exit $expected, got $actual)"; FAIL=$((FAIL+1))
  fi
  rm -rf "$dir"
}

run_case "clean repo passes"            "just ordinary skill text"                      "a.md" 0
run_case "author first name"            "written by yourfirstname"                      "a.md" 1
run_case "author surname"               "contact yourlastname for details"              "a.md" 1
run_case "author email"                 "someone@yourmailhost.com"                      "a.md" 1
run_case "school name"                  "a course at YourUniversity"                    "a.md" 1
run_case "program code"                 "the yourprogram program"                       "a.md" 1
run_case "vpn ip range"                 "yourvectordb at 10.0.0.5"                      "a.md" 1
run_case "absolute home path"           "see /Users/someone/notes.md"                   "a.md" 1
run_case "git host"                     "push to yourgitserver.internal"                "a.md" 1
run_case "api key shape"                "api_key = sk-abcdefghijklmnop"                  "a.md" 1
run_case "third person prose"           "Unless he says otherwise, default to 2.0"       "a.md" 1
run_case "binary asset present"         "PK fake docx bytes"                            "a.docx" 1
run_case "case insensitive match"       "YOURFIRSTNAME wrote this"                      "a.md" 1
run_case "nested file scanned"          "youruniversity"                                "sub/b.md" 1

run_license_case() {
  local dir; dir="$(mktemp -d)"
  ( cd "$dir" && git init -q \
    && printf 'MIT License\n\nCopyright (c) 2026 Yourfirstname Yourlastname\n' > LICENSE \
    && printf 'just ordinary skill text' > a.md \
    && git add -A ) >/dev/null 2>&1
  write_patterns "$dir" ".leakpatterns" "$STD_LEAKPATTERNS"
  ( cd "$dir" && bash "$CHECK" ) >/dev/null 2>&1
  local actual=$?
  if [ "$actual" -eq 0 ]; then
    echo "ok   - name in LICENSE passes"; PASS=$((PASS+1))
  else
    echo "FAIL - name in LICENSE passes (expected exit 0, got $actual)"; FAIL=$((FAIL+1))
  fi
  rm -rf "$dir"
}
run_license_case

run_case "author name in skill file still fails" "Copyright (c) 2026 Yourfirstname Yourlastname" "SKILL.md" 1

# Self-exclusion is by exact path only. Prove it does not become a hole:
# a different file under scripts/ still fails.
run_case "other file under scripts/ still fails" "youruniversity" "scripts/helper.sh" 1

# Prove the LICENSE exclusion is exact-path, not substring: a file whose
# path merely contains "LICENSE" is not the excluded path and still fails.
run_case "path containing LICENSE substring still fails" "yourfirstname" "docs/LICENSE-NOTES.md" 1

# Self-exclusion must not suppress a real leak elsewhere in the same run:
# a repo containing a copy of the checker itself, plus a genuinely leaky
# file, must still fail on the leaky file.
run_copy_case() {
  local dir; dir="$(mktemp -d)"
  ( cd "$dir" && git init -q && mkdir -p scripts \
    && cp "$CHECK" scripts/prepublish-check.sh \
    && printf 'youruniversity' > leaky.md \
    && git add -A ) >/dev/null 2>&1
  write_patterns "$dir" ".leakpatterns" "$STD_LEAKPATTERNS"
  ( cd "$dir" && bash "$CHECK" ) >/dev/null 2>&1
  local actual=$?
  if [ "$actual" -eq 1 ]; then
    echo "ok   - copy of checker plus real leak still fails"; PASS=$((PASS+1))
  else
    echo "FAIL - copy of checker plus real leak still fails (expected exit 1, got $actual)"; FAIL=$((FAIL+1))
  fi
  rm -rf "$dir"
}
run_copy_case

# Empty repo: nothing to scan after exclusions (or no files at all). The
# checker must exit cleanly and quickly, never fall through to xargs
# invoking grep with no file arguments (which reads stdin and can hang).
# A .leakpatterns must still be present, or the missing-pattern-file guard
# would fail this for the wrong reason.
run_empty_repo_case() {
  local dir; dir="$(mktemp -d)"
  ( cd "$dir" && git init -q ) >/dev/null 2>&1
  write_patterns "$dir" ".leakpatterns" "$STD_LEAKPATTERNS"
  local outfile; outfile="$(mktemp)"
  ( cd "$dir" && bash "$CHECK" ) >"$outfile" 2>&1 </dev/null &
  local pid=$! waited=0
  while kill -0 "$pid" 2>/dev/null && [ "$waited" -lt 5 ]; do
    sleep 1; waited=$((waited+1))
  done
  if kill -0 "$pid" 2>/dev/null; then
    kill -9 "$pid" 2>/dev/null
    echo "FAIL - empty repo does not hang (still running after ${waited}s)"; FAIL=$((FAIL+1))
  else
    wait "$pid" 2>/dev/null
    local actual=$? out; out="$(cat "$outfile")"
    if [ "$actual" -eq 0 ] && [ "$out" = "prepublish-check: clean" ]; then
      echo "ok   - empty repo exits clean without hanging"; PASS=$((PASS+1))
    else
      echo "FAIL - empty repo exits clean without hanging (exit $actual, output: $out)"; FAIL=$((FAIL+1))
    fi
  fi
  rm -rf "$dir" "$outfile"
}
run_empty_repo_case

# The bugs above (NUL-stripping command substitution) only manifest once a
# repo has more than one tracked file - a single-file repo has no separator
# to strip, so it can never catch this class of defect. These multi-file
# cases are the ones that would have caught it.

run_multi_case "multi-file: leak in last file"  1 \
  "a.md" "clean one" \
  "b.md" "clean two" \
  "c.md" "clean three" \
  "d.md" "clean four" \
  "z-leak.md" "youruniversity"

run_multi_case "multi-file: leak in first file" 1 \
  "a-leak.md" "youruniversity" \
  "b.md" "clean two" \
  "c.md" "clean three" \
  "d.md" "clean four" \
  "e.md" "clean five"

run_multi_case "multi-file: all clean passes"   0 \
  "a.md" "clean one" \
  "b.md" "clean two" \
  "c.md" "clean three" \
  "d.md" "clean four" \
  "e.md" "clean five"

run_multi_case "multi-file: third-person prose in second .md file" 1 \
  "a.md" "clean one" \
  "b.md" "Unless she says otherwise, default to 2.0" \
  "c.md" "clean three"

run_case "filename with space still fails" "yourfirstname" "my notes.md" 1

# Self-exclusion, in a multi-file repo, must not blind the scan to a real
# leak elsewhere: real LICENSE, real copies of both checker files, three
# clean .md files, and one .md carrying an infrastructure address.
run_self_excluded_multi_case() {
  local dir; dir="$(mktemp -d)"
  local test_script; test_script="$(dirname "$CHECK")/test-prepublish-check.sh"
  ( cd "$dir" && git init -q && mkdir -p scripts \
    && printf 'MIT License\n\nCopyright (c) 2026 Yourfirstname Yourlastname\n' > LICENSE \
    && cp "$CHECK" scripts/prepublish-check.sh \
    && cp "$test_script" scripts/test-prepublish-check.sh \
    && printf 'clean one' > clean1.md \
    && printf 'clean two' > clean2.md \
    && printf 'clean three' > clean3.md \
    && printf 'yourvectordb at 10.0.0.5' > leak.md \
    && git add -A ) >/dev/null 2>&1
  write_patterns "$dir" ".leakpatterns" "$STD_LEAKPATTERNS"
  ( cd "$dir" && bash "$CHECK" ) >/dev/null 2>&1
  local actual=$?
  if [ "$actual" -eq 1 ]; then
    echo "ok   - multi-file with self-excluded files present still fails"; PASS=$((PASS+1))
  else
    echo "FAIL - multi-file with self-excluded files present still fails (expected exit 1, got $actual)"; FAIL=$((FAIL+1))
  fi
  rm -rf "$dir"
}
run_self_excluded_multi_case

# --- Two-tier checks: tier B (name/handle) exempts four exact manifest
# paths; tier A (infra/env) and CREDS remain hard fails everywhere,
# including those same four paths. ---

run_case "author name in README passes"                     "yourfirstname"                    "README.md" 0
run_case "school name in README still fails"                 "youruniversity"                   "README.md" 1
run_case "vpn ip range in README still fails"                "10.0.0.5"                          "README.md" 1
run_case "api key shape in README still fails"               "api_key = sk-abcdefghijklmnop"    "README.md" 1
run_case "handle in marketplace.json passes"                 "yourfirstnamehandle"              ".claude-plugin/marketplace.json" 0
run_case "infra term in marketplace.json still fails"        "yourvectordb"                      ".claude-plugin/marketplace.json" 1
run_case "author name in skill file still fails (tier B)"    "yourfirstname"                    "plugins/coursework-loop/skills/foo/SKILL.md" 1
run_case "author name in docs/README.md still fails (exact path only)" "yourfirstname"           "docs/README.md" 1

# Multi-file: clean README with attribution, clean manifests, plus one skill
# file containing a tier A term elsewhere in the same run.
run_multi_case "multi-file: attributed README + manifests + tier A leak in skill file" 1 \
  "README.md" "Written by Yourfirstname Yourlastname (@yourfirstnamehandle)" \
  ".claude-plugin/marketplace.json" "{\"owner\": \"yourfirstnamehandle\"}" \
  "plugins/coursework-loop/.claude-plugin/plugin.json" "{\"author\": \"yourfirstname\"}" \
  "plugins/coursework-loop/skills/foo/SKILL.md" "some notes about youruniversity"

# --- Pattern-file loading behavior ------------------------------------------

# 1. Missing pattern file entirely: no .leakpatterns, no .leakpatterns.example.
#    Must fail loudly (exit 1), never report clean.
run_missing_patterns_case() {
  local dir; dir="$(mktemp -d)"
  ( cd "$dir" && git init -q \
    && printf 'just ordinary skill text' > a.md \
    && git add -A ) >/dev/null 2>&1
  # deliberately: no .leakpatterns, no .leakpatterns.example written
  ( cd "$dir" && bash "$CHECK" ) >/dev/null 2>&1
  local actual=$?
  if [ "$actual" -eq 1 ]; then
    echo "ok   - missing pattern file fails loudly (exit 1)"; PASS=$((PASS+1))
  else
    echo "FAIL - missing pattern file fails loudly (expected exit 1, got $actual)"; FAIL=$((FAIL+1))
  fi
  rm -rf "$dir"
}
run_missing_patterns_case

# 2. .leakpatterns present: its patterns are used, and a string matching only
#    the example-only pattern set does NOT trigger (proves .leakpatterns is
#    actually read, and .leakpatterns.example is not silently merged in).
run_real_patterns_priority_case() {
  local dir; dir="$(mktemp -d)"
  ( cd "$dir" && git init -q \
    && printf 'this text has exampleonlymarker in it, nothing else' > a.md \
    && git add -A ) >/dev/null 2>&1
  write_patterns "$dir" ".leakpatterns" "$STD_LEAKPATTERNS"
  # deliberately no .leakpatterns.example - proves .leakpatterns alone drives the scan
  ( cd "$dir" && bash "$CHECK" ) >/dev/null 2>&1
  local actual=$?
  if [ "$actual" -eq 0 ]; then
    echo "ok   - .leakpatterns present: example-only pattern does not trigger"; PASS=$((PASS+1))
  else
    echo "FAIL - .leakpatterns present: example-only pattern does not trigger (expected exit 0, got $actual)"; FAIL=$((FAIL+1))
  fi
  rm -rf "$dir"
}
run_real_patterns_priority_case

# 3. Only .leakpatterns.example present: fallback works, warning goes to
#    stderr (not stdout), and the scan still functions (catches a real hit,
#    passes a clean repo).
run_fallback_case() {
  local dir; dir="$(mktemp -d)"
  ( cd "$dir" && git init -q \
    && printf 'contains exampleonlymarker here' > a.md \
    && git add -A ) >/dev/null 2>&1
  write_patterns "$dir" ".leakpatterns.example" "$STD_EXAMPLE_PATTERNS"
  local outfile errfile; outfile="$(mktemp)"; errfile="$(mktemp)"
  ( cd "$dir" && bash "$CHECK" ) >"$outfile" 2>"$errfile"
  local actual=$?
  if [ "$actual" -eq 1 ] && grep -q "leakpatterns.example" "$errfile" && ! grep -q "leakpatterns.example" "$outfile"; then
    echo "ok   - fallback to .leakpatterns.example works, warning on stderr"; PASS=$((PASS+1))
  else
    echo "FAIL - fallback to .leakpatterns.example works, warning on stderr (exit $actual)"; FAIL=$((FAIL+1))
  fi
  rm -rf "$dir" "$outfile" "$errfile"
}
run_fallback_case

# 4. A tier A pattern set with zero entries must not match everything (an
#    empty grep -E pattern matches every line of every file).
run_empty_tier_case() {
  local dir; dir="$(mktemp -d)"
  ( cd "$dir" && git init -q \
    && printf 'totally unrelated ordinary text' > a.md \
    && git add -A ) >/dev/null 2>&1
  write_patterns "$dir" ".leakpatterns" "B:yourfirstname
B:yourlastname"
  ( cd "$dir" && bash "$CHECK" ) >/dev/null 2>&1
  local actual=$?
  if [ "$actual" -eq 0 ]; then
    echo "ok   - zero-entry tier A does not match everything"; PASS=$((PASS+1))
  else
    echo "FAIL - zero-entry tier A does not match everything (expected exit 0, got $actual)"; FAIL=$((FAIL+1))
  fi
  rm -rf "$dir"
}
run_empty_tier_case

# 5. Comment and blank lines in the pattern file are ignored, not treated as
#    patterns: a string matching only the text of a comment line must not
#    trigger a failure.
run_comment_lines_case() {
  local dir; dir="$(mktemp -d)"
  ( cd "$dir" && git init -q \
    && printf 'marker-in-comment appears here but nothing else does' > a.md \
    && git add -A ) >/dev/null 2>&1
  write_patterns "$dir" ".leakpatterns" '# a comment mentioning marker-in-comment should never be a pattern

A:youruniversity

# another comment'
  ( cd "$dir" && bash "$CHECK" ) >/dev/null 2>&1
  local actual=$?
  if [ "$actual" -eq 0 ]; then
    echo "ok   - comment and blank lines are not treated as patterns"; PASS=$((PASS+1))
  else
    echo "FAIL - comment and blank lines are not treated as patterns (expected exit 0, got $actual)"; FAIL=$((FAIL+1))
  fi
  rm -rf "$dir"
}
run_comment_lines_case

# 6. A pattern containing a regex metacharacter (\b, \.) still works as a
#    regex after parsing, not as a literal backslash-b / backslash-dot
#    two-character string.
run_case "regex \\b metachar: word-boundary match still fires"     "a YOURPROGRAM term"     "a.md" 1
run_case "regex \\b metachar: no boundary does not false-positive"  "prefixYOURPROGRAMsuffix" "a.md" 0
run_case "regex \\. metachar: literal dot required to match"        "user@yourmailhost.net"  "a.md" 1
run_case "regex \\. metachar: no dot does not match"                "user @yourmailhostXnet here, X is not a literal dot" "a.md" 0

echo "---"; echo "passed: $PASS  failed: $FAIL"
[ "$FAIL" -eq 0 ]
