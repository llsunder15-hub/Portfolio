# NFL Quarterback Efficiency and Compensation

**R · tidyverse · ggplot2 · readxl · linear regression | March 2026**

## Research question
How closely is total Expected Points Added (EPA) associated with an NFL quarterback's annual salary?

## Project scope
- Compiled a seven-variable spreadsheet of 46 quarterbacks spanning all 32 NFL teams from multiple sources for a three-part team project.
- Individually analyzed total EPA versus annual salary using a scatter plot and linear trend line in R.
- Examined the relationship between on-field efficiency and compensation, including outlying observations.

## Quantified findings
Recalculating the simple linear model with the supplied 46-player dataset yields a positive Pearson correlation of **0.381** and **R² = 0.145**. The fitted line associates a 10-point increase in EPA with approximately $1.06 million higher annual salary. A substantial amount of salary variation is not explained by EPA alone.

## Reproduction
The [R script](analysis.R) is adapted from the original R Markdown report. Install `tidyverse` and `readxl` and supply an authorized local dataset named `NFLQBS1.xlsx` with columns Name, Team, TotalEPA and AnnualSalary (in millions). Run `Rscript analysis.R` from the project directory. Individual-level compensation data, the original labeled chart and the original HTML report are not distributed in this public version.

## Limitations
The spreadsheet was assembled manually from multiple sources; individual source URLs and the precise salary definition were not recorded in the supplied report. Figures are not independently verified against current contracts. This observational analysis does not establish causation or fair-market salary; rookie contracts, career history and team context may explain differences.
