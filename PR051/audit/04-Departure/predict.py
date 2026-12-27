from geometry import *
cal=read('calibration')
duration=np.median(cal[:,4]/(.9*np.abs(cal[:,3])))
t=np.arange(1206,1214)
pub=t+7349+(t>=1211)
def predict(start=1157,seconds=duration,phase=0,grid=en,**kw):
 proj,v=model(start=start,grid=grid,**kw)
 checks=[[i,*xy[i],*proj(i),np.linalg.norm(proj(i)-xy[i])] for i in xy]
 dt=np.linspace(-.5,.5,601)*29.97*seconds
 paths=proj(t[:,None]+dt+phase)
 out=[]
 for a in paths:
  inside=a[(a[:,0]>=0)&(a[:,0]<1280)&(a[:,1]>=0)&(a[:,1]<720)]
  if len(inside):
   l,r=np.quantile(inside[:,0],[.05,.95])
   out.append([*inside.mean(0),r-l,l,r,len(inside)/len(a),*a.mean(0)])
  else:out.append([np.nan]*5+[0,*a.mean(0)])
 return np.array(out),v,np.array(checks)
scenarios={'long':{},'short':dict(start=1199),'all':dict(start='all')}
for name,start in [('long',1157),('short',1199)]:
 for key,vals in dict(phase=[-.5,.5],dist=[5000,20000],aspect=[16/9],bearing=[13,15],an=[0,-4],radial=[0,50],seconds=[.0591,.088]).items():
  for val in vals:scenarios[name+'_'+key+'_'+str(val)]=dict(start=start,**{key:val})
pred={k:predict(**s) for k,s in scenarios.items()}
save('predictions','scenario west public x y width90 left05 right95 fraction_visible unclipped_x unclipped_y',[[k,i,j,*row] for k,(a,_,__) in pred.items() for i,j,row in zip(t,pub,a)])
save('precheck','scenario west actual_x actual_y model_x model_y error',[[k,*row] for k,(_,__,checks) in pred.items() for row in checks])
obs=read('observed')
assert np.array_equal(obs[:,1],pub[:5])
o=obs[:,[5,6,9]]
def score(a):
 b=a[:5,:3]
 delta=b[-1,:2]-b[0,:2]
 visible=pub[a[:,5]>0]
 return [*delta,np.degrees(np.arctan2(delta[1],delta[0])),np.mean(np.linalg.norm(b[:,:2]-o[:,:2],axis=1)),np.mean(np.abs(b[:,2]-o[:,2])),np.median(b[:,2]),visible[-1] if len(visible) else 0]
summary=[]
for k,(a,v,ch) in pred.items():
 summary.append([k,*score(a),*v,np.mean(ch[1:-1,-1]),np.max(ch[1:-1,-1])])
save('scores','scenario dx dy down_deg mean_position_error mean_width_error median_width last_visible_through_8563 ve vn vu interior_pre_mean interior_pre_max',summary)
print('duration',duration)
for s in summary[:5]:print(s[0],np.round(s[1:],2))
for k in ('long','short','all'):print(k,np.round(pred[k][0][:,[0,1,2,5]],2))
# Digit stress test. Apply perturbations only to the 17 spreadsheet pairs.
rng=np.random.default_rng(20261226)
rows=[]
for mode in ('plusminus2','replace_units'):
 for j in range(250):
  g=en.copy()
  z=sht[:,1:]
  e=rng.integers(-2,3,z.shape) if mode=='plusminus2' else rng.integers(0,10,z.shape)-z%10
  g[4:,1:]+=e
  g[:,1:]-=g[9,1:].copy()
  for start in [1157,1199]:
   a,_,_=predict(start=start,grid=g)
   rows.append([mode,j,start,*score(a)])
save('stress','mode trial start dx dy down_deg mean_position_error mean_width_error median_width last_visible_through_8563',rows)
for mode in ('plusminus2','replace_units'):
 for start in [1157,1199]:
  q=np.array([r[3:] for r in rows if r[0]==mode and r[2]==start])
  print(mode,start,np.round(np.nanmedian(q,axis=0),1),np.sum(np.isnan(q[:,3])))
