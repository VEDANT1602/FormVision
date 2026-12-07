"""Exercise the geometry used by each notebook without opening a video or model."""
import ast
import json
from pathlib import Path
from types import SimpleNamespace
import unittest

import numpy as np


ROOT = Path(__file__).resolve().parents[1]


def read_functions(notebook, names):
    cells = json.loads(notebook.read_bytes())["cells"]
    functions = []
    for cell in cells:
        if cell["cell_type"] == "code":
            tree = ast.parse("".join(cell["source"]))
            functions.extend(node for node in tree.body if isinstance(node, ast.FunctionDef) and node.name in names)
    namespace = {"np": np}
    exec(compile(ast.Module(body=functions, type_ignores=[]), notebook.name, "exec"), namespace)
    return [namespace[name] for name in names]


class ProjectedPoseTests(unittest.TestCase):
    def test_angles_match_pixel_geometry(self):
        notebooks = sorted(ROOT.glob("*/*.ipynb"))
        self.assertEqual(8, len(notebooks))
        for notebook in notebooks:
            with self.subTest(exercise=notebook.parent.name):
                angle, = read_functions(notebook, ["calculate_angle"])
                a, b, c = (.25, .5), (.5, .5), (.75, .75)
                self.assertAlmostEqual(180 - np.degrees(np.arctan(.5)), angle(a, b, c, (640, 320)))
                self.assertAlmostEqual(135, angle(a, b, c, (320, 320)))
                self.assertEqual(180, angle((0, 0), (1, 0), (2, 0)))
                self.assertTrue(np.isnan(angle(b, b, c)))
                self.assertTrue(np.isnan(angle((np.nan, 1), b, c)))

    def test_ambiguous_ankles_do_not_select_a_stance(self):
        notebook = next((ROOT / "one leg balance").glob("*.ipynb"))
        side, = read_functions(notebook, ["lower_ankle_side"])
        def ankle(y, visibility=1):
            return SimpleNamespace(y=y, visibility=visibility)
        self.assertIsNone(side(ankle(.70), ankle(.70)))
        self.assertIsNone(side(ankle(.71), ankle(.70)))
        self.assertIsNone(side(ankle(.75, .1), ankle(.60)))
        self.assertEqual("LEFT", side(ankle(.75), ankle(.60)))
        self.assertEqual("RIGHT", side(ankle(.55), ankle(.70)))

    def test_hold_duration_restarts_when_the_stance_changes(self):
        notebook = next((ROOT / "one leg balance").glob("*.ipynb"))
        hold, = read_functions(notebook, ["update_hold"])
        self.assertEqual((2., 3.), hold("LEFT", "LEFT", 2., 5.))
        self.assertEqual((5., 0.), hold("RIGHT", "LEFT", 2., 5.))
        self.assertEqual((None, 0.), hold(None, "LEFT", 2., 5.))


if __name__ == "__main__":
    unittest.main()
