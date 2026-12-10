from pathlib import Path
import json
import pandas as pd, numpy as np, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.enum.style import WD_STYLE_TYPE
pkg=Path(__file__).resolve().parent; t=pd.read_csv(pkg/'trials.csv'); s=pd.read_csv(pkg/'sensitivity.csv'); l=pd.read_csv(pkg/'lifecycle.csv'); a=pd.read_csv(pkg/'anchors.csv'); sm=pd.read_csv(pkg/'summary.csv'); cases=json.loads((pkg/'scenarios.json').read_text()); figs=pkg/'figures';figs.mkdir(exist_ok=True)
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'axes.spines.top':False,'axes.spines.right':False,'figure.facecolor':'white'})
# Figure 1: decision process
fig,ax=plt.subplots(figsize=(7,5.4));ax.set(xlim=(0,10),ylim=(0,10));ax.axis('off')
def box(x,y,w,h,text):
 p=FancyBboxPatch((x,y),w,h,boxstyle='round,pad=.08',fc='#f4f4f4',ec='#222222',lw=1.2);ax.add_patch(p);ax.text(x+w/2,y+h/2,text,ha='center',va='center',fontsize=9.1,wrap=True)
def arrow(x,y,u,v):ax.annotate('',xy=(u,v),xytext=(x,y),arrowprops=dict(arrowstyle='->',lw=1.2,color='#333333'))
box(.5,8.4,9,1.05,'1. Define purpose, population, legal authorization and expiry');box(.5,6.8,9,1.05,'2. Catalogue telemetry grades and retention;\nestimate evidence and exposure');box(.5,5.2,9,1.05,'3. Filter prohibited configurations and mandatory audit constraints');box(.5,3.6,9,1.05,'4. Apply detection and forensic floors under bounded uncertainty');box(.5,1.7,4.2,1.25,'Feasible: minimize exposure,\nrecord rationale, obtain approval');box(5.3,1.7,4.2,1.25,'Infeasible: report conflict,\nredesign or escalate; no waiver');box(.5,.12,9,1,'5. Implement, verify and reassess at expiry;\nmanage retained cohorts separately')
for y in (8.4,6.8,5.2):arrow(5,y,5,y-.5)
arrow(5,3.6,2.6,2.95);arrow(5,3.6,7.4,2.95);arrow(2.6,1.7,2.6,1.12);arrow(7.4,1.7,7.4,1.12)
fig.savefig(figs/'01_framework.png',dpi=600,bbox_inches='tight');plt.close(fig)
# Figure 2 all trial outcome fractions
fig,ax=plt.subplots(figsize=(7,3.5));names=['Robust PCMF','Nominal PCMF','Security-first','Soft tradeoff','Fixed baseline'];x=np.arange(5);N=2880
ax.bar(x-.24,sm.returned/N*100,.24,label='Returned',color='#777777');ax.bar(x,sm.bounded_pass/N*100,.24,label='Bounded pass',color='#36637c');ax.bar(x+.24,sm.stress_pass/N*100,.24,label='Stress pass',color='#bf8c4b');ax.set_xticks(x,names,rotation=15,ha='right');ax.set_ylabel('All trials (%)');ax.set_ylim(0,112);ax.legend(ncol=3,loc='upper center',frameon=False);ax.grid(axis='y',alpha=.2);fig.tight_layout();fig.savefig(figs/'02_outcomes.png',dpi=600);plt.close(fig)
# Figure 3 matched exposure (same robust-feasible set)
fig,ax=plt.subplots(figsize=(7,3.4));ax.barh(names[::-1],sm.matched_mean_exposure[::-1],color='#5c7585');ax.set_xlabel('Mean modeled exposure (points)');ax.grid(axis='x',alpha=.2);ax.set_xlim(0,500)
for i,v in enumerate(sm.matched_mean_exposure[::-1]):ax.text(v+5,i,f'{v:.1f}',va='center',fontsize=9)
fig.tight_layout();fig.savefig(figs/'03_exposure.png',dpi=600);plt.close(fig)
# Figure 4 sensitivity and figure 5 cohort lifecycle
fig,ax=plt.subplots(figsize=(6.8,3.2));ss=s.groupby('bound').returned.sum();ax.plot(ss.index,ss.values,marker='o',color='#365e75');ax.set(ylim=(0,25),xlabel='Assumed lower utility multiplier',ylabel='Feasible anchor cases (of 24)',xticks=ss.index,yticks=[0,6,12,18,24]);ax.grid(alpha=.2);fig.tight_layout();fig.savefig(figs/'04_sensitivity.png',dpi=600);plt.close(fig)
ll=l[l['case']=='Phishing / standard'];fig,ax=plt.subplots(figsize=(6.8,3.4));ax.axvspan(7,10,color='#eeeeee',label='Elevated period');ax.plot(ll.day,ll.new_collection_points,marker='o',label='New collection per day',color='#365e75');ax.plot(ll.day,ll.active_inventory_points,marker='s',label='Retained inventory',color='#9b6a35');ax.axvline(10,ls='--',c='#555555');ax.set(xlabel='Day',ylabel='Modeled inventory / collection points',xticks=[0,3,7,10,13,16]);ax.legend(frameon=False,loc='upper left');ax.grid(alpha=.2);fig.tight_layout();fig.savefig(figs/'05_lifecycle.png',dpi=600);plt.close(fig)
