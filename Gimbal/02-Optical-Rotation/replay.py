"""Recompute the image RMS entries of Table 2 from the Navy file and fitted parameters.
Python 3.12. Uses SciPy labeling, explicit bilinear interpolation and separable filtering.
OpenCV is retained only for the affine rotation of the observed template."""
import argparse, hashlib, subprocess
import numpy as np,pandas as pd,cv2,scipy.ndimage as nd
from scipy.signal import oaconvolve
from scipy.fft import fft2,fftshift
from pathlib import Path
SOURCE = '78a347be1bd12e28b26ca435d7bd30f4c746e20b34586d3ff1bd074a62e386cd'
REFERENCE = '1f1d6890808908719005e46988b31deb177c9378fe0d0a0585b77e2c50145bed'
ALTERNATE = 'dae77a3e166652569c4ac04276553e8c243500b73890320dda381207456ccd1f'
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('video', type=Path)
parser.add_argument('output', nargs='?', type=Path, help='Optional CSV of recomputed scores')
parser.add_argument('--ffmpeg', default='ffmpeg', help='FFmpeg executable name or path')
parser.add_argument('--sensitivity', action='store_true',
                    help='Test only the known alternate decode against its separate results')
parser.add_argument('--no-cpu-flags', action='store_true', help='Request FFmpeg -cpuflags 0')
args = parser.parse_args()
if not __debug__:
    parser.error('Run with assertions enabled.')
if not args.video.is_file():
    parser.error(f'Video file not found: {args.video}')
actual = hashlib.sha256(args.video.read_bytes()).hexdigest()
if actual != SOURCE:
    parser.error(f'WMV file mismatch. Use the original NAVAIR file.\nExpected {SOURCE}\nActual   {actual}')
if args.output and args.output.resolve() == args.video.resolve():
    parser.error('Choose an output path different from the source video.')
options = ['-cpuflags', '0'] if args.no_cpu_flags else []
try:
    version = subprocess.check_output([args.ffmpeg, '-version']).splitlines()[0].decode(errors='replace')
    print(version, flush=True)
    g = subprocess.check_output([args.ffmpeg, *options, '-v', 'error', '-i', str(args.video),
                                 '-an', '-fps_mode', 'passthrough', '-pix_fmt', 'gray',
                                 '-f', 'rawvideo', '-'])
except (OSError, subprocess.CalledProcessError) as exc:
    parser.error(f'FFmpeg failed: {exc}. See REPRODUCIBILITY.md for --ffmpeg setup.')
digest = hashlib.sha256(g).hexdigest()
expected = ALTERNATE if args.sensitivity else REFERENCE
if digest != expected:
    hint = 'Unknown decode. Check the FFmpeg build and settings.'
    if digest == ALTERNATE:
        hint = ('Known alternate decode. For strict replay use --ffmpeg with a compatible build. '
                'Use --sensitivity only for a separate alternate comparison.')
    elif digest == REFERENCE:
        hint = 'Reference decode. Omit --sensitivity for strict replay.'
    parser.error(f'WMV verified. Decoded grayscale mismatch ({len(g)} bytes).\n'
                 f'Expected {expected}\nActual   {digest}\n{hint} See REPRODUCIBILITY.md.')
print('Grayscale SHA-256:', digest)
frames=np.frombuffer(g,'u1').reshape(-1,480,640)
params=pd.read_csv('data/parameters.csv')
scores=pd.read_csv('data/scores.csv')
ang=pd.read_csv('data/forecast.csv')
xx,yy=np.meshgrid(np.arange(-24,25),np.arange(-24,25))
def sample(im,x,y):
 x=x.clip(0,im.shape[1]-1);y=y.clip(0,im.shape[0]-1)
 i=x.astype(int);j=y.astype(int)
 right=np.minimum(i+1,im.shape[1]-1);below=np.minimum(j+1,im.shape[0]-1)
 return (1-y+j)*((1-x+i)*im[j,i]+(x-i)*im[j,right])+(y-j)*((1-x+i)*im[below,i]+(x-i)*im[below,right])
def center(im):
 labels,n=nd.label(im<40,np.ones((3,3)))
 j,i=np.nonzero(labels==np.bincount(labels.flatten())[1:].argmax()+1)
 return sample(im,xx+i.mean(),yy+j.mean())
