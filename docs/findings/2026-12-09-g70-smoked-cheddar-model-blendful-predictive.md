# G70 2024: a newer driving model (Smoked Cheddar), Blendful lane centring and Predictive speed tuning

Covers 2026-12-08 to 2026-12-09 local time (US Eastern). Drives `0000003c`-`0000004c`. Continues [2026-12-04-g70-swing-filter-speed-smoothing-stops-yaw-tool.md](2026-12-04-g70-swing-filter-speed-smoothing-stops-yaw-tool.md). Device identifiers and GPS are kept out of this repo.

Statements are marked as observations (measured from logs or replays), inferences, or plans. Sway numbers use `gyro_hunting.py` with the calibrated yaw.

## 1. Summary

- **Observation:** with Blendful on (sunnypilot setting, lane-line correction added to the steering request), the car sits 1.7 cm left of the lane centre above 60 mph, from 16-18 cm on every earlier setup, with a much narrower spread and fewer wheel touches. The left lean first reported on 2026-11-26 is gone.
- **Observation:** Smoked Cheddar (comma master, 2026-11-24) asks for 18 % less 2-4 s swing and 33 % less wobble than the default model with our smoothing, as an offline replay predicted; highway sway on the car is within noise of the default model.
- **Observation:** with Predictive speed tuning (sunnypilot's Hyundai longitudinal tuning) the car's measured jerk is about 10 % lower and sharp jerks about 40 % rarer. It bypasses our later stop flag and stop taper; the two stops logged had the smallest pitch jolt so far.
- **Device (2026-12-09):** `303895f` unchanged; Smoked Cheddar selected in Model Manager (sunnypilot's `modeld_tinygrad` runner); `/data/g70_lat_smooth`, `/data/g70_lat_notch`, `/data/g70_kp_mid` all off; Blendful on, Custom Longitudinal Tuning = Predictive, personality standard, lane-change BSM delay on (driver's settings); speed smoothing, stop taper and stop flag files unchanged.

## 2. Steering tests turned off (2026-12-08)

`0000003c`-`00000046` (11 drives, 383 logs, all on `303895f` with the swing filter and the 45 mph gain test): straights above 60 mph 1.99 cm over 43.4 min (1.63-2.51 per drive; the 2026-12-07 drives all worse) against 1.75 cm on `2f`-`36`; 45-60 mph 2.12 against 1.76 cm. **Driver's decision:** `/data/g70_lat_notch` and `/data/g70_kp_mid` renamed to `.removed-2026-12-08`. The later stop flag on those drives: slowing over the last 2 mph 0.33 m/s2 (from 0.75), pitch at rest 0.46 / 0.84 deg/s (from 0.61 / 0.96), stops 0.8 m further forward, no creeping. Speed smoothing on 141 min: rises of 0.3 m/s2 within 0.5 s 1.03 -> 0.38 % of the time.

## 3. Offline model comparison

- **Models:** Model Manager on the comma lists 81 models, all compiled for the comma's GPU. Each records its source commit; the newest four (Cheddar, Sharp Cheddar, Crumbly Cheddar, Smoked Cheddar, all in comma's repo under `openpilot/selfdrive/modeld/models/driving_supercombo.onnx`) were fetched from comma's large-file store (Hugging Face `commaai/openpilot-lfs`) and checked against their pointers. The default is CD210 (2026-02-03); the current build's onnx (`066c0e2`) is its counterpart.
- Same camera inputs as the default model; longer memory queues (128 against 96 frames) and a 4-value `action` output (lateral acceleration, acceleration). The models come in pairs sharing one plan and differing only in the action, which sunnypilot's runner steers with directly (`action[0] / max(2.5, v)^2`), with each model's own smoothing (Smoked Cheddar: none laterally, 0.3 s longitudinally) and no extra look-ahead.
- **Replay** (`external/model-replay-g70/g70_model_replay2.py`, queue sizes from the model, raw and action outputs saved; `compare_models.py`): 6,000 frames of `00000023` / `00000022` at 70-76 mph, fed as that runner would.

