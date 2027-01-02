import re
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
MODE = ROOT / "skills/poteto-mode"
PLAYBOOKS = MODE / "playbooks"
STACK = PLAYBOOKS / "autopilot-stack.md"


class AutopilotStackCase(unittest.TestCase):
    def test_entry_points_link_to_the_stack_rules(self):
        for path in (MODE / "SKILL.md", ROOT / "docs/guide/07-overnight.md"):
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

    def test_only_the_pr_owner_updates_the_branch(self):
        stack = STACK.read_text(encoding="utf-8")
        babysit = (PLAYBOOKS / "babysit.md").read_text(encoding="utf-8")
        self.assertRegex(stack, r"PR owner [^.]*rebases and retargets")
        self.assertNotIn("the root owns the stack", babysit)
        self.assertIn("Never rebase, retarget, or force-push", babysit)
        self.assertIn("Never merge or arm auto-merge", stack)
        self.assertIn("green CI on every new head", stack)

    def test_siblings_share_a_base_unless_the_operator_requests_a_chain(self):
        guide = (ROOT / "docs/guide/07-overnight.md").read_text(encoding="utf-8")
        table = re.search(r"^\| PR \| Build prerequisites \|.*\n(?:\|.*\n)+", guide, re.M)
        self.assertIsNotNone(table)
        rows = [tuple(cell.strip() for cell in line.strip("|").split("|"))
                for line in table[0].splitlines()[2:]]
        self.assertEqual(rows, [
            ("A", "None", "trunk", "trunk"),
            ("B", "A", "A", "A"),
            ("C", "A", "A", "B"),
            ("D", "B and C", "trunk", "C"),
        ])
        stack = STACK.read_text(encoding="utf-8")
        self.assertIn("target A with both PRs", stack)
        self.assertIn("only when the operator explicitly requests it", stack)
        self.assertIn("hold D's PR until that target contains both", stack)

    def test_plan_survives_a_change_of_playbook_or_goal(self):
        plan = (PLAYBOOKS / "multi-phase-plan.md").read_text(encoding="utf-8")
        mode = (MODE / "SKILL.md").read_text(encoding="utf-8")
        for phrase in ("landing order", "dependency graph", "One PR is one change with its own evidence",
                       "the one change it builds"):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, plan)
        for phrase in ("group them into units", "PR grouping", "integration PR per repository"):
            self.assertNotIn(phrase, plan)
        self.assertRegex(mode, r"switching playbooks[^.]*replacing a goal[^.]*resuming[^.]*approved plan")
        self.assertIn("](playbooks/multi-phase-plan.md)", mode)

    def test_glossary_matches_the_pr_model(self):
        glossary = (ROOT / "GLOSSARY.md").read_text(encoding="utf-8")
        for removed in ("**Unit**:", "**Ledger**:", "**Standing orders**:", "**File lane**:", "**Lane**:", "final-gate", "`run.md`"):
            with self.subTest(removed=removed):
                self.assertNotIn(removed, glossary)

    def test_swarm_uses_the_shared_limit(self):
        mode = (MODE / "SKILL.md").read_text(encoding="utf-8")
        swarm = (ROOT / "skills/swarm/SKILL.md").read_text(encoding="utf-8")
        self.assertIn("owners, nested workers, and verifiers", mode)
        self.assertIn("](../poteto-mode/SKILL.md#concurrency-limits)", swarm)
        self.assertNotIn("Spawn all N workers in one message", swarm)

    def test_kimi_parallel_guide_keeps_ordinary_work_interactive(self):
        guide = (ROOT / "docs/guide/07-overnight.md").read_text(encoding="utf-8")
        section = guide.split("## Run many projects in parallel", 1)[1].split("\n## ", 1)[0]
        self.assertIn("stay in an ordinary interactive session", section)
        self.assertIn("run independent workers in the background", section)
        self.assertIn("When you explicitly start a goal", section)
        self.assertIn("run workers at every level in the foreground", section)
        self.assertNotIn("start a `/goal` on the coordinator", section)
        self.assertNotIn("Run those workers in the foreground", section)
        recipe = (ROOT / "skills/poteto-help/references/recipes.md").read_text(encoding="utf-8")
        for example in (guide, recipe):
            self.assertNotIn("/goal on Kimi", example)
            self.assertIn("completion notifications on Kimi", example)

    def test_profiles_have_no_deleted_plan_checker_references(self):
        for profile in sorted((ROOT / "references/harnesses").glob("*.md")):
            text = profile.read_text(encoding="utf-8")
            with self.subTest(profile=profile.name):
                self.assertNotIn("to the plan checker", text)
                self.assertNotIn("ten-lane", text)

    def test_babysit_and_shipping_state_their_cross_file_rules(self):
        mode = (MODE / "SKILL.md").read_text(encoding="utf-8")
        babysit = (PLAYBOOKS / "babysit.md").read_text(encoding="utf-8")
        shipping = (PLAYBOOKS / "shipping.md").read_text(encoding="utf-8")
        self.assertIn("opening mode bullet", mode)
        self.assertIn("Map the request to the mode", babysit)
        self.assertIn("`glab mr merge", shipping)

    def test_feature_requires_a_behavioral_failure_before_implementation(self):
        feature = (PLAYBOOKS / "feature.md").read_text(encoding="utf-8")
        self.assertRegex(feature, r"Before (?:any )?production edits[^.]*fail[^.]*intended reason")
        self.assertIn("rerun the same test", feature.lower())
        self.assertRegex(feature, r"(?i)mutations?[^.]*negative controls?")
