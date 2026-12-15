## PW1 - Lab A: Reproducible Foundations

**What I built:**
- Built a radioactive decay simulation using pure Python loops and vectorized NumPy code.
- Set up conda environment tracking, .gitignore rules, and full Git workflow.

## Results & Performance Comparison
- **N0**: 200,000 atoms
- **Pure-Python loop execution time**: 11.11722 seconds
- **NumPy execution time**:          0.0003 seconds
- **Speed-up factor**: 42860.36x faster than pure-Python loop

**Tests:** all passing? yes

**Conclusion:**
- Vectorized operations with NumPy dramatically increase execution speed compared to standard Python loops.
- Automated unit tests with pytest ensure code correctness, while Conda environment files maintain reproducibility across different machines.

**Reproducibility test (Stretch Goal):**
- Tested code on a partner's machine: environment built seamlessly without modifications, and all pytest cases passed without errors.

## PW1 Lab B
**What the data showed:** The data demonstrates an exponential decay process over time, with the count decreasing rapidly at first and then leveling off. 
**Match with analytical law:** The observed data points closely match the analytical decay curve ($N_{0}e^{-\lambda t}$), confirming that the analytical law accurately describes the observed phenomenon.
**Snakemake Pipeline:** The Snakemake pipeline automates the generation of the plot, ensuring `figure.png` is only rebuilt if the input dataset (`decay_observed.csv`) or the python script (`plot.py`) changes.x



# PW2 — Lab B: Optimization in Chemistry[cite: 1]

## Overview
This section focuses on the practical application of numerical optimization and differentiation methods to chemical problems: fitting reaction kinetics, determining chemical equilibrium compositions, and detecting the equivalence point in an acid-base titration[cite: 1].

---

## Part 2: Three Routes to a Minimum[cite: 1]

### 2A. Easy Convex Function ($f(x) = (x-3)^2 + 1$)[cite: 1]
For this quadratic function with a single global minimum at $x = 3$, three optimization approaches were evaluated starting from $x_0 = 0$[cite: 1]:
1. **Gradient Descent (by hand)**: Converged reliably to $x \approx 3.0000$ using a fixed step size[cite: 1].
2. **Newton's Method (`scipy.optimize.newton` on $f'(x) = 0$)**: Converged to $x = 3.0000$ in very few iterations due to constant positive curvature ($f''(x) = 2$)[cite: 1].
3. **SLSQP (`scipy.optimize.minimize`)**: Accurately located the minimum at $x = 3.0000$[cite: 1].

*Takeaway*: On smooth, convex landscapes, all three algorithms easily find the correct global minimum[cite: 1, 2].

### 2B. A Harder Landscape ($g(x) = x^4 - 3x^2 + x + 5$)[cite: 1]
This function features multiple stationary points (two local minima and one local maximum)[cite: 1]. Method behavior strongly depends on the initial guess $x_0$[cite: 1, 2]:

* **Starting from $x_0 = 0$**:
  * **Gradient Descent**: Steps downhill along the negative gradient toward the negative local minimum[cite: 1].
  * **Newton's Method**: Finds the nearest stationary point at $x \approx 0.17$[cite: 1]. Evaluating the second derivative reveals $g''(x) < 0$, confirming that Newton's method landed on a **local maximum**, not a minimum[cite: 1].
  * **SLSQP**: Converges to a local minimum depending on gradient evaluation[cite: 1].
* **Starting from $x_0 = 2$**:
  * All three methods fall into the basin of attraction of the right-hand minimum ($x \approx 1.14$, where $g''(x) > 0$)[cite: 1].

*Key lesson*: On non-convex landscapes, algorithm selection and initial starting values are crucial[cite: 2]. Because Newton's method solves $g'(x) = 0$, checking the sign of the curvature ($g''$) is necessary to distinguish minima from maxima[cite: 1].

---

## Part 3: Chemistry 1 — Fit a Reaction Rate[cite: 2]

Non-linear least squares regression was applied to noisy concentration measurements over time following first-order kinetics $C(t) = C_0 e^{-kt}$ by minimizing the residual sum of squares[cite: 2]:
$$\text{error}(k) = \sum_{i} \left(C_{\text{measured}, i} - C_0 e^{-kt_i}\right)^2$$[cite: 2]

* **Initial concentration $C_0$**: Set to the first measured data point[cite: 2].
* **Optimization routine**: SLSQP (`scipy.optimize.minimize`) with bound constraints $k \in [0, 5]$ and initial estimate $x_0 = 0.5$[cite: 2].
* **Results**: The optimal rate constant converged to $k \approx 0.25 \, \text{s}^{-1}$[cite: 2].
* The fitted exponential decay curve accurately traces the experimental data (`kinetics.png`)[cite: 2].

---

## Part 4: Chemistry 2 — Chemical Equilibrium[cite: 2]

For the gas-phase reaction:
$$\text{H}_2 + \text{I}_2 \rightleftharpoons 2\text{HI}$$[cite: 2]
starting with $1\text{ mol } \text{H}_2$ and $1\text{ mol } \text{I}_2$, the amounts at extent $x$ are $n_{\text{H}_2} = 1 - x$, $n_{\text{I}_2} = 1 - x$, and $n_{\text{HI}} = 2x$[cite: 2]. The system satisfies the equilibrium relation[cite: 2]:
$$K = \frac{(2x)^2}{(1-x)(1-x)} \implies k_{\text{imbalance}}(x) = \frac{4x^2}{(1-x)^2} - K = 0$$[cite: 2]

The extent $x$ was determined using two numerical techniques[cite: 2]:
1. **Newton's method (`scipy.optimize.newton`)**: Direct root-finding on $k_{\text{imbalance}}(x) = 0$[cite: 2].
2. **SLSQP minimization (`scipy.optimize.minimize`)**: Minimizing $(k_{\text{imbalance}}(x))^2$ subject to $x \in [0, 0.999]$[cite: 2].

* **Comparison**: Both methods converged to identical equilibrium extents within numerical tolerance[cite: 2].
* **Equilibrium Composition**:
  * $n_{\text{H}_2} = 1 - x$[cite: 2]
  * $n_{\text{I}_2} = 1 - x$[cite: 2]
  * $n_{\text{HI}} = 2x$[cite: 2]
* Species amounts as a function of reaction progress and the marked equilibrium point are displayed in `equilibrium.png`[cite: 2].

---

## Part 5 (Bonus): Chemistry 3 — Titration Equivalence Point[cite: 2]

In an acid-base titration, the equivalence point represents the volume of titrant where pH changes most rapidly (the maximum of the first derivative $\frac{dpH}{dV}$)[cite: 2].

