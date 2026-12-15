# G70 2024: Blendful filter, Smoked Cheddar smoothing (reverted), Blendful off, factor 4.6, low-speed delay, Crumbly Cheddar

Covers 2026-12-09 afternoon to 2026-12-15 local time (US Eastern). Drives `0000004d`-`00000062`. Continues [2026-12-09-g70-smoked-cheddar-model-blendful-predictive.md](2026-12-09-g70-smoked-cheddar-model-blendful-predictive.md). Device identifiers and GPS are kept out of this repo.

Statements are marked as observations (measured from logs or replays), inferences, or plans. Sway numbers use `gyro_hunting.py` (calibrated yaw), hands off, steering active; "with curves" is `--curves`. Drive-to-drive noise is about 40 %.

## 1. Summary

- **Observation:** a low-pass filter on Blendful's correction (`93217b4`, `/data/g70_blendful_lp`) stopped it adding to the model's 3-7 s swings. Applied at all speeds, 45-60 mph read worse. Applied only above 60 mph (`3742581`, `1 0.5 1.0 25.9 26.8`), drives `52`-`54` were the best measured setup: above 60 mph 1.72 cm straights, 3.56 cm with curves, car 1.7 cm from the lane centre.
- **Observation:** our 0.3 s steering smoothing ported to sunnypilot's Model Manager runner (`cec9da9`) made Smoked Cheddar sway more (`00000055`: 2.87 cm straights against 1.72). Removed 2026-12-11 (`/data/g70_lat_smooth.removed-2026-12-11`); the code stays, inert without the file.
- **Driver's setting:** Blendful off from 2026-12-11 12:54. Without it sway is unchanged (1.67 cm straights above 60 mph on 6 dry drives) and the car sits 10-19 cm left again, more on narrow lanes. Rain (`0000005e`, `0000005f`) did not make it worse.
- **Observation:** delay (0.33 s) and friction (0.07) match the car; the factor 4.2 gave 10-15 % more torque than the car needs above 45 mph. **Factor 4.6 from 2026-12-14 13:54:** above 60 mph straights 1.44 against 1.67 cm, with curves 3.08 against 3.52, wobble -25 % (3 drives).
- **Observation:** at 20-45 mph the car follows the request at about 1x; the hunting is in the request. The car answers 0.35-0.6 s late there. Telling Smoked Cheddar a longer delay (offline replay) moved its reaction only about 7 degrees earlier. Built anyway at the driver's request (`6fe6af1`, `/data/g70_lat_lookahead_low` = `0.25 13 18`), installed 2026-12-15, not driven.
- **Observation:** openpilot 1.0 (comma master `5df3948`, 2026-12-15) ships the "Scarab" model, which is Crumbly Cheddar renamed. The device runs Crumbly Cheddar from 2026-12-15 (driver's request), not driven.
- **Device (2026-12-15):** `6fe6af1` (rollback `g70-fingerprint-prev` = `cec9da9`); Crumbly Cheddar (Model Manager; Smoked Cheddar selection saved as `/data/ModelManager_ActiveBundle.smoked-cheddar-2026-12-15`); Blendful off (its filter file stays, inert); factor 4.6 / friction 0.07 (previous `/data/TorqueParamsOverrideLatAccelFactor.before-2026-12-14`); `/data/g70_lat_lookahead_low` = `0.25 13 18`; no lateral smoothing; Predictive; `/data/g70_long_smooth` unchanged; personality set by the driver (aggressive on `58`-`60`, standard on `61`-`62`).

## 2. Blendful filter (`93217b4`, `3742581`)

Blendful's correction (the part of the request from `modelDataV2SP.blendfulCurvature`) is low-passed in modeld_v2 with time constant `tau`, fading out in firm curves (`a_lo`-`a_hi` m/s2) and, from `3742581`, only above `v_lo`-`v_hi` m/s.

| Above 60 mph | No filter (`4a`-`4c`) | Filter, all speeds (`4d`-`51`) | Filter above 60 mph (`52`-`54`) |
|---|---|---|---|
| Sway, straights | 1.63 cm | 1.87 (`4d`-`4e`) | 1.72 |
| Sway, with curves | 3.67 | 3.66 (35 min) | 3.56 (17 min) |
| Car from lane centre | 1.9 cm | 1-5 cm | 1.7 |

- Blendful's share of the 3-7 s band went from in phase with the model's swings (+0.18) to none (0.00); its 2-3 s and wobble content dropped 20-29 %. On `4d`-`4e` the model's own request was 37-54 % busier, so those drives do not isolate the filter.
- Same morning roads (`51` against `4b`/`4c`): 1.57 against 1.77 cm straights, 3.42 against 4.00 with curves.
- 45-60 mph with the filter at all speeds: 2.24 cm straights against 1.88 without, wheel touches 4.2 against 1.5 per 10 min; with the filter above 60 mph only: 1.89 cm (3 min). **Driver's decision (2026-12-10):** filter above 60 mph only; previous file `/data/g70_blendful_lp.before-2026-12-10`.

## 3. Smoked Cheddar with our smoothing (`cec9da9`), reverted

- `cec9da9`: the runner honours `/data/g70_lat_smooth` (filter and look-ahead with its speed ramp) in place of the model's own setting; controlsd adds the same look-ahead, as before. Replayed on `00000023`: wobble -37 %, buzz -78 %, 2-7 s band -7 %, but 5-26 degrees later in that band.
- **Observation (`00000055`, the only change):** above 60 mph 2.87 cm straights, 5.07 with curves, 2.7 swings of 8 cm or more per minute (none on `52`-`54`), wheel touches 5.0 per 10 min. The request's 2-7 s swing rose 48 %. **Inference:** Smoked Cheddar's request is already calm, so the filter mainly added delay. **Driver's decision:** smoothing off (2026-12-11).
- `00000057` had the smoothing and Blendful off: 2.40 / 4.77 cm, car 14 cm left.
- Learned values over 18 drives from late November: calibration pitch 1.0-1.2 deg, yaw -1.0 to -1.3 deg, height 1.19-1.25 m; angle offset about -2.3 deg; steer ratio 13.9-15.2; delay fixed 0.330. No drift.
- A port of our branch to the zoompilot fork (for JetLink) was started and cancelled by the driver before anything changed; the partial download was deleted.

## 4. Blendful off, rain (`00000058`-`0000005f`)

All on `cec9da9`, Smoked Cheddar, no smoothing, Predictive, factor 4.2.

| Above 60 mph, hands off | Best setup (`52`-`54`) | Blendful off, dry (`58`-`5d`) | Rain (`5e`-`5f`) |
|---|---|---|---|
| Minutes | 18.6 | 23.5 | 10.2 |
| Sway, straights / with curves | 1.72 / 3.56 cm | 1.67 / 3.52 | 1.55 / 3.69 |
| Car left of centre, median | 1.7 cm | 10.6 | 9.3 |
| Wheel touches per 10 min | 2.2 | 3.4 | 1.0 |
| Lane-line confidence | 0.99 | 0.99 | 0.97 |

- At 20-45 mph without Blendful the car sits 14 cm left (about 1 cm with it).
- The left offset depends on the road: 17-19 cm on 3.0 m lanes (`58`, `60`, `62`), 6 cm or less on 3.06-3.6 m lanes (`5a`-`5c`).

## 5. Steering values checked against the car (2026-12-14)

Controller terms come from `controlsState.lateralControlState.torqueState`; road roll from `vehicleParameters.roll` (`liveParameters` is not logged on this build: a first fit without roll gave factors of 7-9 and is withdrawn).

- **Delay:** request to vehicle yaw, cross-correlation, above 60 mph 0.33-0.37 s, 45-60 mph 0.38-0.48 s. lagd's own estimate 0.27-0.28 s. The fixed 0.33 s matches the highway; kept.
- **Feedforward:** `f` = lateral accel / 4.1-4.2, as set (correlation 0.98-0.99).
- **Factor the car shows** (binned steady torque against yaw-based lateral accel minus roll): 4.6-5.0 above 45 mph on 11 drives, 4.5-5.2 from the wheel-angle measurement.
- **Friction:** the friction term is 0.009-0.014 rms (of max 0.07) above 45 mph; the car's own hysteresis is 5-8 counts (0.013-0.02 of 384), as measured in November. Kept.
- **Factor 4.6 (`00000060`-`00000062`):**

| Hands off | 4.2 (`58`-`5d`) | 4.6 (`60`-`62`) |
|---|---|---|
| Above 60 mph straights / with curves | 1.67 / 3.52 cm | 1.44 / 3.08 |
| Wobble 0.6-2 Hz above 60 mph | 0.045 | 0.033 |
| 45-60 mph straights / with curves | 2.09 / 2.18 | 1.75 / 2.80 (5 min) |
| Delivered share of the request in curves above 0.6 m/s2 | 1.00 | 1.01 |

With 4.6 the feedforward reads 4.5-4.6 and the car's factor 4.5-4.8: they now agree.

## 6. Low-speed hunting

- **Observation (20-45 mph, hands off, 1-5 min per setup):** request to car gain 0.9-1.2 at 0.1-0.3 Hz, lag 0.48-0.61 s at 20-30 mph and 0.31-0.45 s at 30-45 mph (0.26-0.33 above 60). Torque is mostly feedforward and proportional; the integral and friction terms are small. The car's sideways motion peaks at 0.2 Hz, like the highway, and the request in 0.15-0.6 Hz is about 5x the highway's. **Inference:** the controller and the car are not the cause.
- **Offline replay** (`external/model-replay-g70`, new `REPLAY_LAT_EXTRA` adds to the delay the model is told), Smoked Cheddar on 22 windows of 20-45 mph video from `00000058` (segments 18, 19, 22), `00000060` (22, 23) and `0000005c` (8):

| Delay told | Request 0.15-0.6 Hz | Reaction to the car's offset at 0.15-0.3 Hz (gain, phase) | at 0.3-0.6 Hz |
|---|---|---|---|
| 0.33 s | 0.211 | 1.16, +5 deg | 0.48, -22 deg |
| +0.15 s | 0.211 | 1.16, +9 | 0.48, -18 |
| +0.25 s | 0.210 | 1.15, +12 | 0.48, -15 |

  On the highway (`00000023`) the same model reacts at -43 deg in 0.15-0.3 Hz, so at low speed it already reacts earlier.
- **`6fe6af1`:** modeld_v2 adds `lat_lookahead_low_at(v)` from `/data/g70_lat_lookahead_low` ("seconds v_lo v_hi", max 0.25 s; the helper already used by our stock modeld) to the delay the model is told. controlsd keeps its own delay. Installed 2026-12-15 with `0.25 13 18` (full below 29 mph, none above 40); read back on the comma: 0.25 / 0.125 / 0 s at 29 / 35 / 40 mph. Not driven. **Plan:** 10 minutes or more hands off at 20-45 mph on lined roads.
- With Blendful on (`52`-`54`, 1.2 min at 20-45 mph): 2.16 cm straights and 0.8 swings of 8 cm or more per minute against 2.62 cm and 3.8 without it. Too little to conclude.

## 7. openpilot 1.0 and Crumbly Cheddar

- comma master `5df3948` "release: openpilot 1.0" (2026-12-15): Autospeed (former Experimental mode, always on; the set speed is a maximum), retuned personalities, always-on sleep detection, comma four UI. The public `release-chestnut` branch was still at 2026-11-04; sunnypilot master was on 0.11.3 development.
- Its model commit `64dce15` "Scarab Model (model rename)" changes the LFS pointer from `962396e7...` (Crumbly Cheddar, matching our `models-CCM` copy) to `586696c9...`, 2 bytes larger: the same model with a new name. In the 2026-12-08 replay Crumbly Cheddar asked for 8 % more 2-4 s swing and 9 % more wobble than Smoked Cheddar.
- **Driver's decision:** run Crumbly Cheddar (Model Manager, sunnypilot bundle ref `8892f17`, same overrides: lateral smoothing 0, longitudinal 0.3 s). Downloaded through `ModelManager_DownloadRef`; checksum matches the bundle. Not driven.

## 8. Open

- Drive Crumbly Cheddar, factor 4.6 and the low-speed delay; compare above 60 mph with `60`-`62` and at 20-45 mph with `58`-`62`.
- Blendful remains the only measured fix for the left offset; the driver turned it off without a stated reason.
- A move to sunnypilot's 1.0-based release would mean porting every G70 commit and re-testing speed control under Autospeed.
- Analysis scripts used here (`low.py`, `tfit.py`, `cmp_low.py`, extractors) are session scratch, not in the repo.
