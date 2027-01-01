from pathlib import Path
import csv,math
from PIL import Image
from reportlab.lib.utils import ImageReader
from reportlab.lib.colors import HexColor as H
from reportlab.pdfgen.canvas import Canvas
from reportlab.pdfbase import pdfmetrics as pm
from reportlab.pdfbase.ttfonts import TTFont
import os
for k,b in [('R',''),('B','-Bold')]:pm.registerFont(TTFont(k,os.environ.get('FONT_DIR','/usr/share/fonts/truetype/dejavu')+'/DejaVuSans'+b+'.ttf'))
N='#172f45';T='#00695e';K='#253948';M='#445e71';F='#e7f4f2';O='#b2460c';V='#704794'
names={'Horizon':'Horizon Angle','PV':'Projected vertical','Bank':'Bank alone','Additive':'Bank + pitch','Level':'Uncorrected'}
color=dict(PV=T,Additive=O,Level=V,Horizon='#316bb2',Bank='#81661c')
modes={'raw':'Direct stitch','corrected':'With aircraft motion','wind':'Motion and wind'}
def read(s):
 with open('panorama/'+s+'.csv') as f:return [{k:float(v) if k not in ('rule','mode','gap_step') else v for k,v in x.items()} for x in csv.DictReader(f)]
scores=read('scores');paths=read('paths');samples=read('samples');foot=read('footprints')
def pick(d,m,r):return [u for u in d if u['mode']==m and u['rule']==r]
def result(m,r):return next(q for q in pick(scores,m,r) if q['anchor']==-27)
def text(c,x,y,s,size=10,clr=N,b=False,side='l'):
 c.setFillColor(H(clr));c.setFont('B' if b else 'R',size)
 {'l':c.drawString,'r':c.drawRightString,'c':c.drawCentredString}[side](x,c._pagesize[1]-y,s)
def rect(c,x,y,w,h,clr):
 c.setFillColor(H(clr));c.rect(x,c._pagesize[1]-y-h,w,h,fill=1,stroke=0)
def line(c,p,clr,width=1,dash=()):
 c.setStrokeColor(H(clr));c.setLineWidth(width);c.setDash(list(dash))
 a=c.beginPath()
 for i,(x,y) in enumerate(p):(a.moveTo if i==0 else a.lineTo)(x,c._pagesize[1]-y)
 c.drawPath(a);c.setDash([])
def dot(c,x,y,clr,r=2):
 c.setFillColor(H(clr));c.circle(x,c._pagesize[1]-y,r,fill=1,stroke=0)
def signed(q,n=2):return f'{q:.{n}f}°'.replace('-','−')
def photo(c,x,y,w,m,r,big=False):
 h=w*11/16
 im=Image.open('panorama/'+m+'-'+r+'.png')
 if not big:im.thumbnail((970,670),Image.Resampling.LANCZOS)
 c.drawImage(ImageReader(im),x,c._pagesize[1]-y-h,w,h)
 a=pick(foot,m,r)
 for u,k in [(a[0],T),(a[-1],O)]:
  X=x+w*(15+u['mosaicPan'])/16;Y=y+w*(-26-u['mosaicEl'])/16
  dot(c,X,Y,'#ffffff',4.5 if big else 2.6);dot(c,X,Y,k,3.3 if big else 1.8)
 if big:
  for i in [0,5,10,15]:
   X=x+w*(15-i)/16;line(c,[(X,y+h),(X,y+h+4)],M,.6);text(c,X,y+h+15,str(i)+'°',9,M,side='c')
  for i in [27,29,31,33,35,37]:
   Y=y+w*(i-26)/16;text(c,x-4,Y+3,'−'+str(i)+'°',9,M,side='r')
  text(c,x+w/2,y+h+30,'Degrees left from the starting view',9,M,side='c')
 c.setStrokeColor(H('#cddade'));c.setLineWidth(.6);c.rect(x,c._pagesize[1]-y-h,w,h,stroke=1,fill=0)
