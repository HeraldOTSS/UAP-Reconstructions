import numpy as np,csv,matplotlib.pyplot as plt
def rows(name,key):
 return np.array([[float(x) for x in r[1:]] for r in list(csv.reader(open(name+'.csv')))[1:] if r[0]==key])
a=np.loadtxt('validation.csv',delimiter=',',skiprows=1)[32:]
b=rows('envelope','combined');p=rows('prediction','smooth')[:5]
fig,(u,v)=plt.subplots(1,2,figsize=(14,6))
fig.subplots_adjust(left=.07,right=.97,bottom=.24,top=.74,wspace=.26)
navy='#163752';teal='#087d74';rust='#b74723'
fig.text(.04,.91,'PR051   /   The smooth track misses to the right during departure',weight='bold',color=navy,fontsize=20)
fig.text(.04,.837,'The first test uses 16 earlier frames held out of the fit. The second uses the HUD updates during the streak.',fontsize=13,color=navy)
u.plot(a[:,0],a[:,-1],color='#718496',ls='--',label='Straight line on screen')
u.plot(a[:,0],a[:,-2],color=teal,lw=2.5,marker='o',ms=4,label='Smooth pointing model')
u.set(xlabel='West frame',ylabel='Distance from measured center (px)',ylim=(0,32),xticks=[1189,1192,1195,1198,1201,1204])
u.set_title('Before departure   /   Position error',loc='left',pad=12,color=navy,weight='bold')
v.fill_between(b[:,0],b[:,4]-b[:,1],b[:,10]-b[:,1],color='#d6e6f4',label='Middle 90% of combined trials')
v.plot(b[:,0],p[:,1]-b[:,1],color=rust,marker='o',lw=2.5,label='Main prediction')
v.axhline(0,color=teal,ls='--',label='Measured center')
v.set(xticks=b[:,0],xlabel='Public frame',ylabel='Horizontal error (px)   /   Positive is right',ylim=(-40,260))
v.set_title('During departure   /   Horizontal error',loc='left',pad=12,color=navy,weight='bold')
for ax in (u,v):
 ax.tick_params(length=0,pad=7);ax.grid(axis='y',color='#d5dee4');ax.set_axisbelow(True);ax.spines[['left','right','top']].set_visible(False);ax.legend(loc='upper left',frameon=False,fontsize=10)
fig.text(.04,.054,'The shaded band shows sensitivity to selected assumptions about HUD readings, timing, blur and geometry.\nThese are scenario percentiles. They do not measure the probability of acceleration.',fontsize=11,color=navy)
fig.savefig('PR051-Validation.png',dpi=150)
