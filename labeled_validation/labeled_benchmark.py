"""Offline evaluation of supplied SILRAD and evaluated LMD CSV; no execution of archive contents."""
import argparse, pathlib, zipfile, io, hashlib, json, platform
import numpy as np, pandas as pd, sklearn
from sklearn.model_selection import GroupShuffleSplit
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.metrics import confusion_matrix, average_precision_score, roc_auc_score
from threadpoolctl import threadpool_limits
P=pathlib.Path(__file__).resolve().parent
ap=argparse.ArgumentParser();ap.add_argument('silrad');ap.add_argument('lmd_csv');ap.add_argument('apt');a=ap.parse_args()
seed=20261209; results=[]; audit={}; profiles=[]
def metric(y,p):
 tn,fp,fn,tp=confusion_matrix(y,p>=.5,labels=[0,1]).ravel();return dict(tn=int(tn),fp=int(fp),fn=int(fn),tp=int(tp),recall=tp/(tp+fn),fpr=fp/(fp+tn),precision=tp/max(1,tp+fp),f1=2*tp/max(1,2*tp+fp+fn),ap=average_precision_score(y,p),auc=roc_auc_score(y,p))
def evaluate(name,xtr,ytr,xv,yv,xt,yt,groups):
 from itertools import combinations
 local=[]
 for n in range(1,len(groups)+1):
  for keys in combinations(groups,n):
   fs=sum([groups[k] for k in keys],[]); label='+'.join(keys)
   # Equal class total weights; fixed 0.5 decision threshold, not optimized against holdout.
   weights=np.where(ytr==1,len(ytr)/(2*ytr.sum()),len(ytr)/(2*(len(ytr)-ytr.sum())))
   model=HistGradientBoostingClassifier(max_iter=75,max_leaf_nodes=15,learning_rate=.1,random_state=seed,early_stopping=False)
   with threadpool_limits(limits=4):
    model.fit(xtr[fs].astype('float32'),ytr,sample_weight=weights)
    pv=model.predict_proba(xv[fs].astype('float32'))[:,1]; pt=model.predict_proba(xt[fs].astype('float32'))[:,1]
   v=metric(yv,pv);t=metric(yt,pt);r=dict(dataset=name,profile=label,features=len(fs),validation_pass=bool(v['recall']>=.85 and v['fpr']<=.10),test_pass=bool(t['recall']>=.85 and t['fpr']<=.10),**{'val_'+k:z for k,z in v.items()},**{'test_'+k:z for k,z in t.items()});local.append(r);profiles.append(dict(dataset=name,profile=label,fields=';'.join(fs)));print(name,label,r['val_recall'],r['val_fpr'],r['test_recall'],r['test_fpr'],flush=True)
 eligible=[r for r in local if r['validation_pass']]; selected=min(eligible,key=lambda r:(r['features'],-r['val_recall'],r['profile'])) if eligible else None
 for r in local:r['selected_on_validation']=r is selected
 results.extend(local);audit[name]['selected']=selected['profile'] if selected else None
