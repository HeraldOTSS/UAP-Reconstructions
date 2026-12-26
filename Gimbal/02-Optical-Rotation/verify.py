"""Check the supplied edition. Run in this directory with assertions enabled."""
from pathlib import Path
import numpy as np,pandas as pd,fitz,docx,re,hashlib
if not __debug__:raise SystemExit('Remove -O')
if Path('SHA256SUMS').exists():
 for line in Path('SHA256SUMS').read_text().splitlines():
  sha,name=line.split('  ',1)
  assert hashlib.sha256(Path(name).read_bytes()).hexdigest()==sha,name
def read(n):return pd.read_csv('data/'+n+'.csv')
pdf=fitz.open('paper/Gimbal-rotation-manuscript.pdf')
doc=docx.Document('paper/Gimbal-rotation-manuscript.docx')
assert len(doc.tables)==4 and len(pdf)==12
checks=[]
def table(k,page,start,expected):
 assert len(doc.tables[k-1].rows)==1+len(expected)
 for j,row in enumerate(expected):
  cells=pdf[page-1].get_text('blocks')[start+j][4].strip().splitlines()
  clean=lambda s:re.sub(r'\s','',s).replace('−','-')
  assert clean(''.join(cells))==clean(''.join(c.text for c in doc.tables[k-1].rows[j+1].cells)),cells
  vals=re.findall(r'-?\d+(?:\.\d+)?',' '.join(cells[1:]).replace('−','-'))
  assert len(vals)==len(row),(cells,row)
  for col,(s,v) in enumerate(zip(vals,row)):
   tol=0 if '.' not in s else .5*10**(-len(s.split('.')[1]))
   checks.append([k,page,cells[0],col+1,s,v,abs(float(s)-v)<=tol+1e-10])
a=read('axes')
assert a.count().sum()==9270
drift=a.iloc[570:600].median()-a.iloc[:30].median()
print('Drift',drift.iloc[0],drift.min(),drift.max())
events=[]
for angle in a.T.values:
 smooth=pd.Series(angle).rolling(5,center=True).median().values
 turns=[]
 for lo,hi in [(710,731),(805,835),(855,950),(970,1001)]:
  b=np.median(angle[lo-21:lo]);e=np.median(angle[hi-1:hi+20])
  p=(smooth[lo-1:hi]-b)/(e-b)
  turns.append([b,e,*[int(np.flatnonzero(p>=s)[0]+lo-1) for s in [.1,.5,.9]]])
 events.append(turns)
table(1,3,11,events[0])
marks=np.array(events[0],int)[:,2]
s=read('scores');p=read('parameters')
assert len(p)==8 and (p.calls==2944).all()
def rms(x):return np.sqrt(np.mean(np.asarray(x)**2))
def score(name,c=1):
 t=s[(s.model==name)&(s['clip']==c)&(s.selected==1)]
 assert np.array_equal(t.frame,np.arange(410,1026,5))
 if name not in ('template','recorded'):
  u=int(name in ('both','fixed_source','source'))
  z=p[(p.extended==u)&(p['clip']==c)]
  assert (t.seed==z.loc[z.fit_rms.idxmin(),'seed']).all()
 return t
tab=[]
for n,c in [('template',1),('point',1),('point',0),('both',1),('controller',1),('fixed_source',1),('source',1),('frozen',1)]:
 t=score(n,c).query('frame>=860');assert len(t)==34
 tab.append([rms(t['rms'+str(r)]) for r in (10,13,15)])
