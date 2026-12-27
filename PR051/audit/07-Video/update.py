from PIL import Image,ImageDraw,ImageFont
import csv,subprocess,functools
bg='#0b1724';white='#f3f6f7';mint='#5fe1c4';gold='#ffbd60';muted='#b2c4d2';line='#2b4154'
@functools.lru_cache(None)
def font(n,b):return ImageFont.truetype('Inter_'+('700Bold' if b else '400Regular')+'.ttf',n)
def text(x,y,s,n=23,c=white,b=False,anchor='lm'):
 f=font(n,b)
 if anchor=='lm':assert x+f.getlength(s)<1270,s
 d.text((x,y),s,font=f,fill=c,anchor=anchor)
def ln(a,b,c=line,w=2):d.line([a,b],c,w)
def dot(x,y,c):d.ellipse((x-8,y-8,x+8,y+8),fill=c)
def footer(a,b):
 text(48,616,a,25,white,True);text(48,663,b,21,muted)
def base(s):
 text(48,40,'PR051    /    SYRIA    /    2021',18,mint,True);ln((48,69),(1232,69))
 text(48,119,s,39,white,True)
def column(file,i):return [float(r[i]) for r in list(csv.reader(open('../05-Validation/'+file+'.csv')))[1:6]]
obs=column('observed',5);smooth=column('prediction',2)
proc=subprocess.Popen('ffmpeg -v error -i PR051-Demonstration.mp4 -frames:v 936 -pix_fmt rgb24 -f rawvideo -'.split(),stdout=subprocess.PIPE)
enc=subprocess.Popen('ffmpeg -y -v error -f rawvideo -pix_fmt rgb24 -s 1280x720 -r 24 -i - -an -c:v libx264 -threads 5 -preset veryfast -crf 16 -pix_fmt yuv420p -movflags +faststart PR051-Reconstruction.mp4'.split(),stdin=subprocess.PIPE)
for i in range(65*24):
 t=i/24
 im=Image.frombytes('RGB',(1280,720),proc.stdout.read(1280*720*3)) if t<39 else Image.new('RGB',(1280,720),bg)
 d=ImageDraw.Draw(im)
 if 39<=t<47:
  base('Does smoothing the camera track improve the fit?')
  for x,s in [(48,'MEASUREMENT'),(674,'VIDEO'),(851,'DIRECT'),(1070,'SMOOTH')]:text(x,196,s,19,muted,True)
  for j,(s,a,b,c) in enumerate([('Movement to the right','494 px','535 px','515 px'),('Movement downward','23 px','40 px','36 px'),('Mean position error','—','54 px','79 px'),('Mean width error','—','47 px','39 px')]):
   y=252+j*67;ln((48,y-32),(1232,y-32));text(48,y,s,25);text(674,y,a,27,mint,True);text(851,y,b,27,gold,True);text(1070,y,c,27,white,True)
  text(48,530,'Both models include aircraft motion, a trial object range of 10 km and 74 ms of effective blur.',22,muted)
  footer('Smoothing improves the total shift but makes the position errors larger.','The direct model joins HUD readings with straight lines. The smooth model allows some error in the readings.')
 elif 47<=t<56:
  base('The distance looks right. The positions are off.')
  text(48,182,'HORIZONTAL CENTER   /   PIXELS FROM LEFT EDGE',18,muted,True)
  for j,(label,c) in enumerate([('Recorded',mint),('Smooth model',gold)]):
   dot(841+j*180,181,c);text(856+j*180,181,label,19,c)
  for j in range(5):
   y=242+j*62;text(48,y,str(8555+j),21,muted);ln((150,y),(1110,y))
   if t>=47+j*.85:
    x=150+obs[j]*.75;z=150+smooth[j]*.75
    ln((x,y),(z,y),white,3);dot(x,y,mint);dot(z,y,gold)
    text(1228,y,'+%.0f px'%(smooth[j]-obs[j]),21,gold,True,'rm')
  for x in [0,320,640,960,1280]:text(150+.75*x,539,str(x),18,muted,False,'mm')
  footer('The smooth model puts the streak too far right in all five frames.','In the last frame shown, about 30% of its simulated samples already lie beyond the image edge.')
 elif t>=56:
  base('What can the streak establish?')
  for j,(a,b) in enumerate([('01    The camera can create a rapid apparent departure.','Both simulations keep the object moving at constant velocity.'),('02    The exact path remains unresolved.','Changing the timing to improve the streak makes the background fit worse.'),('03    The object’s true acceleration is unknown.','The footage alone cannot tell us whether the object changed speed.')]):
   y=219+j*126;text(48,y,a,29,mint if j==0 else white,True);text(130,y+45,b,23,muted)
  footer('PR051   /   A test of the camera-motion explanation','DVIDS 1007707   •   Mick West’s Combined Clip B   •   Public frame numbers start at zero.')
 n=sum(t>=u for u in [6,15,24,32,39,47,56])
 d.rectangle((852,5,1279,65),fill=bg);text(1232,40,'0%d   /   08     '%(n+1)+['THE CLAIM','POINTING','SIMULATION','FRAME CHECK','CONTROLS','TWO MODELS','POSITION ERROR','LIMITS'][n],18,muted,True,'rm')
 d.rectangle((0,708,1279,719),fill=bg);ln((0,715),(int(1280*t/65),715),mint,5)
 enc.stdin.write(im.tobytes())
enc.stdin.close()
assert enc.wait()==proc.wait()==0
