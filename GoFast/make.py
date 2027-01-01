import visuals as v
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.colors import HexColor as H
from reportlab.pdfbase import pdfmetrics as pm
from reportlab.pdfbase.ttfonts import TTFont
from pathlib import Path
import csv,zipfile,io,os
for k,b in [('R',''),('B','-Bold')]:pm.registerFont(TTFont(k,os.environ.get('FONT_DIR','/usr/share/fonts/truetype/dejavu')+'/DejaVuSans'+b+'.ttf'))
C=Canvas('PV-Companion-r6.pdf',pagesize=(612,792),invariant=1)
C.setTitle('Can a GoFast panorama recover elevation?');C.setAuthor('UAP Reconstructions')
N='#172f45';T='#00695e';K='#253948';M='#445e71';F='#e7f4f2'
def box(x,y,w,h,k):C.setFillColor(H(k));C.rect(x,792-y-h,w,h,fill=1,stroke=0)
def txt(x,y,s,z=10,f='R',k=K,right=False):
 C.setFillColor(H(k));C.setFont(f,z);(C.drawRightString if right else C.drawString)(x,792-y,s)
def lag(y):
 with zipfile.ZipFile('data/GoFast-Timing-Transfer.zip') as z:
  a=[(int(r['frame']),float(r['elResidual'])) for r in csv.DictReader(io.StringIO(z.read('predictions.csv').decode())) if r['model']=='sync' and r['phase']=='test']
 x=lambda i:82+(i-437)*466/522
 h=lambda e:y+19-e*23
 box(82,h(.5),466,23,'#d7f0e9')
 for v in [0,-1,-2]:
  box(82,h(v),466,.55,'#acbdc9')
  txt(76,h(v)+3,str(v)+'°',8.5,'R',M,True)
 for i in [437,557,677,797,917,959]:txt(x(i)-8,h(-2.6)+14,str(i),8,'R',M)
 txt(111,h(-2.6)+14,'Frame',8,'R',M)
 for i,e in a:
  C.setFillColor(H(N if abs(e)<=.5 else '#a04c11'));C.circle(x(i),792-h(e),1.6,fill=1,stroke=0)
 return y+98
def sample(y):
 data=list(csv.DictReader(io.StringIO(zipfile.ZipFile('data/GoFast-Comparative-Rerun.zip').read('readings.csv').decode())))
 for j,label in enumerate(['Frame','Elevation']):
  txt(46,y+17+25*j,label,9,'B',N)
  for n in range(479,492):
   x=118+(n-479)*34.5
   mark=n%6==5
   box(x,y+25*j,33,24,T if mark else '#eef3f6')
   txt(x+4,y+17+25*j,str(n) if not j else '−'+str(abs(int(float(data[n]['El']))))+'°',9,'B' if mark else 'R','#ffffff' if mark else N)
 return y+53
def wrap(s,z,w,f):
 out=[];v=''
 for t in s.split():
  if pm.stringWidth((v+' '+t).strip(),f,z)>w:out.append(v);v=''
  v=(v+' '+t).strip()
 return out+[v]
pages=Path('paper.md').read_text().split('\n# ')
for p,page in enumerate(pages,1):
 box(46,27,520,2,T);txt(46,46,'UAP RECONSTRUCTIONS     /     STUDY 04     +     COMPANION',8.4,'B',T);txt(566,46,'REVIEW DRAFT 6     •     01 JAN 2027',8.3,'B',M,True)
 title,*lines=page.lstrip('# ').splitlines();txt(46,85,title,min(24,519/pm.stringWidth(title,'B',1)),'B',N);y=98
 row=0
 for line in lines:
  if not line:continue
  if line.startswith('|'):
   cells=line.strip('|').split('|');n=len(cells);w=(362 if n==5 else 318)/(n-1)
   box(46,y,520,22,N if row==0 else '#eff3f6' if row%2 else '#f7f9fa')
   for j,s in enumerate(cells):
    f='B' if not row else 'R'
    txt(56 if j==0 else 556-(n-j-1)*w,y+14.8,s,min(9.6,((149 if n==5 else 195) if j==0 else w-4)/pm.stringWidth(s,f,1)),f,'#ffffff' if not row else K,j>0)
   y+=22;row+=1;continue
  if line=='!lag':y=lag(y);continue
  if line=="!sample":y=sample(y);continue
  if line.startswith('!'):y=getattr(v,line[1:])(C,y);continue
  row=0
  if line.startswith('##'):txt(46,y+16,line[3:],13.2,'B',T);y+=25;continue
  call=line.startswith('>');cap=line.startswith('~')
  z=9.1 if cap else 10.1 if p in (4,5,8,9,10) else 10.65;h=z*1.41;f='B' if call else 'R'
  arr=wrap(line.lstrip('>~ '),z,490 if call else 518,f)
  if call:box(46,y,520,len(arr)*h+18,F);box(46,y,3,len(arr)*h+18,T);y+=9
  if cap:y+=5
  for s in arr:txt(60 if call else 46,y+z,s,z,f,M if cap else N if call else K);y+=h
  y+=17 if call else 10
 print(p,round(y))
 assert y < 743, (p,y)
 box(46,749,520,.7,'#b5cad0');txt(46,766,'GIMBAL   /   GOFAST      •      ORIENTATION AND BACKGROUND MOTION',8,'B',M);txt(566,766,str(p)+'   /   10',8,'B',T,True)
 C.showPage()
C.save()
