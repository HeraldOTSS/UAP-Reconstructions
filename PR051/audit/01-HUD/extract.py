from pathlib import Path
import csv, subprocess, hashlib, urllib.request
from PIL import Image,ImageDraw
from streak import locate,np
def read(name,url,sha,first,last,h,w):
    if not Path(name).exists(): urllib.request.urlretrieve(url,name)
    if hashlib.sha256(Path(name).read_bytes()).hexdigest()!=sha: raise ValueError(name+' differs')
    buf=subprocess.check_output(['ffmpeg','-v','error','-i',name,'-map','0:v:0','-vf',f"select='between(n,{first},{last})',format=gray",'-fps_mode','passthrough','-f','rawvideo','-'])
    return np.frombuffer(buf,np.uint8).reshape(last-first+1,h,w)
def table(name,rows):
    with open(name,'w',newline='') as f: csv.writer(f).writerows(rows)
def strips(name,arr,first,boxes,step):
    im=Image.new('L',(100+sum(x2-x1+12 for x1,y1,x2,y2 in boxes),step*len(arr)))
    d=ImageDraw.Draw(im)
    for i,f in enumerate(arr):
        d.text((7,i*step+step//2-6),str(first+i),fill=255)
        x=85
        for box in boxes:
            im.paste(Image.fromarray(f).crop(box),(x,i*step)); x+=box[2]-box[0]+12
    im.save(name)
a=read('west.mov','https://sitrec.s3.us-west-2.amazonaws.com/1/Syria%20Combined%20Clip%20B%2029.97-8b0bbf42b44a.mov','8b0bbf42b44a439e1bf03546784ca4e6c4094159db5fec994cd5db96c495d0f1',1194,1216,1080,1920)
b=read('public.mp4','https://assets.realufo.org/videos/wargov/DOD_111719715.mp4','b35f5e5472fcef03a7e662d09a1964dfd81a4559d2595c1d416d0ea35463ffb1',8548,8565,720,1280)
strips('HUD.png',a,1194,[(25,202,335,260),(1630,695,1880,784)],95)
strips('West-motion.png',a[8:21],1202,[(480,260,1920,474)],220)
strips('Public-motion.png',b[1:],8549,[(330,190,1280,332)],146)
rows=[['public_frame','pts_s','mean_absolute_change_0_255']+[f'{k}_{w}' for w in [20,32,48] for k in ['x','y','score']]]
for i,f in enumerate(b[1:],8549):
    rows.append([i,round(i/30,6),round(float(np.abs(f.astype(float)-b[i-8549]).mean()),6)]+[v for w in [20,32,48] for v in locate(f,w)])
table('public.csv',rows)
sheet={int(i):(int(e),int(n)) for i,e,n in map(str.split,open('sheet.txt'))}
rows=[['west_frame','west_pts_s','sheet_frame_if_aligned','visual_E_candidate','visual_N_candidate','mode','sheet_E','sheet_N']]
E={}
for i,e,n,m in map(str.split,open('readings.txt')):
    j=int(i)-1
    E[j]=int(e[:-1]+'0') if '?' not in e[:-1] else None
    rows.append([i,round(int(i)*1001/30000,6),j,e,n,m,*sheet.get(j,('',''))])
table('PR051-HUD.csv',rows)
rows=[['sheet_first','sheet_last','sheet_endpoint_rate','sheet_OLS_rate','min_endpoint_rate','max_endpoint_rate']]
for lo,hi in [(1198,1203),(1204,1210),(1204,1211),(1198,1204)]:
    y=[sheet[j][0] for j in range(lo,hi+1)]
    delta=E[hi]-E[lo]; t=hi-lo
    rows.append([lo,hi]+[round(float(z),5) for z in [(y[-1]-y[0])/t,np.polyfit(range(t+1),y,1)[0],(delta-9)/t,(delta+9)/t]])
table('rates.csv',rows)
