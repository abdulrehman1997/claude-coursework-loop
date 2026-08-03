---
name: grade
description: Grade an existing draft against a rubric or assignment prompt and show exactly what to fix, criterion by criterion. Use when the user says "grade this", "how would a professor score this", "what's wrong with my draft", or wants feedback without a full rewrite. Requires no exports or installed dependencies.
---

# Grade

The fastest way to see what this toolkit does. No dependencies, no export, about five minutes.

## Input

Take whatever the user has:
- A draft plus a rubric — grade directly.
- A draft plus an assignment prompt — infer criteria from the prompt first, show the inferred rubric, and ask the user to confirm before grading.
- A draft alone — ask for the prompt or rubric. If they have neither, grade against standard graduate expectations for the genre and say clearly that is what you did.

Most assignments are a paragraph, not a rubric. Treating a rubric as a precondition would
exclude the majority of real coursework.

To hand over a PDF, the user can drag the file into the terminal window to paste its path.

## Run

1. Send the draft and criteria to `coursework-loop:rubric-grader`.
2. Show the per-criterion scores and the specific required fixes. Do not soften them.
3. Write `scorecard.md` next to the draft, using the format in
   `coursework-loop:assignment-pipeline`.
4. Offer, but do not automatically start, the full revision loop.

## Point of this skill

The user sees a demanding, specific critique of their own real work within a few minutes
of installing. That is the moment worth having. Do not bury it behind setup, exports, or
a sample assignment.
