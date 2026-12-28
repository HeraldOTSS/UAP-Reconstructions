"""Recompute the note from saved measurements in a temporary directory.
Optional: python verify.py --out NEW_DIRECTORY to retain the replay and its tables.
"""
from pathlib import Path
import lzma, argparse, tempfile, shutil, sys, os, subprocess, hashlib, re
import numpy as np
import pandas as pd
import docx, fitz

root = Path(__file__).resolve().parent
models = ['Projected','Horizon','Additive','Bank','Level']
def close(x,y,tol=0.000501):
    np.testing.assert_allclose(x,y,atol=tol,rtol=0,equal_nan=False)

def replay(dest):
    for line in (root/'SHA256SUMS').read_text().splitlines():
        digest,name=line.split('  ',1)
        if hashlib.sha256((root/name).read_bytes()).hexdigest()!=digest:
            raise ValueError('Changed file: '+name)
    shutil.copytree(root/'replay',dest)
    for path in dest.rglob('*.csv.xz'):
        path.with_suffix('').write_bytes(lzma.decompress(path.read_bytes()))
    for sub,script in [('gimbal','score'),('gimbal','paired'),('gimbal','pan'),('controls','compare'),('controls','sea')]:
        with (dest/(script+'.log')).open('w') as log:
            subprocess.run([sys.executable,script+'.py'],cwd=dest/sub,check=True,stdout=log,
                           env=dict(os.environ,OPENBLAS_NUM_THREADS='1'))
    g=lambda name: pd.read_csv(dest/'gimbal'/(name+'.csv'))
    c=lambda name: pd.read_csv(dest/'controls'/(name+'.csv'))
    # Independent frame construction using cross products, no expanded roll formula.
    t=g('attitude')
    a,b=np.radians(t[['az_display_deg','bank_deg']].to_numpy().T)
    p=np.radians(3.6)/np.cos(b)
    e=np.radians(-2)
    zero=a*0
    sight=np.c_[np.sin(a)*np.cos(e),np.cos(a)*np.cos(e),zero+np.sin(e)]
    wing=np.c_[np.cos(b),-np.sin(b)*np.sin(p),np.sin(b)*np.cos(p)]
    nose=np.c_[zero,np.cos(p),np.sin(p)]
    plane_up=np.cross(wing,nose)
    image_right=np.cross(sight,[0,0,1])
    image_up=np.cross(image_right,sight)
    dot=lambda x,y: (x*y).sum(1)
    roll=np.degrees(np.arctan2(-dot(plane_up,image_right),dot(plane_up,image_up)))
    pan=g('pan')
    close(roll,pan.query("rule=='projection'").angle,1e-10)
    r=g('results').set_index('test')
    assert tuple(r.loc['All',['pairs','n']])==(615,8120)
    close(r.loc[['All','860-930','930-1030'],models].values,
          [[1.543,1.545,1.579,1.566,1.746],[1.694,1.690,1.686,1.696,2.517],
           [1.512,1.513,1.510,1.507,1.538]])
    blocks=g('blocks').query("kind=='omitted'")
    assert len(blocks)==38 and (blocks.Projected<blocks.Horizon).all()
    advantage=blocks.Additive-blocks.Projected
    close([advantage.min(),advantage.max()],[.029,.045])
    inside=g('blocks').query("length==100 and kind=='inside'")
    assert inside.loc[inside.Projected<inside.Additive,'start'].tolist()==list(range(100,900,100))
    paired=g('comparison')
    common=paired.query("sample=='common' and step>0")
    assert common.pairs.tolist()==[202]*3 and common.matches.tolist()==[2141]*3
    close(common.percent,[.62,1.83,3.88],.00501)
    close(r.loc['All',['maeProjected','maeAdditive']].to_numpy(dtype=float),[1.296,1.331])
    assert len(g('patches'))==1588
    for name,row in zip(['projection','horizon','additive','bank','level'],
        [[.033,.025,.016],[.055,.048,.020],[.352,.358,.098],[.229,.223,.075],[-1.086,-1.585,.193]]):
        s=pan[pan.rule==name].set_index('frame')
        close([s.loc[600,'drop_deg'],s.loc[1030,'drop_deg'],abs(s.bow_deg).max()],row)
    pv=pan.query("rule=='projection'").iloc[-1]
    close(np.degrees(np.arctan2(pv.drop_deg,pv.sweep)),.405)
    q=c('go').query("source=='smooth25_4' and mode=='col' and start==352 and end==1028").sort_values('k')
    assert (q.pairs==166).all() and (q.points==33014).all()
    close(q[models].values,[[2.41246,2.41234,2.43868,2.43762,2.41705],
                            [2.34605,2.34608,2.37784,2.37632,2.34437]],.0000051)
    close(100*(1-q.Projected/q.Additive),[1.08,1.34],.00501)
    for name,row in [('sea_raw',[2.29,6.74,7.37,10.35,10.24,3.76]),
                     ('sea_trial',[.51,6.74,7.37,10.35,10.24,3.76])]:
        sea=c(name).query('948<=frame<1028')
        assert len(sea)==20
        close(sea[['observed','proj','alt','add','bank','zero']].sum(),row,.00501)
    measured=c('measured').query('start==0 and end==180').rotation
    assert len(measured)==4 and len(c('motion'))==1296
    close([measured.min(),measured.max(),c('motion').Projected.max()],[18.02,19.43,17.04],.00501)
    pr=pd.read_csv(dest/'controls/pr_results.csv.gz').query("source=='flow3' and mode=='col' and start==0 and end==180")
    assert pr.winner.value_counts().to_dict()=={'Horizon':691,'Bank':411,'Projected':194}
    assert (pr.Level>pr[models[:-1]].max(axis=1)).all()
    # Compare every numeric table cell in both editions with the calculated results.
    doc=docx.Document(root/'paper/Projected-Vertical.docx')
    pdf=fitz.open(root/'paper/Projected-Vertical.pdf')
    text=' '.join(page.get_text() for page in pdf).replace('−','-')
    from check_tables import columns
    expected=columns(g,c,c('motion'),measured)
    assert len(doc.tables)==len(expected)
    n=0
    for table,values,page in zip(doc.tables,expected,[2,3,4,5,6]):
        actual=[[cell.text.replace('−','-') for cell in row.cells[1:]] for row in table.rows[1:]]
        assert values==actual,(values,actual)
        text=pdf[page].get_text().replace('−','-')
        for row in table.rows:
            for cell in row.cells:
                for token in re.findall(r'-?\d+\.\d+',cell.text.replace('−','-')):
                    assert token in text, token
                    n+=1
    assert n>=25
    print('Passed: geometry, Gimbal, panorama, GoFast, PR069 and edition consistency.',n,'decimal entries.')
    print('Full tables in',dest if args.out else 'temporary replay (use --out to retain).')

if __name__=='__main__':
    if not __debug__: raise SystemExit('Enable assertions.')
    parser=argparse.ArgumentParser()
    parser.add_argument('--out',type=Path)
    args=parser.parse_args()
    with tempfile.TemporaryDirectory() as tmp:
        replay(args.out or Path(tmp)/'run')
