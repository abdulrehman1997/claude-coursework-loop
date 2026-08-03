# Anti-Slop Playbook

The goal: a deck free of the visual and verbal fingerprints of generated content — the flat, templated look and the padded, hedging prose that make a deck tedious to read. Walk both checklists. For each tell, the fix is given, not just the prohibition.

---

## Part 1 — Visual tells

These are the patterns that make a viewer think "a tool generated this." Most are decorative habits that add no information.

### 1. The title underline / accent rule
**Tell:** A short colored line or full-width rule sitting under every slide title.
**Why it reads as AI:** It is the single most common generated-deck signature. Human designers separate a title from body with space and size, not a decorative line.
**Fix:** Delete it. Create separation with whitespace, a size jump (title 36–44pt vs. body 14–16pt), or by seating the title on a band of background color (a *full* color block behind the title is fine — a thin *line* is not).

### 2. Color bars and stripes
**Tell:** Header/footer bands spanning the slide width; a vertical stripe down one edge; a thin accent stripe along one side of a card; "single-side borders" on rectangles.
**Why it reads as AI:** These are filler geometry — they decorate without carrying meaning, and generators lean on them to look "designed."
**Fix:** To set a block apart, use a subtle background tint (a few percent of your accent color), a soft drop shadow, or an icon. If a divider is genuinely needed, a single hairline between two columns is acceptable; edge stripes are not.

### 3. Default corporate blue
**Tell:** The whole deck in generic `#1F4E79`-ish blue with no relationship to the subject.
**Fix:** Choose a palette informed by the topic (see `visual-design.md`). Apply the swap test: if the palette would suit an unrelated subject equally well, it is too generic.

### 4. Warm-neutral default backgrounds
**Tell:** Cream, beige, or "linen" backgrounds (`#F5F5DC`, `#FAF0E6`, `#FFF8E1`) chosen by default rather than on purpose.
**Fix:** Default to white (`#FFFFFF`) or to the user's brand palette. Use a tinted background only as a deliberate design choice, not a fallback.

### 5. The repeated three-up grid
**Tell:** Every content slide is the same "three icons in circles, bold header, blurb beneath" layout.
**Why it reads as AI:** Repetition of one template is the visual equivalent of a verbal verbal tic. Real decks vary structure to fit content.
**Fix:** Vary layouts across slides — two-column, half-bleed image, big-stat callout, comparison columns, timeline. Let each slide's content choose its form. (See the layout catalog in `visual-design.md`.)

### 6. Text-only bullet slides
**Tell:** Title plus a bulleted list, nothing else.
**Fix:** Apply assertion-evidence: the headline asserts, the body *shows* (chart, image, diagram). If the support is genuinely a short list, make it a few telegraphic phrases with strong size contrast — not full sentences ending in periods.

### 7. Centered body text
**Tell:** Paragraphs and lists centered on the slide.
**Fix:** Left-align all body text and lists. Center only titles, and only when the layout calls for it.

### 8. Decoration overload
**Tell:** Gradients on everything, drop shadows on every element, glow effects, three different icon styles, clip-art.
**Fix:** Pick one motif and repeat it (see `visual-design.md`). One consistent icon family, used sparingly, where icons add meaning. Restraint reads as competence.

### 9. Low-contrast everything
**Tell:** Light gray text on white, mid-tone text on a tinted background, dark icons on a dark field.
**Fix:** Body text needs strong contrast against its background; so do icons. When an icon sits on a dark area, give it a contrasting circle. Verify by rendering to image, not by eye in the editor.

### 10. Filler slides
**Tell:** Standalone "Agenda," "Thank You," "Questions?" slides that carry no content.
**Fix:** Cut them, or make them work. An agenda earns its place only if the talk is long enough to need a map; a closing slide should restate the one-sentence takeaway or show contact/citation, not just say "Thanks."

### 11. Chartjunk
**Tell:** 3-D pie charts, heavy gridlines, redundant legends, decorative axes, unlabeled axes.
**Fix:** Flat charts; label axes and units; put the takeaway in the assertion headline; remove every line that does not carry data. A chart is evidence for a claim, so make the claim legible at a glance.

---

## Part 2 — Verbal tells

On-slide text and speaker notes both leak these. Slide text should additionally be telegraphic — the spoken narration carries the prose.

### Filler phrases — cut on sight
These add length, not meaning:
- "In today's fast-paced / rapidly evolving / ever-changing world…"
- "It's important to note that…" / "It is worth noting that…" / "Needless to say…"
- "At the end of the day…" / "When all is said and done…"
- "It goes without saying…" (then don't say it)
- "In order to" → "to"; "due to the fact that" → "because"

**Before:** "In today's rapidly evolving landscape, it is important to note that organizations must adapt."
**After:** "Three forces are now reshaping the field."

### Inflated vocabulary used reflexively
These words aren't banned, but generators reach for them as filler. Use them only when they are the precise word:
- **delve, dive into, explore the landscape, navigate the complexities**
- **leverage** (when "use" is meant), **harness, unlock, utilize, facilitate**
- **robust, seamless, scalable, cutting-edge, state-of-the-art, best-in-class**
- **game-changer, paradigm shift, revolutionary, transformative, disruptive**
- **tapestry, realm, journey, testament to, plethora, myriad**

**Before:** "We leverage a robust, cutting-edge framework to unlock transformative insights."
**After:** "Our method recovers 38% more signal than the prior baseline."

### Structural tics
- **Reflexive rule-of-three:** every list is three adjectives or three clauses ("fast, reliable, and scalable"). Vary list length; use two or four when that is the true count.
- **"Not only X but also Y"** as a default connective. Often "X and Y" is cleaner.
- **Stacked transitions:** "Moreover," "Furthermore," "Additionally," "In addition" piled across consecutive points. On slides, usually delete them entirely.
- **Em-dash as a structural crutch** — when several sentences each lean on an em-dash to bolt on a clause, rewrite some as full sentences.
- **Conclusion clichés:** a slide titled "In Conclusion," "To Sum Up," or "Key Takeaways." Replace with an assertion that states the conclusion itself.

### Hedging and intensifier problems
- **Hedge stacking:** "may potentially," "could possibly," "it seems that perhaps." Pick one hedge or none. Hedge where the evidence is genuinely uncertain; state firmly where it is not. (See `academic-voice.md` on calibration.)
- **Empty intensifiers:** "very," "really," "significantly," "substantially" with no number. Replace with the quantity: not "significantly faster," but "2.3× faster."

### Slide-text mechanics
- **Full sentences ending in periods in a bullet list.** Slide bullets are telegraphic fragments; reserve full sentences for the assertion headline.
- **Inconsistent capitalization** — Title Case on some headers, sentence case on others. Pick one convention and hold it.
- **Vague quantifiers:** "many," "several," "a number of," "various" where a figure is known. Use the figure.

---

## How to run the pass

1. Read every slide's text top to bottom against Part 2. Flag and rewrite each tell.
2. Render the deck to images and inspect against Part 1.
3. Read the headlines in isolation — they should form an argument and contain zero topic-labels.
4. Read three random body lines aloud. If any sounds like a press release or a chatbot, rewrite it in plain, precise language.
