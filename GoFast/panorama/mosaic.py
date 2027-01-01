"""Sea texture in the angular coordinates of the first frame. Run after calculate.py."""
from calculate import *
from PIL import Image
from scipy.ndimage import gaussian_filter, map_coordinates, distance_transform_edt,maximum_filter
import hashlib,subprocess
from math import sin,cos,tan,atan2,asin,hypot,sqrt,radians as rad,degrees as deg
W=256
f=213/tan(rad(.7)/2)
def photos(video):
 assert hashlib.sha256(Path(video).read_bytes()).hexdigest()=='02ec3458ad40d9db1d5385291c3fba53bfa7cf68113335a58e602967784cd559'
 raw=subprocess.check_output(['ffmpeg','-loglevel','error','-i',video,'-vf',r'select=between(n\,408\,964)*not(mod(n\,4))','-fps_mode','passthrough','-pix_fmt','gray','-f','rawvideo','-'])
 a=np.frombuffer(raw,'u1').reshape(140,480,640)
 mask=np.zeros((480,640),bool);mask[72:390,119:515]=1
 for x,y,u,v in [(119,72,160,157),(125,207,199,251),(215,133,424,232),(294,216,345,267),(395,132,515,214),(459,77,515,390),(119,365,245,391),(252,364,353,390)]:
  mask[y:v,x:u]=0
 edge=np.minimum(1,distance_transform_edt(mask)/16).astype('f')
 out=[]
 for q in a:
  w=edge*(maximum_filter(q,size=9)<171)
  sm=gaussian_filter(q.astype('f'),.95)
  norm=gaussian_filter(sm*w,11)/np.maximum(.0001,gaussian_filter(w,11))
  out.append((np.clip(128+8*(sm-norm),15,240).astype('f'),w*w))
 return out
def render(g,rule,mode,imgs,reg):
 # World axes right, forward, down. Each ray to the plane z=1 is a homogeneous point.
 # On each link use the vertical depth at the old ray's spherical intercept.
 pos=np.zeros(2);M=np.zeros((11*W,16*W),'f');A=np.zeros_like(M)
 track=[];errors=[];prev=None
 for n,row in enumerate(g.itertuples()):
  j=row.frame
  if j>964:break
  p=rad(row.pan);e=rad(row.El);a=rad(az[j]);r=roll(rule,b[j],a,e,3.6)
  x=np.array([cos(p),-sin(p),0])
  y=np.array([sin(e)*sin(p),sin(e)*cos(p),cos(e)])
  z=np.array([cos(e)*sin(p),cos(e)*cos(p),-sin(e)])
  B=np.stack([x*cos(r)+y*sin(r),-x*sin(r)+y*cos(r),z])
  if prev is not None:
   ray=B@np.r_[prev-pos,1]
   uv=f*ray[:2]/ray[2]
   errors.append(np.linalg.norm(uv-reg.loc[j-4,['x','y']].to_numpy(float)))
  prev=pos+z[:2]/z[2]
  pan=deg(atan2(*prev));el=-deg(atan2(1,np.linalg.norm(prev)))
  track.append([mode,rule,j,pan,el,pos[0],pos[1]])
  cx,cy=int(W*(15+pan)),int(W*(-el-26))
  sz=int(.65*W)
  Y,X=np.mgrid[cy-sz:cy+sz,cx-sz:cx+sz]
  assert X.min()>=0 and X.max()<M.shape[1] and Y.min()>=0 and Y.max()<M.shape[0]
  P=np.deg2rad(X/W-15);L=1/np.tan(np.deg2rad(26+Y/W))
  xx=L*np.sin(P)-pos[0];yy=L*np.cos(P)-pos[1]
  U,V,F=[u*xx+v*yy+w for u,v,w in B]
  q=[240+f*V/F,320+f*U/F]
  photo,mask=imgs[n]
  weight=map_coordinates(mask,q,order=1)
  roi=np.s_[cy-sz:cy+sz,cx-sz:cx+sz]
  M[roi]+=map_coordinates(photo,q,order=1)*weight
  A[roi]+=weight
  if mode!='raw':
   R=6371000.;H=7620.;u=-(R+H)*sin(e);v=H*(2*R+H)
   depth=-sin(e)*v/(u+sqrt(u*u-v))
   t=9.80665*tan(b[j+2])*DT/(369*1852/3600)
   angle=p-a+t/2
   pos+=369*1852/3600*DT*np.sinc(t/(2*np.pi))/depth*np.array([sin(angle),cos(angle)])
 print(mode,rule,max(errors),track[-1][3:5],flush=True)
 assert max(errors)<1.e-6
 im=np.where(A>.008,M/np.maximum(A,1.e-6),255).astype('uint8')
 Image.fromarray(im).save(src/(mode+'-'+rule+'.png'),optimize=True)
 return track
if __name__=='__main__':
 imgs=photos(sys.argv[1]);reg=register().interpolate()
 df=pd.read_csv(src/'paths.csv');tracks=[]
 for (mode,r),g in df.query("mode!='wind'").groupby(['mode','rule']):
  tracks.extend(render(g,r,mode,imgs,reg))
 pd.DataFrame(tracks,columns='mode rule frame mosaicPan mosaicEl eastRef forwardRef'.split()).to_csv(src/'footprints.csv',index=False)
