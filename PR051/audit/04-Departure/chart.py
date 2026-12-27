import numpy as np, matplotlib.pyplot as plt,csv
def rows(f,key):
 return np.array([[float(x) for x in r[1:]] for r in list(csv.reader(open(f+'.csv')))[1:] if r[0]==key])
a=rows('predictions','long')[:5];b=rows('predictions','short')[:5]
o=np.loadtxt('observed.csv',delimiter=',',skiprows=1)
fig,ax=plt.subplots(1,3,figsize=(14,5.75))
fig.subplots_adjust(left=.052,right=.98,top=.72,bottom=.24,wspace=.27)
navy='#18364c';teal='#007871';orange='#c65225'
fig.text(.05,.903,'PR051   /   How much of the departure does the HUD predict?',color=navy,fontsize=21,weight='bold')
fig.text(.05,.825,'The object follows a straight path at constant velocity. The blur duration comes from the earlier passes.',fontsize=13,color=navy)
for j,(title,idx,actual) in enumerate([('Horizontal center  ·  px',2,5),('Vertical center  ·  px down',3,6),('Streak width  ·  px',4,9)]):
 h=ax[j]
 for z,col,style,name in [(o[:,actual],teal,'o-','Measured'),(a[:,idx],orange,'s-','Long baseline'),(b[:,idx],navy,'^--','Short baseline')]:
  h.plot(o[:,1],z,style,lw=2.1,ms=5,color=col,label=name)
 h.set_xticks(o[:,1]);h.set_title(title,loc='left',color=navy,weight='bold',pad=10)
 h.spines[['top','right','left']].set_visible(False);h.tick_params(length=0,pad=6)
 h.grid(axis='y',color='#d9e2e8');h.set_axisbelow(True)
 if j==1:h.invert_yaxis()
fig.legend(*ax[0].get_legend_handles_labels(),loc='lower center',bbox_to_anchor=(.5,.091),ncol=3,frameon=False,fontsize=12)
fig.text(.05,.038,'Public frames 8555–8559. The long and short baselines use 47 and 5 pre-departure intervals. Width contains the central 90% of visible signal.',fontsize=11,color=navy)
fig.savefig('PR051-Departure.png',dpi=150)
