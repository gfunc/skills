import sys
sys.dont_write_bytecode = True

import re
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
SKILLS = ROOT / "skills"
FLAG = re.compile(r"^disable-model-invocation:[ \t]*true[ \t]*$", re.M)
FRONT_DOORS = ("poteto-mode", "wayfinder", "to-spec")
CROSS_ROUTED = ("grill-with-docs", "statechart", "ketchup", "maintain-verification-skill", "create-verification-skill", "create-formal-verification-skill", "prototype", "design-modeling")


def frontmatter(name):
    return (SKILLS / name / "SKILL.md").read_text(encoding="utf-8").split("---", 2)[1]


def routed_workflows():
    text = (SKILLS / "poteto-mode" / "SKILL.md").read_text(encoding="utf-8")
    names = {path.parent.name for path in SKILLS.glob("*/SKILL.md")}
    named = set(re.findall(r"\*\*([a-z0-9-]+)\*\*", text)) | set(re.findall(r"`([a-z0-9-]+)`", text))
    return sorted((named & names) - {name for name in names if name.startswith("principle-")})


class InvocationClassCase(unittest.TestCase):
    def test_routed_workflows_are_model_invocable(self):
        for name in routed_workflows():
            self.assertFalse(
                FLAG.search(frontmatter(name)),
                f"{name} is routed by poteto-mode but a host that honors the flag refuses the call",
            )

    def test_cross_routed_workflows_are_model_invocable(self):
        for name in CROSS_ROUTED:
            self.assertFalse(
                FLAG.search(frontmatter(name)),
                f"{name} is routed by another workflow but a host that honors the flag refuses the call",
            )

    def test_front_doors_stay_user_only(self):
        for name in FRONT_DOORS:
            self.assertTrue(FLAG.search(frontmatter(name)), f"{name} is a human front door")

    def test_principle_leaves_stay_user_only(self):
        for path in sorted(SKILLS.glob("principle-*/SKILL.md")):
            self.assertTrue(
                FLAG.search(frontmatter(path.parent.name)),
                f"{path.parent.name} is shared reference reached by file pointer",
            )


if __name__ == "__main__":
    unittest.main()
