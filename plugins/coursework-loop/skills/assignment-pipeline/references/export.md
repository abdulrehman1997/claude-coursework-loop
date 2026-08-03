# Export recipes

**Precondition: the finished document must already be saved as Markdown before any
export is attempted.** If any step below fails, the writing is not lost — report the
Markdown path to the user, explain that only the file conversion failed, and offer to run
`coursework-loop:coursework-loop-doctor`. Never let an export failure end a run with
nothing to show.

## One-time per project: build `reference.docx` (TNR 12, double-spaced, justified)

```bash
pandoc -o /tmp/ref-default.docx --print-default-data-file reference.docx > /tmp/ref-default.docx
python3 - <<'EOF'
from docx import Document
from docx.shared import Pt
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
doc = Document('/tmp/ref-default.docx')
for name in ('Normal', 'Body Text', 'First Paragraph'):
    try:
        st = doc.styles[name]
    except KeyError:
        continue
    st.font.name = 'Times New Roman'
    st.font.size = Pt(12)
    pf = st.paragraph_format
    pf.line_spacing_rule = WD_LINE_SPACING.DOUBLE
    pf.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
doc.save('reference.docx')
EOF
```

Requires `python-docx` (`pip install python-docx`). Commit `reference.docx` to the project so it is built exactly once.

## Every export

```bash
pandoc draft.md -o final.docx --reference-doc=reference.docx
```

Citation styles: add `--citeproc --csl <style>.csl --bibliography refs.bib` when the course requires a formal style.

## Verify after export (do not skip)

1. Open check: `python3 -c "from docx import Document; d=Document('final.docx'); print(len(d.paragraphs),'paras OK')"`
2. Style check: first body paragraph font/size/spacing/justification match TNR 12 double justified.
3. `grep` the markdown source one final time for em dashes (`—`) and AI mentions before export — pandoc faithfully carries mistakes through.

## PDF (only when explicitly required alongside DOCX)

`soffice --headless --convert-to pdf final.docx` — deliver BOTH; never PDF alone.
