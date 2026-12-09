"""PW4 Session A: concrete compressive strength (supervised learning).

Run from the PW4 folder with the ``cspc`` environment active:
    python sessionA.py

Input:  data/concrete.csv (made by fetch_concrete.py)
Output: results/A_*.csv tables and figures/A_*.png plots.
"""

import os

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.inspection import permutation_importance
from sklearn.linear_model import LinearRegression
from sklearn.metrics import (accuracy_score, confusion_matrix, f1_score,
                             mean_absolute_error, mean_squared_error,
                             precision_score, r2_score, recall_score)
from sklearn.model_selection import train_test_split
from sklearn.neighbors import KNeighborsClassifier
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import PolynomialFeatures, StandardScaler
from sklearn.tree import DecisionTreeClassifier, export_text

# Hyperparameters chosen from the sweeps below (see README)
K = 7            # KNN neighbours
DEPTH = 5        # decision-tree max_depth
THRESHOLD = 0.9  # probability threshold for "reaches 40 MPa"

os.makedirs("results", exist_ok=True)
os.makedirs("figures", exist_ok=True)


def title(text):
    print("\n" + "-" * 26 + f" {text} " + "-" * 26)


def rmse(y_true, y_pred):
    return np.sqrt(mean_squared_error(y_true, y_pred))


def adjusted_r2(r2, n, p):
    return 1 - (1 - r2) * (n - 1) / (n - p - 1)


def save(df, name):
    df.to_csv(f"results/{name}", index=False)
    print(df.to_string(index=False))


# ---------------------------------------------------------------- A1 / A2
title("A2 Clean and look")
df = pd.read_csv("data/concrete.csv")
print("Rows loaded:", len(df))
print("Duplicate rows:", df.duplicated().sum())
print("Missing values per column:\n", df.isna().sum().to_string())
df = df.drop_duplicates().reset_index(drop=True)
print("Rows after removing duplicates:", len(df))
print(df.describe().round(2).to_string())

X = df.drop(columns="strength")
y = df["strength"]

fig, axes = plt.subplots(1, 2, figsize=(11, 4.2))
axes[0].scatter(df["cement"], df["strength"], s=10, alpha=0.6)
axes[0].set(xlabel="Cement (kg/m³)", ylabel="Strength (MPa)", title="Strength vs cement")
axes[1].scatter(df["age"], df["strength"], s=10, alpha=0.6)
axes[1].set_xscale("log")
axes[1].set(xlabel="Age (days, log scale)", ylabel="Strength (MPa)", title="Strength vs age")
fig.tight_layout()
fig.savefig("figures/A2_strength_vs_cement_age.png", dpi=150)
plt.close(fig)

# ---------------------------------------------------------------- A3
title("A3 Split")
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42)
print("Train:", X_train.shape, " Test:", X_test.shape)

# ---------------------------------------------------------------- A4
title("A4 Linear regression")
lin = LinearRegression().fit(X_train, y_train)
print(f"intercept = {lin.intercept_:.3f} MPa")
for name, b in zip(X.columns, lin.coef_):
    print(f"  {name:<13} {b:+.4f}")

n, p = X_train.shape
pred_tr, pred_te = lin.predict(X_train), lin.predict(X_test)
r2_tr = r2_score(y_train, pred_tr)
lin_table = pd.DataFrame([{
    "train_RMSE": rmse(y_train, pred_tr), "test_RMSE": rmse(y_test, pred_te),
    "test_MAE": mean_absolute_error(y_test, pred_te), "train_R2": r2_tr,
    "train_adj_R2": adjusted_r2(r2_tr, n, p), "test_R2": r2_score(y_test, pred_te),
}]).round(3)
save(lin_table, "A_linear.csv")

resid = y_test - pred_te
fig, ax = plt.subplots(figsize=(6.5, 4.2))
ax.scatter(X_test["age"], resid, s=14, alpha=0.7)
ax.axhline(0, color="k", lw=1)
ax.set_xscale("log")
ax.set(xlabel="Age (days, log scale)", ylabel="Residual: true − predicted (MPa)",
       title="Linear regression: test residuals vs age")
fig.tight_layout()
fig.savefig("figures/A4_residuals_vs_age.png", dpi=150)
plt.close(fig)
print("Mean residual by age group (test):")
print(resid.groupby(pd.cut(X_test["age"], [0, 7, 28, 90, 365])).mean().round(2).to_string())

