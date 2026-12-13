import glob
import os
import re
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
AGENTS = sorted(glob.glob(os.path.join(ROOT, "plugins", "coursework-loop", "agents", "*.md")))
EXPECT = {  # model, effort: mechanical low, research medium, review high
    "bulk-extractor": ("haiku", "low"),
    "doc-stylist": ("sonnet", "medium"),
    "fact-verifier": ("sonnet", "high"),
    "panel-persona": ("sonnet", "high"),
    "researcher": ("sonnet", "medium"),
    "rubric-grader": ("opus", "high"),
}


def frontmatter(path: str) -> dict:
    text = open(path, encoding="utf-8").read()
    block = re.match(r"---\n(.*?)\n---\n", text, re.S).group(1)
    return dict(re.findall(r"^(\w+):\s*(.*)$", block, re.M))


class Agents(unittest.TestCase):
    def test_every_agent_is_covered(self):
        self.assertEqual({os.path.basename(p)[:-3] for p in AGENTS}, set(EXPECT))

    def test_model_and_effort_are_pinned(self):
        for p in AGENTS:
            fm = frontmatter(p)
            name = os.path.basename(p)[:-3]
            self.assertEqual((fm.get("model"), fm.get("effort")), EXPECT[name], name)


if __name__ == "__main__":
    unittest.main()
