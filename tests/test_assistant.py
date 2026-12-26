import ast
import csv
import json
import tempfile
import unittest
from decimal import Decimal
from pathlib import Path
from assistant import plan_scene, render_blender, write_outputs


class PlannerTests(unittest.TestCase):
    def scene(self):
        return {"title": "Example", "fps": 24, "assets": ["prop"], "shots": [
            {"id": "a", "seconds": Decimal("1.0625"), "description": "First", "assets": ["prop"]},
            {"id": "b", "seconds": 2, "description": "Second", "continuity": "Same prop",
             "assets": ["missing"]},
        ]}

    def test_half_up_contiguous_frames(self):
        result = plan_scene(self.scene())
        self.assertEqual([(s["start_frame"], s["end_frame"]) for s in result["shots"]], [(1, 26), (27, 74)])
        self.assertEqual(result["total_frames"], 74)

    def test_validation_and_warnings(self):
        result = plan_scene(self.scene())
        self.assertTrue(any("undeclared" in x for x in result["warnings"]))
        self.assertTrue(any("no continuity" in x for x in result["warnings"]))
        for value in (0, -1, True, float("nan"), "2"):
            scene = self.scene()
            scene["shots"][0]["seconds"] = value
            with self.subTest(value=value), self.assertRaises(ValueError):
                plan_scene(scene)

    def test_duplicate_shot_id(self):
        scene = self.scene()
        scene["shots"][1]["id"] = "a"
        with self.assertRaisesRegex(ValueError, "duplicate shot id"):
            plan_scene(scene)

    def test_blender_payload_is_data(self):
        scene = self.scene()
        scene["title"] = "quoted ' title\nimport os"
        script = render_blender(plan_scene(scene))
        tree = ast.parse(script)
        assignment = next(n for n in tree.body if isinstance(n, ast.Assign) and isinstance(n.targets[0], ast.Name) and n.targets[0].id == "plan")
        embedded = json.loads(ast.literal_eval(assignment.value.args[0]))
        self.assertEqual(embedded["title"], scene["title"])

    def test_outputs_and_csv_formula_safety(self):
        scene = self.scene()
        scene["shots"][0]["description"] = "=1+1"
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)
            write_outputs(plan_scene(scene), path)
            self.assertEqual({p.name for p in path.iterdir()}, {
                "shot-list.csv", "production-plan.md", "assistant-brief.md", "setup_blender.py"})
            with (path / "shot-list.csv").open(newline="", encoding="utf-8") as handle:
                rows = list(csv.DictReader(handle))
            self.assertEqual(rows[0]["description"], "'=1+1")
            compile((path / "setup_blender.py").read_text(), "setup_blender.py", "exec")

    def test_minimum_one_frame(self):
        scene = self.scene()
        scene["shots"][0]["seconds"] = 0.0001
        self.assertEqual(plan_scene(scene)["shots"][0]["end_frame"], 1)


if __name__ == "__main__":
    unittest.main()
