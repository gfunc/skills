import re
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
MODE = ROOT / "skills/poteto-mode"
PLAYBOOKS = MODE / "playbooks"
STACK = PLAYBOOKS / "autopilot-stack.md"


class AutopilotStackCase(unittest.TestCase):
    def test_entry_points_link_to_the_stack_rules(self):
        for path in (MODE / "SKILL.md", PLAYBOOKS / "multi-phase-plan.md", ROOT / "docs/guide/07-overnight.md"):
            with self.subTest(path=path.relative_to(ROOT)):
                links = {
                    (path.parent / target).resolve()
                    for line in path.read_text(encoding="utf-8").splitlines()
                    if "Autopilot-stack" in line
                    for target in re.findall(r"\]\(([^)#]+)(?:#[^)]*)?\)", line)
                }
                self.assertIn(STACK, links)

    def test_stack_uses_the_pr_handoff(self):
        opening = (PLAYBOOKS / "opening-a-pr.md").read_text(encoding="utf-8")
        self.assertRegex(opening, r"Autopilot-stack[^.]*`STACK-READY`")
        stack = STACK.read_text(encoding="utf-8")
        self.assertIn("`STACK-READY`", stack)
        for target in ("autopilot-full.md", "opening-a-pr.md", "shipping.md"):
            self.assertIn(f"]({target})", stack)

    def test_stack_overrides_dispatch_rebase_and_landing(self):
        stack = STACK.read_text(encoding="utf-8")
        for rule, step in (("Dispatch ready owners in parallel", 3), ("Only the root rebases or retargets", 2),
                           ("Verify the chain and hand it off", 5)):
            with self.subTest(rule=rule):
                self.assertRegex(stack, rf"{rule}[^\n]*Autopilot-full step {step}\b")
        self.assertIn("Never merge or arm auto-merge", stack)
        self.assertIn("green CI on every new head", stack)

    def test_example_has_concurrent_siblings_and_one_review_chain(self):
        guide = (ROOT / "docs/guide/07-overnight.md").read_text(encoding="utf-8")
        example = guide.split("[Autopilot-stack]", 1)[1].split("```", 1)[0]
        rows = re.findall(r"^\| ([A-D]) \| (.*?) \| (.*?) \| (.*?) \|$", example, re.M)
        self.assertEqual([pr for pr, *_ in rows], list("ABCD"))
        self.assertEqual([base for *_, base in rows], ["trunk", "A", "B", "C"])
        self.assertEqual([row[1:3] for row in rows[1:3]], [("A", "A"), ("A", "A")])
        self.assertEqual(rows[-1][1:3], ("B and C", "C with B"))
