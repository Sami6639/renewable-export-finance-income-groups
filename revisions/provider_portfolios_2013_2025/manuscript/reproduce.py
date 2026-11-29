"""Reproduce the manuscript tables, figures and public-source sensitivity calculations."""
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = Path(__file__).resolve().parent
DATA, TABLES, FIGURES = (HERE / name for name in ("data","tables","figures"))
TABLES.mkdir(exist_ok=True)
FIGURES.mkdir(exist_ok=True)
BASE = pd.read_csv(HERE.parent / "data/analytic.csv")
A = pd.read_csv(DATA / "assignments.csv")
S = pd.read_csv(DATA / "scenarios.csv")
BASE = BASE.merge(A[["row","sector","mechanism"]],on="row",validate="one_to_one")
early, middle, late = (2013,2015), (2020,2022), (2023,2025)
windows = [early,middle,late]
pairs = [(early,middle),(middle,late),(early,late)]
tech = ["Wind","Solar","Wind and Solar","Hydro - Large","Hydro - Small","Geothermal","Biomass","Biofuels","Wave"]
wind = BASE.sector.isin(["Wind","Wind and Solar"])

def window(z, years):
    return z[z.FY.between(*years) & z.income.isin(["L","LM","UM","H"])]

def weights(z):
    total=z.groupby("institutionGroup").USD.sum()
    total=total[total>0]
    high=z[z.income.eq("H")].groupby("institutionGroup").USD.sum()
    return total/total.sum(),high.reindex(total.index,fill_value=0)/total

def compare(z, first, last, common_only=False):
    pre,post=window(z,first),window(z,last)
    w,h=weights(pre)
    v,j=weights(post)
    both=w.index.intersection(v.index)
    if common_only:
        w=w[both]/w[both].sum()
        v=v[both]/v[both].sum()
        h,j=h[both],j[both]
    mix=50*(v[both]-w[both])*(h[both]+j[both])
    within=50*(w[both]+v[both])*(j[both]-h[both])
    initial,final=100*(w*h).sum(),100*(v*j).sum()
    entry=100*(v*j)[v.index.difference(w.index)].sum()
    exit_=-100*(w*h)[w.index.difference(v.index)].sum()
    assert np.isclose(final-initial,mix.sum()+within.sum()+entry+exit_)
    return dict(start=initial,end=final,change=final-initial,mix=mix.sum(),within=within.sum(),
                entry=entry,exit=exit_,Japan_within=within.get("Japan",0),Canada_mix=mix.get("Canada",0))

def count_size(z,first,last,amount="USD"):
    def factors(g):
        g=g[g[amount]>0]; h=g.income.eq("H")
        return h.mean(),g.loc[h,amount].mean()/g.loc[~h,amount].mean()
    def share(p,r):return 100*p*r/(1-p+p*r)
    p,r=factors(window(z,first));q,s=factors(window(z,last))
    cnt=(share(q,r)-share(p,r)+share(q,s)-share(p,s))/2
    return {"count_pp":cnt,"size_pp":share(q,s)-share(p,r)-cnt}

def write(frame, name):
    frame.to_csv(TABLES / (name+".csv"),index=False,float_format="%.9f")

def grid():
    rows=[]
    for spec in S.itertuples(index=False):
        omitted=[int(x) for x in str(spec.omit).split(",") if x!="nan"]
        z=A[~A.row.isin(omitted)].copy()
        z["USD"]=z.archive_usd.astype(float)
        z.loc[z.row.eq(3370),"USD"]=907457623.54
        z.loc[z.row.eq(1572),"USD"]=1579241042*spec.mixed_fraction
        assert len(z)==spec.records and np.isclose(z.USD.sum(),spec.usd,rtol=0,atol=.001)
        for group in ["FY2013","FY2023","oci_fy","at_date"]:
            z["income"]=z[group]
            for i,(first,last) in enumerate(pairs):
                for name,g,common in [("all",z,False),("common",z,True),
                    ("no Canada",z[z.institutionGroup!="Canada"],False),
                    ("common no Canada",z[z.institutionGroup!="Canada"],True)]:
                    result=compare(g,first,last,common)
                    size=count_size(g,first,last) if name=="all" else {}
                    rows.append(dict(scenario=spec.case,classification=group,pair=i,
                                scope=name,**result,**size))
    write(pd.DataFrame(rows),"scenario_grid")

def scope_results():
    scopes=[("Main sample",BASE),("Narrow renewable technologies",BASE[BASE.sector.isin(tech)]),
            ("Loans only",BASE[BASE.mechanism.eq("Loan")]),("Wind excluded",BASE[~wind])]
    rows=[]
    for name,z in scopes:
        for i,(first,last) in enumerate(pairs):
            rows.append(dict(scope=name,records=len(z),pair=i,**compare(z,first,last),**count_size(z,first,last)))
    write(pd.DataFrame(rows),"scope")
    tests=[("Baseline",middle,late),("Omit FY2023",middle,(2024,2025)),("Omit FY2025",middle,(2023,2024)),
           ("Shift both windows", (2019,2021),(2022,2024)),("Long, omit FY2023",early,(2024,2025))]
    time=[dict(test=n,**compare(BASE,a,b)) for n,a,b in tests]
    time.append(dict(test="Omit FY2024",**compare(BASE[BASE.FY!=2024],middle,late)))
    write(pd.DataFrame(time),"timing")
    influence=[]
    for name,ids in [("Japan wind families",[3592,3656,2958,2930]),("Five partly confirmed records",[16503,6479,8569,66,19398])]:
        z=BASE[~BASE.row.isin(ids)]
        for i,(a,b) in enumerate(pairs):influence.append(dict(exclusion=name,pair=i,**compare(z,a,b)))
    write(pd.DataFrame(influence),"influence")