* **Numerical Analysis**:
  1. The derivative curve was calculated via central differences using `np.gradient(pH, V)`[cite: 3].
  2. The point of steepest increase was identified via `np.argmax(slope)`[cite: 3].
* **Results**: The equivalence point was located at $V_{\text{equiv}} \approx 50.0\text{ mL}$, coinciding with the inflection point of the titration curve and the sharp peak of the derivative[cite: 3].
* The titration curve and its derivative are plotted side-by-side in `titration.png`[cite: 3].

# PW3 — Data, distributions, testing, and causation

Run the complete analysis from its folder, following the same relative-path style as the earlier practical-work scripts:

```bash
conda activate cspc
cd "PW3/Lab 3"
python analyze_pw3.py
```

The script reads `heart.csv` and `chemicals_cancer.csv` from the current folder, prints the numerical results, and regenerates the plots there. It uses pandas, NumPy, SciPy, and Matplotlib.

## Session 1 — Heart data

The heart table has **303 patients and 14 columns**. The four continuous columns used below are age, cholesterol (`chol`), resting blood pressure (`trestbps`), and maximum heart rate (`thalach`).

| Variable | Distribution and normality verdict |
| --- | --- |
| Age | Roughly bell-shaped and close to normal, with a slight left skew. Shapiro–Wilk gives W = 0.9865, p = 0.0061, so exact normality is rejected at the 5% level; the histogram and Q–Q plot show that the departure is modest. |
| Cholesterol (`chol`) | Not normal: it is strongly right-skewed, with several unusually high values. The Q–Q plot bends sharply in the upper tail. W = 0.9473, p = 5.9 × 10⁻⁹. |
| Resting blood pressure (`trestbps`) | Not normal: it has a right tail and high outliers. W = 0.9665, p = 1.8 × 10⁻⁶, and the Q–Q plot departs from the reference line in the upper tail. |
| Maximum heart rate (`thalach`) | Roughly unimodal, but not well described by a normal distribution: the lower tail and extreme values depart from the Q–Q line. W = 0.9765, p = 7.0 × 10⁻⁵. |

The Shapiro–Wilk test checks exact normality, so I read it together with the plots and skewness rather than treating its p-value alone as a measure of practical importance.

![Heart-variable histograms](PW3/Lab%203/heart_distributions.png)

![Heart-variable normal Q–Q plots](PW3/Lab%203/heart_qqplots.png)

## Session 2 — Heart data

Patients with heart disease (target = 1, n = 139) had a lower average maximum heart rate (**139.26 bpm**, SEM 1.92; 95% CI 135.47–143.05) than healthy patients (target = 0, n = 164; **158.38 bpm**, SEM 1.50; 95% CI 155.42–161.34). The disease group's `thalach` values are reasonably consistent with normality (Shapiro p = 0.352), while the healthy group's are not (p = 0.00054). I used a two-sided Mann–Whitney U test rather than assuming normally distributed values in both groups. The difference is statistically clear (U = 5,806.5, p = 1.86 × 10⁻¹³). The confidence intervals also show the groups' means are well separated; this agrees with the test. The bars below show the means and 95% confidence intervals.

![Mean maximum heart rate with 95% confidence intervals](PW3/Lab%203/thalach_by_target.png)

Age and maximum heart rate have a **moderate negative rank correlation** (Spearman ρ = −0.392, p = 1.51 × 10⁻¹²): in this sample, older patients tend to reach a lower maximum heart rate. This is an association, not evidence that age alone caused the difference.

![Age and maximum heart rate scatter plot](PW3/Lab%203/age_vs_thalach.png)

For the bonus, target's Shannon entropy is **0.995 bits** out of a maximum of 1 bit. The two classes are nearly balanced, so guessing the more common class provides little advantage over a 50/50 guess.

## Chemical-exposure mystery

The synthetic table has **1,000 records**. The naive Pearson correlations with malignancy are:

| Chemical | Pearson correlation with malignancy |
| --- | ---: |
| Benzene | 0.385 |
| Cadmium | 0.880 |

Read alone, these values make cadmium look much more suspicious. But cadmium is almost a proxy for the area's pollution index (r = 0.982), and malignancy also rises with the pollution index (r = 0.895). Benzene is almost unrelated to the pollution index (r = 0.054).

To account for pollution as a possible third factor, I hold its value approximately constant by keeping only the 96 people whose pollution index is between 45 and 55. Within this group, benzene remains associated with malignancy (r = 0.668, p < 0.001), while cadmium is not (r = −0.037, p = 0.723). So the strong overall cadmium association disappears when we compare people with similar pollution exposure.

The synthetic dataset's intended cause is **benzene**. Cadmium looked guilty because it tracks pollution, which itself tracks malignancy; among people with similar pollution exposure, the cadmium relationship disappears while the benzene relationship remains. This supports benzene as the culprit in this synthetic example. For real observational data, this kind of comparison is evidence about confounding, not proof of causation.

![Chemical levels and malignancy; point color shows pollution index](PW3/Lab%203/chemical_associations.png)

## PW3 data source

Heart Disease (Cleveland), UCI Machine Learning Repository, available at <https://archive.ics.uci.edu/dataset/45/heart+disease>. The Moodle copy supplied for the practical is used here. The synthetic chemical dataset is supplied with the practical.

# PW4 — Machine learning: supervised and unsupervised

Everything in PW4 is reproduced by one command:

```bash
conda activate cspc
cd PW4
snakemake --cores 1
```

`fetch_concrete.py` downloads the concrete data and writes `data/concrete.csv`; `sessionA.py` (concrete, supervised) writes `results/A_*.csv` and `figures/A_*.png`; `sessionB.py` (wine, unsupervised) writes `results/B_*.csv` and `figures/B_*.png`. `fetch_concrete.py` uses `ucimlrepo` (UCI id 165). If the UCI server cannot be reached, it falls back to `raw/Concrete_Data.xls`, an unmodified copy of the original UCI file (same 1030 rows, same order), so the pipeline still runs offline.

## Session A — Concrete strength (supervised learning)

Data: Yeh, I.-C. (1998). *Concrete Compressive Strength* [Dataset]. UCI Machine Learning Repository. <https://doi.org/10.24432/C5PK67>. Original paper: I.-C. Yeh, "Modeling of strength of high-performance concrete using artificial neural networks", *Cement and Concrete Research* 28(12), 1797–1808 (1998).

### A1. Variables

I renamed the columns by position; the script prints every original name next to its new name, and the order matches.

