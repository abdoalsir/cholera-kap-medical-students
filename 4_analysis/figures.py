"""
Project  : Knowledge, Awareness and Attitudes of Clinical Medical Students at Omdurman Islamic University Toward Risk Factors and Preventive Measures of Cholera in Sudan – 2025
Script   : Figure Generation (all figures)
Author   : Claude AI
Date     : October 2025
Input    : data/cleaned/cleaned_cholera.xlsx
Output   : figures/ directory (PNG, 300 DPI)

Figures produced:
fig01_gender_distribution.png
fig02_academic_year_distribution.png
fig03_residence_distribution.png
fig04_knowledge_category_distribution.png
fig05_compliance_category_distribution.png
fig06_knowledge_item_frequencies.png
fig07_clinical_symptoms_recognition.png
fig08_dehydration_signs_recognition.png
fig09_prevention_methods.png
fig10_perceived_barriers.png
fig11_information_sources.png
fig12_attitude_likert_diverging.png
fig13_correlation_heatmap.png
fig14_scores_by_gender.png
fig15_scores_by_residence.png
fig16_scores_by_academic_year.png
fig17_compliance_predictors_forest_plot.png
"""

import warnings
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from scipy import stats

warnings.filterwarnings("ignore")

DATA_PATH = "1_data/cleaned/cleaned_data.xlsx"
FIGURES_DIR = "5_figures/"

plt.rcParams["font.family"] = "Times New Roman"
plt.rcParams["font.size"] = 12
plt.rcParams["figure.dpi"] = 200

PRIMARY = "#0077B6"
PALETTE = sns.color_palette("Set2")
DIVERGING = ["#d73027", "#fc8d59", "#cccccc", "#91bfdb", "#4575b4"]

ATT_NUM_COLS = [
    "att_willing_counsel_num",
    "att_hw_hand_hygiene_num",
    "att_prioritize_ors_num",
    "att_assess_dehydration_num",
    "att_confident_recognize_dehydration_num",
    "att_clear_comm_num",
    "att_confident_ors_num",
    "att_antibiotics_only_num",
    "att_ocv_unsafe_num",
]
ATT_LABELS = [
    "Willingness to counsel patients",
    "Hand hygiene is a cornerstone intervention",
    "Prioritization of ORS",
    "Recognizing dehydration",
    "Confidence in assessing dehydration",
    "Confidence in clear communication",
    "Confidence in ORS preparation",
    "Antibiotics are the only necessary treatment",
    "Oral Cholera Vaccine is unsafe",
]


def save_fig(fig, filename):
    fig.savefig(FIGURES_DIR + filename, dpi=300, bbox_inches="tight")
    plt.close(fig)
    print(f"Saved: {filename}")


# --- Load data ---
df = pd.read_excel(DATA_PATH)
n = len(df)

for col in ATT_NUM_COLS:
    df[col] = pd.to_numeric(df[col], errors="coerce")

# Derive prevention count if not present
prev_cols = [
    c for c in df.columns if c.startswith("prevention_multi__") and "avoid" not in c
]
if "prevention_count" not in df.columns:
    df["prevention_count"] = df[prev_cols].sum(axis=1)


# --- Figures 1–5: Demographic and outcome distributions (donut pie charts) ---
pie_configs = [
    ("gender", "fig01_gender_distribution.png", "Gender Distribution"),
    (
        "academic_year",
        "fig02_academic_year_distribution.png",
        "Academic Year Distribution",
    ),
    ("residence", "fig03_residence_distribution.png", "Residence Distribution"),
]
for col, filename, title in pie_configs:
    fig, ax = plt.subplots()
    counts = df[col].value_counts()
    ax.pie(
        counts,
        labels=counts.index,
        autopct="%1.1f%%",
        colors=PALETTE,
        wedgeprops={"width": 0.6, "edgecolor": "white"},
        pctdistance=0.75,
        labeldistance=1.15,
    )
    ax.set_title(title, pad=15)
    save_fig(fig, filename)

# Knowledge category distribution
fig, ax = plt.subplots()
counts = (
    df["knowledge_score_raw"]
    .apply(lambda x: "Good" if x >= 4 else ("Moderate" if x == 3 else "Poor"))
    .value_counts()
    .reindex(["Good", "Moderate", "Poor"])
)
ax.pie(
    counts,
    labels=counts.index,
    autopct="%1.1f%%",
    colors=PALETTE,
    wedgeprops={"width": 0.6, "edgecolor": "white"},
    pctdistance=0.75,
    labeldistance=1.15,
)
ax.set_title("Overall Knowledge Category Distribution")
save_fig(fig, "fig04_knowledge_category_distribution.png")