def chart(c,x,y,w,h,mode,kind,rules):
 el=kind=='El';lo,hi=(-42,-25) if el else (-30,1)
 X=lambda f:x+w*(f-408)/557
 Y=lambda v:y+h*(hi-v)/(hi-lo)
 for v in ([-27,-31,-35,-39,-42] if el else [0,-10,-20,-30]):
  line(c,[(x,Y(v)),(x+w,Y(v))],'#cbd7de',.5)
  text(c,x-4,Y(v)+3,signed(v,0),8,M,side='r')
 for v in [408,600,800,965]:text(c,X(v),y+h+13,str(v),8,M,side='c')
 for st,ed in [(632,640),(780,784)]:rect(c,X(st),y,X(ed)-X(st),h,'#ede5d7')
 d=pick(samples,mode,'PV')
 for u in d:
  dot(c,X(u['frame']),Y(u['display' if el else 'bearing']),N,1.15)
 for r in rules:
  q=pick(paths,mode,r)
  points=[(X(u['frame']),Y(u[kind])) for u in q if u['frame']<=964]+[(X(965),Y(result(mode,r)['endEl' if el else 'endPan']))]
  line(c,points,color[r],1.6 if r=='PV' else 1.3,{'Level':(4,2),'Additive':(1.6,1.6)}.get(r,()))
def grid(c,y):
 for j,m in enumerate(['raw','corrected']):
  x=46+j*266
  text(c,x,y+14,modes[m],11,T,True)
  text(c,x+249,y+14,'Camera at 965',8,M,side='r')
  for i,r in enumerate(names):
   top=y+23+i*98
   photo(c,x,top,134,m,r)
   q=result(m,r)
   text(c,x+142,top+19,names[r],9.2,N,True)
   text(c,x+142,top+41,'Elevation',8.4,M);text(c,x+249,top+41,signed(q['endEl']),9,N,True,'r')
   text(c,x+142,top+58,'Left sweep',8.4,M);text(c,x+249,top+58,signed(-q['endPan']),9,N,True,'r')
 return y+514
def compare(c,y):
 for i,(r,label) in enumerate([('ref','Comparison points'),('PV','PV'),('Level','Uncorrected'),('Additive','Bank + pitch')]):
  x=51+[0,155,243,388][i];clr=color.get(r,N)
  if i==0:
   for j in range(5):dot(c,x+4*j,y+11,clr,1.3)
  else:line(c,[(x,y+11),(x+18,y+11)],clr,1.6,[(0,),(),(4,2),(1.6,1.6)][i])
  text(c,x+23,y+14,label,9,clr,True)
 for j,m in enumerate(['raw','corrected']):
  x=77+j*265;text(c,x,y+37,modes[m],11,N,True)
  for n,k in enumerate(['El','pan']):
   top=y+58+145*n
   text(c,x,top-5,['Elevation','Bearing change (left is negative)'][n],9,M,True)
   chart(c,x,top,215,107,m,k,['Additive','Level','PV'])
 return y+331
def anchor(c,y):
 for j,m in enumerate(['raw','corrected']):
  x=75+j*264;top=y+33
  text(c,x,top-15,modes[m],10,N,True)
  ma=[1.5,4.5][j]
  X=lambda a:x+215*(a+27.5);Y=lambda v:top+104*(1-v/ma)
  for v in [0,ma/3,ma*2/3,ma]:
   line(c,[(x,Y(v)),(x+215,Y(v))],'#cbd7de',.6)
   text(c,x-4,Y(v)+3,signed(v,1),8,M,side='r')
  for a in [-27.5,-27,-26.5]:text(c,X(a),top+118,signed(a,1),8,M,side='c')
  for r in ['Additive','PV','Horizon','Level']:
   line(c,[(X(q['anchor']),Y(q['elRMS'])) for q in pick(scores,m,r)],color[r],1.5,{'Level':(5,2),'Horizon':(2,2)}.get(r,()))
 for i,r in enumerate(['PV','Horizon','Additive','Level']):
  x=64+126*i;line(c,[(x,y+171),(x+18,y+171)],color[r],1.6,{'Level':(5,2),'Horizon':(2,2)}.get(r,()))
  text(c,x+22,y+174,{'PV':'PV'}.get(r,names[r]),9,color[r],True)
 return y+185
