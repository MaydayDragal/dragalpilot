"""Hunting measured from the comma's own gyroscope: how much the car itself moves side to side, with no camera or lane
lines involved.

  python gyro_hunting.py <gyro_to_yaw.npy> "<label>=<a.npz>,<b.npz>" ... [--raw-gyro]      (npz files from delay_extract.py)

The yaw rate r is the calibrated yaw rate openpilot itself uses (livePose, 20 Hz, from the same IMU rotated by the camera
calibration). Until 2026-12-04 it was the raw gyroscope combined with gyro_to_yaw.npy (made 2026-11-25; main axis 2
degrees from vertical); against the yaw rate implied by the steering-wheel angle, that signal runs 15-24 degrees ahead
above 0.4 Hz, where the calibrated one keeps the same phase as at low frequency, and on hands-off straights it read
1.6-1.8x the calibrated yaw at 0.4-1 Hz: body roll leaks into it. So its hunting numbers were inflated in the upper part
of the band and its wobble numbers more so; compare old reports only with --raw-gyro. Yaw jitter (above 2 Hz) still
uses the raw gyroscope, which is the only signal fast enough. On a road whose own curvature changes slowly, the car's sideways
movement relative to its average path follows from the yaw rate: lateral acceleration a = v * r, and in a frequency band
well above the road's own changes, displacement = a / (2 pi f)^2. So:
  hunting accel   rms of v * r band-passed 0.15-0.6 Hz (the ping-pong band), m/s2
  hunting sway    the same signal integrated twice to displacement (cm rms), and swings of 8 cm or more with a 2-7 s period
  wobble accel    rms of v * r at 0.6-2 Hz, m/s2
  yaw jitter      rms yaw rate above 2 Hz (wheel buzz, road roughness), deg/s
With --curves the straight-road condition is dropped: curves count too, and curve entries and exits (road shape
changing within 2-7 s) add to the numbers, so compare --curves results only with --curves results.
Windows: steering active, hands off, no blinker, straight road (request averaged over 3 s under 0.35 m/s2), 20 s or more,
by speed band. The gyro bias is removed per window (band-pass). Road curvature that changes within 2-7 s (S-bends) also
shows up, so compare like roads."""
import sys, numpy as np

def ma(x, n): return np.convolve(x, np.ones(n) / n, "same")
def runs(m, minlen):
    idx = np.flatnonzero(np.diff(np.r_[0, m.astype(int), 0])); return [(a, b) for a, b in zip(idx[::2], idx[1::2]) if b - a >= minlen]
def bandpass(x, lo, hi, fs=100.0):
    n = len(x); X = np.fft.rfft(x - x.mean()); f = np.fft.rfftfreq(n, 1 / fs)
    X[(f < lo) | (f > hi)] = 0; return np.fft.irfft(X, n)
def integrate2(x, lo, hi, fs=100.0):
    n = len(x); X = np.fft.rfft(x - x.mean()); f = np.fft.rfftfreq(n, 1 / fs); w = 2 * np.pi * f
    keep = (f >= lo) & (f <= hi); Y = np.zeros_like(X); Y[keep] = -X[keep] / w[keep] ** 2; return np.fft.irfft(Y, n)
def swings(x, h):
    out = []; ext = x[0]; ei = 0; d = 1
    for i, v in enumerate(x):
        if d > 0:
            if v > ext: ext, ei = v, i
            elif ext - v > h: out.append((ei, ext)); d = -1; ext, ei = v, i
        else:
            if v < ext: ext, ei = v, i
            elif v - ext > h: out.append((ei, ext)); d = 1; ext, ei = v, i
    return out[1:]

RAW = "--raw-gyro" in sys.argv
CURVES = "--curves" in sys.argv
BANDS = (("20-45 mph", 8.9, 20.1), ("45-60 mph", 20.1, 26.8), ("above 60 mph", 26.8, 99.0))

def measure(paths, C):
    acc = {b[0]: dict(n=0, ha=0.0, hs=0.0, wa=0.0, yj=0.0, sw=0) for b in BANDS}
    for p in paths:
        d = dict(np.load(p)); v = d["v"]; req = d["req"] * v ** 2
        if not np.isfinite(d["gx"]).any(): continue
        g = np.nan_to_num(np.c_[d["gx"], d["gy"], d["gz"]] @ C)
        r = g if RAW else np.nan_to_num(d["yaw"])
        ok = (d["lat"] > 0.5) & (d["hands"] < 0.5) & (d["blink"] < 0.5) & (CURVES | (np.abs(ma(req, 300)) < 0.35)) & np.isfinite(d["gx"]) & (RAW | np.isfinite(d["yaw"]))
        ok = ma(ok.astype(float), 200) > 0.999
        for a, b in runs(ok, 2000):
            vv = v[a:b]; lat = vv * r[a:b]; core = slice(300, -300)
            ha = bandpass(lat, 0.15, 0.6)[core]; wa = bandpass(lat, 0.6, 2.0)[core]; yj = bandpass(g[a:b], 2.0, 15.0)[core]
            hs = integrate2(lat, 0.15, 0.6)[core] * 100; vc = vv[core]
            s = swings(hs, 8.0)
            for name, lo, hi in BANDS:
                k = (vc >= lo) & (vc < hi)
                if not k.any(): continue
                A = acc[name]; A["n"] += k.sum(); A["ha"] += (ha[k] ** 2).sum(); A["wa"] += (wa[k] ** 2).sum(); A["yj"] += (yj[k] ** 2).sum(); A["hs"] += (hs[k] ** 2).sum()
                A["sw"] += sum(1 for (i0, e0), (i1, e1) in zip(s, s[1:]) if 2.0 <= 2 * (i1 - i0) / 100 <= 7.0 and lo <= vc[i1] < hi)
    return acc

if __name__ == "__main__":
    C = np.load(sys.argv[1]); args = [a for a in sys.argv[2:] if a not in ("--raw-gyro", "--curves")]
    print("yaw rate:", "raw gyroscope (pre-2026-12-04 method)" if RAW else "calibrated (livePose)", "| roads:", "all, curves included" if CURVES else "straight only")
    print("hands off, steering active, straight road | hunting 0.15-0.6 Hz: accel m/s2, sway cm rms, swings of 8 cm+ per min | wobble 0.6-2 Hz accel | yaw jitter >2 Hz deg/s")
    for arg in args:
        label, files = arg.split("=", 1); acc = measure(files.split(","), C)
        for name, A in acc.items():
            mn = A["n"] / 6000
            if mn < 1.0: continue
            n = A["n"]
            print(f"{label:34s} {name:12s} {mn:5.1f} min | {np.sqrt(A['ha']/n):.4f} | {np.sqrt(A['hs']/n):5.2f} | {A['sw']/mn:5.2f} | {np.sqrt(A['wa']/n):.4f} | {np.degrees(np.sqrt(A['yj']/n)):.3f}")
