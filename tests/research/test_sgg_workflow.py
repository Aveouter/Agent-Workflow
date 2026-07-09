from __future__ import annotations

import json
import subprocess
import sys
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
SCRIPT = ROOT / "tools" / "research" / "sgg_workflow.py"


class SggWorkflowTest(unittest.TestCase):
    def run_workflow(self, *args: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [sys.executable, str(SCRIPT), *args],
            cwd=ROOT,
            text=True,
            capture_output=True,
            check=False,
        )

    def test_status_reports_current_decision_block(self) -> None:
        result = self.run_workflow("status", "--json")
        self.assertEqual(result.returncode, 0)
        payload = json.loads(result.stdout)
        self.assertEqual(
            payload["current_stage"],
            "implement_predicate_aware_verifier_diagnostic_slice",
        )
        self.assertEqual(payload["next_agent"], "coding_agent")
        self.assertFalse(payload["blocked"])
        self.assertIn("Current Decision Block", payload["reason"])
        self.assertEqual(
            payload["gates"]["implementation"]["status"],
            "approved_narrow_diagnostic_slice",
        )

    def test_check_returns_zero_when_not_blocked(self) -> None:
        result = self.run_workflow("check", "--json")
        self.assertEqual(result.returncode, 0)
        payload = json.loads(result.stdout)
        self.assertFalse(payload["blocked"])

    def test_record_gate_updates_state_json(self) -> None:
        state_path = ROOT / "research" / "workflow_state.json"
        original = state_path.read_text(encoding="utf-8")
        try:
            result = self.run_workflow(
                "record-gate",
                "hypothesis",
                "blocked",
                "--by",
                "research_lead",
                "--notes",
                "unit test blocker",
            )
            self.assertIn(result.returncode, {0, 2})
            state = json.loads(state_path.read_text(encoding="utf-8"))
            self.assertEqual(state["gates"]["hypothesis"]["status"], "blocked")
            self.assertIsNone(state["gates"]["hypothesis"]["approved_by"])
            self.assertEqual(state["gates"]["hypothesis"]["notes"], "unit test blocker")
            self.assertEqual(state["history"][-1]["gate"], "hypothesis")
        finally:
            state_path.write_text(original, encoding="utf-8")


if __name__ == "__main__":
    unittest.main()
