* Encoding: UTF-8.
* ----------------------------
* SPSS Syntax: cholera_analysis_matching_columns.sps
* ----------------------------
SET DECIMAL=POINT.

* --- 0. Load cleaned Excel dataset (adjust path if needed) ---.
GET DATA
  /TYPE=XLSX
  /FILE="C:\Users\Abdulrhman Alsir\Desktop\Data Analysis\Cholera_R\cleaned_cholera.xlsx"
  /SHEET=name "Sheet1"
  /READNAMES=on.
CACHE.
EXECUTE.

* 1. RECODE the string values into new numeric variable 'gender_c' (c=coded).
RECODE gender ('Male'=1) ('Female'=2) INTO gender_c.
EXECUTE.

* 2. APPLY VALUE LABELS and MISSING VALUES.
VALUE LABELS gender_c
    1 'Male'
    2 'Female'.
MISSING VALUES gender_c (''). 
EXECUTE.

* 3. UPDATE VARIABLE LABELS and MEASUREMENT LEVEL
VARIABLE LABELS gender_c "Gender (1=Male, 2=Female)".
VARIABLE LEVEL gender_c (NOMINAL).
* --- 1. Basic variable labels & levels (use exact names from your dataset) ---.
VARIABLE LABELS
  gender "Gender (male/female)"
  age "Age (years)"
  academic_year "Academic year"
  residence "Residence (inside/outside Sudan)"
  knowledge_score_raw "Raw knowledge score (count of correct items)"
  knowledge_pct "Knowledge percentage"
  attitude_mean "Mean attitude score (1-5)".
VARIABLE LEVEL gender (NOMINAL) academic_year (ORDINAL) age (SCALE).

* --- 2. Compute composite / derived variables using exact variable names ---.

* Knowledge composite (binary items exist in your sheet as *_bin).
COMPUTE knowledge_score = SUM(know_transmission_water_bin, know_transmission_food_sanitation_bin, know_person_to_person_bin, know_overcrowding_bin, know_boiling_bin).
EXECUTE.
COMPUTE knowledge_pct = (knowledge_score / 5) * 100.
EXECUTE.

* Attitude mean using *_num attitude variables present in your sheet.
COMPUTE attitude_mean = MEAN(att_antibiotics_only_num, att_ocv_unsafe_num, att_confident_recognize_dehydration_num, att_confident_ors_num, att_willing_counsel_num, 
att_hw_hand_hygiene_num, att_clear_comm_num, att_assess_dehydration_num, att_prioritize_ors_num).
EXECUTE.

* Prevention_count — use the exact prevention variable names from your sheet.
COMPUTE prevention_count = SUM(prevention_multi__safe_water_boil_chlorinate,
                               prevention_multi__hand_hygiene_with_soap,
                               prevention_multi__proper_food_handling_cook_cover,
                               prevention_multi__sanitation_latrine_use,
                               prevention_multi__ocv_campaigns).
EXECUTE.

* --- 3. Create categorical/composite outcomes for analyses ---.
* --- Recode residency and academic_year into numeric variables for analysis ---.

* Recode Residency (Inside Sudan = 1, Outside Sudan = 2).
RECODE residence ('Inside Sudan' = 1) ('Outside Sudan' = 2) INTO residence_code.
VARIABLE LABELS residence_code "Residence (1=Inside Sudan, 2=Outside Sudan)".
VALUE LABELS residence_code 1 "Inside Sudan" 2 "Outside Sudan".
VARIABLE LEVEL residence_code (NOMINAL).

* Recode Academic Year (Fourth year = 4, Fifth year = 5, adjust if needed).
RECODE academic_year ('Fourth year' = 4) ('Fifth year' = 5) INTO academic_year_code.
VARIABLE LABELS academic_year_code "Academic Year (4=Fourth, 5=Fifth)".
VALUE LABELS academic_year_code 4 "Fourth Year" 5 "Fifth Year".
VARIABLE LEVEL academic_year_code (ORDINAL).

