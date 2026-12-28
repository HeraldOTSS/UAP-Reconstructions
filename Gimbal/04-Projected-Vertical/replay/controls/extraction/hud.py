import cv2 as c,numpy as np,pandas as pd
c.setNumThreads(1)
for i,x0 in [('069',241),]:
 a=np.load(i+'.npy','r')
 xx=np.r_[-74:-34:2,35:75:2].astype('float32')
 m=np.arange(-.45,.76,.006,dtype='float32')
 y=np.arange(102,229,dtype='float32')
 Y=(m[:,None,None]*xx+y[None,:,None]).reshape(-1,len(xx))
 X=np.broadcast_to(x0+xx,Y.shape).copy()
 out=[]
 for j in range(0,len(a),3):
  f=a[j].astype('float32')
  v=c.remap(f-c.GaussianBlur(f,(11,11),2),X,Y,c.INTER_LINEAR).reshape(len(m),len(y),2,-1).mean(3)
  s=v.min(2)*.6+v.mean(2)*.4
  b,d=np.unravel_index(s.argmax(),s.shape)
  out.append([j,np.degrees(np.arctan(m[b])),y[d],s[b,d]])
 t=pd.DataFrame(out,columns=['frame','angle','y','score'])
 t.to_csv(i+'bar.csv',index=False)
 print(i,t.groupby(t.frame//60).angle.median().round(1).to_list(),t.score.quantile([.05,.5]).values)
