"""Independent formulation audit from archived trial inputs; no original optimizer imports."""
import json,csv,itertools,math,pathlib,sys
import numpy as np
P=pathlib.Path(sys.argv[1]) if len(sys.argv)>1 else pathlib.Path(__file__).parent/'pcmf_final_supplement'
M=np.array([[1,.12,.4,.12,.15,.92,.15,.78],[.52,1,.52,.16,1,.83,.7,.94],[.35,.15,1,.12,.15,.15,1,.35],[.37,.12,.34,1,.42,.13,.65,.12]])
q=np.array([0,.52,.8,1]);p=np.array([0,1,3,8]);s=np.array([1,2,2,5]);ages=[7,30,90,365]
opts=[(0,0)]+list(itertools.product([1,2,3],ages));parse=lambda x:np.fromstring(x,sep='|')
rows=list(csv.DictReader(open(P/'trials.csv')));results=[]
for c in json.load(open(P/'scenarios.json')):
    lists=[[o for o in opts if o[0]<=cap and (i!=0 or (o[0]>=c['ag'] and o[1]>=c['ar']))] for i,cap in enumerate(c['cap'])]
    choices=list(itertools.product(*lists)); X=np.array(choices); grades=X[:,:,0]; days=X[:,:,1]; n=len(X)
    assert n
    # Build each evidence atom via separately vectorized per-stream maximum reductions.
    D=np.stack([np.maximum.reduce([M[i,k]*q[grades[:,i]] for i in range(4)]) for k in range(8)],axis=1)
    F=np.zeros_like(D); weights=np.array([math.exp(-a/c['h']) for a in ages]);weights/=weights.sum()
    for j,a in enumerate(ages):
        F+=weights[j]*np.stack([np.maximum.reduce([np.where(days[:,i]>=a,M[i,k]*q[grades[:,i]],0) for i in range(4)]) for k in range(8)],axis=1)
    B=p[grades]*s*days/30; J=p[grades]*s
    lookup={x:i for i,x in enumerate(choices)}
    for row in (r for r in rows if r['case']==c['name'] and r['method']=='PCMF robust'):
        w,f,cost=map(parse,(row['weight_detection'],row['weight_forensic'],row['cost']));w/=w.sum();f/=f.sum()
        de=np.einsum('ij,j->i',D,w);fe=np.einsum('ij,j->i',F,f)
        exposure=np.einsum('ij,j->i',B,cost)+float(row['link'])*np.minimum(J[:,0]*cost[0],J[:,1]*cost[1])*np.minimum(days[:,0],days[:,1])/30
        eligible=(de*.8>=float(row['d_floor'])-1e-10)&(fe*.8>=float(row['f_floor'])-1e-10)
        ii=np.flatnonzero(eligible);returned=bool(len(ii));match=returned==bool(int(row['returned']));optimal=match;profile_match=match
        if returned and match:
            k=ii[np.argmin(exposure[ii])];v=float(row['exposure']);saved=tuple(tuple(map(int,o.split(':'))) for o in row['profile'].split('|'));j=lookup[saved]
            optimal=abs(exposure[k]-v)<1e-8 and bool(eligible[j]) and abs(exposure[j]-v)<1e-8
            profile_match=choices[k]==saved
        results.append(dict(case=c['name'],trial=row['trial'],return_agrees=match,optimal_objective_agrees=optimal,profile_agrees=profile_match))
with open(pathlib.Path(__file__).parent/'PCMF_Independent_Optimizer_Check.csv','w',newline='') as f:
    wr=csv.DictWriter(f,fieldnames=list(results[0]));wr.writeheader();wr.writerows(results)
print(len(results),{k:sum(r[k] for r in results) for k in ['return_agrees','optimal_objective_agrees','profile_agrees']})
