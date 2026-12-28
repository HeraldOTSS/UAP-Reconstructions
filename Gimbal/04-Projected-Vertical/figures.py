"""Run after verify.py --out run. Expects the replay directory as the first argument."""
import sys
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
root=Path(sys.argv[1])
t=pd.read_csv(root/'gimbal/pan.csv')
ink='#19324A'
teal='#00756F'
rust='#AB4821'
blue='#4667A0'
gray='#53677A'
plt.rcParams.update({'text.color':ink,'font.size':10,'axes.labelcolor':ink,'xtick.color':gray,'ytick.color':gray})
def chart(height=2.35):
    fig,ax=plt.subplots(figsize=(7,height))
    ax.spines[:].set_visible(False)
    ax.grid(axis='y',color='#DDE4E7')
    ax.tick_params(length=0,pad=6)
    return fig,ax
def save(fig,name):
    fig.tight_layout(pad=.45)
    fig.savefig(root/(name+'.png'),dpi=220)
    plt.close(fig)
fig,ax=chart(2.35)
x=np.linspace(0,90,181)
y=np.degrees(np.arctan(np.tan(np.radians(30))*np.cos(np.radians(x))))
ax.axhline(30,color=rust,ls='--',lw=2)
ax.plot(x,y,color=teal,lw=2.7)
ax.text(86,32,'Bank alone',color=rust,ha='right',weight='bold')
ax.text(52,12,'Projected vertical',color=teal,ha='center',weight='bold')
ax.scatter([0,60,90],y[[0,120,180]],color=teal,zorder=4)
ax.set(xlim=(-2,92),ylim=(-1,37),xticks=[0,30,60,90],yticks=[0,10,20,30],ylabel='Image tilt (°)',xlabel='Look angle away from the nose (°)')
save(fig,'look')
fig,ax=chart(2.55)
for k,label,color,dy,style in [('additive','Bank + pitch',rust,0,'-'),('bank','Bank alone',gray,0,'-'),('horizon','Horizon Angle',blue,.017,'--'),('projection','Projected vertical',teal,-.018,'-')]:
    a=t[t.rule==k]
    ax.plot(a.frame,a.drop_deg,c=color,lw=2,ls=style)
    ax.text(1055,a.drop_deg.iloc[-1]+dy,label,color=color,va='center',weight='bold',fontsize=9)
ax.set(xlim=(0,1430),ylim=(.39,-.025),xticks=[0,200,400,600,800,1030],yticks=[0,.1,.2,.3],xlabel='Gimbal frame',ylabel='Apparent drop (°)')
save(fig,'panorama')
fig,ax=chart(2.25)
for file,key,label,col,style in [('sea_raw','proj','PV, raw',teal,'-'),('sea_raw','observed','Texture, raw',ink,'-'),('sea_trial','observed','Texture, trial',rust,'--')]:
    d=pd.read_csv(root/'controls'/(file+'.csv')).query('948<=frame<1028')
    y=np.r_[0,d[key].cumsum()]
    ax.plot(np.r_[948,d.frame+4],y,color=col,lw=2.2,ls=style)
    ax.text(1030,y[-1],label,va='center',color=col,weight='bold',fontsize=9)
ax.set(xlim=(948,1060),xticks=[948,968,988,1008,1028],ylim=(-1,7.5),yticks=[0,2,4,6],ylabel='Rotation (°)',xlabel='GoFast frame')
save(fig,'late')

# Compare pooled RMS within consecutive time windows. Exclude boundary crossings.
blocks=pd.read_csv(root/'gimbal/blocks.csv').query("length==100 and kind=='inside'")
fig,ax=chart(2.42)
delta=blocks.Additive-blocks.Projected
colors=[teal if v>0 else rust for v in delta]
bars=ax.bar(range(len(blocks)),delta,width=.68,color=colors)
ax.axhline(0,color=ink,lw=.9)
ax.set_axisbelow(True)
for bar,v in zip(bars,delta):
    ax.text(bar.get_x()+bar.get_width()/2,v+(.003 if v>0 else -.003),
            (f'{v:+.4f}' if abs(v)<.0005 else f'{v:+.3f}').replace('-','−'),ha='center',va='bottom' if v>0 else 'top',
            color=bar.get_facecolor(),fontsize=8.5,weight='bold')
ax.set(xticks=range(len(blocks)),xticklabels=blocks.start,ylim=(-.021,.088),
       yticks=[0,.02,.04,.06,.08],xlabel='First frame of each interval',ylabel='Additive RMS − PV RMS (px)')
save(fig,'advantage')
