"""
Copyright (c) 2021-, Haibin Wen, sunnypilot, and a number of other contributors.

This file is part of sunnypilot and is licensed under the MIT License.
See the LICENSE.md file in the root directory for more details.
"""
from openpilot.common.params import Params

# dragalpilot (G70 2024): optional steering-delay offset in seconds, read from a one-line text file on the device.
# lagd adds it to the lateralDelay it publishes, so the model plans that much further ahead and the controller
# expects the response that much later. No file, or an unreadable one, means no offset.
LAT_DELAY_OFFSET_FILE = "/data/g70_lat_delay_offset"
LAT_DELAY_OFFSET_MAX = 0.25


def read_lat_delay_offset(path: str = LAT_DELAY_OFFSET_FILE) -> float:
  try:
    with open(path) as f:
      value = float(f.read().strip())
  except (OSError, ValueError):
    return 0.0
  if value != value:  # NaN
    return 0.0
  return min(max(value, 0.0), LAT_DELAY_OFFSET_MAX)


def get_lat_delay(params: Params, stock_lat_delay: float) -> float:
# live learning on: use what lagd publishes.
# off: use the fixed steerActuatorDelay + software delay sum that LagdToggle caches.

  if params.get_bool("LagdToggle"):
    return stock_lat_delay

  return float(params.get("LagdValueCache", return_default=True))

# dragalpilot (G70 2024): optional friction-ramp width in m/s^2, read from a one-line text file on the device.
# The torque controllers ramp the friction term from -friction to +friction over +/- this error; stock is 0.2.
# A wider ramp reacts less to small errors on a straight while keeping the full friction term in curves.
# No file, or an unreadable one, means the stock value.
FRICTION_THRESHOLD_FILE = "/data/g70_friction_threshold"
FRICTION_THRESHOLD_MAX = 0.6


def read_friction_threshold(default: float, path: str = FRICTION_THRESHOLD_FILE) -> float:
  try:
    with open(path) as f:
      value = float(f.read().split()[0])
  except (OSError, ValueError, IndexError):
    return default
  if value != value:  # NaN
    return default
  return min(max(value, default), FRICTION_THRESHOLD_MAX)


# The same file may carry three more numbers, "low high v_lo v_hi" (speeds in m/s): the ramp is `low` below v_lo,
# `high` above v_hi and linear in between. On the car, with a 0.20 s controller delay, widening the ramp from 0.24
# to 0.40 cut the fast wobble above 60 mph from 11.4 to 2.2 swings per minute on the same roads, while below
# 35 mph the lane swings grew (3.8 cm against 2.0 cm in 0.2-0.7 Hz, on about 1.5 minutes of data): at low speed
# the wheel turns several times further for the same correction and needs the help for small errors.
# One number, or unusable extra numbers, means that one value at every speed (the previous behaviour).
def read_friction_threshold_schedule(default: float, path: str = FRICTION_THRESHOLD_FILE) -> tuple[float, float, float, float]:
  low = read_friction_threshold(default, path)
  try:
    with open(path) as f:
      parts = f.read().split()
    high, v_lo, v_hi = float(parts[1]), float(parts[2]), float(parts[3])
  except (OSError, ValueError, IndexError):
    return low, low, 0.0, 0.0
  if high != high or v_lo != v_lo or v_hi != v_hi or v_lo < 0.0 or v_hi <= v_lo:
    return low, low, 0.0, 0.0
  return low, min(max(high, default), FRICTION_THRESHOLD_MAX), v_lo, v_hi


def friction_threshold_at(v_ego: float, schedule: tuple[float, float, float, float]) -> float:
  low, high, v_lo, v_hi = schedule
  if v_hi <= v_lo:
    return low
  return low + (high - low) * min(max((v_ego - v_lo) / (v_hi - v_lo), 0.0), 1.0)

# dragalpilot (G70 2024): optional smoothing of the model's steering request, in seconds, read from a one-line
# text file on the device. modeld low-passes desiredCurvature with this time constant and, as upstream intends
# for LAT_SMOOTH_SECONDS, both modeld and controlsd add it to the steering delay they plan and compare with.
# No file, or an unreadable one, means the stock value.
LAT_SMOOTH_FILE = "/data/g70_lat_smooth"
LAT_SMOOTH_MAX = 0.3


def read_lat_smooth_seconds(default: float, path: str = LAT_SMOOTH_FILE) -> float:
  try:
    with open(path) as f:
      value = float(f.read().split()[0])
  except (OSError, ValueError, IndexError):
    return default
  if value != value:  # NaN
    return default
  return min(max(value, 0.0), LAT_SMOOTH_MAX)


