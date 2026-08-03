---
name: persona-panel
description: Multi-persona review panel — spawn parallel in-character reviewers (design panel, review council, red-team Q&A, adversarial counsel, professor panel) over any artifact. Use when the user asks for a panel, personas, multiple perspectives, red-teaming, or a judge/jury pass on work.
---

# Persona Panel

Structured multi-perspective review using parallel `coursework-loop:panel-persona` agents.

## 1. Compose the panel

Propose 3–7 personas fitted to the artifact and stakes; let the user amend. Good panels mix incentives, not job titles — e.g. for a business deck: skeptical CFO, target customer, competitor analyst, first-time reader. Each persona gets one line: role, what they care about, temperament.

Ask for the panel question if not obvious: "approve for X?", "find what breaks", "grade against Y".

## 2. Run it

Spawn ALL `coursework-loop:panel-persona` agents in parallel (one Agent call per persona, single message). Each prompt contains: the persona line, the artifact (path or content), the panel question, and the output contract the agent already knows. For panels of 8+ or multi-round tournaments, use the Workflow tool instead (requires user opt-in).

## 3. Synthesize — do not just concatenate

- **Convergent findings** (multiple personas hit the same issue) — these are almost certainly real; rank first.
- **Productive conflicts** (personas disagree) — present the tension and a recommendation, do not average it away.
- **Each persona's "one thing"** — verbatim list.
- **Action list** — ordered by impact, each item traced to which persona(s) raised it.

## 4. Optional second round

After revisions, re-run only the personas whose objections were addressed — ask them to verify the fix, not re-review everything.
