#!/usr/bin/env python3
"""Lint prose for em dashes, AI disclosure and the banned phrases in references/phrases.md.

Usage: slop_lint.py <file.md|.txt|.docx> [--allow-ai]
Prints JSON. Exit 0 clean, warnings or info only; 2 on any em dash or AI disclosure; 1 on bad input.
AI as a topic (a paper about LLMs) is only "info". Only text that says AI wrote, edited or helped
with this document is an error ("ai-disclosure"). --allow-ai keeps a disclosure the owner asked for.
"""
import json
import re
import sys
import zipfile
from typing import Optional
from xml.etree import ElementTree as ET

W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"

AI_NAME = (r"(?:AI|A\.I\.|LLMs?|GPT-?\d\S*|ChatGPT|Claude|Copilot|Gemini|Anthropic|OpenAI"
           r"|(?i:an? (?:\w+ )?(?:chatbot|language model)|artificial intelligence|language models?))")
AI_TOPIC = re.compile(  # case-sensitive names, so "ai" inside words and "claude" as a given name stay clean
    r"\bAI\b|\bA\.I\.|\bLLMs?\b|\bGPT-?\d|\bChatGPT\b|\bClaude\b|\bAnthropic\b|\bOpenAI\b"
    r"|(?i:artificial intelligence|language model)"
)
_WRITE = r"(?i:written|drafted|composed|authored|edited|proofread|rewritten|polished|revised|ghostwritten|co-written)"
_WROTE = r"(?i:wrote|drafted|authored|composed|ghostwrote)"
AI_DISCLOSURE = re.compile(  # says AI wrote or helped with THIS text, not that the text is about AI
    rf"(?:^|[.!?,;:(]\s*|\b(?i:was|were|is|are|be|been|being|partly|partially|largely|entirely|mostly|also|then|and)\s+){_WRITE}\s+(?:\w+\s+){{0,3}}?(?:with|by|using|via)\s+(?:the\s+(?:help|assistance|aid)\s+of\s+|(?:\w+\s+){{0,2}}?){AI_NAME}"
    rf"|\b(?:with|using)\s+(?:the\s+)?(?:help|assistance|aid)\s+(?:of|from)\s+{AI_NAME}"
    rf"|(?:^|(?<=[.!?]\s))(?i:generated)\s+(?:by|with|using)\s+(?:\w+\s+){{0,2}}?{AI_NAME}"
    rf"|{AI_NAME}\s+(?:\w+\s+){{0,3}}?{_WROTE}\s+(?:this|it|the\s+(?:paper|essay|text|draft|document|report|section|assignment|answer))\b"
    rf"|\b(?:I|we)\s+(?:asked|used|prompted|consulted)\s+{AI_NAME}\s+(?:to\s+(?:write|draft|edit|rewrite|proofread|polish)|for\s+(?:help|feedback|edits|a draft))"
    rf"|\b(?i:as an?)\s+(?:AI|(?i:language model))\b|\bI(?:'m| am) an?\s+(?:AI|(?i:language model))\b"
)

PHRASES = [
    # throat-clearing and emphasis crutches (references/phrases.md)
    r"here'?s (the thing|what|this|that|why|the problem)", r"the uncomfortable truth", r"it turns out",
    r"the real \w+ is", r"let me be clear", r"the truth is", r"i'?ll say it again", r"i'?m going to be honest",
    r"can we talk about", r"full stop\.", r"let that sink in", r"this matters because", r"make no mistake",
    # filler
    r"at its core", r"in today'?s", r"it'?s worth noting", r"at the end of the day", r"when it comes to",
    r"in a world where", r"the reality is", r"it'?s important to note", r"\bdelve", r"\bmoreover\b",
    # business jargon
    r"lean(s|ing)? into", r"game[- ]changer", r"double(s|d)? down", r"deep dive", r"take a step back",
    r"moving forward", r"circle back", r"on the same page", r"\bunpack",
    # meta-commentary and performative emphasis
    r"plot twist", r"you already know this", r"but that'?s another post", r"dressed up as",
    r"the rest of this (essay|paper|post)", r"let me walk you through", r"in this section,? we'?ll",
    r"as we'?ll see", r"i want to explore", r"i promise", r"this is genuinely hard",
    r"what \w+ actually looks like", r"actually matters",
    # vague declaratives
    r"the reasons are structural", r"the implications are significant", r"the stakes are high",
    r"the consequences are real", r"this is the deepest problem",
    # adverb offenders named in phrases.md
    r"\b(really|literally|genuinely|honestly|simply|actually|deeply|truly|fundamentally|inherently"
    r"|inevitably|interestingly|importantly|crucially)\b",
]
PHRASE_RE = re.compile("|".join(f"(?:{p})" for p in PHRASES), re.I)


def docx_paragraphs(path: str) -> list:
    """Return (part, text) per paragraph across body, notes, headers and footers."""
    out = []
    with zipfile.ZipFile(path) as z:
        parts = sorted(n for n in z.namelist() if re.fullmatch(r"word/(document|footnotes|endnotes|header\d*|footer\d*)\.xml", n))
        if "word/document.xml" not in parts:
            raise ValueError("no word/document.xml")
        for name in parts:
            root = ET.fromstring(z.read(name))
            for p in root.iter(f"{W}p"):
                out.append("".join(t.text or "" for t in p.iter(f"{W}t")))
    return out


def lint_text(text: str, allow_ai: bool) -> list:
    """Return (rule, severity, match) for one line or paragraph."""
    hits = []
    for m in re.finditer("\u2014", text):
        hits.append(("em-dash", "error", m.group()))
    if not allow_ai:
        for m in AI_DISCLOSURE.finditer(text):
            hits.append(("ai-disclosure", "error", m.group()))
        if not AI_DISCLOSURE.search(text):
            hits.extend(("ai-topic", "info", m.group()) for m in AI_TOPIC.finditer(text))
    for m in PHRASE_RE.finditer(text.replace("’", "'")):
        hits.append(("banned-phrase", "warn", m.group()))
    return hits


def main(argv: list) -> int:
    args = [a for a in argv if not a.startswith("--")]
    allow_ai = "--allow-ai" in argv
    if len(args) != 1:
        print("usage: slop_lint.py <file.md|.txt|.docx> [--allow-ai]", file=sys.stderr)
        return 1
    path = args[0]
    try:
        if path.lower().endswith(".docx"):
            units, key = docx_paragraphs(path), "paragraph"
        elif path.lower().endswith((".md", ".txt")):
            with open(path, encoding="utf-8") as f:
                units, key = f.read().splitlines(), "line"
        else:
            raise ValueError("unsupported file type (use .md, .txt or .docx)")
    except (OSError, ValueError, zipfile.BadZipFile, ET.ParseError) as e:
        print(f"slop_lint: {e}", file=sys.stderr)
        return 1
    findings = []
    for n, text in enumerate(units, 1):
        for rule, severity, match in lint_text(text, allow_ai):
            findings.append({key: n, "rule": rule, "severity": severity, "match": match, "text": text.strip()[:160]})
    count = lambda sev: sum(f["severity"] == sev for f in findings)
    errors = count("error")
    print(json.dumps({"file": path, "ok": errors == 0, "errors": errors, "warnings": count("warn"),
                      "info": count("info"), "findings": findings}, indent=2))
    return 2 if errors else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
