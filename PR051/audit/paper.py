from reportlab.pdfgen.canvas import Canvas
from reportlab.pdfbase import pdfmetrics as pm
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.colors import HexColor
from reportlab.platypus import Paragraph
from reportlab.lib.styles import ParagraphStyle
from PIL import Image
for k,f in [('I','400Regular'),('B','700Bold')]:pm.registerFont(TTFont(k,'07-Video/Inter_'+f+'.ttf'))
pm.registerFontFamily('I',normal='I',bold='B')
c=Canvas('PR051-Paper.pdf',pagesize=(612,792))
c.setTitle('Does the 2021 Syria video require instantaneous acceleration?')
c.setAuthor('Eric Feldkamp')
navy='#102C42';ink='#23394A';teal='#006D65';grey='#496375';light='#EAF4F2';copper='#A64323'
def box(x,y,w,h,col):
 c.setFillColor(HexColor(col));c.rect(x,792-y-h,w,h,fill=1,stroke=0)
def tx(x,y,s,n=10,b=False,col=ink,right=False):
 c.setFont('B' if b else 'I',n);c.setFillColor(HexColor(col))
 (c.drawRightString if right else c.drawString)(x,792-y,s)
def par(s,n=11,gap=11,col=ink,ld=1.43):
 if c.getPageNumber() in (4,5,6,7) and n==11:n=10.4;ld=1.37;gap=9
 global y
 q=Paragraph(s,ParagraphStyle('p',fontName='I',fontSize=n,leading=n*ld,textColor=HexColor(col)))
 h=q.wrap(510,740)[1];q.drawOn(c,51,792-y-h);y+=h+gap
def h(s):
 global y
 tx(51,y+16,s,15,True,navy);y+=25
def page(i,tag,title):
 global y
 box(0,0,612,6,teal);tx(51,37,'PR051    /    IMAGE ANALYSIS',9,True,teal);tx(561,37,tag,9,True,grey,True)
 box(51,49,510,1,'#C3D4D9');box(51,746,510,1,'#C3D4D9')
 tx(51,765,'ERIC FELDKAMP     /     27 DECEMBER 2026',8,True,grey);tx(561,765,f'{i}    /    7',9,True,teal,True)
 y=66;par('<b>'+title+'</b>',25 if i>1 else 28,15,navy,1.14)
def finish():
 print(c.getPageNumber(),round(y));c.showPage()
def fig(file,cap):
 global y
 w,h=Image.open(file).size;hh=520*h/w
 c.drawImage(file,46,792-y-hh,width=520,height=hh);y+=hh+4;par(cap,9.2,15,grey,1.34)
def table(rows,edges):
 global y
 for i,r in enumerate(rows):
  box(51,y,510,24,navy if not i else light if i%2 else '#F4F7F9')
  for j,(s,x) in enumerate(zip(r,edges)):
   assert pm.stringWidth(s,'B' if not i else 'I',9.5)<(x-edges[j-1]-6 if j>1 else 510),s
   tx(x,y+16,s,9.5,not i,white if not i else ink,j>0)
  y+=24
 y+=12
