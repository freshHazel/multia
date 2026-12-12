import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt, numpy as np, sys
Z=sys.argv[1]=='zh'; O='/tmp/claude-0/s/918753236982/scratchpad/work/'+('f5zh/' if Z else 'f5/')
plt.rcParams.update({'font.family':'WenQuanYi Zen Hei' if Z else 'DejaVu Sans','font.size':10,'axes.spines.top':False,'axes.spines.right':False,'axes.edgecolor':'#bbbbbb','xtick.color':'#555555','ytick.color':'#555555'})
C=['#257de0','#f47230']; T=lambda e,z: z if Z else e
f,axs=plt.subplots(1,2,figsize=(10.5,3.6),gridspec_kw={'width_ratios':[1.5,1]})
def bars(ax,g,ser,ymax,title,yl):
    x=np.arange(len(g))
    for i,v in enumerate(ser):
        b=ax.bar(x+(i-0.5)*0.36,v,0.34,color=C[i],label=[T('Year 2','大二'),T('Year 3','大三')][i])
        for r in b: ax.text(r.get_x()+r.get_width()/2,r.get_height()+0.15,str(int(r.get_height())),ha='center',fontsize=9)
    ax.set_xticks(x); ax.set_xticklabels(g,fontsize=8.8); ax.set_ylim(0,ymax); ax.set_title(title,loc='left',fontsize=10); ax.set_ylabel(yl)
    ax.yaxis.grid(True,color='#eeeeee'); ax.set_axisbelow(True)
bars(axs[0],[T('Excerpts\nvs no reply','只给摘录\nvs 无回复'),T('Excerpts + advice\nvs no reply','摘录＋建议\nvs 无回复'),T('Excerpts + advice\nvs excerpts','摘录＋建议\nvs 只给摘录')],[[0,8,8],[1,10,9]],12,T('Recipients submitting a different course (n = 12)','两种条件下选课不同的获答复者（n = 12）'),T('Students','人数'))
bars(axs[1],[T('Excerpts','只给摘录'),T('Excerpts +\nadvice','摘录＋建议')],[[0,6],[0,8]],12,T('New switches (kept opening without reply)','新增改选（无回复时保留开场首选）'),'')
axs[0].legend(frameon=False,loc='upper left')
f.tight_layout(); f.savefig(O+'res_advice.png',dpi=200); print('ok')
