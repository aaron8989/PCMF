"""External requirements stress test from MITRE ATT&CK strategy log-source tables.
NOT a replay of labeled attack records. Mapping and policy settings are hypotheses.
"""
import csv,json
from pathlib import Path
import numpy as np
import pcmf_v2 as v
from compare_methods import dump
OUT=Path(__file__).resolve().parent
# Each item: DC, summarized log source/channel, stream index, evidence atom, minimum assumed grade.
# Streams identity/control, endpoint, network, communications. Atoms from pcmf_v2.
AUTH=('DC0002','Windows Security 4625',0,0,2)
PROC=('DC0032','Sysmon process creation',1,1,2)
PROCS=('DC0032','Windows Security 4688',1,1,2)
NET=('DC0082','Sysmon connection/DNS events',2,2,2)
CREATE=('DC0039','Sysmon file creation',1,4,2)
ACCESS=('DC0055','Windows Security file access events',1,4,2)
MAIL=('DC0038','M365 unified mail delivery metadata',3,3,2)
DATA=[
 ('DET0551','AN1521','Password guessing', [AUTH]),
 ('DET0455','AN1252','PowerShell monitoring',[PROC,('DC0064','PowerShell command/script events',1,1,3),('DC0034','PowerShell engine metadata',1,1,2),('DC0016','Sysmon module load',1,1,2)]),
 ('DET0397','AN1113','Automated exfiltration',[PROCS,NET]),
 ('DET0190','AN0543','Windows MFA modification',[('DC0066','Windows Security AD policy changes',0,7,2),('DC0029','PowerShell script execution',1,1,3)]),
 ('DET0190','AN0544','Cloud MFA modification',[('DC0038','Azure sign-in policy changes',0,7,2),('DC0010','M365 unified account changes',0,5,2)]),
 ('DET0146','AN0411','Data destruction',[PROC,CREATE,('DC0040','Sysmon file deletion',1,4,2)]),
 ('DET0047','AN0130','Local email collection',[ACCESS,PROC,CREATE,NET]),
 ('DET0289','AN0802','Cloud log modification',[('DC0069','Azure policy audit changes',0,7,2)]),
 ('DET0123','AN0342','Removable-media exfiltration',[PROC,CREATE,ACCESS,('DC0042','Windows System drive creation',1,4,2)]),
 ('DET0236','AN0655','Spearphishing attachments',[MAIL,CREATE,PROC,NET]),
 ('DET0107','AN0298','Spearphishing links',[MAIL,PROCS,NET]),
 ('DET0431','AN1202','Email spoofing',[('DC0038','M365 message trace authentication metadata',3,3,2)])]
CONTEXTS=[('standard',[3,3,3,3],30),('metadata-only',[2,2,2,2],30),('communications prohibited',[3,3,3,0],30),('network prohibited',[3,3,0,3],30),('extended retention',[3,3,3,3],90)]
def run():
 src=[];rows=[];sensitivity=[];absence=[]
 for det,an,name,reqs in DATA:
  for dc,channel,stream,atom,grade in reqs:src.append(dict(strategy=det,analytic=an,case=name,component=dc,source_summary=channel,stream=stream,atom=atom,assumed_grade=grade,url=f'https://attack.mitre.org/detectionstrategies/{det}/',accessed='2026-12-09'))
  for context,cap,days in CONTEXTS:
   w=np.zeros(8);mins=np.zeros(4,int)
   for _,_,s,a,g in reqs:w[a]+=1;mins[s]=max(mins[s],g)
   w/=w.sum();c=dict(ag=1,ar=30,cap=cap,h=days);ix,D,F=v.prep(c);G=v.G[ix];R=v.R[ix];E=(v.BASE[ix]*R/30).sum(1)+.15*np.minimum(v.BASE[ix,0],v.BASE[ix,1])*np.minimum(R[:,0],R[:,1])/30;d=D@w;f=F@w
   # Source availability is assumed within stream, not established. Grade + retention conjunction is strict proxy.
   have=np.stack([(G[:,s]>=g)&(R[:,s]>=days) for _,_,s,a,g in reqs],axis=1);conj=have.all(1);box=(.8*d>=.65-1e-10)&(.8*f>=.5-1e-10)
   def least(mask):k=np.flatnonzero(mask);return int(k[np.argmin(E[k])]) if len(k) else None
   # Exploratory grid of alternative assumed floors; record every cell, not just favorable ones.
   for df in (.55,.60,.65,.70):
    for ff in (.40,.50,.60):
     bb=(.8*d>=df-1e-10)&(.8*f>=ff-1e-10); kk=least(bb&conj); uu=least(bb)
     sensitivity.append(dict(analytic=an,context=context,d_floor=df,f_floor=ff,extended_return=int(kk is not None),v2_return=int(uu is not None),v2_joint=int(uu is not None and conj[uu]),extended_exposure='' if kk is None else float(E[kk])))
   if context=='standard':
    for j,req in enumerate(reqs):
     # Test explicit unavailability of one listed source under a conjunctive policy. No substitute is declared.
     observed=have.copy();observed[:,j]=False;kk=least(box&observed.all(1));assert kk is None
     absence.append(dict(analytic=an,component=req[0],source=req[1],feasible_before=int((box&conj).any()),returned_after_missing_source=int(kk is not None)))
   choices=[('Full authorized',int(np.lexsort((ix,-E))[0])),('Minimum listed-source set',least(conj)),('PCMF v2 nominal',least((d>=.65-1e-10)&(f>=.5-1e-10))),('PCMF v2 robust',least(box)),('PCMF conjunctive robust',least(box&conj))]
   for method,k in choices:
    if method=='PCMF conjunctive robust':assert (k is not None)==bool((box&conj).any())
    rows.append(dict(strategy=det,analytic=an,case=name,context=context,method=method,required_sources=len(reqs),returned=int(k is not None),joint_feasible=int((box&conj).any()),source_proxy_pass='' if k is None else int(conj[k]),source_proxy_count='' if k is None else int(have[k].sum()),box_pass='' if k is None else int(box[k]),joint_pass='' if k is None else int(conj[k] and box[k]),exposure='' if k is None else float(E[k]),profile='' if k is None else '|'.join('%d:%d'%tuple(t) for t in v.X[ix[k]])))
 dump('attack_sensitivity.csv',sensitivity);dump('attack_source_absence.csv',absence);dump('attack_requirements.csv',src);dump('attack_results.csv',rows);summary=[]
 for m in dict.fromkeys(x['method'] for x in rows):
  a=[x for x in rows if x['method']==m];b=[x for x in a if x['returned']];match=[x for x in b if x['joint_feasible']];summary.append(dict(method=m,cases=len(a),returned=len(b),source_proxy_pass=sum(x['source_proxy_pass'] for x in b),box_pass=sum(x['box_pass'] for x in b),joint_pass=sum(x['joint_pass'] for x in b),matched_n=len(match),matched_mean_exposure=round(float(np.mean([x['exposure'] for x in match])),5)))
 dump('attack_summary.csv',summary);print(*summary,sep='\n')
if __name__=='__main__':run()
