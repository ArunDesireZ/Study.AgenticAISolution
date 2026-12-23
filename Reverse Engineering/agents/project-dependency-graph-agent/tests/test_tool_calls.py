from __future__ import annotations

import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import tool_calls


class DependencyGraphToolTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        script = self.root / "RE-Analysis" / "python" / "draw_solution_project_dependency_graph.py"
        script.parent.mkdir(parents=True)
        script.touch()
        self.docs = self.root / "RE-Analysis" / "learning-docs"
        self.docs.mkdir()
        (self.docs / "demo_specs.json").write_text("[]", encoding="utf-8")
        self.env = patch.dict(os.environ, {"AIENABLEDRE_ROOT": str(self.root)})
        self.env.start()

    def tearDown(self) -> None:
        self.env.stop()
        self.temp.cleanup()

    def test_rejects_invalid_repository_name(self) -> None:
        with self.assertRaises(ValueError):
            tool_calls.build_project_dependency_graph("../demo")

    def test_requires_inventory(self) -> None:
        with self.assertRaisesRegex(ValueError, "Inventory not found"):
            tool_calls.build_project_dependency_graph("missing")

    def test_runs_graph_script_and_returns_dot_location(self) -> None:
        output = self.docs / "demo_dependency_graph.dot"
        output.write_text("digraph demo {}", encoding="utf-8")
        completed = tool_calls.subprocess.CompletedProcess([], 0, "DOT written", "")
        with patch.object(tool_calls.subprocess, "run", return_value=completed) as run:
            import json
            result = json.loads(tool_calls.build_project_dependency_graph("demo"))
        self.assertEqual(result["format"], "Graphviz DOT source (not rendered)")
        self.assertEqual(Path(result["output_path"]).resolve(), output.resolve())
        self.assertEqual(run.call_args.args[0][-1], "demo")


if __name__ == "__main__":
    unittest.main()
