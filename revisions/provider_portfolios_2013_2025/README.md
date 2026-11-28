# How High-Income Recipients Gained Share in Renewable Energy Export Credit
## Evidence from Provider Portfolios

This revision covers the 616-record B001 main sample for OCI fiscal years 2013–2025. It reproduces the recipient shares, provider decomposition, and transaction count and size decomposition. Historical releases elsewhere in the repository use earlier samples.

### Reproduce the tables and figures

Run these commands from this directory with Python 3:

```sh
python -m pip install -r requirements.txt
python reproduce.py
```

The program reads data/analytic.csv and writes three CSV tables and three SVG figures. Table 1 reports shares for four recipient groups by year and period. Table 2 attributes the high-income share change to provider mix, within-provider shifts, entry and exit. Table 3 gives a separate symmetric decomposition into relative count and relative mean size. Figures 1–3 show annual shares and contributions over the two consecutive window comparisons. Period shares pool dollar amounts across years. The two decompositions answer separate questions and their components should not be added together.

### Data sources and scope

- Oil Change International, [Public Finance for Energy Database](https://energyfinance.org/), All Data sheet. The ledger contains the source spreadsheet row number, fiscal year, provider country, analytical income group, adjusted nominal USD, and millions of constant 2025 USD. Primary documents informed selected exclusions and amount corrections. Two regional records enter the observed total only. Unknown group is coded '?'. L, LM, UM and H mean low, lower-middle, upper-middle and high income.
- [World Bank historical income classifications](https://ddh-openapi.worldbank.org/resources/DR0095334/download), Country Analytical History. Use the classification in force at the recorded transaction date, falling back to the OCI fiscal year for four year-only dates.
- [BEA annual US GDP implicit price deflator via FRED](https://fred.stlouisfed.org/series/A191RD3A086NBEA), 30 September 2026 vintage. The frozen annual index values appear in prepare.py.
- Licensed LSEG project finance data support the supplementary historical and overlap checks. These checks require separate licensed access. The three headline tables and figures run from the public-source analytical ledger alone.

To rebuild the ledger from upstream workbooks, run `python prepare.py OCI_raw.xlsx WB_History.xlsx` before running reproduce.py. The script checks the OCI SHA-256 because row-specific adjudications refer to this exact spreadsheet vintage. A current provider download may differ. The workbook files are obtained separately. The analytical ledger and adjustments are supplied for replication and retain the upstream attribution.

### Numerical checks

The known-income shares for fiscal 2013–15, 2020–22 and 2023–25 round to 23.63%, 47.27% and 62.65%. In the second comparison, provider mix contributes −1.23 percentage points and within-provider shifts +16.61 points. The count and size contributions are +1.11 and +14.27 points. Records represent reported support; some projects have multiple financial instruments.
