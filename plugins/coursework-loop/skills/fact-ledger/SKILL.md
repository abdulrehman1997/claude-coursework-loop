---
name: fact-ledger
description: Capture project conventions and user corrections the FIRST time they're stated, into a per-project FACTS.md. Use whenever the user corrects output, states a preference ("always X", "never Y", "use Z"), or reveals a project fact (ports, hosts, budgets, naming) that isn't derivable from code.
---

# Fact Ledger

The user states conventions reactively, once, usually as a terse correction. Anything not captured at that moment gets re-litigated in a future session. This skill is the capture reflex.

## When it fires

Mid-task, the moment the user: corrects an output ("no, always double-spaced"), states a rule ("cite everything in APA"), or drops an environment fact (the staging database runs on port 5433, budget is $200). Do not wait for session end — capture immediately, keep working.

## Where facts go

- **Project-scoped** → `FACTS.md` at the project root (create on first fact). One line per fact, grouped under `## Conventions`, `## Environment`, `## Budget/limits`, `## Never`. Terse, imperative, no prose.
- **Cross-project** (about the user, their global preferences, their environment) → persistent memory (`user-profile` or a new memory file), not FACTS.md.
- A fact that contradicts an existing entry: update the entry, don't append a duplicate — FACTS.md stays short enough to read in full.

## How facts get used

Read `FACTS.md` at the start of any session in a project that has one, before producing deliverables. Treat `## Never` entries as hard gates checked before delivery. When a correction reveals an earlier delivery violated a fact, fix the delivery too — the ledger is not a confession log.