# The same file may carry two more numbers, "seconds v_lo v_hi" (speeds in m/s): no smoothing below v_lo, the full
# value above v_hi, linear in between. On the car, 0.2 s at all speeds calmed the wheel on the highway and made
# the steering busier below about 10 mph. One number, or unusable speeds, means the same value at every speed.
def read_lat_smooth_speeds(path: str = LAT_SMOOTH_FILE) -> tuple[float, float]:
  try:
    with open(path) as f:
      parts = f.read().split()
    v_lo, v_hi = float(parts[1]), float(parts[2])
  except (OSError, ValueError, IndexError):
    return 0.0, 0.0
  if v_lo != v_lo or v_hi != v_hi or v_lo < 0.0 or v_hi <= v_lo:
    return 0.0, 0.0
  return v_lo, v_hi


# A fourth number sets how much further ahead the model aims (and how much delay controlsd adds) at full
# smoothing: "seconds v_lo v_hi lookahead". Stock ties this to the filter time. Offline, on the plans logged in
# route c1, aiming further ahead made the request 10-15 % larger at 0.3-0.7 Hz; a 0.3 s filter with 0.2 s of
# look-ahead left that band unchanged and removed more frame-to-frame jitter, at 9-15 degrees of lag. No fourth
# number, or an unusable one, means the filter time (the previous behaviour).
def read_lat_smooth_lookahead(default: float, path: str = LAT_SMOOTH_FILE) -> float:
  try:
    with open(path) as f:
      value = float(f.read().split()[3])
  except (OSError, ValueError, IndexError):
    return default
  if value != value:  # NaN
    return default
  return min(max(value, 0.0), LAT_SMOOTH_MAX)


def lat_smooth_at(v_ego: float, seconds: float, v_lo: float, v_hi: float) -> float:
  if v_hi <= v_lo:
    return seconds
  return seconds * min(max((v_ego - v_lo) / (v_hi - v_lo), 0.0), 1.0)

# dragalpilot (G70 2024): optional fixed steering delay in seconds, read from a one-line text file on the device.
# With the offset above, lagd's own estimate crept up on every drive (0.174 s to 0.233 s over nine drives), so
# the published delay moved without any setting changing. When this file exists, lagd publishes exactly this
# value as lateralDelay and ignores the offset; the learner keeps running and lateralDelayEstimate stays raw.
# No file, or an unreadable one, means the learned value (plus the offset, if set).
LAT_DELAY_FIXED_FILE = "/data/g70_lat_delay_fixed"
LAT_DELAY_FIXED_MIN = 0.1
LAT_DELAY_FIXED_MAX = 0.5


def read_lat_delay_fixed(path: str = LAT_DELAY_FIXED_FILE) -> float | None:
  try:
    with open(path) as f:
      value = float(f.read().strip())
  except (OSError, ValueError):
    return None
  if value != value:  # NaN
    return None
  return min(max(value, LAT_DELAY_FIXED_MIN), LAT_DELAY_FIXED_MAX)

# dragalpilot (G70 2024): optional feedback gains for the upstream (v1) torque controller, read from a one-line
# text file "kp ki". Stock is 0.8 / 0.15; LatControlTorqueV0 uses 1.0 / 0.3. On this car v1 kept the wheel calmer
# but had about 30 % more lane motion at 0.2-0.45 Hz than v0, and v0 rang at 0.8 Hz once request smoothing was
# added. kp replaces only the high-speed end of the speed schedule (30 m/s and up, blending in from 15 m/s).
# No file, or an unreadable one, means the stock gains.
V1_GAINS_FILE = "/data/g70_v1_gains"
V1_KP_RANGE = (0.5, 1.2)
V1_KI_RANGE = (0.05, 0.4)


def read_v1_gains(default_kp: float, default_ki: float, path: str = V1_GAINS_FILE) -> tuple[float, float]:
  try:
    with open(path) as f:
      parts = f.read().split()
    kp, ki = float(parts[0]), float(parts[1])
  except (OSError, ValueError, IndexError):
    return default_kp, default_ki
  if kp != kp or ki != ki:  # NaN
    return default_kp, default_ki
  return min(max(kp, V1_KP_RANGE[0]), V1_KP_RANGE[1]), min(max(ki, V1_KI_RANGE[0]), V1_KI_RANGE[1])

