import numpy as np
import raylib_nb as rl
from openpilot.common.filter_simple import FirstOrderFilter
from openpilot.selfdrive.ui.mici.onroad import DIMMED_ICON_ALPHA
from openpilot.selfdrive.ui.mici.onroad.status import StatusFade
from openpilot.selfdrive.ui.ui_state import ui_state, UIStatus
from openpilot.system.ui.lib.application import gui_app
from openpilot.system.ui.widgets import Widget
from openpilot.sunnypilot.selfdrive.controls.lib import g70_long


class LongIndicator(Widget):
  def __init__(self):
    super().__init__()
    self._icons = [(self._texture('car', 40, 31), 96), (self._texture('distance_1', 33, 8), 123),
                   (self._texture('distance_2', 40, 9), 138), (self._texture('distance_3', 48, 10), 155)]
    self._lit_filters = [FirstOrderFilter(0.0, 0.1, 1 / gui_app.target_fps) for _ in self._icons]
    self._alpha_filter = FirstOrderFilter(np.zeros(2), 0.05, 1 / gui_app.target_fps)
    self._status = StatusFade(0.1)
    self._txt_speed_dial = self._texture('speed_dial', 56, 48)
    self._should_draw = self._has_lead = False
    # dragalpilot: with four gap settings (see g70_long.py), the three stock bars at their stock sizes plus one smaller
    # bar above them, lit by the gap setting 0-3 rather than the personality (settings 2 and 3 share one). Layout for the
    # 1.0 widget: 4 px gaps, the stack 4 px lower at the bottom than stock (untested on the screen).
    follow_table = g70_long.read_follow_table()
    self._gap_reader = g70_long.GapReader() if follow_table is not None and len(follow_table) == 4 else None
    if self._gap_reader is not None:
      self._icons = [(self._texture('car', 40, 31), 96), (self._texture('distance_1', 24, 6), 120),
                     (self._texture('distance_1', 33, 8), 131), (self._texture('distance_2', 40, 9), 144),
                     (self._texture('distance_3', 48, 10), 159)]
      self._lit_filters = [FirstOrderFilter(0.0, 0.1, 1 / gui_app.target_fps) for _ in self._icons]

  @staticmethod
  def _texture(name: str, width: int, height: int) -> rl.Texture:
    return gui_app.texture(f'icons_mici/longitudinal/{name}.png', width, height, keep_aspect_ratio=False)

  def set_should_draw(self, should_draw: bool):
    self._should_draw = should_draw

  def set_has_lead(self, has_lead: bool):
    self._has_lead = has_lead

  def _render(self, rect: rl.Rectangle) -> None:
    long = ui_state.has_longitudinal_control
    dial_alpha, icons_alpha = self._alpha_filter.update(np.array([not long, long]) * self._should_draw).tolist()
    # sunnypilot: MADS lateral-only doesn't drive longitudinal, so the bars stay dimmed
    disengaged = self._status.weight(UIStatus.DISENGAGED) + self._status.weight(UIStatus.LAT_ONLY)
    dial_rect = rl.Rectangle(rect.x - 2, rect.y, rect.width, rect.height)
    self._draw_centered(self._txt_speed_dial, dial_rect, 120, (0.9 - (0.9 - DIMMED_ICON_ALPHA) * disengaged) * dial_alpha)

    live = ui_state.started and ui_state.received_since_started('selfdriveState')
    personality = ui_state.sm['selfdriveState'].personality.raw if live else ui_state.personality_param
    if self._gap_reader is not None:
      personality = self._gap_reader.get(personality)  # dragalpilot: gap setting 0-3
    lit_alpha = 0.9 + (0.63 - 0.9) * disengaged
    for i, ((txt, y), f) in enumerate(zip(self._icons, self._lit_filters, strict=True)):
      lit = f.update(self._has_lead if i == 0 else i <= personality + 1)
      self._draw_centered(txt, rect, y, (0.35 + (lit_alpha - 0.35) * lit) * icons_alpha)

  @staticmethod
  def _draw_centered(texture: rl.Texture, rect: rl.Rectangle, y: float, alpha: float) -> None:
    pos = rl.Vector2(rect.x + (rect.width - texture.width) / 2, rect.y + y - texture.height / 2)
    rl.draw_texture_ex(texture, pos, 0.0, 1.0, rl.Color(255, 255, 255, round(255 * alpha)))
