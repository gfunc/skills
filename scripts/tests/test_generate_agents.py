import sys
sys.dont_write_bytecode = True

import json
import os
from pathlib import Path
import subprocess
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[2]
SCRIPTS = ROOT / "scripts"
sys.path.insert(0, str(SCRIPTS))
from release_lib import MANIFEST_PATHS


# Fixture agent sources use the canonical shape the generator consumes: YAML
# frontmatter with name and description, then a body whose placeholders the
# generator resolves per harness.
SOURCE_FILES = {
    "alpha.md": (
        "---\n"
        "name: alpha\n"
        "description: Alpha delegate.\n"
        "---\n"
        "# Alpha\n"
        "\n"
        "{plugin_sections}\n"
        "\n"
        "Alpha body refers to {self_path} for its own location.\n"
        "\n"
        "{run_mode}\n"
        "\n"
        "Closing paragraph.\n"
    ),
    "beta.md": (
        "---\n"
        "name: beta\n"
        "description: Beta reviewer.\n"
        "---\n"
        "# Beta\n"
        "\n"
        "{plugin_sections}\n"
        "\n"
        "Beta body.\n"
    ),
}

# Fixture host config mirrors the production harness-agents/source/harnesses.json
# schema: one entry per harness with output path, extension, the
# plugin-sections flag, and per-agent frontmatter and run-mode wording.
HARNESSES = {
    "harnesses": {
        "kimi": {
            "output_dir": "harness-agents/kimi",
            "extension": "md",
            "plugin_sections": True,
            "agents": {
                "alpha": {"frontmatter": {"subagents": "x, y"}, "run_mode": "**Run mode.** Kimi run text."},
                "beta": {"frontmatter": {"disallowedTools": "Agent"}, "run_mode": ""},
            },
        },
        "claude": {
            "output_dir": "agents",
            "extension": "md",
            "plugin_sections": False,
            "agents": {
                "alpha": {"frontmatter": {"background": True}, "run_mode": "**Run mode.** Claude run text."},
                "beta": {"frontmatter": {}, "run_mode": ""},
            },
        },
        "codex": {
            "output_dir": "codex-agents",
            "extension": "toml",
            "plugin_sections": False,
            "agents": {
                "alpha": {"frontmatter": {}, "run_mode": "", "model": "m-a", "effort": "medium"},
                "beta": {"frontmatter": {}, "run_mode": "", "model": "m-b", "effort": "high"},
            },
        },
    }
}

EXPECTED_OUTPUTS = (
    "harness-agents/kimi/alpha.md",
    "harness-agents/kimi/beta.md",
    "agents/alpha.md",
    "agents/beta.md",
    "codex-agents/alpha.toml",
    "codex-agents/beta.toml",
)


class AgentFixtureCase(unittest.TestCase):
    def setUp(self):
        scratch = ROOT / ".scratch" / "release-pipeline" / "tests"
        scratch.mkdir(parents=True, exist_ok=True)
        self.temporary = tempfile.TemporaryDirectory(dir=scratch)
        self.addCleanup(self.temporary.cleanup)
        self.root = Path(self.temporary.name)
        self.env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1", GIT_CONFIG_NOSYSTEM="1")
        for name in ("GH_TOKEN", "GITHUB_TOKEN"):
            self.env.pop(name, None)
        self.manifests()
        skill = self.root / "skills" / "fixture" / "SKILL.md"
        skill.parent.mkdir(parents=True)
        skill.write_text('---\nname: fixture\ndescription: "A fixture"\n---\n# Fixture\n')
        (self.root / "README.md").write_text("# Root\n")
        self.git("init", "-b", "main")
        self.git("config", "user.name", "Release fixture")
        self.git("config", "user.email", "release-fixture@example.invalid")
        self.git("add", ".")
        self.git("commit", "-qm", "fixture")

    def manifests(self, version="0.2.0"):
        for index, name in enumerate(MANIFEST_PATHS):
            path = self.root / name
            path.parent.mkdir(parents=True, exist_ok=True)
            content = {"name": "fixture", "version": version, "description": "Fixture", "license": "MIT"}
            path.write_text(json.dumps(content, indent=index + 1) + "\n", encoding="utf-8")

    def manifest(self, name, **extra):
        path = self.root / name
        data = json.loads(path.read_text())
        data.update(extra)
        path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
        self.git("add", name)

    def git(self, *args):
        result = subprocess.run(["git", "-C", str(self.root), *args], env=self.env,
                                capture_output=True, text=True)
        if result.returncode:
            self.fail(f"fixture git failed: {result.stderr}")
        return result.stdout.strip()

    def cli(self, name, *args):
        return subprocess.run([sys.executable, str(SCRIPTS / name), "--root", str(self.root), *args],
                              env=self.env, capture_output=True, text=True)

    def write_sources(self):
        source = self.root / "harness-agents" / "source"
        source.mkdir(parents=True)
        for name, text in SOURCE_FILES.items():
            (source / name).write_text(text, encoding="utf-8")
        (source / "harnesses.json").write_text(json.dumps(HARNESSES, indent=2) + "\n", encoding="utf-8")
        self.git("add", "harness-agents/source")

    def generator_script(self):
        source = SCRIPTS / "generate-agents"
        if not source.is_file():
            self.fail("scripts/generate-agents does not exist yet")
        destination = self.root / "scripts"
        destination.mkdir(exist_ok=True)
        target = destination / "generate-agents"
        target.write_text(source.read_text(), encoding="utf-8")
        target.chmod(0o755)

    def generator(self, *args):
        return subprocess.run([sys.executable, str(self.root / "scripts" / "generate-agents"),
                               "--root", str(self.root), *args],
                              env=self.env, capture_output=True, text=True)


