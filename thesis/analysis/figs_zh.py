import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
plt.rcParams.update({'font.family':'WenQuanYi Zen Hei','font.size':10,'axes.edgecolor':'#bbbbbb','axes.labelcolor':'#191919','xtick.color':'#666666','ytick.color':'#666666','axes.spines.top':False,'axes.spines.right':False})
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
days=['第2天','第3天','第4天','第5天']
bars(axs[0],days,[[19,0,0,11],[20,0,1,9]],['自然组','独立组'],'提交人数','大二',25)
bars(axs[1],days,[[18,3,0,9],[21,0,1,8]],['自然组','独立组'],'','大三',25)
axs[0].legend(frameon=False,loc='upper center')
fig.tight_layout(); fig.savefig('fig/zh_fig1.png',dpi=200)
# Fig2
fig,ax=plt.subplots(figsize=(6.5,3.4))
bars(ax,['大二','大三'],[[3,2],[4,3],[12,11]],['无回复','仅往届经验摘录','摘录＋个性化建议'],'提交课程与开场首选\n不同的人数','',18)
ax.legend(frameon=False,loc='upper left',fontsize=9,ncol=1)
fig.tight_layout(); fig.savefig('fig/zh_fig2.png',dpi=200)
# Fig3
fig,ax=plt.subplots(figsize=(6,3.2))
bars(ax,['大二','大三'],[[5,5],[9,9]],['12 个回复名额（随机）','30 个回复名额（全员）'],'相对无回复条件的\n新增改选人数','',14)
ax.legend(frameon=False,loc='upper left',fontsize=9,ncol=1)
fig.tight_layout(); fig.savefig('fig/zh_fig3.png',dpi=200)
