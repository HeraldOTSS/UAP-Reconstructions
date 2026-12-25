import fitz,numpy as np,pandas as pd,re
from pathlib import Path
from docx import Document
build=Path(__file__).resolve().parent
doc=fitz.open(build/'Gimbal-Paper-One-Final.pdf')
word=Document(build/'Gimbal-Paper-One-Final.docx')
assert len(doc)==19 and len(word.tables)==13 and len(word.inline_shapes)==7
def load(p):return pd.read_csv('clean/'+p+'.csv')
c=load('corrected/correspondence')
pan=load('corrected/pan_comparison')
e=load('corrected/edge_comparison').set_index('measure')
f=load('compare/comparison').set_index('case')
s=f.loc['smooth-1030-straight']
v=load('joint/seeds')
b=load('joint/scores').iloc[0]
l=b.observed_lower_rise
a=c.raw_gap.iloc[-1]-c.raw_gap.iloc[0]
r=np.loadtxt('clean/joint/smooth1030.txt')
H=6371000+25000*.3048
alt=(np.hypot(H-r[0]*1852*np.sin(np.deg2rad(2)),r[0]*1852*np.cos(np.deg2rad(2)))-6371000)/.3048
z=load('compare/extra').query('case=="straight"')
ctrl=load('residual/controls').query('delay==30').set_index('case')
rows=[]
def check(t,page,n,values,src):
 blocks=doc[page-1].get_text('blocks')
 for j,w in enumerate(values):
  raw=blocks[n+j][4].strip().splitlines()
  assert ''.join(''.join(cell.text for cell in word.tables[t-1].rows[j+1].cells).split())==''.join(''.join(raw).split()),(t,j,raw)
  data=' '.join(raw if t in [1,8,9,11] else raw[1:])
  q=re.findall(r'-?\d+(?:\.\d+)?',data.replace('−','-').replace(',',''))
  assert len(q)==len(w),(q,w)
  for col,(text,val) in enumerate(zip(q,w)):
   tol=(5 if t==5 and j==2 and col==0 else .5*10**(-len(text.split('.')[1]) if '.' in text else 0))
   rows.append([t,page,j+1,raw[0],text,val,tol,abs(float(text)-val)<=tol+1e-10,src])
check(1,2,11,c.iloc[:,:6].values,'corrected/correspondence')
check(2,3,8,pan.iloc[:,1:4].values,'corrected/pan_comparison')
check(3,5,6,e.loc[['base','HUD','normal110','normal90','normal60','frozen'],['before866','during866_922','raw_change']].values,'corrected/edge_comparison')
check(4,7,5,[[x-y,y,x] for x,y in pan.iloc[:,5:7].values]+[[*np.diff(c.raw_gap),a]],'corrected/pan_comparison and correspondence')
check(5,8,7,[[6371,25000],[-53.6,-2],[alt,r[0]],r[1:3],[120,-35],[15000,17,-65],[r[3]]],'joint/model.py constants and smooth1030.txt')
check(6,9,6,[[a],[s.upper_change,s.upper_rms],[v.raw_change[0],v.rms[0]],[v.raw_change.mean(),v.rms.mean()]],'joint/seeds and compare/comparison')
check(7,10,7,[[l,a]]+[[x.lower_vector if '1030' in tag else x.tail_vector,x.late_rise,x.upper_rms,x.upper_change] for tag,x in f.loc[['smooth-1030-straight','simple-1030-straight','smooth-800-straight']].iterrows()],'compare/comparison and joint/scores')
check(8,11,5,sorted(z[['height','range','speed','lower_vector','upper_change']].values.tolist()+[[15000,s.range_nm,s.kt,s.lower_vector,s.upper_change]]),'compare/extra and comparison')
check(9,12,5,[[l,a],[s.late_rise,s.upper_change]]+[[abs(x.amount),x.lower_rise,x.gap_change] for x in load('residual/perturb').itertuples() if x.parameter<2 and x.match in ['upper','lower']],'residual/perturb and joint/scores')
check(10,13,6,[[row.raw_change,row.gap_rms] for row in load('joint/scores').query('cut==1030 and case=="smooth"').set_index('init').loc[['edge38','edge20','edge10']].itertuples()]+ctrl.loc[['updated','vertical'],['change','rms']].values.tolist(),'joint/scores and residual/controls')
a=load('residual/controls').set_index(['delay','case'])
check(11,14,10,[[delay]+[a.loc[(delay,k),m] for m in ['rms','last61_rms'] for k in ['updated','vertical']] for delay in (15,30,45)],'residual/controls')
p=pd.read_csv('report/tables/survey-pairs.csv')
sets=[p[p.family_reversal=='stop_climb'],p[p.family_reversal=='relax'],p[(p.family_reversal=='relax') & p.both]]
assert (p.both_old==p.both).all()
check(12,15,7,[[q.win_old.sum(),len(q),q.win.sum(),len(q)] for q in sets],'survey-pairs')
row=p.query("group=='nominal' and camera=='bankpitch' and family_reversal=='relax'").iloc[0]
check(13,15,14,[[row.local_straight,row.local_reversal],[row.path_straight,row.path_reversal]],'survey-pairs')
d=pd.DataFrame(rows,columns=['table','page','row','label','display','value','tolerance','agrees','source'])
print(f'{d.agrees.sum()}/{len(d)} checks passed across {d.table.nunique()} tables.')
if not d.agrees.all(): print(d[~d.agrees])
assert len(d)==179 and d.table.nunique()==13
assert d.agrees.all()
