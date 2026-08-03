---
name: graduate-presentations
description: "PPTX craft engine — graduate-level presentation quality controls (consumption-mode fit, argument rigor, academic voice, anti-slop visual design) plus .pptx generation. Normally invoked BY the deck-pipeline skill; trigger directly only when polishing or extending an existing .pptx deck."
---

# Graduate Presentations

A quality layer for building presentations that survive a scholarly audience: fit for how they will be consumed, rigorous in argument, precise in language, and designed on purpose rather than by template. It tells you *what good looks like* and then renders it.

## Step 0 — Decide the consumption mode BEFORE anything (most common miss)

A deck that is **read** is a different artifact from a deck that is **presented live**. Get this wrong and every later choice is wrong.

- **Read / async deck** — graded assignments, reflection decks, leave-behinds, anything submitted as a PDF, anything the audience reads with no speaker. **The slide must be self-contained: full, readable sentences a reader understands cold, with all the information on the slide.** Do NOT use telegraphic fragments that only make sense with narration — there is no narration. This is the default for coursework and submissions.
- **Live / presented deck** — a talk with a speaker. Here use the telegraphic **assertion-evidence** model below; the spoken narration carries the prose.

If the user is producing a graded assignment, a PDF submission, or a leave-behind, assume **read/async** and write self-contained slides unless they say otherwise. See `references/reading-decks.md`.

Ask the short intake in `references/reading-decks.md` *before generating* — consumption mode, bullet voice, line-spacing taste, palette, and required output format. Five questions up front prevent a full regeneration later.

## What this skill is for

Most slide decks fail in one of three ways, and AI-generated decks fail in all three at once:

1. **Thin substance** — a list of topics instead of an argument.
2. **Tell-tale language** — inflated vocabulary, filler, reflexive rule-of-three, and the heavy **em-dash habit** that is the single most visible AI tell in slide prose.
3. **Templated design** — title underlines, sidebar stripes, default blue, identical bullet layouts on every slide.

This skill fixes all three. The **assertion-evidence model** attacks substance, language, and design at once — but apply its *telegraphic body* only to live decks (see Step 0).

## The assertion-evidence model

- The **headline is a full sentence stating the slide's single message** — a claim, not a label. Not "Results," but "Treatment cut relapse by 38% over twelve months."
- The **body is evidence for that claim**. For a *live* deck: a chart, image, diagram, or a few telegraphic points. For a *read* deck: a few full-sentence, self-contained points (still grouped and designed, never a default bullet wall).
- **One slide carries exactly one idea.** If a slide needs two claims, it is two slides.

Read the headlines alone and you should hear the spine of the argument. This forces rigor, kills slop language, and kills the bullet-list look. Use it everywhere except the title and section dividers.

## Rubric-first for graded work

When a deck is graded, the rubric is the spec. Extract every scored element, then map each to a visible slide location and a fixed per-topic pattern so nothing is missing. Example pattern for a reflection assignment, per topic: a chapter opener (the topic name = its title), explanation slides (what the source said), and a **Reflection** slide with labeled blocks — "what I understood," "what I did not understand," "what was not covered in our lectures." Read the headlines as the argument, but also confirm each rubric cell is physically on a slide.

For "what was not covered in our lectures / prior work" claims, **get the actual source** (transcript, syllabus, prior paper) and ground every gap claim in it. Do not invent gaps — a grader who knows the source will catch a false claim.

## Workflow

1. **Lock consumption mode + intake.** Step 0. Run the five intake questions.
2. **Lock the argument.** Audience, single thesis, evidence base. Write the one-sentence takeaway. For graded work, extract the rubric here.
3. **Outline as assertions.** Draft the full slide sequence as complete-sentence headlines. Read top to bottom: a coherent argument with no leaps. Share with the user before generating if scope is non-trivial.
4. **Choose a topic-specific design system.** Palette, type pairing, one motif, *before* generating. See `references/visual-design.md`. Swap test: if the palette would suit an unrelated topic, it is too generic.
5. **Write in academic register.** Apply `references/academic-voice.md`. For read decks, full sentences; for live decks, telegraphic.
6. **Generate the file.** See `references/reading-decks.md` for the reusable **content-module + renderer** python-pptx pattern (split data from design, regenerable, with overflow-safe adaptive spacing), or `references/generation.md` for the pptxgenjs path.
7. **Run the anti-slop pass.** Walk `references/anti-slop.md`. Then prove it: `grep -c "—" <content>` must be 0 (recast every em-dash). "I applied stop-slop" is not evidence; the grep is.
8. **QA with fresh eyes — but cheaply.** Render to PDF (`soffice --headless --convert-to pdf`) and inspect images for overflow, overlap, low contrast, misalignment. After edits, re-render and re-read **only the changed/structural slides**, never the whole deck repeatedly — full-PDF image reads are the most expensive thing you can do. Use a python-pptx inspect script to dump paragraph formatting when you only need numbers, not pixels.

## Non-negotiables (the short list)

Never:

- **Ship telegraphic, narration-dependent bullets on a read/async deck.** The reader has no narrator. Self-contained sentences.
- **Leave em-dashes in slide prose.** Recast every one (colon, comma, period, or parentheses). Verify with grep == 0.
- **Skip the intake questions** on consumption mode, bullet voice, and line-spacing before generating.
- **Put a line, rule, or underline under a title.** Number-one AI fingerprint. Use whitespace or a background-color block. (A divider *inside* a card, if the user asks for it, is fine — that is content separation, not a slide-title underline.)
- **Add decorative color bars, stripes, or sidebar bands.** Set blocks apart with a subtle tint, a soft shadow, or an icon.
- **Default to corporate blue or to cream/beige backgrounds.** Pick a topic-informed palette; default to white.
- **Repeat one layout on every slide.** Vary structure to match content.
- **Write topic-label headlines** ("Overview," "Results"). Use assertion headlines.
- **Regenerate over the user's hand-edits without checking.** If the user edited the generated file, either bake their changes into the generator (so regeneration reproduces them) or edit in place. Ask whether they changed wording before overwriting.
- **Leak AI tics** — see `references/anti-slop.md`.

## Reference files

- `references/reading-decks.md` — Read/async vs live decks, the intake questions, self-contained bullet craft, rubric mapping, the content-module + python-pptx renderer pattern with overflow-safe adaptive spacing, cost-aware render/QA, and preserving user hand-edits. **Read this first for any graded or PDF deck.**
- `references/academic-voice.md` — Argument architecture, scholarly register, evidence/citation discipline, slide-text economy, hedging calibration.
- `references/anti-slop.md` — The complete anti-slop playbook: visual tells and verbal tells, each with the fix.
- `references/visual-design.md` — The design system: palettes, type pairings, safe fonts, varied layouts, motif, data display, spacing.
- `references/generation.md` — The pptxgenjs generation path and elevated defaults.

## Self-check before declaring done

- Consumption mode is chosen, and the slides match it (self-contained for read decks).
- The headlines, read alone, state a complete argument.
- Every slide makes one claim and shows evidence for it.
- For graded work, every rubric cell is physically present on a slide, and every "not covered" claim is grounded in the real source.
- `grep -c "—"` on the on-slide text is 0.
- No title underline, color bar, sidebar stripe, or single-edge card border anywhere.
- The palette is topic-specific; layouts vary.
- A render-to-image pass on the title, one content slide, the longest/densest slide, and any reflection/table slide shows no overflow, overlap, or low-contrast text.
