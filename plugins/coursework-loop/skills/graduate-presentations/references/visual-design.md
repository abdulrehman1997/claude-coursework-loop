# Visual Design System

Intentional design is what makes a deck look human-made. The principle throughout: every choice should be specific to *this* topic, and every element on a slide should carry meaning. Decoration for its own sake is the enemy.

---

## 1. Palette — chosen for the topic, not by default

Pick a palette that feels designed for the subject. **The swap test:** if you could drop your colors into a completely unrelated presentation and it would still "work," your choices are too generic — make them more specific.

**Dominance, not equality.** One color should dominate (60–70% of visual weight), with 1–2 supporting tones and one sharp accent. Giving every color equal weight reads as unconsidered.

**Dark/light sandwich.** Use dark backgrounds for the title and conclusion slides and light for content, or commit to dark throughout for a premium feel. Consistency matters more than the specific choice.

Starting palettes (adapt the hue to the subject — these are inspiration, not defaults):

| Theme | Primary | Secondary | Accent |
|-------|---------|-----------|--------|
| Midnight Executive | `1E2761` navy | `CADCFC` ice blue | `FFFFFF` white |
| Forest & Moss | `2C5F2D` forest | `97BC62` moss | `F5F5F5` cream |
| Ocean Gradient | `065A82` deep blue | `1C7293` teal | `21295C` midnight |
| Charcoal Minimal | `36454F` charcoal | `F2F2F2` off-white | `212121` black |
| Warm Terracotta | `B85042` terracotta | `E7E8D1` sand | `A7BEAE` sage |
| Berry & Cream | `6D2E46` berry | `A26769` dusty rose | `ECE2D0` cream |
| Teal Trust | `028090` teal | `00A896` seafoam | `02C39A` mint |
| Cherry Bold | `990011` cherry | `FCF6F5` off-white | `2F3C7E` navy |

When no palette is specified, default backgrounds to **white** (`FFFFFF`) — never cream/beige (`F5F5DC`, `FAF0E6`, `FFF8E1`).

---

## 2. Typography

**Fonts are rendered by the viewer's PowerPoint, and render-QA via LibreOffice substitutes fonts it lacks** — sometimes at different widths, so an overflow check can be wrong for substituted fonts.

- **Safe fonts** (render true-to-width in QA and ship with Office): Arial, Calibri, Cambria, Times New Roman, Courier New, Bookman Old Style, Century Schoolbook. Use these for body text and anywhere fit matters.
- **Headers with personality at no QA risk:** pair a safe serif header (Cambria, Bookman Old Style, Century Schoolbook) with a safe sans body (Calibri or Arial). Contrast without sacrificing reliable overflow checks.
- **If the user requests a font outside the safe list** (e.g., Georgia, Trebuchet MS): use it where asked, size those containers with ~10% extra slack, and do not trust QA text-fit on them.
- **Never default to Aptos** — no metric-compatible substitute here and missing from older Office installs.

| Element | Size |
|---------|------|
| Slide title (assertion headline) | 30–40pt bold (slightly smaller than a label title because it is a full sentence) |
| Section header | 20–24pt bold |
| Body / supporting points | 14–16pt |
| Captions and citations | 10–12pt muted |

Hold one capitalization convention across the whole deck (sentence case reads more scholarly than Title Case for full-sentence headlines).

---

## 3. Layout patterns — vary them

Do not repeat one layout. Let each slide's content choose its structure. A working set:

- **Two-column** — assertion headline on top; text evidence left, chart/image right.
- **Half-bleed image** — image fills one half of the slide; headline and a few evidence points overlay or sit on the other half.
- **Big-stat callout** — one number at 60–72pt as the evidence, with a small label and source beneath. Powerful for a single decisive result.
- **Comparison columns** — before/after, our method vs. baseline, two conditions side by side.
- **Timeline / process flow** — numbered steps with arrows for methods or chronology.
- **Single figure, full bleed** — one chart or diagram doing all the work, with the claim in the headline and a caption beneath.

Match the form to the message: a decisive number wants a stat callout; a trend wants a line chart; a mechanism wants a diagram.

---

## 4. Motif — one element, repeated

Commit to a single distinctive element and carry it across every slide for coherence: rounded image frames, icons seated in colored circles, a consistent caption placement, a recurring diagram style.

**Do not use a stripe, bar, or title underline as the motif** — those are anti-slop violations (see `anti-slop.md`). The motif should be a positive design choice that recurs, not decorative geometry.

---

## 5. Data display

Charts are evidence; treat them as arguments.

- Put the takeaway in the **assertion headline**, not in a vague chart title ("Figure 1").
- **Label every axis with units.** No unlabeled magnitudes.
- **Show uncertainty** — error bars, confidence bands — wherever the data has it.
- **Flat, not 3-D.** No 3-D pies, no drop-shadowed bars, no heavy gridlines.
- **Direct-label** series where possible instead of relying on a separate legend.
- **Large stat callouts** (60–72pt number, small label below) for a single decisive figure.

---

## 6. Spacing

- Minimum 0.5" margins from slide edges.
- 0.3–0.5" between content blocks; pick one gap and use it consistently.
- Leave breathing room — do not fill every inch. Whitespace is a design element, and it is also what separates a title from its body in place of a (forbidden) underline.
- Set `margin: 0` on text boxes when aligning shapes to text edges, or offset the shape to account for the text box's internal padding.

---

## 7. Structure-level design

- **Title and conclusion slides:** dark background, large type, minimal content — the one-sentence thesis can stand almost alone.
- **Content slides:** lighter background, assertion headline, single visual + sparse evidence.
- **Section dividers:** a brief moment of the dark/accent treatment to signal a turn in the argument; these are the rare slides that may carry only a few words.