EXECUTE.

* Knowledge category (Poor <50, Moderate 50-74.9, Good >=75).
RECODE knowledge_pct (Lowest thru 49.999=1) (50 thru 74.999=2) (75 thru Highest=3) INTO knowledge_cat.
VALUE LABELS knowledge_cat 1 'Poor' 2 'Moderate' 3 'Good'.

* Compliance binary (Low/High) from prevention_count (5 items max).
RECODE prevention_count (Lowest thru 2=0) (3 thru Highest=1) INTO good_compliance.
VALUE LABELS good_compliance 0 'Low' 1 'High'.
FORMATS good_compliance (F1.0).

* Compliance ordinal (Poor/Moderate/Good).
RECODE prevention_count (Lowest thru 1=1) (2 thru 3=2) (4 thru Highest=3) INTO compliance_cat.
VALUE LABELS compliance_cat 1 'Poor' 2 'Moderate' 3 'Good'.

* Knowledge binary for some regressions: Good vs Other.
RECODE knowledge_cat (1 2=0) (3=1) INTO knowledge_good_vs_other.
VALUE LABELS knowledge_good_vs_other 0 'Poor/Moderate' 1 'Good'.
FORMATS knowledge_good_vs_other (F1.0).

EXECUTE.

* --- 4. Reliability (Cronbach's alpha) using exact column names ---.
RELIABILITY
 /VARIABLES= know_transmission_water_bin know_transmission_food_sanitation_bin know_person_to_person_bin know_overcrowding_bin know_boiling_bin
 /SCALE('Knowledge') ALL
 /MODEL=ALPHA.

RELIABILITY
 /VARIABLES= att_antibiotics_only_num att_ocv_unsafe_num att_confident_recognize_dehydration_num att_confident_ors_num att_willing_counsel_num att_hw_hand_hygiene_num att_clear_comm_num att_assess_dehydration_num att_prioritize_ors_num
 /SCALE('Attitude') ALL
 /MODEL=ALPHA.

RELIABILITY
 /VARIABLES= prevention_multi__safe_water_boil_chlorinate prevention_multi__hand_hygiene_with_soap prevention_multi__proper_food_handling_cook_cover prevention_multi__sanitation_latrine_use prevention_multi__ocv_campaigns
 /SCALE('Prevention') ALL
 /MODEL=ALPHA.

* --- 5. Descriptive statistics (use exact names) ---.
FREQUENCIES VARIABLES= gender_c academic_year_code residence_code knowledge_cat compliance_cat
 /STATISTICS=MEAN STDDEV MIN MAX
 /FORMAT=DFREQ
 /ORDER=ANALYSIS.

DESCRIPTIVES VARIABLES= age knowledge_score knowledge_pct attitude_mean prevention_count
 /STATISTICS=MEAN STDDEV MIN MAX.

* Item-level knowledge frequencies (exact *_bin names).
FREQUENCIES VARIABLES= know_transmission_water_bin know_transmission_food_sanitation_bin know_person_to_person_bin know_overcrowding_bin know_boiling_bin
 /FORMAT=DFREQ.

* Multi-select frequencies (symptoms, severe dehydration, prevention, barriers, sources).
FREQUENCIES VARIABLES=
  symptoms_multi__asymptomatic_mild_diarrhea symptoms_multi__bloody_dysentery symptoms_multi__high_continous_fever symptoms_multi__leg_cramps 
  symptoms_multi__oliguria symptoms_multi__profuse_vomiting symptoms_multi__severe_dehydration symptoms_multi__rice_water_stools
 /FORMAT=DFREQ.

FREQUENCIES VARIABLES=
  severe_dehydration_multi__lethargy_altered_consciousness severe_dehydration_multi__skin_pinch_retrurns_slowly severe_dehydration_multi__sunken_eyes 
  severe_dehydration_multi__very_dry_mucosa severe_dehydration_multi__weak_abscent_radial_cholera severe_dehydration_multi__weak_abscent_radial_pulse
 /FORMAT=DFREQ.

FREQUENCIES VARIABLES=
  prevention_multi__safe_water_boil_chlorinate prevention_multi__hand_hygiene_with_soap prevention_multi__proper_food_handling_cook_cover prevention_multi__sanitation_latrine_use prevention_multi__ocv_campaigns
 /FORMAT=DFREQ.

FREQUENCIES VARIABLES=
  barriers_ipc barriers_multi__limited_clean_water barriers_multi__misinformation_stigma 
  barriers_multi__overcrowding barriers_multi__training_gaps barriers_multi__unclear_reporting_pathways barriers_multi__vaccine_access barriers_multi__other
 /FORMAT=DFREQ.

FREQUENCIES VARIABLES=
  sources__clinical_rotations sources__lectures sources__news_media sources__social_media sources__who_ministry_guidelines sources__other
 /FORMAT=DFREQ.

* Attitude item frequencies (string items; will show counts of original labels).
FREQUENCIES VARIABLES= att_antibiotics_only att_ocv_unsafe att_confident_recognize_dehydration att_confident_ors att_willing_counsel att_hw_hand_hygiene 
 att_clear_comm att_assess_dehydration att_prioritize_ors
 /FORMAT=DFREQ.

* --- 6. Correlations (Spearman) ---.
NONPAR CORR
  /VARIABLES=knowledge_pct attitude_mean prevention_count
  /PRINT=SPEARMAN SIG
  /MISSING=PAIRWISE.

* --- 7. Bivariate analyses ---.
T-TEST GROUPS=gender_c(1 2)
 /VARIABLES=knowledge_pct attitude_mean prevention_count
 /MISSING=ANALYSIS.

T-TEST GROUPS=residence_code(1 2) 
/VARIABLES=knowledge_pct attitude_mean prevention_count.

T-TEST GROUPS=academic_year_code(4 5) 
/VARIABLES=knowledge_pct attitude_mean prevention_count.

ONEWAY knowledge_pct attitude_mean prevention_count BY academic_year_code
 /STATISTICS DESCRIPTIVES
 /POSTHOC=TUKEY ALPHA(0.05).

CROSSTABS
 /TABLES=knowledge_cat BY academic_year
 /STATISTICS=CHISQ
 /CELLS=COUNT ROW COLUMN.

CROSSTABS
 /TABLES=know_person_to_person_bin BY academic_year
 /STATISTICS=CHISQ
 /CELLS=COUNT ROW COLUMN.

CROSSTABS
 /TABLES=know_boiling_bin BY academic_year
 /STATISTICS=CHISQ
 /CELLS=COUNT ROW COLUMN.

ONEWAY att_antibiotics_only_num att_prioritize_ors_num BY academic_year_code
 /STATISTICS DESCRIPTIVES
 /POSTHOC=TUKEY ALPHA(0.05).

CROSSTABS
 /TABLES=prevention_multi__ocv_campaigns BY academic_year
 /STATISTICS=CHISQ
 /CELLS=COUNT ROW COLUMN.

*Additional Crosstabs.
CROSSTABS
 /TABLES=knowledge_cat BY gender_c
 /STATISTICS=CHISQ
 /CELLS=COUNT ROW COLUMN.

CROSSTABS
 /TABLES=knowledge_cat BY residence_code
 /STATISTICS=CHISQ
 /CELLS=COUNT ROW COLUMN.

CROSSTABS
 /TABLES=knowledge_cat BY academic_year_code
 /STATISTICS=CHISQ
 /CELLS=COUNT ROW COLUMN.

CROSSTABS
 /TABLES=compliance_cat BY gender_c
 /STATISTICS=CHISQ
 /CELLS=COUNT ROW COLUMN.

CROSSTABS
 /TABLES=compliance_cat BY residence_code
 /STATISTICS=CHISQ
 /CELLS=COUNT ROW COLUMN.

CROSSTABS
 /TABLES=compliance_cat BY academic_year_code
 /STATISTICS=CHISQ
 /CELLS=COUNT ROW COLUMN.

CROSSTABS
 /TABLES=knowledge_cat BY compliance_cat
 /STATISTICS=CHISQ
 /CELLS=COUNT ROW COLUMN EXPECTED.

CROSSTABS
 /TABLES=att_confident_ors_num BY compliance_cat
 /STATISTICS=CHISQ
 /CELLS=COUNT ROW COLUMN.

CROSSTABS
 /TABLES=att_willing_counsel_num BY compliance_cat
 /STATISTICS=CHISQ
 /CELLS=COUNT ROW COLUMN.
CROSSTABS
 /TABLES=sources__lectures BY knowledge_cat
 /STATISTICS=CHISQ
 /CELLS=COUNT ROW COLUMN.

CROSSTABS
 /TABLES=sources__social_media BY knowledge_cat
 /STATISTICS=CHISQ
 /CELLS=COUNT ROW COLUMN.

CROSSTABS
 /TABLES=sources__lectures BY compliance_cat
 /STATISTICS=CHISQ
 /CELLS=COUNT ROW COLUMN.

CROSSTABS
 /TABLES=sources__social_media BY compliance_cat
 /STATISTICS=CHISQ
 /CELLS=COUNT ROW COLUMN.

CROSSTABS
 /TABLES=barriers_multi__limited_clean_water BY compliance_cat
 /STATISTICS=CHISQ
 /CELLS=COUNT ROW COLUMN.

CROSSTABS
 /TABLES=barriers_multi__training_gaps BY compliance_cat
 /STATISTICS=CHISQ
 /CELLS=COUNT ROW COLUMN.

CROSSTABS
 /TABLES=know_person_to_person_bin BY att_confident_recognize_dehydration_num
 /STATISTICS=CHISQ
 /CELLS=COUNT ROW COLUMN.

CROSSTABS
 /TABLES=know_boiling_bin BY att_confident_ors_num
 /STATISTICS=CHISQ
 /CELLS=COUNT ROW COLUMN.

* --- 8. Multivariate analyses ---.
LOGISTIC REGRESSION VARIABLES compliance_cat
 /METHOD=ENTER age gender_c academic_year_code residence_code sources__lectures sources__clinical_rotations sources__who_ministry_guidelines sources__social_media sources__news_media
 /CRITERIA=PIN(.05) POUT(.10) ITERATE(20)
 /PRINT=CI(95) SUMMARY.

PLUM compliance_cat BY age gender_c knowledge_pct attitude_mean academic_year residence_code
 /CRITERIA CIN(95) MXITER(100) MXSTEP(5) LCONVERGE(0)
 /LINK=LOGIT
 /PRINT=FIT PARAMETER SUMMARY.

REGRESSION /DEPENDENT prevention_count /METHOD=ENTER knowledge_pct attitude_mean age gender_c academic_year_code residence_code.
REGRESSION /DEPENDENT attitude_mean /METHOD=ENTER knowledge_pct age gender_c academic_year_code residence_code.

NONPAR CORR
  /VARIABLES=knowledge_pct attitude_mean WITH barriers_multi__limited_clean_water barriers_multi__misinformation_stigma barriers_multi__training_gaps
  /PRINT=SPEARMAN SIG
  /MISSING=PAIRWISE.

* --- 9. Save dataset with computed variables (optional) ---.
SAVE OUTFILE="C:\Users\Abdulrhman Alsir\Desktop\Data Analysis\Cholera_R\cholera_analysis_with_scores.sav" /COMPRESSED.
EXECUTE.

* End of syntax.