white='#FFFFFF'
page(1,'RESEARCH NOTE','Does the 2021 Syria video require instantaneous acceleration?')
par('<b>No.</b> A change in the camera’s aim can produce a rapid departure even when the object keeps the same speed and direction. The simulations reproduce the broad movement. They miss enough detail that we cannot tell whether the object itself changed speed.',13,16,teal)
par('In the infrared video known as PR051, a bright spot becomes a streak and disappears to the right. Across five frames, its brightness center moves 494 pixels right and 23 pixels down. That takes about 0.13 seconds of playback. What moved so quickly?')
fig('02-Control/PR051-Control.png','<b>Figure 1.</b> The same recording contains two earlier streaks. Gold marks show estimated brightness centers. The earlier panels skip alternate frames. Compare the elapsed times below the panels. [1, 2]')
h('The argument in three steps')
par('<b>1. The camera changes its aim.</b> The point on the ground under the crosshair slows eastward and turns north. That change matters even if the object is airborne.')
par('<b>2. The same object can appear to take off.</b> Keep the simulated object on one straight path. Continuing the earlier scan gives 14 pixels of drift to the left. Following the displayed coordinates gives 535 pixels to the right.')
par('<b>3. The exact motion is still uncertain.</b> A smoother reconstruction comes closer to the total distance but puts the streak too far right in every measured frame. That difference limits what we can conclude.')
finish()
page(2,'01    /    THE OBSERVATION','What the crosshair tells us')
par('One argument for sudden acceleration starts with a diagonal arrow. If camera movement caused the departure, the argument goes, the bright spot should travel in the same direction as the background. Instead it moves almost horizontally. [3]')
par('That comparison assumes the two images should move together. Think of filming a roadside sign from a moving car. As you turn the camera to follow the sign, the distant hills slip past it. If you slow the turn, the sign can leave the frame quickly even though it has stood still the entire time.')
h('Three different paths')
par('The aircraft carries the camera. The object lies somewhere along a line of sight. Extend the crosshair’s line of sight until it meets the terrain. We call the path of that estimated point the <b>ground-intercept track</b>. The display gives us a way to estimate this third path. Its coordinates cannot locate an airborne object without more information.')
par('The on-screen display (HUD) reports position along two map axes. <b>Easting</b> increases to the east. <b>Northing</b> increases to the north. The camera looks roughly 14° east of north, so a change along either axis can affect the horizontal position on screen.')
table([['West frames','East change','North change','East per interval'],['1157–1204','+303 m','+32 m','6.45 m'],['1199–1204','+28 m','+15 m','5.60 m'],['1204–1207','+7 m','0 m','2.33 m'],['1207–1211','+5 m','+49 m','1.25 m']],[61,280,405,551])
par('<b>Table 1.</b> Changes in the displayed ground coordinates. The second row is part of the first. These are endpoint averages over unequal windows. They describe the ground intercept, not aircraft speed. [2]',9.2,14,grey)
h('The streak and the background separate')
par('During the final five frames, two parts of a background boundary move down 80 and 71 pixels. The streak center moves down only 23. During an earlier rightward pass another band moves up 52–56 pixels while the spot rises about 7. A band can change shape or slope, so these measurements give only a vertical comparison. They cannot establish a full background motion vector.')
par('The displayed mode changes from RPOINT to RATE and then RATE G around the departure. The video does not tell us who or what commanded that change, or exactly when the display caught up with the scene.',10.4,8,grey)
finish()
page(3,'02    /    THE EXPERIMENT','Change the aim. Keep the object moving.')
par('We placed a virtual camera on a moving aircraft and aimed it at the ground coordinates read from the display. We used two views of the compact spot, 47 intervals apart, to place a trial object along two sightlines. Connecting those positions at constant velocity gave us a path to extend through the departure.')
par('The test asks what the camera would see along that path. The final streak’s measured speed, location and length did not set the object’s velocity. The model <b>does</b> use ground coordinates displayed during the departure. This is a reconstruction using the recorded pointing history, not a forecast made before the event.')
h('Four runs with the same aircraft and object')
par('For each map axis we either used the displayed updates or continued its earlier average rate from West frame 1204. The bars show the result across the same five public frames. Rightward movement is positive.')
for j,(s,v) in enumerate([('Earlier rates continue',-14),('Only easting updates',421),('Only northing updates',161),('Both axes update',535),('Recorded movement',494)]):
 col=teal if j==4 else navy
 tx(51,y+15,s,10.2,j>=3,col);box(209,y,1,25,'#9EB4BC');box(209+min(0,v*.51),y+5,abs(v*.51),12,col)
 tx(558,y+15,f'{v:+d} px',10.5,True,col,True);y+=28
