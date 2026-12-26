"""Recalculate the range argument from archived matches and selected model exports."""
from pathlib import Path
import hashlib, json
import numpy as np
import pandas as pd
import fitz
from PIL import Image

root=Path(__file__).resolve().parent
if not __debug__: raise SystemExit('Run without -O')
manifest=root/'SHA256SUMS'
entries=manifest.read_text().splitlines()
if not entries: raise ValueError('Missing manifest entries')
for line in entries:
    digest,name=line.split('  ',1)
    if hashlib.sha256((root/name).read_bytes()).hexdigest()!=digest: raise ValueError(name)
print('Manifest verified')
def read(name): return pd.read_csv(root/'data'/(name+'.csv'))
def check(x,y,tol=1e-7): np.testing.assert_allclose(x,y,rtol=0,atol=tol,equal_nan=False)
# Study 1. Estimate translation plus small in-plane rotation per ten-frame step.
patch=read('patches')
deltas=[]
for i in range(0,1030,10):
    rows=patch[(patch.start==i)&(patch.end==i+10)&(patch.ncc>=.72)]
    xy=rows[['x','y']].to_numpy()-[317,240]
    displacement=rows[['dx','dy']].to_numpy()
    tangents=xy[:,::-1]*[-1,1]
    use=np.linalg.norm(displacement-np.median(displacement,axis=0),axis=1)<8
    assert use.sum()>=3
    for _ in range(4):
        q=tangents[use]-tangents[use].mean(axis=0)
        rot=(q*displacement[use]).sum()/max(1,(q*q).sum())
        residual=displacement-rot*tangents
        delta=np.median(residual[use],axis=0)
        good=np.linalg.norm(residual-delta,axis=1)<4
        if good.sum()>=3: use=good
    deltas.append(delta)
dx,dy=np.array(deltas).T
att=read('attitude')
check(att.frame,np.arange(0,1031,10))
b,a=np.radians(att[['bank_deg','az_display_deg']].to_numpy().T)
p=np.radians(3.6)/np.cos(b)
e=np.radians(-2)
# Project the model up vector onto right and up in the image.
right=-np.sin(b)*np.cos(a)+np.sin(p)*np.cos(b)*np.sin(a)
up=np.sin(b)*np.sin(e)*np.sin(a)+np.sin(p)*np.cos(b)*np.sin(e)*np.cos(a)+np.cos(p)*np.cos(b)*np.cos(e)
angles={'projection':np.arctan2(-right,up),'bank':b,'additive':b-np.arctan(np.tan(p)*np.sin(a))}
levels=read('navy_levels')
for key,angle in angles.items():
    path=np.r_[0,np.cumsum((dx-1j*dy)*(.35/426)*np.exp(1j*(angle[1:]+angle[:-1])/2))]
    archived=levels[levels.rule==key]
    check(archived['index'],att.frame)
    check(path.real,archived.sweep)
    check(path.imag,archived['drop'])
    check(path.imag-path.real*path.imag[-1]/path.real[-1],archived.bow)
    print('Figure 1',key,'drop',round(path.imag[-1],6),'degrees')
c=read('constant_controls')
drops=c[(c.simulated=='projection')&(c.rule=='additive')]['drop']
assert len(drops)==4
check([drops.min(),drops.max()],[.245,.344],.0005)
print('Four constant-elevation controls',drops.min(),drops.max())
# West's archived predictions. No refit or new tracking.
jet=read('tilt-jet')
orient=read('orientation_paths')
check(jet.wmv_zero,np.arange(0,1031,5))
check(orient.frame,jet.wmv_zero)
check(orient.y_px*.35/428,jet.observed)
check(jet.seconds,jet.wmv_zero*1001/30000)
check(jet.simple_bank-jet.observed,jet.simple_dy_px*.35/428,1.1e-7)
fit=json.loads((root/'data/simple.json').read_text())
params=fit['parameters']
check([params['range_nm'],params['roll_deg'],params['pitch_deg']],[24.71,.42,2],.005)
assert params['pitch_deg']==fit['pitch_bounds'][0]
check(jet.iloc[-1][['observed','simple_bank','simple_sightline']].to_numpy(),[.361,.366,-.0007],.0005)
check(jet.simple_sightline.iloc[-1],-.0007,.00005)
check(jet.iloc[120][['observed','simple_bank']].to_numpy(),[.353,.349],.0005)
print('Figure 2 drop at frame 600 and end (degrees)')
print(jet.iloc[[120,-1]][['wmv_zero','observed','simple_bank','simple_sightline']].to_string(index=False))
# Fixed relative height, using the full precision starting elevation and horizontal ranges.
t=read('tilt')
h=read('figure6-height')
check(t.wmv_zero,np.arange(0,1031,10))
check(t.model_label,t.wmv_zero+1)
check(h.frame,t.model_label)
check(t.horizontal_nm,h.horizontal_nm)
check(t.slant_nm,h.horizontal_nm/np.cos(np.radians(h.model_elevation_deg)))
check(t.bank_down,jet.observed.to_numpy()[::2])
def down(start,end,angle):
    return np.degrees(np.arctan(start*np.tan(np.radians(angle))/end))-angle