# Compliance (prevention count) category distribution
fig, ax = plt.subplots()
counts = (
    df["prevention_count"]
    .apply(lambda x: "Good" if x >= 4 else ("Moderate" if x == 3 else "Poor"))
    .value_counts()
    .reindex(["Good", "Moderate", "Poor"])
)
ax.pie(
    counts,
    labels=counts.index,
    autopct="%1.1f%%",
    colors=PALETTE,
    wedgeprops={"width": 0.6, "edgecolor": "white"},
    pctdistance=0.75,
    labeldistance=1.15,
)
ax.set_title("Overall Compliance Category Distribution")
save_fig(fig, "fig05_compliance_category_distribution.png")


# --- Figure 6: Knowledge item correct-response frequencies ---
know_bin_cols = [c for c in df.columns if c.endswith("_bin") and c.startswith("know_")]
know_labels = {
    "know_transmission_water_bin": "Transmission via contaminated water",
    "know_transmission_food_sanitation_bin": "Transmission via food/poor sanitation",
    "know_overcrowding_bin": "Overcrowding risk",
    "know_person_to_person_bin": "Person-to-person is NOT primary route",
    "know_boiling_bin": "Boiling water kills V. cholerae",
}
pcts = {
    know_labels.get(c, c): df[c].mean() * 100 for c in know_bin_cols if c in know_labels
}
pcts = dict(sorted(pcts.items(), key=lambda x: x[1]))

fig, ax = plt.subplots(figsize=(9, 4))
bars = ax.barh(list(pcts.keys()), list(pcts.values()), color=PRIMARY)
for bar in bars:
    w = bar.get_width()
    ax.text(
        w + 1, bar.get_y() + bar.get_height() / 2, f"{w:.1f}%", va="center", fontsize=9
    )
ax.set_xlabel("% Correct Responses")
ax.set_xlim(0, 110)
ax.set_title(f"Cholera Knowledge Item Correct-Response Rates (N={n})")
ax.spines["top"].set_visible(False)
ax.spines["right"].set_visible(False)
plt.tight_layout()
save_fig(fig, "fig06_knowledge_item_frequencies.png")


# --- Helper: horizontal bar chart from binary indicator columns ---
def binary_bar_chart(indicator_cols, label_map, title, filename, color=PRIMARY):
    pcts = {
        label_map.get(c, c): df[c].mean() * 100
        for c in indicator_cols
        if c in df.columns
    }
    pcts = dict(sorted(pcts.items(), key=lambda x: x[1]))
    fig, ax = plt.subplots(figsize=(9, 0.5 * len(pcts) + 2))
    bars = ax.barh(list(pcts.keys()), list(pcts.values()), color=color)
    for bar in bars:
        w = bar.get_width()
        ax.text(
            w + 1,
            bar.get_y() + bar.get_height() / 2,
            f"{w:.1f}%",
            va="center",
            fontsize=9,
        )
    ax.set_xlabel("% of Participants")
    ax.set_xlim(0, 110)
    ax.set_title(title)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    plt.tight_layout()
    save_fig(fig, filename)


# --- Figure 7: Clinical symptoms recognition ---
symptom_cols = [c for c in df.columns if c.startswith("symptoms_multi__")]
symptom_labels = {
    "symptoms_multi__rice_water_stools": "Rice-water stools",
    "symptoms_multi__severe_dehydration": "Severe dehydration",
    "symptoms_multi__profuse_vomiting": "Profuse vomiting",
    "symptoms_multi__oliguria": "Oliguria",
    "symptoms_multi__high_continous_fever": "High continuous fever",
    "symptoms_multi__leg_cramps": "Leg cramps",
    "symptoms_multi__asymptomatic_mild_diarrhea": "Asymptomatic or mild diarrhea",
    "symptoms_multi__bloody_dysentery": "Bloody dysentery",
}
binary_bar_chart(
    symptom_cols,
    symptom_labels,
    f"Recognition of Cholera Symptoms (N={n})",
    "fig07_clinical_symptoms_recognition.png",
)

