# G70 2024: a swing-band steering filter, speed-request smoothing, softer stops, and a corrected sway tool

Covers 2026-12-03 afternoon to 2026-12-04 local time (US Eastern). Drives `00000037`-`0000003b`. Continues the 2026-12-03 changelog entry (the 45 mph gain test). Device identifiers and GPS are kept out of this repo.

Statements are marked as observations (measured from logs or code), inferences, or plans. Gyro sway numbers in sections 2 and 6 use the corrected tool (section 6) unless marked "old method".

## 1. Summary

- **Observation:** the car follows the steering request at about 1x in every band from 0.12 to 1 Hz, 0.3-0.5 s late (calibrated yaw). The remaining highway sway is the model's own lane-holding loop: its request leads the car's lane position by 60-90 degrees and the car's response uses most of that up.
- **Observation:** `gyro_hunting.py` built yaw from the raw gyroscope, and body roll leaked in above 0.4 Hz. Fixed; sway in cm barely changes, wobble reads about 20 % lower. Across every highway setup since 2026-12-01, sway is 1.64-1.89 cm: no recent steering change is measurable against drive-to-drive noise.
- **Observation:** jerky speed changes in town came from the planner switching between its lead, cruise and model requests. A jerk limit (`205997e`) halved quick upward surges on the road.
- **Observation:** at the end of every stop the body pitches back as the car comes to rest. A brake taper (`8bc6e53`) was sent but the car ignored it: once SCC12 `StopReq` is set the car runs its own stop. A later `StopReq` (`303895f`) is installed, not driven.
- **Device (2026-12-04):** `303895f` with `/data/g70_lat_notch` = `0.5 1.2 0.7`, `/data/g70_long_smooth` = `0.5 0.8`, `/data/g70_long_stop_soft` = `-0.8 -0.45`, `/data/g70_long_stop_flag` = `0.3`; the 45 mph gain test and everything else unchanged.

## 2. Highway steering

### 2.1 Slow-only look-ahead lead (offline, rejected)

Adding look-ahead lead only to the slow part of the request (band-passed lead difference, 12 variants on `p30` / `p2e`): every variant that gives lead at 0.2-0.45 Hz raises the request at 0.45-0.7 Hz to 1.29-1.53x of the unsmoothed one (current 1.17x). The lead difference is strongest in that band, so filtering cannot separate them.

### 2.2 Swing-band filter (`3acd7fc`, installed 2026-12-03 before `00000037`)

- `/data/g70_lat_notch` = `f0 Q keep [v_lo v_hi]`: a second-order peaking filter on the smoothed request in modeld, blended in by speed (fully on from 60 mph, off below 55), restarted when steering is not active; the smoothing keeps its own state. Matches the offline version exactly.
- **Offline at `0.5 1.2 0.7`:** request at 0.45-0.7 Hz 1.17x -> 0.87x, 3-5 degrees more lag at 0.1-0.3 Hz.
- **Driven** (`00000037`-`0000003b`, 19.1 min above 60 mph): the request at 0.45-0.7 Hz halved and the car's movement and torque there fell 43-44 %, as designed. The first two drives showed more at 0.3-0.45 Hz (request +17 %, car +20 %); with the corrected tool the whole-band sway is 1.74 cm against 1.64-1.89 before. **Inference:** no measurable effect on sway; left on (not worse, wobble about 7 % lower).

### 2.3 Where the highway sway comes from (observations, 30 min of hands-off straights, `00000032`-`0000003b`)

| Car (calibrated yaw x speed) against the request | 0.12-0.25 Hz | 0.25-0.4 Hz | 0.4-0.6 Hz | 0.6-1.0 Hz |
|---|---|---|---|---|
| Gain | 0.89 | 0.99 | 1.11 | 0.98 |
| Lag (degrees) | 23 | 77 | 106 | 108 |

- The lag does not depend on how small the correction is (0.32-0.41 s in each third of 160 windows by request size), so steering friction is not the cause.
- Cutting the feedback gain to 70 % at 35-55 mph did not change the loop's response there.
- The model's request leads the car's offset from the lane centre by 60-90 degrees at 0.08-0.9 Hz: it steers by heading as well as position.
- **Inference:** the lever left is the request's lead (look-ahead), which trades against wobble. Offline (`p30` / `p2e`), no step is clean:

