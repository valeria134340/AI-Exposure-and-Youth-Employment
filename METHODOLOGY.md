# Methodology and evidence map

This is a retrospective, occupation-level exploratory analysis. The unit of observation changes between sections. No individual worker records, vacancy feeds, adoption data or causal treatment assignments are available.

## 1. Sources and measurement

| Input in the source directory | Selected fields and interpretation |
|---|---|
| [DAIOE pipeline](https://github.com/Magnus-L/daioe-pipeline) · data/daioe_isco08_all_years.csv | ISCO-08 four-digit occupations, 2012–25. Use 2025 genai_pctl for ranks and genai for aggregation. |
| daioe_soc2018.xlsx · DAIOE sheet | SOC 2018 code by year. Use pctl_mid_genai for 2022 history and pctl_mid_g2gen for the 2025 screen. Keep the older 2025 field for comparison only. |
| [ILOSTAT](https://ilostat.ilo.org/data/) · EMP_TEMP_AGE_OC2_NB_A-20261124T073433.parquet | EMP_TEMP_AGE_OC2_NB_A annual employment by age and two-digit occupation. The retained panel has values in the original series scale. Growth ratios cancel a common scale factor. |
| [BLS CPS annual averages](https://www.bls.gov/cps/tables.htm) · bls_2022.xlsx through bls_2024.xlsx | Table 11b, employed persons by detailed occupation and age, thousands of people. |
| [US Census classification files](https://www.census.gov/topics/employment/industry-occupation/guidance/code-lists.html) · census_soc2018_crosswalk.xlsx | 2018 Census Occ Code List, columns B–D. Census titles and codes, corresponding SOC references. |
| [BLS occupational projections](https://www.bls.gov/emp/tables/occupational-projections-and-characteristics.htm) · occupation.xlsx | Table 1.2, 2025 National Employment Matrix. Employment and annual openings in thousands, 2025 wages in dollars, projected percent change over 2025–35. |

DAIOE associates AI benchmark capabilities with occupational ability profiles. A percentile locates an occupation within a reference distribution. The international compact series, older US composite and newer US composite are separate inputs. Sharing the word “genai” does not establish identical construction. Do not subtract ranks across years, composites or classifications. The original downloads do not identify a release DOI for the local SOC workbook. [SHA-256 fingerprints](results/sources.json) identify the exact local snapshots.

## 2. International design

Notebook 01 extracts 424 occupations in 2025. Verification compares every row to the saved extract and recomputes the leading 15 with SQLite. The [rank chart](figures/exposure.svg) shows the three highest and lowest percentiles.

Notebook 02 queried 14 countries for 2020–25 with best_source=yes. It retained AGE_YTHADULT_Y15-24 and AGE_YTHADULT_YGE25 and two-digit OC2_ISCO08 codes. The six chosen countries had both age groups over all six years for 36 shared codes. The archived 292,327-row ILOSTAT file yielded 6,923 rows after country, year and best-source selection and 3,984 after age, code and missing-value filters. The coverage matrix and all 2,592 employment values match the saved tables. Each country has one source identifier.

[Source validation](analysis/check_ilostat.py) preserves the original sample. [Status counts](results/ilo_flags.csv) show 215 series breaks (B) and seven unreliable observations (U). The 2025 US endpoint has 71 B and one U. The UK 2022 endpoint includes one U. Interpret the US contrast with particular caution. These flags apply only to the international series. The US historical study independently uses CPS annual tables. The recovered source is pinned by its SHA-256 in the validation script.

The saved panel has 6 × 6 × 36 = 1,296 distinct records, each with both age bands. The replication checks nonnegative counts, totals, years, codes and group assignments. Average the 2025 detailed genai scores within each two-digit code without employment weights. Sort the shared codes and assign 12 each to low, medium and high exposure. Holding these bands fixed is retrospective and introduces future information for earlier years.

For each country, exposure band and year, sum the employment of each age group before computing its percentage growth. The primary interval here is 2022–25. Subtract older growth from youth growth, then subtract the low-band gap from the high-band gap. In the UK the latter contrast is −6.91 − 10.06 ≈ −16.98 pp using unrounded inputs. A change in youth share has a different denominator. The original share figures answer a different question. [Country results](results/countries.csv) retain the middle band as well.

## 3. US historical sample

| Sequential operation | Remaining |
|---|---:|
| Positive total employment, name present in all three annual files | 593 labels |
| Unique normalised Census title link | 563 |
| Direct detailed SOC reference | 429 |
| Exact 2022 SOC join with a code record | 429 |
| Complete exposure and endpoint counts | 409 |
| Both 2022 age counts at least 10 thousand | 147 |

Start at “Total employed” and select the occupation, total, 20–24 and 25–34 columns. Check year and age headers. Collapse whitespace, coerce nonnumeric counts to missing, and exclude nonpositive totals. The initial file includes aggregate labels. Avoid treating the 593 labels as detailed occupations. The 2023 file establishes title continuity only.

Retain four-digit Census codes with leading zeros. Lowercase titles and replace punctuation and whitespace runs with single spaces. Reject ambiguous labels. Keep an exact two-digit prefix, hyphen and four digits ending in 1–9. Grouped, wildcard and multiple references are excluded without imputation. Require one-to-one joins in the retained bridge. Exact code agreement is a conservative mechanical test. Changes in task content and aggregated job definitions may remain. [US rows](results/us.csv) retain the matched codes and all four inputs.

For age group a, calculate g(a) = 100 × (employment in 2024 / employment in 2022 − 1). The gap is g(20–24) − g(25–34), in percentage points. All four employment fields are thousands. An occupation can have a positive gap even if both groups shrink. Use occupation-level differences before taking medians. Subtracting the two marginal medians would give a different statistic.

### Statistical checks

Spearman’s two-sided rank test compares the 2022 percentile with the growth gap. The main sample yields ρ = −0.08899954 and p = 0.2837294. Split exposure ranks into equal thirds with pandas qcut and first-order tie breaking, matching the original code. All 147 main exposure scores are distinct. These thirds depend on the sample and differ from the outlook’s fixed 75th-percentile cutoff.

| Exposure third | n | Median youth growth | Median older growth | Median gap |
|---|---:|---:|---:|---:|
| Low | 49 | +4.71% | +5.00% | +0.03 pp |
| Middle | 49 | −2.99% | 0.00% | −6.80 pp |
| High | 49 | 0.00% | +2.63% | −5.04 pp |

The [Kruskal–Wallis test](results/tests.json) uses ranks across independent groups, H = 2.84924, df = 2, asymptotic p = 0.24060. It is sensitive to distributional differences. A pure median interpretation would require similar distribution shapes.

[Threshold checks](results/thresholds.csv) apply the same cutoff to each baseline age band, holding all other rules fixed. At 5,000, n = 220 and ρ = −0.0684 (p = 0.3123). At 20,000, n = 95 and ρ = +0.0853 (p = 0.4109). The samples overlap. These are sensitivity checks, not independent replications. No post hoc threshold was chosen to maximise significance.

The tests use SciPy’s standard approximate p-values without survey-design adjustments or multiple-testing correction. Shared industry shocks, rounding, changes in population controls and small bases can affect results. No regression controls, causal identification, equivalence test or out-of-sample validation were performed.

## 4. US outlook screen

Use only “Line item” rows from Table 1.2. The National Employment Matrix includes some combined roles. Match exact codes without splitting or assigning proxy occupations. Of 831 rows, 12 have no direct code match and 47 have a code record without a usable newer percentile. Both composites have 772 usable values, but the filter uses only the newer one.

| Cumulative filter | Count |
|---|---:|
| Usable 2025 pctl_mid_g2gen | 772 |
| Percentile ≥ 75 | 197 |
| Published ten-year percent change > 3.5 | 85 |
| Related work experience equals literal None | 71 |
| Bachelor’s or master’s degree | 55 |

The 3.5% threshold equals the all-occupations growth figure in the workbook. Use the published percentage directly to avoid rounding differences from reconstructed employment counts. Read with keep_default_na=False to preserve None. Convert six wage dashes to missing. Multiply average annual openings by 1,000. The 2025 median wage excludes self-employed workers and does not estimate starting pay. [BLS separations methodology](https://www.bls.gov/emp/documentation/separations.htm) explains replacement demand from transfers and exits.

[Outlook rows](results/outlook.csv) include all occupations. The year field identifies the matched DAIOE record and is blank when the code has no match. The selected flag records the exact screen. Growth, openings, and wages are displayed independently. Neither openings nor wages affect selection. A candidate may still require licences, training or experience at individual employers.

## 5. Reproduction boundary

[verify.py](analysis/verify.py) reads local inputs, checks keys and counts, and compares numerical results to the original CSV exports before writing derived tables. [build.py](analysis/build.py) creates SVGs and embeds them and the outlook data into the offline page. The nine-page PDF prints the same page without the interactive table. See [README](README.md) for commands. All conclusions refer to the frozen sample. Cross-country coverage is selective, age is an imperfect career-stage proxy, and US employment projections cannot establish demand in China.


## 6. Expanded exhibits

[Chart inputs](analysis/exhibits.py) preserve the original selections. The [five time series](results/trajectories.csv) track 2012–25 index levels for the highest 2025 percentile ranks. Their common scale starts at zero. [Youth employment shares](results/shares.csv) divide the sum of employment at ages 15–24 by the combined employment of both bands within the 36 common groups, then multiply by 100. This denominator omits occupations outside the panel.

The US box plots use linear interpolation for quartiles. Whiskers extend to the most extreme observed values within 1.5 times the interquartile range from the quartiles. Observations beyond the whiskers remain in the analysis. The threshold plot uses the same three samples as the table and shows estimates only.

[US examples](results/us_examples.csv) retain the seven titles originally selected for description. Information security analysts fall below the main threshold. The other six match the main results. [Appendix A](results/uk_detail.csv) includes every high-band UK group. Its individual gaps do not average to the overall gap, which uses separate age-specific aggregate counts.