y+=6
par('<b>Figure 2.</b> Each bar represents a separate run. Do not add them. The right edge cuts off part of the simulated streak when both axes update, shifting the visible center back to the left. [2]',9.2,14,grey)
h('Why the eastward slowdown matters')
par('With just the easting updates, the image moves 421 pixels right and 20 up. With just the northing updates it moves 161 right and 57 down. Putting the two changes together gives a path 4.3° below horizontal. The measured path is 2.6° below horizontal. The eastward slowdown drives most of the modeled shift. Northing helps explain the downward component.')
h('What the experiment establishes')
par('With the earlier rates held steady, the dramatic departure disappears. Changing the pointing history brings it back. This identifies a mechanism that can create the appearance of sudden acceleration. It leaves open how much the real object moved.')
finish()
page(4,'03    /    THE STREAK','How much blur should we expect?')
par('Earlier, a spot streaks right, fades near the edge and a streak returns left. Identity through the gap is uncertain. Both passes let us compare streak width with image speed.')
table([['Pass','Image speed','Median width','Width ÷ speed'],['Earlier right','1,227 px/s','81 px','66 ms'],['Earlier left','1,370 px/s','91 px','66 ms'],['Final right','3,705 px/s','226 px','61 ms']],[61,297,423,551])
par('<b>Table 2.</b> Speed is the absolute horizontal shift divided by playback time. Width contains the middle 90% of measured horizontal contrast. It excludes the faintest tails. [2]',9.2,13,grey)
par('For a tiny light moving evenly during a uniform exposure, that central width would cover 90% of the distance traveled. Dividing the earlier width-to-speed ratios by 0.9 gives a common effective duration of about <b>74 milliseconds</b>. The object’s size, processing and copying can all affect this value. It is not a measurement of the infrared detector’s shutter time.')
fig('03-Blur/PR051-Blur-Test.png','<b>Figure 3.</b> Given the final image speed, the model approximates width but misses brightness peaks.')
h('Two tests answer different questions')
par('Given the <b>measured</b> final speed, the earlier blur calibration predicts 245 pixels against a median of 226. The full camera model must also generate that speed. Its direct version predicts a median of 276 pixels. Treating the first result as a prediction of the object’s motion would count the measured motion twice.')
par('Adding 40 pixels per side to the search window raises the first prediction to 319 pixels and the measured median to 271.',10.3,6,grey)
finish()
page(5,'04    /    VALIDATION','Right distance, wrong position')
par('The smooth model starts 82 pixels too far right and finishes 102 pixels too far right. The difference between those errors is small, so the distance traveled looks convincing.')
table([['Public frame','Recorded x','Direct x','Smooth x','Smooth error'],['8555','552','596','634','+82'],['8556','692','720','746','+54'],['8557','823','860','882','+59'],['8558','940','1,015','1,037','+97'],['8559','1,046','1,131','1,148','+102']],[61,247,338,435,551])
par('<b>Table 3.</b> Horizontal position in pixels from the left edge. The direct model joins displayed readings with straight lines. The smooth model fits a continuous curve. Calculations precede rounding. [2]',9.2,12,grey)
par('The smooth model moves 515 pixels right, close to the observed 494. But that comparison includes clipping. By frame 8559, about 30% of simulated samples are outside the picture. Counting the whole modeled path gives a shift of 569 pixels. The last visible trace in both main models comes one frame earlier than our visual reading of the video.')
fig('05-Validation/PR051-Validation.png','<b>Figure 4.</b> Left, a forecast of the compact spot before departure. Right, horizontal errors during the streak. Only two of five measured centers fall inside the middle 90% of the combined trial positions.')

