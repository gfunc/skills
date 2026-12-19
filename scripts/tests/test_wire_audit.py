import sys
sys.dont_write_bytecode = True

import json
import subprocess
import tempfile
from pathlib import Path
import unittest


ROOT = Path(__file__).resolve().parents[2]
METADATA = {"type": "metadata", "protocol_version": "1.5", "created_at": 1}


def tool(agent_id, call_id, name, args, time):
    return {
        "type": "context.append_loop_event",
        "agentId": agent_id,
        "event": {
            "type": "tool.call",
            "turnId": "0",
            "toolCallId": call_id,
            "name": name,
            "args": args,
        },
        "time": time,
    }


def spawn(agent_id, child_id, background, time):
    return {
        "type": "subagent.spawned",
        "subagentId": child_id,
        "callerAgentId": agent_id,
        "runInBackground": background,
        "time": time,
    }


class WireAuditTests(unittest.TestCase):
    def run_session(self, main_events, child_events, fail_on):
        with tempfile.TemporaryDirectory() as tmp:
            session = Path(tmp)
            for agent_id, events in (("main", main_events), ("agent-1", child_events)):
                wire = session / "agents" / agent_id / "wire.jsonl"
                wire.parent.mkdir(parents=True)
                wire.write_text(
                    "\n".join(json.dumps(event) for event in [METADATA, *events]) + "\n",
                    encoding="utf-8",
                )
            return subprocess.run(
                [
                    sys.executable,
                    str(ROOT / "scripts" / "wire-audit"),
                    "--session",
                    str(session),
                    "--fail-on",
                    fail_on,
                ],
                cwd=ROOT,
                capture_output=True,
                text=True,
            )

    def run_wire(self, events, fail_on):
        with tempfile.TemporaryDirectory() as tmp:
            wire = Path(tmp) / "wire.jsonl"
            wire.write_text(
                "\n".join(json.dumps(event) for event in [METADATA, *events]) + "\n",
                encoding="utf-8",
            )
            return subprocess.run(
                [
                    sys.executable,
                    str(ROOT / "scripts" / "wire-audit"),
                    str(wire),
                    "--fail-on",
                    fail_on,
                ],
                cwd=ROOT,
                capture_output=True,
                text=True,
            )

    def test_nested_background_is_allowed_without_an_active_goal(self):
        result = self.run_session(
            [tool("main", "read", "Read", {"path": "/repo/README.md"}, 100)],
            [spawn("agent-1", "agent-2", True, 200)],
            "nested-background",
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_nested_background_under_main_goal_is_a_finding(self):
        result = self.run_session(
            [
                {"type": "goal.create", "agentId": "main", "goalId": "goal-1", "time": 100},
                {"type": "goal.update", "agentId": "main", "status": "complete", "time": 300},
            ],
            [spawn("agent-1", "agent-2", True, 200)],
            "nested-background",
        )
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)

    def test_nested_parent_task_checks_are_polling(self):
        result = self.run_session(
            [tool("main", "read", "Read", {"path": "/repo/README.md"}, 100)],
            [
                spawn("agent-1", "agent-2", True, 200),
                tool("agent-1", "list-1", "TaskList", {}, 210),
                tool("agent-1", "list-2", "TaskList", {}, 220),
            ],
            "poll",
        )
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)

    def test_single_wire_nested_background_requires_a_session(self):
        result = self.run_wire(
            [spawn("agent-1", "agent-2", True, 200)],
            "nested-background",
        )
        self.assertEqual(result.returncode, 2, result.stdout + result.stderr)
        self.assertIn("requires --session", result.stderr)

    def test_self_test(self):
        result = subprocess.run(
            [sys.executable, str(ROOT / "scripts" / "wire-audit"), "--self-test"],
            cwd=ROOT,
            capture_output=True,
            text=True,
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("self-test: OK", result.stdout)


if __name__ == "__main__":
    unittest.main()
