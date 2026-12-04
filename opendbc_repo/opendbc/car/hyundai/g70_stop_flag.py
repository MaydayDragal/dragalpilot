"""
dragalpilot (G70 2024, openpilot longitudinal): optional later stop flag, read from a one-line text file.

/data/g70_long_stop_flag holds "v_flag [max_t]" (m/s and s; defaults 0.3 and 2.0). Stock sets SCC12 StopReq as soon
as openpilot enters its stopping state (below 2.2 mph with /data/g70_long_stop_speed = 1.0). From then on the car
runs its own stop and does not follow aReqValue: on routes 00000039-0000003b, with the soft-stop taper asking for
-0.45 m/s2, the car still slowed at -0.72 m/s2 over its last 2 mph, the same as with -0.80, and the gyroscope still
showed the body pitch back as it came to rest. With this file StopReq waits while the car is still rolling, so the
requested (tapered) braking does the slowing, and goes on, and stays on until the stop ends, as soon as any of:
  - wheel speed is below v_flag,
  - the car reports standstill,
  - the stop began from standstill or from long control being off,
  - max_t has passed since the stop began,
  - the car is not slowing: aEgo above -0.15 m/s2 for 0.5 s (the car creeps at about 1-2 mph against weak requests).
No file, or an unreadable one, means stock.
"""
STOP_FLAG_FILE = "/data/g70_long_stop_flag"
STOP_FLAG_V_RANGE = (0.1, 1.0)     # m/s
STOP_FLAG_T_RANGE = (0.5, 3.0)     # s
STOP_FLAG_DEFAULTS = (0.3, 2.0)
STOP_FLAG_NOT_SLOWING = -0.15      # m/s2
STOP_FLAG_NOT_SLOWING_T = 0.5      # s


def read_stop_flag(path: str = STOP_FLAG_FILE) -> tuple[float, float] | None:
  try:
    with open(path) as f:
      parts = [float(x) for x in f.read().split()[:2]]
  except (OSError, ValueError):
    return None
  if not parts or any(x != x for x in parts):
    return None
  v_flag, max_t = (parts + list(STOP_FLAG_DEFAULTS)[len(parts):])[:2]
  v_flag = min(max(v_flag, STOP_FLAG_V_RANGE[0]), STOP_FLAG_V_RANGE[1])
  max_t = min(max(max_t, STOP_FLAG_T_RANGE[0]), STOP_FLAG_T_RANGE[1])
  return v_flag, max_t


class LateStopFlag:
  def __init__(self, cfg: tuple[float, float] | None, dt: float):
    self.cfg = cfg
    self.dt = dt
    self.reset()

  def reset(self) -> None:
    self.flag = False
    self.t = 0.0
    self.not_slowing_t = 0.0
    self.started = False

  def update(self, stopping: bool, from_off: bool, v_ego: float, a_ego: float, standstill: bool) -> bool:
    """StopReq for this control step; `stopping` is openpilot's own stopping state."""
    if self.cfg is None:
      return stopping
    if not stopping:
      self.reset()
      return False
    v_flag, max_t = self.cfg
    if not self.started:
      self.started = True
      if from_off:
        self.flag = True
    self.t += self.dt
    self.not_slowing_t = self.not_slowing_t + self.dt if a_ego > STOP_FLAG_NOT_SLOWING else 0.0
    if v_ego < v_flag or standstill or self.t > max_t or self.not_slowing_t >= STOP_FLAG_NOT_SLOWING_T:
      self.flag = True
    return self.flag
