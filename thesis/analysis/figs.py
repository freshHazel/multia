import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'axes.edgecolor':'#bbbbbb','axes.labelcolor':'#191919','xtick.color':'#666666','ytick.color':'#666666','axes.spines.top':False,'axes.spines.right':False})
C=['#257de0','#f47230','#00b894']
def bars(ax,groups,series,labels,ylabel,title,ymax):
    n=len(series); w=0.8/n; x=np.arange(len(groups))
    for i,(vals,lab) in enumerate(zip(series,labels)):
        b=ax.bar(x+(i-(n-1)/2)*w,vals,w-0.04,color=C[i],label=lab,edgecolor='white',linewidth=1)
        for r,v in zip(b,vals): ax.text(r.get_x()+r.get_width()/2,v+ymax*0.015,str(v),ha='center',va='bottom',fontsize=9,color='#191919')
    ax.set_xticks(x); ax.set_xticklabels(groups); ax.set_ylim(0,ymax); ax.set_title(title,fontsize=11,color='#191919',loc='left')
    ax.set_ylabel(ylabel); ax.yaxis.grid(True,color='#eeeeee'); ax.set_axisbelow(True)
# Fig1
fig,axs=plt.subplots(1,2,figsize=(8,3.2),sharey=True)
days=['Day 2','Day 3','Day 4','Day 5']
bars(axs[0],days,[[19,0,0,11],[20,0,1,9]],['Natural','Independent'],'Students submitting','Year 2',25)
bars(axs[1],days,[[18,3,0,9],[21,0,1,8]],['Natural','Independent'],'','Year 3',25)
axs[0].legend(frameon=False,loc='upper center')
fig.tight_layout(); fig.savefig('fig/fig1.png',dpi=200)
# Fig2
fig,ax=plt.subplots(figsize=(6.5,3.4))
bars(ax,['Year 2','Year 3'],[[3,2],[4,3],[12,11]],['No reply','Past-student excerpts only','Excerpts + personalised advice'],'Students submitting a course\nother than their opening choice','',18)
ax.legend(frameon=False,loc='upper left',fontsize=9,ncol=1)
fig.tight_layout(); fig.savefig('fig/fig2.png',dpi=200)
# Fig3
fig,ax=plt.subplots(figsize=(6,3.2))
bars(ax,['Year 2','Year 3'],[[5,5],[9,9]],['12 reply slots (random)','30 reply slots (all students)'],'New switches relative\nto no-reply condition','',14)
ax.legend(frameon=False,loc='upper left',fontsize=9,ncol=1)
fig.tight_layout(); fig.savefig('fig/fig3.png',dpi=200)
