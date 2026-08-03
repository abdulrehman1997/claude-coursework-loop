---
name: deck-pipeline
description: End-to-end pipeline for any slide deck — "make slides", "build a deck", presentation, pitch, lecture, .pptx, graded slide assignment. Runs the GATE (format, audience, must-NOT-appear) before building, builds the deck with graduate-presentations, then runs a prose pass and visual QA. Entry point for all deck work.
---

# Deck Pipeline

The one entry point for deck work. Never start building slides before the GATE is answered.

## 1. GATE — ask before any building

Ask (in one compact question round; skip items already stated):

1. **Format** — PPTX. The deliverable must be editable and submittable to a course LMS, so never PDF-only or flattened images.
2. **Audience + consumption mode** — presented live (sparse slides, speaker notes) vs read alone (self-explanatory slides)? Who grades/reads it?
3. **Must-NOT-appear list** — always includes em dashes. Ask the user what else to exclude (topics, phrasings, branding, internal names, draft markers).
4. **Source material** — files, links, prior work to draw from; rubric if graded.
5. **Length** — slide count or time limit.

Record the answers at the top of the plan file — they are the acceptance criteria.

## 2. Plan → approve

Write `deck-plan.md` in the project: GATE answers, then one line per slide (title + message + evidence/visual). Get user approval on the plan BEFORE building — plan edits are cheap, deck rebuilds are not.

## 3. Build (one script, rebuild don't hand-patch)

- **PPTX** → use the `coursework-loop:graduate-presentations` skill (consumption-mode fit, argument rigor, academic voice, anti-slop design, generation mechanics).
- The markdown plan is the source of truth; a single build script renders plan → artifact. Fix problems in the plan/script and rebuild — never accumulate dozens of one-off patches to the artifact.

## 4. Quality passes (mandatory, in order)

1. `coursework-loop:stop-slop` on all slide prose and speaker notes.
2. **Must-NOT-appear sweep** — grep the deck text for every banned item (AI mentions, em dashes, user's list).
3. **Visual QA — do not delegate to the user**: render every slide to an image (`soffice --headless --convert-to pdf`, then `pdftoppm` or `sips`) and inspect each for overflow, overlap, orphaned text, contrast failures, and off-grid elements. Fix and re-render until clean. If LibreOffice is not installed, run `coursework-loop:coursework-loop-doctor` and say that visual QA was skipped rather than silently omitting it.
4. Verify against GATE answers (format, length, audience fit) before delivering.

## 5. Deliver

Editable file(s) + the plan file. State what was QA'd and how. Honor the user's must-NOT-appear list everywhere in the artifact, including filenames and document metadata.
