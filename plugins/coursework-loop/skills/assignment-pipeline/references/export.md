# Export recipes

**Precondition: the finished document must already be saved as Markdown before any
export is attempted.** If any step below fails, the writing is not lost — report the
Markdown path to the user, explain that only the file conversion failed, and offer to run
`coursework-loop:coursework-loop-doctor`. Never let an export failure end a run with
nothing to show.

## One-time per project: build `reference.docx` (TNR 12, double-spaced, alignment per citation style)

Alignment must follow the citation style recorded by `coursework-loop:coursework-loop-setup`,
not a hardcoded default. APA 7, MLA 9, and Chicago are flush left; IEEE is justified.
**Justifying an APA or MLA paper is a formatting error.** Do not "fix" the line below
back to `JUSTIFY` for those styles even though justified body text looks tidier on the page.

```bash
pandoc --print-default-data-file reference.docx > /tmp/ref-default.docx
python3 - <<'EOF'
from docx import Document
from docx.shared import Pt
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
doc = Document('/tmp/ref-default.docx')

CITATION_STYLE = 'APA'  # set from coursework-loop-setup's recorded style: APA | MLA | Chicago | IEEE
alignment = WD_ALIGN_PARAGRAPH.JUSTIFY if CITATION_STYLE == 'IEEE' else WD_ALIGN_PARAGRAPH.LEFT

for name in ('Normal', 'Body Text', 'First Paragraph'):
    try:
        st = doc.styles[name]
    except KeyError:
        continue
    st.font.name = 'Times New Roman'
    st.font.size = Pt(12)
    pf = st.paragraph_format
    pf.line_spacing_rule = WD_LINE_SPACING.DOUBLE
    pf.alignment = alignment
doc.save('reference.docx')
EOF
```

Requires `python-docx` (`pip install python-docx`). Commit `reference.docx` to the project so it is built exactly once.

## Every export

```bash
pandoc draft.md -o final.docx --reference-doc=reference.docx
```

Citation styles: add `--citeproc --csl <style>.csl --bibliography refs.bib` when the course requires a formal style.

## Hanging indents on reference entries (do not skip for APA, MLA, or Chicago)

pandoc cannot express hanging indents through `--reference-doc` styles alone, so every
reference entry comes out of the step above flush left with no indent. That is wrong
for APA, MLA, and Chicago, all three of which require a hanging indent (first line flush,
subsequent lines indented 0.5") on every reference-list entry. IEEE does not use hanging
indents. Run this post-processing step on `final.docx` immediately after the pandoc export
above, before the verify step:

```python
from docx import Document
from docx.shared import Inches

doc = Document('final.docx')

def in_references_section(paragraph, state={'in_refs': False}):
    text = paragraph.text.strip()
    if text.lower() in ('references', 'works cited', 'bibliography'):
        state['in_refs'] = True
        return False  # the heading itself is not an entry
    if paragraph.style.name.lower().startswith('heading') and state['in_refs']:
        state['in_refs'] = False  # a later heading (e.g. Appendix) ends the section
        return False
    return state['in_refs']

for p in doc.paragraphs:
    if in_references_section(p):
        p.paragraph_format.left_indent = Inches(0.5)
        p.paragraph_format.first_line_indent = Inches(-0.5)

doc.save('final.docx')
```

## Verify after export (do not skip)

```bash
python3 "${CLAUDE_SKILL_DIR}/scripts/apa_check.py" final.docx --author "NAME"
python3 "${CLAUDE_SKILL_DIR}/../stop-slop/scripts/slop_lint.py" final.docx
```

Both exit 0 or the export is not done. The first covers open check, font, size, spacing, alignment,
hanging indents, author and tool traces; the second covers em dashes and AI disclosure in the text (an AI topic is only `info`).
A paper about AI keeps its AI words in the title and body; the property check only flags tool names
in the title and tool or AI words in description, keywords, subject and the app fields.
Run `slop_lint.py draft.md` before export too: pandoc faithfully carries mistakes through.

## PDF (only when explicitly required alongside DOCX)

`soffice --headless --convert-to pdf final.docx` — deliver BOTH; never PDF alone.