| New name | Original variable | Role | Unit |
| --- | --- | --- | --- |
| `cement` | Cement (component 1) | input | kg/m³ of mixture |
| `slag` | Blast furnace slag (component 2) | input | kg/m³ |
| `ash` | Fly ash (component 3) | input | kg/m³ |
| `water` | Water (component 4) | input | kg/m³ |
| `superplastic` | Superplasticizer (component 5) | input | kg/m³ |
| `coarse_agg` | Coarse aggregate (component 6) | input | kg/m³ |
| `fine_agg` | Fine aggregate (component 7) | input | kg/m³ |
| `age` | Age | input | days (1–365) |
| `strength` | Concrete compressive strength | target | MPa |

### A2. Cleaning

The table has **1030 rows, no missing values, and 25 duplicate rows**. After `drop_duplicates()` **1005 rows** remain.

Why duplicates are a problem: after a random split, one copy of a row can land in the training set and the other in the test set. The model is then "tested" on a row it has already seen, so the test score is too optimistic. This is a leak from training to test. It is worst for KNN with K = 1 or an unlimited tree, which can memorise rows exactly.

From `df.describe()`: `coarse_agg` (mean ≈ 974 kg/m³), `fine_agg` (≈ 773) and `cement` (≈ 279) are on much larger numerical scales than `superplastic` (mean ≈ 6, max 32) and `age` (1–365). So any method that uses distances (KNN) or compares coefficients needs scaling.

![Strength vs cement and age](PW4/figures/A2_strength_vs_cement_age.png)

- **Strength vs cement:** a positive but very scattered trend. More cement generally gives stronger concrete, but at the same cement content the strength varies by 40–50 MPa, because the other ingredients and the age also matter.
- **Strength vs age:** age takes only a few discrete values (3, 7, 14, 28, 56, 90, … days). Strength rises quickly over the first ~28 days and then levels off. The growth is roughly linear in log(age), not in age.

### A3. Split

`train_test_split(X, y, test_size=0.2, random_state=42)` gives **804 training rows and 201 test rows**. From here on, all models and scalers are fitted on the training part only.

### A4. Linear regression

Fitted equation (strength in MPa, ingredients in kg/m³, age in days):

$$\widehat{\text{strength}} = -23.23 + 0.1166\,\text{cement} + 0.0980\,\text{slag} + 0.0846\,\text{ash} - 0.1317\,\text{water} + 0.3301\,\text{superplastic} + 0.0155\,\text{coarse\_agg} + 0.0206\,\text{fine\_agg} + 0.1106\,\text{age}$$

The ingredient coefficients are in MPa per kg/m³, the age coefficient in MPa per day, and the intercept in MPa.

| train RMSE (MPa) | test RMSE (MPa) | test MAE (MPa) | train R² | train adj. R² | test R² |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 10.003 | 11.192 | 8.896 | 0.610 | 0.606 | 0.580 |

![Residuals vs age](PW4/figures/A4_residuals_vs_age.png)

The residuals are **not random**: they form an arch over log(age). Young samples (≤ 7 days) are over-predicted (mean residual −10.4 MPa), samples of 28–90 days are under-predicted (+9.2 MPa), and the oldest ones are over-predicted again. A straight line in `age` cannot follow a curve that rises fast and then saturates. A systematic pattern in the residuals means the model has the wrong functional form: there is structure left in the data that the model did not capture, so its errors can be predicted, which a good model's errors cannot.

### A5. Polynomial regression

| degree | p (features) | train RMSE | test RMSE | train R² | train adj. R² | test R² |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 8 | 10.003 | 11.192 | 0.610 | 0.606 | 0.580 |
| 2 | 44 | 6.988 | 8.309 | 0.810 | 0.798 | 0.769 |
| 3 | 164 | 4.395 | 5.944 | 0.925 | 0.905 | **0.882** |
| 4 | 494 | 2.332 | 39.188 | 0.979 | 0.945 | **−4.148** |

**I choose degree 3**: it has the lowest test RMSE (5.9 MPa) and the highest test R², and the gap between train and test is still small. At **degree 4** there are 494 features for only 804 training rows, so the model has almost one parameter per two rows. It fits the training set almost perfectly (R² = 0.979) but predicts new mixes terribly (test RMSE 39 MPa, test R² below zero, i.e. worse than predicting the mean). This is overfitting. **The adjusted R² does not protect us**: it is still 0.945 at degree 4, which looks excellent. It only applies a mild penalty for p and is still computed on the training data, so it cannot see what happens on unseen data. Only the test set (or cross-validation) reveals the problem.

### A6. Classification (≥ 40 MPa)

Class proportions: 64.2 % below 40 MPa (0), 35.8 % at or above (1). `stratify=y_class` keeps these proportions in both parts. `strength` is not among the inputs.

**KNN sweep (StandardScaler + KNN):**

| K | 1 | 3 | 5 | 7 | 15 | 25 | 51 | 101 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| train acc. | 0.999 | 0.933 | 0.907 | 0.893 | 0.848 | 0.841 | 0.805 | 0.757 |
| test acc. | 0.831 | 0.801 | 0.816 | **0.836** | 0.826 | 0.806 | 0.776 | 0.736 |

![KNN sweep](PW4/figures/A6_knn_sweep.png)

**Chosen K = 7.** K = 1 memorises the training set (train 0.999), so it overfits. Large K (51, 101) averages over too many neighbours and underfits, so both accuracies fall. K = 7 has the best test accuracy, with a moderate train/test gap. K = 15 is almost as good and would be an equally defensible choice.

At K = 7: test accuracy **0.836 with the scaler** and **0.821 without**.

**Five different splits** (K = 7, tree depth 5):

| random_state | KNN scaled | KNN unscaled | Tree (depth 5) |
| --- | ---: | ---: | ---: |
| 0 | 0.801 | 0.801 | 0.846 |
| 1 | 0.851 | 0.831 | 0.871 |
| 2 | 0.826 | 0.831 | 0.866 |
| 3 | 0.836 | 0.836 | 0.841 |
| 4 | 0.806 | 0.791 | 0.826 |
| **mean ± std** | **0.824 ± 0.021** | **0.818 ± 0.020** | **0.850 ± 0.018** |

Only the split changes, yet test accuracy moves by about ±0.02 (5 percentage points from best to worst). So the scaled-vs-unscaled difference (0.015 on one split, 0.006 on average) is **smaller than the spread and not meaningful** here. Differences of one or two percentage points between neighbouring K values are also within the noise. The tree is ahead of KNN on every one of the five splits, so that difference is more likely real, but it is still only about 1.5 standard deviations.

