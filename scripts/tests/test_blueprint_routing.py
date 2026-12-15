import sys
sys.dont_write_bytecode = True

from pathlib import Path
import unittest


ROOT = Path(__file__).resolve().parents[2]


def read(relative):
    return (ROOT / relative).read_text(encoding="utf-8")


class BlueprintRoutingTests(unittest.TestCase):
    def test_blueprint_packet_requires_design_tech_solution_and_plan(self):
        text = read("skills/poteto-mode/playbooks/blueprint.md")
        self.assertIn("### Blueprint", text)
        self.assertIn("design.md", text)
        self.assertIn("tech-solution.md", text)
        self.assertIn("multi-phase-plan", text)
        self.assertIn("review packet", text)
        self.assertIn("before approval", text)
        self.assertIn("autopilot-stack", text)

    def test_to_spec_stops_and_hands_off_to_poteto_mode(self):
        text = read("skills/to-spec/SKILL.md")
        self.assertIn("/poteto-mode", text)
        self.assertIn("Blueprint", text)
        self.assertNotIn("The chain then continues without further user calls", text)

    def test_poteto_mode_lists_blueprint_and_automatic_route(self):
        text = read("skills/poteto-mode/SKILL.md")
        self.assertIn("playbooks/blueprint.md", text)
        self.assertIn("blueprint this spec", text)
        self.assertIn("confirmed spec that is multi-phase", text)

    def test_figure_it_out_and_architect_automatic_gates(self):
        figure = read("skills/figure-it-out/SKILL.md")
        self.assertIn("architecture gate before splitting implementation units", figure)
        self.assertIn("record the skip reason", figure)
        self.assertIn("run in parallel", figure)
        architect = read("skills/architect/SKILL.md")
        self.assertIn("invoke the **arena** skill automatically", architect)
        self.assertIn("Record why `arena` ran or was skipped", architect)

    def test_plan_records_contracts_and_links_docs(self):
        text = read("skills/poteto-mode/playbooks/multi-phase-plan.md")
        self.assertIn("design doc and technical solution doc", text)
        self.assertIn("architect` or `arena` skip reasons", text)


if __name__ == "__main__":
    unittest.main()
