#!/usr/bin/env python3
"""Check a DOCX against APA 7 defaults: Times New Roman 12, double spacing, flush left,
hanging-indent references, author properties, no em dashes, no tool traces in properties.

Usage: apa_check.py <file.docx> [--author "Full Name"]
Prints JSON {ok, checks[], fixes[]}. Exit 0 all pass, 2 any fail, 1 unreadable input.
Reads word/document.xml and word/styles.xml only (no python-docx): run overrides win, then the
paragraph style chain, then docDefaults. Table paragraphs are skipped for spacing and alignment.
"""
import json
import re
import sys
import zipfile
from typing import Optional
from xml.etree import ElementTree as ET

WNS = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
W = f"{{{WNS}}}"
FONT = "Times New Roman"
# Tools leave traces in these fields, so topic words (AI, LLM, generated) count there.
TRACE_FIELDS = {"description", "keywords", "subject", "category", "contentStatus", "Application", "AppVersion", "Company", "Manager"}
TOOL_TRACE = re.compile(r"python-docx|python-pptx|pandoc|libreoffice|openoffice|docx4j|aspose|openpyxl|claude|anthropic"
                        r"|chatgpt|openai|\bgpt\b|\bAI\b|generated|\bllm\b", re.I)
# Title, author and other fields can legitimately name AI as a topic or a person: software names only.
TOOL_NAME = re.compile(r"python-docx|python-pptx|pandoc|libreoffice|openoffice|docx4j|aspose|openpyxl", re.I)
REF_HEADINGS = {"references", "works cited", "bibliography"}


def attr(el: Optional[ET.Element], name: str) -> Optional[str]:
    return None if el is None else el.get(W + name)


class Styles:
    def __init__(self, styles_xml: Optional[bytes], theme_xml: Optional[bytes]) -> None:
        self.by_id: dict = {}
        self.names: dict = {}
        self.def_r: Optional[ET.Element] = None
        self.def_p: Optional[ET.Element] = None
        self.default_pstyle: Optional[str] = None
        self.minor = self.major = None
        if theme_xml:
            t = ET.fromstring(theme_xml)
            for tag, field in (("minorFont", "minor"), ("majorFont", "major")):
                latin = next((e for e in t.iter() if e.tag.endswith("}" + tag)), None)
                lat = None if latin is None else next((c for c in latin if c.tag.endswith("}latin")), None)
                setattr(self, field, None if lat is None else lat.get("typeface"))
        if styles_xml:
            root = ET.fromstring(styles_xml)
            d = root.find(W + "docDefaults")
            if d is not None:
                self.def_r = d.find(f"{W}rPrDefault/{W}rPr")
                self.def_p = d.find(f"{W}pPrDefault/{W}pPr")
            for s in root.iter(W + "style"):
                sid = s.get(W + "styleId")
                self.by_id[sid] = s
                self.names[sid] = attr(s.find(W + "name"), "val") or sid
                if s.get(W + "type") == "paragraph" and s.get(W + "default") == "1":
                    self.default_pstyle = sid

    def chain(self, sid: Optional[str]) -> list:
        out, seen = [], set()
        while sid and sid in self.by_id and sid not in seen:
            seen.add(sid)
            out.append(self.by_id[sid])
            sid = attr(self.by_id[sid].find(W + "basedOn"), "val")
        return out

    def font_of(self, rfonts: ET.Element) -> Optional[str]:
        theme = attr(rfonts, "asciiTheme")
        if theme:
            return self.major if theme.startswith("major") else self.minor
        return attr(rfonts, "ascii") or attr(rfonts, "hAnsi")

    def resolve(self, sources: list, path: str, getter) -> Optional[str]:
        """First source (most specific first) whose element at `path` yields a value."""
        for src in sources:
            if src is None:
                continue
            v = getter(src.find(path))
            if v is not None:
                return v
        return None


def paragraphs(root: ET.Element) -> list:
    """(paragraph element, in_table) in document order."""
    out = []

    def walk(el: ET.Element, in_table: bool) -> None:
        for c in el:
            if c.tag == W + "p":
                out.append((c, in_table))
            else:
                walk(c, in_table or c.tag == W + "tbl")

    walk(root, False)
    return out


def check_paragraphs(doc: ET.Element, st: Styles) -> dict:
    bad = {"font": [], "size": [], "line-spacing": [], "alignment": [], "references-hanging-indent": []}
    in_refs = False
    for n, (p, in_table) in enumerate(paragraphs(doc), 1):
        text = "".join(t.text or "" for t in p.iter(W + "t")).strip()
        if not text:
            continue
        ppr = p.find(W + "pPr")
        sid = attr(None if ppr is None else ppr.find(W + "pStyle"), "val") or st.default_pstyle
        chain = st.chain(sid)
        style_name = (st.names.get(sid) or "").lower()
        is_heading = style_name.startswith(("heading", "title"))
        p_src = [ppr] + [s.find(W + "pPr") for s in chain] + [st.def_p]
        r_src_style = [s.find(W + "rPr") for s in chain] + [st.def_r]

        line = st.resolve(p_src, W + "spacing", lambda e: None if e is None or e.get(W + "line") is None
                          else f"{e.get(W + 'line')}/{e.get(W + 'lineRule') or 'auto'}")
        jc = st.resolve(p_src, W + "jc", lambda e: attr(e, "val")) or "left"
        if not in_table:
            if line is None or line.split("/")[0] != "480" or line.split("/")[1] not in ("auto", "exact", "atLeast"):
                bad["line-spacing"].append(n)
            if jc in ("both", "right", "distribute", "end") or (jc == "center" and not is_heading and len(text) > 120):
                bad["alignment"].append(n)

        if text.lower() in REF_HEADINGS and is_heading:
            in_refs = True
        elif is_heading:
            in_refs = False
        elif in_refs and not in_table:
            hang = st.resolve(p_src, W + "ind", lambda e: attr(e, "hanging"))
            if hang != "720":
                bad["references-hanging-indent"].append(n)

        for r in p.iter(W + "r"):
            if not "".join(t.text or "" for t in r.iter(W + "t")).strip():
                continue
            rpr = r.find(W + "rPr")
            rstyle = attr(None if rpr is None else rpr.find(W + "rStyle"), "val")
            sources = [rpr] + [s.find(W + "rPr") for s in st.chain(rstyle)] + r_src_style
            font = st.resolve(sources, W + "rFonts", st.font_of)
            size = st.resolve(sources, W + "sz", lambda e: attr(e, "val")) or "20"  # Word's default is 10 pt
            if font != FONT and n not in bad["font"]:
                bad["font"].append(n)
            if size != "24" and n not in bad["size"]:
                bad["size"].append(n)
    return bad


