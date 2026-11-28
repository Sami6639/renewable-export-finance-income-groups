"""Recreate the three main tables and figures from the frozen analytical ledger."""
from pathlib import Path
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

here = Path(__file__).resolve().parent
a = pd.read_csv(here/'data/analytic.csv')
windows={'2013–15':(2013,2015),'2020–22':(2020,2022),'2023–25':(2023,2025)}
periods={**windows,'2013–25':(2013,2025),**{str(i):(i,i) for i in range(2013,2026)}}
results=[]
profiles={}
means={}
dist=[]
for name,(lo,hi) in periods.items():
    z=a[a.FY.between(lo,hi)]
    k=z[z.income!='?']
    sums=k.groupby('income').USD.sum().reindex(['L','LM','UM','H'],fill_value=0)
    results.append({'Dönem':name,'Kayıt':len(z),'Gözlenen USD':z.USD.sum(),'Sınıflanmış USD':k.USD.sum(),**{s+' USD':v for s,v in sums.items()},**{s+' %':100*v/k.USD.sum() for s,v in sums.items()}})
    if name not in windows: continue
    total=k.groupby('institutionGroup').USD.sum()
    high=k[k.income=='H'].groupby('institutionGroup').USD.sum().reindex(total.index,fill_value=0)
    profiles[name]=(total/total.sum(),high/total)
    k=k[k.USD>0]
    h=k[k.income=='H']; o=k[k.income!='H']
    means[name]=(len(h)/len(k),h.USD.mean()/o.USD.mean())
    for label,sub in [('H',h),('Diğer',o),('Tümü',k)]:
        v=sub.real_m
        dist.append({'Dönem':name,'Grup':label,'Adet':len(v),'Toplam':v.sum(),'Ortalama':v.mean(),'Medyan':v.median(),'Maks':v.max(),**{'P'+str(q):v.quantile(q/100) for q in [10,25,75,90,95]}})
results=pd.DataFrame(results)
dist=pd.DataFrame(dist)
changes=[]; sizes=[]
def share(p,r): return 100*p*r/(1-p+p*r)
for t,u in [('2013–15','2020–22'),('2020–22','2023–25'),('2013–15','2023–25')]:
    w,h=profiles[t]; v,j=profiles[u]; b=w.index.intersection(v.index)
    mix=50*(v[b]-w[b])*(h[b]+j[b]); within=50*(w[b]+v[b])*(j[b]-h[b])
    changes.append({'İlk':t,'Son':u,'H':100*((v*j).sum()-(w*h).sum()),'H bileşim':mix.sum(),'H sağlayıcı içi':within.sum(),'H giriş':100*(v*j)[v.index.difference(w.index)].sum(),'H çıkış':-100*(w*h)[w.index.difference(v.index)].sum(),'Japonya içi':within['Japan'],'Kanada bileşim':mix['Canada']})
    p,r=means[t]; q,s=means[u]; count=(share(q,r)-share(p,r)+share(q,s)-share(p,s))/2
    sizes.append({'İlk':t,'Son':u,'Pay değişimi pp':share(q,s)-share(p,r),'Sayı pp':count,'Tutar pp':share(q,s)-share(p,r)-count})
changes=pd.DataFrame(changes); sizes=pd.DataFrame(sizes)

def export(df, names, filename):
    df.rename(columns=names).to_csv(here/'tables'/filename,index=False,float_format='%.9f')

export(results,{'Dönem':'period','Kayıt':'records','Gözlenen USD':'observed_USD','Sınıflanmış USD':'classified_USD'},'01_recipient_shares.csv')
export(changes,{'İlk':'from','Son':'to','H':'change_pp','H bileşim':'provider_mix_pp','H sağlayıcı içi':'within_provider_pp','H giriş':'entry_pp','H çıkış':'exit_pp','Japonya içi':'Japan_within_pp','Kanada bileşim':'Canada_mix_pp'},'02_provider_decomposition.csv')
export(sizes,{'İlk':'from','Son':'to','Pay değişimi pp':'change_pp','Sayı pp':'count_pp','Tutar pp':'size_pp'},'03_count_size.csv')

plt.rcParams.update({'svg.fonttype':'none','svg.hashsalt':'renewable-export-credit','font.size':10})
def finish(fig,ax,ylabel,file):
    ax.set_ylabel(ylabel)
    ax.spines[['right','top']].set_visible(False)
    fig.tight_layout()
    fig.savefig(here/'figures'/file,metadata={'Date':None})
    plt.close(fig)

fig,ax=plt.subplots(figsize=(7,3.8))
annual=results[results['Dönem'].str.fullmatch(r'[0-9]{4}')]
for group,color in zip(['H','UM','LM','L'],['#1c5973','#a0522d','#418373','#675488']):
    ax.plot(annual['Dönem'].astype(int),annual[group+' %'],label=group,color=color,marker='o',ms=3)
ax.legend(ncol=4,frameon=False);ax.set_xlabel('OCI fiscal year')
finish(fig,ax,'Share of classified support (%)','01_annual_shares.svg')

fig,ax=plt.subplots(figsize=(7,3.8))
periods=['2013–15 to 2020–22','2020–22 to 2023–25']
x=np.arange(2)
for i,(col,label,color) in enumerate([('H bileşim','Provider mix','#1c5973'),('H sağlayıcı içi','Within provider','#a0522d'),('H giriş','Entry','#418373'),('H çıkış','Exit','#675488')]):
    ax.bar(x+(i-1.5)*.16,changes[col].iloc[:2],width=.16,label=label,color=color)
ax.set_xticks(x,periods);ax.axhline(0,color='black',lw=.6);ax.legend(frameon=False,ncol=2)
finish(fig,ax,'Contribution (percentage points)','02_provider_contributions.svg')

fig,ax=plt.subplots(figsize=(7,3.8))
for i,(col,label,color) in enumerate([('Sayı pp','Relative transaction count','#1c5973'),('Tutar pp','Relative mean size','#a0522d')]):
    ax.bar(x+(i-.5)*.28,sizes[col].iloc[:2],width=.28,label=label,color=color)
ax.set_xticks(x,periods);ax.legend(frameon=False)
finish(fig,ax,'Contribution (percentage points)','03_count_size.svg')