| Above 60 mph, offline | Lead at 0.2-0.45 Hz | 0.45-0.7 Hz (now 1.17x) | 0.7-4 Hz content |
|---|---|---|---|
| Current, 0.3 s filter / 0.3 s look-ahead | 0 to +1 deg | 1.17x | 0.0199 |
| +0.1 s look-ahead | +6 | 1.29x | 0.0216 |
| +0.15 s | +9 | 1.34x | 0.0224 |
| +0.15 s with a 0.35 s filter | +5 | 1.23x | 0.0201 |

The last row needs code (the filter is capped at 0.3 s) and its lead is small against drive-to-drive noise. Not pursued.

## 3. Speed control: where the jerks come from (observations, `0000002f`-`00000038`)

- Following, set speed, stops and restarts normal: highway time gap mostly 1.1-1.3 s, under 0.8 s 0.7-2.4 % of the time; cluster within 0.5 mph of the set speed; stops 3.8-6.1 m behind the lead; the car moves about 1.3 s after the lead (mostly its own standstill hold).
- Hard braking at 35-40 mph behind a lead at about 1 s: the car braked harder than the lead (`00000038`: -3.4 against -2.8 m/s2) and the driver took over once (`00000034`, after a cut-in at 0.6 s). The brakes answer about 0.5 s late; the planner already allows 0.5 s.
- One false brake at 67 mph (`00000034`): the radar switched to a further vehicle, the lead's apparent braking read -4.1 m/s2, and the car braked at -2.8 with a 2.5 s gap.
- The controller passes the plan through unchanged; the car's own fast acceleration content is mostly road and wheel-speed noise. The sharp moments are the plan: 33 changes of 0.6 m/s2 or more within 0.5 s, most in town behind a steady lead (closing under 2 mph), nearly all involving the model's own request (`e2e`). The target is the lowest of the lead plan, the cruise plan and the model's request, and switching between them steps it. Accel Boost (on, up to 0.4 m/s2 at the closest gap setting) was half or more of only 3 of 15 s of such changes.

## 4. Speed-request smoothing (`205997e`, installed 2026-12-03 before `00000039`)

- `/data/g70_long_smooth` = `up down [free_below free_drop]`: the final target may rise no faster than `up` and fall no faster than `down` (m/s3) unless braking is urgent: below `free_below` (default -1.0 m/s2), a drop of more than `free_drop` (0.6), a stop request, or a planner restart pass through. Applied before the quick-start acceleration.
- **Offline at `0.5 0.8`** (`00000032`-`00000038`): changes of 0.5 m/s2 or more within 0.5 s 0.59 -> 0.26 % of the time, upward 0.3 m/s2 rises 1.03 -> 0.20 %, braking onset unchanged at the median (at most 0.24 m/s2 x s less in the first 2 s of 112 events), at most about 1 m closer over 3 s.
- **Driven** (`00000039`-`0000003b`, 28 min): upward rises 1.03 -> 0.47 % (-54 %); 0.5 m/s2 changes 0.59 -> 0.53 % (the rest are urgent braking, which passes by design); the car's measured jerk unchanged (0.81 against 0.79 m/s3, mostly road noise).

## 5. Stops

### 5.1 The stop jolt (observations, gyroscope)

On all five openpilot stops of `00000033`-`00000036` the body pitches back at 0.3-0.5 deg/s in the instant the car comes to rest and rocks the other way 0.2 s later. At that moment the command was still at the soft-stop floor, -0.8 m/s2 (`/data/g70_long_stop_soft`); the brakes answer about 0.5 s late.

### 5.2 Brake taper (`8bc6e53`, installed 2026-12-03 before `00000039`)

- `/data/g70_long_stop_soft` = `floor [taper_accel v_hi v_lo]`: below `v_hi` (1.0 m/s) the floor eases to `taper_accel` at `v_lo` (0.45 m/s), rising at most 1 m/s3, never less braking than the plan. Without the extra numbers unchanged.
- **Driven** (3 stops): the command acting at rest was -0.47 to -0.54 m/s2 (before -0.80), but the car slowed at the same -0.72 m/s2 over its last 2 mph either way, and the pitch peak was 0.53 against 0.61 deg/s (within the spread). **Observation:** the car ignores the request in that stretch.