**Decision tree sweep (criterion = "entropy"):**

| max_depth | 1 | 2 | 3 | 4 | 5 | 6 | 8 | None (11) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| leaves | 2 | 4 | 8 | 16 | 26 | 38 | 61 | 80 |
| train acc. | 0.755 | 0.755 | 0.840 | 0.869 | 0.889 | 0.930 | 0.973 | 0.999 |
| test acc. | 0.701 | 0.701 | 0.796 | 0.826 | **0.846** | 0.841 | 0.856 | 0.876 |

![Tree sweep](PW4/figures/A6_tree_sweep.png)

As the tree grows, train accuracy climbs to 0.999 but test accuracy grows much more slowly, so **the train–test gap widens** from about 0.04 (depth 3–5) to about 0.12 (unlimited). **I choose max_depth = 5** (26 leaves). The unlimited tree scores 0.03 higher on this one test set, but that is only about 1.5 times the split-to-split spread. It needs 80 leaves and 11 levels, its leaves are often pure on just one or two training rows (so its probabilities are 0 or 1), and nobody can read it. The depth-5 tree keeps most of the accuracy, has a small train/test gap, and can still be inspected and explained to an engineer.

Top two levels of the chosen tree:

```
|--- age <= 42.00
|   |--- cement <= 257.70
|   |--- cement >  257.70
|--- age >  42.00
|   |--- superplastic <= 6.41
|   |--- superplastic >  6.41
```

**Root question: "is the sample older than 42 days?"** This makes physical sense: cement keeps hydrating for weeks, so a young sample often has not yet reached 40 MPa whatever its recipe. The next questions are also physical: young concrete needs a lot of cement to be strong already, and in old concrete superplasticizer, which allows less water and so a lower w/c ratio, separates strong from weak mixes.

### A7. The metrics that matter

| Model (threshold) | TP | FP | FN | TN | accuracy | precision | recall | F1 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| KNN K = 7 (0.5) | 54 | 15 | 18 | 114 | 0.836 | 0.783 | 0.750 | 0.766 |
| Tree depth 5 (0.5) | 58 | 17 | 14 | 112 | 0.846 | 0.773 | 0.806 | 0.789 |
| KNN K = 7 (**0.9**, chosen) | 18 | 1 | 54 | 128 | 0.726 | 0.947 | 0.250 | 0.396 |

On a construction site the **dangerous mistake is a false positive**: the model says a mix reaches 40 MPa, the engineer uses it in a structure, and in reality it is weaker. A false negative only means a good mix is rejected or re-tested, which costs money, not safety. FP is controlled by **precision** = TP / (TP + FP).

Threshold study for KNN (K = 7):

| threshold | TP | FP | FN | TN | precision | recall | F1 | accuracy |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 0.3 | 61 | 23 | 11 | 106 | 0.726 | 0.847 | 0.782 | 0.831 |
| 0.5 | 54 | 15 | 18 | 114 | 0.783 | 0.750 | 0.766 | 0.836 |
| 0.7 | 39 | 11 | 33 | 118 | 0.780 | 0.542 | 0.639 | 0.781 |
| 0.9 | 18 | 1 | 54 | 128 | 0.947 | 0.250 | 0.396 | 0.726 |

With K = 7 the probabilities can only be multiples of 1/7, so t = 0.7 means "at least 5 of 7 neighbours are strong" and t = 0.9 means "all 7 neighbours are strong". **I choose t = 0.9**: only 1 of the 129 weak test mixes is wrongly accepted (precision 0.95). At 0.7 there are still 11 false positives, and precision barely improves over 0.5. **The price of the safer threshold** is recall: only 25 % of the mixes that really reach 40 MPa are accepted, so 54 good mixes would be sent for extra testing or redesign, and accuracy and F1 drop. For a safety decision I accept that cost. In practice the model would be a pre-screen, and the accepted mixes would still be checked by crushing test cylinders.

The final table is saved to `results/A_metrics.csv`.

### A8. Which ingredients matter?

| feature | raw coef. | standardised coef. (MPa per SD) | tree importance | perm. KNN (ΔF1) | perm. tree (ΔF1) |
| --- | ---: | ---: | ---: | ---: | ---: |
| cement | 0.1166 | **12.12** | **0.253** | **0.166** | **0.170** |
| slag | 0.0980 | 8.44 | 0.036 | 0.056 | 0.009 |
| ash | 0.0846 | 5.44 | 0.037 | 0.015 | 0.000 |
| water | −0.1317 | −2.84 | 0.095 | 0.069 | 0.012 |
| superplastic | **0.3301** | 1.96 | 0.165 | 0.066 | **0.188** |
| coarse_agg | 0.0155 | 1.19 | 0.011 | 0.037 | 0.002 |
| fine_agg | 0.0206 | 1.67 | 0.091 | 0.081 | 0.072 |
| age | 0.1106 | 6.89 | **0.313** | **0.177** | 0.165 |

(Permutation importances are averaged over 20 shuffles; their standard deviations, 0.01–0.04, are in `results/A_importance.csv`.)

![Feature importance](PW4/figures/A8_importance.png)

- **Raw vs standardised coefficients.** By |raw coefficient| the ranking is superplastic > water > cement > age > …, but by |standardised coefficient| it is cement > slag > age > ash > water > superplastic. A raw coefficient is "MPa per kg/m³", so an ingredient that only varies over a few kg/m³ (superplasticizer, SD ≈ 6) gets a large coefficient even if it moves the strength little in practice. Cement varies by about 104 kg/m³, so its small per-kg coefficient adds up to 12 MPa per standard deviation. Standardised coefficients measure the effect of a *typical* change, so they can be compared.
- **Agreement.** All methods place **cement** and **age** in the top three. The tree methods also put **superplasticizer** high, while the linear model puts slag high instead. The linear model cannot see the strong non-linear effect of age, and it gives water a smaller weight than it really has.
- **Water–cement ratio and age.** The ranking is broadly consistent with the engineers' rule. Cement and age come out on top everywhere. Water has a negative coefficient and sizeable tree and KNN importance. Superplasticizer matters because its job is to reduce the water needed, i.e. to lower w/c. No single column *is* the w/c ratio, so its effect is spread over cement, water and superplasticizer (the bonus below fixes this).
- **Causation.** No. Importance measures how much the *model* relies on a feature to predict in *this* data, not what happens if you change the recipe. As in PW3, inputs are correlated (superplasticizer is used together with low water and high cement), so a model can credit one ingredient for the effect of another. Only a controlled experiment, changing one ingredient and keeping the others fixed, shows a causal effect.

