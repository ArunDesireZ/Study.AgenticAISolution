from __future__ import annotations

import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import tool_calls


class CallGraphToolTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        project = self.root / "CallGraphAnalyzer" / "CallGraphAnalyzer.csproj"
        project.parent.mkdir()
        project.touch()
        self.solution = self.root / "sample.sln"
        self.solution.touch()
        self.env = patch.dict(os.environ, {"AIENABLEDRE_ROOT": str(self.root)})
        self.env.start()

    def tearDown(self) -> None:
        self.env.stop()
        self.temp.cleanup()

    def test_rejects_invalid_input_file_type(self) -> None:
        text_file = self.root / "sample.txt"
        text_file.touch()
        with patch.object(tool_calls.shutil, "which", return_value="/usr/bin/dotnet"):
            with self.assertRaisesRegex(ValueError, r"\.sln or \.csproj"):
                tool_calls.analyze_solution_call_graph(str(text_file))

    def test_reports_missing_dotnet_sdk(self) -> None:
        with patch.object(tool_calls.shutil, "which", return_value=None):
            with self.assertRaisesRegex(tool_calls.ToolExecutionError, "dotnet"):
                tool_calls.analyze_solution_call_graph(str(self.solution))

    def test_runs_analyzer_and_reports_summary(self) -> None:
        output = self.root / "result.json"
        completed = tool_calls.subprocess.CompletedProcess([], 0, "Done", "")
        with patch.object(tool_calls.shutil, "which", return_value="/usr/bin/dotnet"):
            def run_and_write(*args, **kwargs):
                Path(args[0][-1]).write_text(
                    '{"summary":{"projects":1,"methods":3,"internal_edges":2,"external_calls":1}}',
                    encoding="utf-8",
                )
                return completed

            with patch.object(tool_calls.subprocess, "run", side_effect=run_and_write):
                import json
                result = json.loads(
                    tool_calls.analyze_solution_call_graph(str(self.solution), str(output))
                )
        self.assertEqual(result["summary"]["methods"], 3)
        self.assertEqual(Path(result["output_path"]).resolve(), output.resolve())


if __name__ == "__main__":
    unittest.main()
