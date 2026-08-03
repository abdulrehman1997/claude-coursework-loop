# Generation

This skill supplies the standards; the `pptx` skill supplies the machinery. Do not reimplement file generation here — defer to the `pptx` skill and overlay the defaults below.

---

## Build path

1. **Read the `pptx` skill first.** For building from scratch, read its `pptxgenjs.md`; for starting from a template the user provides, read its `editing.md`. Those files carry the full API, packing/unpacking, and the render-to-image scripts.

2. **Generate with `pptxgenjs`** (no template) or by editing the user's template. Construct slides to the **assertion-evidence** pattern: a full-sentence headline plus a visual evidence body. One claim per slide.

3. **QA with the `pptx` skill's visual loop.** Convert to images and inspect for overflow, overlap, low contrast, and misalignment. Fix real defects (overflow is the most common), then stop — do not chase sub-pixel nudges. With fresh eyes, re-read on-slide text against `anti-slop.md` Part 2.

If the `pptx` skill is unavailable in the environment, `pptxgenjs` is still the tool: `npm install -g pptxgenjs`, build the deck in Node, then render via LibreOffice (`soffice --headless --convert-to pdf`) and `pdftoppm -jpeg -r 150` for inspection. But prefer the `pptx` skill's scripts when present — they are configured for the sandbox.

---

## Elevated defaults this skill overlays

Apply these on top of whatever the `pptx` skill produces:

- **Headlines are assertions, sized 30–40pt** (a touch smaller than a label title, since they are full sentences). Sentence case.
- **No title underline, color bar, sidebar stripe, or single-edge card border** — anywhere. Enforce during generation, not just QA. (See `anti-slop.md` Part 1.)
- **Palette is topic-specific**; background defaults to white if unspecified, never cream/beige.
- **Layouts vary** slide to slide; do not emit the same template repeatedly.
- **Every chart has labeled axes with units and shows uncertainty** where the data has it; flat, not 3-D.
- **Every claim that needs support carries an author–date citation**, resolved on a final references slide in one consistent style.
- **Speaker notes** carry the prose narration in scholarly register; the slide stays telegraphic.

---

## Final gate

Before presenting the file, confirm the SKILL.md self-check list passes: headline spine forms an argument, one claim per slide, zero visual fingerprints, topic-specific palette, no verbal slop, citations resolve, and a render pass is clean.
