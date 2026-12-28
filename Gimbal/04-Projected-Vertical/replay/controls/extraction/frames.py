import cv2 as c,numpy as np,sys
c.setNumThreads(1)
i=sys.argv[1]
v=c.VideoCapture(i+'.mp4')
for j in range(1900 if i in ('069','111') else 8970):
 if not v.grab():break
 if i in ('077','088') and j%15:continue
 ok,f=v.retrieve()
 if i=='069': f=c.resize(f[50:1030,440:1420],(480,480),interpolation=c.INTER_AREA)
 if i in ('077','088'):f=c.resize(f,(720,405),interpolation=c.INTER_AREA)
 f=c.cvtColor(f,c.COLOR_BGR2GRAY) if i in ('069','111') else f
 if j==0:a=np.lib.format.open_memmap(i+'.npy',mode='w+',dtype='uint8',shape=((int(v.get(c.CAP_PROP_FRAME_COUNT))+14)//15 if i in ('077','088') else int(v.get(c.CAP_PROP_FRAME_COUNT)),*f.shape))
 a[j//15 if i in ('077','088') else j]=f
