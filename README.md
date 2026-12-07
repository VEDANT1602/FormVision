# FormVision

In the push-up notebook, bending a visible elbow below 120° arms the counter. Extending the same elbow above 175° counts one rep. Staying at the top leaves the count unchanged. The [original video](pushups/pushup_video.mp4) and [archived overlay](pushups/annotated_output.mp4) show the recording used to develop the [counter](pushups/Pushup%20counter.ipynb). The overlay predates the geometry correction in the current notebooks.

The notebooks calculate angles in degrees after scaling landmarks to image pixels. On a 640 × 320 frame, a line spanning one quarter of both width and height rises about 26.6° from horizontal. Treating those normalized coordinate changes as equal would give 45°. That difference can move a frame across a counting threshold. Camera placement also affects the projected angles.

| Notebook | What the video can show |
| --- | --- |
| [Push-ups](pushups/Pushup%20counter.ipynb), [bench press](Bench%20press/bench%20press.ipynb), [squats](Squats/Squats%20counter.ipynb), [deadlifts](deadlift/deadlift%20counter.ipynb) | Each counter follows one visible limb at a time. If it switches sides or loses the joint angle, a new bend is required to count a rep. |
| [Plank](plank%20hold/plank.ipynb) | The longest observed interval during which the visible shoulder, hip and knee satisfy the notebook’s angle bands. |
| [One-leg balance](one%20leg%20balance/one%20leg%20balance.ipynb) | A lower ankle must be separated from the other by at least 5% of image height. Missing landmarks, ankles near level, a change of side or a break in the angle bands resets the hold. This is a visual proxy for stance. |
| [Hamstring stretch](hamstring%20stretch/hamstring_stretch.ipynb) and [shoulder stretch](shoulder%20stretch/shoulder_stretch.ipynb) | The observed ranges or extrema of two projected joint angles, with a count of the frames that supplied them. |

### Run a recording

Use Python 3.11 and MediaPipe 0.10.21 for the legacy `solutions.pose` API. Run these commands from the repository root in a fresh environment.

```sh
python -m pip install mediapipe==0.10.21 "numpy<2" matplotlib ipython jupyterlab
python -m unittest discover -s tests -v
python -m jupyter lab
```

Open the notebook in its exercise folder and run the cells in order. Each opens the video beside it and renders the overlay inline.

### What the recordings showed

I checked two consecutive frames at 15%, 40%, 65% and 80% of each clip, scaled to a maximum side length of 640 pixels. On the CPU run, 54 of the 64 frames yielded a joint angle. The bench press sample returned no pose on any of its eight frames. The one-leg balance notebook measured six of eight. All six other notebooks measured eight each.

The missed frames matter when reading a zero on the counter. On the bench press sample the model couldn't observe the movement. Measuring counting accuracy would take independently labeled reps and continuous footage across camera views.

