"""PW4 Session B: wine chemistry (unsupervised learning).

Run from the PW4 folder with the ``cspc`` environment active:
    python sessionB.py

Data: UCI Wine (Forina et al.), shipped with scikit-learn, so no download is needed.
Output: results/B_*.csv tables and figures/B_*.png plots.
"""

import os

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.datasets import load_wine
from sklearn.decomposition import PCA
from sklearn.model_selection import train_test_split
from sklearn.neighbors import KNeighborsClassifier
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

K_CLUSTERS = 3  # chosen from the elbow plot (see README)

os.makedirs("results", exist_ok=True)
os.makedirs("figures", exist_ok=True)
pd.set_option("display.width", 200)


def title(text):
    print("\n" + "-" * 26 + f" {text} " + "-" * 26)


def save(df, name, index=False):
    df.to_csv(f"results/{name}", index=index)
    print(df.to_string(index=index))


# ---------------------------------------------------------------- B1
title("B1 Load and hide the labels")
wine = load_wine(as_frame=True)
X = wine.data
cultivar = wine.target  # set aside until B6
print(wine.DESCR[:1800])
desc = X.describe().T
desc["range"] = desc["max"] - desc["min"]
print(desc[["mean", "std", "min", "max", "range"]].sort_values("std", ascending=False).round(3).to_string())

# ---------------------------------------------------------------- B2
title("B2 PCA on raw data")
pca_raw = PCA().fit(X)
print("Explained variance ratio PC1 (raw):", round(pca_raw.explained_variance_ratio_[0], 4))
load_raw = pd.Series(pca_raw.components_[0], index=X.columns)
print(load_raw.reindex(load_raw.abs().sort_values(ascending=False).index).round(4).to_string())

# ---------------------------------------------------------------- B3
title("B3 Scale, then PCA")
scaler = StandardScaler()
Z = scaler.fit_transform(X)
print("Means after scaling (max |mean|):", np.abs(Z.mean(axis=0)).max().round(6))
print("Std after scaling:", Z.std(axis=0).round(3))
pca = PCA().fit(Z)
evr = pca.explained_variance_ratio_
scree = pd.DataFrame({"component": [f"PC{i+1}" for i in range(len(evr))],
                      "explained_ratio": evr.round(4),
                      "cumulative": np.cumsum(evr).round(4)})
save(scree, "B_scree.csv")
n90 = int(np.argmax(np.cumsum(evr) >= 0.9) + 1)
print(f"Components needed for 90%: {n90};  PC1+PC2 keep {np.cumsum(evr)[1]:.3f}")

fig, ax = plt.subplots(figsize=(7, 4.2))
idx = np.arange(1, len(evr) + 1)
ax.bar(idx, evr, label="explained ratio")
ax.plot(idx, np.cumsum(evr), "o-", color="C1", label="cumulative")
ax.axhline(0.9, color="grey", ls="--", label="90%")
ax.set_xticks(idx)
ax.set(xlabel="Principal component", ylabel="Fraction of variance", title="Scree plot (scaled data)")
ax.legend()
fig.tight_layout()
fig.savefig("figures/B3_scree.png", dpi=150)
plt.close(fig)

loadings = pd.DataFrame(pca.components_[:2].T, index=X.columns, columns=["PC1", "PC2"])
for pc in ["PC1", "PC2"]:
    print(f"\n{pc} loadings (sorted):")
    print(loadings[pc].sort_values().round(3).to_string())
save(loadings.round(3).sort_values("PC1"), "B_loadings.csv", index=True)

scores = pca.transform(Z)
fig, ax = plt.subplots(figsize=(6, 5))
ax.scatter(scores[:, 0], scores[:, 1], s=15, color="C0")
ax.set(xlabel="PC1", ylabel="PC2", title="Wines on the PC1–PC2 plane")
fig.tight_layout()
fig.savefig("figures/B3_pc_scatter.png", dpi=150)
plt.close(fig)

