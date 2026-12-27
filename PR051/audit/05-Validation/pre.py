from geometry import *
import original
c=read('centers')
# Additional readouts from the legible section, one per cluster of repeated values.
extra=np.array([[1158,11866,92919],[1159,11872,92919],[1162,11887,92922],[1163,11893,92924],[1164,11898,92917],[1165,11905,92920],[1167,11924,92922],[1169,11927,92918],[1170,11937,92922],[1171,11945,92922],[1174,11957,92923],[1198,12121,92938]])
raw=np.vstack([ctl[:4,:3],extra,sht+[1,0,0]])
raw=raw[raw[:,0].argsort()]
def fit(a,end,k):
 a=a[a[:,0]<=end]
 t=np.arange(1157,end+1)
 H=np.eye(len(t))[a[:,0].astype(int)-1157]
 D=np.diff(np.eye(len(t)),2,axis=0)
 return np.column_stack((t,np.linalg.solve(H.T@H+k*D.T@D,H.T@a[:,1:])))
def pretest(grid,end,inds):
 g=grid.copy();g[:,1:]-=g[-1,1:].copy()
 p,_=model(grid=g,end=end)
 return np.linalg.norm(p(inds)-c[inds-1157,1:],axis=1)
ks=[1,10,100,1000,10000,100000,1000000]
def select():
 rows=[]
 for k in ks:
  g=fit(raw,1188,k)
  e=pretest(g,1188,np.arange(1158,1188))
  rows.append([k,e.mean(),max(e)])
 save('selection','penalty mean max',rows)
 return min(rows,key=lambda r:r[1])[0]
k=select()
if __name__=='__main__':
 print(read('selection'));print('k',k)
 for n in (1188,1204):
  g=fit(raw,1204,k)
  ids=np.arange(1189,1205) if n==1188 else np.arange(1158,1204)
  print(n,pretest(g,n,ids).round(1))
 print(g[-6:])
def track(a=raw,knot=(1204,1207,1211,1215),pen=k):
 g=fit(a,1204,pen)
 b=a[a[:,0]>1204]
 M=np.array([np.interp(b[:,0],knot,z) for z in np.eye(len(knot))]).T
 q=np.linalg.lstsq(M[:,1:],b[:,1:]-M[:,0,None]*g[-1,1:],rcond=None)[0]
 grid=np.vstack([g,np.column_stack([knot[1:],q])])
 grid[:,1:]-=g[-1,1:]
 return grid