par('Across the five frames, smoothing raises mean position error from 54 to 79 pixels while reducing mean width error from 47 to 39 pixels. The direct model stays closer to the observed centers. Neither version reproduces the full streak.')
finish()
page(6,'05    /    UNCERTAINTY','Can timing explain the disagreement?')
par('A half frame is about 17 milliseconds. At the observed image speed, the spot covers about 62 pixels in that time. A timing error could matter. To test it, we shifted the sampling time and compared the result with both the bright spot and the background.')
table([['Smooth model','Streak position error','Background height error'],['Half a frame earlier','26.5 px','11.8 px'],['Nominal timing','79.3 px','7.7 px'],['Half a frame later','140.6 px','3.8 px']],[61,357,551])
par('<b>Table 4.</b> The first error averages two-dimensional distances. The second averages vertical errors in two strips, assuming the background boundary lies on stationary terrain. Compare down each column. [2]',9.2,12,grey)
par('The shift that helps the streak hurts the background. A single timing adjustment cannot explain both results in this test. The boundary could change shape, and the two video versions have different timing. Public frame 8560 nearly repeats 8559. That complicates the exit estimate, but comes after the five frames used for displacement.')
h('What happens before the streak?')
par('We measured 48 compact positions. We used the first 32 frames to choose how strongly to smooth the ground track, then extended the last rate through 16 reserved frames. The forecast missed by 8.3 pixels on average and 22 at worst. Simply continuing a straight line on screen gave 12.2 and 26 pixels. The earlier fit improved, but only modestly against that comparison.')
par('There is a cost. The smooth track departs from individual HUD coordinates by up to 8.3 meters. In a separate fit to all 48 frames, mean error across 46 interior positions was 10 pixels. Requiring closer agreement with the displayed digits raised that to 64–70 pixels. The method changed too, so we cannot blame transcription alone.')
h('What the uncertainty band means')
par('We ran three sets of 500 trials. One varied uncertain digits, one varied timing and blur, and one combined these with changes in aircraft motion, viewing direction and range. The combined band covered two of five horizontal centers, three vertical centers and four widths. These are point-by-point checks under chosen assumptions. They do not give odds that the object accelerated.')
h('Conclusion')
par('<b>The direction of the streak cannot rule out camera motion.</b> The ground track supplies a plausible way to produce a rapid departure. The persistent position errors prevent a stronger claim about what the object actually did.',11.3,5,teal)
finish()
page(7,'06    /    METHODS AND SOURCES','How to check the reconstruction')
h('Source and frame numbering')
par('The five-minute public release includes multiple edits of the event. We used the later sequence at about 285 seconds. AARO says the uploader supplied the title and the file had already been altered. Its description attributes the exit to a loss of tracking and explicitly cautions against treating the description as an analytical finding. [1]')
par('The public copy masks important display fields. Mick West’s Combined Clip B supplies the coordinate views. These edits show the same event. They are not independent recordings. Number frames from zero. Add one to the handwritten sheet index to get the West index during departure. West 1206–1210 correspond approximately to public 8555–8559. Skip near-repeat 8560 for the next comparison. [2, 4]')
h('Geometry and image measurements')
par('Assume flat terrain, a 14° bearing and a 59 m field at a displayed slant range of 22.62 nautical miles. The horizontal ground range is 41.55 km. The model stretches a 4 by 3 field to 1,280 × 720 pixels and omits roll. Aircraft motion is approximately 59 m/s west and 14 m/s south with a trial southward acceleration of 2 m/s². We do not assume a particular aircraft type.')
par('Place the object 10 km away at West 1204 with a trial opening rate of 25 m/s. Use that range assumption to place it at West 1157, then join the two points in three dimensions. Model each image by projecting the path over the blur window, discarding samples outside the frame. The 10 km range is an example, not a distance measurement.')
par('To measure the streak, subtract a vertically smoothed image, apply a 16-level contrast cutoff and calculate a brightness-weighted center. The audit includes the search windows, pixel masks and alternative cutoffs. The tests are retrospective. We had already seen the departure when deciding what to test.')
h('Sources and replication guide')
for label,url in [('1    AARO  •  DOW-UAP-PR051, DVIDS video 1007707','https://www.dvidshub.net/video/1007707/dow-uap-pr051-syrian-uap-instant-acceleration'),('2    PR051 replication package  •  Included with this paper',''),('3    June 2026 discussion  •  Response and quoted directional argument','https://x.com/blessedlyunwoke/status/2062949842809200871'),('4    Metabunk  •  Source discussion and West’s combined edit, post 59','https://www.metabunk.org/threads/pr051-syria-uap-2021-apparent-instantaneous-acceleration.14733/page-2')]:
 tx(51,y+12,label,10,True,teal if url else navy)
 if url:c.linkURL(url,(50,792-y-16,560,792-y+2),relative=0)
 y+=21
par('Open the audit README for the table-to-file index. The earlier recordings, manually read coordinates, code and sensitivity tests have distinct roles. The scripts identify source videos by URL and SHA-256 digest. The directional objection is paraphrased from the supplied discussion screenshots.',9.5,2,grey)
finish()
c.save()