# ---------------------------------------------------------------- A5
title("A5 Polynomial regression")
rows = []
for d in [1, 2, 3, 4]:
    poly = make_pipeline(PolynomialFeatures(degree=d, include_bias=False),
                         StandardScaler(), LinearRegression())
    poly.fit(X_train, y_train)
    p_d = poly[0].n_output_features_
    tr, te = poly.predict(X_train), poly.predict(X_test)
    r2_tr = r2_score(y_train, tr)
    rows.append({"degree": d, "p": p_d, "train_RMSE": rmse(y_train, tr),
                 "test_RMSE": rmse(y_test, te), "train_R2": r2_tr,
                 "train_adj_R2": adjusted_r2(r2_tr, n, p_d) if n - p_d - 1 > 0 else np.nan,
                 "test_R2": r2_score(y_test, te)})
poly_table = pd.DataFrame(rows).round(3)
print("n_train =", n)
save(poly_table, "A_polynomial.csv")

# ---------------------------------------------------------------- A6 classification
title("A6 Classification (>= 40 MPa)")
y_class = (df["strength"] >= 40).astype(int)
print("Class proportions:\n", y_class.value_counts(normalize=True).round(3).to_string())
Xc_train, Xc_test, c_train, c_test = train_test_split(
    X, y_class, test_size=0.2, random_state=42, stratify=y_class)

rows = []
for k in [1, 3, 5, 7, 15, 25, 51, 101]:
    knn = make_pipeline(StandardScaler(), KNeighborsClassifier(n_neighbors=k))
    knn.fit(Xc_train, c_train)
    rows.append({"K": k, "train_acc": knn.score(Xc_train, c_train),
                 "test_acc": knn.score(Xc_test, c_test)})
k_table = pd.DataFrame(rows).round(3)
save(k_table, "A_knn_sweep.csv")

fig, ax = plt.subplots(figsize=(6.5, 4.2))
ax.plot(k_table["K"], k_table["train_acc"], "o-", label="train")
ax.plot(k_table["K"], k_table["test_acc"], "s-", label="test")
ax.axvline(K, color="grey", ls="--", lw=1, label=f"chosen K = {K}")
ax.set_xscale("log")
ax.set(xlabel="K (log scale)", ylabel="Accuracy", title="KNN: accuracy vs K")
ax.legend()
fig.tight_layout()
fig.savefig("figures/A6_knn_sweep.png", dpi=150)
plt.close(fig)

knn = make_pipeline(StandardScaler(), KNeighborsClassifier(n_neighbors=K)).fit(Xc_train, c_train)
knn_raw = KNeighborsClassifier(n_neighbors=K).fit(Xc_train, c_train)
print(f"\nK={K}: test accuracy with scaler = {knn.score(Xc_test, c_test):.3f}, "
      f"without scaler = {knn_raw.score(Xc_test, c_test):.3f}")

print("\nFive different splits (random_state 0..4):")
rows = []
for rs in range(5):
    a, b, c, d_ = train_test_split(X, y_class, test_size=0.2, random_state=rs, stratify=y_class)
    m_s = make_pipeline(StandardScaler(), KNeighborsClassifier(n_neighbors=K)).fit(a, c)
    m_r = KNeighborsClassifier(n_neighbors=K).fit(a, c)
    m_t = DecisionTreeClassifier(criterion="entropy", max_depth=DEPTH, random_state=0).fit(a, c)
    rows.append({"random_state": rs, "knn_scaled": m_s.score(b, d_),
                 "knn_unscaled": m_r.score(b, d_), "tree": m_t.score(b, d_)})
splits = pd.DataFrame(rows)
summary = pd.DataFrame([{"random_state": "mean", **splits.iloc[:, 1:].mean()},
                        {"random_state": "std", **splits.iloc[:, 1:].std()}])
splits = pd.concat([splits, summary], ignore_index=True)
splits[["knn_scaled", "knn_unscaled", "tree"]] = splits[["knn_scaled", "knn_unscaled", "tree"]].astype(float).round(3)
save(splits, "A_five_splits.csv")

# decision tree
rows = []
for depth in [1, 2, 3, 4, 5, 6, 8, None]:
    t = DecisionTreeClassifier(criterion="entropy", max_depth=depth,
                               min_samples_leaf=1, random_state=0).fit(Xc_train, c_train)
    rows.append({"max_depth": "None" if depth is None else depth,
                 "real_depth": t.get_depth(), "leaves": t.get_n_leaves(),
                 "train_acc": t.score(Xc_train, c_train),
                 "test_acc": t.score(Xc_test, c_test)})
d_table = pd.DataFrame(rows).round(3)
save(d_table, "A_tree_sweep.csv")

fig, ax = plt.subplots(figsize=(6.5, 4.2))
xs = range(len(d_table))
ax.plot(xs, d_table["train_acc"], "o-", label="train")
ax.plot(xs, d_table["test_acc"], "s-", label="test")
ax.set_xticks(list(xs), d_table["max_depth"].astype(str))
ax.set(xlabel="max_depth", ylabel="Accuracy", title="Decision tree: accuracy vs depth")
ax.legend()
fig.tight_layout()
fig.savefig("figures/A6_tree_sweep.png", dpi=150)
plt.close(fig)

