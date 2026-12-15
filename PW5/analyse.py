"""PW5 step 9: the whole system in one function.

Run from the PW5 folder with the ``cspc`` environment active:
    python analyse.py

analyse(csv_file) filters the record, builds the envelopes, picks tP and tS,
and computes the distance R, the origin time, PGV and the magnitude M.
The same function, with the same settings, is run on both records and the
results are saved to results/events.csv (one row per record).
"""

import os

import numpy as np
import pandas as pd

VP, VS = 6.2, 3.6      # km/s, P and S velocities in this region
A, B = 0.5, 10.0       # band-pass cut-offs (Hz)
WINDOW = 0.5           # envelope window (s)
P_LEVEL = 0.05         # P: first time Z envelope > 5 % of its maximum
S_LEVEL = 0.10         # S: first time horizontal envelope > 10 % of its maximum
S_DELAY = 2.0          # s, the S pick is searched only after tP + 2 s

RECORDS = ["data/seismogram_A.csv", "data/seismogram_B.csv"]


def bandpass(x, fs, a, b):
    """Keep only the frequencies between a and b Hz (manual FFT filter)."""
    X = np.fft.fft(x)
    f = np.fft.fftfreq(len(x), 1 / fs)
    X[(np.abs(f) < a) | (np.abs(f) > b)] = 0
    return np.fft.ifft(X).real


def envelope(x, fs, window_s):
    w = max(1, int(round(window_s * fs)))
    return np.convolve(np.abs(x), np.ones(w) / w, mode="same")


def analyse(csv_file):
    d = pd.read_csv(csv_file)
    t = d["time_s"].to_numpy()
    Z, N, E = (d[c].to_numpy() for c in ["Z", "N", "E"])
    fs = 1 / (t[1] - t[0])

    # step 3: filter
    Zf, Nf, Ef = (bandpass(x, fs, A, B) for x in (Z, N, E))

    # step 4: envelopes
    env_z = envelope(Zf, fs, WINDOW)
    env_h = envelope(np.sqrt(Nf**2 + Ef**2), fs, WINDOW)

    # step 5: arrival times (start of the shaking, not its maximum)
    t_p = t[np.argmax(env_z > P_LEVEL * env_z.max())]
    t_s = t[np.argmax((t > t_p + S_DELAY) & (env_h > S_LEVEL * env_h.max()))]

    # step 6: distance and origin time
    R = (t_s - t_p) / (1 / VS - 1 / VP)
    t0 = t_p - R / VP

    # step 8: magnitude from the raw horizontal record
    pgv = np.sqrt(N**2 + E**2).max() * 100  # cm/s
    M = (np.log10(pgv) + np.log10(R) + 1.0) / 0.55

    return {"record": os.path.basename(csv_file), "tP_s": round(t_p, 2), "tS_s": round(t_s, 2),
            "tS_minus_tP_s": round(t_s - t_p, 2), "R_km": round(R, 1),
            "origin_time_s": round(t0, 2), "PGV_cm_s": round(pgv, 4), "M": round(M, 2)}


def main():
    events = pd.DataFrame([analyse(f) for f in RECORDS])
    os.makedirs("results", exist_ok=True)
    events.to_csv("results/events.csv", index=False)
    print(events.to_string(index=False))


if __name__ == "__main__":
    main()