# ---------------------------------------------------------------- B4
title("B4 K-Means")
rows = []
for rs in range(8):
    km1 = KMeans(n_clusters=3, init="k-means++", n_init=1, max_iter=300, random_state=rs).fit(Z)
    rows.append({"random_state": rs, "inertia": round(km1.inertia_, 3), "n_iter": km1.n_iter_})
save(pd.DataFrame(rows), "B_ninit1.csv")

rows = []
for k in range(1, 11):
    km_k = KMeans(n_clusters=k, n_init=10, random_state=0).fit(Z)
    rows.append({"k": k, "inertia": round(km_k.inertia_, 1)})
elbow = pd.DataFrame(rows)
elbow["drop"] = (-elbow["inertia"].diff()).round(1)
save(elbow, "B_elbow.csv")

fig, ax = plt.subplots(figsize=(6.5, 4.2))
ax.plot(elbow["k"], elbow["inertia"], "o-")
ax.axvline(K_CLUSTERS, color="grey", ls="--", label=f"chosen k = {K_CLUSTERS}")
ax.set(xlabel="k (number of clusters)", ylabel="Inertia", title="Elbow plot")
ax.set_xticks(range(1, 11))
ax.legend()
fig.tight_layout()
fig.savefig("figures/B4_elbow.png", dpi=150)
plt.close(fig)

# ---------------------------------------------------------------- B5
title("B5 What are the clusters?")
km = KMeans(n_clusters=K_CLUSTERS, init="k-means++", n_init=10, max_iter=300, random_state=0).fit(Z)
print("Cluster sizes:", np.bincount(km.labels_))
centres = pd.DataFrame(scaler.inverse_transform(km.cluster_centers_), columns=X.columns)
centres.index.name = "cluster"
save(centres.round(2).T, "B_centres.csv", index=True)
z_centres = pd.DataFrame(km.cluster_centers_, columns=X.columns).round(2)
print("\nCentres in scaled units (SD from the mean):")
print(z_centres.T.to_string())

fig, ax = plt.subplots(figsize=(6, 5))
sc = ax.scatter(scores[:, 0], scores[:, 1], c=km.labels_, cmap="viridis", s=15)
ax.legend(*sc.legend_elements(), title="cluster")
ax.set(xlabel="PC1", ylabel="PC2", title="K-Means clusters (k = 3) on PC1–PC2")
fig.tight_layout()
fig.savefig("figures/B5_clusters.png", dpi=150)
plt.close(fig)

# ---------------------------------------------------------------- B6
title("B6 The reveal")


def agreement(labels, name):
    table = pd.crosstab(cultivar, labels)
    print(f"\n{name}\n{table}")
    return table.max(axis=0).sum() / len(cultivar)


versions = {
    "(i) scaled data": KMeans(3, n_init=10, random_state=0).fit_predict(Z),
    "(ii) raw unscaled data": KMeans(3, n_init=10, random_state=0).fit_predict(X),
    "(iii) PC1+PC2 of scaled data": KMeans(3, n_init=10, random_state=0).fit_predict(scores[:, :2]),
}
agree = pd.DataFrame([{"version": v, "agreement": round(agreement(lab, v), 3)}
                      for v, lab in versions.items()])
print()
save(agree, "B_agreement.csv")

# ---------------------------------------------------------------- Bonus
title("Bonus: what do labels buy you?")
X_tr, X_te, c_tr, c_te = train_test_split(X, cultivar, test_size=0.25,
                                          random_state=42, stratify=cultivar)
m1 = make_pipeline(StandardScaler(), KNeighborsClassifier(5)).fit(X_tr, c_tr)
m2 = make_pipeline(StandardScaler(), PCA(n_components=2), KNeighborsClassifier(5)).fit(X_tr, c_tr)
bonus = pd.DataFrame([
    {"model": "Scaler + KNN(5), all 13 features", "test_accuracy": m1.score(X_te, c_te)},
    {"model": "Scaler + PCA(2) + KNN(5)", "test_accuracy": m2.score(X_te, c_te)},
]).round(3)
save(bonus, "B_bonus.csv")
