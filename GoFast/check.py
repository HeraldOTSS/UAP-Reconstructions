"""Run from an extracted packet using Python 3.11+. No downloaded code is executed."""
from pathlib import Path
import hashlib,zipfile,io,csv,math,statistics
root=Path(__file__).resolve().parent
def check(ok,label):
 if not ok: raise ValueError(label)
for line in (root/'SHA256SUMS').read_text().splitlines():
 h,n=line.split('  ',1)
 check(hashlib.sha256((root/n).read_bytes()).hexdigest()==h,n)
for f in root.glob('data/*.zip'):
 with zipfile.ZipFile(f) as z:check(z.testzip() is None,f.name)
def rows(name,member):
 with zipfile.ZipFile(root/'data'/(name+'.zip')) as z:
  return list(csv.DictReader(io.StringIO(z.read(member).decode())))
print('Earlier audit checks follow. Table numbers here refer to r4.')
texture='GoFast-Texture-Audit'
g={}
for x in rows(texture,'scores.csv'):
 if x['interpolation']=='quad' and float(x['fov'])==.7:
  k=(x['source'],x['bank'],x['lens'])
  g.setdefault(x['segment'],{}).setdefault(k,{})[x['rule']]=x
g_primary=g['primary']
expected={'primary':[16,16,0,0,11,1],'turn':[16,16,0,0,11,4],'steady':[16,16,13,0,0,0],'late':[16,16,16,16,1,0],'extended':[16,16,15,5,6,2]}
for k,v in expected.items():
 groups=g[k].values();check(len(groups)==16,k)
 counts=[sum(float(a['PV'][m])<float(a[r][m]) for a in groups) for r in ['Additive','Horizon','Level'] for m in ['angularRMS','px']]
 check(counts==v,k);print(k,counts)
d=rows(texture,'deletion.csv')
check(len(d)==734 and all(float(x['PV'])<float(x['Additive']) for x in d),'deletion')
def report(label,d):
 print(label,'mean and maximum absolute angle differences (degrees)',round(statistics.mean(map(abs,d)),4),round(max(map(abs,d)),4))
p=rows('Gimbal-Free-Clouds-Audit','pan.csv')
vec=lambda k:[float(x['angle']) for x in p if x['rule']==k]
report('Gimbal',[x-y for x,y in zip(vec('projection'),vec('horizon'),strict=True)])
from math import sin,cos,tan,atan2,radians,degrees
readings=rows(texture,'readings.csv'); banks=rows(texture,'bank20.csv')
# Same quadratic reconstruction of displayed transitions as study.py. Solve normal equations with normalized times.
def smooth(col,extra):
 a=[float(x[col]) for x in readings[368:1029]]
 pts=[((k+.5-330)/330,(a[k]+a[k+1]+extra[k]+extra[k+1])/2) for k in range(len(a)-1) if a[k]!=a[k+1]]
 M=[[sum(x**(i+j) for x,y in pts) for j in range(3)]+[sum(y*x**i for x,y in pts)] for i in range(3)]
 for i in range(3):
  M[i]=[x/M[i][i] for x in M[i]]
  for j in range(3):
   if j!=i:M[j]=[x-M[j][i]*y for x,y in zip(M[j],M[i])]
 return [radians(sum(M[i][3]*((k-330)/330)**i for i in range(3))-v) for k,v in enumerate(extra)]
for bank in ['imported','measured']:
 bs=[radians(float(x[bank])) for x in banks];turn=[0.]
 for b in bs[:-1]:turn.append(turn[-1]+degrees(9.80665*tan(b)*1001/30000/(369*1852/3600)))
 dif=[]
 for b,a,e in zip(bs,smooth('AZ',turn),smooth('El',[0.]*len(bs))):
  p=radians(3.6)/cos(b)
  hh=atan2(sin(b)*cos(a)+tan(p)*sin(a),cos(b))
  pv=atan2(sin(b)*cos(a)+cos(b)*sin(p)*sin(a),cos(b)*cos(p)*cos(e)-(sin(b)*sin(a)-cos(b)*sin(p)*cos(a))*sin(e))
  dif.append(degrees(pv-hh))
 report('GoFast '+bank,dif[40:597])
