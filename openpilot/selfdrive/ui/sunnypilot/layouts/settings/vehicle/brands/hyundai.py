"""
Copyright (c) 2021-, Haibin Wen, sunnypilot, and a number of other contributors.

This file is part of sunnypilot and is licensed under the MIT License.
See the LICENSE.md file in the root directory for more details.
"""
import time

from openpilot.selfdrive.ui.sunnypilot.layouts.settings.vehicle.brands.base import BrandSettings
from openpilot.selfdrive.ui.ui_state import ui_state
from openpilot.system.ui.lib.multilang import tr
from openpilot.system.ui.sunnypilot.widgets.list_view import multiple_button_item_sp
from opendbc.car.hyundai.values import CAR, UNSUPPORTED_LONGITUDINAL_CAR
from opendbc.car.hyundai import g70_max_angle


class HyundaiSettings(BrandSettings):
  def __init__(self):
    super().__init__()
    self.alpha_long_available = False

    tuning_texts = [tr("Off"), tr("Dynamic"), tr("Predictive")]
    self.longitudinal_tuning_item = multiple_button_item_sp(tr("Custom Longitudinal Tuning"), "", tuning_texts,
                                                            button_width=300, callback=self._on_tuning_selected,
                                                            param="HyundaiLongitudinalTuning", inline=False)

    # dragalpilot test option: angle for the >90 degree EPS workaround (/data/g70_max_angle), G70 2024 only.
    # Not a param: the prebuilt branch compiles the param list. The car reads the file once a second.
    self.max_angle_item = multiple_button_item_sp(tr("Steering Angle Cut (test)"), "",
                                                  [label for label, _ in g70_max_angle.MENU_CHOICES],
                                                  button_width=200, callback=self._on_max_angle_selected, inline=False)
    self._max_angle_index = g70_max_angle.menu_index()
    self._max_angle_read_t = time.monotonic()
    self.items = [self.longitudinal_tuning_item, self.max_angle_item]

  @staticmethod
  def _on_tuning_selected(index):
    ui_state.params.put("HyundaiLongitudinalTuning", index)

  def _on_max_angle_selected(self, index):
    try:
      g70_max_angle.write_menu_choice(index)
    except OSError:
      pass
    self._max_angle_index = g70_max_angle.menu_index()
    self._max_angle_read_t = time.monotonic()

  def _update_max_angle(self, platform):
    self.max_angle_item.set_visible(platform == "GENESIS_G70_2024")
    if platform != "GENESIS_G70_2024":
      return
    now = time.monotonic()
    if now - self._max_angle_read_t > 1.0:  # follow edits made over SSH too
      self._max_angle_index = g70_max_angle.menu_index()
      self._max_angle_read_t = now
    idx = self._max_angle_index
    if idx < 0:
      desc = tr("The file /data/g70_max_angle holds a value this menu does not offer; pick one to replace it.")
    elif g70_max_angle.MENU_CHOICES[idx][1] is None:
      desc = tr("Stock: steering request cut above 85 degrees to avoid the EPS fault. Changes apply within a second, also while driving.")
    elif g70_max_angle.MENU_CHOICES[idx][1] == "off":
      desc = tr("TEST: no angle cut. The EPS gets torque at any angle and may fault. Changes apply within a second, also while driving.")
    else:
      desc = tr("TEST: steering request cut above {} degrees instead of 85. Changes apply within a second, also while driving.").format(
        g70_max_angle.MENU_CHOICES[idx][0])
    self.max_angle_item.set_description(desc)
    self.max_angle_item.show_description(True)
    if idx >= 0:
      self.max_angle_item.action_item.set_selected_button(idx)

  def update_settings(self):
    self.alpha_long_available = False
    bundle = ui_state.params.get("CarPlatformBundle")
    fingerprint = bundle.get("platform") if bundle else (ui_state.CP.carFingerprint if ui_state.CP is not None else "")
    self._update_max_angle(fingerprint)
    if bundle:
      platform = bundle.get("platform")
      self.alpha_long_available = CAR[platform] not in set().union(*UNSUPPORTED_LONGITUDINAL_CAR.values())
    elif ui_state.CP is not None:
      self.alpha_long_available = ui_state.CP.alphaLongitudinalAvailable

    tuning_param = int(ui_state.params.get("HyundaiLongitudinalTuning") or "0")
    long_enabled = ui_state.has_longitudinal_control

    long_tuning_descs = [
      tr("Your vehicle will use the Default longitudinal tuning."),
      tr("Your vehicle will use the Dynamic longitudinal tuning."),
      tr("Your vehicle will use the Predictive longitudinal tuning."),
    ]
    long_tuning_desc = long_tuning_descs[tuning_param] if tuning_param < len(long_tuning_descs) else long_tuning_descs[0]

    longitudinal_tuning_disabled = not ui_state.is_offroad() or not long_enabled
    if longitudinal_tuning_disabled:
      if not ui_state.is_offroad():
        long_tuning_desc = tr("This feature is unavailable while the car is onroad.")
      elif not long_enabled:
        long_tuning_desc = tr("This feature is unavailable because sunnypilot Longitudinal Control (Alpha) is not enabled.")

    self.longitudinal_tuning_item.action_item.set_enabled(not longitudinal_tuning_disabled)
    self.longitudinal_tuning_item.set_description(long_tuning_desc)
    self.longitudinal_tuning_item.show_description(True)
    self.longitudinal_tuning_item.action_item.set_selected_button(tuning_param)
    self.longitudinal_tuning_item.set_visible(self.alpha_long_available)
