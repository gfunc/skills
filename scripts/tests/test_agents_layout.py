import sys
sys.dont_write_bytecode = True

import json
from pathlib import Path
import unittest


ROOT = Path(__file__).resolve().parents[2]

CLAUDE_PROFILES = ("poteto-agent.md", "comment-sicko.md", "frontend-designer.md")
HARNESS_OUTPUT_DIRS = ("kimi", "cursor", "pi")


class AgentsLayoutTests(unittest.TestCase):
    # Claude Code recursively discovers every .md under the plugin's agents/
    # directory, so any non-Claude profile placed there registers as an extra
    # Claude agent at runtime. Root agents/ keeps the Claude profiles only and
    # every other harness output stays under harness-agents/.
    def test_root_agents_holds_exactly_the_claude_profiles(self):
        agents = ROOT / "agents"
        entries = sorted(path.name for path in agents.iterdir())
        self.assertEqual(entries, sorted(CLAUDE_PROFILES),
                         "agents/ must contain only the Claude profile files, no subdirectories")
        for name in CLAUDE_PROFILES:
            self.assertTrue((agents / name).is_file())

    def test_non_claude_outputs_live_under_harness_agents(self):
        for harness in HARNESS_OUTPUT_DIRS:
            harness_dir = ROOT / "harness-agents" / harness
            self.assertTrue(harness_dir.is_dir(), f"harness-agents/{harness} is missing")
            entries = sorted(path.name for path in harness_dir.iterdir())
            self.assertEqual(entries, sorted(CLAUDE_PROFILES),
                             f"harness-agents/{harness} must hold exactly the generated profiles")
            for name in CLAUDE_PROFILES:
                text = (harness_dir / name).read_text(encoding="utf-8")
                self.assertTrue(text.startswith("---"), f"harness-agents/{harness}/{name} lacks frontmatter")

    def test_canonical_sources_sit_outside_agents_discovery(self):
        source = ROOT / "harness-agents" / "source"
        self.assertEqual(
            sorted(path.name for path in source.iterdir()),
            sorted(CLAUDE_PROFILES + ("harnesses.json",)),
        )

    def test_manifests_register_their_own_harness_outputs_only(self):
        kimi = json.loads((ROOT / "kimi.plugin.json").read_text(encoding="utf-8"))
        self.assertEqual(kimi.get("agents"), "./harness-agents/kimi/")
        cursor = json.loads((ROOT / ".cursor-plugin" / "plugin.json").read_text(encoding="utf-8"))
        self.assertEqual(cursor.get("agents"), "./harness-agents/cursor/")
        claude = json.loads((ROOT / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8"))
        self.assertNotIn("agents", claude,
                         "Claude discovers root agents/*.md recursively; a manifest agents field would double-register")


if __name__ == "__main__":
    unittest.main()
