"""External benchmark on the supplied derived NSL-KDD partitions.
Usage: python network_benchmark.py KDDTrain+.txt KDDTest+.txt
Requires pandas, scikit-learn, numpy. Tab-delimited training (43 columns) and derived test (42 columns). Service excluded to avoid label leakage.
"""
import argparse, hashlib, json
from itertools import combinations
from pathlib import Path
import numpy as np, pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.pipeline import make_pipeline
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from sklearn.metrics import recall_score, confusion_matrix

def load(p,expected):
 x=pd.read_csv(p,sep="\t",header=None)
 if x.shape!=(expected,43 if expected==125973 else 42):raise ValueError(f'Unexpected supplied derivative shape: {x.shape}. See input_manifest.csv for exact inputs.')
 if 'normal' not in set(x[41].str.lower()):raise ValueError('Expected normal and attack labels')
 features=x.iloc[:,:41].copy();features.columns=[str(i) for i in range(41)]
 return features,(x[41].str.lower()!='normal').astype(int)

def score(y,p):
 tn,fp,fn,tp=confusion_matrix(y,p,labels=[0,1]).ravel();return dict(tpr=tp/(tp+fn),fpr=fp/(fp+tn),tn=int(tn),fp=int(fp),fn=int(fn),tp=int(tp))

def main():
 p=argparse.ArgumentParser();p.add_argument('train',type=Path);p.add_argument('test',type=Path);a=p.parse_args();X,y=load(a.train,125973);Z,t=load(a.test,22544)
 tr,va=train_test_split(np.arange(len(X)),test_size=.25,stratify=y,random_state=20261209)
 # Feature group partitions from the original KDD feature order; no label/difficulty leakage.
 groups={'basic':[0,1,3,4,5,6,7,8],'content-derived':list(range(9,22)),'time-window':list(range(22,31)),'host-window':list(range(31,41))}
 rows=[];preds={};models={}
 for n in range(1,5):
  for names in combinations(groups,n):
   cols=[c for k in names for c in groups[k]];cat=[str(c) for c in cols if c in (1,2,3)];num=[str(c) for c in cols if c not in (1,2,3)];cols=[str(c) for c in cols]
   pre=ColumnTransformer([('cat',OneHotEncoder(handle_unknown='ignore'),cat),('num',StandardScaler(),num)])
   model=make_pipeline(pre,LogisticRegression(max_iter=1500,class_weight='balanced',random_state=20261209))
   model.fit(X.iloc[tr][cols],y.iloc[tr]);vv=score(y.iloc[va],model.predict(X.iloc[va][cols]));key='+'.join(names);models[key]=(model,cols)
   # Field count is data-collection breadth, not measured privacy risk.
   rows.append(dict(profile=key,fields=len(cols),**{'val_'+k:v for k,v in vv.items()}))
 # Policy is chosen by validation only; test columns never enter the decision.
 eligible=[r for r in rows if r['val_tpr']>=.85 and r['val_fpr']<=.10];chosen=min(eligible,key=lambda r:(r['fields'],-r['val_tpr'],r['profile']),default=None)
 for r in rows:
  model,cols=models[r['profile']];tt=score(t,model.predict(Z[cols]));r.update({'test_'+k:v for k,v in tt.items()});r['selected']=r is chosen
 out=Path(__file__).resolve().parent;pd.DataFrame(rows).to_csv(out/'benchmark_results.csv',index=False)
 (out/'benchmark_manifest.json').write_text(json.dumps(dict(train_sha256=hashlib.sha256(a.train.read_bytes()).hexdigest(),test_sha256=hashlib.sha256(a.test.read_bytes()).hexdigest(),validation_tpr_floor=.85,validation_fpr_ceiling=.10,selected=chosen,train_rows=len(X),test_rows=len(Z),fit_rows=len(tr),validation_rows=len(va),service_excluded=True,notice='Derived test copy, anomalous service Attack4 excluded from both partitions. Network-feature subproblem only; no privacy outcome, retention or multi-stream validation.'),indent=2))
 print(chosen)
if __name__=='__main__':main()
