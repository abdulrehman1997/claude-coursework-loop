# Read/Async Decks, Intake, and the Reusable Renderer

This file captures the patterns that turn a graded or read-as-PDF deck right on the *first* pass instead of after many correction rounds. Read it first for any assignment, reflection deck, or PDF submission.

---

## 1. Read vs live — the fork that changes everything

| | Read / async (assignment, PDF, leave-behind) | Live (talk with a speaker) |
|---|---|---|
| Who supplies the prose | The slide | The speaker |
| Bullets | **Full, self-contained sentences** the reader gets cold | Telegraphic fragments |
| Test | "Could a grader who never hears me understand this slide alone?" | "Does this support what I'll say?" |

Default coursework and submissions to **read/async**. The single biggest first-pass failure is shipping telegraphic, narration-dependent bullets for a deck nobody narrates.

---

## 2. Intake questions — ask before generating

Five questions prevent a full regeneration later:

1. **Consumption mode** — will this be presented live, or read/submitted as a file? (Decides bullet voice.)
2. **Bullet voice** — full readable sentences, or terse fragments? (For read decks, full sentences; confirm anyway.)
3. **Line spacing / density** — tight, or airy/spaced-out? Some users want 1.5–2.0 line spacing on body text. Ask, because it changes how much fits per slide.
4. **Visual direction / palette** — any topic, brand, or mood? (Else pick a topic-informed palette; default white background.)
5. **Output format** — `.pptx`, PDF, or both? If the assignment requires PDF, say so up front and remind them to export (a wrong format can score zero). Note who exports the final PDF.

Also extract the **rubric** if graded, and ask for the **source** (transcript/syllabus) if the deck must reflect or contrast specific material.

### Standing default answers

These are the shipped defaults. `coursework-loop:coursework-loop-setup` records the
user's own answers, which override anything below.

Unless the user says otherwise for a specific deck, skip re-asking questions 2-3 and default to:

- **Line spacing 2.0** on full-width body bullets, with little or no extra `space_after` between bullets — the double spacing provides the separation.
- **Fill the slide vertically.** Never leave a bullet block compressed in the top half with a large empty band below it; size and place blocks (and any callout) so content reads vertically balanced.
- Overflow safety still wins: when 2.0 spacing would overflow a box, step down (2.0 → 1.7 → 1.5) rather than shrinking fonts below readable size, and say so.
- Bullet voice stays full self-contained sentences for read decks (unchanged).

---

## 3. Self-contained bullet craft

Readable does not mean a wall of text. Make bullets *designed*:

- One full sentence or strong clause per bullet, understandable with no narrator.
- 3–5 bullets per slide; if a slide needs more, split it.
- Optional bold lead-in, then the explanation.
- Pull the memorable analogy or caveat into a **callout card** beside the bullets, not another bullet.
- Still obey assertion headlines: the slide title is a full-sentence claim, the bullets are its evidence.

---

## 4. Rubric mapping for graded decks

Turn the rubric into a fixed per-topic skeleton so no scored element goes missing. Pattern that works for a "reflect on a talk/lecture" assignment, per topic:

- **Chapter opener** (dark slide): big number + topic name (the rubric's "title") + a one-line claim + a plain-language definition.
- **Explanation slides** (1–4): what the source actually said, in its own analogies, with a callout per slide.
- **Reflection slide**: three labeled tint cards — *what clicked / what I understood*, *what stayed unclear / what I did not understand*, *what was not covered in our lectures*.
- Close with a **synthesis table** and a one-line throughline.

Ground every "not covered in lectures" claim in the **real lecture transcript or syllabus**. Cite what the lecture *did* cover before naming the gap; never invent gaps.

---

## 5. The content-module + renderer pattern (python-pptx)

Split content from design into two files. This is regenerable, reviewable, and survives many edit rounds.

- **`deck_content.py`** — `SLIDES = [ {layout, ...}, ... ]`, one dict per slide, strings only. The single source of truth for words. A reviewer reads this; a grader's content lives here.
- **`build_deck.py`** — the design system: a 16:9 deck, a palette (ink + one topic accent + one contrast + a rare highlight), Georgia headlines + Arial body (both render cross-platform; QA via LibreOffice), and one render function per layout (`title`, `spine/agenda`, `topic_open`, `bullets`, `steps`, `compare`, `reflection`, `table`, `closing`). Dispatch on `slide["layout"]`.

Design rules baked into the renderer:

- **No title underlines, no color bars/stripes/sidebars.** Separate title from body with whitespace and size. A divider *inside* a card is allowed only if the user asks.
- **Hanging-indent bullets** with a small colored dot (set `marL`/`indent` + `buClr`/`buChar` on the paragraph's `pPr`).
- **Callout / analogy cards** as the recurring motif: a rounded rectangle with a subtle tint, a centered small tag, an optional thin divider under the tag, then a bold title and body text.
- **Dark chapter slides** between topics for rhythm (dark/light sandwich).
- Kill inherited shadows where you want flat shapes (`shape.shadow.inherit = False`).

### Overflow-safe adaptive spacing (critical)

Generous line spacing overflows fixed text boxes. Make spacing adapt to content count instead of hardcoding it:

```python
def bullets(tf, items):
    n = len(items)
    sp    = 2.0 if n <= 3 else 1.5     # airy, but tighten when crowded
    size  = 14.5 if n <= 3 else 13.5   # drop a point on dense slides
    ...   # render each item at (size, line_spacing=sp)
```

Apply the same idea to callout body text: pick one line-spacing value that fits the *longest* callout in the deck (often 1.5), and use it everywhere so spacing stays consistent. If the user asks for 2.0 and the longest box overflows, reduce uniformly and tell them why — consistency beats a per-slide patchwork.

---

## 6. Cost-aware rendering and QA

Build, then convert and inspect — but spend image reads carefully:

```bash
python3 build_deck.py
soffice --headless --convert-to pdf --outdir . Deck.pptx
```

- Read the rendered **PDF pages as images** to catch overflow, overlap, low contrast, misalignment. This is the real QA and it catches bugs that math misses.
- **Reading the full multi-page PDF as images is by far the most expensive action.** Do it once for the first build; after edits, re-read **only the changed or structural slides**, never the whole deck again.
- For pure formatting questions ("what line spacing did the user set on slide N?"), use a tiny **python-pptx inspect script** that prints paragraph `alignment`/`line_spacing`/size — numbers, not pixels, at a fraction of the cost.
- Verdict-level QA: title + one content slide + the densest slide + any reflection/table slide is usually enough.

---

## 7. Preserving the user's hand-edits

Once you hand over a `.pptx`, the user may edit it in PowerPoint (spacing, centering, wording, added shapes). Regenerating from `deck_content.py` **overwrites all of it**. Before you regenerate:

- Ask whether they changed any **wording**, or only formatting.
- If only formatting: **bake those formatting changes into `build_deck.py`** so regeneration reproduces them across every slide (this is also how "apply my slide-1 change to all slides" requests are done well).
- If they changed wording: diff the file against `deck_content.py` first, or edit in place, so nothing they typed is lost.

A clean inspect script (`python-pptx` dumping per-paragraph alignment/spacing for the edited slides) tells you exactly what they changed before you touch anything.

---

## 8. First-pass checklist (what would have saved the rounds)

- Asked consumption mode + the five intake questions before generating.
- Wrote self-contained sentences for a read deck.
- Extracted the rubric; every scored cell has a home slide; gap claims grounded in the real source.
- Recast every em-dash (`grep -c "—"` == 0).
- Adaptive spacing so generous line-height never overflows.
- One render pass, then targeted re-checks only.