| Model | 2-4 s swings (0.15-0.6 Hz) | Wobble (0.6-2 Hz) | Buzz (2-8 Hz) |
|---|---|---|---|
| Default, with our 0.3 s smoothing | 0.0473 | 0.0241 | 0.0042 |
| Smoked Cheddar | 0.0427 | 0.0213 | 0.0101 |
| Crumbly Cheddar | 0.0462 | 0.0233 | 0.0107 |
| Cheddar | 0.0467 | 0.0290 | 0.0117 |
| Sharp Cheddar | 0.0515 | 0.0328 | 0.0126 |

Smoked Cheddar reacts 15-40 % more gently to the car's offset from the lane centre, 4-15 degrees later.

## 4. Smoked Cheddar on the road (`00000047`-`00000049`)

- Our modeld options do not reach that runner, and controlsd would still add our smoothing look-ahead to its delay, so `/data/g70_lat_smooth` was renamed (`.removed-2026-12-08`) for the test; the runner's own setting is no lateral smoothing.
- Above 60 mph, hands off: request swing band 0.0335 against 0.0411 (default, straights), wobble 0.0166 against 0.0247, torque -16 %; sway 1.79 cm straights (9.1 min) and 3.50 cm with curves (19.5 min) against 1.75 / 3.36 on the default model: within noise. Lane position unchanged (17 cm left).
- **Driver's decision:** keep it; a port of our 0.3 s smoothing into the runner was started and dropped at the driver's request. (A mistaken switch back to the default model on 2026-12-08 was undone before any drive.)

## 5. Blendful and Predictive (driver's settings, 2026-12-08 about 16:22-16:33)

Active from `0000004a`; `0000004b`, `0000004c` also with the standard gap.

| Above 60 mph, hands off, curves included | Default model | Smoked Cheddar | + Blendful |
|---|---|---|---|
| Minutes | 44.2 | 19.4 | 13.2 |
| Car left of lane centre, median (p10 to p90) | 17.5 cm (-6 to +31) | 16.6 (-4 to +34) | **1.7 (-9 to +10)** |
| Wheel touches per 10 min | 2.6 | 8.7 | 1.3 |
| Torque 0.15-2 Hz (counts) | 13.4 | 12.2 | 12.0 |
| Sway, straights / with curves | 1.75 / 3.36 cm | 1.79 / 3.50 | 1.63 / 3.67 |

- Positions are from the model's own lane lines, which Blendful steers by; in the November replays those matched the true position to about 1 cm.
- At 45-60 mph with curves: 3.40 cm against 4.53 on the default model (10.2 min).

| Speed and stops | Default + smoothing | Smoked Cheddar | + Predictive |
|---|---|---|---|
| Car jerk rms / time above 1.5 m/s3 | 0.81 / 6.4 % | 0.85 / 7.6 % | 0.73 / 4.3 % |
| Stops: slowing over the last 2 mph | 0.34 m/s2 (our stop flag) | | 0.63 (car's own stop) |
| Stops: pitch at rest, peak / rock | 0.45 / 0.81 deg/s | | 0.38 / 0.63 (2 stops) |

- With Custom Longitudinal Tuning on, sunnypilot's controller sets `StopReq` after 0.2 s in the stopping state and asks for zero acceleration while stopping, so `/data/g70_long_stop_flag` and the stop taper have no effect. The planner's speed smoothing (`/data/g70_long_smooth`) still applies.

## 6. Tools

`gyro_hunting.py --curves` keeps curved road (the straight-road filter kept about 40 % of hands-off highway time on `00000047` / `00000048`). Compare `--curves` results only with each other.

## 7. Open

- More stops with Predictive; if they feel worse, Predictive off brings our stop flag back.
- More 20-60 mph hands-off driving with Smoked Cheddar and Blendful.
- The replay rig and model files stay outside the repo (`Documents\DragalPilot\external`).
