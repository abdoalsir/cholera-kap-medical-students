# Knowledge, Awareness and Attitudes of Clinical Medical Students Toward Cholera

## Omdurman Islamic University, Sudan – 2025

**Study type:** Cross-sectional analytic descriptive study

**Degree level:** MBBS

**Institution:** Faculty of Medicine, Omdurman Islamic University

**Sample size:** N = 282 (4th and 5th year medical students)

**Data analyst:** Abdulrahman Sirelkhatim

---

## Background

Sudan has faced repeated cholera outbreaks driven by fragile sanitation,
conflict-related displacement, and a deteriorating health infrastructure.
The 2023–2025 armed conflict precipitated a severe outbreak, with over 50,000
confirmed cases and 1,350 deaths across 11 states by January 2025. In this
context, medical students — as the next generation of frontline healthcare
providers — are expected to play a critical role in detection, management,
and community prevention.

This study assessed how prepared 4th and 5th year medical students at Omdurman
Islamic University actually are, examining not just what they know, but their
attitudes toward prevention and their self-reported compliance with preventive
behaviors.

## Objectives

- Assess knowledge of cholera transmission routes, clinical presentation, and
prevention strategies
- Evaluate attitudes toward case management, oral rehydration, and vaccine
safety
- Measure self-reported compliance with preventive behaviors
- Identify demographic and institutional predictors of good compliance

## Study Design & Methods

| Component | Detail |
|-----------|--------|
| Design | Cross-sectional analytic descriptive |
| Setting | Omdurman Islamic University, Faculty of Medicine |
| Population | Clinical students (4th–5th year), academic year 2025 |
| Sample size calculation | Epi Info™ (population = 663, 95% CI, 5% margin, 10% non-response) → n = 267 |
| Final enrolled | N = 282 |
| Data collection | Self-administered electronic questionnaire (Google Forms) |

**Technical suite:**

| Tool | Purpose |
|------|---------|
| Python (pandas, re, unicodedata) | Data cleaning, column recoding, binary indicator generation |
| IBM SPSS Statistics v26 | Full statistical analysis |
| Python (matplotlib, seaborn, scipy) | Figure generation |
| Jupyter Notebook | Exploratory data analysis |

**Statistical methods:**

- **Reliability:** Cronbach's Alpha for Knowledge, Attitude, and Prevention
scales
- **Descriptive:** Frequencies, percentages, means, SDs for all items and
composite scores
- **Bivariate:** Independent samples t-tests (gender, residence, academic year),
Spearman's rank correlation, Chi-square tests
- **Multivariate:** Binary logistic regression (predictors of good compliance),
ordinal logistic regression (compliance levels), linear regression (prevention
count and attitude score predictors), nonparametric correlations (attitude vs.
perceived barriers)

## Dataset

| File | Description |
|------|-------------|
| `1_data/raw/raw_data.xlsx` | Raw survey responses (bilingual Arabic/English, unprocessed) |
| `1_data/cleaned/cleaned_cholera.xlsx` | Cleaned dataset with binary indicators, numeric Likert codes, and composite scores |

The cleaned file contains 75 columns including binary indicators for all
multi-select items (symptoms, dehydration signs, prevention methods, barriers,
information sources), numeric attitude codes, knowledge binary items, and
composite scores.

> **Note:** No individual identifiers are present in either file.

## Repository Structure

```text
cholera-knowledge-attitudes/
│
├── README.md
├── .gitignore
├── .ls-lint.yml
├── .markdownlint.yml
├── .markdownlintignore
│
├── 1_data/
│   ├── raw/        ← excluded from version control (privacy)
│   └── cleaned/
│       └── cleaned_data.xlsx
│
├── 2_cleaning/
│   └── cleaning.py
│
├── notebooks/
│   └── exploratory_analysis.ipynb
│
├── 4_analysis/
│   └── Analysis.sps
│
├── 5_figures/
│   └── (17 figures)
│
└── docs/
    └── results_chapter.docx
```

## Key Results

### Scale Reliability

| Scale | Items | Cronbach's α | Interpretation |
|-------|-------|-------------|----------------|
| Knowledge | 5 binary | 0.242 | Low — likely ceiling effect (most scored 4–5/5) |
| Attitude | 9 Likert | 0.494 | Moderate — item heterogeneity |
| Prevention Practices | 5 binary | 0.634 | Acceptable for a short behavioral index |

### Descriptive Outcomes

