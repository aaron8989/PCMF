"""Published optimization principles adapted to identical synthetic v2 inputs, not original-paper experiment replications."""
import csv, sys, hashlib, json
from pathlib import Path
import numpy as np
import pcmf_v2 as v
OUT=Path(__file__).resolve().parent; TOL=1e-10
def vec(s):return np.array([float(x) for x in s.split('|')])
def dump(name,rows):
 with (OUT/name).open('w',newline='',encoding='utf-8') as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
def greedy(ix,E,D,F,d,f,c):
 G=v.G[ix];R=v.R[ix];k=int(np.flatnonzero((G==[c['ag'],0,0,0]).all(1)&(R==[c['ar'],0,0,0]).all(1))[0]);score=np.minimum(D/d,1)+np.minimum(F/f,1)
 while D[k]<d-TOL or F[k]<f-TOL:
  cand=np.flatnonzero((((G==G[k])&(R==R[k])).sum(1)==3)&(G>=G[k]).all(1)&(R>=R[k]).all(1)&(score>score[k]+TOL))
  if not len(cand):return None
  ratio=(score[cand]-score[k])/np.maximum(E[cand]-E[k],TOL);k=int(cand[np.lexsort((ix[cand],E[cand],-ratio))[0]])
 return k
def run(path):
 rows=[r for r in csv.DictReader(open(path,encoding='utf-8')) if r['method']=='PCMF robust'];cases={c['name']:c for c in v.CASES};out=[];cache={}
 for r in rows:
  c=cases[r['case']]
  if r['case'] not in cache:cache[r['case']]=v.prep(c)
  ix,D,F=cache[r['case']];w=vec(r['weight_detection']);w/=w.sum();fw=vec(r['weight_forensic']);fw/=fw.sum();cost=vec(r['cost']);link=float(r['link']);d=float(r['d_floor']);f=float(r['f_floor']);z=v.BASE[ix]*cost;ret=v.R[ix]/30;E=(z*ret).sum(1)+link*np.minimum(z[:,0],z[:,1])*np.minimum(ret[:,0],ret[:,1]);a=D*w;b=F*fw;dn=a.sum(1);fn=b.sum(1);sa=np.sort(a,axis=1);sb=np.sort(b,axis=1);box=(.8*dn>=d-TOL)&(.8*fn>=f-TOL)
  def mask(g):return (dn-.2*sa[:,-g:].sum(1)>=d-TOL)&(fn-.2*sb[:,-g:].sum(1)>=f-TOL) if g else (dn>=d-TOL)&(fn>=f-TOL)
  def least(ok):
   x=np.flatnonzero(ok);return int(x[np.argmin(E[x])]) if len(x) else None
  choices=[(f'Budget Gamma={g}',least(mask(g))) for g in (0,2,4,8)];choices.append(('Greedy box cover',greedy(ix,E,.8*dn,.8*fn,d,f,c)));k=choices[3][1];assert (k is not None)==bool(int(r['returned']))
  if k is not None:assert abs(E[k]-float(r['exposure']))<1e-7
  if choices[-1][1] is not None:assert k is not None and E[choices[-1][1]]>=E[k]-TOL
  g2=mask(2);bounded=vec(r['bounded_shock']);stress=vec(r['stress_shock'])
  for method,k in choices:
   out.append(dict(case=r['case'],trial=r['trial'],method=method,returned=int(k is not None),matched_box=int(box.any()),exposure='' if k is None else E[k],box_certificate='' if k is None else int(box[k]),gamma2_certificate='' if k is None else int(g2[k]),bounded_pass='' if k is None else int(a[k]@bounded>=d-TOL and b[k]@bounded>=f-TOL),stress_pass='' if k is None else int(a[k]@stress>=d-TOL and b[k]@stress>=f-TOL)))
 dump('comparison_trials.csv',out);summary=[]
 for m in dict.fromkeys(x['method'] for x in out):
  zz=[x for x in out if x['method']==m];y=[x for x in zz if x['returned']];match=[x for x in y if x['matched_box']];summary.append(dict(method=m,trials=len(zz),returned=len(y),box_certificates=sum(x['box_certificate'] for x in y),gamma2_certificates=sum(x['gamma2_certificate'] for x in y),bounded_pass=sum(x['bounded_pass'] for x in y),stress_pass=sum(x['stress_pass'] for x in y),matched_n=len(match),matched_mean_exposure=round(float(np.mean([x['exposure'] for x in match])),5)))
 dump('comparison_summary.csv',summary);print(*summary,sep='\n');(OUT/'comparison_manifest.json').write_text(json.dumps({'input_sha256':hashlib.sha256(Path(path).read_bytes()).hexdigest(),'numpy':np.__version__,'input_trials':len(rows),'note':'Published principles adapted to common synthetic inputs; no original-paper empirical replication.'},indent=2))
if __name__=='__main__':run(sys.argv[1] if len(sys.argv)>1 else OUT/'trials.csv')
