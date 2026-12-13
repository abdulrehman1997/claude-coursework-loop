---
name: assignment-pipeline
description: Rubric-driven coursework pipeline — assignment, homework, essay, paper, report, reflection, graded deliverable (any course). Extracts the rubric, researches with real citations, drafts, grade-loops with rubric-grader until full marks, de-slops, exports academic DOCX/PPTX. Entry point for all graded work. Works from a rubric when one exists, or infers grading criteria from the assignment prompt when it does not.
---

Before starting, tell the user: this run takes roughly 20 to 40 minutes, it will ask
permission for file writes and Python commands several times along the way, and the
draft is saved continuously so nothing is lost if the run is interrupted.

# Assignment Pipeline

Entry point for graded coursework. The draft lives in markdown (source of truth); binaries are generated, never hand-edited.

## 1. Intake

Collect before writing anything: assignment brief, **rubric** (ask if not provided — grading without it is guessing), course/professor context, word or slide count, due format, citation style. Banned always: AI mentions, em dashes.

## If there is no rubric

Most LMS assignments are a prompt paragraph, not a rubric. Do not treat a rubric as a
precondition.

1. Infer criteria from the assignment prompt, plus the syllabus if the user has one.
2. Show the inferred rubric and ask the user to confirm or correct it before drafting.
3. Save it as `rubric.md` and use it for the grade loop exactly as if it had been given.

To provide a PDF syllabus or prompt, the user can drag the file into the terminal window
to paste its path.

## 2. Rubric extraction

Convert the rubric into an explicit criteria checklist (criterion, points, what full marks requires). This checklist drives drafting and is passed verbatim to every grading round. Save as `rubric.md` next to the draft.

## 3. Research

Fan out `coursework-loop:researcher` agents (parallel, one per sub-question) for sources and evidence. Real citations only — every source must exist and be verifiable.

## 4. Draft

Write `draft.md` against the rubric checklist, citing as you go. Check word count with a single `wc -w` per revision — never thrash counts mid-writing.

Draft to roughly 95% of the word cap, not above it. Overshooting and trimming back
burns revision rounds on mechanics instead of argument, and every trimming pass risks
cutting evidence the rubric is scoring. If the cap is 1,500 words, aim for 1,425.

## 5. Grade loop (to full marks)

1. Send `draft.md` + `rubric.md` to the `coursework-loop:rubric-grader` agent.
2. Apply its fix list (highest-impact first).
3. Repeat until it scores 100% — the grader never awards full marks alongside identified weaknesses, so 100% means genuinely done.

Ask the grader to label each deduction **fixable** or **inherent**:

- **Fixable** — the draft can address it. Fix it and re-grade.
- **Inherent** — the deduction follows from the assignment's own constraints (a source
  that does not exist, a case study the prompt rules out, a word cap that will not fit
  the required scope). Do not iterate on it. Report it to the user with the reason and
  move on.

This replaces waiting three rounds to notice a criterion is stuck. A grader that can
say "this one is not fixable" on round one saves two rounds of churn.

## Scorecard

Every run writes `scorecard.md` next to the deliverable, appending one section per loop
iteration:

    # Scorecard — ASSIGNMENT TITLE

    ## Iteration 1 — 74/100
    | Criterion | Score | Required fix |
    |---|---|---|
    | Thesis clarity | 6/10 | Argument does not appear until page 3. State it in the opening paragraph. |
    | Evidence | 15/20 | Three claims in section 2 are uncited. |

    ## Iteration 2 — 89/100
    Changed since iteration 1: thesis moved to paragraph 1; four sources added to section 2.
    | Criterion | Score | Required fix |
    ...

    ## Final — all criteria met
    Citations verified: 12 of 12 checked against primary sources.

This file is the record of iterative work, which is a student's most useful evidence if
anyone ever questions how a paper was produced. Never delete or overwrite prior
iterations; append.

## 6. Verify facts

Run `coursework-loop:fact-verifier` on every citation and factual claim. This step is not
optional and is never skipped for time. Fix anything REFUTED or UNVERIFIED before styling.

Run `coursework-loop:fact-verifier` in parallel with the first grading round rather than
after it. In testing this caught a DOI that resolved to an entirely different paper
before the citation propagated into later revisions.

Report the result in the final output and in `scorecard.md`, for example
"12 of 12 citations verified against primary sources". Fabricated citations are the
fastest route to an academic misconduct case, and they are the failure this pipeline
exists to prevent.

## 7. Style pass

Run the `coursework-loop:doc-stylist` agent on the final draft: de-slop, academic voice, word-count confirmation. Then run `python3 "${CLAUDE_SKILL_DIR}/../stop-slop/scripts/slop_lint.py" draft.md` and fix every error until it exits 0 (no em dashes, no AI disclosure; an AI topic is fine).

**Before attempting any export, save the finished document as Markdown in the project
directory and tell the user its path.** Export is the last step and may fail on a machine
missing python-docx or LibreOffice. No run may end without a readable deliverable.

If export fails: report the Markdown path, say plainly that only the file conversion
failed and the writing is intact, and offer to run
`coursework-loop:coursework-loop-doctor`.

## 8. Export

- **DOCX** (default): pandoc + project `reference.docx`. Font, line spacing, and alignment follow the citation style recorded by
`coursework-loop:coursework-loop-setup`. APA and MLA are flush-left; do not justify body
text unless the user's instructor explicitly requires it. Exact recipes (including generating the reference.docx once per project) in `references/export.md`.
- **Slides**: hand off to the `coursework-loop:deck-pipeline` skill (its GATE is already satisfied by intake answers — pass them along).
- Deliver editable files. Before declaring done, run the format check on the DOCX, with NAME from the `Author:` line `coursework-loop:coursework-loop-setup` recorded:

      python3 "${CLAUDE_SKILL_DIR}/scripts/apa_check.py" final.docx --author "NAME"

  It checks font, size, spacing, alignment, reference hanging indents, author properties, em dashes and tool traces in the file properties, and lists fixes. Fix and re-export until it exits 0. It encodes APA, MLA and Chicago defaults: for IEEE, ignore the alignment and hanging-indent lines.