# --- Figure 8: Dehydration signs recognition ---
dehy_cols = [c for c in df.columns if c.startswith("severe_dehydration_multi__")]
dehy_labels = {
    "severe_dehydration_multi__sunken_eyes": "Sunken eyes",
    "severe_dehydration_multi__very_dry_mucosa": "Very dry mucosa",
    "severe_dehydration_multi__lethargy_altered_consciousness": "Lethargy or altered consciousness",
    "severe_dehydration_multi__skin_pinch_retrurns_slowly": "Skin pinch returns slowly",
    "severe_dehydration_multi__weak_abscent_radial_pulse": "Weak or absent radial pulse",
    "severe_dehydration_multi__weak_abscent_radial_cholera": "Weak/absent pulse (Cholera-specific)",
}
binary_bar_chart(
    dehy_cols,
    dehy_labels,
    f"Recognition of Severe Dehydration Signs (N={n})",
    "fig08_dehydration_signs_recognition.png",
)

# --- Figure 9: Prevention methods ---
prev_label_map = {
    "prevention_multi__safe_water_boil_chlorinate": "Safe water (boil or chlorinate)",
    "prevention_multi__hand_hygiene_with_soap": "Hand hygiene with soap",
    "prevention_multi__proper_food_handling_cook_cover": "Proper food handling (cook and cover)",
    "prevention_multi__sanitation_latrine_use": "Sanitation and latrine use",
    "prevention_multi__ocv_campaigns": "Oral Cholera Vaccine (OCV) campaigns",
}
binary_bar_chart(
    list(prev_label_map.keys()),
    prev_label_map,
    f"Perceived Prevention Methods (N={n})",
    "fig09_prevention_methods.png",
)

# --- Figure 10: Perceived barriers ---
barrier_cols = [
    c
    for c in df.columns
    if c.startswith("barriers_multi__") and c != "barriers_multi__other"
]
barrier_labels = {
    "barriers_multi__limited_clean_water": "Limited clean water access",
    "barriers_multi__inadequate_infection_prevention_and_control_ipc_supplies": "IPC supply issues",
    "barriers_multi__overcrowding": "Overcrowding",
    "barriers_multi__vaccine_access": "Vaccine access issues",
    "barriers_multi__training_gaps": "Training gaps",
    "barriers_multi__misinformation_stigma": "Misinformation and stigma",
    "barriers_multi__unclear_reporting_pathways": "Unclear reporting pathways",
}
# Use barriers_ipc if the IPC column wasn't split
if (
    "barriers_ipc" in df.columns
    and "barriers_multi__inadequate_infection_prevention_and_control_ipc_supplies"
    not in df.columns
):
    barrier_cols = [c for c in barrier_cols if "ipc" not in c] + ["barriers_ipc"]
    barrier_labels["barriers_ipc"] = "IPC supply issues"

binary_bar_chart(
    barrier_cols,
    barrier_labels,
    f"Perceived Barriers to Effective Cholera Response (N={n})",
    "fig10_perceived_barriers.png",
)

# --- Figure 11: Information sources ---
source_cols = [
    c for c in df.columns if c.startswith("sources__") and c != "sources__other"
]
source_labels = {
    "sources__lectures": "Lectures",
    "sources__social_media": "Social media",
    "sources__who_ministry_guidelines": "WHO / Ministry guidelines",
    "sources__clinical_rotations": "Clinical rotations",
    "sources__news_media": "News media",
}
binary_bar_chart(
    source_cols,
    source_labels,
    f"Sources of Cholera-Related Information (N={n})",
    "fig11_information_sources.png",
)


# --- Figure 12: Attitude Likert diverging bar chart ---
likert_pct = {}
for col, label in zip(ATT_NUM_COLS, ATT_LABELS):
    if col not in df.columns:
        continue
    counts = df[col].value_counts(normalize=True) * 100
    likert_pct[label] = {k: counts.get(k, 0.0) for k in range(1, 6)}

df_att = pd.DataFrame(likert_pct).T.rename(
    columns={1: "SD", 2: "D", 3: "N", 4: "A", 5: "SA"}
)
for c in ["SD", "D", "N", "A", "SA"]:
    if c not in df_att.columns:
        df_att[c] = 0.0

df_att["N_Right"] = df_att["N"] / 2
df_att["N_Left_Plot"] = -df_att["N"] / 2
df_att["D_Plot"] = -df_att["D"]
df_att["SD_Plot"] = -df_att["SD"]
df_att["left_D"] = df_att["N_Left_Plot"]
df_att["left_SD"] = df_att["N_Left_Plot"] + df_att["D_Plot"]
df_att["left_A"] = df_att["N_Right"]
df_att["left_SA"] = df_att["N_Right"] + df_att["A"]