print('Checks passed. To replay from measurements see README.md.')
def close(x,y,tol=.000051):check(abs(float(x)-y)<tol,(x,y))
def main(x):return x['source']=='smooth25_4' and x['bank']=='imported' and x['interpolation']=='quad' and float(x['fov'])==.7
for x in rows('GoFast-Stage-A-Audit','scores.csv'):
 if (x['series'],x['tracking'],x['period'])==('imported','smooth25','primary'):
  a,b={'PV':(18.87,2.30),'Horizon':(18.18,2.12),'Level':(9.37,2.30),'Bank':(19.44,3.99),'Additive':(22.26,4.14)}[x['rule']]
  close(x['absolute'],a,.005);close(x['centered'],b,.005)
pairs=[x for x in rows(texture,'pairs.csv') if main(x)]
for rule,ex in {'PV':[.2480,2.4557,.2711,2.3799],'Horizon':[.2457,2.4532,.2672,2.3772],'Level':[.2637,2.4432,.2613,2.3638],'Bank':[.2860,2.4785,.3173,2.4063],'Additive':[.2883,2.4843,.3213,2.4117]}.items():
 for idx,lens in enumerate([0,4e-7]):
  u=[x for x in pairs if x['rule']==rule and float(x['lens'])==lens and int(x['start'])>=408 and int(x['end'])<=965]
  check(len(u)==136 and sum(int(x['count']) for x in u)==27378,rule)
  close(math.sqrt(statistics.mean((float(x['observed'])-float(x['predicted']))**2 for x in u)),ex[2*idx])
  close(math.sqrt(sum(float(x['heldoutSSE']) for x in u)/27378),ex[2*idx+1])
for lo,hi,ex in [(460,588,[11.13,13.83,18.37,3.18,13.36]),(948,1028,[3.46,6.49,10.62,3.48,7.14])]:
 for key,y in zip(['obs','PV','Additive','Level','Horizon'],ex):
  tot=sum(float(x['observed' if key=='obs' else 'predicted']) for x in pairs if int(x['start'])>=lo and int(x['end'])<=hi and float(x['lens'])==0 and x['rule']==('PV' if key=='obs' else key))
  close(tot,y,.005)
 print(lo,hi,ex)
for x in rows('Gimbal-Deck','results.csv'):
 v={'fixed':(13.80,3.86),'flat2000':(27.94,1.11),'sphere2000':(30.40,1.47),'recorded':(30.41,3.47)}.get(x['case'])
 if v:
  close(x['rotation_deg'],v[0],.005);close(x['sweep_deg'],v[1],.005)
f=rows('Gimbal-Expansion-Audit','paths.csv')
def up(k):return [float(x['up']) for x in f if x['case']==k]
close(max(abs(x-y) for x,y in zip(up('full2000'),up('no_radial2000'),strict=True)),.00590126,.000001)
print('Comparison and figure checks passed')

# Revision 3. Recompute the published comparisons from saved tabular measurements.
comp='GoFast-Comparative-Rerun'
acq='GoFast-Acquisition-Audit'
transfer='GoFast-Timing-Transfer'
elev='Gimbal-Elevation-Audit'
def match(data,**kw):
 return [r for r in data if all(r[k]==str(v) for k,v in kw.items())]
def one(data,**kw):
 a,=match(data,**kw)
 return a
for name in [comp,acq,transfer,elev,'GoFast-Flight-Check','GoFast-Coordinate-Audit','GoFast-Display-Audit']:
 with zipfile.ZipFile(root/'data'/(name+'.zip')) as z:
  for line in z.read('SHA256SUMS').decode().splitlines():
   h,p=line.split(maxsplit=1)
   check(hashlib.sha256(z.read(p.removeprefix('./'))).hexdigest()==h,p)
d=rows(comp,'readings.csv')
for col,n in [('AZ',23),('El',13)]:
 a=[int(r['frame']) for prev,r in zip(d,d[1:]) if r[col] and prev[col]!=r[col]]
 check(len(a)==n and all(v%6==5 for v in a),col)
