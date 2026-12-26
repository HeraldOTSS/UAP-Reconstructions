"""Rebuild the three Draft 2 charts in rebuilt/ using archived data."""
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import pandas as pd,matplotlib.pyplot as plt,numpy as np
root=Path(__file__).resolve().parent
(root/'rebuilt').mkdir(exist_ok=True)
v=pd.read_csv(root/'data/tilt-jet.csv')
u=pd.read_csv(root/'data/tilt.csv')
z=pd.read_csv(root/'data/navy_levels.csv')
navy='#163C59';rust='#B5461B';jade='#00746B';slate='#536A82'
def plot(name,x,series,ht=3.0):
 f,a=plt.subplots(figsize=(8,ht));f.subplots_adjust(left=.095,right=.724,top=.95,bottom=.22)
 a.set(xlim=(0,34.4),ylim=(.42,-.10),xticks=[0,5,10,15,20,25,30,34],yticks=[0,.1,.2,.3,.4],yticklabels=['0°','0.1°','0.2°','0.3°','0.4°'],xlabel='Seconds into the recording')
 a.spines[:].set_visible(False);a.grid(axis='y',color='#d9e3ea');a.axhline(0,color='#9badba',lw=.8);a.tick_params(length=0,pad=6,colors=navy)
 for y,c,ls,label,pos in series:
  a.plot(x,y,ls,color=c,lw=3.1 if c==navy else 2.4)
  a.annotate(label,(x.iloc[-1],y.iloc[-1]),xytext=(36.5,pos),xycoords='data',textcoords='data',annotation_clip=False,ha='left',va='center',color=c,fontsize=10.6,fontweight='bold',arrowprops=dict(arrowstyle='-',color=c,lw=1.2))
 if name=='timing':
  a.axvline(20.02,ls=':',color=slate,lw=1.6)
  for y,c,t,dy in [(u.fixed_down.iloc[60],rust,'0.013° up',17),(u.bank_down.iloc[60],navy,'0.353° down',-22)]:
   a.scatter([20.02],[y],s=60,c=c,edgecolor='white',zorder=5);a.annotate(t,(20.02,y),xytext=(7,dy),textcoords='offset points',color=c,weight='bold',size=10)
  a.text(20.02,.148,'20 seconds',ha='center',va='center',bbox=dict(facecolor='white',edgecolor='none'),color=slate,weight='bold')
 f.savefig(root/'rebuilt'/(name+'.png'),dpi=250);plt.close(f)
g=[z[z.rule==k].reset_index(drop=True) for k in ('projection','bank','additive')]
assert [round(x['drop'].iloc[-1],3) for x in g]==[.025,.223,.358]
plot('levels',g[0]['index']/29.97,[(g[0]['drop'],jade,'-','Projected up\n0.025°',.022),(g[1]['drop'],slate,'--','Bank alone\n0.223°',.205),(g[2]['drop'],navy,'-','Bank plus pitch\n0.358°',.35)],2.65)
plot('jet',v.seconds,[(v.observed,navy,'-','Video panorama\n0.361° down',.275),(v.simple_bank,rust,'--','Model panorama\n0.366° down',.395),(v.simple_sightline,jade,'-','Model camera\n0.0007° up',.00)],3.3)
plot('timing',u.wmv_zero/29.97,[(u.bank_down,navy,'-','Video panorama\n0.361° down',.39),(u.fixed_down,rust,'--','Nearby prediction\n0.307° down',.25)],3.2)
assert round(u.bank_down.iloc[60]/u.bank_down.iloc[-1]*100)==98
assert np.allclose(v.observed[::2],u.bank_down)
