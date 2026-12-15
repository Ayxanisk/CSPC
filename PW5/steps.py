"""PW5 steps 1-8: signal processing of seismogram A, one figure per step.

Run from the PW5 folder with the ``cspc`` environment active:
    python steps.py

Input:  data/seismogram_A.csv (columns time_s, Z, N, E; ground velocity in m/s, 100 Hz)
Output: figures/step*.png and the numbers printed in the terminal.
"""

import os

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy.signal import find_peaks, spectrogram

VP, VS = 6.2, 3.6     # km/s
A, B = 0.5, 10.0      # band-pass cut-offs (Hz)
QUIET = 60.0          # s, the station is quiet before this time

os.makedirs("figures", exist_ok=True)


def title(text):
    print("\n" + "-" * 26 + f" {text} " + "-" * 26)


def bandpass(x, fs, a, b):
    """Keep only the frequencies between a and b Hz (manual FFT filter)."""
    X = np.fft.fft(x)
    f = np.fft.fftfreq(len(x), 1 / fs)
    X[(np.abs(f) < a) | (np.abs(f) > b)] = 0
    return np.fft.ifft(X).real


def envelope(x, fs, window_s):
    w = max(1, int(round(window_s * fs)))
    return np.convolve(np.abs(x), np.ones(w) / w, mode="same")


def amplitude_spectrum(x, fs):
    N = len(x)
    X = np.fft.fft(x)
    f = np.fft.fftfreq(N, d=1 / fs)
    return f, np.abs(X) / N * 2


# ---------------------------------------------------------------- 1
title("1 Look at the record")
d = pd.read_csv("data/seismogram_A.csv")
t = d["time_s"].to_numpy()
Z, N, E = (d[c].to_numpy() for c in ["Z", "N", "E"])
fs = 1 / (t[1] - t[0])
print(f"{len(t)} samples, fs = {fs:.1f} Hz, duration = {t[-1]:.1f} s")
for name, x in [("Z", Z), ("N", N), ("E", E)]:
    q = np.abs(x[t < QUIET]).max() * 1e3
    print(f"{name}: max |v| = {np.abs(x).max()*1e3:.4f} mm/s at t = {t[np.argmax(np.abs(x))]:.1f} s;"
          f" max in first {QUIET:.0f} s = {q:.5f} mm/s")

fig, axes = plt.subplots(3, 1, sharex=True, figsize=(11, 7))
for ax, name, x in zip(axes, "ZNE", [Z, N, E]):
    ax.plot(t, x * 1e3, lw=0.5)
    ax.set_ylabel(f"{name} (mm/s)")
axes[-1].set_xlabel("Time (s)")
axes[0].set_title("Seismogram A: raw ground velocity")
fig.tight_layout()
fig.savefig("figures/step1_raw.png", dpi=150)
for ax in axes:
    ax.set_xlim(0, QUIET)
    ax.relim()
q = t < QUIET
for ax, x in zip(axes, [Z, N, E]):
    m = np.abs(x[q]).max() * 1e3 * 1.2
    ax.set_ylim(-m, m)
axes[0].set_title("Seismogram A: first 60 s (zoom)")
fig.savefig("figures/step1_zoom_first60s.png", dpi=150)
plt.close(fig)

# ---------------------------------------------------------------- 2
title("2 Spectrum")
Nn = len(Z)
X = np.fft.fft(Z)
f = np.fft.fftfreq(Nn, d=1 / fs)
amp = np.abs(X) / Nn * 2
fig, axes = plt.subplots(2, 1, figsize=(10, 6.5))
axes[0].plot(np.arange(Nn), amp * 1e3, lw=0.5)
axes[0].set(xlabel="Array index", ylabel="Amplitude (mm/s)", title="|FFT(Z)| against array index")
axes[1].plot(f, amp * 1e3, lw=0.5)
axes[1].set(xlabel="Frequency (Hz) from fftfreq", ylabel="Amplitude (mm/s)",
            title="|FFT(Z)| against fftfreq (mirrored around 0 Hz)")