table(2,6,5,tab)
print('Advantage (%)',100*(1-tab[1][1]/tab[3][1]))
table(3,7,5,[[score(n).query('@l<=frame<=@h')[col].median() for col in ['aspect','upper'] for n in ['recorded','point']] for l,h in [(830,855),(930,975),(1010,1025)]])
bg=read('background');q=read('association');assert len(q)==27
tab=[]
for name in ['rawtwo','processed','background_only']:
 v=bg[[name+'x',name+'y']]
 row=[]
 for width in [21,11,31]:
  delta=v-v.rolling(width,min_periods=1,center=True).median()
  peak=[]
  for j in np.argsort(-np.linalg.norm(delta,axis=1))+602:
   if all(abs(j-k)>=15 for k in peak):peak.append(j)
   if len(peak)==5:break
  for tol in (10,5,3):
   ref=q.query('method==@name and width==@width and tolerance==@tol').iloc[0]
   assert peak==ref.iloc[3:8].tolist()
   hit=np.min(abs(np.arange(602,1031)[:,None]-peak),axis=1)<=tol
   counts=np.array([np.roll(hit,k)[marks-602].sum() for k in range(429)])
   good=(counts>=counts[0]).sum()
   assert (counts[0],good)==(ref.hits,ref.shifts_as_good)
   if width==21:
    row.extend([counts[0],4])
    if tol==10:
     num=good
     if name=='rawtwo':
      print('Primary peaks',sorted(peak),'local fraction',np.prod([hit[k-627:k-576].mean() for k in marks]))
  if width==21:tab.append(row+[num,429])
table(4,8,6,tab)
d=pd.DataFrame(checks,columns=['table','page','row','number','printed','recalculated','pass'])
print('Numeric checks',len(d),d['pass'].sum())
assert len(d)==80 and d['pass'].all(),d[~d['pass']]
if not Path('SHA256SUMS').exists():d.to_csv('table-check.csv',index=False)
for name,n in [('controllers',5760),('frames',640),('temporal',40),('images',2976)]:
 z=pd.read_csv('data/'+name+'.csv',header=None)
 assert len(z)==n
 print(name,n,'distinct outputs',len(z.iloc[:,{'controllers':6,'frames':3,'temporal':4,'images':4}[name]:].drop_duplicates()))
r=read('recovery').query('kind=="mixed" and width==0.35 and exposure==1')
assert len(r)==16
print('Peak, direct, chained',r[['peak_ratio','direct_ratio','chained_ratio']].median().values)
m=read('memory').query('model=="point" and frame>=1010')
z=m.groupby(['exposure','retention','persistence']).upper.median()
assert z.count()==20 and abs(z).max()<=.4
print('Maximum late offset',abs(z).max())
t=read('clock');mid=events[0][2][3]+1
for col in ['ground_along_kt','air_along_kt']:
 cross=t.loc[(t[col].shift()>0)&(t[col]<=0),'frame'].item()
 print(col,cross,'offset seconds',(cross-mid)*1001/30000,'value at midpoint',t.loc[t.frame==mid,col].item())
 assert cross==dict(ground_along_kt=773,air_along_kt=947)[col]
v=read('forecast')
for end in [978,1028]:
 w=v.query('951<=frame<=@end')
 print('Controller vs hold',end,rms(w.step950-w.angle),rms(w.angle-v.angle.iloc[950]))
for r in p.itertuples():
 log=pd.read_csv(f'data/fit-{r.extended}-{r.clip}-{r.seed}.csv',header=None)
 assert len(log)==r.calls and log.nunique().min()==2944
 assert log.map(lambda value:len(bytes.fromhex(value))==32).all().all()