### Bonus — let physics choose the features

| features (plain linear regression) | p | test R² | test RMSE (MPa) |
| --- | ---: | ---: | ---: |
| raw features | 8 | 0.580 | 11.19 |
| age → log(age) | 8 | 0.804 | 7.65 |
| age → log(age), water → w/b = water / (cement + slag + ash) | 8 | 0.806 | 7.60 |

Replacing age by log(age) alone raises test R² from 0.58 to 0.80 with still **8** features. That beats the degree-2 polynomial (44 features, test R² 0.769) and is not far from degree 3 (164 features, 0.882). Adding Abrams' w/b ratio helps a little more. **Domain knowledge buys accuracy far more cheaply than model flexibility**: one physically correct transformation does what dozens of blind polynomial terms do, keeps the model readable, and carries no risk of the degree-4 blow-up.

## Session B — Wine chemistry (unsupervised learning)

Data: Forina, M. et al. (1988), *Wine* [Dataset], UCI Machine Learning Repository, <https://doi.org/10.24432/C5PC7J>, loaded with `sklearn.datasets.load_wine`.

### B1. Data

According to `wine.DESCR`, the data are the results of a chemical analysis of **178 wines grown in the same region of Italy** from **three different cultivars** (59, 71 and 48 wines). For each wine, **13 constituents** were measured: alcohol, malic acid, ash, alkalinity of ash, magnesium, total phenols, flavanoids, non-flavanoid phenols, proanthocyanins, colour intensity, hue, OD280/OD315 of diluted wines (a protein/phenol absorbance ratio) and proline (an amino acid). There are no missing values. The cultivar labels were set aside until B6.

From `X.describe()`: **proline** has by far the largest range and standard deviation (278–1680, SD ≈ 315), followed by **magnesium** (70–162, SD ≈ 14) and alkalinity of ash (SD ≈ 3.3). The smallest are **non-flavanoid phenols** (SD ≈ 0.12), **hue** (SD ≈ 0.23) and **ash** (SD ≈ 0.27). The spreads differ by a factor of about 2500.

### B2. PCA on raw data

PC1 of the raw data explains **99.8 %** of the variance, and its loadings are proline 0.9998, magnesium 0.018, with everything else below 0.005 in absolute value. **Proline dominates PC1** simply because its numbers are the biggest: its variance (≈ 99 000) is hundreds of times that of any other column, and PCA without scaling looks for the direction of largest variance in raw units. I **would not accept** this PC1 as "the main chemical difference between the wines". It is just the proline axis, and it reflects the unit (mg/L) rather than chemistry. If proline were measured in g/L, it would disappear from PC1.

### B3. Scale, then PCA

After `StandardScaler` every column has mean 0 and standard deviation 1.

| | PC1 | PC2 | PC3 | PC4 | PC5 | PC6 | PC7 | PC8 | PC9 | PC10 | PC11 | PC12 | PC13 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| ratio | 0.362 | 0.192 | 0.111 | 0.071 | 0.066 | 0.049 | 0.042 | 0.027 | 0.022 | 0.019 | 0.017 | 0.013 | 0.008 |
| cumulative | 0.362 | 0.554 | 0.665 | 0.736 | 0.802 | 0.851 | 0.893 | **0.920** | 0.942 | 0.962 | 0.979 | 0.992 | 1.000 |

![Scree plot](PW4/figures/B3_scree.png)

**8 components** are needed to keep 90 % of the variance. The **PC1–PC2 plane keeps 55.4 %**. Now the variance is spread over many components, as expected when no single unit dominates.

| feature | PC1 | | feature | PC2 |
| --- | ---: | --- | --- | ---: |
| flavanoids | +0.423 | | colour intensity | +0.530 |
| total phenols | +0.395 | | alcohol | +0.484 |
| OD280/OD315 | +0.376 | | proline | +0.365 |
| proanthocyanins | +0.313 | | ash | +0.316 |
| hue | +0.297 | | magnesium | +0.300 |
| proline | +0.287 | | malic acid | +0.225 |
| alcohol | +0.144 | | … (near 0) | |
| magnesium | +0.142 | | OD280/OD315 | −0.164 |
| … (near 0) | | | hue | −0.279 |
| alkalinity of ash | −0.239 | | | |
| malic acid | −0.245 | | | |
| non-flavanoid phenols | −0.299 | | | |

- **PC1 is a "phenolic richness" axis.** Wines on the positive side are rich in flavanoids, total phenols, proanthocyanins and OD280/OD315 (polyphenols, the tannin and colour compounds from skins and seeds), with a higher hue. Wines on the negative side have more non-flavanoid phenols, malic acid (a sour acid) and alkalinity of ash: they are poorer in polyphenols and more acidic.
- **PC2 is a "strength and colour" axis.** The positive side has deep colour intensity, more alcohol, proline, ash and magnesium (a concentrated, full-bodied wine). The negative side has a higher hue and OD280/OD315, i.e. lighter, less alcoholic wines.

![Wines on PC1–PC2](PW4/figures/B3_pc_scatter.png)

By eye I would guess **three groups**: one on the left (low PC1), one on the right (high PC1, high PC2) and one at the bottom in the middle (low PC2). Together they form a kind of "V" shape.

### B4. K-Means

**(a) k = 3, n_init = 1, random_state = 0…7:**

| random_state | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| inertia | 1277.93 | 1278.76 | 1277.93 | 1277.93 | 1279.97 | 1278.76 | 1282.46 | 1278.76 |

The values differ because K-Means only finds a **local** minimum of the inertia. Each run starts from different random centres and then repeats assign/update steps until nothing changes, so different starts can stop in slightly different partitions. `n_init=10` runs the whole algorithm 10 times from 10 different starts and **keeps the run with the lowest inertia** (here 1277.93), so the result is much less dependent on luck.

**(b) Elbow (n_init = 10, random_state = 0):**

| k | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| inertia | 2314.0 | 1659.0 | 1277.9 | 1180.7 | 1110.4 | 1044.5 | 996.0 | 944.6 | 913.2 | 864.6 |
| drop | — | 655.0 | 381.1 | 97.2 | 70.3 | 65.9 | 48.5 | 51.4 | 31.4 | 48.6 |

![Elbow plot](PW4/figures/B4_elbow.png)

**I choose k = 3.** Going from 2 to 3 clusters still removes 381 units of inertia, but going from 3 to 4 removes only 97, and every further cluster gains even less. That is the elbow. It also matches the three groups seen by eye in B3. **Inertia cannot be minimised directly**: it always decreases when k grows and reaches 0 at k = 178, where every wine is its own cluster. Minimising it would always choose the largest k and tell us nothing about real groups.

