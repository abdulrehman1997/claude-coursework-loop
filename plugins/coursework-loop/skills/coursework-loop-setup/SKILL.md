---
name: coursework-loop-setup
description: One-time setup for coursework-loop — records the user's program and citation style, writes their conventions into ~/.claude/CLAUDE.md, and runs the dependency check. Use on first install, or when the user says "set up coursework-loop", "change my citation style", or "redo setup".
---

# Setup

Runs once after install. Keep it to two questions. Everything else is derived.

## Ask

1. **Name and program.** Used in document headers and title pages.
2. **Citation style.** Offer a picklist, never free text:
   APA 7 (default) / MLA 9 / Chicago / IEEE / not sure, use APA 7.

Do not ask about font, line spacing, alignment, or file format. Derive them:

| Style | Font | Spacing | Alignment |
|---|---|---|---|
| APA 7 | Times New Roman 12 | double | flush left |
| MLA 9 | Times New Roman 12 | double | flush left |
| Chicago | Times New Roman 12 | double | flush left |
| IEEE | Times New Roman 10 | single, two-column | justified |

Deliverable format is decided per assignment, not in setup: a paper is DOCX, slides are PPTX.

## Write

Append to `~/.claude/CLAUDE.md`, creating the file if absent, inside these exact markers:

    <!-- coursework-loop:start -->
    ## Coursework conventions
    - Author: NAME, PROGRAM
    - Citation style: STYLE
    - Document defaults: FONT, SPACING, ALIGNMENT
    - Deliverables are editable DOCX or PPTX, never PDF-only or flattened images.
    - No em dashes in deliverables.
    <!-- coursework-loop:end -->

Rules:
- If the markers already exist, replace only what is between them. Never duplicate the block.
- If `~/.claude/CLAUDE.md` exists, append. Never overwrite it. It is likely to contain the user's own unrelated instructions.
- Show the user the block and confirm before writing.

Store nothing inside the plugin directory. `${CLAUDE_PLUGIN_ROOT}` changes on every update and old versions are purged. Any machine state belongs in `${CLAUDE_PLUGIN_DATA}`, which survives updates and is removed on uninstall.

## Then

Run `coursework-loop:coursework-loop-doctor` automatically. Do not ask whether to run it. An offered dependency check is a skipped one, and the failure then lands at export, thirty minutes into a real assignment.

## Removal

Tell the user, and record in the README: uninstalling the plugin does not remove the CLAUDE.md block. To remove it, delete everything between the two markers.