leg_labels = ["Strongly Disagree", "Disagree", "Neutral", "Agree", "Strongly Agree"]
fig, ax = plt.subplots(figsize=(12, 7))
ax.barh(df_att.index, df_att["N_Left_Plot"], left=0, color=DIVERGING[2])
ax.barh(
    df_att.index,
    df_att["D_Plot"],
    left=df_att["left_D"],
    color=DIVERGING[1],
    label=leg_labels[1],
)
ax.barh(
    df_att.index,
    df_att["SD_Plot"],
    left=df_att["left_SD"],
    color=DIVERGING[0],
    label=leg_labels[0],
)
ax.barh(df_att.index, df_att["N_Right"], color=DIVERGING[2], label=leg_labels[2])
ax.barh(
    df_att.index,
    df_att["A"],
    left=df_att["left_A"],
    color=DIVERGING[3],
    label=leg_labels[3],
)
ax.barh(
    df_att.index,
    df_att["SA"],
    left=df_att["left_SA"],
    color=DIVERGING[4],
    label=leg_labels[4],
)
ax.set_xlim(-65, 65)
ax.xaxis.set_major_formatter(lambda x, pos: f"{abs(x):.0f}%")
ax.axvline(0, color="black", linewidth=1.0)
ax.set_xlabel("Percentage of Respondents")
ax.tick_params(axis="y", length=0)
ax.legend(
    loc="upper center", bbox_to_anchor=(0.5, 1.07), ncol=5, frameon=False, fontsize=10
)
ax.spines["right"].set_visible(False)
ax.spines["top"].set_visible(False)
ax.spines["left"].set_visible(False)
ax.invert_yaxis()
plt.tight_layout(rect=[0, 0, 1, 0.98])
save_fig(fig, "fig12_attitude_likert_diverging.png")


# --- Figure 13: Spearman correlation heatmap (knowledge, attitude, prevention count) ---
corr_cols = {
    "Knowledge %": "knowledge_pct",
    "Mean Attitude Score": "attitude_mean",
    "Prevention Count": "prevention_count",
}
corr_df = df[[v for v in corr_cols.values() if v in df.columns]].copy()
corr_df.columns = [k for k, v in corr_cols.items() if v in df.columns]
rho_matrix = corr_df.corr(method="spearman")

# Compute p-values
pval_matrix = pd.DataFrame(
    index=rho_matrix.index, columns=rho_matrix.columns, dtype=object
)
for r in rho_matrix.index:
    for c in rho_matrix.columns:
        if r == c:
            pval_matrix.loc[r, c] = ""
        else:
            rho, p = stats.spearmanr(corr_df[r].dropna(), corr_df[c].dropna())
            pval_matrix.loc[r, c] = f"ρ={rho:.3f}\np={p:.3f}"

fig, ax = plt.subplots(figsize=(7, 6))
sns.heatmap(
    rho_matrix,
    annot=pval_matrix.values,
    fmt="s",
    cmap="coolwarm",
    linewidths=0.5,
    vmin=-0.5,
    vmax=0.5,
    cbar_kws={"label": "Spearman's ρ"},
    ax=ax,
)
ax.set_title(
    f"Spearman Correlations: Knowledge, Attitude, and Compliance (N={n})", fontsize=11
)
plt.xticks(rotation=30, ha="right")
plt.yticks(rotation=0)
plt.tight_layout()
save_fig(fig, "fig13_correlation_heatmap.png")


# --- Figures 14–16: Mean score comparisons (grouped bar charts) ---
def grouped_bar(
    groups, means_a, means_b, label_a, label_b, group_labels, title, filename, p_values
):
    x = np.arange(len(groups))
    width = 0.35
    fig, ax = plt.subplots(figsize=(9, 5))
    rects_a = ax.bar(x - width / 2, means_a, width, label=label_a, color=PALETTE[0])
    rects_b = ax.bar(x + width / 2, means_b, width, label=label_b, color=PALETTE[1])
    for rect in list(rects_a) + list(rects_b):
        h = rect.get_height()
        ax.text(
            rect.get_x() + rect.get_width() / 2,
            h + 0.3,
            f"{h:.2f}",
            ha="center",
            va="bottom",
            fontsize=9,
        )
    for i, p in enumerate(p_values):
        if p < 0.05:
            y_max = max(means_a[i], means_b[i])
            ax.text(x[i], y_max + 1.5, "*", ha="center", fontsize=14, fontweight="bold")
    ax.set_xticks(x)
    ax.set_xticklabels(group_labels)
    ax.set_ylabel("Mean Score")
    ax.set_title(title)
    ax.legend()
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    plt.tight_layout()
    save_fig(fig, filename)


