---
name: coursework-loop-doctor
description: Check and install what coursework-loop needs — python-docx, python-pptx, Pillow, pandoc, LibreOffice, and Opus model access. Use during setup, when an export fails, or when the user says "coursework-loop is broken" or "check my setup".
---

# Doctor

Report what is present, what is missing, and what each missing thing costs the user. Install only what they approve.

## Tiers

**Required for a paper** — python-docx only. A plain DOCX export needs nothing else. Never let the optional tiers block a first run.

**Needed for slides** — python-pptx, Pillow.

**Needed for visual QA of slides** — LibreOffice. Roughly 350 MB. Always ask first; never install silently.

**Needed for some format conversions** — pandoc.

**Needed for the grade loop** — Opus model access. `coursework-loop:rubric-grader` pins `model: opus`. If the user's plan lacks Opus, say so plainly during setup rather than letting them discover it mid-run.

## Checking

```bash
python3 -c "import docx; print('python-docx ok')" 2>/dev/null || echo "python-docx MISSING"
python3 -c "import pptx; print('python-pptx ok')" 2>/dev/null || echo "python-pptx MISSING"
python3 -c "import PIL;  print('Pillow ok')"      2>/dev/null || echo "Pillow MISSING"
command -v pandoc >/dev/null && echo "pandoc ok" || echo "pandoc MISSING"
command -v soffice >/dev/null && echo "libreoffice ok" || echo "libreoffice MISSING (visual QA unavailable)"
```

## Installing Python packages — read this before running pip

A bare `pip install` fails on current macOS Homebrew Python with
`error: externally-managed-environment` (PEP 668). This is the single most likely
first-run failure, and it happens on exactly the machines least able to debug it.

Try in this order, and stop at the first that works:

1. `pipx` if available.
2. A dedicated virtual environment under `${CLAUDE_PLUGIN_DATA}/venv`, created with
   `python3 -m venv`, then install into it and use its interpreter for exports.
3. `pip install --user`.

Never pass `--break-system-packages`. It does what it says.

## Installing system tools

Check for Homebrew with `command -v brew` before suggesting `brew install`. If Homebrew
is absent, do not run a failing command. Say that pandoc or LibreOffice must be installed
manually, give the download link, and continue. Homebrew itself requires a sudo password
and roughly ten minutes, which is not something to trigger without consent.

## Reporting

Finish with a short table: each dependency, present or missing, and what is unavailable
without it. Then state plainly whether the user can write a paper right now. That answer
is what they actually came for.