def atlas():
 c=Canvas('GoFast-Panorama-Atlas-r6.pdf',pagesize=(1060,880),invariant=1)
 c.setTitle('GoFast | Ten sea mosaics and the recovered sightlines');c.setAuthor('UAP Reconstructions')
 for i,r in enumerate(names):
  rect(c,42,27,976,2,T);text(c,42,47,'GOFAST     /     PANORAMA ATLAS     •     STUDY 04 COMPANION     •     R6',10,T,True)
  text(c,1018,47,f'{i+1}   /   6',10,T,True,'r')
  text(c,42,83,names[r],27)
  text(c,42,106,'Water as mapped from the starting position. Green marks frame 408 and orange marks frame 964. Both panels use the same angular scale.',12,M)
  for j,m in enumerate(['raw','corrected']):
   x=77+500*j;text(c,x,136,modes[m],14,T,True)
   photo(c,x,146,431,m,r,True)
   u=result(m,r)
   text(c,x,502,'Camera at frame 965',11,M,True)
   text(c,x+431,502,signed(u['endEl'])+' elevation    /    '+signed(-u['endPan'])+' left',12,N,True,'r')
   for k,kind in enumerate(['El','pan']):
    xx=x+k*230
    text(c,xx,536,['Elevation','Bearing change'][k],10,N,True)
    chart(c,xx,550,197,107,m,kind,[r])
    text(c,xx,689,'RMS error   '+signed(u['elRMS' if k==0 else 'panRMS'],3),10,color[r],True)
  rect(c,42,710,976,118,F)
  for n,t in enumerate(['Read the photographs and the charts separately. The camera moves in the right column, so the final water patch seen from the first','position has a different elevation from the camera’s last sightline. The image edges reflect crops and masking. Zoom in to inspect texture.','The colored lines show the camera estimates against video frame. Dark dots show elevation at 93 possible updates or the bearing estimate','from displayed azimuth plus modeled heading change. Beige stripes span filled gaps. The frame 965 estimates interpolate frames 964 and 968.','Navy GOFAST video, grayscale with local contrast enhanced. The target and display markings were masked where possible.']):
   text(c,56,730+n*20,t,11,N,n==0)
  text(c,42,852,'0.700° across 426 pixels    •    −27° start    •    25,000 ft    •    369 kt    •    No wind in these two cases    •    No target trajectory imposed',10,M)
  c.showPage()
 rect(c,42,27,976,2,T);text(c,42,47,'GOFAST     /     PANORAMA ATLAS     •     STUDY 04 COMPANION     •     R6',10,T,True)
 text(c,1018,47,'6   /   6',10,T,True,'r')
 text(c,42,85,'The water behind the strips',26,N,True)
 text(c,42,112,'Enlargements centered on the water footprint of frame 700 in each mosaic. Each window spans 1.50° horizontally and 0.75° vertically.',12,M)
 for j,m in enumerate(['raw','corrected']):
  x=243+394*j;text(c,x,149,modes[m],13,T,True)
  for i,r in enumerate(names):
   y=162+129*i
   a=next(q for q in pick(foot,m,r) if q['frame']==700)
   X=round((15+a['mosaicPan'])*256);Y=round((-26-a['mosaicEl'])*256)
   im=Image.open('panorama/'+m+'-'+r+'.png').crop((X-192,Y-96,X+192,Y+96))
   c.drawImage(ImageReader(im),x,880-y-120,240,120)
   c.setStrokeColor(H('#ccdbde'));c.setLineWidth(.6);c.rect(x,880-y-120,240,120,stroke=1,fill=0)
   if not j:text(c,42,y+63,names[r],13,N,True)
   text(c,x+253,y+52,'From start',9,M,True)
   text(c,x+253,y+69,signed(-a['mosaicPan'])+' left',10,N)
   text(c,x+253,y+84,signed(a['mosaicEl'])+' elevation',10,N)
 text(c,42,830,'The numbers locate each crop in the first view. They are not camera readings at frame 700. White gaps contain no usable water imagery.',11,M)
 text(c,42,850,'Local contrast was increased for visibility. Seams, repeated texture and edge steps can result from blending, cropping and missing coverage.',11,M)
 c.showPage()
 c.save()
if __name__=='__main__':atlas()