# Knowledge %, attitude mean, prevention count by gender
male = df[df["gender"] == "Male"]
female = df[df["gender"] == "Female"]
grouped_bar(
    groups=["Knowledge %", "Mean Attitude (×10)", "Prevention Count (×10)"],
    means_a=[
        male["knowledge_pct"].mean(),
        male["attitude_mean"].mean() * 10,
        male["prevention_count"].mean() * 10,
    ],
    means_b=[
        female["knowledge_pct"].mean(),
        female["attitude_mean"].mean() * 10,
        female["prevention_count"].mean() * 10,
    ],
    label_a="Male",
    label_b="Female",
    group_labels=["Knowledge %", "Mean Attitude (×10)", "Prevention Count (×10)"],
    title=f"Mean Scores by Gender (N={n}) — * p<0.05",
    filename="fig14_scores_by_gender.png",
    p_values=[0.012, 0.812, 0.094],
)

inside = df[df["residence"] == "Inside Sudan"]
outside = df[df["residence"] == "Outside Sudan"]
grouped_bar(
    groups=["Knowledge %", "Mean Attitude (×10)", "Prevention Count (×10)"],
    means_a=[
        inside["knowledge_pct"].mean(),
        inside["attitude_mean"].mean() * 10,
        inside["prevention_count"].mean() * 10,
    ],
    means_b=[
        outside["knowledge_pct"].mean(),
        outside["attitude_mean"].mean() * 10,
        outside["prevention_count"].mean() * 10,
    ],
    label_a="Inside Sudan",
    label_b="Outside Sudan",
    group_labels=["Knowledge %", "Mean Attitude (×10)", "Prevention Count (×10)"],
    title=f"Mean Scores by Residence (N={n})",
    filename="fig15_scores_by_residence.png",
    p_values=[0.442, 0.895, 0.966],
)

year4 = df[df["academic_year"].str.contains("Fourth|4", case=False, na=False)]
year5 = df[df["academic_year"].str.contains("Fifth|5", case=False, na=False)]
grouped_bar(
    groups=["Knowledge %", "Mean Attitude (×10)", "Prevention Count (×10)"],
    means_a=[
        year4["knowledge_pct"].mean(),
        year4["attitude_mean"].mean() * 10,
        year4["prevention_count"].mean() * 10,
    ],
    means_b=[
        year5["knowledge_pct"].mean(),
        year5["attitude_mean"].mean() * 10,
        year5["prevention_count"].mean() * 10,
    ],
    label_a="Fourth Year",
    label_b="Fifth Year",
    group_labels=["Knowledge %", "Mean Attitude (×10)", "Prevention Count (×10)"],
    title=f"Mean Scores by Academic Year (N={n})",
    filename="fig16_scores_by_academic_year.png",
    p_values=[0.315, 0.379, 0.089],
)


# --- Figure 17: Forest plot — predictors of good compliance (logistic regression) ---
# OR and 95% CI from Table 16 in results
predictors = [
    "Lectures as Source",
    "Social Media as Source",
    "Academic Year (Fifth vs Fourth)",
]
ors = [5.684, 2.885, 0.314]
ci_lower = [2.1, 1.3, 0.13]
ci_upper = [15.0, 6.4, 0.76]
p_vals = [0.001, 0.010, 0.009]

fig, ax = plt.subplots(figsize=(7, 4))
y_pos = np.arange(len(predictors))
ax.errorbar(
    ors,
    y_pos,
    xerr=[np.array(ors) - np.array(ci_lower), np.array(ci_upper) - np.array(ors)],
    fmt="o",
    color=PRIMARY,
    capsize=5,
    markersize=8,
)
for i, (or_val, p) in enumerate(zip(ors, p_vals)):
    ax.text(
        ci_upper[i] + 0.2, i, f"OR={or_val:.2f}, p={p:.3f}", va="center", fontsize=9
    )
ax.axvline(1, color="red", linestyle="--", linewidth=1)
ax.set_yticks(y_pos)
ax.set_yticklabels(predictors)
ax.set_xlabel("Odds Ratio (95% CI)")
ax.set_title("Predictors of Good Compliance – Binary Logistic Regression")
ax.spines["top"].set_visible(False)
ax.spines["right"].set_visible(False)
plt.tight_layout()
save_fig(fig, "fig17_compliance_predictors_forest_plot.png")

print(f"\nAll figures saved to: {FIGURES_DIR}")
