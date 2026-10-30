import json
from pathlib import Path
import subprocess
import sys
import unittest

ROOT = Path(__file__).resolve().parent


def run_scoper(brief: str, output_format: str = "markdown", *, text: str | None = None):
    return subprocess.run(
        [sys.executable, "-m", "scoper", brief, "--format", output_format],
        cwd=ROOT, input=text, text=True, capture_output=True, timeout=10,
    )


class ScoperVerification(unittest.TestCase):
    def plan(self, filename: str) -> dict:
        result = run_scoper(f"fixtures/{filename}.txt", "json")
        self.assertEqual(result.returncode, 0, result.stderr)
        return json.loads(result.stdout)

    def test_vague_brief_flags_unknowns_instead_of_inventing_a_baseline(self):
        plan = self.plan("vague")
        self.assertEqual(plan["status"], "Needs discovery")
        self.assertIsNone(plan["brief"]["baseline"])
        self.assertEqual(plan["acceptance"][0]["basis"], "Open decision")
        self.assertEqual([milestone["week"] for milestone in plan["milestones"]], [1, 2, 3, 4])

    def test_boundaries_and_customer_metric_are_preserved(self):
        plan = self.plan("warehouse")
        self.assertEqual(plan["status"], "Ready for review")
        self.assertEqual(plan["model_placement"], "Local model")
        self.assertIn("12 minutes", plan["brief"]["baseline"])
        self.assertIn("8 minutes", plan["acceptance"][0]["threshold"])
        kinds = {constraint["kind"] for constraint in plan["brief"]["constraints"]}
        self.assertIn("No public internet egress", kinds)
        self.assertIn("On-premises processing", kinds)
        self.assertIn("Raw data remains in the customer boundary", kinds)
        markdown = run_scoper("fixtures/warehouse.txt").stdout
        self.assertIn('    Model["Local model"]\n  end', markdown)
        self.assertIn("## Threat model", markdown)
        self.assertIn("## Acceptance criteria", markdown)

    def test_conflicting_requirements_hold_the_connection(self):
        plan = self.plan("conflict")
        self.assertEqual(plan["status"], "Blocked on deployment conflict")
        self.assertEqual(plan["model_placement"], "Model connection on hold")
        self.assertIn("required before connecting a model", plan["milestones"][1]["dependency"])
        markdown = run_scoper("fixtures/conflict.txt").stdout
        self.assertIn("Model disconnected pending approval", markdown)
        self.assertNotIn("App --> Model", markdown)

    def test_optional_public_model_keeps_offline_plan_available(self):
        warehouse = (ROOT / "fixtures" / "warehouse.txt").read_text()
        text = warehouse + "\nPublic model API approved for sanitized input\n"
        result = run_scoper("-", "json", text=text)
        self.assertEqual(result.returncode, 0, result.stderr)
        plan = json.loads(result.stdout)
        self.assertEqual(plan["status"], "Ready for review")
        self.assertEqual(plan["model_placement"], "Local model")
        self.assertIn(
            "Public model API approved for sanitized input",
            {constraint["kind"] for constraint in plan["brief"]["constraints"]},
        )

    def test_empty_input_fails_without_a_partial_plan(self):
        result = run_scoper("-", text="  \n")
        self.assertEqual(result.returncode, 2)
        self.assertEqual(result.stdout, "")
        self.assertIn("brief is empty", result.stderr)


if __name__ == "__main__":
    unittest.main()
