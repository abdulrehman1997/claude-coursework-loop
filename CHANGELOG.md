# Changelog

## 0.2.0
- Add tested check scripts the skills run through `${CLAUDE_SKILL_DIR}`: `stop-slop/scripts/slop_lint.py`, `assignment-pipeline/scripts/apa_check.py`, `session-handoff/scripts/state_lint.py`. Tests: `python3 -m unittest discover -s tests`.
- Skills run the scripts as their check and drop the prose checklists they replace.
- Every agent now sets `effort`; `panel-persona` pins `sonnet` instead of inheriting the session model.
