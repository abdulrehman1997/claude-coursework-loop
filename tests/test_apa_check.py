import json
import os
import subprocess
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(__file__))
import docx_builder as db

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPT = os.path.join(ROOT, "plugins", "coursework-loop", "skills", "assignment-pipeline", "scripts", "apa_check.py")

BODY = [db.para("Groupthink shapes decisions in distributed teams.", style="BodyText"),
        db.para("Introduction", style="Heading1"),
        db.para("References", style="Heading1"),
        db.para("Janis, I. L. (1972). Victims of groupthink. Houghton Mifflin.", hanging=720)]


def run(path: str, *args: str):
    p = subprocess.run([sys.executable, "-I", SCRIPT, path, *args], capture_output=True, text=True)
    return p.returncode, (json.loads(p.stdout) if p.stdout.strip() else None), p.stderr


class ApaCheck(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.path = os.path.join(self.tmp.name, "a.docx")

    def check(self, paras=None, **kw):
        extra_args = kw.pop("args", ["--author", "Abdul Rehman"])
        db.build(self.path, BODY if paras is None else paras, **kw)
        code, out, err = run(self.path, *extra_args)
        self.assertIsNotNone(out, err)
        return code, {c["name"]: c for c in out["checks"]}, out

    def test_good_document_passes(self):
        code, checks, out = self.check()
        self.assertEqual(code, 0, out)
        self.assertTrue(out["ok"])
        self.assertEqual(out["fixes"], [])
        self.assertEqual(set(checks), {"font", "size", "line-spacing", "alignment", "references-hanging-indent",
                                       "author", "em-dash", "tool-traces"})

    def test_wrong_default_font_fails_with_fix(self):
        styles = db.STYLES_GOOD.replace("Times New Roman", "Calibri")
        code, checks, out = self.check(styles=styles)
        self.assertEqual(code, 2)
        self.assertFalse(checks["font"]["ok"])
        self.assertTrue(out["fixes"])

    def test_run_override_font_and_size_fail(self):
        paras = [db.para("Body.", font="Arial", size=22)]
        code, checks, _ = self.check(paras)
        self.assertEqual(code, 2)
        self.assertFalse(checks["font"]["ok"])
        self.assertFalse(checks["size"]["ok"])

    def test_theme_font_resolves(self):
        theme = ('<a:theme xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main"><a:themeElements>'
                 '<a:fontScheme name="x"><a:majorFont><a:latin typeface="Calibri Light"/></a:majorFont>'
                 '<a:minorFont><a:latin typeface="Times New Roman"/></a:minorFont></a:fontScheme>'
                 '</a:themeElements></a:theme>')
        styles = db.STYLES_GOOD.replace('w:ascii="Times New Roman" w:hAnsi="Times New Roman"',
                                        'w:asciiTheme="minorHAnsi" w:hAnsiTheme="minorHAnsi"')
        code, checks, _ = self.check(styles=styles, extra={"word/theme/theme1.xml": theme})
        self.assertTrue(checks["font"]["ok"], checks["font"])

    def test_no_size_anywhere_means_ten_point_default(self):
        styles = db.STYLES_GOOD.replace('<w:sz w:val="24"/>', "")
        code, checks, _ = self.check(styles=styles)
        self.assertFalse(checks["size"]["ok"])

    def test_single_spacing_fails(self):
        styles = db.STYLES_GOOD.replace('w:line="480"', 'w:line="240"')
        code, checks, _ = self.check(styles=styles)
        self.assertEqual(code, 2)
        self.assertFalse(checks["line-spacing"]["ok"])

    def test_paragraph_spacing_override_fails(self):
        code, checks, _ = self.check([db.para("Body.", line=360)])
        self.assertFalse(checks["line-spacing"]["ok"])

    def test_justified_fails_and_centered_heading_passes(self):
        code, checks, _ = self.check([db.para("Body.", jc="both")])
        self.assertFalse(checks["alignment"]["ok"])
        code, checks, _ = self.check()
        self.assertTrue(checks["alignment"]["ok"])

    def test_references_without_hanging_indent_fail(self):
        paras = BODY[:3] + [db.para("Janis, I. L. (1972). Victims of groupthink. Houghton Mifflin.")]
        code, checks, _ = self.check(paras)
        self.assertFalse(checks["references-hanging-indent"]["ok"])

    def test_no_references_section_is_not_a_failure(self):
        code, checks, _ = self.check([db.para("Body.")])
        self.assertTrue(checks["references-hanging-indent"]["ok"])

    def test_wrong_author_fails(self):
        code, checks, _ = self.check(core=db.core_xml(creator="python-docx", last="python-docx"))
        self.assertEqual(code, 2)
        self.assertFalse(checks["author"]["ok"])

    def test_last_modified_by_must_match(self):
        code, checks, _ = self.check(core=db.core_xml(last="Someone Else"))
        self.assertFalse(checks["author"]["ok"])

    def test_without_author_flag_only_tool_names_fail(self):
        code, checks, _ = self.check(args=[])
        self.assertTrue(checks["author"]["ok"])
        code, checks, _ = self.check(core=db.core_xml(creator="python-docx", last=""), args=[])
        self.assertFalse(checks["author"]["ok"])

    def test_em_dash_in_text_fails(self):
        code, checks, _ = self.check([db.para("Bad \u2014 dash.")])
        self.assertFalse(checks["em-dash"]["ok"])

    def test_tool_traces_in_core_and_app(self):
        code, checks, _ = self.check(core=db.core_xml(description="generated by python-docx"))
        self.assertFalse(checks["tool-traces"]["ok"])
        code, checks, _ = self.check(app=db.app_xml(application="LibreOffice/7.5"))
        self.assertFalse(checks["tool-traces"]["ok"])
        code, checks, _ = self.check(core=db.core_xml(keywords="pandoc"))
        self.assertFalse(checks["tool-traces"]["ok"])

    def test_ai_topic_title_passes(self):
        for title in ("Securing LLM Deployments with AI Guardrails", "Revenue Generated by Small Firms",
                      "Claude and the Anthropic Safety Case"):
            code, checks, _ = self.check(core=db.core_xml(title=title))
            self.assertTrue(checks["tool-traces"]["ok"], title)
            self.assertTrue(checks["author"]["ok"], title)

    def test_tool_name_in_title_or_description_fails(self):
        code, checks, _ = self.check(core=db.core_xml(title="report made with python-docx"))
        self.assertFalse(checks["tool-traces"]["ok"])
        code, checks, _ = self.check(core=db.core_xml(description="python-docx"))
        self.assertFalse(checks["tool-traces"]["ok"])
        code, checks, _ = self.check(core=db.core_xml(keywords="AI generated"))
        self.assertFalse(checks["tool-traces"]["ok"])

    def test_not_a_docx_exits_one(self):
        with open(self.path, "w") as f:
            f.write("nope")
        code, _, err = run(self.path)
        self.assertEqual(code, 1)


if __name__ == "__main__":
    unittest.main()