check([float(r['El']) for r in d[479:492]]==[-27]*6+[-28]*7,'Figure 2')
data=sum([rows(comp,k+'.csv') for k in ('results','lead','extra')],[])
check(len(data)==792,'number of solutions')
for mode in ('0','fit'):
 s=match(data,sample='True',mode=mode)
 g=[{r['rule']:r for r in match(s,case=c)} for c in set(r['case'] for r in s)]
 check(len(g)==98 and len(s)==392 and all(len(a)==4 for a in g),'grid')
 for k,rule,n in [('peak','Level',98 if mode=='0' else 76),('angular','Horizon',97 if mode=='0' else 98)]:
  check(sum(min(a,key=lambda v:float(a[v][k]))==rule for a in g)==n,k)
  check(all(float(a['PV'][k])<float(a['Additive'][k]) for a in g),k)
for rule,(peak,ang,net,offset,adjusted) in dict(PV=(21.40,.2485,27.26,13.87,7.44),Horizon=(20.59,.2468,26.52,13.07,7.41),Level=(10.34,.2641,16.81,2.72,7.15),Additive=(26.11,.2858,33.06,18.47,7.86)).items():
 a,b=[one(data,case=1,mode=m,rule=rule) for m in ['0','fit']]
 for x,y in [(a['peak'],peak),(a['net'],net),(a['observed'],25.72),(b['offset'],offset),(b['peak'],adjusted)]:close(x,y,.005)
 close(a['angular'],ang)
for m,y in [('0',25.04),('fit',8.74)]:close(one(data,case=0,mode=m,rule='PV')['peak'],y,.005)
a=one(data,case=111,mode='fit',rule='PV',azlag=-24,ellag=-24)
for k,y in [('offset',20.54),('peak',.95),('pixels',2.75)]:close(a[k],y,.005)
for lead,targets in [(-6,[1.10,1.13]),(0,[.86,1.18]),(18,[.19,.25]),(24,[.25,-.06])]:
 for base,y in zip([125,233],targets):
  close(one(rows(acq,'timing.csv'),base=base,lead=lead,rule='PV',method='lk',offset='0.0')['left'],y,.005)
for b in (125,233):
 for l in range(18,25):check(one(rows(acq,'stress.csv'),base=b,lead=l)['passCount']=='0','large lead')
pred=rows(transfer,'predictions.csv')
for model,v in [('sync',[.030,.530]),('common',[.026,.606]),('split',[.026,.579])]:
 for ph,n,y in zip(['train','test'],[51,88],v):
  d=match(pred,model=model,phase=ph)
  check(len(d)==n,model)
  close(math.sqrt(statistics.mean(max(0,abs(float(r[c]))-.5)**2 for r in d for c in ['azResidual','elResidual'])),y,.0005)
for ph,y in [('train',.089),('test',.351)]:close(one(rows(elev,'reference_error.csv'),bias=.5,phase=ph)['combined'],y,.0005)
for rule,lo,hi in [('PV',1.5428,1.5438),('HH',1.5450,1.5455),('BA',1.5793,1.5794)]:
 d=[r for r in match(rows(elev,'results.csv'),rule=rule) if float(r['min'])>=-2.5 and float(r['max'])<=-1.5]
 check(len(d)==29,rule)
 values=[float(r['rms']) for r in d]
 close(min(values),lo);close(max(values),hi)
h=rows(elev,'horizontal.csv')
key=lambda r:(r['direction'],r['rule'],r['gap'])
base={key(r):float(r['vertical']) for r in match(h,start=-1)}
for start,n in [(0,47),(500,12),(700,0),(800,0),(868,0)]:
 group=match(h,start=start)
 check(len(group)==100 and sum(float(r['vertical'])<base[key(r)] for r in group)==n,start)
for b,y in [(125,.21),(233,-.02)]:close(one(rows(acq,"timing.csv"),base=b,lead=24,rule="PV",method="lk",offset=20.54)["left"],y,.005)
print('Revision 3 checks passed, including display phase, comparison grid, timing transfer and Gimbal ramps.')

