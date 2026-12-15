"""Genesis G70 2024: optional setting for the >90 degree EPS fault workaround (test option).

Upstream cuts the steer request bit of LKAS11 for 2 frames after 89 frames with the steering wheel at MAX_ANGLE
(85 degrees) or more, because "EPS faults if you apply torque while the steering angle is above 90 degrees for more
than 1 second". That limit is upstream's statement for Hyundai EPS units in general; it has not been measured on
this car. This option exists to measure it.

/data/g70_max_angle holds one word:
  a number   the angle in degrees from which the request is cut (instead of 85)
  off        the request is never cut for angle: the EPS gets torque at any angle, and may fault
Without the file, or if it cannot be read, the angle is 85 and the port behaves as before. The car controller reads
the file at start and again once a second (READ_INTERVAL_FRAMES), so a change applies within about a second, also
while driving. The Hyundai page in Settings > Vehicle writes it (MENU_CHOICES; 85 removes the file). The panda needs
no change: it limits how often the request may be cut, not whether it is.
"""
import math
import os

MAX_ANGLE_FILE = "/data/g70_max_angle"
DEFAULT_MAX_ANGLE = 85.0
READ_INTERVAL_FRAMES = 100  # car controller frames (100 Hz): once a second

# Settings menu: label, value written (None = no file: upstream 85)
MENU_CHOICES = (("85", None), ("95", "95"), ("110", "110"), ("130", "130"), ("Off", "off"))


def read_max_angle(path: str = MAX_ANGLE_FILE, default: float = DEFAULT_MAX_ANGLE) -> float | None:
  """Returns the cut angle in degrees, or None when the cut is off."""
  try:
    with open(path) as f:
      v = f.read().split()
  except OSError:
    return default
  if not v:
    return default
  if v[0].lower() == "off":
    return None
  try:
    angle = float(v[0])
  except ValueError:
    return default
  if not math.isfinite(angle) or angle <= 0.0:
    return default
  return angle


def angle_above_limit(steering_angle_deg: float, max_angle: float | None) -> bool:
  return max_angle is not None and abs(steering_angle_deg) >= max_angle


def menu_index(path: str = MAX_ANGLE_FILE) -> int:
  """Index in MENU_CHOICES that matches the file; 0 (85) without it, -1 for a value the menu does not offer."""
  angle = read_max_angle(path)
  for i, (_, value) in enumerate(MENU_CHOICES):
    if angle == read_value(value):
      return i
  return -1


def read_value(value: str | None) -> float | None:
  if value is None:
    return DEFAULT_MAX_ANGLE
  return None if value == "off" else float(value)


def write_menu_choice(index: int, path: str = MAX_ANGLE_FILE) -> None:
  """Writes MENU_CHOICES[index] to the file (atomically), or removes the file for 85."""
  _, value = MENU_CHOICES[index]
  if value is None:
    try:
      os.remove(path)
    except FileNotFoundError:
      pass
    return
  tmp = path + ".tmp"
  with open(tmp, "w") as f:
    f.write(value + "\n")
  os.replace(tmp, path)
