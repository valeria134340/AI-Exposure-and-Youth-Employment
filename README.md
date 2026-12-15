# AI Exposure Is Not Career Destiny

*Generative AI, Youth Employment and Future Career Opportunities*

[Nine-page research brief (PDF)](report.pdf) · [Interactive data](https://valeria134340.github.io/AI-Exposure-and-Youth-Employment/) · [中文摘要](SUMMARY_CN.md) · [Methods](METHODOLOGY.md) · [Data and attribution](DATA_CREDITS.md)

## Abstract

Does employment grow more slowly for younger workers in occupations with greater exposure to generative AI? We link 2022 occupational exposure scores to US Current Population Survey estimates for 147 occupations. From 2022 to 2024, exposure was weakly correlated with the difference in employment growth between workers aged 20–24 and 25–34 (Spearman ρ = −0.089, p = 0.284). The estimate changed sign under a stricter employment threshold. In a separate analysis of US projections through 2035, 85 occupations at or above the 75th exposure percentile had projected growth above the national average. These comparisons measure occupational patterns and cannot identify the effect of AI adoption on hiring.

## US employment growth, 2022–2024

![Exposure percentile and the employment growth gap for 147 US occupations](figures/scatter.svg)

**Exhibit 1. Occupational exposure and relative employment growth.** Each point represents one occupation. The vertical axis measures growth at ages 20–24 less growth at ages 25–34. Two highly exposed occupations illustrate the variation. The gap was −13.33 percentage points for financial and investment analysts and +24.11 for market research analysts and marketing specialists.

| Minimum employment in each age group, 2022 | Occupations | Spearman ρ | p |
|---|---:|---:|---:|
| 5,000 | 220 | −0.068 | 0.312 |
| 10,000 (main sample) | 147 | −0.089 | 0.284 |
| 20,000 | 95 | +0.085 | 0.411 |

![Growth gap by exposure third, with medians and outliers](figures/distribution.svg)

**Exhibit 2. Distribution of growth gaps.** Each third contains 49 occupations. Median gaps were +0.03, −6.80 and −5.04 percentage points in ascending order of exposure. The middle half of each distribution spans zero (Kruskal–Wallis H = 2.849, p = 0.241).

## International comparison

![High and low occupational exposure percentiles in 2025](figures/exposure.svg)

**Exhibit 3. Exposure across 424 ISCO-08 occupations.** The three highest and lowest percentiles illustrate how occupational ability requirements overlap with AI capabilities. For the international comparison, we average detailed exposure scores within each two-digit group.

![High and low exposure bands in six countries](figures/countries.svg)

**Exhibit 4. Youth–adult growth gaps in 36 common occupational groups, 2022–2025.** The high-exposure gap fell below the low-exposure gap in Australia and the UK. This comparison uses ages 15–24 and 25+ and applies 2025 exposure bands retrospectively. ILOSTAT flags all 72 US observations in 2025 for series breaks or low reliability. The US estimates in Figure 1 use a separate survey series.

## Occupational outlook, 2025–2035

![Projected employment growth and annual openings for five US occupations](figures/careers.svg)

**Exhibit 5. Projected growth and annual openings.** Logisticians have faster projected growth than accountants and auditors (17.6% versus 5.0%), yet the latter have over four times as many annual openings. Of the 85 high-exposure occupations projected to grow faster than 3.5%, 55 typically require a bachelor’s or master’s degree and no related work experience. Openings include replacement demand across experience levels.

The [full report](report.pdf) also covers [exposure trajectories](figures/trends.svg), [youth shares](figures/shares.svg), [sensitivity to sample size](figures/sensitivity.svg), [seven US occupations](figures/examples.svg) and [UK occupational groups](figures/uk.svg).

## Data and replication

[US sample](results/us.csv) · [Sensitivity estimates](results/thresholds.csv) · [Country estimates](results/countries.csv) · [Occupational projections](results/outlook.csv) · [Verification notes](AUDIT.md)

Run the following commands from the repository root to verify the published estimates.

```sh
python -m pip install -r analysis/requirements.txt
python analysis/check_results.py
```

To regenerate the charts and offline page from the bundled tables, run `python analysis/build.py`. For the PDF, install Playwright for Node.js and use `node analysis/print.cjs` with Edge installed.

Full replication requires the [original inputs](results/sources.json). Set `AI_RESEARCH_INPUTS` to their root directory and `ILOSTAT_FILE` to the archived Parquet file described in [Methods](METHODOLOGY.md). Run `python analysis/verify.py` followed by `python analysis/build.py`, or use the [notebook](analysis/replication.ipynb).

Sources include the US Bureau of Labor Statistics, US Census Bureau, ILOSTAT and DAIOE (Engberg et al., 2026). Exposure scores adapted under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
