#!/usr/bin/env bash
# Every reference to a bundled skill or agent must carry the coursework-loop:
# prefix. Bare names resolve to a developer's personal copies and fail for
# everyone else, so this is enforced rather than reviewed.
set -uo pipefail

NAMES='assignment-pipeline|deck-pipeline|graduate-presentations|doc-coaching|stop-slop|persona-panel|research-sweep|session-handoff|fact-ledger|coursework-loop-setup|coursework-loop-doctor|grade|rubric-grader|doc-stylist|fact-verifier|researcher|panel-persona|bulk-extractor'

if grep -rnE "\`($NAMES)\`" plugins/ 2>/dev/null; then
  echo "^^ FAIL: bare skill/agent reference. Prefix it with coursework-loop:" >&2
  exit 1
fi

echo "check-namespacing: clean"
exit 0