### 5.3 Why, and a later stop flag (`303895f`, installed 2026-12-04, not driven)

- sunnypilot's Hyundai longitudinal controller sets SCC12 `StopReq` as soon as openpilot enters its stopping state (below 2.2 mph with `/data/g70_long_stop_speed` = 1.0); custom longitudinal tuning is off on this car. **Inference:** with `StopReq` set the car runs its own stop.
- `/data/g70_long_stop_flag` = `v_flag [max_t]` (0.3 m/s, 2.0 s): `StopReq` waits while the car rolls and goes on, latched, below `v_flag`, at standstill, when the stop began from standstill or long control off, after `max_t`, or when the car is not slowing (aEgo above -0.15 m/s2 for 0.5 s; the car creeps at 1-2 mph against weak requests). Code in `opendbc/car/hyundai/g70_stop_flag.py`, called from `sunnypilot/car/hyundai/longitudinal/controller.py`.
- **Checked:** without the file the flag equals the stopping state. Replayed timing on 14 logged stops: on 0.6-1.0 s later than stock, at about 0.66 mph; the from-off and not-slowing cases fired where expected. On the comma with the car's saved parameters, a simulated stop at -0.45 m/s2 from 1.0 m/s set `StopReq` after 1.55 s at 0.298 m/s, and a creeping car after 0.49 s.

## 6. The sway tool (`gyro_hunting.py`, notes `9fe8945`)

- Against the yaw rate implied by the steering-wheel angle (all driving above 60 mph), the raw-gyro combination (`gyro_to_yaw.npy`) runs 15-24 degrees ahead above 0.4 Hz; the calibrated yaw (livePose) keeps its phase. On hands-off straights the raw one read 1.6-1.8x the calibrated yaw at 0.4-1 Hz. **Inference:** body roll leaks into the raw combination.
- The tool now uses the calibrated yaw; `--raw-gyro` gives the old method. Yaw jitter above 2 Hz still uses the raw gyroscope.

| Above 60 mph, hands off, straights | Minutes | Sway (cm) | Swings per min | Wobble (old method) |
|---|---|---|---|---|
| `2f`-`31`, smoothing 0.2 s | 6.9 | 1.66 | 0.00 | 0.042 (0.052) |
| `32`-`33`, smoothing 0.3 s | 10.5 | 1.89 | 0.67 | 0.044 (0.054) |
| `34`-`36`, + 45 mph test (no effect here) | 7.6 | 1.64 | 0.40 | 0.043 (0.053) |
| `37`-`3b`, + swing filter | 19.1 | 1.74 | 0.47 | 0.040 (0.051) |

- **Corrections to earlier notes:** "the 0.3 s smoothing left slow sway unchanged" and "the swing filter moved the sway to a slower swing" are both within noise. At 45-60 mph the gain test reads 1.92 cm (3.5 min) against 1.59 (4.0 min) without it, and 1.62 (2.3 min) with the filter added: inconclusive.

## 7. Device record (local time)

| When | Change |
|---|---|
| 2026-12-03, before `00000037` | `3ee8a46` -> `3acd7fc`; `/data/g70_lat_notch` = `0.5 1.2 0.7`; rollback `3ee8a46`; reboot |
| 2026-12-03, after `00000038` | -> `205997e`; `/data/g70_long_smooth` = `0.5 0.8`; rollback `3acd7fc`; reboot |
| 2026-12-03, before `00000039` | -> `8bc6e53`; `/data/g70_long_stop_soft` `-0.8` -> `-0.8 -0.45` (old file kept as `.before-2026-12-03`); rollback `205997e`; reboot |
| 2026-12-04 morning | -> `303895f`; `/data/g70_long_stop_flag` = `0.3`; rollback `8bc6e53`; reboot |

## 8. Open

- The later stop flag: does the car follow the tapered request over the last 2 mph, and is the pitch at rest smaller? Watch for creeping and the stop distance.
- Speed: a longer closest gap below 45 mph, or a guard against lead switches, if hard braking at 35-40 mph comes back.
- The 45 mph gain test is still on with no measurable gain.
