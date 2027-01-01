"""Run inside an extracted GoFast-Comparative-Rerun. Uses the stored angles and offsets."""
from run import score, np, pd
for stem,archive in [('results','paths'),('extra','extrapaths'),('lead','leadpaths')]:
    rows=pd.read_csv(stem+'.csv')
    with np.load(archive+'.npz') as arrays:
        for r in rows.itertuples():
            angles=arrays[f'{r.case}_{r.rule}_{r.mode}']
            x=np.zeros((661,3))
            x[40:597,:2]=angles
            x[:,2]=r.offset
            vals=score(x,r.rule)
            np.testing.assert_allclose(vals,[r.pixels,r.angular,r.net,r.observed],rtol=0,atol=1e-7)
    print(stem,len(rows),'pixel, angular and total scores reproduced')
