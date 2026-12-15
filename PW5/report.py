"""PW5 step 9: write a short summary per earthquake.

Run from the PW5 folder:
    python report.py

Input:  results/events.csv (made by analyse.py)
Output: results/report.txt
"""

import pandas as pd

events = pd.read_csv("results/events.csv")

lines = ["Earthquake summary (PW5)", "=" * 24, ""]
for _, e in events.iterrows():
    lines += [
        f"Record {e['record']}:",
        f"  P-wave arrives at {e['tP_s']:.2f} s and S-wave at {e['tS_s']:.2f} s "
        f"(S-P time {e['tS_minus_tP_s']:.2f} s).",
        f"  The earthquake was about {e['R_km']:.0f} km from the station "
        f"and happened at t = {e['origin_time_s']:.1f} s of the record.",
        f"  Peak ground velocity {e['PGV_cm_s']:.3f} cm/s, magnitude M = {e['M']:.1f}.",
        "",
    ]

closer = events.loc[events["R_km"].idxmin(), "record"]
stronger = events.loc[events["M"].idxmax(), "record"]
lines += [f"Closer earthquake: {closer}.",
          f"Stronger earthquake (larger magnitude): {stronger}."]

with open("results/report.txt", "w") as fh:
    fh.write("\n".join(lines) + "\n")
print("\n".join(lines))