### B5. What are the clusters?

Cluster sizes: **65, 51, 62**.

| measurement | cluster 0 | cluster 1 | cluster 2 |
| --- | ---: | ---: | ---: |
| alcohol (%) | 12.25 | 13.13 | 13.68 |
| malic acid | 1.90 | 3.31 | 2.00 |
| ash | 2.23 | 2.42 | 2.47 |
| alkalinity of ash | 20.06 | 21.24 | 17.46 |
| magnesium | 92.74 | 98.67 | 107.97 |
| total phenols | 2.25 | 1.68 | 2.85 |
| flavanoids | 2.05 | 0.82 | 3.00 |
| non-flavanoid phenols | 0.36 | 0.45 | 0.29 |
| proanthocyanins | 1.62 | 1.15 | 1.92 |
| colour intensity | 2.97 | 7.23 | 5.45 |
| hue | 1.06 | 0.69 | 1.07 |
| OD280/OD315 | 2.80 | 1.70 | 3.16 |
| proline | 510 | 619 | 1100 |

- **Cluster 0 (65 wines): light wines.** They have the lowest alcohol (12.3 %), the palest colour (intensity 3.0), low proline and magnesium, and average phenols.
- **Cluster 1 (51 wines): dark, acidic, phenol-poor wines.** They have the most malic acid and the deepest colour (7.2), but the fewest flavanoids (0.8), total phenols and proanthocyanins, and the lowest hue and OD280/OD315.
- **Cluster 2 (62 wines): rich, strong wines.** They have the highest alcohol (13.7 %), very high proline (1100), the most flavanoids and total phenols, high magnesium and low alkalinity of ash.

![Clusters on PC1–PC2](PW4/figures/B5_clusters.png)

The colours match the three groups seen by eye. Cluster 1 is on the low-PC1 (phenol-poor) side, cluster 2 is at high PC1 and PC2 (phenol-rich and strong), and cluster 0 is at low PC2 (light).

### B6. The reveal

Crosstab for K-Means on the scaled data (rows = true cultivar, columns = cluster):

| cultivar \ cluster | 0 | 1 | 2 |
| --- | ---: | ---: | ---: |
| 0 | 0 | 0 | **59** |
| 1 | **65** | 3 | 3 |
| 2 | 0 | **48** | 0 |

| K-Means version (k = 3) | agreement |
| --- | ---: |
| (i) scaled data (13 features) | **0.966** |
| (ii) raw, unscaled data | 0.702 |
| (iii) PC1 + PC2 of the scaled data | **0.966** |

- **(i) Scaled data: 0.966.** Only 6 of 178 wines (all cultivar 1) land in the "wrong" cluster. Every measurement contributes on equal terms, so the clusters follow the real chemical differences.
- **(ii) Raw data: 0.702.** As B2 showed, the raw distances are almost entirely proline distances. K-Means therefore just cuts the proline axis into low, medium and high. Cultivar 0 has high proline, but cultivars 1 and 2 overlap in proline and get mixed up.
- **(iii) PC1 + PC2: 0.966.** Even though this plane keeps only 55 % of the variance (B3), it is the part of the variance that separates the cultivars. The other 45 % is mostly within-cultivar variation and noise, so dropping it costs nothing here: again 6 wines are misplaced, all from cultivar 1, and the score is the same.

K-Means never saw the labels and still recovered the three cultivars with about 97 % agreement. So **the three grape varieties are chemically distinct**: their differences in phenolic content (flavanoids, phenols), colour, alcohol and proline are large compared with the variation between wines of the same cultivar, and the chemistry alone is enough to tell them apart. Cluster 2 corresponds to cultivar 0, cluster 0 to cultivar 1 and cluster 1 to cultivar 2.

### Bonus — what do labels buy you?

| supervised model (test_size = 0.25, stratified) | test accuracy |
| --- | ---: |
| StandardScaler + KNN(5), all 13 features | 0.933 |
| StandardScaler + PCA(2) + KNN(5) | 0.933 |

The supervised accuracy (0.933 on 45 test wines, i.e. 3 errors) is in the same range as the unsupervised agreement (0.966). For this dataset the labels add little, because the cultivars already form well-separated groups. **The comparison is not completely fair:** the agreement was computed on the *same* 178 wines that K-Means was fitted on, and by matching each cluster to its best cultivar *after* seeing the labels. The supervised accuracy is measured on 45 *unseen* wines, after training on only 133, and one test wine changes it by 2.2 percentage points. The two numbers answer different questions ("do the groups exist?" vs "can I classify a new wine?") on different data.

## B7. Snakemake

| rule | needs | produces |
| --- | --- | --- |
| `all` | `results/A_metrics.csv`, `results/B_agreement.csv` | — |
| `fetch` | — | `data/concrete.csv` |
| `session_a` | `data/concrete.csv`, `sessionA.py` | `results/A_metrics.csv` |
| `session_b` | `sessionB.py` | `results/B_agreement.csv` |

1. **`snakemake -n` (dry run)** after deleting `data/` and `results/` plans 4 jobs: `fetch`, `session_a`, `session_b` and `all`. It works backwards from the targets of `all`: `A_metrics.csv` needs `session_a`, which needs `data/concrete.csv`, so `fetch` must run first. `session_b` does not depend on anything else, so it can run in any order. Nothing is executed.
2. **`rm -rf data results` then `snakemake --cores 1`** runs all 4 steps (`session_b`, `fetch`, `session_a`, `all`), recreates the missing folders and rebuilds every file.
3. **Running the same command again** prints *"Nothing to be done (all requested files are present and up to date)."* Every output exists and is newer than all of its inputs, so no rule needs to run again.
4. **Changing K from 7 to 15 in `sessionA.py`** and running again reruns only **`session_a`** (reason: *"Updated input files: sessionA.py"*) and then `all`. `session_b` does not rerun, because none of its inputs changed. **`fetch` does not rerun**, because it does not have `sessionA.py` among its inputs and its output, `data/concrete.csv`, still exists. The data are not downloaded again for a change in the analysis, which is exactly why the download was kept in its own script. (I then set K back to 7 and reran, so the committed results use K = 7.)

The one command that reproduces all of PW4:

```bash
cd PW4 && snakemake --cores 1
```

## PW4 data sources