def core_props(z: zipfile.ZipFile) -> dict:
    out = {}
    if "docProps/core.xml" in z.namelist():
        for e in ET.fromstring(z.read("docProps/core.xml")):
            out[e.tag.rsplit("}", 1)[-1]] = (e.text or "").strip()
    return out


def app_props(z: zipfile.ZipFile) -> dict:
    out = {}
    if "docProps/app.xml" in z.namelist():
        for e in ET.fromstring(z.read("docProps/app.xml")):
            out[e.tag.rsplit("}", 1)[-1]] = (e.text or "").strip()
    return out


def check(path: str, author: Optional[str]) -> dict:
    with zipfile.ZipFile(path) as z:
        names = z.namelist()
        doc = ET.fromstring(z.read("word/document.xml"))
        st = Styles(z.read("word/styles.xml") if "word/styles.xml" in names else None,
                    z.read("word/theme/theme1.xml") if "word/theme/theme1.xml" in names else None)
        core, app = core_props(z), app_props(z)
    bad = check_paragraphs(doc, st)
    text = "\n".join("".join(t.text or "" for t in p.iter(W + "t")) for p, _ in paragraphs(doc))
    creator, last = core.get("creator", ""), core.get("lastModifiedBy", "")
    traces = {f"{src}.{k}": v for src, props in (("core", core), ("app", app))
              for k, v in props.items() if (TOOL_TRACE if k in TRACE_FIELDS else TOOL_NAME).search(v)}

    def paras(key: str) -> str:
        return "paragraphs " + ", ".join(map(str, bad[key][:10])) + (" ..." if len(bad[key]) > 10 else "")

    checks = [
        ("font", not bad["font"], paras("font") if bad["font"] else f"{FONT} throughout",
         f"Set the Normal style and docDefaults font to {FONT} (rebuild reference.docx, see references/export.md) and clear run-level fonts."),
        ("size", not bad["size"], paras("size") if bad["size"] else "12 pt throughout",
         "Set the Normal style size to 12 pt and clear run-level sizes; headings are 12 pt bold in APA."),
        ("line-spacing", not bad["line-spacing"], paras("line-spacing") if bad["line-spacing"] else "double throughout",
         "Set paragraph spacing to line=480 (double) in the Normal style; remove paragraph overrides."),
        ("alignment", not bad["alignment"], paras("alignment") if bad["alignment"] else "flush left",
         "Set body alignment to left; do not justify APA text. Only headings and the title may be centered."),
        ("references-hanging-indent", not bad["references-hanging-indent"],
         paras("references-hanging-indent") if bad["references-hanging-indent"] else "ok or no reference list",
         "Give every reference entry a 0.5 inch hanging indent (left 720, hanging 720); recipe in references/export.md."),
        ("author", bool(creator) and creator == last and (author is None or creator == author) and not TOOL_NAME.search(creator + last),
         f"creator={creator!r} lastModifiedBy={last!r}",
         f"Set core properties author and last-modified-by to {author or 'the document owner'}."),
        ("em-dash", "\u2014" not in text and not any("\u2014" in v for v in {**core, **app}.values()), "none" if "\u2014" not in text else "found in body",
         "Rewrite each sentence with an em dash using a comma, colon or period."),
        ("tool-traces", not traces, ", ".join(sorted(traces)) if traces else "none",
         "Clear the flagged description, keywords or subject fields and set Application to the real editor name. Topic words in the title are fine."),
    ]
    out = [{"name": n, "ok": ok, "detail": d, **({} if ok else {"fix": f})} for n, ok, d, f in checks]
    return {"file": path, "ok": all(c["ok"] for c in out), "checks": out,
            "fixes": [c["fix"] for c in out if not c["ok"]]}


def main(argv: list) -> int:
    author = None
    if "--author" in argv:
        i = argv.index("--author")
        if i + 1 >= len(argv):
            print("usage: apa_check.py <file.docx> [--author NAME]", file=sys.stderr)
            return 1
        author = argv[i + 1]
        argv = argv[:i] + argv[i + 2:]
    if len(argv) != 1:
        print("usage: apa_check.py <file.docx> [--author NAME]", file=sys.stderr)
        return 1
    try:
        result = check(argv[0], author)
    except (OSError, KeyError, zipfile.BadZipFile, ET.ParseError) as e:
        print(f"apa_check: cannot read {argv[0]}: {e}", file=sys.stderr)
        return 1
    print(json.dumps(result, indent=2))
    return 0 if result["ok"] else 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