def tails_and_families():
    family=pd.read_csv(DATA/"family_map.csv",dtype={"unit":str})
    z=BASE.merge(family,on="row",validate="one_to_one")
    assert len(z)==433
    grouped=[]; records=[]; tails=[]
    for period in windows:
        g=window(z,period)
        for unit,part in g.groupby(["income","unit"]):
            grouped.append(dict(FY=period[0],income=unit[0],USD=part.USD.sum()))
        high=g[g.income=="H"]
        v=np.sort(high.real_m.to_numpy())
        bins=np.arange(len(v))/len(v)
        for lo,hi in [(0,.25),(.25,.5),(.5,.75),(.75,.9),(.9,1)]:
            weight=np.maximum(0,np.minimum(bins+1/len(v),hi)-np.maximum(bins,lo))
            tails.append(dict(FY=period[0],lo=lo,hi=hi,mean_contribution=weight@v))
        rank=high.groupby("unit").real_m.sum().sort_values(ascending=False)
        for k in [0,3,5]:
            keep=high[~high.unit.isin(rank.head(k).index)]
            records.append(dict(FY=period[0],omit_largest=k,average=keep.real_m.mean(),
                p25=keep.real_m.quantile(.25),median=keep.real_m.median(),p75=keep.real_m.quantile(.75),
                excluded_share=100*rank.head(k).sum()/rank.sum()))
    group=pd.DataFrame(grouped);assert len(group)==394
    write(pd.DataFrame(tails),"quantile_contributions")
    write(pd.DataFrame(records),"real_distribution")
    write(pd.DataFrame([dict(pair=i,unit=unit,**count_size(g,a,b,amount))
          for i,(a,b) in enumerate(pairs) for unit,g,amount in
          [("families",group,"USD"),("real records",z,"real_m")]]),"alternative_size")

def displays():
    plt.rcParams.update({"font.family":"serif","font.serif":["Times New Roman","Liberation Serif","DejaVu Serif"],
        "font.size":11,"svg.fonttype":"path","svg.hashsalt":"eca-revision"})
    def save(fig,name):
        fig.tight_layout()
        fig.savefig(FIGURES/(name+".svg"),metadata={"Date":None})
        fig.savefig(FIGURES/(name+".png"),dpi=240)
        plt.close(fig)
    fig,ax=plt.subplots(figsize=(6.2,2.85))
    shares=BASE[BASE.income!="?"].pivot_table(index="FY",columns="income",values="USD",aggfunc="sum",fill_value=0)
    for c,color,marker in zip(["H","UM","LM","L"],["#19485e","#9a4c26","#377966","#66567c"],["o","v","s","^"]):
        ax.plot(shares.index,100*shares[c]/shares.sum(axis=1),label=c,marker=marker,ms=3,color=color)
    ax.set(ylabel="Classified support (%)",xlabel="Fiscal year");ax.legend(ncol=4,frameon=False)
    save(fig,"01_annual_shares")
    v=pd.read_csv(TABLES/"timing.csv").set_index("test").loc[["Baseline","Omit FY2023","Omit FY2024","Omit FY2025","Shift both windows"]]
    fig,ax=plt.subplots(figsize=(6.2,2.65))
    ax.barh(v.index,v.change,color=["#18485e" if y>0 else "#a34f2e" for y in v.change])
    ax.invert_yaxis();ax.axvline(0,color="#464646",lw=.7);ax.set_xlim(-4,25)
    for i,y in enumerate(v.change):ax.text(y+.3 if y>=0 else y-.3,i,f"{y:+.1f}",ha="left" if y>=0 else "right",va="center")
    ax.set_xlabel("Change in high-income share (percentage points)")
    save(fig,"02_window_sensitivity")
    v=pd.read_csv(TABLES/"real_distribution.csv")
    fig,ax=plt.subplots(figsize=(6.2,2.7))
    x=np.arange(4)
    for year,offset,color,label in [(2020,-.18,"#18485e","FY2020–22"),(2023,.18,"#a34f2e","FY2023–25")]:
        s=v[v.FY==year].set_index("omit_largest");full=s.loc[0]
        ax.bar(x+offset,[full['median'],full.p75,full.average,s.loc[5,'average']],width=.34,label=label,color=color)
    ax.set_xticks(x,["Median","75th percentile","Mean","Mean excluding\ntop five families"])
    ax.set_ylabel("Million 2025 USD");ax.legend(frameon=False)
    save(fig,"03_real_distribution")

if __name__=="__main__":
    scope_results()
    tails_and_families()
    displays()
    grid()