class SessionStartTests(AgentFixtureCase):
    def test_valid_session_start_passes(self):
        self.manifest("kimi.plugin.json", sessionStart={"skill": "fixture"})
        result = self.cli("validate-pack")
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_missing_empty_nonstring_and_unresolvable_skill_fail(self):
        for session_start in ({"skill": "absent"}, {"skill": ""}, {"skill": 5}, "fixture", {}):
            with self.subTest(sessionStart=session_start):
                self.manifests()
                self.manifest("kimi.plugin.json", sessionStart=session_start)
                result = self.cli("validate-pack")
                self.assertNotEqual(result.returncode, 0)
                self.assertIn("sessionStart", result.stderr)


class ManifestAgentsTests(AgentFixtureCase):
    def setUp(self):
        super().setUp()
        (self.root / "agents" / "claude").mkdir(parents=True)
        (self.root / "agents" / "claude" / "alpha.md").write_text(
            "---\nname: alpha\n---\n# Alpha\n", encoding="utf-8")
        self.git("add", "agents/claude")

    def test_list_of_existing_local_paths_passes(self):
        self.manifest("kimi.plugin.json", agents="./agents/claude")
        self.manifest(".claude-plugin/plugin.json", agents=["./agents/claude/alpha.md"])
        result = self.cli("validate-pack")
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_missing_escaping_empty_and_blank_entries_fail(self):
        for agents in (["./agents/claude/missing.md"], ["../outside.md"], [], [""], [7],
                       "./agents/claude/missing/", 5):
            with self.subTest(agents=agents):
                self.manifests()
                self.manifest(".claude-plugin/plugin.json", agents=agents)
                result = self.cli("validate-pack")
                self.assertNotEqual(result.returncode, 0)