# Revision 4. Check the distinction between zero turn and zero added roll.
for lens,zero,obs,pv in [(0,.3134,25.72,28.51),(4e-7,.2708,13.33,28.61)]:
 u=[r for r in pairs if r['rule']=='PV' and float(r['lens'])==lens and int(r['start'])>=408 and int(r['end'])<=965]
 close(math.sqrt(statistics.mean(float(r['observed'])**2 for r in u)),zero,.00005)
 close(sum(float(r['observed']) for r in u),obs,.005)
 close(sum(float(r['predicted']) for r in u),pv,.005)
check(sum(min(a,key=lambda r:float(a[r]['px']))=='Level' for a in g_primary.values())==14,'primary pixel rankings')
for motion,y in [('free',.159),('drift',.175)]:
 close(one(rows('GoFast-Pointing-Audit','fits.csv'),bank='imported',pitch=3.6,mode='LL',motion=motion)['cv'],y,.0005)
for test,y in [('rigid0',30.41),('affine0',45.37)]:
 close(one(rows('Gimbal-Free-Clouds-Audit','paths.csv'),test=test,frame=1030.)['rotation'],y,.005)
u=match(pred,model='sync',phase='test')
check([int(r['frame']) for r in u]==list(range(437,960,6)),'Figure 3 index')
for c,digit,score in [('el','El',.721),('az','AZ',.206)]:
 for r in u:close(float(r[c+'Pred'])-float(r[digit]),float(r[c+'Residual']),1e-10)
 close(math.sqrt(statistics.mean(max(0,abs(float(r[c+'Residual']))-.5)**2 for r in u)),score,.0005)
check(one(rows(transfer,'omit.csv'),model='split',skipFrom=227,skipTo=269)['elLag']=='-21','omission')
for rule,lo,hi in [('PV',.0224,.0273),('HH',.0477,.0477),('BA',.3582,.3582)]:
 drops=[float(r['drop']) for r in match(rows(elev,'results.csv'),rule=rule) if float(r['min'])>=-2.5 and float(r['max'])<=-1.5]
 close(min(drops),lo,.00005);close(max(drops),hi,.00005)
# Table 9 pairs histories with a fixed view at the same starting elevation.
def paired(r):
 return (float(r['base']),r['direction'],r['rule'],r['gap'])
with (root/'fixed18.csv').open() as fh: extra=list(csv.DictReader(fh))
controls={paired(r):float(r['vertical']) for r in match(h,start=-1)+extra}
check(len(controls)==100 and len(extra)==50,'matched controls')
for start,count,median in [(0,45,.46),(500,10,3.61),(700,0,5.85),(800,0,7.75),(868,0,9.82)]:
 test=match(h,start=start)
 check({paired(r) for r in test}==set(controls),'coverage')
 delta=[float(r['vertical'])-controls[paired(r)] for r in test]
 check(sum(x<0 for x in delta)==count,start)
 close(statistics.median(delta),median,.005)
 print('Table 9',start,count,round(statistics.median(delta),2))
print('All companion checks passed.')

print('Revision 5 panorama checks')
def load_file(n):
 with (root/'panorama'/(n+'.csv')).open() as f:return list(csv.DictReader(f))
def rms(a):return math.sqrt(statistics.mean(x*x for x in a))
def select(a,m,r):return [x for x in a if x['mode']==m and x['rule']==r]
sources='GoFast-Elevation-Results'
digits=rows('GoFast-Clean-Audit','readings.csv')
old=rows(sources,'predictions.csv')
bank=rows(sources,'inputs/Tilt%20tracking.csv')
heading={408:0}
for i in range(408,965):
 heading[i+1]=heading[i]+math.degrees(9.80665*math.tan(-math.radians(float(bank[i]['Bank Angle'])))*1001/30000/(369*1852/3600))
