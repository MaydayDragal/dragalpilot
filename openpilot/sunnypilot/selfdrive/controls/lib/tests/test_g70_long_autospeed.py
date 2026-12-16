from openpilot.sunnypilot.selfdrive.controls.lib.g70_long import smooth_accel

CFG = (0.5, 0.8, -2.0, 1.0)  # up, down, free_below, free_drop
DT = 0.05


def test_falling_target_limited_by_default():
  assert smooth_accel(-0.5, 0.0, CFG, False, DT) == -0.8 * DT


def test_falling_target_passes_when_not_limited():
  # openpilot 1.0: braking asked for by the model's own target is not held back
  assert smooth_accel(-0.5, 0.0, CFG, False, DT, limit_down=False) == -0.5


def test_rising_target_still_limited():
  assert smooth_accel(1.0, 0.0, CFG, False, DT, limit_down=False) == 0.5 * DT


def test_off_or_stopping_passes():
  assert smooth_accel(-0.5, 0.0, None, False, DT) == -0.5
  assert smooth_accel(-0.5, 0.0, CFG, True, DT) == -0.5
