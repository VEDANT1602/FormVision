"""Run the four rep counters against controlled landmarks and a temporary video."""
import contextlib
import io
import json
from pathlib import Path
import re
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch

import cv2
import IPython.display
import mediapipe as mp
import numpy as np


ROOT = Path(__file__).resolve().parents[1]
COUNTERS = {
    "Bench press": (("SHOULDER", "ELBOW", "WRIST"), "bench_press_count"),
    "pushups": (("SHOULDER", "ELBOW", "WRIST"), "pushup_count"),
    "Squats": (("HIP", "KNEE", "ANKLE"), "squat_count"),
    "deadlift": (("KNEE", "HIP", "SHOULDER"), "rep_count"),
}

# Only the first bend/extension pair should count. The following pairs are
# interrupted by a missing pose, by low visibility, and by a change of side.
FRAMES = [
    ("left", 180), ("left", 60), ("left", 180), ("left", 180),
    ("left", 60), (None, 0), ("left", 180),
    ("left", 60), ("occluded", 60), ("left", 180),
    ("left", 60), ("right", 180),
]


def pose_source(joints):
    class FixedPose:
        def __init__(self, **kwargs):
            self.frames = iter(FRAMES)

        def __enter__(self):
            return self

        def __exit__(self, *args):
            self.close()

        def close(self):
            pass

        def process(self, image):
            side, angle = next(self.frames)
            if side is None:
                return SimpleNamespace(pose_landmarks=None)
            points = [SimpleNamespace(x=.5, y=.5, visibility=0.) for _ in range(33)]
            if side != "occluded":
                angle = np.deg2rad(angle)
                # The temporary video is twice as wide as it is tall.
                xy = [(.4, .5), (.5, .5), (.5 - .1 * np.cos(angle), .5 + .2 * np.sin(angle))]
                for name, (x, y) in zip(joints, xy):
                    index = mp.solutions.pose.PoseLandmark[f"{side.upper()}_{name}"]
                    points[index] = SimpleNamespace(x=x, y=y, visibility=1.)
            return SimpleNamespace(pose_landmarks=SimpleNamespace(landmark=points))

    return FixedPose


class RepCounterTests(unittest.TestCase):
    def test_only_continuously_visible_reps_count(self):
        for exercise, (joints, counter) in COUNTERS.items():
            with self.subTest(exercise=exercise):
                notebook = next((ROOT / exercise).glob("*.ipynb"))
                cells = ["".join(c["source"]) for c in json.loads(notebook.read_bytes())["cells"]
                         if c["cell_type"] == "code"]
                # Read the recording name from the notebook rather than assuming its filename.
                filename = re.search(r'video_path = "([^"]+)"', "\n".join(cells))[1]
                with tempfile.TemporaryDirectory() as tmp, contextlib.chdir(tmp), contextlib.ExitStack() as stack:
                    writer = cv2.VideoWriter(filename, cv2.VideoWriter_fourcc(*"mp4v"), 30, (128, 64))
                    self.assertTrue(writer.isOpened())
                    for _ in FRAMES:
                        writer.write(np.zeros((64, 128, 3), np.uint8))
                    writer.release()
                    stack.enter_context(patch.object(mp.solutions.pose, "Pose", pose_source(joints)))
                    stack.enter_context(patch.object(mp.solutions.drawing_utils, "draw_landmarks"))
                    stack.enter_context(patch.object(IPython.display, "clear_output"))
                    screen = stack.enter_context(patch.object(IPython.display, "display"))
                    stack.enter_context(patch("time.sleep"))
                    stack.enter_context(contextlib.redirect_stdout(io.StringIO()))
                    namespace = {"__name__": "__main__"}
                    for cell in cells:
                        exec(compile(cell, str(notebook), "exec"), namespace)
                    self.assertEqual(1, namespace[counter])
                    self.assertEqual(len(FRAMES) - 2, namespace["measured_frames"])
                    self.assertEqual(len(FRAMES), screen.call_count)


if __name__ == "__main__":
    unittest.main()
