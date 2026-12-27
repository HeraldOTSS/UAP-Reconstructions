from main import *
def distances(p):return np.linalg.norm(p-c[:,1:],axis=1)
# Forecast uses the pre-only fit and extrapolates its last rate linearly
early=fit(raw,1188,k)
future=np.arange(1189,1205)
ext=np.vstack([early,early[-1]+(future-1188)[:,None]*(early[-1]-early[-2])])
ext[:,1:]-=ext[-1,1:].copy()
ids=c[:,0]
fore=model(end=1188,grid=ext)[0](ids)
baseline=c[0,1:]+(ids[:,None]-1157)*(c[31,1:]-c[0,1:])/31
sm=model(grid=g)[0](ids)
old=original.model()[0](ids)
save('validation','west x y forecast_x forecast_y pixel_x pixel_y previous_error smooth_error forecast_error pixel_error',np.column_stack([c,fore,baseline,*map(distances,[old,sm,fore,baseline])]))
for name,pred,sl in [('forecast',fore,slice(32,None)),('pixel',baseline,slice(32,None)),('old',old,slice(1,-1)),('new',sm,slice(1,-1))]:
 err=distances(pred)[sl];print(name,err.mean(),err.max())
save('grid','west east_relative north_relative',g)
save('digits','west east north',raw)
bands=read('bands')[4:10,1:]
p,_=model(grid=g)
br=[]
for phase in [-.5,0,.5]:
 sim=np.stack([p.ground(t[:5]+phase,x,y,1205+phase)[:,1] for x,y in zip((362,797),bands[0])],1)
 print('band',phase,sim[-1]-bands[0],np.mean(abs(sim-bands[1:])))
 br.extend([[phase,j,*a,*b] for j,a,b in zip(pub,bands[1:],sim)])
save('background','phase public observed_left observed_right predicted_left predicted_right',br)
cases={'smooth':run(g)[0],'previous':run(en,old=True)[0],'early':run(g,phase=-.5)[0],'late':run(g,phase=.5)[0],'short':run(g,start=1199)[0],'sparse':run(track(en+np.array([0,12161,92948])))[0]}
for knot in [(1204,1206,1211,1215),(1204,1208,1211,1215),(1204,1207,1210,1215),(1204,1207,1212,1215)]:
 cases[str(knot)]=run(track(knot=knot))[0]
rng=np.random.default_rng(411)
uncertain={1199:[2],1200:[1],1201:[1],1205:[1,2],1206:[1,2],1207:[1,2],1213:[2]}
def jitter(mode):
 a=raw.copy()
 if mode!='timing':
  for row in a:
   for j in [1,2]:
    if j in uncertain.get(row[0],[]):row[j]=row[j]//10*10+rng.integers(10)
    elif row[0]<1199:row[j]+=rng.integers(-2,3)
    row[j]+=rng.uniform(-.5,.5)
 w={} if mode=='digits' else dict(phase=rng.uniform(-.5,.5),seconds=rng.uniform(.0591,.0793))
 if mode=='combined':
  w.update(dist=rng.choice([5000,10000,20000]),an=rng.uniform(-4,0),bearing=rng.uniform(13,15),radial=rng.uniform(0,50))
 return run(track(a),**w)[0]
trials={mode:np.array([jitter(mode) for j in range(500)]) for mode in ('digits','timing','combined')}
o=read('observed')[:,[5,6,9]]
save('prediction','scenario public x y width',[[name,i,*r] for name,z in cases.items() for i,r in zip(pub,z)])
for name,z in cases.items():
 delta=z[:5]-o
 print(name,np.round([*np.mean(abs(delta),0),np.linalg.norm(delta[:,:2],axis=1).mean(),*(z[4]-z[0])[:2]],1))
rows=[]
for mode,z in trials.items():
 a=z[:,:5]
 lo,med,hi=np.nanpercentile(a,[5,50,95],axis=0)
 print(mode,'inside',((lo<=o)&(hi>=o)).sum(0),'median span',np.median(hi-lo,0))
 print('whole',np.sum(np.all(abs(a[:,:,0]-o[:,0])<50,axis=1)))
 for i,j in enumerate(pub[:5]):
  rows.append([mode,j,*o[i],*lo[i],*med[i],*hi[i]])
save('envelope','scenario public x y width x05 y05 width05 x50 y50 width50 x95 y95 width95',rows)
save('trials','scenario trial public x y width',[[mode,j,i,*r] for mode,group in trials.items() for j,z in enumerate(group) for i,r in zip(pub,z)])
