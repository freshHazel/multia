import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt, numpy as np, sys
Z=sys.argv[1]=='zh'; O='/tmp/claude-0/s/918753236982/scratchpad/work/'+('f5zh/' if Z else 'f5/')
plt.rcParams.update({'font.family':'WenQuanYi Zen Hei' if Z else 'DejaVu Sans','font.size':10,'axes.spines.top':False,'axes.spines.right':False,'axes.edgecolor':'#bbbbbb','xtick.color':'#555555','ytick.color':'#555555'})
C=['#257de0','#f47230','#00b894','#f2a600']; T=lambda e,z: z if Z else e
def bars(ax,groups,series,labels,ymax,title='',ylabel=''):
    n=len(series); w=0.8/n; x=np.arange(len(groups))
    for i,(v,l) in enumerate(zip(series,labels)):
        b=ax.bar(x+(i-(n-1)/2)*w,v,w-0.04,color=C[i],label=l)
        for r in b: ax.text(r.get_x()+r.get_width()/2,r.get_height()+ymax*0.012,str(int(r.get_height())),ha='center',fontsize=8.5)
    ax.set_xticks(x); ax.set_xticklabels(groups); ax.set_ylim(0,ymax); ax.set_title(title,loc='left',fontsize=10); ax.set_ylabel(ylabel)
    ax.yaxis.grid(True,color='#eeeeee'); ax.set_axisbelow(True)
days=[T('Day 2','第 2 天'),T('Day 3','第 3 天'),T('Day 4','第 4 天'),T('Day 5','第 5 天')]
f,axs=plt.subplots(1,2,figsize=(10,3.3),sharey=True)
bars(axs[0],days,[[26,1,2,1],[23,0,0,7]],[T('Natural','自然组'),T('Independent','独立组')],30,T('Year 2','大二'),T('Students submitting','提交人数'))
bars(axs[1],days,[[23,1,2,4],[25,0,0,5]],[T('Natural','自然组'),T('Independent','独立组')],30,T('Year 3','大三'))
axs[0].legend(frameon=False); f.tight_layout(); f.savefig(O+'res_nat_ind.png',dpi=200); plt.close(f)
f,ax=plt.subplots(figsize=(7,3.4))
bars(ax,[T('Year 2','大二'),T('Year 3','大三')],[[2,2],[2,1],[7,9]],[T('No reply','无回复'),T('Past-student excerpts','往届经验摘录'),T('Excerpts + personalised advice','摘录＋个性化建议')],12,'',T('Recipients submitting a course\nother than their opening choice (n = 12)','提交课程与开场首选不同的\n获答复者人数（n = 12）'))
ax.legend(frameon=False,fontsize=8.5,loc='upper left'); f.tight_layout(); f.savefig(O+'res_advice.png',dpi=200); plt.close(f)
f,axs=plt.subplots(1,2,figsize=(10,3.3))
g=[T('Year 2','大二'),T('Year 3','大三')]
bars(axs[0],g,[[4,7],[3,2]],[T('Full process','完整过程'),T('A1: no scheduled review','A1：无安排的复盘')],10,T('Students submitting on Day 3 or later','第 3 天及以后提交的人数'))
bars(axs[1],g,[[38,59],[32,42]],[T('Full process','完整过程'),T('A1: no scheduled review','A1：无安排的复盘')],70,T('Student messages sent','学生发出的消息数'))
axs[0].legend(frameon=False,fontsize=8.5); f.tight_layout(); f.savefig(O+'res_components.png',dpi=200); plt.close(f)
# experiment flow without temperature line: patch label
print('ok')
