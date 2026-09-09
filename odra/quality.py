"""Per-entry signal descriptors and the composite data quality index.

Nothing here counts repetitions. The descriptors say how well a signal *supports* counting,
which is a property of the recording, and they are reported so that a reader can judge a
dataset before downloading it.

Descriptors, all computed on the magnitude of the movement triplet:

  periodicity  height of the dominant autocorrelation peak after band-passing, in [0, 1].
               1 means a perfectly repeating waveform, 0 means no repeating structure.
  period_ratio dominant period divided by the period the label implies. 1 means the signal
               repeats at exactly the labelled rate; 0.5 or 2 means the dominant peak is a
               harmonic of it.
  amplitude    standard deviation of the magnitude, in the dataset's own units.
  p2p          robust peak-to-peak excursion of the magnitude, the 5th-to-95th percentile
               span, in the dataset's own units. More interpretable than the standard
               deviation as "how far the wrist actually travels" within a repetition.
  snr_db       ratio of in-band to out-of-band power, in decibels.
  cadence      seconds per repetition, duration divided by the label.

The band is derived from the labelled cadence of each entry rather than fixed, because the
datasets span two orders of magnitude in rate: GymRep-IMU sets run at about 0.16 Hz while
DWC-ADL pen tapping runs near 1 Hz. A fixed 0.25-3 Hz band, which is the usual choice for
gym data, misses the repetition rate entirely on most GymRep-IMU entries.
"""
import numpy as np
from scipy.signal import butter, filtfilt

MIN_SAMPLES = 64


def _band(cadence_s, fs):
    """Search band around the labelled rate: a quarter of it to four times it."""
    f0 = 1.0 / max(cadence_s, 1e-6)
    lo = max(f0 / 4.0, 0.01)
    hi = min(f0 * 4.0, 0.45 * fs)
    if hi <= lo:
        hi = min(lo * 2.0, 0.45 * fs)
    return lo, hi


def magnitude(x, y, z):
    a = np.asarray([x, y, z], dtype=float)
    return np.linalg.norm(a, axis=0)


def describe(x, y, z, fs, reps):
    """Descriptors for one entry. Returns a dict; values are NaN where undefined."""
    out = {"n_samples": 0, "duration_s": np.nan, "cadence_s": np.nan,
           "amplitude": np.nan, "p2p": np.nan, "periodicity": np.nan,
           "period_ratio": np.nan, "snr_db": np.nan}
    m = magnitude(x, y, z)
    n = m.size
    out["n_samples"] = int(n)
    if n == 0 or not np.isfinite(m).all():
        return out
    dur = n / float(fs)
    out["duration_s"] = dur
    out["amplitude"] = float(np.std(m))
    # Robust peak-to-peak: the 5th-to-95th percentile span rather than max minus min, so a
    # single impact spike or dropout sample does not set the excursion for a whole recording.
    out["p2p"] = float(np.percentile(m, 95) - np.percentile(m, 5))
    if not reps or reps <= 0:
        return out
    cad = dur / float(reps)
    out["cadence_s"] = cad
    if n < MIN_SAMPLES or out["amplitude"] == 0:
        return out

    lo, hi = _band(cad, fs)
    try:
        b, a = butter(2, [lo / (fs / 2.0), hi / (fs / 2.0)], btype="band")
        f = filtfilt(b, a, m - m.mean())
    except ValueError:
        return out

    resid = (m - m.mean()) - f
    p_in, p_out = float(np.sum(f ** 2)), float(np.sum(resid ** 2))
    if p_in > 0:
        out["snr_db"] = 10.0 * np.log10(p_in / p_out) if p_out > 0 else np.inf

    ac = np.correlate(f, f, "full")[n - 1:]
    if ac[0] <= 0:
        return out
    ac = ac / ac[0]
    lag_lo = max(int(0.4 * cad * fs), 1)
    lag_hi = min(int(3.0 * cad * fs), n - 1)
    if lag_hi <= lag_lo:
        return out
    k = int(np.argmax(ac[lag_lo:lag_hi])) + lag_lo
    out["periodicity"] = float(np.clip(ac[k], 0.0, 1.0))
    out["period_ratio"] = float((k / fs) / cad)
    return out


def quality_index(periodicity, period_ratio, snr_db):
    """Composite data quality index in [0, 1] for one entry.

    Three things make an entry usable for repetition analysis, and the index is their
    geometric mean so that a failure in any one of them cannot be masked by the others:

      shape     how strongly the waveform repeats           = periodicity
      agreement whether it repeats at the labelled rate      = 1 - |log2(period_ratio)| / 2
      cleanliness how much power sits in the movement band   = snr_db mapped from -20..20 dB

    A geometric mean is the honest choice here: an entry that repeats beautifully at twice
    the labelled rate is not two-thirds good, it is mislabelled or half-counted, and the
    index should say so.
    """
    vals = []
    p = np.nan if periodicity is None else float(periodicity)
    vals.append(np.clip(p, 0.0, 1.0))

    r = np.nan if period_ratio is None else float(period_ratio)
    if np.isfinite(r) and r > 0:
        vals.append(float(np.clip(1.0 - abs(np.log2(r)) / 2.0, 0.0, 1.0)))
    else:
        vals.append(np.nan)

    s = np.nan if snr_db is None else float(snr_db)
    if np.isfinite(s):
        vals.append(float(np.clip((s + 20.0) / 40.0, 0.0, 1.0)))
    else:
        vals.append(1.0 if np.isinf(s) else np.nan)

    v = np.asarray(vals, dtype=float)
    if not np.isfinite(v).all():
        return float("nan")
    # Floor each term at 0.05 rather than at zero. A failing term should drag the index
    # down hard, which the geometric mean does, but it should not annihilate it: an index of
    # 0.008 and one of 0.3 are both "bad" and the difference between them is not meaningful.
    v = np.clip(v, 0.05, 1.0)
    return float(np.exp(np.mean(np.log(v))))