z=zipfile.ZipFile(a.silrad);member=next(x for x in z.namelist() if x.endswith('.zip'));q=zipfile.ZipFile(io.BytesIO(z.read(member)));tr=pd.read_csv(q.open('fasttext-trainmodel.csv'));te=pd.read_csv(q.open('fasttext-testmodel.csv'))
full=pd.read_csv(q.open('fasttext-all-nofamily.csv')); y='class'; h1=pd.util.hash_pandas_object(tr.drop(columns=y),index=False);h2=pd.util.hash_pandas_object(te.drop(columns=y),index=False); overlap=h2.isin(h1); keep=~overlap;te2=te.loc[keep].reset_index(drop=True)
idx,v=next(GroupShuffleSplit(n_splits=1,test_size=.25,random_state=seed).split(tr,tr[y],h1));t=tr.iloc[idx];val=tr.iloc[v]
audit['SILRAD']={'source_train':len(tr),'source_test':len(te),'all_rows':len(full),'all_labels':full[y].value_counts().to_dict(),'train_labels':tr[y].value_counts().to_dict(),'test_labels':te[y].value_counts().to_dict(),'overlap_removed':int(overlap.sum()),'overlap_labels':te.loc[overlap,y].value_counts().to_dict(),'fit_labels':t[y].value_counts().to_dict(),'validation_labels':val[y].value_counts().to_dict(),'holdout_labels':te2[y].value_counts().to_dict(),'train_exact_duplicates':int(tr.duplicated().sum()),'test_exact_duplicates':int(te.duplicated().sum()),'source_md5':hashlib.md5(pathlib.Path(a.silrad).read_bytes()).hexdigest()}
# Exclude process/session IDs, GUIDs, user fields, and precomputed rule name from every profile; numerical text representations are precomputed by dataset authors.
groups={'event':['event.code','EventType','task','GrantedAccess','IntegrityLevel','IsExecutable','Signed','SignatureStatus'], 'artifact':['Company','Description','Image','ImageLoaded','OriginalFileName','ParentImage','Product','Signature','TargetImage'], 'content':['CallTrace','CommandLine','CurrentDirectory','Details','ParentCommandLine','TargetObject']}
evaluate('SILRAD',t,t[y],val,val[y],te2,te2[y],groups)
# Processed LMD table: normalized/one-hot source features, not raw telemetry; no time or machine identifiers used as predictors.
h=pd.read_csv(a.lmd_csv,nrows=0).columns; event=[i for i in h if i.startswith('EventID')]; net=[i for i in h if i.startswith(('Init_','SrcIpv6_','DstPortName_'))]; years=[i for i in h if i.startswith('SysTimeYear_')]; weeks=[i for i in h if i.startswith('SysTimeWeek_')]; x=pd.read_csv(a.lmd_csv,usecols=['Label']+event+net+years+weeks,dtype='int8'); year=np.array([int(i.split('_')[-1]) for i in years])[x[years].to_numpy().argmax(1)]; week=np.array([int(i.split('_')[-1]) for i in weeks])[x[weeks].to_numpy().argmax(1)]; assert (x[years].sum(1)==1).all() and (x[weeks].sum(1)==1).all(); fit=(year<2022)|((year==2022)&(week<=49)); valid=(year==2022)&(week>=50); test=year==2023; assert (fit|valid|test).all(); audit['LMD']={'rows':len(x),'labels':x.Label.value_counts().to_dict(),'fit_labels':x.loc[fit,'Label'].value_counts().to_dict(),'validation_labels':x.loc[valid,'Label'].value_counts().to_dict(),'holdout_labels':x.loc[test,'Label'].value_counts().to_dict(),'split':'fit through 2022 week 49; validation 2022 weeks 50–52; holdout 2023 weeks 1–2','file_sha256':hashlib.file_digest(open(a.lmd_csv,'rb'),'sha256').hexdigest()}
# deterministic training cap for dominant normal class only; preserve all attack rows; class balancing applied on resulting sample.
tr=x.loc[fit]; normals=tr[tr.Label==0]; cap=min(100000,len(normals)); tr=pd.concat([normals.sample(cap,random_state=seed),tr[tr.Label!=0]]);va=x.loc[valid];ts=x.loc[test];audit['LMD']['actual_fit_labels']=tr.Label.value_counts().to_dict();evaluate('LMD',tr,(tr.Label!=0).astype(int),va,(va.Label!=0).astype(int),ts,(ts.Label!=0).astype(int),{'event':event,'network':net})
# APT mapping audit, not binary classification. All source partitions included once in mapping.
z=zipfile.ZipFile(a.apt); nm=next(i for i in z.namelist() if i.endswith('log_to_scenario_mapping.csv')); m=pd.read_csv(z.open(nm),usecols=['Source_CSV','Row_Index','Agent_Name','Attribution_Strength','Derived_Label']);audit['APT']={'rows':len(m),'source_partitions':int(m.Source_CSV.nunique()),'duplicate_source_keys':int(m.duplicated(['Source_CSV','Row_Index']).sum()),'attribution':m.Attribution_Strength.value_counts(dropna=False).to_dict(),'derived_label':m.Derived_Label.fillna('NA').value_counts().to_dict(),'manager_rows':int((m.Agent_Name=='Maryam').sum())};print(audit['APT'],flush=True)
pd.DataFrame(results).to_csv(P/'labeled_results.csv',index=False);pd.DataFrame(profiles).to_csv(P/'profiles.csv',index=False);(P/'audit.json').write_text(json.dumps(audit,indent=2,default=lambda x:int(x) if isinstance(x,np.integer) else str(x)));(P/'versions.json').write_text(json.dumps({'python':platform.python_version(),'numpy':np.__version__,'pandas':pd.__version__,'sklearn':sklearn.__version__},indent=2))
