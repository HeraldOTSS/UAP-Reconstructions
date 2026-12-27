import os,subprocess,hashlib,urllib.request
from scipy.ndimage import uniform_filter,gaussian_filter1d
from PIL import Image,ImageDraw
from original import *
def decode(name,url,digest,t,n,h,w):
 if not os.path.exists(name):urllib.request.urlretrieve(url,name)
 assert hashlib.sha256(open(name,'rb').read()).hexdigest()==digest
 buf=subprocess.check_output(['ffmpeg','-v','error','-ss',str(t),'-i',name,'-vf','format=gray','-frames:v',str(n),'-fps_mode','passthrough','-f','rawvideo','-'])
 return np.frombuffer(buf,np.uint8).reshape(n,h,w)
a=decode('west.mov','https://sitrec.s3.us-west-2.amazonaws.com/1/Syria%20Combined%20Clip%20B%2029.97-8b0bbf42b44a.mov','8b0bbf42b44a439e1bf03546784ca4e6c4094159db5fec994cd5db96c495d0f1',38,66,1080,1920)
o=Image.new('L',(4*270,12*115));z=Image.new('L',(4*245,12*80));rows=[]
for j,F in enumerate(a[18:]):
 f=F[270:650,500:1100]
 s=uniform_filter(f.astype(float),20)
 v,u=np.unravel_index(s.argmax(),s.shape)
 yy,xx=np.indices(f.shape)
 y,x=np.where((f>s.max()*.72)&(abs(xx-u)<42)&(abs(yy-v)<32))
 pos=m@np.r_[np.array([x.mean()+500,y.mean()+270])*2/3,1]
 rows.append([j+1157,*pos])
 l=j%4*270;r=j//4*115
 o.paste(Image.fromarray(F[715:830,1650:1880]),(l+40,r))
 ImageDraw.Draw(o).text((l,r+45),str(j+1157),255)
 z.paste(Image.fromarray(f).resize((240,80)),(j%4*245,j//4*80))
o.save('hud.png');z.save('compact.jpg',quality=92);save('centers','west x y',rows)
a=decode('public.mp4','https://assets.realufo.org/videos/wargov/DOD_111719715.mp4','b35f5e5472fcef03a7e662d09a1964dfd81a4559d2595c1d416d0ea35463ffb1',285,14,720,1280)
save('bands','public left_y right_y',[[8550+i,*[320+np.argmax(np.gradient(gaussian_filter1d(f[:,x:x+195].mean(1),15))[320:680]) for x in (265,700)]] for i,f in enumerate(a)])
