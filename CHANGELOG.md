# Changelog

One dated entry per session, including research-only sessions. Times are America/New_York.

## 2026-10-03: Session 1, project setup

- Agreed paths with the user. Source project: `C:\Users\dre\Documents\DragalPilot\dragalpilot` (existing GitHub repo `MaydayDragal/dragalpilot`). Data root: `E:\DragalPilot`. Recording timezone: America/New_York. The nested `sunnypilot/` clone is gitignored.
- Checked the data root: volume `Data1` (NTFS, fixed virtual disk, ~274.75 GB free). The folder was empty. Created the storage layout plus a `logs/` folder, and a write test passed.
- Cloned `https://github.com/sunnypilot/sunnypilot.git` `dev` with `--recurse-submodules`. Clone exited 0. Baseline is `0b2c431d3abab630df0a32f53236944855a91aa3` (2026-09-14T15:43:39Z), tagged locally as `baseline/dev-20261003`. Working tree clean.
- Finding: `dev` is a bot-generated prebuilt, single-commit branch. Dependencies are vendored (no submodules), and it includes compiled `.so` artifacts. It was built from master `a5f44653d7f4`, which is the current upstream `master` and `master-dev`. The full master history is available locally.
- Finding: the upstream toolchain needs Ubuntu 24.04, macOS, or WSL 2. This host has no Python, uv or WSL, so no build or test checks can run yet.
- Wrote `CLAUDE.md`, `README.md`, `docs/baseline.md`, `docs/local-storage.md`, `docs/sessions/README.md`, `.gitignore`, and the verbatim kickoff `docs/kickoff/Startup.md`.
- No runtime behavior changes. No device access. No QA required (documentation and setup only).
- Open: choice of customization baseline (`dev` prebuilt vs `master` source), build environment, camera-to-filename mapping verification, and first investigation goal.
- User decisions: keep `dev` as the baseline (it is what the device runs); install WSL 2 (dedicated VM); commit and push docs; first goal is G70 vehicle fingerprinting.
- Created local branch `dragal/custom` from `baseline/dev-20261003`. Generated a dedicated SSH key `~/.ssh/id_ed25519_dragalpilot` (private key stays in the user profile, never in project docs).
- User pointed to sunnypilot branch `g70-2024-port-new`: it pins opendbc `cfb743f4` (identical to PR #1134). Fetched for reference; dry-run apply on `dev` gives 2 clean files and 2 context-only conflicts. No source changes made.
- Device inspection (user-authorized, device inactive, one read-only SSH session, 22:35 EDT): installed software is `dev` @ `0b2c431d` (matches baseline). Fingerprint result was MOCK/dashcamOnly. VIN and camera/radar/EPS firmware were captured, and rlogs exist on the device. See [docs/findings/2026-10-03-g70-fingerprint.md](docs/findings/2026-10-03-g70-fingerprint.md).
- Source finding: no exact or fuzzy match to any G70 platform in the pinned opendbc. The firmware exactly matches the unmerged draft commaai/opendbc PR #1134 (`GENESIS_G70_2024`, CAN, CAMERA_SCC + CHECKSUM_CRC8). Its panda dependency #2045 (unmerged) widens the safety transmit allowlist (`0x484`).
- WSL install: elevated `wsl --install -d Ubuntu-24.04 --no-launch` ran and exited. No distribution installed yet; Virtual Machine Platform is not active, and a VM reboot is likely needed (awaiting user authorization).
- rlog pull (approved; device offroad at 02:43Z, one SSH session): 7 rlogs staged at `E:\DragalPilot\temporary\device-pull-20261003\`, all sha256 verified against the device. No qlogs, no video.
- Step 1 port: `dragal/custom` @ `392f9b6ea9` adds the `GENESIS_G70_2024` platform (adapted from opendbc cfb743f4 / PR #1134), plus sunnypilot `car_list.json` and `non_tested_cars` entries. No safety changes. Untested (no toolchain yet).
- Session closed with handoff and kickoff `docs/sessions/2026-10-03-s1-setup-g70-port-*` before the VM reboot for WSL. QA: none yet. Usage reporting is not available to me, so no token figure is recorded.

## 2026-10-03: Session 2, WSL environment and G70 port tests

- Confirmed after the reboot (~23:00 EDT): outer repo clean at `d809131`; `sunnypilot/` on `dragal/custom` @ `392f9b6ea9`, clean; data root `E:` UniqueId matches, write probe OK, ~274.68 GB free.
- WSL: installed `Ubuntu-24.04` (WSL 2; it prints a nested-virtualization warning but runs) and moved its disk to `E:\DragalPilot\cache\wsl\Ubuntu-24.04\`. Created user `dev` (password locked; passwordless sudo inside WSL, needed by the upstream setup script's udev step). Installed the upstream apt list and uv 0.12.23. `tools/setup_dependencies.sh` exited 0 (Python 3.12.13). A first run hung on a `sudo` password prompt and was stopped. Details: `docs/baseline.md` § WSL test environment.
- Test clone `~/src/sunnypilot` in WSL, fetched from the Windows clone (canonical).
- Targeted tests: on `392f9b6ea9`, `test_hyundai` failed (`GENESIS_G70_2024` has no EPS FW entry). Fixed in `dragal/custom` @ **`5cdfe3c082`** by adding the car's captured EPS FW. On `5cdfe3c082`, car_list, routes, docs, hyundai, fw_fingerprint and the Hyundai safety tests all pass. The NNLC fingerprint test was not run: the `dev` prebuilt has AArch64 `.so` files and no `SConstruct`.
- FW replay of the car's real `carFw`: baseline gives no match; candidate gives an exact match to `GENESIS_G70_2024`. See the findings doc.
- No device access. QA: none yet (focused adversarial review pending).
- Pushed outer `main` `d809131..7cac8f6` (user-approved).
- rlog decode and offline replay ([docs/findings/2026-10-03-g70-rlog-can.md](docs/findings/2026-10-03-g70-rlog-can.md)):
  - All 3 routes are the parked G70 (no driving).
  - The LKAS11 checksum is CRC8 on 100% of frames (supports `CHECKSUM_CRC8`).
  - Buses 0 and 2 are passthrough, so the SCC origin (`CAMERA_SCC`) can't be determined from these logs.
  - The candidate's CarState had `canValid` throughout, and the panda safety replay had 0 invalid rx out of ~1.53M.
- Promoted `00000000--eb903c3c31` (17:54:05 EDT) and `00000001--ed6394b42a` (17:55:51 EDT) to `recordings/2026/10/03/`, sha256 verified. `00000002--3ea363e27d` has an unknown start time.
- Classic CAN vs CAN-FD: buses 0 and 2 are classic CAN (frames ≤8 bytes, the panda never enables FD). Bus 1 is a separate CAN-FD network that the port doesn't use.
- Pushed `7cac8f6..0f024f7` (user-approved).
- Storage convention (user delegated the choice): undated routes go to `recordings/undated/<route-id>/`, with inferred time bounds in metadata. Filed `00000002--3ea363e27d` there, sha256 verified. All 7 rlogs are now promoted.
- Focused adversarial review of `dragal/custom` @ `5cdfe3c082` started (single reviewer; it was given only the diff, neutral requirements and the raw evidence, not these findings).

## 2026-10-04: Session 2 (continued past midnight), focused review

- Review complete ([docs/findings/2026-10-04-g70-port-focused-review.md](docs/findings/2026-10-04-g70-port-focused-review.md)): no blockers or majors, 6 minor/info findings, all verified.
- Fixed: the reference-route comment in `routes.py` now cites PR #1134 (`dragal/custom` @ **`f9325699ed`**, comment-only). Targeted tests re-run on `f9325699ed`: all pass.
- User decisions:
  - Alpha long stays as upstream (no `UNSUPPORTED_LONGITUDINAL`). The user won't enable the toggle.
  - The car has Harness F, so the docs entry is now `hyundai_f` (`dragal/custom` @ **`7e9d0755d9`**, docs-only).
  - User preference: no targeted test re-runs for docs-only commits.
- Deployment proposal drafted: [docs/proposals/2026-10-04-g70-2024-deploy.md](docs/proposals/2026-10-04-g70-2024-deploy.md). **Not authorized.**
  - Basis: confirmed updater and launcher behaviour (`updated.py`, `launch_chffrplus.sh`) and the cache rules in `fingerprint()`.
  - Artifact: a git bundle of `7e9d0755d9` (sha256 `bf73cc…3d16`). The install/rollback dry run passed in WSL.
  - Device-load baseline from existing rlogs (CPU mean 53–82%, p95 80–88%). New data-root folder `deploy/`.
- **User approved the deployment plan** and the `DisableUpdates=1` param write; reboots and stages are confirmed at the time. The user will run the in-car stages alone, so an in-car checklist was written. The Stage 0 install script was generated and simulated in WSL.
- **Deployed (Stage 0), 2026-10-04 ~00:27–00:29 EDT** (user-authorized; device at `.104`, confirmed inactive and indoors, no other SSH session):
  - Installed `dragal/custom` @ `7e9d0755d9` from the bundle (hash verified) and set `DisableUpdates=1`.
  - A guarded reboot followed. The post-boot check confirmed `GitCommit=7e9d0755d9`, the updater not running, and the staged baseline update not installed.
  - Three sequential SSH connections (install, reboot, post-check), never concurrent. Record: `docs/proposals/2026-10-04-g70-2024-deploy.md` § Deployment record.
- Next: the user runs the in-car checklist (drive not engaged → closed-area engagement → data drives). Afterwards, an rlog pull and analysis.
- Session 2 closed with handoff/kickoff `docs/sessions/2026-10-04-s2-wsl-tests-deploy-*`. QA: focused review done; two-round QA not performed. Token usage reporting not available.

## 2026-10-04: Session 2 (continued), first drives analysis

- The user's partner drove with the port (00:31 and 00:36 EDT). The user reports a successful engagement and a micd/soundd failure (known sunnypilot build bug, per the user) that needed a restart.
- rlog pull (user-confirmed: device at .104, offroad, indoors, no other SSH session): one SSH session at 13:28Z, 14 rlogs from 2 routes, all sha256 MATCH. Promoted to `recordings/2026/10/04/`.
- Findings ([docs/findings/2026-10-04-g70-first-drives.md](docs/findings/2026-10-04-g70-first-drives.md)):
  - Fingerprint exact. **`CAMERA_SCC` supported:** SCC appears on bus 2 with the relay engaged.
  - ~304 s engaged at 6-72 mph with no steer faults, no saturation, and no clear oscillation (preliminary).
  - Safety replay with real TX: no unsafe TX. The 9 blocked CANCEL buttons on route 3 are explained.
  - CPU stays within baseline. Low-speed behaviour and tune quality are still unvalidated.

## 2026-10-04: Session 3, morning drives: steering tune and hands-on warnings

- Workspace confirmed: outer `main` @ `5d57a93`, clean, nothing unpushed; `sunnypilot/` `dragal/custom` @ `7e9d0755d9`, clean; data root UniqueId OK, ~269 GB free.
- User report: stage C clean. Stage D: steering ping-pongs (oversteers into curves, then corrects), a few "driver engagement" alerts, micd/soundd crash again.
- Device access (user-authorized to connect and download logs and videos; device at .104, offroad, indoors, no other SSH session):
  - Three sequential read-only SSH sessions (listing; pull; steering params). No device changes.
  - Pulled 3 new routes (`00000005`–`00000007`, 09:47–10:25 EDT): rlogs + `fcamera`/`ecamera`, 114 files, all sha256 MATCH. Promoted to `recordings/2026/10/04/` with provenance.
- Camera-to-filename mapping verified against `loggerd.h` and recorded in `docs/local-storage.md`.
- Findings ([docs/findings/2026-10-04-g70-drives-tune.md](docs/findings/2026-10-04-g70-drives-tune.md)):
  - The device runs `LatControlTorqueV0` (source fact).
  - `torqued` estimates latAccelFactor ~4.0–4.5 and friction ~0.07, vs the port's 2.7 / 0.11, and it can never exceed 3.51 because of its ±30% clip (source fact). Curve data agrees (roll-corrected ~3.5–4.7). This is consistent with over-strong feedforward → overshoot and correction.
  - `paramsd` steerRatio ~14.1 (port 12.9); `lagd` delay ~0.17 s.
  - The "engagement" alerts did not come from sunnypilot: no DM alerts, no openpilot hands-on requests. The stock camera raised 4 LFA hands-off warnings while openpilot steered. The path to the cluster is unconfirmed (related to excluded panda PR #2045).
  - Real panda: no faults, 0 invalid rx, ≤4 blocked tx per route; no steer faults. CPU within baseline.
- No code changes. QA: not applicable (analysis only). A tune change will be proposed as a separate bounded change.
- Pushed outer `main` `5d57a93..27dc28c` (user-approved).

## 2026-10-04: Session 3 (continued): tune, 0x484 safety change, firmware build, review

- User: the 4 camera hands-off times match their alerts. They supplied a wheel video (~09:55); it was filed with route 6 and aligned approximately with the logs (curve-entry overshoot +22% at 09:54:3x). Decisions:
  - proceed with the tune;
  - push approved;
  - **bring in the upstream panda safety change** (commaai/panda#2045) for this car.
- `dragal/custom` (local, not pushed), on top of the deployed `7e9d0755d9`:
  - `c895200ecb`: torque `[4.0, 2.7, 0.07]`.
  - `2623b19329`: steerRatio 14.1.
  - `92e72004ac`: hyundai camera-SCC (non-long) TX table gains `{0x484, 0, 8, .check_relay = true}`, which blocks forwarding of the camera's HDA11_MFC; test expectations updated.
  - `d2accb8980`, `c1806292fa`, `82f58a9a8c`: harness `test_tx_hook_on_wrong_safety_mode` no longer compares a class with its own parameterized variants that have an identical TX list.
  - `cb66129698`: rebuilt `panda_h7.bin.signed` (sha256 `206ea19c…`).
- Source facts:
  - The safety code runs in the panda firmware, which `dev` ships prebuilt and DEBUG-signed.
  - `pandad` flashes on signature mismatch at start.
  - The firmware build reproduces the shipped binary byte-for-byte on unchanged code.
- Tests @ `82f58a9a8c`, all pass: targeted car tests, full safety suite + 100% coverage, MISRA. Also:
  - Negative check: removing the 0x484 line fails the camera-SCC fwd/relay tests.
  - `test_models` on the KONA_2022/KONA_EV_2022 reference routes: 14 OK.
  - New safety replayed over all 5 G70 drives: no relay malfunction, 0 invalid rx.
- **Focused adversarial review** ([findings](docs/findings/2026-10-04-g70-tune-0x484-focused-review.md)):
  - No blockers.
  - 1 major: relay-malfunction exposure from `check_relay`; accepted with the replay and Kona evidence.
  - 2 small fixes applied.
  - Two-round QA not performed.
- Deployment proposal: [docs/proposals/2026-10-04-g70-tune-0x484-deploy.md](docs/proposals/2026-10-04-g70-tune-0x484-deploy.md). **Not authorized yet.** No device access since the morning pull.
- WSL: installed ffmpeg; cloned the pinned panda source (see `docs/baseline.md`).
- Pushed outer `main` `27dc28c..16d280c` (user-approved).
- **Deployed 2026-10-04 ~11:31–11:34 EDT** (user-approved plan and reboot; device `.104`, inactive, indoors, no other SSH session):
  - WSL dry run passed.
  - One-connection install of `dragal/custom` @ **`82f58a9a8c`** (bundle sha256 verified, ff-only).
  - Guarded reboot; on boot `pandad` flashed the panda (signature `599ef38d…` → `5b8d2b33…`, "Done flashing", no mismatch).
  - Post-boot read-only check OK.
  - Record: `docs/proposals/2026-10-04-g70-tune-0x484-deploy.md` § Deployment record.
  - Next: the user's drive per the experiment definition, then an rlog pull and before/after analysis.
- User decision: the next round of enhancements includes a Hyundai-specific forwarding rule. It blocks the camera's 0x484 without a `check_relay` entry, so there's no relay-malfunction watch on 0x484, closer to the original commaai/panda#2045. It replaces the current `check_relay` entry (needs safety code, tests, coverage, review, firmware rebuild). The user is now driving to test the deployed `82f58a9a8c`.

## 2026-10-04: Session 3 (continued): first drive after the deployment

- User: subjectively ~75% better; some ping-pong and curve oversteer remain; one takeover at a sharp curve (steering limit). The user considers it expected; not investigated.
- Pull: device `.104`, offroad, indoors, no other SSH session (user-confirmed). One listing session and one pull session (16:30Z): routes `00000008` (11:41 EDT, 34 min) and `00000009` (12:19 EDT). 40 rlogs, all sha256 MATCH, promoted.
- Findings ([docs/findings/2026-10-04-g70-tune-0x484-first-drive.md](docs/findings/2026-10-04-g70-tune-0x484-first-drive.md)):
  - **Every tune criterion met.** Curve actual/desired 1.07 → 1.007. Integrator opposing feedforward 71–100% → 58%. 0.5–3 Hz error share above 25 m/s 0.54–0.70 → 0.28. Mean error 0.064 → 0.058. No steer faults. torqued now estimates ~4.2 (can apply it itself when valid). The slow (~0.1 Hz) lane wander is unchanged, which suggests the path/planner level (hypothesis).
  - 0x484: the camera still raises its hands-off state internally, but it is no longer forwarded. No relay malfunction (real panda and replay).
  - New: a sticky `interruptRateCan2` panda fault from a ~3 s startup error burst on bus 1 (unused CAN-FD network) while still in elm327; never repeats while driving. Present on both new-firmware routes, absent before. Cause unknown; no control effect observed. Watching.
- User confirmed: no dashboard "grasp not detected" warning on the drive after the change. Pushed `16d280c..8786028` (user-approved).
- Next task (user decision): a fresh session investigates the slow (~0.1 Hz) lane drift. Session 3 closed with handoff/kickoff `docs/sessions/2026-10-04-s3-drives-tune-0x484-*`. QA: focused review done for this round's code; two-round QA not performed. Token usage reporting not available.
- Pushed `8786028..3d0828f` (user-approved). Deleted staging folders `temporary/device-pull-20261004{,b,c}` (~7.1 GB, user-approved) after re-verifying all 168 files against `recordings/`. Device manifests moved to `E:\DragalPilot\logs\device-pull-20261004*.remote.sha256`; provenance pointers updated.

## 2026-10-04: Session 4, lane-drift investigation (rlogs only)

- Workspace confirmed:
  - outer `main` = `origin/main` @ `3d0828f`, clean;
  - `sunnypilot/` `dragal/custom` @ `82f58a9a8c`, clean;
  - WSL clones `82f58a9`/`74a0adc`, clean;
  - data root UniqueId OK, write probe OK, ~257.5 GB free.
- No device access.
- Findings ([docs/findings/2026-10-04-g70-lane-drift.md](docs/findings/2026-10-04-g70-lane-drift.md)):
  - **Model:** no downloaded bundle. Stock `modeld` runs the built-in default model (`mici`, no chestnut).
  - **Calibration:** stable (pitch ~1.2°, yaw ~−1.1°, height 1.20 m).
  - **Source fact:** `CameraOffset` and `PlanplusControl` are read only by `modeld_v2`, so they have no effect in this configuration.
  - **Signs (GPS-checked):** positive `desiredCurvature` = right turn; model y is right-positive.
  - **Correction:** the "~0.1 Hz" wander was the lower edge of the search band. The lane-offset spectrum has no peak.
  - Road curvature explains 64–82% of the offset variance. The car sits ~0.25–0.4 m toward the inside of a 1 km curve, plus a static ~0.15–0.19 m left bias of the device.
  - The motion is real (the lane lines move together, kinematically consistent), and the model plans it.
  - The car executes the plan: curvature tracking gain 1.02–1.08, phase within ±2.5° at 0.05–0.25 Hz.
  - Hypothesis: the model's path choice (curve-cutting), not the controller.
- New scripts: `E:\DragalPilot\scratch\wsl\{model_calib_identity,lane_drift_extract,lane_drift,lane_drift_spectrum,sign_check_gps}.py`. Outputs in `E:\DragalPilot\analysis\g70-lane-drift-20261004\`.
- No code changes. QA: not applicable (analysis only).
- Options for the user: a manual reference drive, measure the device mount offset, or a model-choice proposal. Controller changes are not indicated for this symptom.
- User input:
  - The drift is unusual and noticeable, and worst in slow stop-and-go traffic. The user will record engaged and manual logs there.
  - The device is mounted at the windshield centre (±3 mm).
  - Stay on the default model for now.
- Model list from the device's cache (77 bundles): none brand-specific. The web search found no Hyundai-tuned model.
- Existing data has only ~155 s engaged below 10 m/s, and the lane lines are rarely confident there. The user asked about calming the curve-inside push downstream of the model; the answer and options were given in chat, with no change made.
- 25–30 mph vs highway, from today's logs:
  - Only 54 s engaged at 25–30 mph, all in brief passes (≤ 17 s windows); 8 s left after the clean-data filters on the new tune.
  - Fast band (0.3–3 Hz): no more oscillation at low speed than on the highway (sway 0.19 vs 1.07 cm).
  - Slow band (< 0.3 Hz): can't be measured from these passes.
  - Needs a dedicated low-speed drive (engaged + manual).
- `torqued` validity (source facts + bucket reconstruction, which matches the logged totals within 0.2%):
  - Total points are sufficient. The limit is the outermost negative-torque bucket: 23/100, filling at ~49 per engaged highway hour, so ~1.5–2 more hours of similar driving above 34 mph (road-dependent).
  - Once valid, it moves latAccelFactor 4.0 → ~4.2 gradually (time constant ~4–20 min).
  - Below 15 m/s it learns nothing.
- User decisions and standing authorizations (saved to memory):
  - Pull and analyze all comma 4 videos at any time (the CLAUDE.md §6 SSH, IP and state mechanics still apply).
  - Install helpful tools, dependencies and local vision models on the host or WSL (data on E:; the device is not covered).
  - The conflict with CLAUDE.md §0.3 was flagged to the user.
- Low-speed drive protocol written into the lane-drift findings: a curvy 30–35 mph road first, then stop-and-go, then a curvy 45–55 mph road; engaged then manual on the same stretch.
- Wrote handoff `docs/sessions/2026-10-04-s4-lane-drift-handoff.md` and an optional kickoff for a video lane-position check (`2026-10-04-s4-video-lane-check-kickoff.md`). QA: not applicable (analysis only). Token usage reporting not available.
- The user reported the low-speed drives done. Pushed outer `main` `3d0828f..20f4242` (session 3's final commits `c9bbd13` and `20f4242`, doc-only, made at 12:50 after this session's start snapshot; pushed together with this request and inspected after the push) plus this session's docs commit (user-approved).
- Added kickoff `docs/sessions/2026-10-04-s4-lowspeed-drives-kickoff.md` and set the order:
  1. The low-speed session runs first and does the single device pull: the new drives' rlogs + videos, plus videos of routes 3, 4, 8, 9.
  2. The video lane-check session starts after that pull and runs offline in parallel.
  - Both sessions follow shared-file and commit etiquette.

## 2026-10-04: Session 4b, low-speed drives (pull and analysis)

- Workspace confirmed:
  - outer `main` = `origin/main` @ `6afe57e`, clean;
  - `sunnypilot/` `dragal/custom` @ `82f58a9a8c`, clean;
  - data root UniqueId OK, write probe OK, ~265 GB free;
  - no local ssh/scp processes.
- **Device pull** (user-confirmed: `.104`, not driving, indoors, no other SSH session). One read-only SSH connection, 18:49:57Z–18:56:09Z. Listing, on-device sha256 and the tar stream all ran in that connection (`IsOffroad=1` checked by the script). Script: `E:\DragalPilot\scratch\device\pull_lowspeed_20261004.sh`; log: `E:\DragalPilot\logs\device-pull-20261004d.log`.
  - New routes `0000000a`–`0000000e`: rlog + fcamera + ecamera.
  - Videos (fcamera/ecamera) for routes 3, 4, 8, 9. All of them were still on the device. Segment 9 of route 4 and segment 4 of route 9 are 0-byte files, kept as received.
  - 258 files, 7.88 GB: all sha256 MATCH after extraction and after promotion (move). No connection is open.
  - Promoted to `recordings/2026/10/04/` with provenance:
    - `13-51-50__0000000a`, `14-04-39__0000000b` (engaged);
    - `14-16-31__0000000c` (manual, openpilot on);
    - `14-28-03__0000000e` (manual, `OpenpilotEnabledToggle=0`, so dashcam mode / `noOutput` by design, card.py L133–138).
  - `0000000d` (8 s, no GPS fix, unsynced clock) is in `recordings/undated/`, bounded to 14:27:22–14:28:04 EDT.
  - The staging folder `temporary/device-pull-20261004d/` still holds `pull.tar` (7.9 GB duplicate). It will be deleted only with user approval.
- Analysis ([docs/findings/2026-10-04-g70-lowspeed-drives.md](docs/findings/2026-10-04-g70-lowspeed-drives.md)). By GPS, the four drives cover the same loop: engaged `0a`/`0b`, manual `0c`/`0e`. Sections: 25–30 mph without confident lane lines; 30–35 mph with lines; 35–55 mph; highway.
  - **Controller at 25–35 mph:** it follows the model's plan in the slow band (gain 0.95–0.97, phase −7°, coherence 0.99). The fast-band sway is within the range of the manual runs. There's no sign of low-speed oscillation from the higher KP.
  - **Slow-band path difference** (lane-line independent, odometer + GPS aligned):
    - With lane lines, and on the highway, engaged differs from the human no more than the two human runs differ from each other.
    - At 25–30 mph without lines, it differs 1.06–2.0× more. The two engaged runs agree closely (0.075 m), so this is a repeatable model path choice.
    - The largest difference is 0.4–0.7 m further left than the human, where a left-turn bay opens on a road with no right edge line (video context, approximate alignment).
    - There is no extra curve-cutting relative to the human at low speed.
  - Stop-and-go behind a lead is essentially absent from the data, so the main complaint is still not covered.
  - Where lines are confident, the human sits 5–8 cm left of centre and engaged −4…+1 cm. The curve shift vs a human is inconclusive (too little data).
  - `torqued`: still not valid (calPerc 70). The limiting bucket is at 38/100, so roughly 1.3 h more highway driving.
  - Bus-1 start-up burst: on every route since the firmware change. The sticky `interruptRateCan2` bit is set on some boots only (0c, 0d→0e), depending on the peak rate.
  - Route 0b's safety-replay "blocked" count is a replay artifact: the real panda blocked 0 in Hyundai mode.
  - No steer faults; CPU within baseline.
- Scripts: `E:\DragalPilot\scratch\wsl\`.
  - New: `lowspeed_timeline.py`, `lowspeed_drives.py`, `s4b_*.py`.
  - `lane_drift_extract.py` gained lead and steer-torque fields; the old version is kept as `.session4a.py.bak`.
  - Outputs: `E:\DragalPilot\analysis\g70-lowspeed-20261004\`. Logs: `E:\DragalPilot\logs\s4b-*.log`.
- No code or device changes. QA: not applicable (analysis only). Recommendation: no software change. Next data: stop-and-go engaged + manual, and the user's description of where the swing is felt.
- **Follow-up, the user's weave** (~3 s per cycle, the wheel visibly moves, a few inches, occasional, no specific places). It matches a steering-loop effect at 0.3–0.6 Hz, not the slow path difference. Analysis (`s4b_loop_xfer.py`, `s4b_weave.py`):
  - In 0.3–0.6 Hz, the car's motion is 1.05–1.9× the requested lateral accel, lagging 24–48°, at all speeds, before and after the tune. Two links contribute:
    - controller/EPS 0.96–1.38×;
    - vehicle yaw vs the steering-angle model 1.04–1.35×.
  - The control-error spectrum peaks at 0.30–0.40 Hz on route 8 and on 0a/0b above 35 mph.
  - The tune fixed only the low-frequency over-torque.
  - Source fact: V0's error = current desired − measurement, so it contains the actuator delay (`latcontrol_torque_v0.py` L79–92). Upstream v1 uses the delayed setpoint.
  - The `EnforceTorqueControl` toggle that selects v1 also changes the torque tune and `torqued` behaviour.
  - Hypothesis: a lightly damped steering loop.
  - The earlier "no software change" recommendation is superseded for the weave.
  - Proposed: offline plant identification + closed-loop simulation (V0 / V0 with a delay-free error / v1) with criteria, before any device change. Not started; user decision.
- Before a user-requested VM reboot (~15:45 EDT):
  - No background processes were running; no SSH connection is open.
  - Wrote handoff/kickoff `docs/sessions/2026-10-04-s4b-lowspeed-weave-*` and updated the sessions index.
  - Docs are uncommitted, pending the user's decision. QA: not applicable (analysis only). Token usage reporting not available.

## 2026-10-04: Session 5, video check of the lane-position findings (parallel to 4b)

- Workspace confirmed at start (`main` @ `6afe57e`, `sunnypilot/` `dragal/custom` @ `82f58a9a8c` clean, data root UniqueId OK) and again after the user's VM reboot. The VM was resized to 6 vCPU / 32 GB; WSL now sees 6 CPUs and ~16 GB (default, no `.wslconfig`). No device access.
- Videos: routes 6/7 from session 3; route 8 from session 4b's pull (`device-pull-20261004d`, all sha256 MATCH, promoted by 4b).
- Frame alignment verified: `modelV2.frameId` → `narrowRoadEncodeIdx` → `fcamera.hevc` frame. 1200/1200 per segment; every model frame on routes 4 and 6–9 maps.
- New classical lane-marking measurement, independent of the model: bird's-eye ridge filter + joint parallel-line fit, using the pinned `mici`/os04c10 intrinsics and the logged calibration.
  - A hand check on random frames found a concrete-seam false detection (v1) → seam suppression (v2), and everything was re-run.
  - v2 hand check: stripe-centre error RMS ≈ 1.3 cm, max 2.6 cm.
- Findings ([docs/findings/2026-10-04-g70-video-lane-check.md](docs/findings/2026-10-04-g70-video-lane-check.md)), routes 6/7/8, eligible highway frames:
  - Lane centre at 12 m: video − model **+0.4 to +0.7 cm**.
  - Device **0.14–0.20 m left** of centre on straights, by both methods.
  - Curve-inside shift confirmed: at x = 0 vs Kalman curvature, video 0.40/0.39/0.23 vs model 0.40/0.37/0.24 m per 1/1000 m.
  - Slow lane-position variation seen by both methods (correlation 0.90–0.97, lag 0).
  - The model draws its lines 6–9 cm inboard of the paint centres on both sides (its lane is 0.14–0.16 m narrower). The centre is barely affected.
  - Conclusion: the bias and curve shift are real relative to the paint, i.e. the model's path choice, not perception. The camera and calibration are shared with the model, so the camera's lateral position in the car is not checked.
- The 24 engaged low-speed windows (routes 4, 6–9), described from video:
  - intersections, turns, turn-bay openings and unmarked residential streets; none is stop-and-go;
  - both lines confident < 50% of the time in 11 of 24;
  - with a close lead and weak lines, the model's lines bend toward the lead (observation).
- Tools: a separate WSL venv `~/venvs/vid` (OpenCV 5.0.0, numpy 2.5.3, scipy 1.18.1, matplotlib; the checkout `.venv` is untouched). Scripts `E:\DragalPilot\scratch\wsl\vid\`, outputs `E:\DragalPilot\analysis\g70-video-lane-20261004\`, logs `E:\DragalPilot\logs\vid-*.log`.
- No code or device changes. QA: not applicable (analysis only). Handoff/kickoff `docs/sessions/2026-10-04-s5-video-lane-check-*` (the kickoff is an optional follow-up; 4b's remains the main thread). Token usage reporting not available.

## 2026-10-04: Session 6, offline weave simulation (after the session-4b reboot)

- Workspace confirmed:
  - outer `main` @ `6afe57e` with the uncommitted 4b docs;
  - `sunnypilot/` `dragal/custom` @ `82f58a9a8c`, clean; WSL clone the same, clean;
  - E: UniqueId OK, write probe OK, 248 GB free;
  - no SSH processes.
  - The VM now has 6 vCPU / 32 GB; WSL gets 6 CPUs / ~15 GB by default, so no `.wslconfig` change was needed.
- **User decisions:** commit and push the 4b docs (done: `c0b25c1`); delete the duplicate `temporary/device-pull-20261004d/pull.tar` (done: 7.88 GB removed with the empty segment folders, small logs/manifests kept, logged in `logs/promote-20261004d.log`); run the offline weave simulation.
- The video lane-check session (session 5) ran in parallel and committed `d7fd6b3` locally. This session did not touch its files.
- **Offline weave simulation** ([docs/findings/2026-10-04-g70-weave-sim.md](docs/findings/2026-10-04-g70-weave-sim.md)). No device access.
  - **Harness:**
    - The checkout's own `LatControlTorqueV0` and upstream `LatControlTorque` (v1) run on x86 with the inactive sunnypilot extension stubbed. "v0e" is V0 with its one setpoint line changed.
    - The source replay reproduces the logged controller (setpoint exact, carOutput exact on 81–95% of cycles).
    - The fast re-implementation equals the source classes (≤ 6e-8).
    - Timing found in the logs: the command of cycle k is the carOutput of cycle k+1.
  - **Plant:** torque → steering-angle lateral accel, identified per speed band on routes 8/0a/0b and held out on 6/7 (VAF 0.91–0.95 held out). It is overdamped, with a 0.2–0.4 Hz corner, 0.02–0.17 s delay and friction. Its dynamic gain is 1.21–1.29× latAccelFactor 4.0 at 35+ mph and 0.89× at 20–35 mph.
  - **Model check:** at 35+ mph, simulated V0 matches the logged A band gain within ~±0.15 and ~13°, and reproduces the old → new tune drop. At 20–35 mph it misses the 0.4–0.6 Hz gain.
  - **Result:**
    - V0 with `setpoint = expected` does not reduce the 0.3–0.6 Hz gain (−0.10 to +0.03), adds 11–21° of lag, and fails the criteria in every band.
    - Upstream v1 is no better.
    - **No device change proposed.**
    - The model points instead to a feedforward-scale/plant-gain mismatch at 35+ mph plus the plant's lag (hypothesis). Matching it (exploratory `v0k`) cut the band gain by 0.07–0.15, but C stays above 1.2 because the vehicle link alone is 1.21–1.34.
    - The low-speed impression is still unexplained.
- Scripts `E:\DragalPilot\scratch\wsl\s5\`, outputs `E:\DragalPilot\analysis\g70-weave-sim-20261004\`, logs `E:\DragalPilot\logs\s5-*.log`.
- No code or device changes. QA: not applicable (analysis only). Token usage reporting not available.

## 2026-10-04: Session 7, video weave-band check and speed-dependent latAccelFactor scale (offline)

- **Workspace confirmed:**
  - outer `main` = `origin/main` @ `3f2c2ca`, clean;
  - `sunnypilot/` `dragal/custom` @ `82f58a9a8c`, clean; WSL clone the same, clean (6 CPU / ~15 GB);
  - E: UniqueId OK, write probe OK, 256 GB free;
  - no SSH processes. No device access this session.
- **Video weave band** (user asked whether the video results change the recommendations): see the follow-up section in [docs/findings/2026-10-04-g70-video-lane-check.md](docs/findings/2026-10-04-g70-video-lane-check.md).
  - The session 5 "slow variation" metric did not isolate the weave band.
  - A band-limited check on its outputs confirms 0.2–0.4 Hz lane-position motion at highway speed independently of the model: coherence 0.72–0.96, gain 0.96–1.07, phase ≤ 4°, 0.2–0.6 Hz std 2.5–3.2 cm.
  - The recommendation stayed (c) more data first, sharpened toward stop-and-go and a request-vs-loop split. The model's lane lines bend toward a close lead when lines are weak (session 5 observation; one window re-viewed).
- **User decision:** while new drives are pending, assess option (b), a car-scoped speed-dependent latAccelFactor scale, offline.
- **Speed schedule assessment** ([docs/findings/2026-10-04-g70-laf-speed-schedule.md](docs/findings/2026-10-04-g70-laf-speed-schedule.md)). Question, candidate grid, data split, selection rule and criteria were pre-registered in the doc before any run.
  - **Source trace (`82f58a9a8c`):**
    - the scale changes feedforward, P and I in torque; friction torque and the torque limits stay unchanged;
    - V0's `torque_from_lateral_accel` call has no speed argument (implementation path open);
    - torqued overwrites latAccelFactor when `useParams`, within ±30% of 4.0.
  - **Data:**
    - routes 4 and 9 added to the simulation dataset (V0 replay exact on 89% / 92% of carOutput cycles);
    - held-out pool routes 6, 7 and 4; no held-out 20–35 mph runs exist.
  - **Selection** (routes 8 / 0a / 0b, 40-schedule grid): s = [0.9, 1.3, 1.1] at [12.5, 20, 29] m/s. Lag was the binding constraint.
  - **Held-out result:**
    - A at 0.3–0.6 Hz down 0.050–0.093, lag +1.4–3.2°, curve and error within limits;
    - 0.2–0.6 Hz motion only ~4–5% lower;
    - **fails item 6:** 20–35 mph synthetic step overshoot −1.0% → +0.1%, a pre-registered criterion kept as written;
    - not robust if torqued learns 4.47 (curve 0.946, error +25%).
  - torqued alone at 4.2 gives ~40% of the effect.
  - The K-matched diagnostic cuts more but adds 5–8° of lag.
  - **No implementation or device change proposed.**
- Scripts `E:\DragalPilot\scratch\wsl\s7\` and `...\vid\vid_weave_band.py`; outputs `E:\DragalPilot\analysis\g70-laf-sched-20261004\` and `...\g70-video-weave-band-20261004\`; logs `E:\DragalPilot\logs\s7-*`, `s5-s7-*`, `s5-replay-check-s7-*`, `vid-weave-band-*`.
- No code changes in `sunnypilot/`. QA: not applicable (analysis only). Token usage reporting not available.
- **Damping term and KP speed schedule** (user request after the latAccelFactor result; [docs/findings/2026-10-04-g70-damping-kp-schedule.md](docs/findings/2026-10-04-g70-damping-kp-schedule.md)). Pre-registered before any run.
  - **New in the pre-registration:**
    - command-smoothness criterion 8: 1–10 Hz command RMS, rate-limit binding;
    - step criterion 6 restated as "overshoot ≤ V0 + 1 point", declared up front; the latAccelFactor result is not re-scored.
  - **Source:**
    - V0 passes the 1.2 Hz-filtered measured lat-accel rate to the PID with KD = 0;
    - KD and KP_INTERP are module constants (car scoping needs plumbing);
    - the rate state is stale at engagement.
  - **Harness:** the fast D/KP variants match the source V0 class with its PID rebuilt from the variant tables (≤ 5.5e-8, output identical; routes 0b and 7).
  - **Selection** (routes 8 / 0a / 0b):
    - D: 3/48 eligible, choice [0, 0.05];
    - KP: 39/124 eligible, choice ×[1.0, 1.0, 0.85] at 10 / 15 / 30 m/s.
    - Larger changes fail on lag, error, low-speed curve, or rate-limit binding.
  - **Held-out** (routes 6 / 7 / 4): D, KP and their combination all **fail criterion 1** (ΔA only −0.005 to −0.083) and pass 2–8.
  - **D replay:** engagement kick up to 3.5–4.6 m/s² at KD 0.75; noisy (p99 0.4–1.6 m/s²).
  - **Conclusion (model):** across the latAccelFactor-scale, D and KP families, the highway weave can be cut by at most ~4–5% within the lag and tracking limits. **No implementation or device change proposed.** Low-speed remains a data question.
  - Scripts `E:\DragalPilot\scratch\wsl\s8\`, outputs `E:\DragalPilot\analysis\g70-damping-kp-20261004\`, logs `s5-s8-*`, `s8-*`.
  - A scorer bug (both error definitions under one key) was fixed and rescored; no verdict changed.
- **Stop-and-go analysis prepared, hands-on-wheel input defined** (user request; [docs/findings/2026-10-04-g70-stop-and-go-plan.md](docs/findings/2026-10-04-g70-stop-and-go-plan.md)). Written before any new drive.
  - **Plan contents:**
    - drive protocol D1–D4 (stop-and-go engaged and manual, steady 20–35 mph, optional highway for torqued);
    - pipeline;
    - signal and episode definitions, all curvature- and angle-based so they work at low speed;
    - metrics;
    - decision rules D1–D5, thresholds provisional and changeable by the user before the data arrives.
  - **Hands models defined:** M3a (exogenous column torque), M3b (hands-light vs hands-firm dynamics), M3c (command → EPS torque → steering), with acceptance criteria.
  - **Source facts:** `steeringTorque` = MDPS12 `CR_Mdps_StrColTq` (raw counts; Nm scale unverified), `steeringTorqueEps` = `CR_Mdps_OutTq`; `controlsState.curvature` is from the steering angle; manual `desiredCurvature` = current curvature, so the plan is taken from `modelV2.action`.
  - **Tool:** `sng_analyze.py`, dry-run on routes 4, 6–9, 0a, 0b, 0c, 0e. The lane extracts of routes 4 and 6–9 were re-made with lead fields into a new folder.
    - The dry run found four design issues, amended before any new data (A1 standstill in SNG spectra, A2 two-sided lag profile and a new D5, A3 hands coherence ≠ cause, A4 SNG must move). It also found a one-cycle alignment bug (fixed).
    - The existing data has no engaged stop-and-go episodes. At 20–35 mph: D1 no (0.78, CI 0.58–1.10), the plan and the steering move together whoever steers, and the EPS delivers the command (coherence 0.92).
  - **Hands feasibility:** column torque is light (|h| > 50 counts 1–5%) and leads the steering motion by 56–131°, a reaction signature. Its coherence with the session 6 plant residual is only 0.03–0.36, so M3a alone is unlikely to close the low-speed model gap. The M3b split is inconclusive (narrow hands range, few low-speed runs).
  - Scripts `E:\DragalPilot\scratch\wsl\sng\`, outputs `E:\DragalPilot\analysis\g70-sng-prep-20261004\`, logs `sng-*`.
- **Project rule added (user, 2026-10-04):** every rlog pull also pulls both road-camera videos (`fcamera`, `ecamera`) for the same routes and segments, in the same connection, organized under the same route folder; missing videos are recorded as gaps. Added to CLAUDE.md §3 and `docs/local-storage.md` (Recording rules).
  - The user had asked for this in session 4. It was saved only as a memory permission, never as a rule.
  - The stop-and-go plan's "narrow video only for flagged episodes" was corrected to match.
  - Auto-memory updated to point to the rule.
- **Video pull for routes 0, 1, 2** (user-authorized; device status user-confirmed: `192.168.98.104`, inside, not active, no other SSH session).
  - One read-only SSH connection at 2026-10-04T21:44:53Z. The script checked `IsOffroad=1` / `IsEngaged=0`; `GitCommit=82f58a9a8c`; no routes newer than 0e on the device.
  - 12 files (fcamera + ecamera), 309 MB. sha256 computed on the device; all MATCH after extraction and after promotion by move (`logs/promote-20261004s7.log`).
  - **Gaps:** route 1 segment 3 videos are 0 bytes on the device; route 0 segment 1 has no video files. Both are recorded in each route's `metadata/PROVENANCE.md`.
  - Every local route now has rlogs + both road videos for every segment that has them on the device.
  - The staging folder `temporary/device-pull-20261004s7/` keeps `pull.tar` (309 MB duplicate) and the manifests; the tar will be deleted only with user approval.
  - Script: `scratch/device/pull_videos_r012_20261004s7.sh`.
- Handoff and kickoff: `docs/sessions/2026-10-04-s7-tuning-sng-prep-*`. Token usage reporting not available. QA: not applicable (analysis, docs and a read-only pull; no code changes).

## 2026-10-05: Session 8, new drives pulled, regimes classified, stop-and-go rules run

- **Workspace confirmed:**
  - outer `main` = `origin/main` @ `606c36b`, clean;
  - `sunnypilot/` `dragal/custom` @ `82f58a9a8c`, clean; WSL clone the same, clean;
  - E: UniqueId OK, write probe OK, 255 GB free.
- **User decisions:**
  - new drives were done by the user's partner, so their coverage was classified from the data;
  - D-rule thresholds kept as written (decided before the data);
  - pull authorized;
  - delete the session 7 `pull.tar`.
- **Project rule added (user, 2026-10-05):** unneeded files may be deleted once they are no longer useful. Added to CLAUDE.md §3 and `docs/local-storage.md` (Cleanup): verified duplicates, superseded temp/scratch; never promoted recordings or the only copy; small manifests kept; data deletions noted here.
- **Deleted under that rule:**
  - `temporary/device-pull-20261004s7/pull.tar` (309 MB, user-approved);
  - `temporary/device-pull-20261003/rlogs.tar` and its 7 staged rlogs (69 MB). Each was sha256-identical to its promoted copy first.
  - `temporary/device-pull-20261005s8/pull.tar` (11.4 GB) after the promotion below.
  - Manifests and logs kept.
- **Device pull** (user-confirmed: `192.168.98.104`, indoors, not in the car, no SSH sessions):
  - one read-only SSH connection 2026-10-05T22:35:38Z–22:44:52Z; the script confirmed `IsOffroad=1`, `IsEngaged=0`, `GitCommit=82f58a9a8c`, `RecordFront=0`;
  - 15 new routes `0000000f`–`0000001d`: rlog + fcamera + ecamera for every segment, 420 files, 11.4 GB;
  - all sha256 MATCH after extraction and after promotion by move (`logs/promote-20261005s8.log`);
  - folders by GPS start time into `recordings/2026/10/04/` and `/05/`, each with `metadata/PROVENANCE.md`.
  - **Gap:** route `00000012` segment 8 is 0 bytes on the device (rlog and both videos).
  - No device changes.
- **Analysis** ([docs/findings/2026-10-05-g70-sng-drives.md](docs/findings/2026-10-05-g70-sng-drives.md)):
  - **Coverage against the protocol:**
    - D4 highway: ~71 min engaged above 34 mph, well covered;
    - D1 engaged stop-and-go: 2 episodes, 98 s;
    - D2 manual stop-and-go: 4 episodes, 204 s, in different scenes from D1;
    - D3 steady 20–35 mph: 126 s, one run ≥ 30 s.
  - **Stop-and-go:**
    - D1 and D5: insufficient data;
    - D2: not evaluated (gate not met);
    - D3 and D4: no.
    - In the two engaged episodes the wheel's weave-band motion (0.48°) is close to manual (0.42°). The car follows the plan's weave-band wiggles with gain 0.29.
    - Not demonstrated, not ruled out.
  - **Steady 20–35 mph, pooled with the session 7 routes:** D1 no (0.65, CI 0.47–0.91); D5 no.
  - **Learned state:**
    - torqued went valid on route `12` (latAccelFactor 3.80 → 3.69).
    - A 18 s `MOCK`-fingerprint route (`17`) then made torqued, paramsd and lagd all restart from defaults on the next drive. Confirmed in source: `card.py` `CarParamsPrevRoute`, the restore-key checks in `torqued.py` / `paramsd.py` / `lagd.py`.
    - torqued is at 59% again.
  - **Plant check:**
    - the session 6 plant holds on new held-out highway drives (A within ±0.18);
    - at 20–35 mph only 3 held-out chunks and one 41 s closed-loop run: the model still under-predicts above 0.4 Hz;
    - hands models not run (too little 20–35 mph data).
  - No software or device change proposed.
- **Script fix:** `scratch/wsl/drive_extract.py` crashed on the `MOCK` route's `pid` lateral tuning. It now reads torque tuning only when set.
- **New scripts:** `s8_regimes.py`, `run_s8_*.sh`, `scratch/device/pull_new_20261005s8.sh`, `scratch/promote_20261005s8.ps1`.
- **Outputs:** `analysis/g70-sng-20261005/`. Logs: `logs/s8-*`, `s5-s8-*`, `device-pull-20261005s8.*`.
- No code changes in `sunnypilot/`. QA: not applicable (analysis, docs, read-only pull). Token usage reporting not available.
- **Device errors investigated** (user request after the partner's report; [docs/findings/2026-10-05-g70-device-errors.md](docs/findings/2026-10-05-g70-device-errors.md)). Offline, from the pulled rlogs.
  - **soundd/micd:** both crash 31 s into routes `03`, `05`, `13`, `16`, `18`: 5 of 21 routes that start within 26 s of a cold boot, never later in a boot.
    - Cause: `get_stream failed after retry` (10 × 3 s, `soundd.py` L171).
    - The manager doesn't restart a crashed process while onroad (`process.py` L168–178), so `processNotRunning` blocks engagement or soft-disables ("TAKE CONTROL IMMEDIATELY", route `18` 06:41:01).
    - Upstream code, not our port. The root cause of the audio delay is a hypothesis.
  - **"Unsupported vehicle" (route `17`):** sunnypilot was re-enabled ~2 s after disabling. The 1 s offroad flip during the firmware query left 1 ECU response, giving `MOCK`/dashcam, which also reset torqued/paramsd/lagd. The earlier "CAN not up" guess was corrected in the drives doc.
  - **locationd (10-04, route `11`):** `locationdTemporaryError` for the whole route after gyro-vs-camera-odometry rejections at start-up. Why it didn't recover is not determined (filter bias not logged). Not found on 10-05.
  - **Grasp warning:** the only camera keep-hands-on-wheel escalation (`LFA_SysWarning` 5→6, 40 s) in all new routes is route `1a` 06:43:20–06:44:01, just before the bookmark at 06:44:07.
    - 0x484/0x485 were blocked, and no forwarded message showed a flag change.
    - Session 3's 0x484 confirmation only covered level 3 (`lfa_error`), so the fix was never tested against a hands-off escalation. Annotated in the 0x484 findings.
    - How the warning reached the cluster is open.
  - **Torque tune:** not overwritten. latAccelFactor 4.0, friction 0.07, steerRatio 14.1 are in source and in carParams on every G70 route. Only the learned layer was reset.
  - **Tools:** `s8_diag.py`, `s8_crash_dump.py`, `s8_uptime.py`, `s8_locationd_inputs.py`, `s8_gyro_bias.py`, `s8_bus_diff.py`, `run_s8_diag.sh`, `run_s8_crashscan.sh`, `run_s8_uptime.sh`, `run_s8_hands_scan.sh`. Outputs `analysis/g70-sng-20261005/diag/`; logs `s8-diag-*`, `s8-crashscan-*`, `s8-hands-scan-*`.
- **Project rule (user, 2026-10-05):** read-only pulls from the device are unrestricted in scope. Added to CLAUDE.md §6, with the other §6 rules unchanged; secrets stay on the data root. Memory updated.
- **Full device-log pull** (user-authorized; indoors, inactive, `.104`, no SSH sessions): inventory connection 23:40:57Z, pull connection 23:41:36–40Z.
  - 636 files / 25 MB (swaglogs, boot logs, crash logs, params, `/var/log`, plus command output); sha256 all MATCH.
  - Stored in the new `device-logs/` data-root folder (documented in `docs/local-storage.md`). Staging tar deleted under the cleanup rule.
- **Deeper analysis** (device-errors findings, follow-up section):
  - **Audio:** stream opens 19–29 s after a cold-boot start, otherwise crashes at ~31 s (5 of 18), versus <1 s later in a boot. Upstream already raised 7 → 10 retries for the same reason (#36415).
  - **Gyro:** the device's yaw bias is 0.026–0.039 rad/s, temperature-dependent, about the size of locationd's cross-check threshold. The filter starts at bias 0 every boot (`LocationFilterInitialState` is never written). Lock-out hypothesis supported, not proven.
  - **Route `1a`:** the slowdown was stock cruise braking for a cut-in at 06:44:03. The comma "TAKE CONTROL IMMEDIATELY" was at 06:41:01 (soundd), not during the grasp warning.
- **Follow-up 2** (user requests: boot timing, offline locationd replay, alert scan; findings section "Follow-up 2"):
  - **Boot:** the OS boot is consistent (manager at 10.6–14.9 s on all 31 boot logs). The audio path is the slow part (25–39 s after manager start). Crashes are the earliest soundd starts combined with slower audio.
  - **locationd replay:**
    - x86 filter build in `cache/x86-locationd/`; `libeigen3-dev` installed in WSL;
    - replay matches the device on normal routes (172/172 s, 176/176 s);
    - gyro-bias hypothesis **rejected** (threshold is ~0.3 rad/s after the ×10 std multiplier);
    - with the logged 16-sample burst injected, the replay matches route `11` 42/42 s: the counter decay needs ~100 s, so the error outlasted the 51 s route;
    - the burst's trigger is unexplained.
  - **Alert scan:** a full camera hands-off sequence (5→6 for 40 s) happened twice (routes 6 and `1a`). Both end with HDA cancel plus SCC11 `DriverAlertDisplay` = 3, which is forwarded to the car. That is the likely path of the cluster "grasp not detected" alert.
- **Audio fix (user decision: option B), implemented, not committed or deployed** ([docs/findings/2026-10-05-soundd-audio-gate.md](docs/findings/2026-10-05-soundd-audio-gate.md)):
  - soundd/micd retry 10 → 30 × 3 s;
  - a new `/dev/shm` readiness marker (soundd PID);
  - selfdrived raises `processNotRunning` until it matches ("soundd (audio starting)"), latched, 10 Hz, bypassed in REPLAY/SIMULATION;
  - `selfdriveInitializing` deliberately not used, because `card.py` gates CAN output on it.
  - **Tests:** new x86 harness (`cache/x86-openpilot/`); baseline 47/47 OK; candidate 80/80 OK; ruff/codespell clean; 7/7 mutations caught.
  - **Focused adversarial review:** no blockers/majors; minor/info findings fixed (alert callback no longer reads the marker; corrupt-marker and temp-leak handling; clear on start; extra tests).
  - **Deployment proposal** written ([docs/proposals/2026-10-05-soundd-audio-gate-deploy.md](docs/proposals/2026-10-05-soundd-audio-gate-deploy.md)); awaiting approval.
- **Gyro:** deferred (user) unless it recurs.
- **Grasp-warning research** (device-errors findings, Follow-up 3):
  - **Correction:** route `1a`'s engagement was the cruise MAIN button (bit 256), not the LFA button.
  - The camera's hands-off escalation happens only while the car's own LFA is on: 1,986 level-5/6 frames with the icon on vs 0 with it off (~9,900 s engaged with it off).
  - **Recommended next:** a supervised test with the car's own LFA switched off in its settings.
  - **Rejected:** spoofing hands-on torque and filtering main to the camera. Replacing SCC11 was later assessed as not advisable (Follow-up 4); it had wrongly been listed as excluded by the user.
- **WSL tooling:** apt `libzmq3-dev`, and the x86 builds of params/msgq/visionipc (test-only, data root).
- **2024 G70 owner's manual** (Genesis web manual IK/2024; pages saved in `scratch/manual-g70/`):
  - LFA has **no** settings toggle (button-only), which confirms the partner.
  - HDA can be deselected under Setup > Vehicle > Driver Assistance > Driving Convenience > Highway Driving Assist.
  - The Driving Assist button = Smart Cruise (our `mainCruise`).
  - The HDA hands-off chain ends with "HDA system canceled" and then the **Driving Speed Limit**, "Driver's grasp not detected. Driving speed will be limited" (decelerates toward 40 mph; cancelled by grabbing the wheel). This matches the partner's report and route `1a`; SCC11 `DriverAlertDisplay` = 3 is most likely that message.
  - The route `1a` braking is most consistent with the cut-in; the speed limit was cancelled by the wheel grab.
  - **Proposed workflow:** deselect HDA; engage with the Driving Assist button; don't press the Lane Driving Assist button. Needs a supervised test plus logs.
  - **Replacing SCC11:** assessed as not advisable (new longitudinal failure mode; would only hide the message while the car still slows; widens the safety TX allowlist). Earlier listed as "excluded by the user"; that was my framing, corrected.
- **Parallel car LFA vs sunnypilot (user question; Follow-up 5):**
  - On route `1a` the car's own LFA ran in parallel for 63 s with large, mostly left requests, sometimes opposite to sunnypilot's.
  - The panda blocked all 9,976 camera LKAS11 frames (0 on the car side). The MDPS followed sunnypilot (correlation 0.96 vs 0.40).
  - **No actuator conflict.** The real interaction is the car's hands-off/HDA chain acting through the forwarded cruise messages.
- **Audio fix committed** on `dragal/custom` as `c027a92857` (local, user-approved "commit / deploy"); 80/80 tests at that revision.
  - Bundle sha256 `a8accee3…4158`; WSL dry-run install and rollback OK (`deploy/audio-gate-20261005/`).
  - **Device install not run yet:** the address and inactive state must be reconfirmed (CLAUDE.md §6), and the reboot needs separate authorization.
  - WSL test clone moved to `c027a92857`, clean.
- **User decision:** restore torqued to its end-of-route-`0x16` state in a new session.
  - Route `0x16`'s logged final state: calPerc 100, laf 3.688, friction 0.081, 7,723 points.
  - The points aren't in the rlogs, so they must be reconstructed by replaying `TorqueEstimator` over routes 8 to `0x16`.
- Handoff and kickoff: `docs/sessions/2026-10-05-s8-sng-errors-audio-*`. Token usage reporting not available.
- **QA:** audio fix focused review done; two-round QA not performed.

## 2026-10-05/06: Session 9, audio fix install, torqued reconstruction and restore

- Session start (~22:25 EDT): outer `main` @ `606c36b` = `origin/main` with the uncommitted session 8 docs; `dragal/custom` @ `c027a92857`, clean; WSL clone @ `c027a92857`, clean; `E:` volume UniqueId matches, write probe OK, ~243 GB free. Bundle sha256 re-verified (`a8accee3…4158`), and the bundle embedded in `install.sh` matches it.
- **Audio fix install** (user confirmed: address `192.168.98.104` unchanged, device inactive indoors, no other SSH session; one SSH connection, 02:31:53–02:31:55Z, log `E:\DragalPilot\logs\device-install-audio-gate-20261005-223151.log`):
  - pre-state: `IsOffroad=1`, `IsEngaged=0`, HEAD `82f58a9a8c`, clean, `DisableUpdates=1`, firmware file `206ea19c…`;
  - bundle sha256 matched, `git bundle verify` OK, fast-forward to **`c027a92857`**, clean tree, firmware file unchanged;
  - marker-read overhead on the device (inactive): 49 µs/read (missing file), 99 µs/read (small existing file). At 10 Hz for ≤ ~40 s per drive that is ≤ ~0.1% of one core, within the review's estimate (38–120 µs).
  - **No reboot yet** (needs separate authorization); the change is not active until the restart.
- **Reboot** (user: "Ok to restart"), 22:33 EDT: `precheck_reboot.sh` passed every check (offroad, HEAD `c027a92857`, clean, `DisableUpdates=1`, no staged update, firmware file `206ea19c…`); reboot issued 02:33:13Z (`logs/device-reboot-audio-gate-20261005-223311.log`).
- **Post-boot check** (read-only, 02:35:40Z; `logs/device-postboot-audio-gate-20261005-223537.log`): `GitCommit=c027a92857`, clean, offroad, `DisableUpdates=1`, no updater, firmware file unchanged. The audio fix is active from the next onroad start.
  - **Panda (observation):** the panda came up in bootstub; pandad recovered it and reflashed the unchanged image (expected signature `5b8d2b33…`) after 41 SPI retries, then connected. The session 8 swaglogs show the same sequence on at least two earlier boots, so it is existing behaviour, not caused by this change (`logs/device-postboot-pandad*-20261005-*.log`).
- SSH connections this session (all serialized, closed): install 02:31Z (write, authorized), reboot 02:33Z (authorized), post-boot 02:35Z and three pandad log reads 02:36–02:40Z (read-only).
- Pending: check drive (engage in the first ~40 s may show "Process Not Running: soundd (audio starting)") and a log pull afterwards.
- **Torqued reconstruction (offline, no device access)**, [findings](docs/findings/2026-10-06-g70-torqued-reconstruction.md). Data: `E:\DragalPilot\analysis\g70-torqued-restore-20261005\`. Scripts: `E:\DragalPilot\scratch\wsl\torqued\`.
  - **Inventory** (routes 8–0x16): all on `82f58a9a8c`, one restore key; route 0x0d didn't run torqued; route 8 starts empty; no points lost between routes.
  - **Replay** of the checkout's unmodified `torqued.main()`.
    - Criteria were fixed before comparing (`TOLERANCES.md`).
    - **v1 failed** (frame phase, message receipt timing).
    - **v2/v2b:** schedule locked to the logged publish times, plus a 0.7 ms receipt delay calibrated on route 8's first 400 s; disclosed as Amendment 1.
  - **v2b result:** passes calPerc, valid flags, decay (exact), filtered values (≤ 0.0016 laf), raw-fit statistics and cache timing. **Fails D1/C1 and the output count**: 7,722 vs 7,723 points (routes a–0x16 are a constant −1; the cause is borderline decisions in routes 8/9).
  - **Output:** `LiveTorqueParameters_end_route16_v2b.bin`, sha256 `2883e5da…`: valid, calPerc 100, laf 3.688 / friction 0.0808 / offset −0.072, decay 250. Restore check with the real restore path passes; a mismatched key or a missing PrevRoute means no restore.
  - **Focused adversarial review:** done; 2 major, 2 minor, 3 info.
    - **F3 fixed** (re-check on v2b).
    - **F2 check run, post-hoc:** on held-out routes 0x18–0x1d the harness reproduces 6,702 of the device's actual 7,003 points exactly, with the same full-set fit (laf 4.1242 vs 4.1239).
    - **F1 escalated:** the post-wipe cache is real device learning. Option B (merge) gives 8,665 points, laf 3.656 / offset −0.021 / friction 0.0846, against A's 3.616 / −0.096 / 0.0835.
  - **Restore proposal drafted** ([proposal](docs/proposals/2026-10-06-g70-torqued-restore.md); script template `E:\DragalPilot\deploy\torqued-restore-20261006\restore.template.sh`; not built, not dry-run, not run). **Awaiting the user's choice (A or B) and authorization.**
- **User decision: option A** (end of 0x16), with authorization to install and reboot if needed. B (merge) was my recommendation; the user chose A.
- **Restore on the device** (user confirmed `.104`, indoors, no SSH sessions):
  - **Attempt 1** (10:24:58Z) aborted before writing: plain `python3` over SSH lacks numpy.
  - A read-only check found the manager's interpreter `/usr/local/venv/bin/python`. The script was fixed and dry-run again.
  - **Attempt 2** (10:25:42–10:25:46Z): offroad, torqued not running, `c027a92857`, restore key OK; backups captured; payload `2883e5da…` written with `Params().put(block=True)`; readback equal (valid, calPerc 100, 7,722 points, laf 3.688). **No reboot** (not needed).
  - Logs: `logs/device-torqued-restore-20261006-062454.log` and `-062539.log`.
  - Backups: `deploy/torqued-restore-20261006/backup-device-20261006T102542Z/`. The previous device cache (7,003 post-wipe points) is preserved there and in the session 8 pull.
  - Pending: check drive + log pull.
- SSH connections (all serialized, closed): restore attempt 1 (write aborted), interpreter check (read-only), restore attempt 2 (write).
- Handoff and kickoff: `docs/sessions/2026-10-06-s9-audio-torqued-restore-*`. Token usage: ~270k (the total_tokens counter). **QA:** torqued reconstruction focused review done; two-round QA not performed for either change.

## 2026-10-06: Session 10, check drives for the audio fix and the torqued restore

- Session start (~22:20 EDT):
  - outer `main` @ `606c36b` = `origin/main`, with the uncommitted session 8 and 9 docs;
  - `dragal/custom` @ `c027a92857`, clean; WSL clone @ `c027a92857`, clean;
  - `E:` volume UniqueId matches, write probe OK, ~243 GB free.
- **Device pull** (user confirmed `.104`, indoors, inactive, no SSH sessions). One read-only SSH connection, 2026-10-07 02:24:57–02:31:55Z.
  - Script: `E:\DragalPilot\scratch\device\pull_all_20261006s10.sh`. Log: `logs/device-pull-20261006s10.log`.
  - Pre-state: `IsOffroad=1`, `IsEngaged=0`, `c027a92857`, `DisableUpdates=1`; only this session's sshd.
  - **Routes `0x1e`–`0x25`** (8 routes, 142 segments, 2026-10-06 06:34–20:48 EDT): rlog + fcamera + ecamera, 426 files. All sha256 MATCH after extraction and after promotion (`logs/promote-20261006s10.log`). Promoted to `recordings/2026/10/06/` with provenance.
    - Gap: route `0x21` segment 33 is 0 bytes for all three files (route end). Kept as received.
    - No driver video (`RecordFront=0`).
  - **Diagnostics** (swaglogs, boot and crash logs, params, `/var/log`, dmesg, journal, processes): 909 files in `device-logs/2026-10-06_s10_diag/`.
    - 902 match the device hashes at the final location (`final-verify.txt`).
    - 5 files the device was still writing during the pull differ: 2 ping-time params, `UptimeOffroad`, `syslog`, `auth.log`.
    - `tar` exit 2 for the root-only `var/log/btmp` and `var/log/private`, the same as in session 8.
  - Deleted the staging folder `temporary/device-pull-20261006s10` (11.9 GB tar + manifest copies) after the hash checks. The manifests are kept in `logs/` and `device-logs/`.
- **Audio fix (`c027a92857`): works as designed on all 8 drives.** Details in the [audio proposal](docs/proposals/2026-10-05-soundd-audio-gate-deploy.md) check-drive record.
  - Every boot logged "soundd stream started", "micd stream started" and "soundd audio stream ready". soundd took 7.2–31.3 s to open its stream.
  - No soundd/micd crash and no new crash files.
  - `processNotRunning` appears only in the first 11–31 s of each route.
  - One engage attempt at 14 s (route `0x23`) was refused with "soundd (audio starting)", as designed.
  - Route `0x21` needed 31.3 s, beyond the old ~30 s retry window. Whether alerts were audible is not in the logs.
- **Torqued restore: confirmed.** Details in the [restore proposal](docs/proposals/2026-10-06-g70-torqued-restore.md) check-drive record.
  - All 8 starts fingerprint `GENESIS_G70_2024`, and torqued logged "restored torque params from cache" on each.
  - The first message of `0x1e` equals the restored file: 7,722 points, valid, calPerc 100, decay 250, laf 3.688.
  - Learning continued: 8,576 points and laf 3.547 at the end of `0x25`, which matches the device's cache at the pull.
  - `CarParamsPersistent` changed only in the order of its `carFw` entries; the restore key is unchanged.
- **Other device-log observations** (all pre-existing):
  - No error-level swaglog message types that weren't in the session 8 logs.
  - The panda booted in bootstub and pandad reflashed it on the route `0x24` boot (also on the session 9 reboot and the current boot).
  - `interruptRateCan2` panda fault on `0x1f`, `0x20`, `0x21`, `0x25` (known since session 3).
  - locationd kalman resets after GPS position/orientation jumps (9 in total).
  - One 0.16 s "Touch Steering Wheel: No Face Detected" alert on `0x1e`.
- **Tools:** new scripts `scratch/wsl/sng/{s10_torqued_check,s10_swag_summary,s10_audio_rlog,s10_cp_diff,s10_old_valid}.py/.sh` and `run_s10.sh`. `drive_extract.py` and `s8_audio_timing.py` reused unchanged. Outputs in `analysis/g70-s10-checkdrive-20261006/`.
- No code changes, no device writes. QA: not applicable (verification of earlier deployments from logs).
- **Steering "twitch" investigation** (user clarification: the main complaint is a twitchy wheel making constant small corrections on straight roads, not only the weave). Details: [findings](docs/findings/2026-10-06-g70-steering-twitch.md).
  - **Inputs:**
    - the 4 device bookmarks (routes `0x22`, `0x23`);
    - the user's 5 phone wheel videos, copied unchanged from `C:\Videos` with sha256 into the routes' `videos/user-phone-wheel/` (`logs/user-wheel-videos-20261006s10.sha256`); the originals are left in place.
  - **Plan:** the analysis plan, definitions and attribution criteria were written before computing.
  - **Deviations, found while checking inputs:** `carState.yawRate` is 0 on this car, so straightness uses the curvature measured from the steering angle; the steering-rate signal is too coarse.
  - **Results:**
    - The twitch is a **hold-and-jump** wheel motion on straight highway: holds of 0.5–1.5 s, jumps of 0.3–0.6°, every 1.5–2 s.
    - **P and the friction-ramp term carry 75–83% of the command's 0.7–4 Hz variance**; the model's input jitter is unchanged across eras.
    - At highway speed after the torqued restore: jumps 19 → 30/min, reversals 16 → 27/min, fast angle RMS +48%. The proportional gain is +13% (friction 0.070 → 0.083, laf 4.0 → 3.63). The original port tune was about twice as twitchy.
    - Mechanism (stick-slip with the error-driven friction ramp) is a supported hypothesis, with no closed-loop test.
  - **Video** (background agent; coordinator checked the summary and a plot): wheel rotation measured relative to the dash, noise about 0.02–0.06°. The `0x22` clips match the logged angle in the fast band (r 0.49–0.90) and show the same hold-and-jump steps. The `0x23` clips are inconclusive (one too dark, one at the noise floor). `creationdate` is the clip start.
  - **Tools:** `scratch/wsl/sng/s10_{twitch,twitch_table,spectra_plot,window_plot,jumps,check_yaw}.py`, `run_s10_vid.sh`; `scratch/wsl/vidwheel/`. Outputs in `analysis/g70-twitch-20261006/`.
  - No code or device changes. Options listed for the user (findings §7).

## 2026-10-07: Session 10 (continued), root cause of the twitch: stick-slip model

- **User:** "Even pre-restore settings were twitchy. I want to find the root cause. Do #1 [offline stick-slip model] and expand the data you test to earlier routes as well." Plan pre-registered in [root-cause findings](docs/findings/2026-10-07-g70-twitch-root-cause.md) before computing; Amendments 1–3 recorded before their runs.
- **Data:** all engaged routes, eras E1–E4 (routes 4–`0x25`). Route `3` was re-extracted but has no lateral-active samples.
  - New dataset: the per-sample vehicle-model map from each route's carParams reproduces V0's logged measurement (p99 ≤ 0.004 m/s²).
  - Tool install: numba 0.68.0 into `~/venvs/vid` (standing authorization).
- **New observation (exploratory):** while engaged, the EPS output torque has sharp 20/40 Hz lines (a pulse about every 50 ms), and the column torque shows a 12–20 Hz hump. Absent in manual driving and at standstill; present in every era.
  - Raw-CAN folding: the pulse is not locked to MDPS12 frames, our LKAS11 sends or the 0x485 `LFAHDA_MFC` (20 Hz; `SEND_LFA` set). Frequency 19.92 Hz.
  - Source unresolved; timeboxed.
- **Step 1 (all eras, 55+ mph straight):** the same stick-slip everywhere, including the original port tune.
  - The wheel holds about 0.4° short of the controller's target while the command rises about 30 counts, then jumps 0.3–0.4° (a lateral step of about 0.15 m/s²).
  - The EPS output torque tracks the command during holds (within-hold correlation 0.87–0.91), so it is **mechanical static friction, not an EPS deadband**.
- **Step 2 (model):**
  - Open-loop fits (bounds widened, Amendment 1) **failed** the held-out check.
  - The closed-loop identification on E2+E3 (Amendment 2) **passes on held-out E1 and E4**: jumps within −9…+14%, hold within 0.08, T RMS within 5%, W within 7%, ordering E3 < E4 < E1 reproduced. Static friction ≈ 3× kinetic.
  - Numba loop bit-exact vs the Python reference.
- **Step 3 (ablations):** no single ingredient is necessary by the pre-registered rule.
  - Controller friction term off: −55/−57% jumps. Request smoothing: −68/−55%. KP halved: −26/−29%.
  - No dry friction makes it worse. The 20 Hz staircase and quantization are not implicated.
- **Root cause (model-supported, 55+ mph):** a stick-slip limit cycle from steering static friction × V0's error-driven friction-compensation ramp (plus P) × small fast jitter in the model's request. The parameters only set its strength, which explains why every era twitches.
- **Step 4 (candidates, Amendment 3 criteria):** none passes. Closest is C6 (friction ramp 0.3 → 1.0 + causal 2 Hz request filter): twitch −57/−58% jumps, −43/−41% T RMS, but mean tracking error +14/+23% (limit 20%), and E1's curve ratio is outside 0.95–1.04 (as is E1's baseline). Every twitch reduction costs a little tracking error (0.046 → 0.056 m/s² on E4).
- Scripts: `scratch/wsl/sng/s11_*.py`, `s10_canpulse*.py`, `s10_eps_*.py`. Data: `analysis/g70-twitch-rc-20261007/`.
- No code or device changes. QA: not applicable (analysis); a focused review of the model/harness has not been done.
- **User chose option 2** (mechanism-targeted candidates). Amendment 4 was pre-registered before running. Harness checks: defaults still bit-exact; option limit cases exact.
  - **One candidate passes all criteria: D2C4** = `steeringAngleDeadzoneDeg` 0.4° (the existing per-car friction deadzone) + a causal 2 Hz low-pass of desiredCurvature.
    - Held-out E1/E4: jumps −57/−52%, T RMS −42/−39%, W −9/−22%, mean error +14/+19.4% (limit 20%).
    - Curve ratio 1.061 / 1.027.
  - **Others fail:** D2 alone (−41/−37% jumps but T only −23/−21%); shifted deadzone D3 (E1 curve); request-change friction J1/J2/H1 (no help or worse); P deadzone P1 (error +37/+32%).
  - **Exploratory robustness** (plant ±30% friction, ±50% delay, ±20% stiffness): the D2C4 twitch reduction holds (jumps −47…−62%, T −37…−44%), but its tracking cost is +10…+24% (above 20% on E4 in 4 of 10 cases). So the tracking pass is marginal.
  - Source fact: torqued's restore key excludes the deadzone.
  - Nothing proposed for the device. Next: focused review of the model/harness, D2C4 step/curve-entry tests, M band, then a decision on an on-car A/B.
- **Session 10 closed** with a detailed handoff/kickoff `docs/sessions/2026-10-07-s10b-d2c4-validation-*` (user request).
  - It covers the 4 next steps: focused adversarial review → offline D2C4 checks → car-scoped implementation and full QA → on-car A/B with authorization.
  - It also defines how every analysis reports **wheel jitter, weaving and overall comfort** (comfort metrics from livePose/IMU and column torque, to be pre-registered).
  - The earlier s10 pair is kept as the mid-session record.
- **QA status:** no focused review of the session 10 analysis yet; two-round QA not performed for any change.
- **Usage:** no reliable cumulative figure (one compaction in this session).

## 2026-10-07: Session 11, D2C4 validation: step 1 (focused review) and step 2e/2f

- Session start (~11:18 EDT), from the [s10b kickoff](docs/sessions/2026-10-07-s10b-d2c4-validation-kickoff.md):
  - outer `main` @ `606c36b` = `origin/main` with the 22 uncommitted session 8–10 doc paths;
  - `dragal/custom` @ `c027a92857`, clean; WSL clone @ `c027a92857` (detached at FETCH_HEAD), clean; no WSL jobs;
  - `E:` UniqueId matches, write probe OK, 230 GB free. No device access this session.
- New findings doc: [D2C4 validation](docs/findings/2026-10-07-g70-d2c4-validation.md).
- **Step 1, focused adversarial review** of the session 10 model/harness (one new agent; code, source, data and the pre-registered criteria only). No blocker; 10 findings, all verified by the coordinator and agreed:
  - **Major:** D2C4's E4 tracking criterion depends on the θ0 window (+19.4/+20.6/+15.1% for 10/30/60 s; the plant was never identified in curves). E1/E4 were reused to design and choose the Amendment 4 candidates, so D2C4's pass is not an independent held-out confirmation. A7's jump change was a metric artefact.
  - **Fixed in the harness** (originals kept as `*.s10.py.bak`): `latAccelOffset` added to the controller port; the integrator starts from the logged value (source fact: V0 never resets its PID); A7 metrics on the 0.1° angle; micro-reversals and steering-proxy comfort metrics added; the Python reference gained independent D2/C4 paths.
  - **Checks:** production path vs Python reference bit-exact on 10 runs from all four eras × {V0, friction 0, D2, C4, D2C4}; Amendment 4 limit cases exact. Open-loop replay against the logged controller: the offset fix removes the offset residual (route `0x12` p50 6.4e-3 → 8.6e-5).
  - **Re-run on the fixed harness** (`analysis/g70-d2c4-20261007/rerun_v2/`): adequacy still passes on held-out E1/E4; ablation and Amendment 3 verdicts unchanged; A7 not implicated.
    - **D2C4 still passes the pre-registered criteria:** jumps −60/−50%, T −42/−37%, W −11/−20%, steering-proxy comfort −27…−54%.
    - But E4 tracking is +19.3% (limit 20%) and above 20% in 4 of 10 plant perturbations, so the pass is marginal and, by finding 2, not independent.
- **Step 2f (source check):** torqued, paramsd and lagd restore keys don't include `steeringAngleDeadzoneDeg`, so D2 keeps all learned state.
- **Step 2e, comfort and weaving log baselines** (Amendment 5, pre-registered before computing):
  - **Signals:** this revision logs `deviceMotion` (20 Hz), not livePose. The raw `accelerometer`/`gyroscope` (104 Hz) were extracted for all 23 engaged routes (`s12_imu_extract.py`, checkout venv): no drops, no gaps, time base equal to the existing extracts.
  - **Validity gate** (IMU vs steering-derived lateral accel, |r| ≥ 0.8): E1/E2 pass, **E3/E4 fail (0.78/0.77), so their IMU comfort numbers are invalid by the rule**.
    - Exploratory diagnostic: the IMU agrees with the gyro's v·yaw rate (r 0.85–0.91). The gate's reference contained V0's roll term and no vehicle lag.
  - **Readings:**
    - Steering-proxy comfort follows the jitter ordering (E1 > E4 > E2 ≈ E3).
    - The IMU is dominated by road input in the twitch band: step events about 200/min in every mode, coherence with steering 0.06–0.33 above 0.7 Hz. So a raw-IMU on-car comfort criterion would be insensitive.
    - The 20 Hz EPS line is engaged-only.
    - Lane-offset weave is 0.044–0.051 m RMS in every era.
- **Tool slip, no data affected:** the IMU runner was first started under Git Bash instead of WSL. It created only empty folders under `C:\Program Files\Git\mnt\e\DragalPilot\analysis\g70-d2c4-20261007\imu`, which the safety check would not let this session remove; left for the user.
- No code change in `sunnypilot/`, no device access. QA: focused review of the session 10 harness **done**; two-round QA not applicable yet (no product change).
- **User rule (2026-10-07): the VM is dedicated to this project**; analyses may use all its compute, memory and storage. Recorded in CLAUDE.md §8.
  - **Parallelized, with results bit-identical to the serial method:**
    - closed-loop identification: the optimizer stays serial (same search path), and each objective evaluation spreads its runs over 6 processes. Equal to the serial objective on 5 parameter vectors; about 3× faster per evaluation.
    - `s11_eval.py` twitch and tracking sweeps: one route per process. Byte-identical JSON to the serial v2 outputs.
    - `s11_robust.py`: one plant perturbation per process. Byte-identical.
    - The micro-reversal counter is now numba-compiled (equal to the Python original).
  - The E4-only identification for Amendment 6 was restarted in parallel. It was 5 minutes into the serial run and had written no output.
- **Amendment 6, swap validation** (user's choice at the step 1 boundary; pre-registered before running). A plant identified in closed loop on E4 only, then the frozen D2C4 tested on E2 and E3, which played no part in choosing it.
  - **Plant:** similar to the E2+E3 plant; adequacy passes on E2, E3 and E1.
  - **D2C4 on E2/E3:**
    - twitch and weave criteria pass: jumps −45/−52%, T −33/−41%, W −20/−25%;
    - reversals −56/−58%; steering-proxy comfort −23…−57%;
    - **tracking: E2 +21.0% fails the 20% limit**; E3 +19.6% passes.
  - Across plant perturbations the tracking cost is +16…+25%. It is systematic, about +0.01 m/s² mean error.
  - **Verdict: D2C4 fails the swap validation by the pre-registered rule (E2 tracking, by 1 point).** The twitch reduction replicates on independent data. Not carried to step 3 without the user's decision.
- Data inventory: lateral control was never active at a standstill (no engaged stop-and-go data). 35–55 mph straight-clean data is 0–286 s per era.
- **User decision:** accept D2C4's ~+20% mean-error cost as a recorded trade-off and test transients; also explore the CPU's advanced instruction sets for the tooling.
- **Amendment 7, transient tests** (pre-registered; E4 plant primary, independent E2/E3 jitter and curves):
  - **2a synthetic steps/sines:**
    - rise times and overshoot unchanged (the torque rate limit dominates);
    - inside steps with real request jitter, jumps −22…−66% and jerk −17…−65%;
    - **red flags:** R5, sine phase lag at 0.6 Hz +17…+19.5° (limit 15°; the 2 Hz filter alone adds 16.7°); R3, a 0.3 m/s² step at 75 mph settles slower (a ~0.03 m/s² residual inside the deadzone).
  - **2b logged curve entry/exit** (102 primary events):
    - peak error +16%, lag +0.09 s (both within bounds);
    - **mean in-window error +28% (red flag C3, limit 25%)**, consistent across θ0 windows, eras and plants;
    - jumps −20% and jerk −5% inside curves.
  - **Reading:** D2C4's tracking cost sits in transients: about 0.09 s of extra lag from the 2 Hz filter, plus a deadzone residual. Step 3 waits for the user.
- **CPU:** AMD Ryzen 9 9955HX (Zen 5), 6 logical CPUs, full AVX-512. Numba already targets `znver5`, but the generated loop is scalar (a sequential recurrence).
  - Profile of one objective evaluation: 70% closed loop (1.4 µs/sample), 14% jump/hold metric.
  - A background agent is testing bit-identical speed-ups (ring buffers, O(n) metrics), AVX-512 lane-batched simulation and integrator accuracy, in new `s13_*` files only.
- **User decision:** get D2C4 ready for installation once the device is available; next session tests milder variants. Separate install kickoff; project memory gets the CPU-instruction-set findings.
- **Step 3, implementation** (`dragal/custom`, local; on top of `c027a92857`):
  - **Commits:** `268040c361` (D2: `STEERING_ANGLE_DEADZONE_DEG = {GENESIS_G70_2024: 0.4}` in the Hyundai interface; C4: car-scoped 2 Hz `FirstOrderFilter` on `desired_curvature` in V0, updated every cycle, first-value init; 5 tests), `8593b66148` (float32 test tolerances), `66b22ef83f` (re-engagement test).
  - **Tests:**
    - 6/6 new tests pass;
    - mutation checks: the pre-change source fails 3 of 5; an active-only filter fails the re-engagement test;
    - 19 existing lateral tests OK; opendbc car suites OK (new runner `run_s11_car_tests.sh`).
  - **Source = harness:** max 1.9e-5 counts over 311,849 active samples on 4 routes (`s12_source_replay.py`).
  - **QA round 1 (cooperative):** no blocker or major. Fixed: a configuration guard (with NNLC or `EnforceTorqueControl` on, sunnypilot re-runs `configure_torque_tune` without the deadzone, so the install/reboot scripts refuse unless NNLC, EnforceTorqueControl, LateralJerkTorqueController and TorqueParamsOverrideEnabled are all off) and a test gap. Logging semantics recorded.
  - **Erratum:** session 10's steering-angle → lateral-accel conversion (0.1° ≈ 0.045 m/s²) ignored the understeer factor. V0's map gives 0.020–0.029 m/s² per 0.1° at 25–33.5 m/s, so twitch jumps are ≈ 0.09–0.11 m/s² at 75 mph. The simulations are unaffected. Notes added to the root-cause findings.
  - **QA round 2** (independent adversarial, review package of resulting code and neutral requirements only, remote isolation requested): running.
  - **Deployment:**
    - [proposal](docs/proposals/2026-10-07-g70-d2c4-deploy.md) drafted, including a pre-registered on-car A/B protocol;
    - deploy scripts in `E:\DragalPilot\deploy\g70-d2c4-20261007\` (templates, `mk_install.sh`, `sim_install.sh`). The dry run at `8593b66148` passed install and rollback; to be regenerated at the final SHA.
- **QA round 2 (independent adversarial, on `66b22ef83f`):**
  - **Isolation:** self-contained package, no round 1 material; remote isolation requested but not confirmed, disclosed.
  - **Major:** the G70 deadzone was reset to 0 when NNLC or `EnforceTorqueControl` re-runs the torque tune. **Fixed in code** (`89bbe60ab1`): the Hyundai `CarInterface.configure_torque_tune` now defaults the deadzone from its per-car table (sunnypilot calls it through the instance; other cars, generic code and Toyota unchanged). The install guard is kept.
  - **3 minor test gaps fixed:** reference-recursion continuity across engagement with `reset()`; filtered value reaching jerk/feedforward/extension; deadzone edges at two speeds.
  - Notes recorded. No disputes, so no tiebreaker.
- **Final head `89bbe60ab1`:**
  - 24/24 lateral tests; opendbc car suites OK; ruff/codespell clean;
  - 6 mutants all caught (`s12_mutations.sh`);
  - source replay unchanged.
  - **Full two-round QA complete** (with the isolation caveat).
- **Deployment artifacts at `89bbe60ab1`** (`E:\DragalPilot\deploy\g70-d2c4-20261007\`; bundle sha256 `b92cff36…b838`):
  - dry run: install, precheck and rollback pass; the negative run with `EnforceTorqueControl=1` aborts.
  - Proposal status: **ready for installation, not approved.**
  - Deleted the superseded `8593b66148` bundle (rebuilt at the final SHA).
- **CPU instruction-set exploration** (background agent, new `s13_*` files only; coordinator re-ran its main check: 11,414 checks, 0 mismatches):
  - the sim loop is latency-bound (≈ 5 ns per Euler substep); the earlier 1.4 µs/sample profile was a JIT warm-up artifact;
  - the real hot spot was the whole-route θ0 convolution per run;
  - **`s13_sim.py` is ≈ 11× faster serial, 8× with 6 processes, bit-identical** (not yet wired into the s11/s12 scripts);
  - AVX-512 lane batching across independent sims: 2.9×/core, bit-exact (prototype);
  - FMA/fastmath: no metric changes;
  - 10 substeps slightly unconverged (≤ 2% on jumps/min).
  - Saved to project memory (`cpu-simd-tooling`).
- **Session 11 handoff:** [handoff](docs/sessions/2026-10-07-s11-d2c4-ready-handoff.md). Kickoffs: [milder variants](docs/sessions/2026-10-07-s11-milder-variants-kickoff.md) (next session), [install only](docs/sessions/2026-10-07-s11-d2c4-install-kickoff.md) (when the device is available).
- **Moved and deleted:**
  - QA evidence moved from `temporary/` into `analysis/g70-d2c4-20261007/qa/`;
  - deleted `temporary/s12-smoke` (IMU smoke extract, superseded by the full extraction) and `temporary/s11-evalpar` (copies verified byte-identical to the kept outputs).
- **QA status:** D2C4 `89bbe60ab1`, full two-round QA done (round 2 isolation not confirmed as enforced). Harness: focused review done. Nothing installed.
- **Usage:** no reliable cumulative figure.
- **D2C4 INSTALLED on the device** (user: "…192.168.98.104, it is inactive and no other SSH is active. Install and reboot when needed."):
  - **Install:** one SSH connection 17:33:31–33Z: `c027a92857` → `89bbe60ab1`, bundle hash OK, clean, firmware unchanged, configuration params off; filter overhead 0.59 µs/call on the device.
  - **Reboot** 17:33:54Z after all prechecks passed; back in 59 s.
  - **Post-boot (read-only, 17:36Z):** `GitCommit=89bbe60ab1`, clean, offroad, firmware unchanged, learned-state files byte-identical.
  - Logs: `logs/device-{install,reboot,postboot}-d2c4-20261007-*.log`. Record: [proposal](docs/proposals/2026-10-07-g70-d2c4-deploy.md) deployment record.
  - **Next:** user A/B drives (proposal §6), then an authorized read-only pull. The cache files show a probable drive at ~17:27Z today, not yet pulled.
  - SSH: no connection open.
- **Deprecated** the install-only kickoff (D2C4 is installed). The milder-variants kickoff now says D2C4 is installed and adds rules for running alongside a parallel log-pull/analysis session: no checkout/WSL clone changes, no in-place edits of shared scripts, ≤ 4 CPU workers, append-only edits of shared docs.
- **New kickoff (parallel session):** [remote pull + A/B analysis](docs/sessions/2026-10-07-s11-remote-pull-d2c4-ab-kickoff.md). The device is out of the car at the user's partner's workplace.
  - First: research the openpilot/comma remote SSH proxy (requirements, credentials, read-only safety), then stop and ask.
  - Then, with authorization: an rlogs-only pull of the 13:27 EDT "A" drive and the D2C4 drives.
  - **One-time user-authorized exception to the CLAUDE.md §3 video rule:** videos deferred and recorded as gaps; to be pulled over the LAN later.
  - Then pre-registered A/B analysis against proposal §6.

## 2026-10-07: Session 11r (parallel), remote SSH proxy research (part 1 of the remote-pull kickoff)

- Session start from the [remote-pull kickoff](docs/sessions/2026-10-07-s11-remote-pull-d2c4-ab-kickoff.md):
  - `dragal/custom` @ `89bbe60ab1`, clean; WSL clone @ `89bbe60`, clean;
  - `E:` UniqueId matches, write probe OK, 229.6 GB free.
  - **No device access.**
- New findings doc: [remote SSH proxy](docs/findings/2026-10-07-remote-ssh-proxy.md). Summary:
  - ssh.comma.ai relays an end-to-end SSH session to the device's own sshd through athenad's `startLocalProxy` (port 22 only). It needs comma prime and the device powered and online; it cannot wake the device.
  - Observation (2026-10-06 params pull): `PrimeType=5` (counts as prime), `SshEnabled=1`, and `GithubSshKeys` is exactly our `id_ed25519_dragalpilot` key, so no new credentials are needed. The dongle ID stays on `E:`.
  - sunnylink has a device-side proxy (no TLS verification on its proxy socket) but no documented client path; not used.
  - Pull estimate ≈ 0.65–0.7 GB of rlogs per driving hour; throughput through the proxy is unmeasured.
  - Plan: one listing/manifest connection, then sequential per-route tar batches verified by sha256, resumable per file. The device host key is pinned to the LAN-recorded one; ssh.comma.ai's key is checked against the documented fingerprint.
- Stopped at the research boundary to ask the user for confirmations and authorization.
- **Remote pull (part 2; user-authorized):** user: device powered, comma prime active, not in a car, no other SSH; "all connections are authorized for this log pull"; one drive after the install.
  - ssh.comma.ai host key matched the documented fingerprint (stored in `E:\DragalPilot\cache\ssh\known_hosts.comma-proxy`; `~/.ssh/known_hosts` unchanged). The device host key was pinned to the LAN-recorded one.
  - Four sequential read-only connections, 18:59–19:03Z (device offroad on Wi-Fi, `89bbe60ab1`, configuration params off, only our session). The first was a listing with on-device sha256 and the small param files; then one tar per route at about 6.5 MB/s.
  - **71 rlogs** (routes `0x26`, `0x27`, `0x28`; 789 MB), all sha256 MATCH, promoted to `recordings/2026/10/07/`. No qlogs, no qcamera.
  - **Videos deferred** (one-time exception): listed per segment in each route's `metadata/GAPS.md`; to be pulled over the LAN.
  - Logs: `device-logs/2026-10-07_s11r_remote/`. Staging folder `temporary/device-pull-20261007s11r/` emptied and removed (batch tars deleted after verification; all files promoted or moved).
  - Tool slip, no effect: the local "no other proxy ssh" guard used `pgrep`, which Git Bash lacks, so it was a no-op. The connections were serial anyway.
- **Confirmed from the logs** ([on-road A/B findings](docs/findings/2026-10-07-g70-d2c4-ab-onroad.md) §2):
  - `0x26` (06:27 EDT) and `0x27` (13:06 EDT) ran `c027a92857`; `0x28` (13:41 EDT) is the only D2C4 drive (`89bbe60ab1`), with CarParams `steeringAngleDeadzoneDeg` 0.4.
  - NNLC, LateralJerkTorqueController and TorqueParamsOverrideEnabled were 0 and EnforceTorqueControl absent at every route start.
  - torqued (swaglog line plus continuity), lagd (exact continuity) and paramsd (cached, non-default values) restored on D2C4.
  - `0x27` logged no GPS at all; its start time comes from the synced system clock.
- **Inventory and road matching** (new tools `s14_gps_extract.py`, `s14_ab_inventory.py`, `s14_ab_match.py`; shared scripts unchanged):
  - B's road and direction were also driven on A software by `0x26` (the same morning, dark), `0x1e` (2026-10-06, dark), `0x20`, `0x22` (day) and `0x24` (dark).
  - B has 6.6 min of straight-clean ≥ 55 mph and 9 curve events, below proposal §6's per-arm minimum.
- **Pre-registration** written (findings §3) before any outcome metric. Stopped to ask the user (the data differ from §6) and to collect the driver's impression. IMU extraction for the three routes running.
- **User decision:** "Go ahead and analyze the data we have, we should have more later. My partner is the driver so I don't have the subjective data yet…" Pre-registration applied unchanged; the driver's assessment is pending.
- **Preliminary on-car A/B results** (findings §4; new `s14_ab_metrics.py`, 4 workers). B = `0x28` vs A-primary = 5 same-road, same-direction `c027a92857` drives:
  - **jitter pass:** jumps −42%, T −39%. But the midday A drive `0x20` is lower than B, so the reduction is within the day-to-day range.
  - **weave fail:** W +18.4% (limit 15%; CI includes 0). Lane-offset 0.2–0.7 Hz +41% (CI excludes 0).
  - **comfort pass:** jerk −23%; IMU not evaluable (A gate r 0.775).
  - **tracking pass:** mean error +27%, curve lag +0.094 s.
  - **Overrides and the driver's assessment pending.**
  - The transient costs match the model's predictions. *Hypothesis:* C4's phase lag (R5) drives the weave increase.
- **Focused review** (one independent adversarial agent) of the analysis script: no blocker or major; 4 minor reporting findings, agreed and recorded (findings §5); no verdict changes.
- **Handoff:** [s11r handoff](docs/sessions/2026-10-07-s11r-remote-pull-ab-handoff.md). **Kickoff:** [A/B follow-up](docs/sessions/2026-10-07-s11r-ab-followup-kickoff.md).
- No code change in `sunnypilot/`, no device change. SSH: none open. QA: focused review of the analysis done.
- **Updated the [milder-variants kickoff](docs/sessions/2026-10-07-s11-milder-variants-kickoff.md)** (user request; it had not been run yet) with session 11r's on-car results:
  - twitch reduced and transient costs as predicted, but weave worse (W +18%, lane-offset 0.2–0.7 Hz +41%), which the model did not predict.
  - Leading hypothesis: C4's phase lag acting through the outer loop, which no existing model includes.
  - The session's scope widens to "milder variants or another approach". Weave must be modelled first: a log check of the request, then an outer-loop model validated against the D2C4 drive, or a declared proxy. 0x28 is to be used as a plant check.
  - The weave criterion adds the lane-offset 0.2–0.7 Hz band. The candidate set needs the user's OK before the grid runs.

## 2026-10-07: Session 12mv, weave modelling and milder twitch fixes (offline)

- Session start (~16:05 EDT) from the [milder-variants kickoff](docs/sessions/2026-10-07-s11-milder-variants-kickoff.md):
  - outer `main` @ `606c36b` + 32 uncommitted doc paths; `dragal/custom` @ `89bbe60ab1`, clean; WSL clone @ `89bbe60ab1`, clean; no WSL jobs;
  - `E:` UniqueId matches, write probe OK, 228.8 GB free. **No device access this session.**
- New findings doc: [milder variants](docs/findings/2026-10-07-g70-milder-variants.md). Outputs `analysis/g70-milder-variants-20261007/`; new scripts `scratch/wsl/sng/s15_mv_*` (shared scripts imported, not edited); ≤ 4 workers (parallel-session rule).
- **Exploratory semantics** (fit-set routes only, before the pre-registration): lane lines are y-right; the logged request is the model's output 1–2 cycles later; about half of the lane offset's 0.2–0.7 Hz motion is the car's own (gyro); the request follows the lane offset with a ~50° lead (an outer loop exists). A bug in the first exploratory run (auto-spectra summed per pair) was fixed and re-run.
- **Pre-registration** of steps 2a, 2b, 2c and 3 (findings §2), before any of their metrics.
- **Step 2a (log check):** B's request weaves more in 0.2–0.7 Hz (+32%, CI +13…+51%, above every A drive). The full-band request → wheel phase is not more lagged (−6.9°, CI includes 0). By the pre-registered rule: an exogenous request change, not attributable to D2C4 on this data. Outside the rule: 0.2–0.4 Hz lags 18° more; lane → request coherence 0.71 vs 0.38; **B's request jitter band (0.7–4 Hz) is 20% lower**, so part of the on-car twitch reduction came with a calmer request.
- **Step 3 (`0x28` plant check):** the plant with D2C4 fails adequacy on hold (+0.117 / +0.141 vs ±0.10); jumps, T, W within limits. The real D2C4 drive twitched more than predicted (22.0 vs 16.1 jumps/min). The model reproduces D2C4's weave-band phase, but its A0 lags 13° less than the real A drives, so it over-predicts D2C4's added lag (+22° vs +7° observed). A0 adequacy on B's road passes with the E4 plant.
- **Step 2b:** the lane → request ARX policy model is stable but explains only 14.9% of the held-out request weave band (criterion ≥ 20%). **Not adequate**; the closed-loop outer-loop simulation was not built. **Step 2c (declared phase-lag proxy) applies.**
- **User decision:** all 9 proposed candidates (MV1–MV9: deadzone 0.5/0.6°, continuous deadzone 0.3/0.4°, D2 + 4/3 Hz, continuous 0.3° + 4 Hz, D2 + shelf filter, D2 + friction-path-only filter); red flags reported only. Pre-registered as **Amendment 8** ([validation findings](docs/findings/2026-10-07-g70-d2c4-validation.md) §4) before any run.
- **Harness** (`s15_mv_var.py`, new loop copy with a friction-path request; θ0 cached per route). Checks:
  - bit-exact vs `s11_eval.simulate` for 5 variants × 12 runs;
  - shelf and friction-path limit cases exact;
  - Amendment 7 transients (144 entries) and curves (21 keys) reproduced identically;
  - Amendment 6 twitch/tracking (40 keys) reproduced identically.
  - New transient runner needed: `s12_transient.run()` ignores `fr_dz_shift`.
- **Amendment 8 result: no candidate passes.** All fail the weave proxy: 15–19° of added weave-band lag (67–87% of D2C4's; bound 25%) and gain −15…−19%. MV2, MV3 and MV7 meet the twitch and tracking criteria on E2 and E3. Every candidate except MV7 drops D2C4's R5 and C3 flags; the no-filter deadzones have about half D2C4's curve lag.
- **Exploratory split:** with logged requests, D2 alone adds 12–13° of weave-band lag (gain −16%) and C4 alone about 10° (−5%). The deadzone, not only the filter, slows small weave corrections; the 0.3 m/s² sines of Amendment 7 hid this.
- **Recommendation (findings §4):** keep D2C4 while the A/B follow-up collects data. No variant is shown to be better on weave. If weave is confirmed worse on D2C4, MV3 or MV2 would halve the transient cost but are expected to weave about as much; the rollback is the other option.
- **Focused review** (one independent adversarial agent) of the session's analysis scripts: no blocker or major; 3 minor and 4 notes, all verified and agreed; no verdict changes (findings §5).
  - Fixed: the θ0 cache key (latent stale-reuse risk; a full re-run with recomputed θ0 was identical; checks re-run, PASS).
  - Recorded deviations: 2a's transfer estimate used ≤ 60 s pieces (whole-run phase difference −5.6° instead of −6.9°); step 3 pooled RMS as a mean square.
- **Handoff:** [s12mv handoff](docs/sessions/2026-10-07-s12mv-milder-variants-handoff.md). **Kickoff:** [weave attribution](docs/sessions/2026-10-07-s12mv-weave-attribution-kickoff.md).
- No code change in `sunnypilot/`, no device access. SSH: none. QA: focused review of the analysis done. Usage: no reliable cumulative figure.
- **Follow-up to the user's question** about attributing the weave (findings §6; exploratory, post hoc):
  - speed doesn't explain it (B 32.6 m/s vs A 29.4–34.4);
  - in curvature units and pairwise on the exact same road samples, B's request, wheel and lane weave are above every A drive;
  - against the light-matched midday drive `0x20`: request +9%, wheel +21%, lane +30%, request jitter −1%.
  - **Revised reading:** the "exogenous" reading of step 2a was too blunt (the request is inside the closed loop). D2C4 is the most likely cause of the weave increase (one B drive; date and traffic not excluded). B's calmer twitch-band request was probably a daylight effect. The "keep D2C4" recommendation loses that support.
- **User:** "I'd rather find a logical defensible root cause for the weave in D2C4 because it seems to have addressed a lot of the other concerns." Pre-registered and ran a log decomposition (findings §7–8; `s15_mv_rc.py`). On B the logged setpoint is post-filter, so the car data separate C4 from the rest of the loop.
  - C4 lags exactly as designed (7.8° / 12.1° in 0.2–0.4 / 0.4–0.7 Hz).
  - At 0.2–0.4 Hz the wheel lags the request 18° more on B (CI −27.8…−10.5): 8° from C4 and 10° after it (the deadzone part, CI excludes 0). The small-amplitude response is weaker and later. Time in wheel holds rose from 40% to 59%; tracking-error weave +18%, twice as coherent with the lane offset.
  - **The stick-slip model predicts this split at 0.2–0.4 Hz** (D2C4 17–18°: C4 7°, D2 9–10°); it over-predicts at 0.4–0.7 Hz.
  - Verdicts: H1 (filter lag) supported; H2 (deadzone) partial (the full-band criterion fails, the sub-band passes); H0 (not D2C4) not favoured.
  - **Root-cause reading:** D2C4 costs about 18° of phase in the lane-keeping loop at its weave frequency, roughly half from each part, so the loop is less damped.
- Decisive next test: on-car isolation (a D2-only and a C4-only build on the same road).
- **User:** "Let's see how far we can get with this while simulating locally." Wrote the end-of-session [handoff](docs/sessions/2026-10-07-s12mv2-weave-twitch-sim-handoff.md) and [kickoff](docs/sessions/2026-10-07-s12mv2-weave-twitch-sim-kickoff.md) for an offline session.
  - It starts from D2C4 and refines it to address weave and wheel jitter together.
  - It first brainstorms new analysis/simulation methods (outer-loop digital twin, the driving model in the loop via the checkout's modeld/process_replay/tools/sim, describing-function analysis, loop-margin estimation, event-triggered and position-aligned analysis, surrogate optimisation, plant-uncertainty Monte Carlo).
  - The weave criterion proposed for pre-registration: the car-validated 0.2–0.4 Hz in-context lag.
  - Observed for the brainstorm (source presence only, runnability unverified): `openpilot/tools/sim`, `tools/lateral_maneuvers`, `process_replay/model_replay.py`, the tinygrad driving model.
  - Pending: focused review of the root-cause scripts. No device access, no `sunnypilot/` change. Workspace rechecked ~18:00 EDT; `E:` 213 GB free.

## 2026-10-07: Session 13ws, refining D2C4 for weave and jitter (offline and local simulation)

- **Session start** (~17:59 EDT) from the [weave + twitch simulation kickoff](docs/sessions/2026-10-07-s12mv2-weave-twitch-sim-kickoff.md):
  - outer `main` @ `606c36b` + 37 uncommitted doc paths;
  - `dragal/custom` @ `89bbe60ab1`, clean; WSL clone @ `89bbe60ab1`, clean; no WSL jobs; no parallel session found;
  - `E:` UniqueId matches, write OK, 228.8 GB free.
  - **No device access, no `sunnypilot/` or WSL-clone change.** New findings doc: [weave + twitch simulation](docs/findings/2026-10-07-g70-weave-twitch-sim.md).
- **Brainstorm first** (findings §1–2):
  - checkout feasibility survey: the shipped driving model is QCOM-compiled, the ONNX is in upstream LFS, sunnypilot has a camera-offset reprojection helper, `tools/sim` is MetaDrive only with no torque steering;
  - a Bode argument: linear filters can't separate jitter from weave;
  - fixes F1–F9 and methods M1–M12, ranked.
  - **User: "All approved"**: plan phases A → B, C (driving model) in parallel; the decision rule with a "partial" tier; the ONNX download.
- **Amendment 9 (phase A), pre-registered:**
  - harness `s16_ws_var.py` (new options F1 split deadzone, F2 slow friction input, F3 play operator, F4 soft deadzone, F7 breakaway release), with checks 1–3 bit-exact / identical (456 stored keys);
  - **no candidate passes**; the frontier is mapped;
  - **F7a** cuts jumps −31 / −34% for +2.2 / +2.6° of 0.2–0.4 Hz lag and +1% tracking, but T only −9 / −12%;
  - the M1 lock-in readout is not consistent with the car-validated estimator (reported only).
- **M6 log analyses:**
  - jumps follow the slow request's reversals, toward the request (97–99%); the fast jitter plays a minor role. The trigger sign was corrected after the review.
  - On the car D2C4 starts small corrections 0.4–0.6 s later (1.56 vs 0.92 s); the model matches A0 and over-predicts D2C4.
- **Amendments 10–10d (phase B), each pre-registered before its run:**
  - F7 family, combinations, F6 lead (worse, as Bode predicts), F8 feedforward scale;
  - transients: F7a/F7d 1 red flag vs D2C4's 8; curve +2–3% vs +28%;
  - **robustness: F7 fails at td ×1.5** (its benefit needs the release to arrive before the jump ends);
  - jump-profile check: the model's jump timing matches the car (t90 150–180 ms);
  - exploratory: the EPS torque follows the command with t50 about 23 ms;
  - 288-point search: no pass, and no partial; **T −30% costs about 10.5° of lag; the F7 frontier dominates D2C4** (about 6° less lag and a quarter of the tracking cost at equal T).
- **Driving model in the loop (phase C):**
  - `driving_supercombo.onnx` from LFS, CPU-compiled with the checkout's tinygrad (apt clang 18 installed); it is the installed model;
  - **reproduces the logged modelV2 at r 0.9997** (verified by the coordinator);
  - M4(b) open-loop policy probing (Amendment 11, window rule amended as 11a before any result): the real policy is a phase-leading corrector (+45–57°) with about 2× the closed-loop gain estimate, and **not linear** (13–23% less gain at half amplitude) → by the pre-registered rule the linear outer-loop twin (Amendment 12, code and checks ready: `s16_ws_twin*.py`) is not built.
- **Focused adversarial review** (one independent agent; findings §9): no blocker or major.
  - Fixed: the F7f/g initial hold torque (re-run: only F7f/g change, ≤ 1 point).
  - Recorded: the hold-count reading sensitivity, the s12mv T3 censoring (directions unchanged), the M6 sign note (re-analysed), and notes.
  - **The s12mv root-cause scripts are now reviewed.** The twin code (written after the review started) is not reviewed.
- **Conclusions** (findings §10): no candidate meets the rule. Candidates to carry: F7d / S1 (jumps −40…−44%, lag ≤ 4.6°, tracking ≤ +2%, but T only −14…−20%).
  - **User decisions pending:** run M4(c) (the model in closed loop); decide whether the felt twitch is jump count or jump size; no `dragal/custom` change without asking.
- **Tooling** (docs/baseline.md): offline driving model on the x86 CPU. Outputs `analysis/g70-weave-twitch-sim-20261007/`; scripts `scratch/wsl/sng/s16_ws_*`, `scratch/wsl/s13ws_model/`; logs `logs/s13ws-*`.
- **Deleted** (superseded scratch, cleanup rule):
  - `temporary/s13ws_check4/` (a check-4 grid copy; the comparison was logged);
  - `temporary/s13ws_syn*.json`, `temporary/fp_body.txt`, `temporary/patch_tr.txt`;
  - `model_probe/test.npz` (12-frame test output).
- SSH: none. QA: focused review of the analysis done; twin code review pending. Usage: about 290k tokens by the context counter (no per-session meter).
- User clarification (findings §10.5): the complaint is the wheel visibly stepping by itself while engaged on straight roads (session 10 videos), not feel in the hands; F9 (dither) reopened as a hypothesis.
- User decision: dither (F9) is not acceptable (unnecessary steering-rack wear); closed.
- User question (2024 G70 "V1.5" components): GENESIS_G70_2024 is its own platform, but the steering controller path and default torque limits are shared Hyundai classic-CAN code; no other car shares the EPS or radar; the EPS firmware family is unknown to comma; the radar is the CAN-FD generation and its bus-1 traffic matches opendbc's CAN-FD FRONT_RADAR/ADRV messages exactly (fingerprint findings update; s16_ws_bus1.py).
- Torque limits and ADRV_0x51 (fingerprint findings update): the stock camera's LKAS11 max observed 218 (8.8 min active; lower bound), up/down steps to 7/6 vs our 384 and +3/-7; our up-rate limit is active in 67% of rising steps. ADRV_0x51 carries steering angle (0.1 deg, same resolution), yaw rate (about 0.01 deg/s) and speed: a chassis-data relay; no steering command.
- Torque-rise limit question (fingerprint findings): comma's ISO 11270 jerk test sets rates (only +4 would pass with the port's MAX_LAT_ACCEL 2.7); simulated +4/+5/+7 change twitch and weave very little (A0 jumps +2...+7%, lag <= 1 deg better); not a fix. Open: measure this car's MAX_LAT_ACCEL_MEASURED (a guess today; if higher than 2.74, the down-rate 7 would fail).
- Parameter map (weave-twitch findings §11): every lateral-path parameter with its value and the project's evidence on twitch and weave.
- Lateral tunables inventory (new findings doc 2026-10-07-g70-lateral-tunables.md): 117 tunables from the model to panda safety, source-verified in part. V0 vs upstream V1 compared from source (V1 selectable via EnforceTorqueControl + TorqueControlTune 1.0; untested on the stick-slip model).

## 2026-10-07: Session 14lv, standalone rlog viewer (`tools/log-viewer/`)

- **User request:** a standalone `.html` page that opens comma rlogs and graphs their data, like openpilot's data viewer. The checkout's viewers are `tools/plotjuggler` (a launcher for the external Qt app) and `tools/jotpluggler` (native C++), so the page reimplements decoding in the browser.
- **Built** [tools/log-viewer/](tools/log-viewer/README.md): `log-viewer.html` (one file, about 330 KiB, no network), assembled by `build.py` (stdlib) from `src/`.
  - Inputs: the schema JSON from `export_schema.py` (pycapnp, pinned `log.capnp` @ `89bbe60ab1`), fzstd 0.1.1 (MIT), and the checkout's 17 jotpluggler layouts.
  - Decoder: schema-driven capnp reader, with a bzip2 decoder and truncation-tolerant zstd.
  - Series paths, time base and layout JSON follow jotpluggler. Deviations are listed in the README: scalar lists up to 64 entries, payload fields shadowed by the event-level `valid`/`logMonoTime`/`t` renamed.
  - UI: tree with filter, split panes and tabs with a shared time axis and cursor, lat/long-active timeline, logs, inspector, DBC signals, CSV, light and dark.
- **Verification** (commands in the tool README; outputs in `E:\DragalPilot\scratch\wsl\rlogviewer\`, screenshots in `analysis/log-viewer/`):
  - **Decoder vs an independent pycapnp walk:** every series identical (count, times, values) on 5 segments from 5 routes (10/03–10/07). That includes the known-truncated `00000000--eb903c3c31/000`: both stop at the same message, 81,410 events.
  - **DBC decoding vs opendbc's `get_raw_value`** with `hyundai_can_generated`: 1,465/1,465 signal series identical once the reference also applies DBC multiplexing (opendbc's parser ignores `m<n>`; affects 4 EMS12 signals).
  - **bzip2:** a real rlog recompressed single- and multi-stream decodes byte-identical; corruption is detected by CRC.
  - **Headless Chromium smoke test:** 20/20 checks at first build, including all four tested built-in layouts and refusal of code in custom series (31/31 after QA).
  - **Scale:** a 20-segment route opens in about 27 s, about 1 GB heap (1.4 GB with all services decoded). Cursor move about 2.6 ms per frame; full redraw of 1.1 M points about 42 ms.
- **Fixed during testing:**
  - An unapplied extraction refactor.
  - A false "files overlap" warning: segments repeat route-start messages, so files are now ordered by percentile time.
  - Float64 storage replaced by exact wire-type typed arrays (modelV2 over 20 segments: +1.1 GB → +0.15 GB).
  - A custom-series parameter-injection hole.
- **Tooling** (docs/baseline.md): Node 22.20.0, Playwright + Chrome Headless Shell, apt `libnss3` (WSL).
- **Not changed:** `sunnypilot/` and the device. SSH: none.
- **QA round 1 (cooperative, snapshot manifest `analysis/log-viewer/snapshot-r1.sha256`, sha256 `38bced4d…`):**
  - The reviewer independently re-confirmed the decoder (including 5,995 messages rewritten as far/double-far pointers), bzip2, DBC (fuzz 480×20 vs `get_raw_value`) and the build.
  - Findings: 2 major, 7 minor confirmed, 5 suspected, 6 doc/parity. All were checked against the code by the coordinator and all were agreed.
  - **Major, fixed:**
    - one undecodable message made the whole route's time range NaN and stuck "Load all";
    - closing the active tab left the next tab's curves undecoded.
  - **Minor, fixed:**
    - a filter during decoding threw every frame;
    - a cut multi-segment header rejected the file;
    - custom-series Python semantics differed silently (`%`, chained comparisons, tuples, vectorized min/max, log base). Now refused or matched;
    - layout colours reached CSS unvalidated (`url()` beacon). Now `#rrggbb` only;
    - the active-pane outline was stale;
    - phone-width overlay and overflow;
    - pane titles were not shown.
  - **Suspected, fixed:**
    - per-message error containment in extraction, CAN and logs;
    - a decode race when files are reopened;
    - logs without `msg`;
    - the inspector forgot expanded nodes;
    - `<` is now escaped in inlined JSON.
  - **Parity and docs:**
    - layout parsing now matches jotpluggler's `parse_workspace_node` (with `currentTabIndex`);
    - truncated `.bz2` opens partially;
    - the export writes `range`;
    - README deviations added (cursor value hold vs interpolation, step choice, shadowed fields);
    - drags handle `pointercancel`, CSV skips hidden curves and guards formulas, re-selecting a layout reloads it.
  - **Found by the coordinator:** struct and list pointers are now bounds-checked when resolved. Before, an out-of-bounds bool read returned 0 silently.
  - **Regression tests:** new `test/robustness.js` (11/11) and smoke 27/27. The pycapnp and opendbc matches re-run after the fixes, still identical.
  - Report: `analysis/log-viewer/qa/round1/report.md`.
- **QA round 2 (independent adversarial):**
  - Snapshot manifest `analysis/log-viewer/snapshot-r2.sha256` (sha256 `7e1a3f58…`).
  - Package `scratch/qa-logviewer-r2/package/`: code, tests, reference sources and neutral requirements only; checked to contain no round-1 material.
  - Isolation is by instruction only (a local subagent can still read other files), so it is not enforced. Disclosed.
  - The reviewer independently re-confirmed the decoder (14,185 series on segment 002), the codecs, DBC bit extraction (200k random signals vs a port of jotpluggler's decoder), and parity of the built-in custom series with `math_eval.py`.
  - Findings: 4 major, 9 minor, 7 nits. All were checked by the coordinator against code and source, and all were agreed (no tiebreaker needed).
  - **Major, fixed:**
    - a double-far pointer to a missing segment read from byte 0 silently (a NaN offset passed the bounds check);
    - pointers were bounds-checked against the file, not their own segment, so a pointer into another message decoded silently. Every target and landing pad is now checked per segment;
    - at phone width the logs/inspector panel was unreachable. The page now scrolls there;
    - edited code after jotpluggler's sample function was ignored. The generated loop is now accepted only verbatim (all 10 one-line series in the built-in layouts pass).
  - **Minor, fixed:**
    - the custom-series translation is replaced by a parser for a Python subset with Python's semantics: `--`, NaN truthiness in and/or, chained comparisons, builtin max/min with NaN, argument counts, names jotpluggler does not define;
    - tick loops could hang on a value range below float resolution;
    - the CAN index was synchronous and memory-heavy. It is now built in steps with typed arrays: 20 segments in 1.6 s with the longest frame 92 ms, +0.26 GB instead of 5.6 s blocked and +0.55 GB;
    - `/can/t` and friends were missing, and CAN curves without a DBC stayed "decoding" forever. They now give data or an explicit error;
    - malformed layouts broke the page. Fields are now coerced as jotpluggler does;
    - a corrupt message kept the fields read before the error. It is now dropped from every series; errors appear in Info;
    - zstd content checksums were not verified. Checksummed frames are now verified with XXH64 (real rlog frames carry none);
    - DBC: `m<n>M`, mux without a switch, and an unreadable `BO_` line attaching signals to the previous message;
    - nits: steps now end at the last sample, CAN value-table labels use the physical value, logs are deduplicated as in jotpluggler, the time origin uses known services only, the trailing-bytes warning, and CSV reports omitted curves.
  - N7 (the package lacked `include/c++.capnp` under the opendbc car folder) affected only the review package.
  - **Regression tests:** robustness 18/18 (new: double-far/missing segment and cross-message pointer with "message gone everywhere, rest identical"; zstd checksums; DBC edge cases) and smoke 31/31.
  - The pycapnp (3 segments) and opendbc matches were re-run on the final build and are still identical.
  - Final snapshot manifest `analysis/log-viewer/snapshot-final.sha256` (sha256 `29fc519e…`). Report: `analysis/log-viewer/qa/round2/report.txt`.
- **QA status:** full two-round QA complete, with the round-2 isolation caveat. Not tested: Firefox, Safari, real phones, logs from other software versions.
- **Final scale figures:** a 20-segment route opens in about 30 s with about 1 GB of heap; everything decoded, including CAN, takes about 1.55 GB.
- Stick-slip under the car's own LKA (weave-twitch findings §12): about 6 min of logged driving was steered by the stock system (panda pass-through, EPS active). Hold-and-jump also present (highway 40 jumps/min, hold 41%, single 24 s run; openpilot 36 / 51%). Supports a hardware origin; small, uncontrolled sample.
- User challenge on the twitch metric (weave-twitch findings §12.1): §12 withdrawn. Our LKAS11 has no frame drops (100 Hz) and EPS dropouts are rare (0.012%) and unrelated to jumps. A hold-step metric also fires as often in manual (31-35/min) and stock (18-20) driving as under openpilot (20-27). The log twitch metrics are not validated against the complaint; twitch conclusions from sessions 10-13ws are provisional.
- Handoff [s13ws2 comfort metrics](docs/sessions/2026-10-07-s13ws2-comfort-metrics-handoff.md) and [kickoff](docs/sessions/2026-10-07-s13ws2-comfort-metrics-kickoff.md): next session builds and validates comfort and twitch measures (torque-based stick-slip detector, steering-caused yaw and lateral jerk, same-road comparisons, the user's labels) before any fix work; the model-in-loop kickoff is superseded until then. User: comfort is the goal.
- *(Note, session 15cm: the five 13ws bullets above, from "Stick-slip under the car's own LKA" onward, belong to session 13ws; they were appended after the 14lv section was inserted. Left in place while 14lv is active.)*

## 2026-10-07/08: Session 15cm, comfort and twitch measures (offline)

- **Session start** (~22:24 EDT) from the [comfort-metrics kickoff](docs/sessions/2026-10-07-s13ws2-comfort-metrics-kickoff.md):
  - outer `main` @ `606c36b` + uncommitted docs;
  - `dragal/custom` @ `89bbe60ab1`, clean; WSL clone @ `89bbe60ab1`, clean;
  - `E:` UniqueId matches, write OK, 226.7 GB free.
  - **A parallel session (14lv, log viewer) is running.** It works in `tools/log-viewer/` and `scratch/wsl/rlogviewer`; no overlap.
  - No device access, no SSH, no `sunnypilot/` or WSL-clone change.
  - New findings doc: [comfort metrics](docs/findings/2026-10-07-g70-comfort-metrics.md).
- **One-pass extraction** of all 500 segments (`scratch/wsl/cm/cm_extract.py`; 100 Hz grid with raw LKAS11 ours/stock, MDPS12, ESP12, ADRV_0x51, IMU, GPS, lanes, parameters, bookmarks). The time base is the `drive_extract.py` convention (`cm_t0.py`); the bookmarks match session 10.
- **Input facts:**
  - **ESP12 (0x220) carries the car's yaw rate and lateral acceleration.** The yaw rate matches the gyro (r ≈ −0.9995, scale 1.00–1.01). ADRV_0x51 relays it 30 ms later. This **corrects 13ws** ("ADRV_0x51 the only yaw source"); a note is added to the fingerprint findings.
  - Column torque: 0.00781 Nm per raw unit.
  - New bookmarks: `0x1a` 92.5 s (the grasp warning) and **`0x28` 238 s (D2C4 drive, unexplained)**.
  - **The stock-LKA steering is route `0x0e`:** dashcam mode (`OpenpilotEnabledToggle = 0`), 6.2 min. It is the session 4b low-speed loop, the same road and day as the comma laps `0x0a`/`0x0b` and the manual lap `0x0c`.
- **Amendment 13 pre-registered** (~22:45 EDT, before any comparison):
  - weave measures W_ar (yaw-derived lateral acceleration 0.2–0.7 Hz), W_lane, W_ang;
  - twitch and comfort measures J_r (0.7–4 Hz yaw-derived jerk), J_coh, A_wd, T, E_step, E_hs, the new torque-based S_act / S_drv, and Δa_step / U;
  - the validation rules V-label (the user's bookmarked and filmed moments) and V-stock (comma vs stock on the same road);
  - then the D2C4 re-score, the bicycle check, and a candidate re-rank only if both pass.
- **Results** (findings §4; focused review done):
  - **A comma wheel step causes about 0.15 m/s² of lateral acceleration** within 0.45 s (z 27–44).
  - **V-label is not evaluable as pre-registered:** the `0x22` 629.7 s bookmark was in manual driving. With a post-hoc four-episode adaptation, J_r and A_wd pass, and the wheel-angle and torque-based step measures fail.
  - **V-stock** (same road, day, driver; equally light hands):
    - the comma's **felt weave W_ar is 1.88× [1.58, 2.30] the stock LKA's** (manual 1.02×);
    - the twitch-band jerk J_r is 1.05× (not separated), and the steering-coherent part 1.12× (exploratory, not separated);
    - wheel hold-steps 1.28×.
  - **Verdicts:**
    - no twitch measure is validated strictly;
    - A_wd valid and J_r partly supported, only with the adaptation;
    - T / E_step / E_hs / S_act / U not valid;
    - W_ar is the weave comfort measure (ρ 0.71 with the lane offset).
  - **The bicycle model does not reproduce** the measured yaw under the comma (gain 1.35 / 1.96, phase +29 / +37° at 0.2–0.7 / 0.7–1.5 Hz), so no candidate is re-ranked.
    - The review (F1, reproduced) showed the mismatch depends on who steers: the model fits manual driving at medium speed, and under actuator control the yaw leads the wheel angle.
    - So the wheel angle is not a faithful input under the comma.
  - **Exploratory:** under the comma and the stock LKA, the car's yaw starts rising during the 0.3 s hold before a wheel step, and the column torque winds the other way. In manual driving it does not. Hypothesis: the steering wheel catches up with a rack that is already moving.
  - **D2C4 on the car** (B vs A on B's road): **felt weave W_ar +29% [+12, +49]**, lane +49%; felt twitch-band jerk J_r −4% [−17, +9]; only the wheel-step counts fall (−21…−26%).
- **Reading for the user** (findings §5):
  - the weave is the clearest comma–stock difference;
  - the fast, steering-caused motion is about the same;
  - hypothesis: the visible twitch follows the weave;
  - D2C4 worsens the felt weave without a felt twitch benefit.
  - **Options:** a decisive same-road highway stock vs comma recording with wheel video and labels (needs consent); more labels; keep or roll back D2C4; next work on the weave.
- **QA:** self-tests pass. **Focused adversarial review done** (one independent agent; findings §6).
  - No blocker.
  - **Major findings:**
    - F1: bicycle mismatch source-dependent (reading revised);
    - F2: V-label not evaluable (already reported);
    - S1: the 13ws FFT band-pass inflated the "angle 0.7–4 Hz RMS" ×1.15–2.53 (most for manual). Erratum in the weave-twitch findings §12; counts unaffected.
  - The coordinator verified F1, F2, S1 and F10 (`cm_verify_review.py`).
  - Minor findings are noted (findings §6).
  - Still unreviewed: `s13ws_model/*` and the twin code (not used for results).
- **Exploratory, what the EPS receives** (findings §4.10):
  - the comma's torque command is a staircase (flat 50% of 10 ms steps, 19% exactly +3), where the stock's changes almost every step by 1–2 counts;
  - the comma has a third more 0.2–0.7 Hz torque;
  - the LKAS11 icon/status fields differ (effect on the EPS untested).
- **Data:** extraction outputs and evaluations in `analysis/g70-comfort-metrics-20261007/`; scripts in `scratch/wsl/cm/`; logs `logs/s15cm-*`. Deleted: `temporary/cm_test/` (a one-segment extraction test).

## 2026-10-08: Handoff to Mayday

- The project is handed over to a new developer, Mayday.
- The previous maintainer rescinded their process rules. `CLAUDE.md` is cut down to environment facts, device facts and standing authorizations:
  - tool installs on the VM and WSL;
  - deleting files that are no longer needed;
  - read-only device pulls.
- `docs/local-storage.md` and the other docs are kept, since they describe the environment.
- Committed the outstanding work from sessions 8–15: findings, proposals, session handoffs and kickoffs, and `tools/log-viewer/`.

## 2026-10-09: Working baseline `g70-baseline` and calibration reset

- **Dates checked (user request):** the learned-state wipe was on **2026-10-05** at 06:39 EDT, not 10/7. Route `0x17` started as `MOCK` after sunnypilot was turned off and on during startup. The last steering setup before it (the evening of 10/4 through route `0x16`) was `82f58a9a8c`.
- **New branch `g70-baseline` @ `c027a92857`**, local in `sunnypilot/` and on the device. It is the 10/4 G70 lateral tune plus the soundd/micd audio gate (that commit touched only audio and selfdrived files). D2C4 (`268040c361`..`89bbe60ab1`) remains on `dragal/custom` only.
- **Device** (user: online via the comma connect proxy, indoors, not in a car, no SSH sessions; permissions granted for the write and the reboot):
  - **Connection 1** (19:46:16–20Z, `deploy/g70-baseline-reset-20261009/reset.sh`, log `logs/device-g70-baseline-reset-20261009.log`):
    - pre-state: offroad, `89bbe60ab1` on `dragal/custom`, clean, no learners running, firmware file `206ea19c…`;
    - backups of the learned state, calibration and CarParams (hash-verified copies in `deploy/g70-baseline-reset-20261009/backup-device-20261009T194616Z/`; they were last written 2026-10-08 ~10:52Z, from drives not pulled);
    - `git checkout -b g70-baseline c027a92857`;
    - the UI "Reset Calibration" equivalent: removed `CalibrationParams`, `LiveTorqueParameters`, `LiveParametersV2`, `LiveDelay`, and set `OnroadCycleRequested`;
    - every guard passed, then reboot.
  - **Connection 2** (read-only, 19:49Z, log `logs/device-g70-baseline-postboot-20261009.log`): `g70-baseline` @ `c027a92857`, clean, offroad, `DisableUpdates=1`, firmware unchanged, all four params absent, D2C4 code absent, audio gate present.
  - **Effect:** the camera calibration and all learned values start from scratch. The device needs a calibration drive before it will engage. torqued uses the port tune until it becomes valid again.
- **sunnypilot work stored in this repo** (user request; private, no separate repo):
  - branches `sunnypilot/g70-baseline` (`c027a92857`) and `sunnypilot/dragal-custom` (`89bbe60ab1`), plus tag `sunnypilot-baseline/dev-20261003` (`0b2c431d`), pushed from `sunnypilot/` through a new remote `dragal`;
  - readable patches in `sunnypilot-patches/` on `main`;
  - the local `sunnypilot/` checkout is now on `g70-baseline`.

## 2026-11-12: Move to sunnypilot `dev` 2026-11-12 with the G70 port only, device update, two drives

Details: [docs/findings/2026-11-12-g70-fingerprint-update-drives.md](docs/findings/2026-11-12-g70-fingerprint-update-drives.md). Done from a different PC (no WSL, no `E:` data root).

- **New branch `sunnypilot/g70-fingerprint`** (pushed): upstream `dev` @ `d3e1a2f` (v2026.11.12-5016, master `066c0e295712`) + `be9fe0d` (G70 2024 car port only) + `c4776c4` (`0x484` camera-SCC block, tests, rebuilt `panda_h7` firmware). User request: drop every modification except the car fingerprint, then keep the grasp-warning fix. The audio gate and D2C4 are not carried over.
- Port fix: upstream removed `CarSpecs.mass`; the October patch as-is would break every car's import.
- Firmware: built on Windows with Arm GNU 13.2.Rel1 and the pinned panda `8a16e089b885` flags. The unchanged build reproduces the shipped `panda_h7.bin.signed` byte-for-byte; the modified one (sha256 `529f9e2c…`) differs only in `HYUNDAI_CAMERA_SCC_TX_MSGS` (adds `0x484`).
- **No opendbc car or safety tests were run** on the new commits (static checks only).
- **Device (comma four), user-authorized:** installed `c4776c4` from a git bundle as local branch `g70-fingerprint` (13:52Z), AGNOS 19.7 → 19.9, panda recovered from DFU and flashed; post-boot signature `7f1a57d0bb075216` matches. `DisableUpdates` was 0 and the failing update check was blocking onroad; set to 1 (user-approved, 14:04Z). Rollback branch `g70-baseline` @ `c027a92857` stays on the device.
- **Two drives reviewed** (routes `000000a3`–`a6`): fingerprint exact, no steering faults, EPS follows the command. The device ran a custom torque override 5.0 / 0.04 while torqued's raw estimate was ~4.0 / 0.07. Bookmarked turn (~76 mph): turn-in short by up to 0.5 m/s², ~0.45 m wide, then overshoot; torque 41 %. One genuine `steerSaturated` at 43 mph (3.1 m/s² demanded, limit 2.7). Lateral Jerk Torque Controller (143 s): no measurable difference.
- **Device setting changed after the drives (user-approved):** torque override 5.0 / 0.04 → 4.0 / 0.07. Not yet driven.
- Open: `faultTemp` panda status and `safetyTxBlocked` ≤ 4 during the drives; grasp warning not checked; tests not run.

## 2026-11-13: Three more drives, October findings review, Driver Attention Warning fix

Details: [docs/findings/2026-11-13-g70-drives-daw-lkas12.md](docs/findings/2026-11-13-g70-drives-daw-lkas12.md).

- **Drives reviewed** (routes `000000a7`, `aa`, `ab`): override 4.0 / 0.07 tracks slightly better than 5.0 / 0.04 (RMS error > 60 mph 0.067 vs 0.071–0.088 m/s², curve overshoot 0.27 vs 0.31–0.34) with a faster torque command at 35–60 mph; the Lateral Jerk controller tracks the same and moves the wheel more; `EnforceTorqueControl=0` was best (0.058, overshoot 0.18). Different roads and short routes: leads, not an A/B. None passes the turn bookmarked on 11-12.
- **October findings read against the current setup:** October ran `LatControlTorqueV0` without Enforce or override, so its baselines are not comparable; the removed audio gate guarded a 5-of-21 cold-start crash (none reported so far); `0x484` remains unproven; no tuning fix for the weave was found.
- **"Take a break" identified:** camera LKAS12 (`0x53E`, bus 2, 10 Hz, 8 bytes) `CF_LkasDawStatus` counts 5..1, then reads 6 with bit 44 set for 4.0 s ending at the user's bookmark (`a7`, 1107.2–1111.2 s). 40 of 50,208 frames. The car has no menu switch for it.
- **Fix `4525e88`** on `sunnypilot/g70-fingerprint` (pushed): the panda blocks forwarding of `0x53E` (`check_relay` TX entry, firmware rebuilt, sha256 `f99ab974…`); sunnypilot re-sends the camera's LKAS12 with the warning replaced by the last normal level; LKAS12 DBC extended to 8 bytes. G70 2024 only. Offline: all 51 logged payloads round-trip exactly and only the warning payload is altered. **Tests not run; not yet confirmed in the car.**
- **Device (user-authorized):** installed `4525e88` at 12:24Z from a bundle, rollback branch `g70-fingerprint-prev` → `c4776c4`, reboot; afterwards clean, no alerts, panda flashed.
- Open: confirm the DAW fix and the speed-limit sign on a long drive; `espDisabled` alerts in `a6`/`a7`; `faultTemp` panda status; controller in use with Enforce 0.

## 2026-11-13 (later): Straight-road sway analysis, drive on jerk control with factor 4.5, factor set to 4.8

Details: [docs/findings/2026-11-13-g70-drives-daw-lkas12.md](docs/findings/2026-11-13-g70-drives-daw-lkas12.md) §7–§10.

- **Straight-road sway measured** (> 60 mph, all drives): 1.5–2 cm RMS per band at 0.1–0.45 Hz; the model asks about 2 m/s² per metre of lane offset and the standard controller answers 60–80° late at 0.3–0.45 Hz. With `LateralJerkTorqueController=1` the lag was 16–47° and the lane motion about 40 % lower, with over-delivery (gain 1.5–1.7) at 0.45–1 Hz. Small samples (51–133 s per new configuration).
- Source fact: the jerk extension is selected by its own param; the override values apply only with `EnforceTorqueControl=1`.
- **Drive `000000ac`** (4.5 / 0.07, Enforce 1, Jerk 1): RMS error 0.051 m/s² above 60 mph and 0.074 at 35–60 mph, curve shortfall 13 %, lowest lane motion so far, 0.45–1 Hz gain down to 1.18 / 0.85.
- **LKAS12 re-send confirmed working** on `4525e88`: 18,690 frames at 10 Hz, 3 differing from the camera's latest. The camera's status only reached 3, so the warning block is still untested.
- **Device settings (user-approved):** factor 4.0 → 4.5 and Enforce on before `ac`; factor 4.5 → 4.8 after it (not yet driven).
- Also seen in `ac`: `stockFcw` once, `espDisabled` once, `faultTemp` panda status.

## 2026-11-16: Six drives on factor 4.8, loop model of the straight-road sway, steering-delay offset

Details: [docs/findings/2026-11-16-g70-straight-sway-loop-model.md](docs/findings/2026-11-16-g70-straight-sway-loop-model.md).

- **Drives `ad`–`b4`** (Jerk on, 4.8 / 0.07): with 532 s of straight road above 60 mph the jerk controller holds about 30 % less lane motion at 0.2–0.45 Hz than the first setup, with about twice the wheel motion at 0.45–0.7 Hz. 4.8 gave nothing over 4.5 and was slightly weaker in curves.
- **Source fact:** on a straight the friction setting is the largest feedback gain (slope `friction / 0.2`); the override factor does not change it.
- **Loop model** (`tools/drive-eval/loopfit.py`): plant identified from 114 windows; fitted to five configurations it needs 0.15 s of extra delay. No torque-parameter setting lowers both lag and torque activity.
- **Change `dbc2916`** (pushed, installed 12:17Z, user-authorized): lagd adds an optional offset from `/data/g70_lat_delay_offset` to the published steering delay. Python only.
- **Device settings:** override 4.8 / 0.07 → 4.5 / 0.05, delay offset 0.12 s. Not yet driven.
- **Tools** added under `tools/drive-eval/`.
- LKAS12: re-send fine, warning still not triggered; the filter also cleared camera start-up bit 43 in `b4` and should be narrowed. `espDisabled` blips in five drives, one causing a "TAKE CONTROL" alert.

## 2026-11-16 (later): Narrower attention-warning filter, stability-control blips explained

Details: [docs/findings/2026-11-16-g70-straight-sway-loop-model.md](docs/findings/2026-11-16-g70-straight-sway-loop-model.md) §7 and §9.

- **`9954fdf`** on `sunnypilot/g70-fingerprint` (pushed, installed 12:24Z): the LKAS12 filter now replaces only status 6 and clears only bit 44; camera start-up bit 43 passes through. Offline check on all logged payloads and synthetic cases. Not driven.
- **`espDisabled` blips:** the user confirms they come from switching the car's drive modes and are normal. A switch while engaged raises the "Electronic Stability Control Disabled" alert (`a7`, `ae`). No change made.
- Device: `9954fdf`, settings unchanged (Lateral Jerk on, override 4.5 / 0.05, delay offset 0.12 s), rollback branch `g70-fingerprint-prev` → `dbc2916`.

## 2026-11-16 (evening): Drive on the delay offset, cluster speed-limit report, friction-ramp knob, new settings

Details: [docs/findings/2026-11-16-g70-straight-sway-loop-model.md](docs/findings/2026-11-16-g70-straight-sway-loop-model.md) §10–§12.

- **Drive `000000b5`** (4.5 / 0.05, Jerk on, offset 0.12 s): offset confirmed in the log (published delay 0.29–0.31 s). On 164 s of straight road above 60 mph, lane motion and wheel motion were about 20–40 % lower than on 4.8 / 0.07, except lane motion at 0.7–1.0 Hz; curves (shortfall 0.17) and tracking error (0.071) flat to slightly worse.
- **Cluster speed limit (user report):** dashes where the map speed used to show when no sign is visible. The logs show the nav limit still reaching the camera and the re-sent LKAS12 matching the camera value; no cause found. The sunnypilot OSM data is empty on the device, which is a separate matter. Open, with two tests proposed.
- **`d833479`** (pushed, installed 18:36Z): optional friction-ramp width read from `/data/g70_friction_threshold`, used by both torque controllers.
- **Device settings (user: apply all three):** override 4.5 / 0.05 → 4.2 / 0.07, friction ramp 0.2 → 0.28, delay offset 0.12 → 0.15 s. Not yet driven.

## 2026-11-16 (night): controlsd crash on `d833479` fixed, USB access from a second PC, four settings drives

Details: [docs/findings/2026-11-17-g70-crash-fix-v1-delay-creep.md](docs/findings/2026-11-17-g70-crash-fix-v1-delay-creep.md) §1–§4.

- **Crash (user report, confirmed in swaglog):** on `d833479` controlsd raised `AttributeError: 'LatControlTorque' object has no attribute 'friction_threshold'` as soon as steering engaged. The device runs `LatControlTorqueV0` (`TorqueControlTune` 0.0), which never got the attribute the jerk-aware extension read.
- **Fix `77cc8c6`** (pushed, installed 22:33Z, user-authorized): the extension reads the ramp file itself. Confirmed on `000000bc`: 256 s lat active, one controlsd pid, no traceback.
- **Second PC:** new SSH key (added to GitHub by the user, re-fetched by the device). USB network (NCM) fails against Windows (`Wrong NDP SIGN`); SSH over `adb forward` works, also in the car. The link drops at times; pulls verify by sha256 and retry.
- **Drives `bc`, `bd`, `be`, `bf`** (V0): offset 0.15 s made the wheel busier above 0.7 Hz and was set back to 0.12; ramp 0.35 increased slow lane wander and was set back to 0.28; factor 4.2 did not improve curve shortfall and was set to 4.5 (`bf`, 102 s, best numbers of the set).
- **Tools:** `tools/live/` (live reader, run only with the car off).

## 2026-11-17: V1 controller, delay creep, request smoothing and fixed delay

Details: [docs/findings/2026-11-17-g70-crash-fix-v1-delay-creep.md](docs/findings/2026-11-17-g70-crash-fix-v1-delay-creep.md) §5–§11.

- **Neural-network lateral control assessed offline and not enabled:** the fuzzy-matched `GENESIS_G70` model asks for 55–67 % of the torque this car needs, and it cannot run with Enforce or Lateral Jerk.
- **V1 (`TorqueControlTune` 1.0) with Lateral Jerk, drives `c0`–`c3`:** 10–35 % less wheel motion above 0.7 Hz and lower peak torque in curves; curve shortfall / peak 0.21–0.23 against 0.16–0.17 on V0; overshoot unchanged. **User: V1 felt better; a little hunting on straights that seems to grow over time.** V1 kept. Ramp 0.24 against 0.28 on V1: no change in lane motion at 0.2–0.45 Hz.
- **Finding:** lane motion at 0.2–0.45 Hz stayed at about 0.75–1.2 cm per band across every torque setting and both controllers.
- **Finding:** lagd's own estimate was flat at 0.174–0.179 s without the offset and has risen on every drive since (to 0.233 s), taking the published delay from 0.29 to 0.37 s.
- **`237edfd`** (pushed, installed, user request): optional request smoothing from `/data/g70_lat_smooth`, set to 0.2 s.
- **`466c14c`** (pushed, installed 20:42Z, user request): optional fixed published delay from `/data/g70_lat_delay_fixed`, set to 0.33 s; the offset is ignored while it exists.
- **Device:** `466c14c`, V1, 4.5 / 0.07, ramp 0.24, fixed delay 0.33 s, smoothing 0.2 s; rollback branch `g70-fingerprint-prev` → `237edfd`. **Fixed delay and smoothing not yet driven.**
- **Tools:** `tools/drive-eval/compare_req.py`; route lists updated; V0/V1 setpoint note in the README.
- Tests not run for any of the three sunnypilot commits.

## 2026-11-17 (evening): drive on fixed delay and smoothing, speed-dependent smoothing, cluster prompt traced to SCC11

- **Drive `000000c4`** (V1, 4.5 / 0.07, ramp 0.24, delay fixed 0.33 s, smoothing 0.2 s; request-based numbers): above 60 mph (584 s) RMS error 0.070, lane motion 0.2–0.7 Hz 0.0237, wheel 0.125 / 0.046 (0.2–0.7 / 0.7–4 Hz), the lowest of the V1 set; straight windows (195 s) lane RMS 2.26 / 1.20 / 1.12 / 0.80 cm at 0.1–0.2 / 0.2–0.3 / 0.3–0.45 / 0.45–0.7 Hz, wheel 44–58 % lower from 0.45 Hz up. Curves (11): shortfall / peak 0.22, overshoot / peak 0.20. At 1–10 mph (38 s) wheel rate RMS 13.3 °/s against 3.3–7.1 on earlier drives. **User: busier at low speed, much better on the highway.**
- **Delay:** published 0.330 s throughout; lagd's own estimate stayed at 0.231–0.233 s, the first drive since the offset without a rise.
- **`df21ce2`** (pushed, installed 23:10Z, user request): `/data/g70_lat_smooth` may hold `seconds v_lo v_hi`; set to `0.2 11 20` (none below 25 mph, full from 45 mph). Not driven.
- **Cluster "Use switch or pedal to accelerate" (user report with four bookmarks):** camera SCC11 (`0x420`, bus 2) `SCCInfoDisplay` = 4, i.e. byte 0 bit 3; five periods in `c4`, all at standstill with cruise on, 1.2–1.8 s before bookmarks 1, 3 and 4. Proposal and stage-0 result: [docs/proposals/2026-11-17-g70-scc11-info-display-filter.md](docs/proposals/2026-11-17-g70-scc11-info-display-filter.md). Code on branch `sunnypilot/g70-scc11-filter` (`44ee7de`), **not installable until the panda firmware is rebuilt**.
- **Tools:** `bookmark_bits.py`, `scc11_roundtrip.py`; route lists updated.
- Device: `df21ce2`, rollback branch → `466c14c`. Tests not run.
- **Later:** panda firmware build set up on the second PC; it reproduces the shipped firmware byte for byte. Firmware with the `0x420` entry built and committed to `sunnypilot/g70-scc11-filter` (`5aeff4e`). Not installed.
- **23:24Z, user request ("do both"):** `5aeff4e` installed from a bundle (fast-forward from `df21ce2`, rollback branch → `df21ce2`), reboot; pandad logged "Done flashing" and is running, panda state `noOutput`, no faults; clean tree; filter file absent (pass-through). The signature line was not captured in the logs. Speed-dependent smoothing and the SCC11 re-send are both undriven and will be tested in the same drive.

## 2026-11-18 (00:00–01:30Z): SCC11 pass-through drive, filter enabled, smoothing methods compared offline, partial look-ahead

- **Drive `000000c5`** (847 s, `5aeff4e`, SCC11 pass-through, smoothing `0.2 11 20`): all 42,223 camera SCC11 frames re-sent once and unchanged, counter step 1 throughout, camera-to-request delay median 4.4 ms / max 8.2 ms, one 50 Hz stream on bus 0, no relay or cruise events; six re-sent frames rejected in the 2 s before the panda entered the Hyundai mode (the steering messages show the same at every start); two LKAS11 frames rejected at 673 s when lat control switched off. `interruptRateCan2` is set throughout, as on `c4` with the previous firmware. Steering: no hands-off data below 25 mph; 25–45 mph wheel rate 5.5 °/s (constant smoothing 8.6, none 3.6); above 60 mph wheel 0.7–4 Hz 0.063.
- **SCC11 filter enabled** (user request): `/data/g70_scc11_filter` created 00:11Z. Not driven.
- **Smoothing ramp** moved to 20–25 m/s (45–56 mph) at the user's request: constant smoothing only raised wheel activity below about 45 mph (`c4`).
- **Smoothing methods, open loop** (`tools/drive-eval/plan_dump.py`, `smooth_methods.py`, route `c1`, 513 s hands-off above 60 mph; the request rebuilt from the logged plan matches the logged action to 0.0003 m/s² RMS). Against no smoothing: filter 0.2 s + look-ahead 0.2 s: frame-to-frame change −51 %, request 0.7–4 Hz −21 %, gain at 0.3–0.45 / 0.45–0.7 Hz 1.10 / 1.15, no lag. 0.3 + 0.3: −57 %, −32 %, 1.09 / 1.11. Look-ahead +0.1 s more than the filter: 1.21 / 1.31. Averaging along the plan (±0.2 s): no effect. Two-stage filter with the same lag: worse than single-stage. **Filter 0.3 s + look-ahead 0.2 s: −61 %, −39 %, gain 0.99 / 0.97, 9–15° lag.** Look-ahead alone (+0.1 s, no filter) raises 0.3–0.7 Hz by 10–20 %, which fits the busier wheel seen with the 0.15 s delay offset.
- **`513f72b`** (pushed to `sunnypilot/g70-scc11-filter`, installed 01:29Z, user request): fourth number in `/data/g70_lat_smooth` sets the look-ahead separately from the filter time; set to `0.3 20 25 0.2`. Not driven.
- **Tools:** `scc11_resend_check.py`, `plan_dump.py`, `smooth_methods.py`; route lists updated.
- Tests not run.

## 2026-11-18 (01:39–02:40Z): drives on 0.3 / 0.2 smoothing, attention-warning chime traced to LKAS11

- **Drives `000000c6`, `000000c7`** (`513f72b`; V1, 4.5 / 0.07, ramp 0.24, delay fixed 0.33 s, smoothing `0.3 20 25 0.2`, SCC11 filter file present). Straight windows above 60 mph (307 s): lane RMS 1.59 / 1.14 / 1.36 / 0.71 / 0.43 cm at 0.1–0.2 / 0.2–0.3 / 0.3–0.45 / 0.45–0.7 / 0.7–1.0 Hz (`c4`, 0.2 / 0.2: 2.26 / 1.20 / 1.12 / 0.80 / 0.47); wheel 0.079 / 0.073 / 0.109 / 0.069 / 0.033° (`c4`: 0.060 / 0.058 / 0.064 / 0.051 / 0.024); wheel peak now at 0.39 Hz. The 0.3–0.45 Hz band is worse than with 0.2 / 0.2, against the open-loop expectation. Curves (9): shortfall / peak 0.19, overshoot / peak 0.20. lagd's own estimate 0.236 → 0.247 s with the published delay fixed.
- **Smoothing set back to `0.2 20 25`** (user request).
- **SCC11:** re-send clean on both drives (every camera frame once, unchanged, counter step 1, no relay or cruise events). The camera never sent `SCCInfoDisplay` 4, so the filter was not exercised. Two caught `isotp` assertions from the firmware query at the start of `c7`; fingerprint normal.
- **Attention warning (user report: chime at the bookmark, no text):** `c6` 266.7–270.7 s, camera LKAS12 status 6 with bit 44; the re-sent LKAS12 stayed at level 1, so the 11-13 text filter is confirmed in the car. The camera's LKAS11 had `CF_Lkas_FcwBasReq` (byte 1 bit 7) set 266.6–270.6 s and openpilot's LKAS11 on bus 0 carried it, because `create_lkas11` copies that signal. Over `c1`, `c4`–`c7` the camera set the bit on 800 frames (400 in `c4`, 400 in `c6`), all with the LKAS12 warning active or within 0.1 s before it; `CF_Lkas_SysWarning` is 15 on 61 % of frames and does not mark the warning.
- **`500ba91`** (pushed to `sunnypilot/g70-scc11-filter`, installed 02:37Z, user request): `lkas11_daw_filter` clears the bit while the camera's LKAS12 shows the warning and holds a newly set bit for 0.2 s; a bit set for longer with no warning passes unchanged. That this bit sounds the chime is an inference. Not driven.
- **Tools:** `lkas11_daw_scan.py`; route lists updated.
- Tests not run.

## 2026-11-18 (later): review of straights and turns, controller set to V0 with smoothing, findings written up

Details: [docs/findings/2026-11-18-g70-smoothing-scc11-chime-curves.md](docs/findings/2026-11-18-g70-smoothing-scc11-chime-curves.md).

- **Curves (`tools/drive-eval/curve_position.py`):** the car is inside the lane centre through sustained curves on every setup: 0.36–0.41 m just after entry on V0, 0.33 m on V1 without smoothing, 0.21 m on V1 with the fixed delay and smoothing (`c4`–`c7`, 28 curves), where the median swing is 0.26 m against 0.42–0.58 m. Mid-curve the car delivers 97–101 % of the request on every setup, so the `compare.py` shortfall and overshoot are entry and exit timing. The earlier suggestion that factor 4.5 leaves curves short was wrong.
- **Straights:** V1 has about 30 % more lane motion at 0.2–0.45 Hz than V0 (1.0–1.4 cm against 0.76–1.06 cm per band); the largest band is 0.1–0.2 Hz on every setup, peak at 0.15 Hz. Factor, friction, ramp and smoothing strength do not move the hunting band.
- **Next path:** V0 with the current smoothing, then V1 with stronger feedback if curves suffer; one fixed test route.
- **Device (user request):** `TorqueControlTune` 1.0 → 0.0. Build and all other settings unchanged (`500ba91`). Not driven.
- **Docs:** findings for 2026-11-17 evening to 2026-11-18 written; `curve_position.py` added.

## 2026-11-18 (11:26–19:45Z): V0 with smoothing rejected, back to V1 with a controller-only delay

- **Drives `000000c8`, `000000c9`** (`500ba91`, `LatControlTorqueV0`, smoothing `0.2 20 25`, delay fixed 0.33 s). **User: much worse.** Straight windows above 60 mph (307 s): lane RMS 1.35 / 1.01 / 0.78 / 0.93 / 0.60 cm at 0.1–0.2 / 0.2–0.3 / 0.3–0.45 / 0.45–0.7 / 0.7–1.0 Hz, the lowest 0.2–0.45 Hz values of any setup, but wheel 0.076 / 0.056 / 0.054 / 0.096 / 0.130 / 0.080° with the wheel and actual-lateral-acceleration peaks at 0.78 Hz (act/request gain 1.22, 90° lag, coherence 0.85 at 0.7–1.0 Hz). `c4` (V1, same smoothing): 0.024° at 0.7–1.0 Hz. Curves (14): lane swing 0.64 m against 0.46 m. **Reading:** V0 acts on the request at once while smoothing makes the model aim 0.2 s further ahead.
- SCC11 re-send clean on both; no cruise-held stop. lagd's estimate fell from 0.247 to 0.232 s. Three `controlsMismatch` events in the first 3 s of `c9`, not investigated.
- **`0c19976`** (pushed, installed): optional V1 gains from `/data/g70_v1_gains`; set to 0.9 / 0.2 and then removed before any drive, because a rough closed loop of V1 on the device gave a response of 0.67 at 0.35 Hz (stock 0.70) with 18 % more torque activity.
- **Offline result (rough closed loop, plant gain 3.55, 0.2 s delay, 0.1 s lag, no friction, stock gains):** controller delay 0.53 / 0.43 / 0.33 / 0.25 s gives a response at 0.35 Hz of 0.70 at 40° lag / 0.78 at 34° / 0.83 at 32° / 0.88 at 27°, with unchanged torque activity. With smoothing the controller had been waiting 0.53 s; lagd measures about 0.23 s.
- **`ee06954`** (pushed, installed 19:43Z, user request for a second adjustment): `/data/g70_lat_ctrl_delay` gives the lateral controller its own delay; set to 0.33 s. modeld unchanged. `TorqueControlTune` back to 1.0. Not driven.
- **Tools:** route lists updated.
- Tests not run.

## 2026-11-18 (19:45Z) to 2026-11-19 (02:30Z): sway tool, controller delay 0.33 s then 0.10 s, V1 gain 0.6

Details: [docs/findings/2026-11-19-g70-sway-tool-controller-delay.md](docs/findings/2026-11-19-g70-sway-tool-controller-delay.md).

- **Drives `000000ca`–`000000cc`** (controller delay 0.33 s). On the roads shared with `c4` (stock controller delay): ping-pong 3.6 against 3.4 swings per minute, wobble 3.4 against 2.6. No measurable change. A first reading that this setup was busier compared different roads and is withdrawn.
- **Cluster "hands not detected"** (bookmark in `cb`): openpilot's "Touch Steering Wheel: No Face Detected" alert, sent as LKAS11 `CF_Lkas_SysWarning` 4. Not filtered.
- **SCC11 filter:** first cruise-held stop on `cb`; 82 s of camera `SCCInfoDisplay` 4 sent as 0, re-send clean. Driver confirmation of the cluster and of pulling away is pending.
- **`tools/drive-eval/sway.py`** with `sway_report.html`: swing, train and wobble counts, who-moves split, loop estimate per band, same-road comparison, verdict, and a report page with graphs and a map. `bookmark_context.py` added. Route lists updated in `weave.py`, `compare.py`, `compare_req.py`, `curve_position.py`.
- **Device (user-approved):** `/data/g70_lat_ctrl_delay` 0.33 → 0.10 (about 22:30Z).
- **Drives `000000cd`–`000000d0`** (controller delay 0.10 s), above 60 mph: ping-pong 5.0 → 1.0 per minute, wobble 5.7 → 15.2, follow delay 0.66 → 0.53 s, follow gain at 0.7–1 Hz 0.65 → 1.20. Same road (7.6 min): ping-pong 5.3 → 2.7, wobble 7.2 → 15.2. Only 5.8 min of hands-off straights.
- **Device (user-approved):** `/data/g70_v1_gains` = `0.6 0.15` (about 02:15Z on 2026-11-19), controller delay kept at 0.10 s. Not driven.
- Tests not run. No sunnypilot code change in this period.

## 2026-11-19 (02:30Z–23:50Z): friction ramp 0.40, stock-cruise baseline, first drive with openpilot longitudinal

Details: [docs/findings/2026-11-19-g70-friction-ramp-openpilot-longitudinal.md](docs/findings/2026-11-19-g70-friction-ramp-openpilot-longitudinal.md).

- **`d1`** (controller delay 0.10 s, V1 gain 0.6): wobble 15.7 per minute above 60 mph against 15.2 with the stock gain, busier at 45–56 mph. Driver: worse. Gain file removed, controller delay set to 0.20 s.
- **`d2`, `d3`** (0.20 s): ping-pong 3.0, wobble 11.3 per minute; on 20 shared minutes with the 0.33 s drives, ping-pong 5.1 → 3.3 and wobble 5.5 → 12.6.
- **`d4`** (0.20 s, friction ramp 0.24 → 0.40): on 9.5 shared minutes wobble 11.4 → 2.2, ping-pong 3.6 → 3.5. Driver: highway pretty good, low speed still hunts.
- **`a9b83b1`** (installed): speed-dependent friction ramp; set to `0.24 0.40 20 25`.
- **Stock-cruise baseline** from `c4`–`d4` (121 min cruising): gap 1.11 s on setting 1, 13 stops at 3.1 m, 7 of 13 restarts needing the pedal; openpilot's background planner asked for braking 3.0 s earlier on closing leads. Tools `extract_long.py`, `long_baseline.py`.
- **`cca8ce7`, `4d4ddab`, `6658738`** (installed, panda reflashed to `5277014d…`): HDA11_MFC and LKAS12 stay blocked with openpilot longitudinal; LKAS12 re-sent in both modes.
- **`AlphaLongitudinalEnabled` = 1** (user request).
- **`d5`** (first drive with openpilot longitudinal, speed-dependent ramp): steering a little worse than `d4` (driver and same-road numbers); speed control without faults, but one stop 0.8 m behind a lead, engagement refused from the accelerate toggle, three gap settings, and 8.7 acceleration swings per minute with a lead against 1.8 stock. Tool `long_trace.py`.
- **`87e6a9e`** (installed): optional following times with a fourth gap setting, extra lead distance, engagement from either toggle. Device: friction ramp back to flat `0.40`; `/data/g70_long_follow` = `1.05 1.25 1.45 1.75`, `/data/g70_long_stop_extra` = `2.0`, `/data/g70_long_engage_any` present. Not driven.
- **Tools:** `sway.py` has 20–45, 45–60 and above 60 mph bands; its setup list was trimmed to eight.
- Panda safety tests not run. No test covers the `selfdrived` and `controlsd` changes.

## 2026-11-19 evening (18:50 to about 22:00 local time): cruise fault from the main button, panda rule, close stops, cluster speed, four gap bars

Details: [docs/findings/2026-11-19-g70-openpilot-longitudinal-cruise-fault-gap-ui.md](docs/findings/2026-11-19-g70-openpilot-longitudinal-cruise-fault-gap-ui.md).

- **`d6`** (`87e6a9e`): either-toggle engage and four gap settings work; stop 3.2 m behind the lead; hunting improved (driver).
- **`06a4aa0`** (installed): main button engages at the current speed, lead-departure bit cleared in LKAS12, gap floor 0.9 s; setting 1 at 0.99 s; steering delay 0.15 s.
- **`d7`–`d9`: cruise fault** 1.4 s after the first main-button press. The panda only allowed controls after set or resume, rejected SCC12 (25 frames), and the ESC raised `ACCEnable` 3. Caused by `06a4aa0`; the device-side test had not included the panda. `g70_long_engage_main` removed.
- **`9d84a23`, `de7b8cf`** (installed, panda reflashed to `c9c5f7f0…`): the main button enters controls when it turns main cruise on; turning it off exits. **Panda safety tests built and run on the comma for the first time:** 9 bookkeeping failures left by the earlier TX-list changes fixed, new test added, full suite 9232 OK; the logged fault replayed with 25 of 25 rejected frames accepted. `g70_long_engage_main` created again.
- **`da`, `db`**: main button engaged four times without a fault; lead-departure announcement hidden; a stop 0.7 m behind the lead; cluster 1.9 % above the controlled speed; steering delay 0.15 s no better than 0.20 s on 10.7 shared minutes.
- **`671d3db`, `cdc921c`** (installed): set speed taken as cluster speed (`g70_long_cluster_speed`); the plan asks for a stop below `g70_long_stop_speed` = 1.0 m/s while braking. Replay of `db` through the installed planner: stop requested with 4.5 m to go instead of 1.0 m.
- **`b451982`** (installed): gap floor 0.7 s; setting 1 at 0.75 s (user request; about 1.0 s at 72 mph with the fixed 8 m). Steering delay back to 0.20 s.
- **`9aa2965`** (installed): four distance bars on the comma screen with four gap settings, rendered and approved before installing; equal 4 px gaps after the first layout was rejected.
- **`5ad67b7`** (installed): the gap reader re-reads at once on a disagreement; the cluster had shown three bars for up to 0.5 s when cycling from setting 1 to 4.
- **Tools:** `replay_fault.py`, `replay_planner.py`, `render_gap_ui.py`, `long_scan.py`; `sway.py` setup list updated.
- Not driven: everything after `de7b8cf`.
- **Dates:** from this entry on, dates and times in the notes are local time (US Eastern). Earlier entries are in UTC and marked with Z.

## 2026-11-19 late evening to 2026-11-20 morning (local time): fan readout, following distance verified per step, 0.69 s, low-speed friction ramp

Details: [docs/findings/2026-11-20-g70-gap-verification-fan-readout-pc-logs.md](docs/findings/2026-11-20-g70-gap-verification-fan-readout-pc-logs.md).

- **System load and temperature** read from the logs: `db` warmed from 37 to 68.6 °C in 10.8 min with the fan at 30 %; the hottest run on the device is `b3` (2026-11-15, stationary, 76.5 °C, intake air to 56 °C, fan to 67 %). Thermal status ok on all.
- **`bb1c191`** (installed): fan readout in the top right of the driving screen (`/data/g70_ui_fan`). Rendered and approved first. Driver: worked well.
- **Screen overlap check** (`render_screen_map.py`): the fan readout shares no pixels with anything; the four gap bars share 264 px with the lane-change arrow (stock three bars: 59). Bars left as they are (user).
- **Drives `dc`, `dd`, `de`** (0.75 s gap, controller delay back to 0.20 s): gap 34.5 m at 75 mph (expected 33.3); set speed matches the cluster (+0.32 mph against +1.45); acceleration swings with a lead 1.7 per minute (stock 1.8); one slowdown at −2.99 m/s². Highway lane movement 2.98 cm at 0.2–0.7 Hz (previous 3.90, best 2.44). 20–45 mph on `dc`: 13.2 ping-pong swings per minute.
- **Following distance per step** (`gap_check.py`, `gap_speed.py`, `gap_safety.py`): 1.25 s → 40.1 m at 61 mph, 1.05 s + 2 m → 42.0 m at 74 mph, 0.99 s → 38.9 m at 68 mph, 0.75 s → 34.5 m at 75 mph, each within about a metre of time x speed + 6 m + extra. Against the stock cruise's closest setting, 0.75 s is 2 m closer at 70–75 mph.
- **`657c56a`** (installed): following-time floor 0.6 s. Device: `/data/g70_long_follow` = `0.69 1.25 1.45 1.75` (user request, a further 2 m). Not driven.
- **Device:** `/data/g70_friction_threshold` `0.40` → `0.24 0.40 13 18` against the low-speed hunt. Not driven.
- **Tools:** `pclog.py` reads rlogs on the PC (pycapnp, zstandard); `gap_check.py`, `gap_safety.py`, `gap_speed.py`, `render_fan_ui.py`, `render_screen_map.py`. `sway.py` setup list updated.
- The comma was not reachable over wifi from the PC; pulled over USB.

## 2026-11-20 (local time): fan readout off

- **Device (user request):** `/data/g70_ui_fan` removed while parked, so the fan readout is no longer drawn. The code (`bb1c191`) stays; create the file and reboot to show it again.
- Stopping the screen process to apply it did not bring it back (the manager does not restart it), so the comma was rebooted. It did not reappear over USB afterwards, so the screen after the reboot was not checked from the PC; the driver confirmed it came back on.

## 2026-11-20 afternoon (local time): restart delay, firm stops, 0.69 s driven, low-speed steering look-ahead

Details: [docs/findings/2026-11-20-g70-restart-delay-stops-low-speed-steering.md](docs/findings/2026-11-20-g70-restart-delay-stops-low-speed-steering.md).

- **Drives `df`, `e0`** (0.69 s gap): distance 25.7 / 28.8 / 32.0 m at 60-65 / 65-70 / 70-75 mph, within about 1.5 m of the setting. Stops behind a car now 4-5 m back (early stop request works). One slowdown at the -3.5 m/s2 limit behind a braking lead.
- **Restart behind a lead** (`restart_delay.py`): first movement 1.5-2.15 s after the lead's.
- **`bb68347`** (installed about 14:50): `g70_long.QuickStart`, `/data/g70_long_start` = `1.2`. Driven on `e1`: the request went out and the car still took 1.0-1.2 s to move; no gain.
- **Drive `e1`:** highway steering the best since `d4` (ping-pong 2.4 per minute, large swings 0.37) with no steering change since the weaker morning drives. Stops end 3.2-5.5 m back with the last 2 s at -0.6 to -1.0 m/s2 (driver: firm, far back).
- **Steering check** (`lat_state.py`, `sway_vs_lead.py`): no setting, learned value, timing, load or following-distance cause for the morning result. A suspected link to openpilot longitudinal is withdrawn after `e1`; the difference is the route.
- **Device (about 17:05):** `/data/g70_long_stop_speed` `1.0` -> `0.6`. Not driven.
- **`e3f7ac8`** (installed about 17:20): early restart stage (second number in `/data/g70_long_start`, set to `1.2 0.3`), and extra model look-ahead at low speed (`/data/g70_lat_lookahead_low` = `0.12 13 18`). Replayed over ten drives the early stage begins 0.2-0.8 s before the logged stop release; 4 of 19 starts are behind a lead that crept and stopped. Not driven.
- **Tools:** `restart_delay.py`, `replay_quick_start.py`, `lat_state.py`, `sway_vs_lead.py`; setup lists in `sway.py`, `gap_check.py`, `gap_safety.py`, `gap_speed.py` updated.

## 2026-11-20 evening (local time): hard braking behind a slowing lead, gap 0.69 s -> 0.85 s

Details: [docs/findings/2026-11-20-g70-hard-braking-behind-a-lead.md](docs/findings/2026-11-20-g70-hard-braking-behind-a-lead.md).

- **Driver:** firm braking also at higher speed. **Plotted** all 33 substantial braking events of `df`, `e0`, `e1` (`brake_events.py`, `brake_plot.py`): seven at 3.0 m/s2 or more, up to 70 mph; the car starts a median 1.3 s after the lead and brakes harder than it in 20 of 29.
- **Replayed through the real planner on the parked comma** (`replay_lead_brake.py`, `replay_plan_variants.py`; unchanged replay matches the log at 0.999): assuming the lead keeps braking, smoothness weights x 0.4, and reading the plan 0.3 s further ahead each move the start of braking by a median 0.00 s (at best 0.3-0.5 s on highway events). The first had been recommended and written; it was not committed or installed.
- **Plan source** (`plan_source.py`): the driving model's request is in the planner's choice with experimental mode off; it starts the braking in 23 of 38 stretches (all below about 55 mph). The strongest request comes from the lead plan (-3.0 to -3.5 where the model asks -1.05 to -2.2).
- **Device (about 18:20, user-approved):** `/data/g70_long_follow` = `0.85 1.25 1.45 1.75`. No reboot needed. Not driven.

## 2026-11-21 morning (local time): a 1.0 m stop, the car's creep, gentler final ramp, factor 4.5 -> 4.2

Details: [docs/findings/2026-11-21-g70-close-stop-creep-soft-stop-ramp.md](docs/findings/2026-11-21-g70-close-stop-creep-soft-stop-ramp.md).

- **Drives `e2`, `e3`.** The driver changed the lateral acceleration factor override from 4.5 to 4.2 between them; 3.8 and 2.4 minutes above 60 mph on different roads, not enough to judge. `e2` matched the previous morning on shared road.
- **Stop 1.0 m behind a lead** (`e3`) with the stop request at 0.6 m/s: the car held 1.9-2.0 mph for 3 s against a request of -0.35 m/s2 and closed 2.8 m. The car creeps at about 0.9 m/s; the stop-request speed has to stay above that.
- **Device (about 07:55):** `/data/g70_long_stop_speed` `0.6` -> `1.0`.
- **`ac2bdcb`** (installed about 08:00): `g70_long.soft_stop_accel` in `longcontrol.py`; `/data/g70_long_stop_soft` = `-0.8` keeps the command from going below that while the car still rolls in its final stop. Never less braking than the plan or than already commanded; stock again after 2.5 s. Not driven.
- Not tested on these drives: the 0.85 s gap (two bars were selected), the early restart release (needs 3 m of gap), the low-speed look-ahead (no hands-off driving under 45 mph).

## 2026-11-21 (local time): sunnypilot g70-2024-new tested, MDPS12 relay and SCC14 counter ported

Details: [docs/findings/2026-11-21-g70-sunnypilot-g70-2024-new-test-and-port.md](docs/findings/2026-11-21-g70-sunnypilot-g70-2024-new-test-and-port.md).

- **Driver installed sunnypilot `g70-2024-new` @ `ffb5a06`** (a full reset of the comma). Same firmware fingerprint as ours; factor 3.45, friction 0.09, steering ratio 15.0, a damping feed-forward above 45 mph, MDPS12 spoofed to the camera, SCC14 counter and checksum.
- **Drive `00000003` on it:** no faults or grasp warning. Fast steering wobble 92-101 per minute above 60 mph (ours on the same road 2.3-7.7); torque command reversing about 190 times a minute above 70 mph and 134 below 45 mph. Cluster 1.45 mph over the set speed; crept to 0.7 m behind a stopped car. Feedback drafted for the driver to post.
- **Steering ratio by wheel angle** from the logs: 13.75-14.4 near centre, about 11 beyond half a turn.
- **`87ae226`, `cf0e989`, `2a81f61`** on `sunnypilot/g70-scc11-filter`: MDPS12 (`0x251`) blocked towards the camera and relayed by openpilot, unchanged unless `/data/g70_cam_mdps12` exists (then "steering assist unavailable"); SCC14 counter and checksum with `/data/g70_long_scc14_counter`; `CF_Mdps_Rsv32` for the three bits the steering unit always sets. Checked on 72,179 logged frames; safety tests 9232 OK on the comma; firmware `cb6201ae…` (signature `9209954232d5bbba`).
- **About 18:10:** our branch `2a81f61` put back on the comma from GitHub, panda flashed, option files and settings written back from the notes, both new options off. Not driven. The other install is kept at `/data/openpilot_g70new`.
- **Tools:** `mdps12_check.py`; `sway.py` setup list rewritten.

## 2026-11-22 (local time): MDPS12 relay driven, factor 4.2 and look-ahead measured, sunnypilot's update installed for a retest

Details: [docs/findings/2026-11-22-g70-mdps12-relay-driven-sunnypilot-retest-install.md](docs/findings/2026-11-22-g70-mdps12-relay-driven-sunnypilot-retest-install.md).

- **Drives `00000005`, `00000006`** (2026-11-21 evening, our `2a81f61`, both new options off): 151,816 MDPS12 frames relayed to the camera, all with valid checksums, no gap over 23 ms, no relay fault, nothing new on the cluster or in the events. The counter skipped a step on about 4 % of frames.
- **Soft stop ramp:** command held at -0.8 m/s2 while rolling (down to -1.9 before); last 2 s mean -0.50 to -0.62 (before -0.60 to -0.70); three stops, 4.2-6.5 m back. **Restart:** first movement 1.5 and 1.8 s after the lead.
- **Steering at factor 4.2** (after dark): ping-pong 5.1 per minute above 60 mph and 1.7 trains per 10 min; worse than 4.5 on the two afternoon-route comparisons. 30-45 mph with the low-speed look-ahead: 31 wheel swings per minute against 14.
- **`1064526`** on `sunnypilot/g70-scc11-filter`: the relay uses its own counter, one step per frame sent. In the kept copy on the comma; not driven.
- **Device:** `/data/g70_lat_lookahead_low` removed. sunnypilot `g70-2024-new` @ `4e6c248` (damping feed-forward removed) installed unmodified, steering settings at its defaults, panda flashed to its firmware; our branch kept at `/data/openpilot_ours`.

## 2026-11-22 evening to 2026-11-23 (local time): standard-value steering tests on sunnypilot's branch, its third tune installed

Details: [docs/findings/2026-11-23-g70-sunnypilot-branch-standard-value-tests.md](docs/findings/2026-11-23-g70-sunnypilot-branch-standard-value-tests.md).

- **`00000007`, `00000008`** (`g70-2024-new` @ `4e6c248` as published): highway wobble 12 per minute (first test 100), torque command still reversing about 100 times a minute above 70 mph, 20-45 mph unchanged, no faults. Feedback drafted for the driver.
- **Local edits of the standard values only** (never committed): 4.5 / 0.04 (`00000009`, `0000000a`) removed most of the chatter and added about 40 % lane movement; 4.0 / 0.04 (`0000000c`) kept the chatter low and brought the large swings to 0.27 per minute, the best setup; 20-45 mph improved on none.
- **Neural-network control with the older G70's model** (`0000000b`): about 230 torque reversals a minute, a take-over every 26 s. Switched off.
- **Looked up:** the per-car torque hook has no speed input; no public routes for this car other than the owner's own from February 2024.
- **Device (2026-11-23):** local edits discarded; sunnypilot `g70-2024-new` @ `9dd31d0` installed unmodified (factor 2.5, friction 0.055, torque limit 270 with rate limits 2 / 3; in torque counts about the same steering strength as before with the friction snap cut from 173 to 74). Not driven.

## 2026-11-23 morning (local time): first drive on sunnypilot's third tune

Details: [docs/findings/2026-11-23-g70-sunnypilot-third-tune-drive.md](docs/findings/2026-11-23-g70-sunnypilot-third-tune-drive.md).

- **Drive `0000000d`** (`g70-2024-new` @ `9dd31d0`, unmodified): above 60 mph ping-pong 2.2 per minute (ours 2.4), lane movement 3.5 cm (ours 3.0), fast wobble 7.9 per minute (its second tune 12.0, the local 4.0 / 0.04 test 2.0, ours 2.7); the loop still over-answers at 0.7-1 Hz. 20-45 mph: 30 wheel swings and 118 torque reversals per minute (ours 17 and 33). Torque command at most 37 % of the 270 limit.
- **Bookmarks:** highway hunting at 71 mph (44 cm of lane range in 40 s); the camera's lead-departure flag for 4.1 s, which that branch forwards to the cluster and ours clears.
- No device change. Feedback drafted for the driver; suggested next step on that branch is a factor of about 2.8.

## 2026-11-23 afternoon (local time): factor 2.8 tested locally, sunnypilot's fourth tune installed

Details: [docs/findings/2026-11-23-g70-factor-2.8-test-sunnypilot-fourth-tune.md](docs/findings/2026-11-23-g70-factor-2.8-test-sunnypilot-fourth-tune.md).

- **Local edit on `g70-2024-new` @ `9dd31d0`:** factor 2.5 -> 2.8, to match the steering strength of the best standard-value test. **Drive `0000000e`:** wheel reversals 41 -> 22 per minute above 60 mph, but ping-pong 2.2 -> 4.9, lane movement 3.5 -> 4.5 cm, take-overs above 45 mph 3.5 -> 29 per 10 minutes. Not an improvement; reverted. Only 2.4 minutes of hands-off straight highway, on a different road from the 2.5 drive.
- **Same road as our branch** (about 2 minutes): lane movement 4.6-4.8 cm against 1.8-2.7 cm.
- **sunnypilot pushed `f239548`:** factor 2.5 -> 2.7, nothing else. Installed unmodified, rebooted. Not driven.

## 2026-11-23 evening (local time): sunnypilot's fourth tune (2.7) driven, live watch, take-a-break warning, a correction

Details: [docs/findings/2026-11-23-g70-sunnypilot-fourth-tune-drive-daw.md](docs/findings/2026-11-23-g70-sunnypilot-fourth-tune-drive-daw.md).

- **Drive `0000000f`** (`g70-2024-new` @ `f239548`, unmodified): on 11.4-11.5 minutes of road shared with our `d4` and `e1`, ping-pong 6.9-7.2 per minute against 3.2-3.4, lane movement 3.2-3.3 cm against 2.2-2.3, wobble 3.1-3.4 against 1.1-1.2. Above 60 mph wobble 4.2 per minute and ping-pong 6.9, its highest; below 60 mph its calmest (20-45 mph: 30 torque reversals and 8.5 wheel swings per minute; ours 33 and 17).
- **Live watch:** with the PC on a hotspot travelling with the car, a small read-only script on the comma reported steering once a minute for 12 minutes of the drive.
- **Take-a-break warning** at the driver's bookmark: camera LKAS12 status 6 with bit 44 for 3.9 s, forwarded unchanged by that branch.
- **Correction:** the reading that the camera's attention state stayed at its lowest level on that branch (2026-11-21, repeated on 2026-11-22 and 2026-11-23) used the wrong LKAS12 field and is withdrawn; the MDPS12 spoof does not stop the take-a-break warning. The three documents are marked.
- No device change.

## 2026-11-24 to 2026-11-25 morning (local time): settings-only tuning on sunnypilot's branch, the steering identified, back to our branch

Details: [docs/findings/2026-11-25-g70-sunnypilot-settings-tests-steering-identification-return.md](docs/findings/2026-11-25-g70-sunnypilot-settings-tests-steering-identification-return.md).

- **Eight drives on `g70-2024-new` @ `f239548`** (`00000010` to `00000017`), the branch itself unmodified except for one drive with a local screen edit. Changed through its own settings: torque learner off (it had reached 100 % and was moving 2.7 / 0.055 toward about 3.1 / 0.09), controller v1, factor by override (2.5, 3.1, 2.3), a fixed 0.33 s delay.
- **Best settings-only setup there:** v1, 2.5 / 0.055, delay 0.33 s. v1 cut the fast wobble to about a third; the delay made the swings smaller; factors 2.3, 2.7 and 3.1 all swayed more. Still behind ours on the same road (ping-pong 4.2-4.3 per minute against 3.1-3.4, lane movement 3.2 cm against 2.2-2.45).
- **Steering identified from logs:** delay 0.18-0.28 s; friction 5-7 counts on highway straights; stiffness 44-52 counts per m/s2 on straights against 75-88 in turns; torque need flat with speed from 35 mph up. On straights the torque varies by about 9 counts, so the car steers inside its friction band much of the time.
- **Our controller follows its request about six times more closely** than that branch's best setup on the highway (0.011-0.012 m/s2 rms against 0.068-0.073).
- **Not achieved:** a tune that is stable by calculation; the loop model built from the identified steering does not reproduce the measured response.
- **Built on our branch, off by default, not installed (`74ef2dc`, pushed):** a G70-only torque curve (`/data/g70_lat_torque_curve`) and a steering-wheel movement bar (`/data/g70_ui_steer_bar`).
- **Take-a-break warning** again on that branch (`00000017`, bookmarked), forwarded to the cluster; ours blocks it.
- **Device, 2026-11-25 about 07:17:** back on our branch `1064526` with factor 4.5 and the other settings as last run; `/data/g70_cam_mdps12` on for the first time. Not driven.
- **Withdrawn during the session:** that low-speed hunting was mostly gone on the 2.7 tune; that the car needs 38 % more torque at low speed; that factor 3.1 would reduce the sway. See section 8 of the findings.
- **Checksums and counters checked** on what our branch sends (drive `00000006`): valid on MDPS12, LKAS11, SCC12 and FCA11; SCC11 and LKAS12 carry none; **SCC14 was going out with counter and checksum zero**. `/data/g70_long_scc14_counter` turned on 2026-11-25 about 07:40, reboot. Not driven.
- **Delay measured against the vehicle's yaw rate** (0.1-0.6 Hz): on our branch 0.28 s at 30-45 mph, 0.33-0.34 s at 45-60, 0.33-0.39 s at 60-70, 0.45-0.46 s above 70 mph; on sunnypilot's branch 0.19-0.28 s. The planner's 0.33 s fits 45-70 mph and is about 0.1 s short above 70. `/data/g70_lat_smooth` set to `0.2 20 25 0.3` (planner delay 0.43 s from 56 mph), 2026-11-25 about 08:05. Not driven.

## 2026-11-25 afternoon (local time): first drives back on our branch, the look-ahead test fails, curves in three phases

Details: [docs/findings/2026-11-25-g70-first-drives-back-lookahead-curves.md](docs/findings/2026-11-25-g70-first-drives-back-lookahead-curves.md).

- **Drives `00000018`, `00000019`** (our branch `1064526`, daylight). SCC14 counter and checksum valid on every frame; MDPS12 to the camera as "unavailable" with valid checksum and no counter skips; no fault, no camera warning.
- **Look-ahead 0.3 s above 56 mph (`/data/g70_lat_smooth` `0.2 20 25 0.3`): worse.** Wobble 13.0-13.6 per minute above 60 mph against 2.0-2.7; on 9 minutes of road shared with `d4` and `e1`, lane movement 3.34-3.55 cm against 2.21-2.30 and wobble 14.5-14.9 against 1.0-1.2; ping-pong not improved. The recommendation that led to it (a longer planner delay above 70 mph) was wrong: the look-ahead beyond the filter's lag raises the planner's reaction at 0.45-1 Hz.
- **Curves** (87 highway sweepers over all setups): turn-in toward the inside, 16-20 cm inside mid-turn, about 12 cm outside just after the exit, the same at 0.21 and 0.33 s of delay on sunnypilot's branch. Mid-turn lane movement is the same on both branches (2.7-2.9 cm); ours is only better on straights.
- **Found, not new:** the panda's `interruptRateCan2` temporary-fault flag on every sample since at least `d4`; one blocked message per second with openpilot longitudinal.
- **Device:** `/data/g70_lat_smooth` back to `0.2 20 25` about 16:00.
- **Drive `0000001a`** (look-ahead back at 0.2, late afternoon, heavy traffic): messages valid on every frame again, no fault. Wobble 3.1 per minute above 60 mph (13 with the look-ahead). On 11 minutes shared with `d4` / `e1`: lane movement 2.81-2.97 cm against 2.19-2.40, ping-pong 4.3-4.6 against 2.7-3.1; same settings, not attributed to one. Only 2.7 minutes of hands-off low-speed driving: no baseline yet. Section 5a of [docs/findings/2026-11-25-g70-first-drives-back-lookahead-curves.md](docs/findings/2026-11-25-g70-first-drives-back-lookahead-curves.md).
- **`tools/drive-eval/drive_quality.py`:** one command that reads a drive's rlogs on the PC and prints a rated scorecard (steering by speed band, low speed, curves, take-overs, speed control, messages and faults) against baseline drives, with an HTML copy and a trend table. Baseline set from `d4` and `e1`.

## 2026-11-26 (local time): the left lean, an offline model replay, and a view-shift option

Details: [docs/findings/2026-11-26-g70-left-lean-model-replay-view-shift.md](docs/findings/2026-11-26-g70-left-lean-model-replay-view-shift.md).

- **The car sits left of the lane centre on the highway on every drive** (ours 14-29 cm, sunnypilot's 1-23 cm), pointed out by a comparison from another project.
- **Offline replay of this build's driving model** (`driving_supercombo.onnx` at `066c0e2`) on recorded video of `0000001a`: lane lines within 1.3 cm of the log, the same 15 cm left position, desiredCurvature at r 0.9998. The model plans to stay there; the lean is its own line.
- **A view shift moves it:** the model, shown the car 10 cm further left, plans about 6 cm right within 3 s and asks for 0.048 m/s2 more to the right; symmetric and close to linear.
- **`8c1c374` (pushed):** `/data/g70_view_shift` (metres, + = car further right). **Installed with 0.10**, reboot; modeld imports with the value. Not driven.
- **Long drives `0000001c`, `0000001d`** (90 min each, settings of `d4` / `e1`, before the view shift): on 10 shared minutes `0000001d` had twice the slow swings and 40 % more lane movement than `d4` / `e1` with identical settings and calibration; drive-to-drive noise is as large as most effects tested lately. Straights: the controller follows closely, the request is busier. Curves at 45-60 mph: 0.90 of the request delivered, 0.41 s late on entry. **Plan (driver-approved): after a view-shift-only drive, factor 4.5 -> 4.2 over a long drive.** Details: [docs/findings/2026-11-26-g70-long-drives-noise-curve-delivery.md](docs/findings/2026-11-26-g70-long-drives-noise-curve-delivery.md).

## 2026-11-27 (local time): the view shift driven, factor 4.2 set

- **Drives `0000001e`-`00000023`** with the 10 cm view shift. Replay with and without the shift on five highway minutes: the shift was in force (replay with it matches the log within 0.3 cm); **true position 10.1-10.3 cm left of centre, from about 19.** Highway steering quality within the usual spread (`00000022`: lane movement 2.53 cm, slow swings 2.6 per minute).
- **Device:** factor override 4.5 -> 4.2 (planned curve test), view shift kept at 0.10. Not driven.

## 2026-12-01 (local time): factor 4.2 drives, the view shift turned off

- **Drives `00000024`-`0000002e`** (213 logs, verified; factor 4.2, view shift 0.10). Highway straights above 60 mph: lane movement 2.45-3.00 cm, slow swings 2.3-4.8 per minute (4.5 long drives 3.16-3.30 and 5.2-8.0). Sweepers at 75 mph: 0.95 of the request delivered, as at 4.5. **The 45-60 mph curves were barely driven hands off** (32 s against 275 s on the 4.5 long drives; the driver had hands on for 167 of 199 s in them): the factor test is not answered. Steering was on for 69 of about 210 minutes; `0000002c` was mostly parked.
- **Device:** view shift turned off at the driver's request ("seems to be making things worse"); `/data/g70_view_shift` renamed, reads as 0. Factor stays 4.2.
- **`tools/drive-eval/gyro_hunting.py`:** hunting and wobble measured from the comma's gyroscope (the car's own movement, no camera). Above 60 mph: best drives `d4` / `e1` 1.6-1.8 cm of sway; factor 4.2 drives 1.9; long drives at 4.5 2.1-2.4; sunnypilot's branch 1.8-2.6; the look-ahead test doubled the 0.6-2 Hz wobble.

## 2026-12-02 (local time): first drives without the view shift, factor 4.2 kept

- **Drives `0000002f`-`00000031`** (factor 4.2, view shift off; 62 logs verified). Highway position back to 17-21 cm left of centre. Gyro hunting above 60 mph: sway 1.86 cm, swings of 8 cm or more 0.29 per minute (best drives `d4` / `e1` 1.73 and 0.64; 4.5 long drives 2.22 and 1.24). Sweepers at 75 mph unchanged (0.95 delivered). Still no hands-off 45-60 mph curve.
- **Decision (driver):** factor 4.2 stays as the standard setting. Whether it fixed the late entries in firmer 45-60 mph curves is still untested.
- **Where the highway torque activity comes from** (above 60 mph, straights, hands off): the model's request 50-62 % in the hunting band and 45-73 % at 0.6-3 Hz, the feedback 35-48 % and 28-56 %, the friction term about 6 % of the fast part. So the friction ramp and the torque curve are not the levers for smoothness.
- **Offline request smoothing on `00000030` / `0000002e`** (`smooth_methods.py`, plans rebuilt on the PC): 0.3 s filter with 0.3 s look-ahead has 12-15 % less 0.7-4 Hz content than the current 0.2 / 0.2, with the same hunting-band response (1-3 degrees more lag); 0.2 filter with 0.3 look-ahead (the failed road test) shows the most fast reaction, as it did on the road.
- **Device:** `/data/g70_lat_smooth` 0.2 20 25 -> **0.3 20 25** (2026-12-02), previous file kept. Not driven. Next candidate after it: a lower highway feedback gain (`/data/g70_v1_gains`), as a separate drive.
- **Around 45 mph, from the gyroscope** (steering on, hands off): swings of 8 cm or more 2.3-4.8 per minute at 35-55 mph on recent and long drives (best drives 0-2.0; above 65 mph 0.5-1.2); about 66 minutes hands off at 35-55 mph across the recent drives with almost no take-overs. The car answers the request in about 0.38 s at 40-50 mph (planner 0.33 s). The stock feedback gain is about 1.6 at 45 mph against 0.8 on the highway, and the feedback is about half of the 2-7 s band torque at 30-60 mph.
- **`3ee8a46` (pushed, not installed):** `/data/g70_kp_mid` = `scale [v_lo v_hi ramp]` scales the v1 feedback gain inside a speed band only (defaults 35-55 mph, 2.5 m/s fades); with 0.7 the gain at 45 mph goes 1.59 -> 1.11, unchanged below 29 and above 61 mph (checked offline). **Plan:** after the 0.3 s smoothing drive, install it at 0.7 and judge on gyro sway at 35-55 mph.

## 2026-12-02 evening (local time): the 0.3 s smoothing driven, the 45 mph gain test installed

- **Drives `00000032`, `00000033`** (smoothing 0.3 s, factor 4.2; 42 logs verified). Above 60 mph, straights, hands off, against `2e` / `30` / `31` at 0.2 s: request jitter 0.7-4 Hz 0.0184 against 0.0213 m/s2 (-14 %, as the offline test predicted), torque 0.6-3 Hz 5.3 against 6.1 counts, wheel 0.6-3 Hz 0.060 against 0.090 degrees, gyro wobble 0.054 against 0.059; gyro sway 1.88 against 1.82 cm (unchanged, as expected). No usable 35-55 mph windows. **Kept.**
- **Device:** fast-forward `8c1c374` -> `3ee8a46` (rollback branch `g70-fingerprint-prev` = `8c1c374`), `/data/g70_kp_mid` = `0.7`: feedback gain 1.59 -> 1.11 at 45 mph, 1.23 -> 0.86 at 55, unchanged at 70 (read back on the comma). Not driven.

## 2026-12-03 (local time): first drives with the 45 mph gain test

- **Drives `00000034`-`00000036`** (`3ee8a46`, `/data/g70_kp_mid` = 0.7, smoothing 0.3 s, factor 4.2; 63 logs verified). At 35-55 mph, steering on, hands off (10.5 min): feedback torque 20.3 against 28.3 counts before (-28 %), tracking error 0.031 against 0.017 m/s2 (about twice as loose). Gyro sway at 35-55 mph on `00000034` (6.2 min): 2.55 cm, 3.4 swings of 8 cm or more per minute, inside the spread of nine earlier drives (1.96-3.22 cm, median 2.18; 0.3-4.7 swings, median 2.0). Finer bands mixed on 2-5 minutes each (45-65 mph better, 35-45 mph worse). No measurable gain so far.
- **Driver's decision:** keep it for more drives.

## 2026-12-03 afternoon to 2026-12-04 (local time): swing filter, speed smoothing, softer stops, corrected sway tool

- **Steering:** the car follows the request at about 1x in every band (calibrated yaw); the remaining highway sway is the model's own lane-holding loop. A swing-band filter on the request (`3acd7fc`, `/data/g70_lat_notch` = `0.5 1.2 0.7`) halved the request at 0.45-0.7 Hz on `00000037`-`0000003b` with no measurable effect on sway; left on. Slow-only look-ahead and small look-ahead steps were tested offline and not pursued.
- **`tools/drive-eval/gyro_hunting.py`** now uses the calibrated yaw (`--raw-gyro` for the old method): the raw-gyro combination leaked body roll above 0.4 Hz. Re-baselined: highway sway 1.64-1.89 cm across every setup since 2026-12-01, within drive-to-drive noise; earlier statements about the 0.3 s smoothing and the filter moving sway are withdrawn as unproven.
- **Speed:** jerks in town came from the planner switching between its lead, cruise and model requests. `205997e`, `/data/g70_long_smooth` = `0.5 0.8` (jerk limit when nothing urgent is asked): upward surges -54 % on the road.
- **Stops:** the body pitches back as the car comes to rest. A brake taper (`8bc6e53`, `/data/g70_long_stop_soft` = `-0.8 -0.45`) was sent but ignored: once SCC12 `StopReq` is set the car runs its own stop. `303895f`, `/data/g70_long_stop_flag` = `0.3`: `StopReq` waits until 0.3 m/s, with fallbacks; installed 2026-12-04, not driven.
- **Device:** `303895f`, rollback branch `g70-fingerprint-prev` = `8bc6e53`. See [docs/findings/2026-12-04-g70-swing-filter-speed-smoothing-stops-yaw-tool.md](docs/findings/2026-12-04-g70-swing-filter-speed-smoothing-stops-yaw-tool.md).

## 2026-12-08 to 2026-12-09 (local time): Smoked Cheddar model, Blendful centring, Predictive speed tuning

- **Steering tests off (2026-12-08):** 11 drives (`0000003c`-`00000046`) with the swing filter and 45 mph gain test read worse on sway (1.99 against 1.75 cm above 60 mph, 2.12 against 1.76 at 45-60); `/data/g70_lat_notch` and `/data/g70_kp_mid` renamed `.removed-2026-12-08`. The later stop flag halved the slowing over the last 2 mph (0.75 -> 0.33 m/s2) and cut the pitch jolt 25 %.
- **Models compared offline:** the four newest comma models replayed on recorded highway video; Smoked Cheddar (2026-11-24) asks for the calmest steering. On the road (`00000047`-`00000049`, our smoothing off to match its runner): request swing -18 %, wobble -33 %, torque -16 %; sway within noise. Kept.
- **Driver's settings from 2026-12-08 about 16:30:** Blendful on, Custom Longitudinal Tuning = Predictive, personality standard, lane-change BSM delay on. Blendful: car 1.7 cm left of centre above 60 mph, from about 17 on every earlier setup; wheel touches 1.3 per 10 min. Predictive: car jerk about 10 % lower, sharp jerks about 40 % rarer; it bypasses our stop flag and taper (its own stop logic), and its two stops had the smallest pitch jolt so far.
- **`gyro_hunting.py --curves`** keeps curved road. See [docs/findings/2026-12-09-g70-smoked-cheddar-model-blendful-predictive.md](docs/findings/2026-12-09-g70-smoked-cheddar-model-blendful-predictive.md).

## 2026-12-09 afternoon to 2026-12-15 (local time): Blendful filter, smoothing reverted, factor 4.6, low-speed delay, Crumbly Cheddar

- **Blendful filter:** `93217b4` low-passes Blendful's correction (`/data/g70_blendful_lp`); it stopped adding to the 3-7 s swings. 45-60 mph read worse with it, so `3742581` limits it to above 60 mph (`1 0.5 1.0 25.9 26.8`, 2026-12-10). Drives `52`-`54`: 1.72 cm straights, 3.56 with curves, car 1.7 cm from centre above 60 mph, the best measured setup.
- **Smoked Cheddar smoothing:** `cec9da9` lets the Model Manager runner honour `/data/g70_lat_smooth`. With `0.3 20 25` (`00000055`) sway rose to 2.87 cm straights; file renamed `.removed-2026-12-11`. Learned values checked over 18 drives: no drift. A zoompilot port was started and cancelled by the driver; nothing changed.
- **Blendful off (driver, 2026-12-11 12:54):** `58`-`5f` (125 logs): sway unchanged (1.67 cm dry, 1.55 rain), car 10 cm left (17-19 on 3.0 m lanes). Rain did not hurt.
- **Steering values:** delay 0.33 s and friction 0.07 match the car; its factor is 4.6-5.0 above 45 mph. **Factor 4.6 from 2026-12-14 13:54** (previous value kept on the device): `60`-`62` above 60 mph 1.44 / 3.08 cm against 1.67 / 3.52, wobble -25 %.
- **Low speed:** the car follows the request; the hunting is the model's. Replay: a longer delay told to Smoked Cheddar moves its reaction about 7 degrees earlier. `6fe6af1` (runner honours `/data/g70_lat_lookahead_low`), installed 2026-12-15 with `0.25 13 18`, rollback `cec9da9`. Not driven.
- **openpilot 1.0** (comma master `5df3948`, 2026-12-15): its Scarab model is Crumbly Cheddar renamed. Device switched to Crumbly Cheddar at the driver's request (Smoked Cheddar selection saved). Not driven. See [docs/findings/2026-12-15-g70-blendful-filter-factor-4.6-low-speed-delay-crumbly-cheddar.md](docs/findings/2026-12-15-g70-blendful-filter-factor-4.6-low-speed-delay-crumbly-cheddar.md).

## 2026-12-15 (local time): EPS angle limit, test option `/data/g70_max_angle`

- Question: the wheel stops near 90 degrees. Cause: upstream's Hyundai fault workaround (`carcontroller.py`, `MAX_ANGLE` 85, 89 frames, 2-frame cut of the steer request), written for "EPS faults if you apply torque above 90 degrees for more than 1 second". That statement is upstream's for Hyundai EPS units in general; no finding here shows this car's EPS faulting, and no drive has been checked for time at 85 degrees or more while engaged. sunnypilot `master` (`3c60e59`, opendbc `bce48b3`) has no low-speed manoeuvring mode and no exemption; its Lateral Maneuver Mode runs small steps at 20 and 30 mph only.
- Built, not installed: `b481428` on top of `6fe6af1` (patch in `sunnypilot-patches/g70-max-angle/`). `/data/g70_max_angle` = a number (cut from that angle) or `off` (never cut); without the file 85 as before. Read once per drive; no panda change (the panda limits how often the request may be cut, not whether). Unit test passes; a 5 s hold at 100 degrees gives 10 cut frames at 85 and none with `120` or `off`.
- Pushed `b481428` to `sunnypilot/g70-scc11-filter` (driver's go-ahead), then `c2f2e1c`: Settings > Vehicle > Hyundai > **Steering Angle Cut (test)**, G70 2024 only, buttons 85 / 95 / 110 / 130 / Off. The menu writes `/data/g70_max_angle` (85 removes it); the car controller re-reads it once a second, so a change applies within about a second, also while driving. Not a param: the prebuilt branch compiles the param list. Unit tests pass; the menu code was exercised off the device with stand-ins for the UI widgets. Not run on the comma; nothing installed.

## 2026-12-16 (local time): port to sunnypilot on openpilot 1.0

- openpilot 1.0 (2026-12-15) has no G70 2024; sunnypilot `dev` `a155964` is on 1.0. Our 51 commits ported onto it as `sunnypilot/g70-1.0` @ `9f7ecdf` (50 commits: 46 ported, the 5 firmware-only ones folded into one rebuild, plus Autospeed changes, a fix and the firmware). Conflicts: upstream method and type renames in the Hyundai car code, the panda safety refactor (`enter_controls()` / `exit_controls()`), 1.0's model/radar lead fusion, two rewritten screen widgets (four gap bars and the steering-wheel bar rebuilt on them).
- Autospeed: quick restart never above the model's target and not while it asks to stop; extra stop distance counted in 1.0's radar fallback; **speed smoothing (`/data/g70_long_smooth`) removed (driver's decision)**.
- Tests found a startup crash (`NameError: CarStateBase` in the Hyundai longitudinal controller, from our late-StopReq option); fixed.
- Panda firmware rebuilt in Linux (`tools/panda-fw/build_fw_linux.sh`, Arm 13.2.Rel1); the unchanged base reproduces the shipped files byte for byte. Ours: signed `f3f2dc26…`, signature `a79d07dc7e05066e`.
- Tests: Hyundai safety and car tests 1,843 passed; all safety modes 10,488 passed. Not run: openpilot-side tests; screens not checked. **Not installed, not driven.** See [docs/findings/2026-12-16-g70-port-to-openpilot-1.0.md](docs/findings/2026-12-16-g70-port-to-openpilot-1.0.md).

## 2026-12-15 evening (local time): openpilot 1.0 port installed on the comma

- Installed `sunnypilot/g70-1.0` @ `9f7ecdf` from the Windows PC over USB (driver's request; parked and offroad). `adb shell` is root on this comma, so no SSH was needed. Cloned on the comma to a separate folder and checked (commit, clean tree, prebuilt marker, firmware `f3f2dc26…`), then swapped at 22:22: the previous install `6fe6af1` is kept at `/data/openpilot_ours`.
- **The 1.0 tree needs AGNOS `20.8-sunnypilot.1`; the comma had 19.9.** Not in the port notes; the driver agreed. The first start flashed the OS (slot B -> A, about 50 minutes on home wifi, one automatic retry), then the panda (signature `a79d07dc7e05066e`, verified by pandad after flashing). Running at 23:15.
- Offroad checks: processes up, no crash; `DisableUpdates` 1; steering and longitudinal params and every `/data/g70_*` file unchanged. **1.0 cleared the Model Manager selection** (its migration and validation of the new model slots); the comma runs the default **Scarab** (same model as Crumbly Cheddar) on the stock `modeld` runner, as the driver wants. Both runners read `/data/g70_lat_lookahead_low`.
- Not yet checked: fingerprint and the model running (ignition on), the Hyundai settings page and the four gap bars. Not driven. Autospeed is new on this car. Swapping back reflashes AGNOS 19.9. See [docs/findings/2026-12-15-g70-openpilot-1.0-install.md](docs/findings/2026-12-15-g70-openpilot-1.0-install.md).

## 2026-12-16 (local time): first drive on 1.0, settings to stock, our UI and the angle cut removed

- **`00000065`** (first 1.0 drive, Scarab, factor 4.6): above 60 mph 1.72 / 3.08 cm (straights / with curves), wobble 0.047 (Smoked Cheddar 4.6: 1.44 / 3.08, 0.033), car 9.3 cm left on 3.0 m lanes (Smoked Cheddar 19). Autospeed: 4 brake take-overs in 15 min, no stop by openpilot, one of them closing late on a slower lead.
- **Settings back to stock** (driver's request): torque override, jerk-aware controller, fixed delay, Predictive and personality to stock; 13 tuning files renamed `.stock-test-2026-12-16`; backup `/data/settings-backup-2026-12-16/`. Message fixes, engagement files and openpilot longitudinal kept.
- **`sunnypilot/g70-1.0`:** `293d682` (gap indicator and DMoji drawn twice), `5694d02` (all our UI back to sunnypilot 1.0; four gap settings removed), `eb5c41f` (`/data/g70_max_angle` removed), `26952f6` (no steering angle cut on the G70 2024). Installed, rollback `g70-1.0-prev` = `5694d02`. Not driven.
- **Tools:** `delay_extract.py` reads 1.0's `deviceMotion`; 1.0 log schema kept in `Documents\DragalPilot\cache\cereal-1.0` and `capnp-1.0`. See [docs/findings/2026-12-16-g70-1.0-first-drive-stock-settings-ui-and-angle-cut-removed.md](docs/findings/2026-12-16-g70-1.0-first-drive-stock-settings-ui-and-angle-cut-removed.md).

## 2026-12-16 evening (local time): stock drives, EPS faults, angle cut restored, highway steering tune back

- **`00000066`, `00000067`** (stock tuning, no angle cut): **14 EPS faults (7 per drive)**, all in slow turns (11-19 mph) with the wheel at 93-200 degrees under openpilot torque; MDPS12 from the rack set `CF_Mdps_ToiFlt` and `CF_Mdps_FailStat`, the panda normal. `00000065` (with the cut) had 27 s past 85 degrees and none.
- Highway on stock steering: straights 1.39 / with curves 3.16 cm, **wobble 0.107** (our tune on `65`: 0.047), torque jitter 10 counts against 3-3.5, car 15 cm left. Live learner: factor 3.30, friction 0.083, delay 0.26-0.27 s.
- **`7dc6236`** on `sunnypilot/g70-1.0`: stock 85 degree angle cut back (driver's request). Installed, rollback `g70-1.0-prev` = `26952f6`.
- **Highway steering tune back** (driver's request): override 4.6 / 0.07 with enforce and `TorqueControlTune` 1.0, jerk-aware controller, and the five steering files from `.stock-test-2026-12-16`, i.e. `00000065`'s setup. Speed control stays stock. Stock state saved in `/data/settings-backup-2026-12-16-stock/`. Not driven. See [docs/findings/2026-12-16-g70-1.0-stock-drives-eps-faults-angle-cut-restored-highway-tune-back.md](docs/findings/2026-12-16-g70-1.0-stock-drives-eps-faults-angle-cut-restored-highway-tune-back.md).
