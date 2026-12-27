from pre import *
cal=read('calibration')
dur=np.median(cal[:,4]/(.9*np.abs(cal[:,3])))
t=np.arange(1206,1214)
pub=t+7349+(t>=1211)
def run(g,phase=0,seconds=dur,start=1157,old=False,**kw):
 p,v=(original.model if old else model)(grid=g,start=start,**kw)
 path=p(t[:,None]+phase+np.linspace(-.5,.5,301)*seconds*29.97)
 out=[]
 for a in path:
  b=a[(a[:,0]>=0)&(a[:,0]<1280)&(a[:,1]>=0)&(a[:,1]<720)]
  out.append([*b.mean(0),np.ptp(np.quantile(b[:,0],[.05,.95]))] if len(b) else [np.nan]*3)
 return np.array(out),v
g=track()
if __name__=='__main__':
 print(g[-4:]);print(run(g))
 print('pre only',pretest(fit(raw,1188,k),1188,np.arange(1189,1205)))
 p,v=model(grid=g)
 print('ground',p.ground(t,362,424))
