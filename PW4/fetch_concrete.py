"""Download the UCI Concrete Compressive Strength dataset (Yeh, 1998) and save it.

Run from the PW4 folder with the ``cspc`` environment active:
    python fetch_concrete.py

Output: data/concrete.csv (8 renamed inputs + strength). sessionA.py starts from
this file, so the analysis no longer needs the internet.

If the UCI server cannot be reached, the script falls back to raw/Concrete_Data.xls,
an unmodified copy of the original UCI file (same 1030 rows, same order).
"""

import os

import pandas as pd

NAMES = ["cement", "slag", "ash", "water", "superplastic",
         "coarse_agg", "fine_agg", "age"]


def load():
    try:
        from ucimlrepo import fetch_ucirepo
        concrete = fetch_ucirepo(id=165)  # 165 = this dataset's UCI id
        X = concrete.data.features
        y = concrete.data.targets
        print(concrete.metadata)
        print(concrete.variables)
        print("Source: UCI repository (ucimlrepo)")
    except Exception as err:  # no internet / UCI down
        print(f"UCI download failed ({err}); using raw/Concrete_Data.xls")
        raw = pd.read_excel("raw/Concrete_Data.xls")
        X, y = raw.iloc[:, :8], raw.iloc[:, [8]]
        print("Original columns:")
        for col in raw.columns:
            print("  ", col)
    return X, y


def main():
    X, y = load()
    original = list(X.columns)
    X = X.copy()
    X.columns = NAMES
    y = y.iloc[:, 0].rename("strength")  # one-column DataFrame -> Series

    print("\nRenaming check (original -> new):")
    for old, new in zip(original, X.columns):
        print(f"  {old:<55} -> {new}")

    os.makedirs("data", exist_ok=True)
    X.assign(strength=y).to_csv("data/concrete.csv", index=False)
    print("\nSaved data/concrete.csv", X.shape)


if __name__ == "__main__":
    main()
