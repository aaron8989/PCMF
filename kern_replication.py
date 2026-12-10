"""Reconstruct Kern et al. (2024) section 6.3, Tables 4–6, Eqs 1–5.
DOI 10.1016/j.cose.2024.103844. Historical published inputs, not current vendor prices or coverage.
"""
from itertools import combinations
from pathlib import Path
from compare_methods import dump
# Table 6: technique ID, weight, relevance, tools (only covered entries needed for Eq. 5).
T=[('T1566',51,2,'MDO'),('T1110',38,1,'MEMS ME AS ESS'),('T1078',38,2,'AS ESS'),('T1114',16,2,'AS ESS'),('T1087',12,1,'MEMS ME'),('T1098',10,2,'MEMS ME ESS'),('T1080',10,2,'ESS'),('T1069',9,1,'MEMS ME ESS'),('T1213',8,2,'AS'),('T1499',4,1,'AS'),('T1564',3,2,'ESS'),('T1136',2,2,'AS ESS'),('T1534',2,2,'AS'),('T1550',2,1,'MEMS ME ESS'),('T1562',1,2,'ESS'),('T1552',1,2,'AS')]
# Table 5: published prices, complexity, LMM21 fulfillment.
S={'MDO':(2,1,0),'MEMS':(16.4,1,1),'ME':(57,1,1),'AS':(2.46,1,1),'ESS':(109,3,1)}
# Table 4: employees, GB/employee, desired price, price weight, desired complexity, complexity weight, LMM21 weight.
O={'A':(5,10,3,.8,1,.8,0),'B':(50,7,30,.1,2,.3,1),'C':(10,10,15,1,1,1,0)}
C={s:{t for t,w,r,ss in T if s in ss.split()} for s in S};WT={t:w*r for t,w,r,ss in T};den=sum(WT.values())+102+18+2+2;order=sorted(S,key=lambda s:-len(C[s]))
def coverage(combo):return set().union(*(C[s] for s in combo)) if combo else set()
def a(x,y):return min(1,x/y)
def compute(org,combo):
 emp,gb,p,wp,c,wc,wl=O[org];price=sum(S[s][0]*(gb if s=='AS' else 1/emp if s=='ESS' else 1) for s in combo);complexity=max(S[s][1] for s in combo)+(len(combo)-1)/len(S);level=min(1,sum(S[s][2] for s in combo));cover=sum(WT[t] for t in coverage(combo))/den;score=level**wl*a(p,price)**wp*a(c,complexity)**wc*cover
 return price,complexity,level,cover,score
# Published pruning: sorted descending coverage size; prune an inclusion if it adds nothing.
combos=[]
def walk(i,c):
 if i==len(order):
  if c:combos.append(tuple(c))
  return
 walk(i+1,c);s=order[i]
 if C[s]-coverage(c):walk(i+1,[*c,s])
walk(0,[])
rows=[]
for org in O:
 arows=[]
 for combo in combos:
  p,c,l,cov,score=compute(org,combo);arows.append(dict(organization=org,combination='+'.join(sorted(combo)),price_per_employee=p,complexity=c,level=l,weighted_coverage=cov,score=score))
 arows.sort(key=lambda x:(-x['score'],x['combination']))
 for i,r in enumerate(arows):r['rank']=i+1;rows.append(r)
print('ordered solutions',order,'candidate sets',len(combos),'coverage denominator',den)
for r in rows:
 if r['rank']<=3:print(r)
dump('kern_replication_results.csv',rows)
# Comparison on the same published candidate sets; illustrative hard floors,
# historical financial cost is not a measure of privacy exposure.
shared=[]
for org in O:
    candidates=[r for r in rows if r['organization']==org]
    best=candidates[0]
    for floor in (.50,.75,.90):
        eligible=[r for r in candidates if r['weighted_coverage']>=floor and (not O[org][-1] or r['level']==1)]
        pick=min(eligible,key=lambda r:(r['price_per_employee'],r['complexity'],r['combination'])) if eligible else None
        shared.append(dict(organization=org,floor=floor,published_choice=best['combination'],published_coverage=best['weighted_coverage'],published_cost=best['price_per_employee'],published_pass=best in eligible,hard_floor_choice=pick['combination'] if pick else 'infeasible',hard_floor_coverage=pick['weighted_coverage'] if pick else '',hard_floor_cost=pick['price_per_employee'] if pick else ''))
dump('kern_shared_inputs.csv',shared)