fixed=down(h.horizontal_nm.iloc[0],h.horizontal_nm,-h.model_elevation_deg.iloc[0])
check(fixed,t.fixed_down)
check(down(8,6.8,2),.353,.0005)
check([t.slant_nm.iloc[0],t.slant_nm.iloc[60],t.slant_nm.iloc[-1]],[8,8.05,6.93],.005)
check([fixed.iloc[60],fixed.iloc[-1]],[-.013,.307],.0005)
ratio=100*t.bank_down.iloc[60]/t.bank_down.iloc[-1]
assert round(ratio)==98 and (t.slant_nm[:61]>=8).all()
print('Figure 3 at 20.02 s, end, and fraction of net drop')
print(t.iloc[[60,-1]][['wmv_zero','slant_nm','fixed_down','bank_down']].to_string(index=False))
print(f'{ratio:.4f}%')
# Recount both scores, ignoring archived winner flags.
pairs=read('survey-pairs')
for kind,expected in [('stop_climb',15),('relax',11)]:
    w=pairs[pairs.family_reversal==kind]
    assert len(w)==15 and w.groupby(['group','camera']).ngroups==15
    win=(w.local_straight<w.local_reversal)&(w.path_straight<w.path_reversal)
    lose=(w.local_straight>w.local_reversal)&(w.path_straight>w.path_reversal)
    assert win.sum()==expected and lose.sum()==15-expected
    if kind=='relax':
        assert (w.camera[lose]=='bankpitch').all()
        assert (lose&w.success_straight&w.success_reversal).sum()==1
    print(kind,'straight wins',win.sum(),'reversal wins',lose.sum())
edge=read('smooth1030-upper')
check([edge[k].iloc[-1]-edge[k].iloc[0] for k in ['gap','edge38']],[8.90,13.93],.005)
print('Upper gap check passed')
# PDF image compression and resampling preclude exact source PNG byte comparisons.
doc=fitz.open(root/'papers/Gimbal-Range-Argument.pdf')
assert len(doc)==4 and 'DRAFT 2' in doc[0].get_text()
for i,name in enumerate(['levels','jet','timing']):
    image,=doc[i].get_image_info(xrefs=True)
    pix=fitz.Pixmap(doc,image['xref'])
    stored=Image.frombytes('RGB',(pix.width,pix.height),pix.samples)
    original=Image.open(root/'figures'/(name+'.png')).convert('RGB').resize(stored.size)
    mae=np.abs(np.asarray(original,dtype=float)-np.asarray(stored)).mean()
    print(name,'mean absolute channel difference from PDF',round(mae,3))
    assert mae<5
viewer=json.loads((root/'START.html').read_text().split('const data=')[1].split(';')[0])
expected=[levels[levels.rule==k]['drop'] for k in ['additive','bank','projection']]
expected += [jet.observed,jet.simple_bank,jet.simple_sightline,t.bank_down,t.fixed_down,t.slant_nm]
assert len(viewer)==len(expected)
for x,y in zip(viewer,expected): check(x,y,1e-12)
print('All nine viewer series match the CSVs.')
print('All checks passed')
