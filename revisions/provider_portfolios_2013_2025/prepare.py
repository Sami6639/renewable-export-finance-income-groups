"""Rebuild the analytical ledger from the original OCI and World Bank workbooks."""
import sys, json, hashlib
from pathlib import Path
import pandas as pd

here = Path(__file__).resolve().parent
raw, history = map(Path,sys.argv[1:])
assert hashlib.sha256(history.read_bytes()).hexdigest() == "a4024eb8052150155034559daf053aabbc16336d8290efeb5629e6eeb6515a60"
assert hashlib.sha256(raw.read_bytes()).hexdigest() == "d3ae04bf60213d68241e1d9a3a6a6e7fcabc076a101857bdc25154f880a6ea67"
a = pd.read_excel(raw, 'All Data')
a.index = pd.RangeIndex(2,len(a)+2,name='row')
flow = []
def stage(label, frame):
    flow.append((label,len(frame)))
    return frame.copy()
a=stage('All Data',a)
a=stage('Görünür, FY2013–25, ihracat kredisi',a[a.visible.eq(True)&a.FY.between(2013,2025)&a.institutionKind.eq('Export Credit')])
renew=a.category.eq('Clean')|a.sector.isin(['Hydro - Large','Hydro - Small','Hydro - large','Biomass','Biofuels','Renewables - Other'])
a=stage('Önceden tanımlı teknoloji, aşama ve kurum filtreleri',a[renew&~a.sector.isin(['Climate','Fuel Cells + Hydrogen','Batteries'])&~a.stage.isin(['Electric Vehicles','Petrochemical','Transmission & Distribution'])&~a.institutionAbbr.isin(['BNDES','JICA'])])
a=stage('OCI uluslararası',a[a['International or Domestic '].eq('International')])
a=stage('Tek alıcı ülke etiketi bulunan kayıtlar',a[~a.country.isin(['Multiple Countries','Global','Turkey,Serbia','Latin America & Caribbean,regional'])])
a=stage('Karuma ve Dogger Bank belge kararları',a.drop([19203,7672,9606]))
a=stage('Angola ve Pak Lay kapsam kararları (B001)',a.drop([4900,3259,3759,944]))
a['USD']=a.amountUSD.astype(float)
a.loc[[16931,16932,3370,1572],'USD']=[125e6,112.5e6,907457623.54,1579241042]
codes=json.loads((here/'iso.json').read_text())
gf=a.GF.fillna(a.country.map({'Taiwan':'TW','Guam':'GU','Nepal':'NP'}))
a['iso3']=gf.map(codes)
assert a.iso3.notna().all()
wb=pd.read_excel(history,'Country Analytical History',header=None)
years={2000+int(v[2:]):k for k,v in wb.iloc[4].items() if isinstance(v,str) and v.startswith('FY') and v[2:].isdigit() and int(v[2:])<50}
wb=wb.iloc[6:].set_index(0)
dates=pd.to_datetime(a.date.astype(str).where(~a.date.astype(str).str.fullmatch(r'\d{4}')),format='mixed',errors='coerce')
a['classFY']=(dates.dt.year+dates.dt.month.ge(7)).fillna(a.FY).astype(int)
a['fallback']=dates.isna()
a['income']=[wb.loc[iso,years[y]] for iso,y in zip(a.iso3,a.classFY)]
a.loc[[16931,16932],['iso3','income']]=['REG','?']
assert a.income.isin(['L','LM','UM','H','?']).all()
deflator=dict(zip(range(2013,2026),[94.771,96.421,97.316,98.241,100,102.291,103.979,105.377,110.159,118.026,122.451,125.587,128.893]))
a['real_m']=a.USD*128.893/a.FY.map(deflator)/1e6

assert len(a)==616
a[['FY','institutionGroup','income','USD','real_m']].to_csv(here/'data/analytic.csv',index=True)