print('Original calls logged',p.calls.sum())
z=read('windows')
assert len(z)>0
best=z.loc[z.speed_kt.idxmin()]
assert (best.plotted_frame,best.window_start,best.window_end)==(891,881,981)
assert (best.window_start+best.window_end)/2==931
t=read('benchmark')
assert len(t)==34 and round(rms(t.extended),2)==19.6
sens=read('sensitivity')
turns=np.array(events)[:,2,2:]+1
print('Turn start, midpoint, end across nine extractions',turns.min(0),turns.max(0))
assert sens.ground_frame.max()+2<turns[:,0].min()
assert sens.air_frame.min()-2>turns[:,2].max()
print('Minimum margins with two-frame offset',turns[:,0].min()-sens.ground_frame.max()-2,sens.air_frame.min()-2-turns[:,2].max())
new=read('extra');more=read('extra-parameters')
assert len(more)==8 and (more.calls==2944).all()
extra=pd.concat([s.query('frame>=860 and clip==1 and model in ["point","both","fixed_source","source"]')[new.columns.intersection(s.columns)],new])
assert extra.groupby(['seed','model']).size().eq(34).all()
byseed=extra.groupby(['seed','model']).rms13.apply(rms).unstack()
byseed['advantage_pct']=100*(1-byseed.point/byseed[['source','both','fixed_source']].min(axis=1))
print(byseed.round(4))
allfits=pd.concat([p.query('clip==1'),more],ignore_index=True)
ix=allfits.loc[allfits.groupby('extended').fit_rms.idxmin()].seed
print('Reference selections',*ix)
print('Expanded advantage',100*(1-byseed.loc[ix.iloc[0],'point']/byseed.loc[ix.iloc[1],['source','fixed_source','both']].min()))
assert len(byseed)==6 and (byseed.advantage_pct>0).all()
for seed in (11,23):
 for l,h in [(410,825),(860,975),(980,1005),(1010,1025),(860,1025)]:
  z=s.query("clip==1 and seed==@seed and @l<=frame<=@h")
  values=z.groupby('model').rms13.apply(rms)
  assert values.point<values[['both','source','fixed_source']].min()
print('Checks completed.')
assert round(byseed.advantage_pct.min(),2)==9.84 and round(byseed.advantage_pct.max(),2)==29.27
assert list(byseed.index[byseed.advantage_pct<10])==[23]
assert round(byseed.source.min(),2)==21.70 and round(byseed.source.max(),2)==43.48
assert round(100*(1-byseed.loc[ix.iloc[0],'point']/byseed.loc[ix.iloc[1],['source','fixed_source','both']].min()),2)==17.76
assert turns[:,0].min()-sens.ground_frame.max()-2==88 and sens.air_frame.min()-2-turns[:,2].max()==10
assert read('association').query("method=='rawtwo' and width==11 and tolerance==10").hits.item()==3
print('Final sensitivity checks passed.')

# Compare every alternate decoder score with the independently archived reference.
decoder = read('decoder-comparison')
keys = ['model', 'clip', 'frame', 'radius']
original = read('scores').query("selected == 1 and frame >= 860 and model != 'recorded'")
reference = original.melt(id_vars=keys[:3], value_vars=['rms10', 'rms13', 'rms15'],
                          var_name='radius', value_name='reference')
reference['radius'] = reference.radius.str[3:].astype(int)
paired = reference.merge(decoder, on=keys, validate='one_to_one')
assert len(paired) == len(reference) == len(decoder) == 1326
np.testing.assert_allclose(paired.reference, paired.archived, atol=1e-12, rtol=0)
difference = (paired.alternate - paired.archived).abs()
np.testing.assert_allclose(difference, paired.abs_difference, atol=1e-12, rtol=0)
changed = difference > 1e-8
assert changed.sum() == 195
assert set(paired.loc[changed, 'frame']) == {900, 950, 955, 960, 980}
assert round(difference.max(), 6) == 0.006313
pooled = paired.groupby(['radius', 'model', 'clip'])[['archived', 'alternate']].agg(rms)
primary = pooled.loc[13]
assert primary.archived.sort_values().index.equals(primary.alternate.sort_values().index)
shift = pooled.archived.round(2) != pooled.alternate.round(2)
assert list(pooled.index[shift]) == [(13, 'point', 0)]
assert primary.loc[('point', 0)].round(2).tolist() == [15.79, 15.78]
advantage = 100 * (1 - primary.loc[('point', 1)] / primary.loc[('both', 1)])
assert (advantage.round(2) == 16.63).all()
print('Decoder comparison passed: 195/1326 above 1e-8, primary ranking unchanged.')
