from pathlib import Path
import pandas as pd
from matplotlib import pyplot as plt
from matplotlib.ticker import PercentFormatter
E=Path(__file__).resolve().parent
r=pd.read_csv(E/'benchmark_results.csv');sel=r.loc[r.selected].iloc[0]
fig,ax=plt.subplots(figsize=(7.3,4.3));ax.fill_between([0,.10],.85,1.01,color='#e9e9e9');ax.axvline(.10,color='0.35',ls='--',lw=.9);ax.axhline(.85,color='0.35',ls='--',lw=.9)
ax.scatter(r.val_fpr,r.val_tpr,marker='o',facecolors='none',edgecolors='0.25',label='Validation (15 profiles)');ax.scatter(r.test_fpr,r.test_tpr,marker='x',c='0.15',label='Held-out test (15 profiles)')
ax.scatter([sel.val_fpr,sel.test_fpr],[sel.val_tpr,sel.test_tpr],marker='D',s=48,c='#005a70',label='Selected profile');ax.annotate('',xy=(sel.test_fpr,sel.test_tpr),xytext=(sel.val_fpr,sel.val_tpr),arrowprops={'arrowstyle':'->','color':'#005a70','lw':1.2});ax.text(.006,.985,'Target region: above 85%, left of 10%',fontsize=8,va='top');ax.set_xlim(0,.32);ax.set_ylim(.56,1.005);ax.xaxis.set_major_formatter(PercentFormatter(1));ax.yaxis.set_major_formatter(PercentFormatter(1));ax.set_xlabel('False-positive rate');ax.set_ylabel('Attack recall');ax.legend(loc='lower right',fontsize=8,frameon=False);ax.spines[['top','right']].set_visible(False);fig.tight_layout();fp=E/'figure6_network_benchmark.png';fig.savefig(fp,dpi=350);plt.close(fig)
