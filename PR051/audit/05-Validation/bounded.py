from main import *
from scipy.optimize import lsq_linear
def constrained(r,mode):
 ns=np.arange(1157,1216)
 D=np.diff(np.eye(len(ns)),2,axis=0)
 result=[]
 for j in [1,2]:
  low=np.full(len(ns),-np.inf);hi=-low
  for row in r:
   n=int(row[0]);i=n-1157
   ambiguous=j in {1199:[2],1200:[1],1201:[1],1205:[1,2],1206:[1,2],1207:[1,2],1213:[2]}.get(n,[])
   a=row[j]
   if ambiguous:low[i],hi[i]=a-a%10-.5,a-a%10+9.5
   else:
    rad=2.5 if n<1199 else mode
    low[i],hi[i]=a-rad,a+rad
  ref=r[0,j]
  sol=lsq_linear(D,np.zeros(len(ns)-2),bounds=(low-ref,hi-ref),tol=1e-10,max_iter=500)
  assert sol.success
  result.append(sol.x-sol.x[47])
 return np.column_stack([ns,*result])
if __name__=='__main__':
 o=read('observed')[:,[5,6,9]]
 out=[]
 for rad in [.5,1.5,2.5]:
  a=constrained(raw,rad)
  z,v=run(a)
  pc=pretest(a,1204,np.arange(1158,1204))
  print(rad,'pre',pc.mean(),pc.max(),'post',np.linalg.norm(z[:5,:2]-o[:,:2],axis=1).mean(),abs(z[:5,2]-o[:,2]).mean(),z[4,:2]-z[0,:2])
  out.extend([[rad,i,*r,pc.mean(),pc.max()] for i,r in zip(pub,z)])
 save('bounded','tolerance public x y width pre_mean pre_max',out)
