# coursework-loop

Revised until it meets every criterion in your rubric, not until it hits a grade.

## What it does

- Grades a draft against your rubric and tells you exactly what to fix, criterion by criterion.
- Researches your topic with verified, checkable citations.
- Builds PPTX slide decks.
- Exports finished work as editable DOCX, not a flattened PDF or image.

## Never used Claude Code before?

Start here. This is the part almost everyone needs.

1. Install Claude Code first. Follow the official instructions at [docs.claude.com/claude-code](https://docs.claude.com/en/docs/claude-code/overview).
2. You need a paid Anthropic plan for this to work. The grade loop specifically runs on Opus, which is not available on a free account.
3. Open the Terminal app and `cd` into the folder that holds your assignment (drag the folder onto the Terminal window if you are not sure how to type the path).
4. Type `claude` and press enter. This starts Claude Code.
5. Everything below with a slash in front of it, like `/plugin`, is typed inside Claude, after you have started it, not at the regular Terminal prompt. If you type `/plugin` straight into Terminal you will see `command not found`. That is not a bug, it just means the command went to the wrong place. Start `claude` first, then type it there.
6. To hand Claude a PDF or Word file, drag the file into the Claude window. It pastes the file's path for you so you do not have to type it.
7. Claude will ask permission before it writes a file or runs a command on your computer. That is normal and expected, not an error.

## Install

Inside Claude Code, type:

```
/plugin marketplace add abdulrehman1997/claude-coursework-loop
/plugin install coursework-loop
```

Use that exact `user/repo` form, not a link to `marketplace.json`. A marketplace added from a raw URL cannot resolve the plugin's relative paths, and the install will fail.

Then run:

```
/coursework-loop-setup
```

This asks two quick questions and finishes the setup.

## First run

Try `/grade` first. Give it a draft you already wrote and, if you have one, a rubric. It scores your draft against the rubric criterion by criterion and tells you what to fix. No extra software to install, and it takes about five minutes.

The full pipeline, which drafts from scratch, grades itself, revises, and exports, is a bigger job: plan on 20 to 40 minutes, with a few permission prompts along the way. It is thorough, not fast, and this README will not pretend otherwise.

If you would rather not risk a real assignment on your first try, there is an invented sample assignment bundled in this repository at `examples/sample-assignment/`. Its own README gives the exact command to run it.

## Proof

This is illustrative output from the bundled sample assignment (an invented essay prompt on groupthink in distributed teams), not a grade any real submission received.

Excerpt from `scorecard.md`, iteration 1, 74/100:

```
## Thesis and Position: 11/15
The thesis states a position but hedges in the second clause ("may, in some
contexts, contribute to"). Commit to one side. A rubric asking you to "take a
position" is graded on how clearly you took it.

## Counterargument: 8/15
No counterargument is stated. The essay only argues its own side. Add the
strongest version of the opposing view and respond to it directly.

## Evidence and Sources: 14/20
Two of three sources are used well. The third (Cohen, 2019) is cited but
never connected to a specific claim in the paragraph it sits in.
```

Excerpt from `scorecard.md`, iteration 2, 89/100:

```
## Thesis and Position: 15/15
Sharpened. The thesis now commits to a clear side and stays consistent
through the conclusion.

## Counterargument: 13/15
Counterargument added and addressed. Minor: the response leans on assertion
in the last sentence rather than tying back to the cited theory.
```

Final scorecard: all six criteria met, and "12 of 12 citations verified" from the fact-checking pass.

Before the editing pass:

> Distributed teams might be less likely to fall into groupthink because people aren't literally in the same room, which could reduce some of the social pressure that normally happens.

After the editing pass:

> Distributed teams are not immune to groupthink. They trade the social pressure of a shared room for the social pressure of a shared thread, and the second kind is harder to see because no one has to hold eye contact to go along with it.

## Academic integrity

This toolkit drafts and revises with AI assistance. Whether that is permitted for graded work is decided by your institution and each instructor's syllabus. Check first, and disclose where required. You are the author of record: verify every citation, understand every claim, and submit nothing you could not defend in office hours. The fact-verifier agent exists because AI-fabricated citations are the fastest route to a misconduct case. Use it.

## Troubleshooting

**Typed a slash command in the terminal and got `command not found`.**
Slash commands only work inside Claude Code. Type `claude` at the terminal first, then type the command there.

**Plugin does not show up after installing.**
Run `/plugin marketplace update`, then `/reload-plugins`.

**`error: externally-managed-environment` when something tries to `pip install`.**
Run `/coursework-loop-doctor`. It sets up a virtual environment or pipx for you instead of installing into your system Python.

**The grade loop says it is unavailable.**
The `rubric-grader` agent requires Opus access. Check that your Anthropic plan includes it.

**The exported DOCX will not open.**
It is a standard Word document. Microsoft Word, LibreOffice, and Apple Pages will all open it.

## What's included

| Name | What it does |
|---|---|
| assignment-pipeline (skill) | Drafts, grades, revises, and exports a full graded assignment |
| deck-pipeline (skill) | Builds a slide deck from a prompt through to a finished PPTX |
| doc-coaching (skill) | Coaches a personal statement, essay, or cover letter in your own voice |
| grade (skill) | Scores an existing draft against a rubric, no setup required |
| graduate-presentations (skill) | Quality and formatting engine used by deck-pipeline for PPTX output |
| coursework-loop-setup (skill) | One-time setup, asks two questions |
| coursework-loop-doctor (skill) | Checks and installs what the toolkit needs |
| stop-slop (skill) | Edits out padded, hedging, and generic prose before it ships |
| research-sweep (skill) | Checkpointed research across many items, resumable if interrupted |
| session-handoff (skill) | Saves and resumes work-in-progress state between sessions |
| fact-ledger (skill) | Records your stated conventions so they are not re-asked |
| persona-panel (skill) | Runs a panel of reviewer personas over a draft |
| rubric-grader (agent) | Grades a draft against a rubric as a demanding professor |
| fact-verifier (agent) | Checks citations and claims against primary sources |
| researcher (agent) | Gathers sources and background on a topic |
| doc-stylist (agent) | Final formatting and voice pass before export |
| panel-persona (agent) | Plays a single named persona in a persona-panel review |
| bulk-extractor (agent) | Mechanical extraction of structured data from many files |

## Optional extras

HTML slide decks are not bundled with this plugin. If you want them, look for the ECC marketplace, which covers that separately.

## Removing it

```
/plugin uninstall coursework-loop
```

Uninstalling does not remove the block this plugin wrote into `~/.claude/CLAUDE.md` during setup. Open that file and delete everything between the `<!-- coursework-loop:start -->` and `<!-- coursework-loop:end -->` markers by hand.

## Credits and license

MIT licensed. See `LICENSE`.

The `stop-slop` skill is by Hardik Pandya ([hvpandya.com](https://hvpandya.com)), included under its own MIT license and attribution, kept intact as a condition of that license.

Built by Abdul Rehman.
