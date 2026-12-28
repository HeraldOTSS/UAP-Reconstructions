"""Generate each published numeric column independently from the replay tables."""
def columns(g,c,pr,measured):
    order=['Projected','Horizon','Bank','Additive','Level']
    result=g('results').set_index('test')
    first=result.loc[['All','860-930','930-1030'],order].to_numpy().T
    pan=g('pan')
    second=[]
    for rule in ['projection','horizon','bank','additive','level']:
        a=pan[pan.rule==rule].set_index('frame')
        second.append([a.loc[600,'drop_deg'],a.loc[1030,'drop_deg'],a.bow_deg.abs().max()])
    third=c('go').query("source=='smooth25_4' and mode=='col' and start==352 and end==1028").sort_values('k')[order].to_numpy().T
    fourth=[[f'{a.min():.2f}° to {a.max():.2f}°'] for a in [measured,pr.Projected,pr.Horizon]]
    tables=[[[f'{x:.{places}f}'+suffix for x in row] for row in rows]
            for rows,places,suffix in [(first,3,''),(second,3,'°'),(third,5,'')]]+[fourth]

    a=g('comparison').query("sample=='all'").set_index('step')
    rows=[[f'{r.PV:.3f}',f'{r.additive:.3f}',f'{r.percent:.2f}%',f'{int(r.pv_lower)} of {int(r.pairs)}']
          for _,r in a.loc[[5,10,15,0]].iterrows()]
    tables.insert(1,rows)
    return tables
