"""Produce the five manuscript tables. Run reproduce.py first."""
from pathlib import Path
import pandas as pd

root=Path(__file__).resolve().parent
old=root.parent/"tables"
out=root/"tables"
a=pd.read_csv(old/"01_recipient_shares.csv").iloc[:4]
a.to_csv(out/"table1.csv",index=False)
pd.read_csv(old/"02_provider_decomposition.csv").to_csv(out/"table2.csv",index=False)
pd.read_csv(old/"03_count_size.csv").to_csv(out/"table3.csv",index=False)
s=pd.read_csv(out/"scope.csv").query("pair==1")
s[["scope","records","start","end","change","mix","within"]].to_csv(out/"table4.csv",index=False)
cross=pd.read_csv(root/"data/overlap_aggregate.csv")
def match(scope,level):
    s=cross[(cross.Evren==scope)&(cross['Dönem']=='2013–25')&(cross.Seviye==level)].iloc[0]
    return f"{int(s['Pay adet'])}/{int(s['Payda adet'])}"
audit=pd.read_csv(root/"data/document_audit.csv")
early=pd.read_csv(root/"data/historical_public_evidence.csv")
units=early.project.nunique()
rows=[
["Reporting archive","616 records; 614 income-classified","Gross recorded support; income shares use classified dollars","Two regional records ($237.5m) lack a class; net exposure and disbursement unobserved"],
["Document review",f"{len(audit)} selected records","Exact agency amount confirmed for Talas de Maciel I","Five partially confirmed; omitting them leaves a 14.84-point gain. Population error rate unknown"],
["OCI to LSEG","610 common-agency records",f"Project {match('OCI ortak kurum','Proje eşleşti')}; agency {match('OCI ortak kurum','Kurum da eşleşti')}; also within 30 days {match('OCI ortak kurum','Kurum ve ±30 gün')}","Project or agency match does not confirm the exposure"],
["LSEG to OCI","86 identifiable deals",f"Project and agency {match('LSEG ortak kurum ve teknoloji','Kurum da eşleşti')}; also within 30 days {match('LSEG ortak kurum ve teknoloji','Kurum ve ±30 gün')}","Project cost and agency commitment have different units"],
["Historical documents","2,171 electricity deals screened",f"{units} projects with a documented agency role and amount","Incomplete coverage precludes annual income shares"]]
pd.DataFrame(rows,columns=["Evidence","Unit and denominator","Established","Unresolved"]).to_csv(out/"table5.csv",index=False)
