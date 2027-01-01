from sensitivity import *
assert np.array_equal(np.concatenate([ix for _,ix in links]),np.arange(len(P)))
def avg(x):return np.add.reduceat(x,[ix[0] for _,ix in links])/np.array([len(ix) for _,ix in links])
def norm(x):return np.sqrt(np.mean(x*x))
records=[]
for direction in [-1,0,90,180,270]:
 speed0=0 if direction==-1 else 120*.514444
 offset=fr[:,None]*dt*speed0*np.array([sin(direction*D),cos(direction*D),0])
 pos1=pos+offset
 for rule in ['PV','HH']:
  for start in [-1]:
   for base in [-1.8]:
    e=0*f+base if start<0 else base-.4*np.clip((f-start)/(1030-start),0,1)
    phi=np.interp(fr,a.frame,laws(e*D)[rule][::10])
    for gap in [1000,1500,2000,2500,3000]:
     adj=np.zeros(len(fr))
     for step in range(4):
      cam=(pos1,axes(bearing+adj,-e[fr]*D,phi)@R)
      q,t=project(P,i,j,cam,gap,True)
      err=q-Q;v=avg(-sin(phi[j])*err[:,0]+cos(phi[j])*err[:,1])
      x=avg(cos(phi[j])*err[:,0]+sin(phi[j])*err[:,1])
      if step!=3:adj[1:]+=inv@(x/F)
     records.append([direction,rule,start,base,gap,norm(v),norm(x),rms(err),max(abs(adj))/D,adj[-1]/D])
df=pd.DataFrame(records,columns='direction rule start base gap vertical horizontal total maxshift endshift'.split());df.to_csv('fixed18.csv',index=False)