class GeneratorTests(AgentFixtureCase):
    def setUp(self):
        super().setUp()
        self.write_sources()
        self.generator_script()

    def test_write_then_check_passes_and_is_deterministic(self):
        result = self.generator()
        self.assertEqual(result.returncode, 0, result.stderr)
        outputs = {name: (self.root / name).read_bytes() for name in EXPECTED_OUTPUTS}
        for name, raw in outputs.items():
            self.assertTrue(raw, name)
        self.assertEqual(self.generator().returncode, 0)
        for name, raw in outputs.items():
            self.assertEqual((self.root / name).read_bytes(), raw, name)
        self.assertEqual(self.generator("--check").returncode, 0, result.stderr)

    def test_check_names_modified_deleted_and_unexpected_files(self):
        self.generator()
        alpha = self.root / "harness-agents/kimi/alpha.md"
        alpha.write_text(alpha.read_text() + "drift\n", encoding="utf-8")
        result = self.generator("--check")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("harness-agents/kimi/alpha.md", result.stderr)
        self.assertIn("stale", result.stderr)
        self.assertEqual(self.generator().returncode, 0)

        beta = self.root / "agents/beta.md"
        beta.unlink()
        result = self.generator("--check")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("agents/beta.md", result.stderr)
        self.assertIn("missing", result.stderr)

        stale = self.root / "harness-agents/kimi/extra.md"
        stale.write_text("unexpected\n", encoding="utf-8")
        result = self.generator("--check")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("harness-agents/kimi/extra.md", result.stderr)
        self.assertIn("unexpected", result.stderr)

        keeper = self.root / "harness-agents/kimi/keep.txt"
        keeper.write_text("not a generated file\n", encoding="utf-8")
        notes = self.root / "harness-agents/source/notes.txt"
        notes.write_text("source file\n", encoding="utf-8")
        self.assertEqual(self.generator().returncode, 0)
        self.assertTrue(keeper.exists(), "write mode must keep non-generated files")
        self.assertTrue(notes.exists(), "write mode must keep source files")
        self.assertEqual(self.generator("--check").returncode, 0)

    def test_toml_outputs_carry_model_effort_and_canonical_body(self):
        self.generator()
        alpha = (self.root / "codex-agents/alpha.toml").read_text()
        self.assertIn('name = "alpha"', alpha)
        self.assertIn('model = "m-a"', alpha)
        self.assertIn('model_reasoning_effort = "medium"', alpha)
        self.assertIn('developer_instructions = """', alpha)
        self.assertIn("# Alpha", alpha)
        self.assertIn("<plugin-root>/codex-agents/alpha.toml", alpha)
        self.assertNotIn("{plugin_sections}", alpha)
        self.assertNotIn("{run_mode}", alpha)
        self.assertNotIn("{self_path}", alpha)
        beta = (self.root / "codex-agents/beta.toml").read_text()
        self.assertIn('model = "m-b"', beta)
        self.assertIn('model_reasoning_effort = "high"', beta)

    def test_toml_outputs_escape_quotes_and_backslashes(self):
        import tomllib
        source = self.root / "harness-agents/source/beta.md"
        source.write_text(source.read_text().replace(
            "Beta body.\n", 'Beta says "hi" and ends with "\\\n'), encoding="utf-8")
        self.generator()
        data = tomllib.loads((self.root / "codex-agents/beta.toml").read_text())
        self.assertIn('Beta says "hi" and ends with "\\', data["developer_instructions"])

    def test_markdown_outputs_resolve_placeholders_per_harness(self):
        self.generator()
        kimi = (self.root / "harness-agents/kimi/alpha.md").read_text()
        self.assertIn("${plugin_sections}", kimi)
        self.assertIn("subagents: x, y", kimi)
        self.assertIn("<plugin-root>/harness-agents/kimi/alpha.md", kimi)
        self.assertIn("**Run mode.** Kimi run text.", kimi)
        self.assertNotRegex(kimi, r"(?m)^\{plugin_sections\}$")
        claude = (self.root / "agents/alpha.md").read_text()
        self.assertNotIn("plugin_sections", claude)
        self.assertIn("background: true", claude)
        self.assertIn("**Run mode.** Claude run text.", claude)
        beta = (self.root / "harness-agents/kimi/beta.md").read_text()
        self.assertIn("disallowedTools: Agent", beta)
        self.assertNotIn("**Run mode.**", beta)

    def test_check_without_writes_leaves_tree_unchanged(self):
        self.generator()
        before = {name: (self.root / name).read_bytes() for name in EXPECTED_OUTPUTS}
        self.generator("--check")
        for name, raw in before.items():
            self.assertEqual((self.root / name).read_bytes(), raw, name)


class ValidatePackIntegrationTests(AgentFixtureCase):
    def test_validate_pack_fails_when_generated_files_drift(self):
        self.write_sources()
        self.generator_script()
        self.generator()
        alpha = self.root / "harness-agents/kimi/alpha.md"
        alpha.write_text(alpha.read_text() + "drift\n", encoding="utf-8")
        self.git("add", "agents", "harness-agents")
        result = self.cli("validate-pack")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("generate-agents", result.stderr)
        self.assertIn("harness-agents/kimi/alpha.md", result.stderr)

    def test_kimi_manifest_must_register_every_source_profile(self):
        self.write_sources()
        (self.root / "harness-agents" / "kimi").mkdir(parents=True)
        (self.root / "harness-agents" / "kimi" / "alpha.md").write_text(
            "---\nname: alpha\ndescription: Alpha delegate.\n---\n# Alpha\n", encoding="utf-8")
        self.manifest("kimi.plugin.json", agents="./harness-agents/kimi/")
        self.git("add", "harness-agents")
        result = self.cli("validate-pack")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("beta", result.stderr)
        self.generator_script()
        self.assertEqual(self.generator().returncode, 0)
        self.assertEqual(self.cli("validate-pack").returncode, 0)

    def test_fixture_without_sources_or_generator_skips_the_checks(self):
        result = self.cli("validate-pack")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertNotIn("generate-agents", result.stdout)


if __name__ == "__main__":
    unittest.main()