scores,paths,samples,plates=map(load_file,['scores','paths','samples','footprints'])
check([len(a) for a in [scores,paths,samples,plates]]==[315,2115,1395,1400],'coverage')
labels=dict(PV='Projected vertical',Horizon='Horizon Angle',Bank='Bank alone',Additive='Bank + pitch',Level='Uncorrected')
paper=(root/'paper.md').read_text()
modes=['raw','corrected','wind']
for rule,label in labels.items():
 table1=table2='|'+label+'|'
 for mode in modes:
  pts={int(a['frame']):a for a in select(paths,mode,rule)}
  def interp(i,k):
   j=i//4*4
   return sum(float(pts[q][k])*(1-abs(q-i)/4) for q in (j,j+4))
  obs=select(samples,mode,rule)
  check([int(a['frame']) for a in obs]==list(range(413,966,6)),'update frames')
  errors=[];pans=[]
  for a in obs:
   i=int(a['frame'])
   for k in ['El','pan']:close(a[k],interp(i,k),1e-8)
   close(a['display'],float(digits[i]['El']))
   close(a['bearing'],heading[i]+float(digits[i]['AZ'])-float(digits[408]['AZ']),1e-7)
   errors.append(float(a['El'])-float(a['display']))
   pans.append(float(a['pan'])-float(a['bearing']))
  key=[interp(i,'El')+28+j for j,i in enumerate([486,563,635,701,773,839,899,965])]
  row,=[a for a in select(scores,mode,rule) if float(a['anchor'])==-27]
  for k,v in dict(keyRMS=rms(key),elRMS=rms(errors),panRMS=rms(pans),outside=rms([max(0,abs(e)-.5) for e in errors]),inside=sum(abs(e)<=.5 for e in errors),endPan=float(obs[-1]['pan']),endEl=float(obs[-1]['El'])).items():close(row[k],v,1e-8)
  table2+=f'{rms(errors):.3f} / {rms(pans):.3f}|'
  if mode!='wind':
   table1+=f'{rms(key):.3f}°|{rms(errors):.3f}°|'
   frozen={int(a['frame']):a for a in select(old,mode,rule) if a['case']=='base'}
   for i in pts:
    for k in ['El','pan']:close(pts[i][k],float(frozen[i][k]),1e-9)
   check([int(a['frame']) for a in select(plates,mode,rule)]==list(range(408,965,4)),'plate frames')
   check((root/'panorama'/f'{mode}-{rule}.png').is_file(),rule)
 check(table1 in paper and table2 in paper,(table1,table2))
 print(table2)
for m in modes:
 winners=[]
 for j in range(-10,11):
  d={a['rule']:float(a['elRMS']) for a in scores if a['mode']==m and float(a['anchor'])==-27+j/20}
  check(len(d)==5 and d['PV']<d['Additive'],(m,j))
  winners.append(min(d,key=d.get))
 n=12 if m=='raw' else 0
 check(winners.count('Horizon')==n and winners.count('Level')==21-n,m)
print('All revision 5 checks passed.')
print('Revision 6 audit')
heading_grid=rows('GoFast-Heading-Audit','sweep.csv')
for rule in labels:
 grid=[a for a in heading_grid if a['rule']==rule]
 check(len(grid)==1440 and set(float(a['heading']) for a in grid)=={i/4 for i in range(1440)},'heading coverage')
 best=min(grid,key=lambda a:float(a['El']))
 if rule in ['Level','PV']:
  expected=(308.25,.62,2.87) if rule=='Level' else (308.5,1.83,2.25)
  for k,v in zip(['heading','El','pan'],expected):close(best[k],v,.005)
  print(rule,'minimum eight-key elevation RMS, heading and bearing error',best['El'],best['heading'],best['pan'])
 for m in ['angularRMS','px']:
  check(all(float(x['Horizon'][m])<float(x['PV'][m])<float(x['Additive'][m]) for x in g_primary.values()),m)
 base=next(a for a in scores if a['rule']==rule and a['mode']=='wind' and float(a['anchor'])==-27)
 legacy=next(a for a in grid if float(a['heading'])==235.)
 close(legacy['El'],float(base['keyRMS']),1e-8)
 close(legacy['ElEnd'],float(base['endEl'])+35,1e-8)
diag={}
for rec in rows(sources,'diagnostics.csv'):
 if rec['mode']=='raw':diag.setdefault(rec['case'],{})[rec['rule']]=float(rec['RMS_deg'])
check(len(diag)==13 and {k for k,x in diag.items() if x['PV']>=x['Additive']}=={'anchorHigh','fov65'},'direct sensitivity')
print('Revision 6 checks passed.')