# dragalpilot (G70 2024): optional steering delay for the lateral controller alone, in seconds, read from a
# one-line text file. Stock gives controlsd the published delay plus the smoothing look-ahead, the same value
# modeld plans with. The v1 controller compares the car's response with the request that long ago; with the
# delay fixed at 0.33 s and 0.2 s of smoothing that is 0.53 s, while the car answers in about 0.2-0.3 s. In a
# rough closed loop, 0.53 s gave a response of 0.70 at 40 degrees of lag at 0.35 Hz and 0.33 s gave 0.83 at 32.
# When the file exists controlsd uses this value instead; modeld is not affected. No file means stock.
LAT_CTRL_DELAY_FILE = "/data/g70_lat_ctrl_delay"
LAT_CTRL_DELAY_MIN = 0.1
LAT_CTRL_DELAY_MAX = 0.6


def read_lat_ctrl_delay(path: str = LAT_CTRL_DELAY_FILE) -> float | None:
  try:
    with open(path) as f:
      value = float(f.read().strip())
  except (OSError, ValueError):
    return None
  if value != value:  # NaN
    return None
  return min(max(value, LAT_CTRL_DELAY_MIN), LAT_CTRL_DELAY_MAX)

# dragalpilot (G70 2024): optional extra look-ahead for the model's steering request at low speed, read from a
# one-line text file "seconds v_lo v_hi" (speeds in m/s): modeld aims that much further ahead below v_lo, not at
# all above v_hi, linear in between. On straights at 20-45 mph (route d4) the request led the lane position by
# about 20 degrees at 0.1-0.3 Hz, against 65-95 above 60 mph, while the car answered 45-60 degrees late, and the
# loop magnified that band 1.6 times; the wheel swung 1 degree or more 9-14 times a minute (1-2 above 60 mph).
# Only modeld uses it: controlsd keeps its own delay (/data/g70_lat_ctrl_delay). No file, or an unreadable one,
# means none.
LAT_LOOKAHEAD_LOW_FILE = "/data/g70_lat_lookahead_low"
LAT_LOOKAHEAD_LOW_MAX = 0.25


def read_lat_lookahead_low(path: str = LAT_LOOKAHEAD_LOW_FILE) -> tuple[float, float, float]:
  try:
    with open(path) as f:
      parts = f.read().split()
    seconds, v_lo, v_hi = float(parts[0]), float(parts[1]), float(parts[2])
  except (OSError, ValueError, IndexError):
    return 0.0, 0.0, 0.0
  if seconds != seconds or v_lo != v_lo or v_hi != v_hi or v_lo < 0.0 or v_hi <= v_lo:
    return 0.0, 0.0, 0.0
  return min(max(seconds, 0.0), LAT_LOOKAHEAD_LOW_MAX), v_lo, v_hi


def lat_lookahead_low_at(v_ego: float, schedule: tuple[float, float, float]) -> float:
  seconds, v_lo, v_hi = schedule
  if v_hi <= v_lo:
    return 0.0
  return seconds * (1.0 - min(max((v_ego - v_lo) / (v_hi - v_lo), 0.0), 1.0))


# dragalpilot (G70 2024): optional view shift for the driving model, read from a one-line text file holding metres,
# + = the car should sit further RIGHT in its lane. On the highway the model holds the car about 15 cm left of the
# lane centre (all drives, both branches); the model itself does this, not the steering. An offline replay of this
# build's model (driving_supercombo.onnx at 066c0e2, on recorded video of route 0000001a) shows that shifting the
# view so the model sees itself S metres further left makes it plan and steer right, close to one for one. The
# shift is applied to both camera warps before the model sees the frame, as the DogPilot fork does (a lateral
# translation of the viewpoint over the road plane at the calibrated camera height). sunnypilot's own CameraOffset
# reaches only the Model Manager runner (modeld_v2), not this one. No file, or an unreadable one, means none.
VIEW_SHIFT_FILE = "/data/g70_view_shift"
VIEW_SHIFT_MAX = 0.30


def read_view_shift(path: str = VIEW_SHIFT_FILE) -> float:
  try:
    with open(path) as f:
      value = float(f.read().split()[0])
  except (OSError, ValueError, IndexError):
    return 0.0
  if value != value:
    return 0.0
  return min(max(value, -VIEW_SHIFT_MAX), VIEW_SHIFT_MAX)


def view_shift_warp(warp, model_intrinsics, height: float, move_right: float):
  """warp (model frame -> camera frame) as seen from a camera moved sideways; move_right > 0 makes the model see the
  car further left, so it steers the car right. height: the camera's height above the road (m)."""
  import numpy as np
  if move_right == 0.0 or not height > 0.0:
    return warp
  fx, fy, cy = model_intrinsics[0, 0], model_intrinsics[1, 1], model_intrinsics[1, 2]
  k = -fx * move_right / (fy * height)
  shear = np.array([[1.0, k, -k * cy], [0.0, 1.0, 0.0], [0.0, 0.0, 1.0]], dtype=np.float32)
  return (warp @ shear).astype(np.float32)


