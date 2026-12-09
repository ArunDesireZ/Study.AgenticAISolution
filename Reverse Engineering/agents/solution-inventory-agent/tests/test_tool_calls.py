from __future__ import annotations

import json
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import tool_calls


class InventoryToolTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        script = self.root / "RE-Analysis" / "python" / "generate_solution_project_specs.py"
        script.parent.mkdir(parents=True)
        script.touch()
        self.env = patch.dict(os.environ, {"AIENABLEDRE_ROOT": str(self.root)})
        self.env.start()

    def tearDown(self) -> None:
        self.env.stop()
        self.temp.cleanup()

    def test_validates_source_directory(self) -> None:
        with self.assertRaisesRegex(ValueError, "does not exist"):
            tool_calls.inventory_solution_projects(str(self.root / "missing"))

    def test_reports_generated_counts_and_project_parse_errors(self) -> None:
        source = self.root / "source"
        source.mkdir()
        output = self.root / "RE-Analysis" / "learning-docs" / "source_specs.json"
        output.parent.mkdir(parents=True)
        output.write_text(
            json.dumps([{
                "solution": "App",
                "projects": [
                    {"project": "Good", "project-specs": {}},
                    {"project": "Bad", "project-specs": {"error": "invalid project file"}},
                ],
            }]),
            encoding="utf-8",
        )
        completed = tool_calls.subprocess.CompletedProcess([], 0, "ok", "")
        with patch.object(tool_calls.subprocess, "run", return_value=completed):
            result = json.loads(tool_calls.inventory_solution_projects(str(source)))
        self.assertEqual(result["solutions"], 1)
        self.assertEqual(result["projects"], 2)
        self.assertEqual(result["project_parse_errors"][0]["project"], "Bad")


if __name__ == "__main__":
    unittest.main()
