import json
import tempfile
import unittest
from decimal import Decimal
from pathlib import Path
from game_animation import plan_game, write_game_outputs


class GameAnimationTests(unittest.TestCase):
    def game(self):
        return {"title": "Demo", "fps": 24, "assets": ["rig"], "clips": [
            {"id": "idle", "description": "Stand", "seconds": Decimal("1.0625"),
             "loop": True, "root_motion": "in_place", "assets": ["rig"],
             "events": [{"name": "late", "frame": 25}, {"name": "early", "frame": 0}]},
            {"id": "walk", "description": "Walk", "seconds": 1, "assets": ["missing"]},
        ], "transitions": [{"from": "idle", "to": "walk", "trigger": "move", "blend_frames": 4}]}

    def test_clips_have_local_frame_ranges_and_sorted_events(self):
        result = plan_game(self.game())
        self.assertEqual([(c["first_frame"], c["last_frame"]) for c in result["clips"]], [(0, 25), (0, 23)])
        self.assertEqual([e["frame"] for e in result["clips"][0]["events"]], [0, 25])
        self.assertTrue(result["clips"][0]["loop"])
        self.assertEqual(result["frame_basis"], "clip_local_zero_based")
        self.assertTrue(any("undeclared asset" in w for w in result["warnings"]))

    def test_event_bounds_and_types(self):
        for frame in (-1, 26, True, 1.5):
            data = self.game()
            data["clips"][0]["events"][0]["frame"] = frame
            with self.subTest(frame=frame), self.assertRaises(ValueError):
                plan_game(data)

    def test_unknown_transitions_rejected(self):
        data = self.game()
        data["transitions"][0]["to"] = "missing"
        with self.assertRaisesRegex(ValueError, "unknown clip"):
            plan_game(data)

    def test_duplicate_clips_and_events(self):
        data = self.game()
        data["clips"][1]["id"] = "idle"
        with self.assertRaisesRegex(ValueError, "duplicate clip"):
            plan_game(data)
        data = self.game()
        data["clips"][0]["events"].append(data["clips"][0]["events"][0])
        with self.assertRaisesRegex(ValueError, "duplicate event"):
            plan_game(data)

    def test_invalid_loop_and_motion(self):
        data = self.game()
        data["clips"][0]["loop"] = "true"
        with self.assertRaises(ValueError):
            plan_game(data)
        data = self.game()
        data["clips"][0]["root_motion"] = "unknown"
        with self.assertRaises(ValueError):
            plan_game(data)

    def test_write_outputs(self):
        with tempfile.TemporaryDirectory() as directory:
            out = Path(directory)
            result = plan_game(self.game())
            write_game_outputs(result, out)
            self.assertEqual({f.name for f in out.iterdir()}, {
                "game-animation-manifest.json", "game-production-plan.md", "game-assistant-brief.md"})
            self.assertEqual(json.loads((out / "game-animation-manifest.json").read_text()), result)


if __name__ == "__main__":
    unittest.main()