- Yeh, I.-C. (1998). *Concrete Compressive Strength* [Dataset]. UCI Machine Learning Repository. <https://doi.org/10.24432/C5PK67>
- Forina, M., Leardi, R., Armanino, C., & Lanteri, S. (1988). *Wine* [Dataset]. UCI Machine Learning Repository. <https://doi.org/10.24432/C5PC7J>

# PW5 — Signal processing: where was the earthquake, and how strong?

Everything in PW5 is reproduced by one command:

```bash
conda activate cspc
cd PW5
python steps.py          # steps 1–8 on seismogram A: all figures and numbers
snakemake --cores 1      # steps 9–10: results/events.csv and results/report.txt
```

`steps.py` works through steps 1–8 on `data/seismogram_A.csv` and saves every figure to `figures/`. `analyse.py` contains the finished system as one function, `analyse(csv_file)`, which is run unchanged on both records. `report.py` turns the table into a short text report. Each record has the columns `time_s`, `Z`, `N`, `E` (ground velocity in m/s, 100 samples per second, 300 s long). In this region $v_P = 6.2$ km/s and $v_S = 3.6$ km/s.

## 1. Look at the record

![Raw seismogram A](PW5/figures/step1_raw.png)

The record has **30,000 samples at fs = 100 Hz (300 s)**. For the first ~108 s nothing seems to happen. Then a first, weaker shaking starts at about 108 s. It is **clearest on Z** (up to about 4 mm/s), while N and E barely move. At about 144 s a second, much stronger shaking starts, and it is **largest on the horizontal channels**: N reaches 14.0 mm/s and E reaches 14.8 mm/s, against 5.7 mm/s on Z. After that the motion slowly dies out over about 100 s.

![First 60 s](PW5/figures/step1_zoom_first60s.png)

**The station is not still before the earthquake.** Zoomed in, all three channels show a slow, regular oscillation with a period of about 6–7 s and an amplitude of about 0.006 mm/s, with fine high-frequency noise on top. That is about 2000 times smaller than the earthquake, but it is never zero. This is the background noise of the station (the microseism, see step 2).

## 2. The spectrum

![FFT against index and against fftfreq](PW5/figures/step2a_fft_index_vs_freq.png)

**(a)** Plotted against the array index, the FFT is just 30,000 numbers with two peaks at the two ends, and the x-axis has no physical meaning. `np.fft.fftfreq(N, d=1/fs)` gives the **frequency in Hz of every element**. The step is $1/(N\,\Delta t) = 1/300 = 0.0033$ Hz. The first half of the array holds 0 → +50 Hz, and the second half holds the **negative** frequencies −50 → 0 Hz. That is why the large values at the right end of the index plot are really low frequencies next to 0 Hz. The spectrum is **mirrored around 0 Hz because the signal is real**. For a real signal $X(-f)$ is the complex conjugate of $X(f)$, so $|X(-f)| = |X(f)|$: the negative half carries no new information, and only the positive half is needed for the amplitude. This is also why the amplitude is multiplied by 2.

![Log–log spectra](PW5/figures/step2b_spectrum_loglog.png)

**(b)** The quiet part (first 60 s) is **strongest at about 0.1–0.4 Hz, with a peak at 0.15 Hz** (a period of ~6.7 s, the oscillation seen in step 1). This is the microseism. Above ~0.5 Hz the noise drops to a flat floor of about $10^{-5}$ mm/s. The earthquake raises the whole spectrum, but compared with the noise it adds most of its energy **between about 0.5 and 10 Hz**. In that band the power is 10⁷ times (0.5–1 and 5–10 Hz) to 5 × 10⁷ times (1–2 Hz) higher than during the quiet part. In the microseism band (0.1–0.5 Hz) it is only about 10⁵ times higher, because the noise is already strong there. Above ~10 Hz the earthquake spectrum falls steeply towards the noise floor.

## 3. The inverse transform and a manual band-pass filter

**(a)** `np.allclose(np.fft.ifft(np.fft.fft(Z)).real, Z)` returns **True**: going to frequencies and back gives exactly the original signal. Filtering in the frequency domain relies on this. We change only the frequencies we want to remove (set to zero) and transform back. Because the round trip is lossless, everything we did *not* touch comes back unchanged, so the only change in the signal is the band we deleted.

**(b)** `bandpass(x, fs, a, b)` keeps only $a \le |f| \le b$ and is applied to Z, N and E with **a = 0.5 Hz and b = 10 Hz**:
- **a = 0.5 Hz** is just above the microseism peak (0.1–0.4 Hz), where the station noise is strongest. Below 0.5 Hz the noise is high, and above it the noise drops to the floor.
- **b = 10 Hz**: above 10 Hz the earthquake spectrum falls quickly towards the noise floor, so frequencies above 10 Hz add mostly noise, not earthquake signal. Between 0.5 and 10 Hz the signal-to-noise ratio is highest (step 2).

![Band-pass filter](PW5/figures/step3_bandpass.png)

**(c)** `Z - clean` ("what was removed") shows two things:
- the **slow microseism oscillation** before the earthquake, which is now gone from the filtered trace;
- above all, **large, slow waves of up to ~3 mm/s between about 145 and 175 s**, with a period of about 6 s (0.16 Hz). These are the long-period **surface waves** that arrive after the S-wave.

There is also a little high-frequency energy (> 10 Hz) at the sharp P onset. The filter removed the low frequencies, so the surface waves are mostly gone from the filtered Z; for picking the P and S arrivals this does not matter. Cutting the spectrum sharply also produces small ripples in the filtered trace before the P arrival. They are tiny compared with the arrival itself.

## 4. The envelope

![Envelopes](PW5/figures/step4_envelopes.png)

The envelope is the moving average of |x|. With **0.5 s** (50 samples), the Z envelope shows two clear bursts, at P and at S, and the horizontal envelope $\sqrt{N^2+E^2}$ is small at P and huge at S (about 8 mm/s).
- **Too short (0.05 s = 5 samples):** the "envelope" follows every single oscillation and is very spiky. It drops almost to zero between peaks, so a threshold can be crossed by one random spike, and the maximum used for the threshold is a single spike.
- **Too long (5 s):** the envelope is very smooth but **smeared in time**. It starts rising up to 2.5 s *before* the real onset (the centred window already sees the arrival), the sharp P onset becomes a slow ramp, and the peaks are flattened. The arrival time is blurred and shifted.

0.5 s is a compromise: smooth enough to ignore single oscillations, short enough to keep the onset sharp.

## 5. Arrival times

$t_P$ = first time the filtered Z envelope exceeds 5 % of its maximum; $t_S$ = first time after $t_P + 2$ s that the horizontal envelope exceeds 10 % of its maximum:

| | time (s) |
| --- | ---: |
| $t_P$ | **108.42** |
| $t_S$ | **144.08** |
| maximum of the horizontal envelope (`find_peaks`) | 152.03 (other peaks at 146.73 and 158.06) |

![Arrivals marked](PW5/figures/step5_arrivals_zoom.png)

The maximum of the horizontal envelope comes **about 8 s after $t_S$**. An arrival time is the moment the wave *arrives*, i.e. when the shaking starts. The time of the largest shaking depends on how the energy builds up in the wave train (several phases, reflections and scattering pile up after the first arrival), not on the travel time. Using the maximum would make $t_S - t_P$ too long (43.6 s instead of 35.7 s), and the distance would come out **374 km instead of 306 km**, i.e. 22 % too far.

## 6. How far away was the earthquake?

$$R = \frac{t_S - t_P}{\frac{1}{v_S} - \frac{1}{v_P}} = \frac{35.66\ \text{s}}{0.11649\ \text{s/km}} = \mathbf{306.1\ km}$$

- **Uncertainty:** 1 s in $t_S$ changes R by $1/0.11649 = $ **8.6 km**, so R lies between about 297 and 315 km (±3 %).
- **Origin time:** $t_0 = t_P - R/v_P = 108.42 - 306.1/6.2 = $ **59.04 s** after the start of the record. The earthquake happened at about 59 s, while the station was still quiet. The P-wave needed ~49 s and the S-wave ~85 s to reach it.

## 7. The spectrogram

![Spectrogram](PW5/figures/step7_spectrogram.png)

The spectrogram (raw Z, `nperseg = 256`, shown up to 10 Hz) shows each part of the record:
- **Before P:** only weak energy, in the lowest row (microseism).
- **P-wave (≈ 108 s):** sudden broadband energy up to 10 Hz. Mean frequency in the first 8 s ≈ **2.9 Hz**, the **highest** of the three.
- **S-wave (≈ 144 s):** the strongest energy, but shifted to lower frequencies (mean ≈ 1.4 Hz).
- **Surface waves (≈ 150–220 s):** energy concentrated in the lowest rows (< 1 Hz), lasting long after the S-wave. These are the slow, long-period waves found in step 3, so they arrive with the **lowest** frequencies.

With 256 samples (2.56 s) per piece, the frequency rows are 0.39 Hz apart, so the surface waves at ~0.16 Hz fall into the lowest row and cannot be resolved more finely. That is the trade-off between time and frequency resolution. **What the spectrogram adds:** the single spectrum of step 2 sums the whole record, so it shows *which* frequencies are present but not *when*. The microseism before the event, the P-wave, the S-wave and the surface waves all end up in one curve. The spectrogram separates them in time, so we can see the frequency content change as each wave type arrives.

## 8. The magnitude

PGV = maximum of $\sqrt{N^2 + E^2}$ on the raw record = **1.5105 cm/s** (at t = 152.2 s), so

$$M = \frac{\log_{10} 1.5105 + \log_{10} 306.1 + 1.0}{0.55} = \mathbf{6.66}$$

- **Why $\log_{10} R$:** ground motion decreases as the waves spread out with distance. The formula assumes PGV ∝ 1/R, and adding $\log_{10} R$ corrects for it, so the same earthquake gets the same M at every station. If it were ignored, the same earthquake recorded **twice as far away** would have half the PGV and would get a magnitude lower by $\log_{10}2 / 0.55 = $ **0.55**, as if it were a smaller earthquake.
- **One magnitude unit larger** at the same distance: $\log_{10}$ PGV must increase by 0.55, so PGV is multiplied by $10^{0.55} = 3.55$, giving **5.36 cm/s**. With this regional calibration (factor 0.55), one magnitude unit means ~3.5 times larger *velocity*, not exactly 10 times.

## 9. The whole system

`analyse(csv_file)` performs steps 3–8 with fixed settings (0.5–10 Hz, 0.5 s window, 5 % / 10 % levels) and is run unchanged on both records. `results/events.csv`:

| record | $t_P$ (s) | $t_S$ (s) | $t_S - t_P$ (s) | R (km) | origin time (s) | PGV (cm/s) | M |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seismogram_A | 108.42 | 144.08 | 35.66 | 306.1 | 59.04 | 1.5105 | **6.66** |
| seismogram_B | 84.25 | 102.43 | 18.18 | **156.1** | 59.08 | 0.5711 | 5.36 |

`report.py` writes a summary of each earthquake to `results/report.txt`.
- **Earthquake B was closer** (156 km, about half the distance of A).
- **Earthquake A was stronger** (M 6.7 against 5.4): although it was twice as far away, its PGV was 2.6 times larger.

I checked the automatic picks for B on a plot, and they sit at the start of the P and S shaking, just as for A. Both origin times are ≈ 59 s, so both records start about one minute before their earthquake.

## 10. Snakemake

| rule | needs | produces |
| --- | --- | --- |
| `all` | `results/events.csv`, `results/report.txt` | — |
| `analyse` | `data/seismogram_A.csv`, `data/seismogram_B.csv`, `analyse.py` | `results/events.csv` |
| `report` | `results/events.csv`, `report.py` | `results/report.txt` |

- **(a)** After `rm -rf results`, `snakemake --cores 1` runs `analyse`, then `report`, then `all` (3 of 3 steps). Snakemake recreates `results/` by itself.
- **(b)** Running it again prints *"Nothing to be done (all requested files are present and up to date)."* Both outputs exist and are newer than all of their inputs.
- **(c)** After changing only the wording of the summary in `report.py` (the title "Earthquake report" became "Earthquake summary"), **only `report` reruns** (reason: *Updated input files: report.py*), followed by `all`. `analyse` does not rerun, because none of its inputs changed.
- **(d)** After changing the cut-off b from 10 to 12 Hz in `analyse.py`, **`analyse` reruns and then `report` reruns as well**, because its input `events.csv` was rebuilt. The picks moved by only ±0.02 s and R by ±0.2 km, so the result is robust to the choice of b. This is what we want from a pipeline. A change in the analysis must propagate to everything downstream, so the report can never describe old numbers. A change that only affects the text does not redo the expensive analysis. Snakemake decides this from the file dependencies alone. (I then set b back to 10 Hz and reran, so the committed results use 0.5–10 Hz.)

The one command that reproduces the earthquake table and report:

```bash
cd PW5 && snakemake --cores 1
```

## PW5 data source

`seismogram_A.csv` and `seismogram_B.csv` are the three-component records supplied on Moodle for the practical.