# dragalpilot (G70 2024): optional scale on the v1 torque controller's feedback gain in a middle speed band, read from a
# one-line text file "scale [v_lo v_hi ramp]" (speeds in m/s; defaults 15.6 24.6 2.5, i.e. 35-55 mph, fading back
# to stock over 2.5 m/s on each side). The stock gain schedule rises as speed drops (about 1.6 at 45 mph against
# 0.8 on the highway); measured from the gyroscope, the car swings side to side four to six times more often at
# 35-55 mph than above 65 mph, and the feedback makes up about half of the torque in that 2-7 s band. The scale
# multiplies the stock schedule inside the band only; outside it the schedule is unchanged. No file means stock.
KP_MID_FILE = "/data/g70_kp_mid"
KP_MID_SCALE_RANGE = (0.4, 1.5)


def read_kp_mid(path: str = KP_MID_FILE) -> tuple[float, float, float, float] | None:
  try:
    with open(path) as f:
      parts = [float(x) for x in f.read().split()]
  except (OSError, ValueError):
    return None
  if not parts or any(x != x for x in parts):
    return None
  scale = min(max(parts[0], KP_MID_SCALE_RANGE[0]), KP_MID_SCALE_RANGE[1])
  v_lo, v_hi, ramp = (parts[1:4] + [15.6, 24.6, 2.5][len(parts[1:4]):])[:3]
  if not (0.0 < v_lo < v_hi) or ramp <= 0.0:
    return None
  return scale, v_lo, v_hi, ramp


def kp_schedule_mid(speeds, values, cfg):
  """the stock (speeds, values) gain schedule with `scale` applied between v_lo and v_hi, blended over `ramp`."""
  import numpy as np
  scale, v_lo, v_hi, ramp = cfg
  edges = [v_lo - ramp, v_lo, v_hi, v_hi + ramp]
  bp = sorted(set([float(x) for x in speeds] + edges))
  base = np.interp(bp, speeds, values)
  factor = np.interp(bp, edges, [1.0, scale, scale, 1.0])
  return bp, [float(b * f) for b, f in zip(base, factor)]

# dragalpilot (G70 2024): optional band-stop on the steering request in the band where the car swings, read from a
# one-line text file "f0 Q keep [v_lo v_hi]" (Hz, quality factor, gain left at f0; speeds in m/s, defaults 24.6 26.8,
# i.e. fully on from 60 mph, off below 55 mph). On the highway the model's request makes up 50-62 % of the torque in
# the 2-7 s swing band. Adding look-ahead lead to the request lowered the swings but sharpened wobble, and no
# filtering of that lead keeps the lead below 0.45 Hz without raising 0.45-0.7 Hz (offline, 2026-12-03). This filter
# instead weakens the request around f0; offline at 0.5 1.2 0.7 the request at 0.45-0.7 Hz drops from 1.17x to 0.87x
# of the unsmoothed one, with 3-5 degrees more lag at 0.1-0.3 Hz. A second-order peaking filter (bilinear, prewarped
# at f0) runs on the smoothed request at every model frame and is blended in by speed, so the speed ramp causes no
# step; it restarts from the current value whenever steering is not active. No file, or an unreadable one, means none.
LAT_NOTCH_FILE = "/data/g70_lat_notch"
LAT_NOTCH_LIMITS = ((0.2, 1.0), (0.5, 3.0), (0.3, 1.0))


def read_lat_notch(path: str = LAT_NOTCH_FILE) -> tuple[float, float, float, float, float] | None:
  try:
    with open(path) as f:
      parts = [float(x) for x in f.read().split()]
  except (OSError, ValueError):
    return None
  if len(parts) < 3 or any(x != x for x in parts):
    return None
  f0, q, keep = (min(max(x, lo), hi) for x, (lo, hi) in zip(parts[:3], LAT_NOTCH_LIMITS))
  v_lo, v_hi = (parts[3:5] + [24.6, 26.8][len(parts[3:5]):])[:2]
  if not (0.0 < v_lo < v_hi):
    return None
  return f0, q, keep, v_lo, v_hi


