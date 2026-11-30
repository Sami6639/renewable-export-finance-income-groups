# The Shift in Renewable Energy Export Credit Toward High-Income Economies: The Role of Provider Portfolios
## Replication materials

From this directory run the commands below. Python dependencies are listed in [the parent requirements file](../requirements.txt). The frozen analytical ledger and row IDs correspond to the Oil Change International (OCI) fiscal 2013–2025 workbook. No licensed LSEG transaction data are distributed.

```sh
python -m pip install -r ../requirements.txt
python ../reproduce.py
python ../window_wind.py
python reproduce.py
python exhibit.py
python audit_selection.py
```

Tables 1–5 are in tables/table1.csv through tables/table5.csv. Figures 1–3 are in figures/ as SVGs; the script also renders PNGs. Numbers in the document are rounded. The full scenario grid (4,608 rows) is generated locally. Its pair codes are 0 = early to middle, 1 = middle to late and 2 = early to late. The input years, four income rules, scope definitions and record decisions are explicit in the script and CSVs. The 1,152 full-provider comparisons under 96 transaction scenarios and four classifications reproduce the archived changes, mix and within-provider contributions within 0.000001 percentage point.

### Sources and accounting

- [Oil Change International](https://energyfinance.org/): All Data sheet of the November 2026 working vintage. The frozen source SHA-256 is d3ae04bf60213d68241e1d9a3a6a6e7fcabc076a101857bdc25154f880a6ea67. The parent prepare.py rebuilds the main ledger from upstream workbooks; changing vintage may change row identifiers. The parent archive explains upstream access and attribution.
- [World Bank historical classifications](https://ddh-openapi.worldbank.org/resources/DR0095334/download): Country Analytical History, SHA-256 a4024eb8052150155034559daf053aabbc16336d8290efeb5629e6eeb6515a60. The frozen row-level analytical assignments for all four classifications and the technology/instrument labels appear in data/assignments.csv. Its 620 precursor rows include the four conditional exclusions. Dollar column archive_usd includes the prior documented Standard Bank correction. The script substitutes the two Angolan authorization amounts in the 96 cases.
- [BEA GDP implicit price deflator via FRED](https://fred.stlouisfed.org/series/A191RD3A086NBEA), 30 September 2026 vintage, OCI FY, 2025 dollars. Frozen indexes are in ../prepare.py.
- data/scenarios.csv lists the exact omissions and mixed-project adjustment for each scenario. The three windows include positive and zero records for accounting; count/size statistics use positive, classified records. data/family_map.csv links the 433 eligible records in the three windows to the 394 analytical units. Only identified families are grouped. Fractional quantile weights sum to the full mean.
- data/document_audit.csv provides the six document cases, adjudication and URLs. Selection used three windows and two size strata, then diversity of providers/instruments among previously unexamined projects. See the manuscript for limitations. data/documentary_decisions.csv provides links for influential Angola, Japan, Canada and Pak Lay decisions. Historical evidence lists only publicly documented instruments and amounts. Some source descriptions retain their original Turkish wording.
- data/overlap_aggregate.csv contains aggregate coverage counts and amount denominators only. Verifying underlying LSEG project identities requires separate licensed access. OCI amounts, LSEG project costs and agency-specific documented tranches should be interpreted separately.
