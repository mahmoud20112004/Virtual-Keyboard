# Testing Report

## Automated tests
`python -m pytest` covers keyboard logic, hit testing, mapping, pinch, typing,
calibration, system typing safety rules and metrics.

## Manual experiments (fill with real measurements only)

Start **Test Mode**, choose the conditions, and pinch the requested letter.
The observer presses "Missed click" or "Unintended click" in the sidebar.
CSV files are saved in `results/experiment_logs/`.

| Scenario | Trials | Accuracy | Missed rate | False activations | Latency ms | FPS |
|---|---|---|---|---|---|---|
| Good light, right hand | | | | | | |
| Low light | | | | | | |
| Near hand | | | | | | |
| Far hand | | | | | | |
| Plain background | | | | | | |
| Busy background | | | | | | |
| Left hand | | | | | | |

Also check: fast and slow movement, losing the hand and returning, unplugging the camera,
and Esc while system typing.

## Measured so far
Stage 0 camera only test (640x480, no hand tracking): 14.9 - 15.4 FPS on the target laptop.

## Metric notes
- Latency is measured from reading the frame to registering the key. It excludes camera
  exposure and screen refresh, so real latency is higher.
- WPM = (characters / 5) / minutes, from the first to the last key press.
- Calibration error is not measured automatically.
