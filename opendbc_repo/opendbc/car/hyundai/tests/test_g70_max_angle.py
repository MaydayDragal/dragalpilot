from opendbc.car.hyundai.g70_max_angle import DEFAULT_MAX_ANGLE, angle_above_limit, read_max_angle


def _write(tmp_path, text):
  p = tmp_path / "g70_max_angle"
  p.write_text(text)
  return str(p)


def test_missing_file_keeps_upstream_angle(tmp_path):
  assert read_max_angle(str(tmp_path / "absent")) == DEFAULT_MAX_ANGLE


def test_number_and_off(tmp_path):
  assert read_max_angle(_write(tmp_path, "120\n")) == 120.0
  assert read_max_angle(_write(tmp_path, "OFF")) is None


def test_bad_contents_keep_upstream_angle(tmp_path):
  for text in ("", "abc", "nan", "inf", "-5", "0"):
    assert read_max_angle(_write(tmp_path, text)) == DEFAULT_MAX_ANGLE, text


def test_angle_above_limit():
  assert angle_above_limit(-85.0, 85.0)
  assert not angle_above_limit(84.9, 85.0)
  assert not angle_above_limit(400.0, None)