fig.tight_layout()
fig.savefig("figures/step2a_fft_index_vs_freq.png", dpi=150)
plt.close(fig)
print("fftfreq: first values", f[:3], "... index N/2 ->", f[Nn // 2], "Hz, last", f[-1])

fq, aq = amplitude_spectrum(Z[t < QUIET], fs)
fw, aw = amplitude_spectrum(Z, fs)
pos_q, pos_w = fq > 0, fw > 0
fig, ax = plt.subplots(figsize=(8, 5))
ax.loglog(fw[pos_w], aw[pos_w] * 1e3, lw=0.5, label="whole record")
ax.loglog(fq[pos_q], aq[pos_q] * 1e3, lw=0.5, label=f"quiet part (first {QUIET:.0f} s)")
for c in (A, B):
    ax.axvline(c, color="k", ls="--", lw=1)
ax.set(xlabel="Frequency (Hz)", ylabel="Amplitude (mm/s)", title="Spectrum of Z (log–log)")
ax.legend()
fig.tight_layout()
fig.savefig("figures/step2b_spectrum_loglog.png", dpi=150)
plt.close(fig)


def peak_freq(fr, am, lo, hi):
    m = (fr > lo) & (fr < hi)
    return fr[m][np.argmax(am[m])]


print(f"Quiet part: strongest frequency = {peak_freq(fq, aq, 0.02, 50):.3f} Hz")
print(f"Whole record: strongest frequency = {peak_freq(fw, aw, 0.02, 50):.3f} Hz")
# where does the earthquake add energy? ratio of smoothed spectra (same normalisation per second)
bands = [(0.05, 0.1), (0.1, 0.3), (0.3, 0.5), (0.5, 1), (1, 2), (2, 5), (5, 10), (10, 20), (20, 50)]
print("Band energy ratio whole/quiet (power per sample):")
Pq = np.abs(np.fft.fft(Z[t < QUIET]))**2 / (t < QUIET).sum()
Pw = np.abs(np.fft.fft(Z))**2 / len(Z)
for lo, hi in bands:
    mq = (np.abs(fq) >= lo) & (np.abs(fq) < hi)
    mw = (np.abs(fw) >= lo) & (np.abs(fw) < hi)
    print(f"  {lo:>5}-{hi:<5} Hz: quiet {Pq[mq].sum():.3e}  whole {Pw[mw].sum():.3e}"
          f"  ratio {Pw[mw].sum() / Pq[mq].sum():10.1f}")

# ---------------------------------------------------------------- 3
title("3 Inverse transform and band-pass")
print("ifft(fft(Z)).real == Z :", np.allclose(np.fft.ifft(np.fft.fft(Z)).real, Z))
Zf, Nf, Ef = (bandpass(x, fs, A, B) for x in (Z, N, E))
removed = Z - Zf
fig, axes = plt.subplots(3, 1, sharex=True, figsize=(11, 7))
axes[0].plot(t, Z * 1e3, lw=0.5)
axes[0].set_ylabel("raw Z (mm/s)")
axes[1].plot(t, Zf * 1e3, lw=0.5, color="C2")
axes[1].set_ylabel("filtered Z (mm/s)")
axes[2].plot(t, removed * 1e3, lw=0.5, color="C3")
axes[2].set_ylabel("Z − clean (mm/s)")
axes[2].set_xlabel("Time (s)")
axes[0].set_title(f"Band-pass {A}–{B} Hz on Z")
fig.tight_layout()
fig.savefig("figures/step3_bandpass.png", dpi=150)
plt.close(fig)
fr, ar = amplitude_spectrum(removed, fs)
print(f"Removed part: strongest frequency = {peak_freq(fr, ar, 0.02, 50):.3f} Hz, "
      f"max |removed| = {np.abs(removed).max()*1e3:.4f} mm/s")

# ---------------------------------------------------------------- 4
title("4 Envelopes")
H = np.sqrt(Nf**2 + Ef**2)
envZ = envelope(Zf, fs, 0.5)
envH = envelope(H, fs, 0.5)
fig, axes = plt.subplots(2, 1, sharex=True, figsize=(11, 6.5))
for w, lw in [(0.05, 0.4), (0.5, 0.9), (5, 1.6)]:
    axes[0].plot(t, envelope(Zf, fs, w) * 1e3, lw=lw, label=f"window {w} s")
axes[0].set(ylabel="Envelope of filtered Z (mm/s)", title="Envelope of Z with three window lengths")
axes[0].legend()
axes[1].plot(t, envZ * 1e3, label="Z (0.5 s)")
axes[1].plot(t, envH * 1e3, label="horizontal √(N²+E²) (0.5 s)")
axes[1].set(xlabel="Time (s)", ylabel="Envelope (mm/s)")
axes[1].legend()
fig.tight_layout()
fig.savefig("figures/step4_envelopes.png", dpi=150)
plt.close(fig)

# ---------------------------------------------------------------- 5
title("5 Arrival times")
iP = np.argmax(envZ > 0.05 * envZ.max())
tP = t[iP]
after = t > tP + 2
iS = np.argmax(after & (envH > 0.10 * envH.max()))
tS = t[iS]
peaks, _ = find_peaks(envH, height=0.5 * envH.max(), distance=int(5 * fs))
t_max = t[np.argmax(envH)]
print(f"tP = {tP:.2f} s, tS = {tS:.2f} s, tS - tP = {tS - tP:.2f} s")
print("find_peaks on horizontal envelope (>50% of max):", np.round(t[peaks], 2))
print(f"Time of maximum of horizontal envelope = {t_max:.2f} s (tS + {t_max - tS:.2f} s)")

fig, axes = plt.subplots(3, 1, sharex=True, figsize=(11, 7))
for ax, name, x in zip(axes, "ZNE", [Zf, Nf, Ef]):
    ax.plot(t, x * 1e3, lw=0.5)
    ax.axvline(tP, color="C3", lw=1.2, label=f"tP = {tP:.2f} s")
    ax.axvline(tS, color="C2", lw=1.2, label=f"tS = {tS:.2f} s")
    ax.axvline(t_max, color="k", ls=":", lw=1.2, label=f"max of envelope = {t_max:.2f} s")
    ax.set_ylabel(f"{name} filt. (mm/s)")
axes[0].legend(loc="upper right", fontsize=8)
axes[-1].set_xlabel("Time (s)")
axes[0].set_title("Filtered channels with picked P and S arrivals")
fig.tight_layout()
fig.savefig("figures/step5_arrivals.png", dpi=150)
axes[-1].set_xlim(tP - 10, tS + 40)
fig.savefig("figures/step5_arrivals_zoom.png", dpi=150)
plt.close(fig)

# ---------------------------------------------------------------- 6
title("6 Distance and origin time")
k = 1 / VS - 1 / VP
R = (tS - tP) / k
print(f"1/vS - 1/vP = {k:.5f} s/km")
print(f"R = {R:.1f} km")
print(f"dR for dtS = 1 s: {1 / k:.1f} km  (R in [{(tS - 1 - tP)/k:.1f}, {(tS + 1 - tP)/k:.1f}] km)")
t0 = tP - R / VP
print(f"Origin time t0 = tP - R/vP = {t0:.2f} s")
R_wrong = (t_max - tP) / k
print(f"Distance if the maximum were used as tS: {R_wrong:.1f} km")

# ---------------------------------------------------------------- 7
title("7 Spectrogram")
fsg, tsg, S = spectrogram(Z, fs=fs, nperseg=256)
m = fsg <= 10
fig, ax = plt.subplots(figsize=(11, 4.8))
pc = ax.pcolormesh(tsg, fsg[m], 10 * np.log10(S[m] + 1e-30), shading="auto", cmap="viridis",
                   vmin=np.percentile(10 * np.log10(S[m] + 1e-30), 5))
for tt, lab in [(tP, "P"), (tS, "S")]:
    ax.axvline(tt, color="w", ls="--", lw=1)
    ax.text(tt + 2, 9.2, lab, color="w", fontsize=12)
fig.colorbar(pc, label="Power (dB)")
ax.set(xlabel="Time (s)", ylabel="Frequency (Hz)", title="Spectrogram of raw Z (nperseg = 256)")
fig.tight_layout()
fig.savefig("figures/step7_spectrogram.png", dpi=150)
plt.close(fig)
# dominant frequency in windows after P, after S, and late
for lab, lo, hi in [("P window", tP, tP + 8), ("S window", tS, tS + 10),
                    ("late (surface waves)", tS + 25, tS + 80), ("before P", 0, QUIET)]:
    cols = (tsg >= lo) & (tsg < hi)
    sub = S[(fsg > 0.2) & (fsg <= 10)][:, cols].mean(axis=1)
    fsub = fsg[(fsg > 0.2) & (fsg <= 10)]
    centroid = (fsub * sub).sum() / sub.sum()
    print(f"{lab:<22} {lo:7.1f}-{hi:7.1f} s: peak {fsub[np.argmax(sub)]:.2f} Hz, "
          f"centroid {centroid:.2f} Hz")

# ---------------------------------------------------------------- 8
title("8 Magnitude")
Hraw = np.sqrt(N**2 + E**2)
PGV_cm = Hraw.max() * 100
M = (np.log10(PGV_cm) + np.log10(R) + 1.0) / 0.55
print(f"PGV = {PGV_cm:.4f} cm/s at t = {t[np.argmax(Hraw)]:.2f} s")
print(f"M = {M:.2f}")
print(f"Same quake at 2R without the log10 R term: M would drop by {np.log10(2)/0.55:.2f}")
print(f"One magnitude more at same R: PGV x {10**0.55:.2f} = {PGV_cm * 10**0.55:.4f} cm/s")