- **80.9%** of students had good overall knowledge (score ≥ 4/5)
- **69.1%** demonstrated good compliance with preventive behaviors
- Mean knowledge: **4.02 / 5** (80.4%); Mean attitude: **3.62 / 5**; Mean
prevention count: **3.81 / 5**

### Knowledge Gaps

Knowledge of primary transmission routes was near-universal (contaminated water:
97.2%; food/sanitation: 96.1%), but two notable gaps emerged:

- Only **70.9%** correctly identified that person-to-person contact is NOT a
primary transmission route
- Only **49.3%** correctly identified boiling water as a V. cholerae kill method
— the weakest item in the scale

### Attitudes

Students showed strong professional intentions overall, but practical confidence
was lower:

- 83.4% willing to counsel patients on WASH
- 86.5% agreed hand hygiene is a cornerstone intervention
- Only **48.5%** were confident in preparing and administering ORS correctly
- **23.0%** believed the oral cholera vaccine is unsafe; **34.0%** remained
neutral — a significant vaccine hesitancy signal

### Bivariate Analysis

**Gender:** Males had significantly higher knowledge scores than females
(82.59% vs 78.32%, p = 0.012). No significant differences in attitude or
prevention count, though females trended slightly higher in compliance
(p = 0.094).

**Residence:** No significant differences between students inside vs. outside
Sudan across all three outcomes, suggesting consistent information access
regardless of geographic location.

**Academic year:** No significant difference in knowledge or attitudes.
However, 5th-year students had significantly lower compliance rates than
4th-year students (poor compliance: 12.6% vs 4.3%, χ² p = 0.027) — a
"compliance fatigue" pattern.

### Correlation

| Pair | Spearman's ρ | p-value |
|------|-------------|---------|
| Knowledge % ↔ Prevention Count | 0.124 | **0.037** |
| Knowledge % ↔ Attitude | 0.035 | 0.562 |
| Attitude ↔ Prevention Count | 0.064 | 0.285 |

Only the knowledge–compliance link was significant, and it was weak (ρ = 0.124).
Higher knowledge modestly increases the number of preventive behaviors
performed, but knowing more does not translate into reaching the
"good compliance" threshold.

### Multivariate Analysis

**Binary Logistic Regression — Predictors of Good Compliance**
(Nagelkerke R² = 0.241):

| Predictor | OR | p-value | Interpretation |
|-----------|-----|---------|----------------|
| Lectures as information source | 5.68 | 0.001 | Strongest predictor; formal teaching multiplies compliance odds ~6× |
| Social media as source | 2.89 | 0.010 | Active digital information-seeking nearly triples odds |
| Fifth year (vs. Fourth year) | 0.31 | 0.009 | Senior students significantly less likely to achieve good compliance |

**Attitude and Perceived Barriers:** A weak but significant negative correlation
between attitude score and perceived training gaps (ρ = −0.117, p = 0.049):
students with more positive attitudes are less likely to frame their formal
training as a barrier.

## Selected Figures

**Attitude Items – Likert Distribution**
![Attitude Likert](5_figures/fig12_attitude_likert_diverging.png)

**Predictors of Good Compliance – Forest Plot**
![Forest Plot](5_figures/fig17_compliance_predictors_forest_plot.png)

**Spearman Correlation Heatmap**
![Correlation Heatmap](5_figures/fig13_correlation_heatmap.png)

## Limitations

- **Cross-sectional design:** Cannot establish causality between predictors and
compliance.
- **Self-reported compliance:** Behavioral responses are subject to social
desirability bias.
- **Ceiling effects:** High knowledge scores reduced scale variance,
artificially lowering Cronbach's α and limiting discriminatory power.
- **Single institution:** Findings may not generalize beyond OIU's 4th and 5th
year cohort.
- **Exclusion of 1st–3rd year students:** Limits ability to track knowledge
development across the full program.

## Files

| Script | Purpose |
|--------|---------|
| `2_cleaning/cleaning.py` | Column renaming, multi-select expansion, Likert encoding, knowledge binary recoding (including person-to-person inversion), composite score computation |
| `3_notebooks/exploratory_analysis.ipynb` | EDA: data quality, distributions, item-level analysis, preliminary correlation patterns |
| `4_analysis/figures.py` | All 17 figures generated from cleaned data |
| `4_analysis/Analysis.sps` | Full SPSS syntax: reliability, descriptives, t-tests, chi-square, Spearman correlation, logistic/ordinal/linear regression |

---

**Data analyst:** *Abdulrahman Sirelkhatim | Analysis conducted October 2025*
