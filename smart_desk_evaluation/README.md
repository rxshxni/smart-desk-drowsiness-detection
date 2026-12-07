# Evaluate your original Smart Desk detector

`detector.py` contains the detector exactly as supplied in the chat. The evaluator
constructs that class and calls its original `process_frame(frame)` method.
Its EAR calculation, Face Mesh settings, landmark drawing, timers, status strings,
blink counting and return dictionary remain in that source file.

## Run on your Mac

Use Python 3.11 or 3.12. MediaPipe 0.10.21 provides the legacy Face Mesh API used
by your detector. Create a fresh environment explicitly with that Python version.

```bash
cd smart_desk_evaluation
python3.11 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python -m unittest -v
python evaluate.py --config configuration.py
```

If needed, Homebrew users can install Python with `brew install python@3.11`.

Use your actual config file with EAR_THRESHOLD, WARNING_TIME, ALERT_TIME, LEFT_EYE,
RIGHT_EYE, DETECTION_CONFIDENCE and TRACKING_CONFIDENCE. The evaluator executes that
trusted local file and exposes it to the original detector's `from config import`.
It records the config values and SHA-256 hashes of the config and detector.
The provided example_config.py is explicitly an example for smoke testing.
Project-specific numerical results require your configuration.

EyeBlink8 downloads automatically from the author's site into `data`. The download
is about 299 MiB. Allow 1 GB of disk space for the archive and extracted videos.
The script streams one frame at a time and stores scalar measurements. It never
loads an entire video into RAM. A new detector resets state at each video boundary.

## What is measured

The original detector produces open or closed eye-state decisions. The evaluator
maps its returned AWAKE status to open, its three closure statuses to closed, and
NO FACE DETECTED to no_face. It never selects a new operating threshold.

The binary report evaluates annotated open versus closed frames. It includes
accuracy, balanced accuracy, precision, recall, F1, macro F1, specificity,
false-positive rate, ROC AUC, average precision, per-video scores, and face-detection
coverage. End-to-end binary accuracy counts eligible detection failures as errors.
ROC ranks frames using -EAR and sweeps thresholds for analysis. The marked operating
point uses your configured threshold. Classification metrics use the actual status.

Partial/blink-transition frames have their own observation table and EAR histogram.
`all_annotation_states.png` has three annotation rows and the original detector's
closed/open/no_face columns. Since the detector has no partial output, the report
does not assign partial-class precision/recall or fit a three-class classifier.

All eight videos are evaluated with fixed configuration and no training or threshold
selection. This differs from the previous evaluator's calibration/test partition.
Frame observations are correlated and people repeat across videos. Interpret the
scores as performance on this dataset. EyeBlink8 supplies blink/eye-state labels.
It does not establish drowsiness diagnoses, so alert statuses are retained as traces
and the quantitative ROC measures eye-state recognition.

## Ground-truth labels

The author's annotation specifies a blink interval and per-eye fully-closed flags.
The C flag represents about 90–100% closure.

| Label | Annotation rule |
|---|---|
| open | Outside an annotated blink and both fully-closed flags are X |
| partial | Inside an annotated blink and both fully-closed flags are X |
| closed | Both fully-closed flags are C |

Partial describes an annotated blink transition, including eyelid opening/closing.
Persistent drooping outside blink intervals has no independent label here.
Asymmetric closure, invisible-eye, nonfrontal and unannotated frames have explicit
exclusion reasons. Detection failures on otherwise eligible frames remain in the
coverage and end-to-end denominators. Annotation frame IDs are zero-based.
The decoder must reach the last annotated frame. Original AVI header discrepancies
are recorded in runtime.csv, and all available annotated IDs are checked.

## Video timestamps with unchanged detector source

Your original method calls time.monotonic(). Offline processing speed differs from
recorded playback speed. `replay.py` temporarily supplies the detector module's
`time` reference with the recorded frame timestamp during each method call. The
original reference is restored afterward. OpenCV, MediaPipe and the rest of Python
retain their normal clocks. Both clock reads for one frame receive that same video
time. This is external test instrumentation; the detector source stays unchanged.

Default stride 1 processes every frame. For a faster diagnostic run:

```bash
python evaluate.py --config /path/to/your/config.py --stride 10 --output sampled_results
```

A sampled run may miss short blinks or reopening between frames. Use stride 1 for
continuous-closure timing. The tests exercise the original method with controlled
landmarks and timestamps, including warning, alert, reopening, blink and face loss.

## Outputs

- `confusion_matrix.png` and `confusion_matrix_with_failures.png`
- `roc_curve.png`, its numeric CSV, and `precision_recall.png`
- `all_annotation_states.png` and `ear_distributions.png`
- `metrics.json`, `classification_report.csv`, `per_video_metrics.csv`
- `detection_by_class.csv` and `annotation_exclusions.csv`
- `frame_measurements.csv`, `predictions.csv`, and `SUMMARY.md`
- `run_metadata.json`, `runtime.csv`, and `memory_usage.json`

Regenerate reports with the same config and stride:

```bash
python evaluate.py --config /path/to/your/config.py --reuse-measurements
```

Use a new output directory for a new configuration. Cache checks reject the old
adapted-detector measurements. The bundled `original_example_smoke` results, if
present, are sampled checks using example_config.py. They demonstrate execution
of this revision and are not your project-specific benchmark.

## Sources

EyeBlink8 videos and annotation specification
https://www.blinkingmatters.com/research

The author describes the released data as GPL3. The code downloads the dataset
from the author's site. Dataset videos are not included in this code archive.

MediaPipe Face Mesh documentation
https://chuoling.github.io/mediapipe/solutions/face_mesh.html

ChatGPT-6.2-Astra was used to assist with the development of this eval suite. All outputs and functionality were independently verified by the author before being incorporated. 