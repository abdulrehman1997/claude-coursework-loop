---
name: session-handoff
description: Save or resume work-session state via a per-project SESSION-STATE.md. Use when the user says "save state", "save session", "where were we", "resume", "continue from last time", when ending a substantial work session, or when context is running low and work must survive a fresh session.
---

# Session Handoff

One canonical state file per project: `SESSION-STATE.md` at the project root, overwritten (never appended) each save. It is the single source of truth for "where were we" — replaces ad-hoc `project-state.md`, `RESUME-HERE.md`, `STATE.md` variants. Commit it with the project when the project uses git.

A Stop hook shipped with this plugin enforces freshness: in any project that has a `SESSION-STATE.md`, stopping without refreshing it this session is blocked until the file is updated. Creating the file in a project is what opts that project in.

## Saving ("save state", session end, low context)

1. Gather honestly: conversation, `git status`/`git diff`, test/build results actually observed.
2. Write `SESSION-STATE.md` at the project root using `TEMPLATE.md` in this skill directory. Every section filled; write "None" rather than omitting. The **What did NOT work** section is the most valuable — record exact failure reasons so no future session retries them.
3. Claims of "works" require evidence (test output, HTTP status, screenshot); otherwise list under Not tried yet.
4. Run `python3 "${CLAUDE_SKILL_DIR}/scripts/state_lint.py" SESSION-STATE.md`. It enforces the 100-line cap and the required headings; on exit 2, fix what it lists (cut the oldest detail first) and rerun until it exits 0.
5. Show the user a 3–5 line summary (not the whole file) and ask if anything needs correcting.

## Resuming ("where were we", "resume", "continue")

1. Read `SESSION-STATE.md` in the project root. If missing, check recent `git log`, then offer to create the file.
2. Cross-check staleness: `git log --oneline -5` — if commits are newer than the file's Last Updated, say so and reconcile before trusting it.
3. Brief the user in ≤5 lines: goal, last confirmed state, the Exact Next Step. Then start on the Exact Next Step unless redirected.

## Mid-session checkpoints

For long sessions, refresh the file after each major milestone — cheap insurance against crashes and rate-limit interruptions. The Stop hook only enforces the final refresh.
