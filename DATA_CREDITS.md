# Data credits and reuse

## Occupational exposure

Engberg, E., Görg, H., Hellsten, M., Javed, F., Lodefalk, M., Längkvist, M., Monteiro, N., Kyvik Nordås, H., Pulito, G., Schroeder, S. and Tang, A. (2026). [DAIOE, Dynamic AI Occupational Exposure](https://doi.org/10.5281/zenodo.21873967). Dataset, all versions.

The authors distribute the scores under [Creative Commons Attribution 4.0 International](https://creativecommons.org/licenses/by/4.0/). See the [data licence and upstream credits](https://github.com/Magnus-L/daioe-pipeline/blob/main/LICENSE-DATA) and [citation record](https://github.com/Magnus-L/daioe-pipeline/blob/main/CITATION.cff). The all-versions DOI identifies the series. The exact local workbook release is unconfirmed. [File hashes](results/sources.json) identify the inputs.

This study selects years and exposure fields, aggregates ISCO scores, groups occupations, joins SOC percentiles to US employment data, rounds displayed values and computes its own comparisons. The tables, charts, report and explorer reflect these changes. The authors of DAIOE do not sponsor this analysis.

## Employment and classification

- International Labour Organization. [ILOSTAT](https://ilostat.ilo.org/data/), employment by age and occupation, annual indicator EMP_TEMP_AGE_OC2_NB_A. Local snapshot acquired 13 December 2026. This study calculates growth contrasts and summarises quality flags. [Citation guidance](https://ilostat.ilo.org/about/dissemination-and-analysis/).
- US Bureau of Labor Statistics. [Current Population Survey](https://www.bls.gov/cps/tables.htm), annual averages, Table 11b, 2022–24, and [Employment Projections](https://www.bls.gov/emp/tables/occupational-projections-and-characteristics.htm), Table 1.2, 2025–35. This study computes relative growth, converts openings to individual counts and applies an occupational screen. [BLS public domain information](https://www.bls.gov/opub/copyright-information.htm).
- US Census Bureau. [2018 occupation code list and crosswalk](https://www.census.gov/topics/employment/industry-occupation/guidance/code-lists.html). Used to map normalised job titles to detailed SOC codes.

These notices cover source data. They do not assign a licence to the entire repository.
