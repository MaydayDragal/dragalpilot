# G70 2024: port of our branch to sunnypilot on openpilot 1.0 (2026-12-16)

Branch `sunnypilot/g70-1.0` @ `9f7ecdf` in this repo. **Built and tested off the car only: not installed, not driven.**

## 1. What 1.0 is, and why a port

- openpilot 1.0 (released 2026-12-15): **Autospeed** always on (Experimental mode out of beta: the model's own speed request, including stopping at red lights and slowing for curves, is always one of the planner's candidates; the set speed is a maximum), personalities retuned, always-on sleep detection, comma four UI changes.
- Stock openpilot 1.0 does not support the G70 2024 (its list stops at the G70 2022-23). Its `MAX_ANGLE` is still 85.
- sunnypilot `master` moved to 1.0 on 2026-12-15 (`COMMA_VERSION "1.0"`, sunnypilot 2026.003.000); its prebuilt `dev` was rebuilt on it at `a155964` (2026-12-16 02:31Z, from master `db014b0`). The 1.0 `ExperimentalMode` param is gone; the planner always includes the e2e target.
- Steering model: unchanged in practice. The car already runs Crumbly Cheddar, the same model as 1.0's "Scarab".

## 2. How it was ported

Our 51 commits (`d3e1a2f..c2f2e1c`, i.e. everything on `sunnypilot/g70-scc11-filter` up to the 85-degree menu) cherry-picked in order onto `a155964` with `-x`. 46 code commits applied; the 5 firmware-only commits (`5aeff4e`, `4d4ddab`, `6658738`, `de7b8cf`, `2a81f61`) became empty because the binaries were taken from upstream and rebuilt at the end (section 5).

Conflicts and how they were resolved:

| Where | Upstream change | Resolution |
|---|---|---|
| `torque_data/override.toml` | new car on the same line | both kept |
| hyundai `carcontroller.py` / `hyundaican.py` (several commits) | renamed `EsccCarController.update` -> `update_escc`, `LeadDataCarController.update` -> `update_lead_data`, `MadsCarController.update` -> `update_mads`, `LongitudinalController.update` -> `update_longitudinal`; `CanLeadData` annotation -> `LeadData` | new names kept, our lines added; repeated cases resolved by a script that only accepted a resolution when upstream's side was contained in ours after the renames |
| `safety/modes/hyundai_common.h` (main button enters controls) | safety globals moved into `safety.` / `safety_setup.`; `controls_allowed = ...` replaced by `enter_controls()` / `exit_controls()` | our rule rewritten with the new names; `enter_controls()` also resets `heartbeat_engaged_mismatches`, as upstream does for set/resume. Added lines otherwise identical to the installed branch |
| `long_mpc.py` | 1.0 lead prediction fuses the model's lead with radar and falls back to radar when braking hard | 1.0 code kept; our follow time swapped in; our extra stop distance also subtracted in the fallback's distance test (fallback starts no later than stock) |
| `selfdrived.py` | personality updated only when the param changes | kept; our gap-bar sync runs after it |
| `longitudinal_planner.py` | `a_cruise_min`, curve-speed offset on the e2e target | kept; our cluster-speed and early-stop lines added |
| mici `long_indicator.py` | widget rewritten | four-bar layout rebuilt on the new widget: one smaller bar above the stock three, lit by the gap setting. **Not checked on the screen** |
| mici `torque_bar.py` | widget rewritten | `/data/g70_ui_steer_bar` option re-added to the new widget, same behaviour |
| `modeld_v2/modeld.py` | new `light_frame` import | both kept |

## 3. Changes for Autospeed (`cfefb9f`, `3aa36ad`)

- **Quick restart (`/data/g70_long_start`)**: it forced acceleration and cleared the stop request when a lead pulled away from a standstill, capped only by cruise. With Autospeed a lead can pull away at a red light (e.g. turning right). Now it never asks for more than the model's own target and does not act while the model asks to stop.
- **Speed smoothing (`/data/g70_long_smooth`)**: first changed so it would not delay braking asked for by the model, then **removed on the driver's decision (2026-12-16)**. The file, if present, is ignored on this branch.
- **Extra stop distance (`/data/g70_long_stop_extra`)**: also counted in 1.0's model/radar fallback (section 2).

## 4. Bug found by the tests (`5d84630`)

1.0 removed the `CarStateBase` import from `sunnypilot/car/hyundai/longitudinal/controller.py`. Our late-StopReq commit (`/data/g70_long_stop_flag`) annotated an argument with it, so the module raised `NameError` on import: **the car interface would not have started.** Fixed by leaving the argument untyped, as upstream does for its other `CS` arguments. A lint pass (`ruff` F821/F401/F811/F841) over every changed Python file is clean after the fix.

## 5. Panda firmware (`9f7ecdf`)

- Built in a Linux container with `tools/panda-fw/build_fw_linux.sh` (new: Linux version of `build_fw.sh`) and Arm GNU Toolchain 13.2.Rel1 x86_64 (archive sha256 `6cd1bbc1…`, equal to Arm's published value). 1.0's panda (`sunnyhaibin/panda` @ `bb6cef0`) needs `-DGITVERSION="DEV-unknown-DEBUG"`, `-fdata-sections`, `self_test.s` linked between startup and main, and compiling from the tree's top folder (the firmware embeds `panda/board/...` paths).
- **Reproduction check:** the unchanged base `a155964` builds byte for byte to the shipped `main.bin` (`b48c1aed…`) and `panda_h7.bin.signed` (`be8c42c3…`).
- **This build:** `main.bin` `6dbca9cf…` (81,404 bytes, +88), `panda_h7.bin.signed` `f3f2dc26…`, signature starts `a79d07dc7e05066e`. Symbols that changed against the base: `HYUNDAI_CAMERA_SCC_TX_MSGS`, `HYUNDAI_CAMERA_SCC_LONG_TX_MSGS`, `hyundai_common_cruise_buttons_check`, `hyundai_init`.

## 6. Tests run (Linux container, Python 3.13)

- opendbc safety, all modes: 10,488 passed (before the final commits); Hyundai safety plus Hyundai car tests, sunnypilot Hyundai tests, docs and platform configs at the final commit: 1,843 passed, 0 failed.
- `test_g70_max_angle.py`: passes (part of the Hyundai car tests).
- **Not run:** openpilot-side tests (planner, controlsd, modeld, UI): the prebuilt tree has no build files and its compiled parts are for the comma. Our planner changes were checked by reading and by compiling only. Settings and onroad screens not looked at.

## 7. Before it goes on the car

1. Install in a separate folder (as `/data/openpilot_g70new` was), keep the current install for a swap back while parked. The panda is reflashed on first start; the current install reflashes its own firmware on the way back.
2. Check on the parked car: it starts, fingerprints as `GENESIS_G70_2024`, the panda signature is `a79d07dc…`, the Settings > Vehicle > Hyundai page and the four gap bars draw correctly.
3. First drive: Autospeed is new on this car. Watch red lights, curves and stops behind a lead; the quick restart, late StopReq and stop taper have not run together with Autospeed.
4. Settings carried over from `/data` keep working (same file names), except `/data/g70_long_smooth`, now ignored.