def target(t):
 return np.mean([center(img[208:269,287:348]) for img in frames[t-2:t+3]],axis=0)
def blur(im,width):
 k=np.arange(-int(4*width+.5),int(4*width+.5)+1)
 weights=np.exp(-.5*(k/width)**2);weights/=weights.sum()
 return nd.convolve1d(nd.convolve1d(im,weights,0),weights,1)
def rotated(a):
 z=(xx+1j*yy)*np.exp(-1j*np.radians(a))
 return z.real,z.imag
def pupil(r):
 x,y=np.meshgrid(np.arange(-64,64)/16,np.arange(-64,64)/16)
 t=x*x+y*y
 phase=r.defocus*t+r.astig*(x*x-y*y)+r.coma*(3*t-2)*np.real((x+1j*y)*np.exp(-1j*np.radians(r.bearing)))
 for w in [3.83,4.35,4.87]:
  amp=np.where(t<=1,np.exp(2j*np.pi*phase*4.35/w),0)
  power=np.abs(fftshift(fft2(amp)))**2
  yield power/power.sum(),np.radians(.35)*.72e6/(428*w)
def image(r,kernels,optic,source):
 x,y=rotated(r.optical_angle+optic)
 z=sum(k*k*sample(kernel,64+k*x,64+k*y)*((k*x>=-64)&(k*x<=63)&(k*y>=-64)&(k*y<=63)) for kernel,k in kernels)
 z=blur(z,r.blur)
 z=10**r.log_gain*(z+r.scatter*(blur(z,6)-z))
 if r.extended:
  u,v=rotated(r.source_angle+source)
  mask=1/(1+np.exp(np.clip(12*((u/r.major)**2+(v/r.minor)**2-1),-70,70)))
  z=np.maximum(oaconvolve(z,mask/mask.sum(),mode='same'),0)
 if r['clip']:z=z.clip(max=1)
 return center((70*(1-z-r.sharpening*(z-blur(z,r.width)))).clip(0,255))
reference=range(830,856,5)
ref=np.mean([target(i) for i in reference],axis=0)
def change(x):return x-x.iloc[list(reference)].median()
a,b=change(ang.angle),change(ang.step950)
records=[]
for (name,c),sel in scores.query('selected==1 and frame>=860').groupby(['model','clip']):
 if name=='recorded':continue
 if name!='template':
  u=int(name in ('both','source','fixed_source'))
  r=params[(params.extended==u)&(params['clip']==c)].sort_values('fit_rms').iloc[0]
  assert r.seed==sel.seed.iloc[0]
  kernels=list(pupil(r))
 for row in sel.itertuples():
  i=row.frame
  if name=='template':sim=cv2.warpAffine(ref,cv2.getRotationMatrix2D((24,24),-a[i],1),(49,49))
  else:
   optic={'controller':b[i],'source':0,'frozen':0}.get(name,a[i])
   sim=image(r,kernels,optic,a[i] if name in ('both','source') else 0)
  err=(target(i)-sim)**2
  for radius in (10,13,15):
   v=np.sqrt(err[xx**2+yy**2<=radius**2].mean())
   records.append([name,c,i,radius,v,getattr(row,'rms'+str(radius))])
out=pd.DataFrame(records,columns=['model','clip','frame','radius','replay','archived'])
if len(out) != 1326:
    raise ValueError(f'Expected 1326 scores, got {len(out)}')
target_scores = out.archived
if args.sensitivity:
    print('Decoder sensitivity only. This is not a strict reference replay.')
    other = pd.read_csv('data/decoder-comparison.csv')
    keys = ['model', 'clip', 'frame', 'radius']
    pd.testing.assert_frame_equal(out[keys], other[keys])
    target_scores = other.alternate
    delta = abs(out.replay - out.archived)
    print('Differences from original above 1e-8:', int((delta > 1e-8).sum()),
          'Maximum:', delta.max())
np.testing.assert_allclose(out.replay, target_scores, rtol=0, atol=1e-8)
print(len(out), 'block scores. Maximum disagreement', abs(out.replay - target_scores).max())
if args.output:
    out.to_csv(args.output, index=False)
