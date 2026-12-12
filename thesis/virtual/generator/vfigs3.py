import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt, numpy as np, json, sys
Z=sys.argv[1]=='zh'; D='/tmp/claude-0/s/918753236982/scratchpad/virt/'; O=D+'fig/'+('zh_' if Z else 'en_')
s=json.load(open(D+'vsens.json'))
plt.rcParams.update({'font.family':'WenQuanYi Zen Hei' if Z else 'DejaVu Sans','font.size':10,'axes.spines.top':False,'axes.spines.right':False,'axes.edgecolor':'#bbbbbb'})
C=['#257de0','#f47230']; T=lambda e,z: z if Z else e
f,axs=plt.subplots(1,3,figsize=(12,3.4))
for i,y in enumerate(('2','3')):
    ks=sorted(s['mark'],key=float); axs[0].plot([float(k) for k in ks],[s['mark'][k][y]['C02'] for k in ks],marker='o',color=C[i],lw=2,label=T(f'Year {y}','大二' if y=='2' else '大三'))
    ks=sorted(s['advice'],key=float); axs[1].plot([float(k) for k in ks],[s['advice'][k][y]['adv'] for k in ks],marker='o',color=C[i],lw=2)
    v=[r['C02'] for r in s['seeds'][y]]; axs[2].scatter(np.full(len(v),i)+np.linspace(-0.12,0.12,len(v)),v,color=C[i],s=28); axs[2].plot([i-0.2,i+0.2],[np.median(v)]*2,color='#191919',lw=2)
axs[0].axvline(78,color='#999',ls='--',lw=1); axs[0].set_xlabel(T('Software Design mark baseline','软件设计预估分基准')); axs[0].set_ylabel(T('Students choosing Software Design','选择软件设计的人数')); axs[0].legend(frameon=False)
axs[0].set_title(T('Mark baseline sweep','预估分基准变化'),loc='left',fontsize=10)
axs[1].axvline(0.9,color='#999',ls='--',lw=1); axs[1].set_xlabel(T('Advice update gain','建议的更新幅度')); axs[1].set_ylabel(T('Recipients changing course (of 12)','改变课程的获答复者（12 人中）')); axs[1].set_title(T('Advice gain sweep','建议更新幅度变化'),loc='left',fontsize=10)
axs[2].set_xticks([0,1]); axs[2].set_xticklabels([T('Year 2','大二'),T('Year 3','大三')]); axs[2].set_ylabel(T('Students choosing Software Design','选择软件设计的人数')); axs[2].set_title(T('Ten seeds (2026–2035)','十个种子（2026–2035）'),loc='left',fontsize=10)
for a in axs: a.yaxis.grid(True,color='#eee'); a.set_axisbelow(True)
f.tight_layout(); f.savefig(O+'sensitivity.png',dpi=200); print('ok')
