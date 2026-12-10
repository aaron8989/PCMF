"""Synthetic PCMF v2. Requires NumPy; no network or production data."""
import numpy as np, csv, json, hashlib, platform
from itertools import product
from pathlib import Path
OUT=Path(__file__).resolve().parent; SEED=20261209; N=120; TOL=1e-10
OPTIONS=[(0,0)]+[(g,r) for g in (1,2,3) for r in (7,30,90,365)]
X=np.array(list(product(OPTIONS,repeat=4))); G=X[:,:,0]; R=X[:,:,1]
# Identity, endpoint, network, communications; atoms: authentication, execution, session, message, file, privilege, transfer, configuration.
M=np.array([[1,.12,.4,.12,.15,.92,.15,.78],[.52,1,.52,.16,1,.83,.7,.94],[.35,.15,1,.12,.15,.15,1,.35],[.37,.12,.34,1,.42,.13,.65,.12]])
Q=np.array([0,.52,.80,1.]); P=np.array([0,1,3,8.]); S=np.array([1,2,2,5.]); CAP=M[None,:,:]*Q[G][:,:,None]; DET=CAP.max(1); BASE=P[G]*S
FAMILIES=[('Identity compromise',[5,1,2,0,0,3,1,1],.65,.60,30,[3,2,3,1],1,30),('Phishing',[3,2,1,5,1,1,1,0],.65,.58,30,[3,3,2,3],1,30),('Ransomware',[1,5,2,0,4,2,2,2],.68,.62,90,[2,3,3,1],1,30),('Insider exfiltration',[1,1,2,2,4,1,5,0],.67,.61,90,[2,3,3,3],1,30),('Payment audit',[4,1,1,0,1,3,1,3],.65,.62,365,[3,2,2,1],2,365),('Remote access',[4,2,4,0,1,2,2,1],.64,.57,30,[3,3,3,1],1,30),('Cloud control abuse',[3,1,1,0,2,4,2,5],.65,.60,90,[3,3,3,1],1,30),('Communications conflict',[0,0,0,8,0,0,0,0],.76,.72,30,[2,2,2,3],1,30)]
CASES=[]
for fam,w,d,f,h,cap,ag,ar in FAMILIES:
 for variant in ['standard','restricted','high demand']:
  c=cap.copy(); dd=d; ff=f; hh=h
  if variant=='restricted':c[3]=0;c[1]=min(c[1],2)
  if variant=='high demand':dd+=.08;ff+=.07;hh=min(365,h*3)
  CASES.append(dict(name=fam+' / '+variant,family=fam,variant=variant,w=w,d=dd,f=ff,h=hh,cap=c,ag=ag,ar=ar))
METHODS=['PCMF robust','PCMF nominal','security-first','soft tradeoff','fixed baseline']
def prep(c):
 ix=np.flatnonzero((G[:,0]>=c['ag'])&(R[:,0]>=c['ar'])&(G<=np.array(c['cap'])).all(1)); ages=np.array([7,30,90,365]); aw=np.exp(-ages/c['h']);aw/=aw.sum()
 fs=sum(a*(CAP[ix]*(R[ix]>=age)[:,:,None]).max(1) for a,age in zip(aw,ages));return ix,DET[ix],fs

def dot(a,b):return (a*b).sum(axis=1)
def solve(pre,w,fw,cost,d,f,bound,shock_in,shock_out,link=.15):
 ix,D,F=pre;w=np.array(w)/sum(w);fw=np.array(fw)/sum(fw);z=BASE[ix]*cost;ret=R[ix]/30
 E=(z*ret).sum(1)+link*np.minimum(z[:,0],z[:,1])*np.minimum(ret[:,0],ret[:,1]);dn=dot(D,w);fn=dot(F,fw)
 ok=(dn>=d-TOL)&(fn>=f-TOL);rok=(dn*bound>=d-TOL)&(fn*bound>=f-TOL)
 def least(mask):
  i=np.flatnonzero(mask);return int(i[np.argmin(E[i])]) if len(i) else None
 def best(score):return int(np.lexsort((ix,E,-score))[0]) if len(ix) else None
 fixed=np.abs(G[ix]-1).sum(1)+np.abs(R[ix]-30).sum(1)/365
 choices=[least(rok),least(ok),best(np.minimum(dn,fn)),best(np.minimum(dn,fn)-.005*E),best(-fixed)]
 results=[]
 for method,k in zip(METHODS,choices):
  a=dict(method=method,returned=int(k is not None),nominal_feasible=int(ok.any()),robust_feasible=int(rok.any()))
  if k is None:a.update(nominal_ok='',robust_ok='',bounded_ok='',stress_ok='',exposure='',detection='',forensic='',profile='')
  else:
   def passes(s):return int(dot(D[k:k+1],w*s)[0]>=d-TOL and dot(F[k:k+1],fw*s)[0]>=f-TOL)
   a.update(nominal_ok=int(ok[k]),robust_ok=int(rok[k]),bounded_ok=passes(shock_in),stress_ok=passes(shock_out),exposure=float(E[k]),detection=float(dn[k]),forensic=float(fn[k]),profile='|'.join('%d:%d'%tuple(t) for t in X[ix[k]]))
  results.append(a)
 return results

