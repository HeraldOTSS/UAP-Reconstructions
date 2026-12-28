import numpy as np
d=np.load('069.npy',mmap_mode='r')
rows=[]
for j in range(0,320,3):
 f=d[j,9:29,170:228].astype(float)
 s=f[7:12].mean(0)-f[[1,2,3,4,15,16,17,18]].mean(0)
 k=np.convolve(s,np.ones(5)/5,'valid').argmax()+2
 z=np.arange(max(0,k-5),min(k+6,len(s)))
 rows.append((j,170+np.average(z,weights=np.maximum(0,s[z]-s[k]*.25)+.001),s[k]))
np.savetxt('pr.csv',rows,delimiter=',',header='frame,x,strength',comments='',fmt='%.4f')