tree = DecisionTreeClassifier(criterion="entropy", max_depth=DEPTH,
                              min_samples_leaf=1, random_state=0).fit(Xc_train, c_train)
print(f"\nChosen tree (max_depth={DEPTH}): leaves = {tree.get_n_leaves()}")
print(export_text(tree, feature_names=list(X.columns), max_depth=2))

# ---------------------------------------------------------------- A7 metrics
title("A7 Metrics")


def metrics_row(name, y_true, y_pred):
    tn, fp, fn, tp = confusion_matrix(y_true, y_pred).ravel()
    return {"model": name, "TP": tp, "FP": fp, "FN": fn, "TN": tn,
            "accuracy": accuracy_score(y_true, y_pred),
            "precision": precision_score(y_true, y_pred),
            "recall": recall_score(y_true, y_pred),
            "f1": f1_score(y_true, y_pred)}


proba = knn.predict_proba(Xc_test)[:, 1]
rows = [metrics_row(f"KNN (K={K}), t=0.5", c_test, knn.predict(Xc_test)),
        metrics_row(f"Tree (depth={DEPTH}), t=0.5", c_test, tree.predict(Xc_test)),
        metrics_row(f"KNN (K={K}), t={THRESHOLD}", c_test, (proba >= THRESHOLD).astype(int))]
metrics = pd.DataFrame(rows).round(3)

thr_rows = []
for t in [0.3, 0.5, 0.7, 0.9]:
    r = metrics_row(f"KNN t={t}", c_test, (proba >= t).astype(int))
    thr_rows.append({"threshold": t, **{k: r[k] for k in
                     ["TP", "FP", "FN", "TN", "precision", "recall", "f1", "accuracy"]}})
thr_table = pd.DataFrame(thr_rows).round(3)
save(thr_table, "A_thresholds.csv")
print()
save(metrics, "A_metrics.csv")

# ---------------------------------------------------------------- A8 importance
title("A8 Feature importance")
std_lin = make_pipeline(StandardScaler(), LinearRegression()).fit(X_train, y_train)
perm_knn = permutation_importance(knn, Xc_test, c_test, scoring="f1",
                                  n_repeats=20, random_state=0)
perm_tree = permutation_importance(tree, Xc_test, c_test, scoring="f1",
                                   n_repeats=20, random_state=0)
imp = pd.DataFrame({
    "feature": X.columns,
    "raw_coef": lin.coef_,
    "std_coef_MPa_per_SD": std_lin[-1].coef_,
    "tree_importance": tree.feature_importances_,
    "perm_knn_f1": perm_knn.importances_mean,
    "perm_knn_std": perm_knn.importances_std,
    "perm_tree_f1": perm_tree.importances_mean,
    "perm_tree_std": perm_tree.importances_std,
}).round(4)
save(imp, "A_importance.csv")
for col in ["raw_coef", "std_coef_MPa_per_SD"]:
    order = imp.assign(a=imp[col].abs()).sort_values("a", ascending=False)["feature"]
    print(f"Ranking by |{col}|:", ", ".join(order))

fig, axes = plt.subplots(1, 3, figsize=(14, 4.2), sharey=True)
for ax, col, label in zip(axes,
                          ["std_coef_MPa_per_SD", "tree_importance", "perm_knn_f1"],
                          ["Standardised coefficient (MPa / SD)",
                           "Tree importance (entropy)", "KNN permutation importance (ΔF1)"]):
    ax.barh(imp["feature"], imp[col])
    ax.axvline(0, color="k", lw=0.8)
    ax.set_title(label)
axes[0].invert_yaxis()
fig.tight_layout()
fig.savefig("figures/A8_importance.png", dpi=150)
plt.close(fig)

# ---------------------------------------------------------------- Bonus
title("Bonus: physics-chosen features")


def fit_plain(Xtr, Xte):
    m = LinearRegression().fit(Xtr, y_train)
    return Xtr.shape[1], r2_score(y_test, m.predict(Xte)), rmse(y_test, m.predict(Xte))


def with_log_age(Z):
    return Z.assign(age=np.log(Z["age"]))


def with_wb(Z):
    Z = with_log_age(Z)
    wb = Z["water"] / (Z["cement"] + Z["slag"] + Z["ash"])
    return Z.drop(columns="water").assign(w_b=wb)


rows = []
for name, f in [("raw features", lambda Z: Z), ("log(age)", with_log_age),
                ("log(age) + w/b instead of water", with_wb)]:
    p_, r2_, rm_ = fit_plain(f(X_train), f(X_test))
    rows.append({"features": name, "p": p_, "test_R2": r2_, "test_RMSE": rm_})
bonus = pd.DataFrame(rows).round(3)
save(bonus, "A_bonus.csv")