class LatNotch:
  def __init__(self, cfg: tuple[float, float, float, float, float], dt: float):
    import math
    f0, q, keep, self.v_lo, self.v_hi = cfg
    w0 = 2 * math.pi * f0
    k = w0 / math.tan(w0 * dt / 2)
    bw = w0 / q
    a0 = k * k + bw * k + w0 * w0
    self.b = ((k * k + keep * bw * k + w0 * w0) / a0, 2 * (w0 * w0 - k * k) / a0, (k * k - keep * bw * k + w0 * w0) / a0)
    self.a = (2 * (w0 * w0 - k * k) / a0, (k * k - bw * k + w0 * w0) / a0)
    self.state: list[float] | None = None

  def reset(self) -> None:
    self.state = None

  def update(self, x: float, v_ego: float) -> float:
    if self.state is None:
      self.state = [x, x, x, x]
    x1, x2, y1, y2 = self.state
    y = self.b[0] * x + self.b[1] * x1 + self.b[2] * x2 - self.a[0] * y1 - self.a[1] * y2
    self.state = [x, x1, y, y1]
    w = min(max((v_ego - self.v_lo) / (self.v_hi - self.v_lo), 0.0), 1.0)
    return x + w * (y - x)


# dragalpilot (G70 2024): optional extra low-pass filter on sunnypilot's Blendful correction (Model Manager runner,
# modeld_v2), read from a one-line text file "tau [a_lo a_hi]" (seconds; lateral accelerations in m/s2, defaults 0.5
# and 1.0). Blendful pulls the car toward the lane centre; on drives 0000004a-0000004c (Smoked Cheddar, above 60
# mph) it worked against the model's slow drift (correlation -0.37 at 0.05-0.15 Hz) but moved with the model's 2-7 s
# swings (+0.18 to +0.36 at 0.15-0.6 Hz), adding 12-19 % to the request there. On the logged signals a 1 s filter on
# its part brings the request back to the model-alone level at 0.15-0.6 Hz and keeps the centring pull. The filter
# fades out with the model's lateral acceleration between a_lo and a_hi (Blendful's own smoothing fades at 0.18-0.53,
# which would switch this off on many highway sweepers; at 0.5-1.0 the logged swing-band request drops 7-11 % with no
# lag in curves above 1 m/s2), so curve corrections stay quick, and follows the correction directly while Blendful is not active (lane changes, desires).
# Two more numbers "tau a_lo a_hi v_lo v_hi" (m/s) limit it by speed: off below v_lo, fully on from v_hi, linear in
# between (added 2026-12-10: at 45-60 mph the first five drives read more sway with it, on 4-8 minutes; the
# driver asked for it above 60 mph only). Without them it applies at every speed.
# No file, or an unreadable one, means none.
BLENDFUL_LP_FILE = "/data/g70_blendful_lp"
BLENDFUL_LP_TAU_RANGE = (0.1, 5.0)


def read_blendful_lp(path: str = BLENDFUL_LP_FILE) -> tuple[float, float, float, float, float] | None:
  try:
    with open(path) as f:
      parts = [float(x) for x in f.read().split()[:5]]
  except (OSError, ValueError):
    return None
  if not parts or any(x != x for x in parts):
    return None
  tau = min(max(parts[0], BLENDFUL_LP_TAU_RANGE[0]), BLENDFUL_LP_TAU_RANGE[1])
  a_lo, a_hi = (parts[1:3] + [0.5, 1.0][len(parts[1:3]):])[:2]
  if not (0.0 <= a_lo < a_hi):
    return None
  v_lo, v_hi = (parts[3], parts[4] if len(parts) > 4 else parts[3]) if len(parts) > 3 else (0.0, 0.0)
  if not (0.0 <= v_lo <= v_hi):
    return None
  return tau, a_lo, a_hi, v_lo, v_hi


class BlendfulLP:
  def __init__(self, cfg: tuple[float, float, float, float, float], dt: float):
    self.tau, self.a_lo, self.a_hi, self.v_lo, self.v_hi = cfg
    self.dt = dt
    self.y: float | None = None

  def update(self, value: float, active: bool, model_curvature: float, v_ego: float) -> float:
    if not active or self.y is None:
      self.y = value
      return value
    a = abs(model_curvature) * v_ego ** 2
    tau = self.tau * min(max((self.a_hi - a) / (self.a_hi - self.a_lo), 0.0), 1.0)
    if self.v_hi > 0.0:
      tau *= 1.0 if v_ego >= self.v_hi else (0.0 if v_ego <= self.v_lo else (v_ego - self.v_lo) / (self.v_hi - self.v_lo))
    self.y += (value - self.y) * self.dt / (self.dt + tau)
    return self.y
