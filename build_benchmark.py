from pathlib import Path
import json, csv, random, statistics
ROOT=Path(__file__).parent
fees=[310,322,336,351,365,378,390,401,412,424,438,448,462,471,480,489,498,505,510,512,519,526,540,610]
records=[]
for i,f in enumerate(fees,1):
 records.append(dict(id=f'NY-SB-{i:03d}',jurisdiction='NY',matter_type='Series B preferred financing',agreement='SPA',fees_k=f,closed=True,fee_bucket='250-750',complexity='high',source='SYNTHETIC'))
for i,f in enumerate([1450,1950],25):
 records.append(dict(id=f'NY-SB-{i:03d}',jurisdiction='NY',matter_type='Series B preferred financing',agreement='SPA',fees_k=f,closed=True,fee_bucket='250-750',complexity='high',source='SYNTHETIC'))
for i,f in enumerate([480,520,450],27):
 records.append(dict(id=f'NY-SB-{i:03d}',jurisdiction='NY',matter_type='Series B preferred financing',agreement='SPA',fees_k=f,closed=False,fee_bucket='250-750',complexity='high',source='SYNTHETIC'))
for i,(j,t,a,f,b) in enumerate([('CA','Series B preferred financing','SPA',455,'250-750'),('NY','LLC equity financing','LLC A&R',420,'250-750'),('NY','Series A financing','SPA',360,'250-750'),('NY','Asset purchase','APA',390,'250-750'),('NY','Series B preferred financing','SPA',900,'750-1250')],30):
 records.append(dict(id=f'EX-{i:03d}',jurisdiction=j,matter_type=t,agreement=a,fees_k=f,closed=True,fee_bucket=b,complexity='high',source='SYNTHETIC'))

def quantile(vals,p):
 vals=sorted(vals); pos=(len(vals)-1)*p; lo=int(pos); hi=min(lo+1,len(vals)-1); return vals[lo]+(vals[hi]-vals[lo])*(pos-lo)
def pct(vals,f):
 if not vals: return None
 c=sum(v<=f for v in vals)
 if len(vals)==1: return 50 if f==vals[0] else (100 if f>vals[0] else 0)
 return max(0,min(100,round((c-1)/(len(vals)-1)*100)))
def analyze(alljur=False,includeoutliers=False):
 base=[r for r in records if r['fee_bucket']=='250-750' and r['agreement']=='SPA' and r['matter_type']=='Series B preferred financing' and (alljur or r['jurisdiction']=='NY')]
 candidates=[r for r in base if r['closed']]
 q1=quantile([r['fees_k'] for r in candidates],.25); q3=quantile([r['fees_k'] for r in candidates],.75); iqr=q3-q1
 outliers=[r for r in candidates if includeoutliers==False and (r['fees_k']<q1-1.5*iqr or r['fees_k']>q3+1.5*iqr)]
 matched=[r for r in candidates if r not in outliers]
 vals=[r['fees_k'] for r in matched]; rng=random.Random(73021); n=len(vals); p83=[]; p70=[]; med=[]
 for _ in range(3000):
  sample=[rng.choice(vals) for _ in range(n)]
  med.append(statistics.median(sample)); p83.append(pct(sample,512)); p70.append(pct(sample,498))
 def ci(a): return [quantile(a,.025),quantile(a,.975)]
 return dict(matched_ids=[r['id'] for r in matched],n=n,excluded_open=sum(not r['closed'] for r in base),excluded_outlier_ids=[r['id'] for r in outliers],excluded_outside=len(records)-len(base),median_k=statistics.median(vals),p25_k=quantile(vals,.25),p75_k=quantile(vals,.75),iqr_k=iqr,lower_fence=q1-1.5*iqr,upper_fence=q3+1.5*iqr,p83=pct(vals,512),p70=pct(vals,498),p83_ci95=ci(p83),p70_ci95=ci(p70),median_ci95=ci(med),delta512=round((512/statistics.median(vals)-1)*100,1),delta498=round((498/statistics.median(vals)-1)*100,1),matching={'jurisdiction':'ALL' if alljur else 'NY','matter_type':'Series B preferred financing','agreement':'SPA','fee_bucket':'250-750','include_outliers':includeoutliers},bootstrap_draws=3000,source='SYNTHETIC',provisional=True)
summary=dict(version='2026-12-15-synthetic-v1',disclaimer='Illustrative synthetic closed-matter cohort. Not measured market data, not billing evidence, not legal advice.',records_total=len(records),default=analyze(),all_jurisdictions=analyze(True),include_outliers=analyze(False,True))
(ROOT/'benchmark-data.js').write_text('window.MeridianBenchmarkData = '+json.dumps({'version':summary['version'],'disclaimer':summary['disclaimer'],'records':records,'summary':summary},ensure_ascii=False,indent=2)+';\n')
(ROOT/'benchmark-data.json').write_text(json.dumps({'version':summary['version'],'disclaimer':summary['disclaimer'],'records':records},ensure_ascii=False,indent=2)+'\n')
(ROOT/'benchmark-summary.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2)+'\n')
with (ROOT/'benchmark-data.csv').open('w',newline='') as f:
 w=csv.DictWriter(f,fieldnames=list(records[0]));w.writeheader();w.writerows(records)
print(json.dumps(summary['default'],indent=2))
print(json.dumps({'all_jurisdictions':summary['all_jurisdictions'],'include_outliers':summary['include_outliers']},indent=2))
