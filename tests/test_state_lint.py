import json
import os
import subprocess
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPT = os.path.join(ROOT, "plugins", "coursework-loop", "skills", "session-handoff", "scripts", "state_lint.py")
TEMPLATE = os.path.join(ROOT, "plugins", "coursework-loop", "skills", "session-handoff", "TEMPLATE.md")

HEADINGS = ["Goal", "What WORKED (with evidence)", "What did NOT work (and exactly why)", "Not tried yet",
            "File states", "Decisions made", "Blockers & open questions", "Exact next step"]


def run(path: str):
    p = subprocess.run([sys.executable, "-I", SCRIPT, path], capture_output=True, text=True)
    return p.returncode, (json.loads(p.stdout) if p.stdout.strip() else None), p.stderr


def doc(headings=HEADINGS, filler=0) -> str:
    body = "# SESSION-STATE: demo\n\n"
    for h in headings:
        body += f"## {h}\nNone\n\n"
    return body + "x\n" * filler


class StateLint(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.path = os.path.join(self.tmp.name, "SESSION-STATE.md")

    def lint(self, text: str):
        with open(self.path, "w") as f:
            f.write(text)
        return run(self.path)

    def test_valid_file_passes(self):
        code, out, _ = self.lint(doc())
        self.assertEqual(code, 0)
        self.assertTrue(out["ok"])
        self.assertEqual(out["problems"], [])

    def test_exactly_100_lines_passes_and_101_fails(self):
        base = doc().count("\n")
        code, out, _ = self.lint(doc(filler=100 - base))
        self.assertEqual((code, out["lines"]), (0, 100))
        code, out, _ = self.lint(doc(filler=101 - base))
        self.assertEqual((code, out["lines"]), (2, 101))
        self.assertTrue(any("100" in p for p in out["problems"]))

    def test_missing_heading_is_named(self):
        code, out, _ = self.lint(doc([h for h in HEADINGS if h != "Not tried yet"]))
        self.assertEqual(code, 2)
        self.assertEqual(out["missing"], ["Not tried yet"])

    def test_heading_match_is_case_insensitive_prefix_and_any_level(self):
        text = "# t\n" + "".join(f"### {h.lower()} extra\n" for h in HEADINGS)
        code, out, _ = self.lint(text)
        self.assertEqual(code, 0, out)

    def test_template_itself_passes(self):
        code, out, _ = run(TEMPLATE)
        self.assertEqual(code, 0, out)

    def test_missing_file_exits_one(self):
        code, _, err = run(os.path.join(self.tmp.name, "nope.md"))
        self.assertEqual(code, 1)


if __name__ == "__main__":
    unittest.main()
