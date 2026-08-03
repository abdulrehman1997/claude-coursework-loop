#!/usr/bin/env bash
# Pre-publication leak scan. Exits 1 on any finding.
# Run locally before pushing; also runs in CI on every push and PR.
#
# Personal identifiers are NOT stored in this script. They live in
# .leakpatterns (gitignored, machine-local) so this file itself never
# needs to contain the strings it protects. See .leakpatterns.example
# for the format and a copy-me starting point.
set -uo pipefail

FAIL=0

# --- Load personal patterns -------------------------------------------------
#
# .leakpatterns is gitignored and holds the real, personal patterns.
# .leakpatterns.example is tracked and holds only generic placeholders, so
# the repo (and CI, which never has the real file) still has something to
# run against. If neither exists, the scan cannot know what to look for and
# must refuse to run rather than silently reporting clean.
PATTERNS_FILE=""
if [ -f ".leakpatterns" ]; then
  PATTERNS_FILE=".leakpatterns"
elif [ -f ".leakpatterns.example" ]; then
  PATTERNS_FILE=".leakpatterns.example"
  echo "WARNING: .leakpatterns not found; falling back to .leakpatterns.example." >&2
  echo "WARNING: this scan is using generic placeholder patterns only and is NOT personalised." >&2
else
  echo "FATAL: no pattern file found (.leakpatterns or .leakpatterns.example)." >&2
  echo "FATAL: refusing to report clean without knowing what to look for." >&2
  exit 1
fi

# Parse as plain text, never `source` (that would execute arbitrary shell
# from a file this script doesn't control the contents of). Each line is
# either blank, a comment (first non-space char is '#'), or "A:pattern" /
# "B:pattern". Splitting on the tier prefix uses parameter expansion
# (${line#A:}), not word-splitting or a regex, so the rest of the line -
# spaces, quotes, backslashes, an embedded '#' - is carried through byte
# for byte as the literal pattern text.
TIER_A_PATTERNS=()
TIER_B_PATTERNS=()
while IFS= read -r line || [ -n "$line" ]; do
  case "$line" in
    '') continue ;;
    '#'*) continue ;;
    A:*) TIER_A_PATTERNS+=("${line#A:}") ;;
    B:*) TIER_B_PATTERNS+=("${line#B:}") ;;
    *) : ;; # malformed line (no recognised tier prefix): ignore, don't guess
  esac
done < "$PATTERNS_FILE"

# Joins pattern-array elements into a single '|'-separated alternation for
# grep -E. Bash 3.2 has no namerefs, so the caller passes the array elements
# as positional args; this only ever handles short plain-text pattern
# fragments (no NUL bytes), so command substitution here is safe - it is
# NUL-separated *file* data that must never go through `$(...)`.
build_alternation() {
  local out="" first=1 p
  for p in "$@"; do
    if [ "$first" -eq 1 ]; then out="$p"; first=0; else out="${out}|${p}"; fi
  done
  printf '%s' "$out"
}