def write(name,rows):
 with (OUT/name).open('w',newline='',encoding='utf-8') as f:
  wr=csv.DictWriter(f,fieldnames=list(rows[0]));wr.writeheader();wr.writerows(rows)
def main():
 rng=np.random.default_rng(SEED);trials=[];sens=[];lifecycle=[];anchors=[]
 for c in CASES:
  pre=prep(c);w=np.array(c['w'],float);fw=w.copy();fw[[4,5,7]]*=1.3
  for j in range(N):
   ww=w*rng.uniform(.7,1.3,8);vv=fw*rng.uniform(.7,1.3,8);cost=rng.uniform(.5,1.5,4);d=np.clip(c['d']+rng.uniform(-.07,.07),0,1);f=np.clip(c['f']+rng.uniform(-.07,.07),0,1);link=rng.uniform(0,.4);bounded=rng.uniform(.8,1.,8);stress=rng.uniform(.55,1.,8)
   for row in solve(pre,ww,vv,cost,d,f,.8,bounded,stress,link):trials.append(dict(case=c['name'],trial=j,d_floor=d,f_floor=f,weight_detection='|'.join(map(str,ww)),weight_forensic='|'.join(map(str,vv)),cost='|'.join(map(str,cost)),link=link,bounded_shock='|'.join(map(str,bounded)),stress_shock='|'.join(map(str,stress)),**row))
  for b in (.65,.70,.80,.90,1.):
   row=solve(pre,w,fw,np.ones(4),c['d'],c['f'],b,np.full(8,.8),np.full(8,.65))[0];sens.append(dict(case=c['name'],bound=b,**row))
   if b==.8:anchors.append(dict(case=c['name'],**row))
  # prospective phase decisions; daily cohort accounting; no retroactive deletion or legal holds.
  cohorts=[];day=0
  for phase,days,d,f,caps in [('routine',7,.45,.35,np.minimum([2,2,2,1],c['cap']).tolist()),('elevated',3,c['d'],c['f'],c['cap']),('expired',7,.45,.35,np.minimum([2,2,2,1],c['cap']).tolist())]:
   cc={**c,'cap':caps};rr=solve(prep(cc),w,fw,np.ones(4),d,f,.8,np.full(8,.8),np.full(8,.65))[0]
   for _ in range(days):
    cohorts=[z for z in cohorts if z[0]>day];new=0.
    if rr['returned']:
     for i,pair in enumerate(rr['profile'].split('|')):
      g,r=map(int,pair.split(':'))
      if g: val=float(S[i]*P[g]);cohorts.append((day+r,val));new+=val
    lifecycle.append(dict(case=c['name'],day=day,phase=phase,returned=rr['returned'],profile=rr['profile'],new_collection_points=new,active_inventory_points=sum(z[1] for z in cohorts)));day+=1
 write('trials.csv',trials);write('sensitivity.csv',sens);write('anchors.csv',anchors);write('lifecycle.csv',lifecycle);(OUT/'scenarios.json').write_text(json.dumps(CASES,indent=2),encoding='utf-8')
 summary=[]
 for m in METHODS:
  rows=[r for r in trials if r['method']==m];ret=[r for r in rows if r['returned']];matched=[r for r in ret if r['robust_feasible']]
  summary.append(dict(method=m,trials=len(rows),returned=len(ret),nominal_pass=sum(r['nominal_ok'] for r in ret),robust_pass=sum(r['robust_ok'] for r in ret),bounded_pass=sum(r['bounded_ok'] for r in ret),stress_pass=sum(r['stress_ok'] for r in ret),matched_n=len(matched),matched_mean_exposure=round(float(np.mean([r['exposure'] for r in matched])),5) if matched else None))
 write('summary.csv',summary)
 rob=[r for r in trials if r['method']==METHODS[0]];nom=[r for r in trials if r['method']==METHODS[1]]
 assert len(rob)==24*N and len(X)==28561
 assert all(r['returned']==r['robust_feasible'] and (not r['returned'] or r['bounded_ok']) for r in rob)
 assert all(not a['returned'] or (b['returned'] and a['exposure']>=b['exposure']-1e-8) for a,b in zip(rob,nom))
 assert all(not r['returned'] or all(int(p.split(':')[0])<=int(cap) for p,cap in zip(r['profile'].split('|'),(np.minimum([2,2,2,1],next(c['cap'] for c in CASES if c['name']==r['case'])) if r['phase']!='elevated' else next(c['cap'] for c in CASES if c['name']==r['case'])))) for r in lifecycle)
 for c in CASES:
  r=[v for v in sens if v['case']==c['name']]; assert all(not a['returned'] or b['returned'] for a,b in zip(r,r[1:])); assert all(not a['returned'] or a['exposure']>=b['exposure']-1e-8 for a,b in zip(r,r[1:]))
 (OUT/'run_manifest.json').write_text(json.dumps(dict(seed=SEED,trials_per_case=N,profiles=len(X),numpy=np.__version__,python=platform.python_version(),sha256={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in [OUT/n for n in ('trials.csv','summary.csv','anchors.csv','sensitivity.csv','lifecycle.csv')]},checks='PASS'),indent=2))
 print(json.dumps(summary,indent=2))
if __name__=='__main__':main()
