# Changelog

## 0.2.2
- `slop_lint.py`: flag the common disclosure phrasings as `ai-disclosure` errors: document noun plus generated or written by AI, "AI-generated", "<AI> was used to ... this paper", "<AI> helped me write", "I relied on <AI> for edits", "Disclosure:" or "AI use statement:" lines, and case-insensitive "with help from".
- The AI name must end its noun phrase and "helped" needs the document as its object, so sentences about AI ("OpenAI researchers", "AI policy", "Claude helped revise the model") stay `info`.

## 0.2.1
- `slop_lint.py`: AI as a paper's topic is `info`, not an error. Only disclosure or authorship wording ("written with AI", "as an AI", "ChatGPT drafted this") exits 2 (`ai-disclosure`).
- `apa_check.py`: tool-trace scan limits topic words (AI, LLM, generated) to description, keywords, subject and app fields. Title and author match software names only.

## 0.2.0
- Add tested check scripts the skills run through `${CLAUDE_SKILL_DIR}`: `stop-slop/scripts/slop_lint.py`, `assignment-pipeline/scripts/apa_check.py`, `session-handoff/scripts/state_lint.py`. Tests: `python3 -m unittest discover -s tests`.
- Skills run the scripts as their check and drop the prose checklists they replace.
- Every agent now sets `effort`; `panel-persona` pins `sonnet` instead of inheriting the session model.