# 1. Identity, infrastructure, and credential patterns, split into two tiers.
#
# Tier A: infrastructure/environment references and credential shapes. Never
# intentional, no exceptions anywhere (besides SELF_EXCLUDE below). Loaded
# from the patterns file; empty string if the file defines no A: lines.
IDENT_A=""
if [ ${#TIER_A_PATTERNS[@]} -gt 0 ]; then
  IDENT_A="$(build_alternation "${TIER_A_PATTERNS[@]}")"
fi

# CREDS stays hardcoded here, deliberately. Nothing in it is personal - it's
# generic credential shapes (api_key=, password=, sk-... tokens, PEM
# headers) that are useful to every user of this tool out of the box, not
# just this repo's author.
CREDS='api[_-]?key[[:space:]]*[=:]|secret[[:space:]]*[=:]|password[[:space:]]*[=:]|token[[:space:]]*[=:]|BEGIN (RSA|OPENSSH|PRIVATE)|\bsk-[A-Za-z0-9]{16,}'

# Tier B: the author's name and GitHub handle, loaded from the patterns
# file. Unlike tier A, this one has a small, deliberate set of places where
# it belongs: LICENSE copyright, README attribution, and the two plugin
# manifests. Everywhere else it is still a hard fail, same as tier A. Kept
# as a separate pattern/tier (not folded into IDENT_A) precisely so its
# exemption list can differ from IDENT_A's blanket zero-exceptions rule.
IDENT_B=""
if [ ${#TIER_B_PATTERNS[@]} -gt 0 ]; then
  IDENT_B="$(build_alternation "${TIER_B_PATTERNS[@]}")"
fi

# Tier B's exemptions, by exact repo-relative path only - same reasoning as
# SELF_EXCLUDE below: never a directory or glob, so `docs/README.md` or a
# file that merely contains "README.md" as a substring still fails. LICENSE
# is listed here for documentation even though SELF_EXCLUDE already removes
# it from every tier; the other three paths are exempt from tier B only and
# remain fully subject to tier A and CREDS.
TIERB_EXEMPT=(
  "LICENSE"
  "README.md"
  ".claude-plugin/marketplace.json"
  "plugins/coursework-loop/.claude-plugin/plugin.json"
)

is_tierb_exempt() {
  local f="$1" ex
  for ex in "${TIERB_EXEMPT[@]}"; do
    [ "$f" = "$ex" ] && return 0
  done
  return 1
}

# Files that are part of the leak-check machinery itself. LICENSE legitimately
# carries the author's name as copyright attribution, this script plus its
# test suite necessarily contain the literal patterns above as pattern text
# and test fixtures, and .leakpatterns.example necessarily contains its own
# placeholder patterns as literal text (which would otherwise match
# themselves whenever CI falls back to using it as the pattern source).
# Excluded by exact repo-relative path only - never by directory or glob -
# so a real leak anywhere else, including a future script under scripts/, is
# still caught. Adding a path here is a deliberate, visible edit; nothing
# else should be added lightly.
SELF_EXCLUDE=(
  "LICENSE"
  "scripts/prepublish-check.sh"
  "scripts/test-prepublish-check.sh"
  ".leakpatterns.example"
)

is_self_excluded() {
  local f="$1" ex
  for ex in "${SELF_EXCLUDE[@]}"; do
    [ "$f" = "$ex" ] && return 0
  done
  return 1
}

# Tracked files minus SELF_EXCLUDE, as a bash array - never command
# substitution. `$(...)` strips embedded NUL bytes, so a NUL-separated list
# assigned via `$(...)` silently collapses into one garbage concatenated
# string the moment there is more than one file; a single-file input hides
# the bug completely because there is no separator to strip. Reading into an
# array with `read -r -d ''` preserves each path as a distinct element no
# matter how many files there are.
FILES=()
while IFS= read -r -d '' f; do
  is_self_excluded "$f" || FILES+=("$f")
done < <(git ls-files -z)

# Guard: bash 3.2 errors under `set -u` when expanding an empty array, and
# calling grep with zero file arguments would make it fall back to reading
# stdin (which can hang on a terminal). Both are avoided by checking count
# first and passing the array directly to grep - no xargs, so a file grep
# cannot read produces a loud, visible error instead of a silently discarded
# one from a stray `2>/dev/null` on the process substitution.
#
# IDENT_A/IDENT_B are also guarded for emptiness: grep -E with an empty
# pattern matches every line of every file, which would fail the build on
# nothing at all. A tier with zero patterns is skipped, not run.
if [ ${#FILES[@]} -gt 0 ]; then
  if [ -n "$IDENT_A" ] && grep -nIiE "$IDENT_A" -- "${FILES[@]}"; then
    echo "^^ FAIL: infrastructure or environment reference (tier A, no exceptions)" >&2
    FAIL=1
  fi

  if grep -nIiE "$CREDS" -- "${FILES[@]}"; then
    echo "^^ FAIL: credential-shaped string" >&2
    FAIL=1
  fi
fi

# FILES again, minus the tier B exemption list. Built with a plain loop (not
# `$(...)`) and guarded the same way as FILES itself, since bash 3.2 also
# errors expanding FILES[@] when FILES is empty under `set -u`.
TIERB_FILES=()
if [ ${#FILES[@]} -gt 0 ]; then
  for f in "${FILES[@]}"; do
    is_tierb_exempt "$f" || TIERB_FILES+=("$f")
  done
fi

if [ ${#TIERB_FILES[@]} -gt 0 ]; then
  if [ -n "$IDENT_B" ] && grep -nIiE "$IDENT_B" -- "${TIERB_FILES[@]}"; then
    echo "^^ FAIL: author name/handle outside an attribution file (tier B)" >&2
    FAIL=1
  fi
fi

# 2. Binary assets must not exist. Office files are ZIP archives whose XML
#    carries author metadata, which is a leak vector greps cannot see.
if git ls-files | grep -iE '\.(docx|pptx|xlsx|zip|pdf)$'; then
  echo "^^ FAIL: binary asset committed. Inspect with: unzip -p FILE docProps/core.xml" >&2
  FAIL=1
fi

# 3. Heuristic: identity hides in third-person prose more often than in names.
#    Hits here are reviewed by hand, and they fail the build until removed.
#    Same array treatment as above: read into an array (not `$(...)`, which
#    strips NULs), and only call grep once there is at least one file.
MD_FILES=()
while IFS= read -r -d '' f; do
  MD_FILES+=("$f")
done < <(git ls-files -z '*.md')

if [ ${#MD_FILES[@]} -gt 0 ] && grep -nE "\b(he|his|him|she|her|hers) (says|said|edited|wants|prefers|likes|asked)\b|standing answers" -- "${MD_FILES[@]}"; then
  echo "^^ FAIL: third-person reference to a specific person. Genericize to 'the user'." >&2
  FAIL=1
fi

if [ "$FAIL" -eq 0 ]; then
  echo "prepublish-check: clean"
fi
exit $FAIL
