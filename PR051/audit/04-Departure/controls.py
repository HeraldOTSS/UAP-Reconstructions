from geometry import *
t=np.arange(1205,1214)
cal=read('calibration')
duration=np.median(cal[:,4]/(.9*np.abs(cal[:,3])))
def case(start,keep):
 g=en.copy()
 q=g[:,0]>1204
 for j,axis in enumerate('EN',1):
  if axis not in keep:g[q,j]=(g[q,0]-1204)*(-g[g[:,0]==start,j][0])/(1204-start)
 proj,_=model(start=start,grid=g)
 paths=proj(t[:,None]+np.linspace(-.5,.5,601)*29.97*duration)
 out=[]
 for a in paths:
  inside=a[(a[:,0]>=0)&(a[:,0]<1280)&(a[:,1]>=0)&(a[:,1]<720)]
  out.append([*a.mean(0),*(inside.mean(0) if len(inside) else [np.nan,np.nan]),len(inside)/len(a)])
 return np.array(out)
rows=[]
for start in (1157,1199):
 for k in ('neither','E','N','EN'):
  z=case(start,k)
  print(start,k,np.round(z[4]-z[0],1),np.round(z[5]-z[1],1),np.round(z[5],1))
  for i,r in zip(t,z): rows.append([start,k,i,*r])
save('components','start changed west full_x full_y visible_x visible_y fraction',rows)
