import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt, numpy as np, json, sys, math
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
from matplotlib.lines import Line2D
Z=sys.argv[1]=='zh'; D='/tmp/claude-0/s/918753236982/scratchpad/virt/'; O=D+'fig/'+('zh_' if Z else 'en_')
o=json.load(open(D+'vstats.json'))
plt.rcParams.update({'font.family':'WenQuanYi Zen Hei' if Z else 'DejaVu Sans','font.size':10,'axes.spines.top':False,'axes.spines.right':False,'axes.edgecolor':'#bbbbbb','xtick.color':'#555','ytick.color':'#555'})
C=['#257de0','#f47230','#00b894','#f2a600','#ee7fac']; T=lambda e,z: z if Z else e
def save(f,n): f.tight_layout(); f.savefig(O+n,dpi=200); plt.close(f)
# activity by day
f,axs=plt.subplots(1,4,figsize=(11,2.9))
for ax,(k,t) in zip(axs,(('handbook',T('Handbook consultations','查阅手册')),('sent',T('Messages sent','发出的消息')),('read',T('Items read','读过的条目')),('review',T('Private reviews','私人复盘')))):
    for i,y in enumerate('23'):
        v=o[y]['natural']['byday'].get(k,[0]*6); ax.plot(range(6),v,marker='o',ms=4,lw=2,color=C[i],label=T(f'Year {y}','大二' if y=='2' else '大三'))
    ax.set_title(t,loc='left',fontsize=9.5); ax.set_xticks(range(6)); ax.set_xticklabels([T(f'D{d}',f'第{d}天') for d in range(6)],fontsize=8); ax.yaxis.grid(True,color='#eee')
axs[0].legend(frameon=False,fontsize=8); axs[0].set_ylabel(T('Events per day','每天事件数')); save(f,'activity.png')
# network
F=o['2']['friends']; K3=o['3']['kindmap']; H=set(o['2']['holders']); S=sorted(F,key=lambda s:int(s[1:]))
P={s:(math.cos(2*math.pi*i/len(S)),math.sin(2*math.pi*i/len(S))) for i,s in enumerate(S)}
f,ax=plt.subplots(figsize=(6.2,6.2)); ax.set_aspect('equal'); ax.axis('off')
for a,bs in F.items():
    for b in bs: ax.plot([P[a][0],P[b][0]],[P[a][1],P[b][1]],color='#9dc8f7',lw=1,zorder=1)
col={'gpa':C[1],'interest':C[2],'practical':C[0]}
for s in S:
    ax.scatter(*P[s],s=320,color=col[K3[s]],edgecolor='#191919' if s in H else 'white',linewidth=2 if s in H else 1.5,zorder=3)
    ax.text(P[s][0]*1.13,P[s][1]*1.13,s,ha='center',va='center',fontsize=7.5)
h=[Line2D([],[],marker='o',ls='',color=C[1],ms=9,label=T('GPA-first (Year 3)','GPA 优先（大三）')),Line2D([],[],marker='o',ls='',color=C[2],ms=9,label=T('Interest-led','兴趣主导')),
   Line2D([],[],marker='o',ls='',color=C[0],ms=9,label=T('Other practical','其他现实取舍')),Line2D([],[],marker='o',ls='',color='white',markeredgecolor='#191919',ms=9,label=T('Holds relayed experience','持有转述经历'))]
ax.legend(handles=h,loc='lower center',bbox_to_anchor=(0.5,-0.12),ncol=2,frameon=False,fontsize=8); save(f,'network.png')
# cited distribution
f,ax=plt.subplots(figsize=(7.5,3.1)); x=np.arange(5)
for i,(y,c) in enumerate((('2','natural'),('3','natural'))):
    v=o[y][c]['cited_dist']; b=ax.bar(x+(i-0.5)*0.36,v,0.34,color=C[i],label=T(f'Year {y}','大二' if y=='2' else '大三'))
    for r in b: ax.text(r.get_x()+r.get_width()/2,r.get_height()+0.3,str(int(r.get_height())),ha='center',fontsize=8.5)
ax.set_xticks(x); ax.set_xticklabels(['0','1','2','3','4']); ax.set_xlabel(T('Read sources about the chosen course cited at submission','提交时引用的、与所选课程相关的已读来源数')); ax.set_ylabel(T('Students','人数')); ax.legend(frameon=False); ax.yaxis.grid(True,color='#eee'); ax.set_axisbelow(True)
save(f,'cited.png')
# decision cycle
f,ax=plt.subplots(figsize=(10,3.6)); ax.set_xlim(0,10); ax.set_ylim(0,3.6); ax.axis('off')
def box(x,y,t,fc='#eaf2fc',ec=C[0]):
    ax.add_patch(FancyBboxPatch((x-1,y-0.5),2,1,boxstyle='round,pad=0.02,rounding_size=0.06',fc=fc,ec=ec,lw=1.2)); ax.text(x,y,t,ha='center',va='center',fontsize=8.2)
def arr(x1,y1,x2,y2,ls='-'): ax.add_patch(FancyArrowPatch((x1,y1),(x2,y2),arrowstyle='-|>',mutation_scale=12,color='#666',lw=1.2,linestyle=ls))
nodes=[(1.2,2.7,T('Opening choice\n(highest utility\nunder priors)','开场选择\n（先验下\n效用最高）')),(3.7,2.7,T('Day d: consult\nhandbook, ask\ncontacts','第 d 天：查阅手册、\n向联系人提问')),(6.2,2.7,T('Read relayed\nexperiences\nin the group','阅读学生群中的\n转述经历')),(8.7,2.7,T('Appraise: accept /\npartly / uncertain /\nreject','评价：接受／部分／\n不确定／拒绝')),
       (8.7,0.9,T('Update belief\ntowards true value','判断向真实值\n更新')),(6.2,0.9,T('Recall beliefs;\ncompute utility\nmargin','回顾判断；\n计算效用差距')),(3.7,0.9,T('Margin > threshold\n(from Day 2)?\nor Day 5','差距超过阈值？\n（第 2 天起）\n或第 5 天')),(1.2,0.9,T('Submit and\nlock course','提交并\n锁定课程'))]
for i,(x,y,t) in enumerate(nodes): box(x,y,t,'#fdeef4' if i==7 else '#eaf2fc',C[4] if i==7 else C[0])
for a,b in ((0,1),(1,2),(2,3)): arr(nodes[a][0]+1,2.7,nodes[b][0]-1,2.7)
arr(8.7,2.2,8.7,1.4); arr(7.7,0.9,7.2,0.9); arr(5.2,0.9,4.7,0.9); arr(2.7,0.9,2.2,0.9)
arr(3.7,1.4,3.7,2.2,'--'); ax.text(3.85,1.8,T('no: wait or\nschedule review','否：等待或\n安排复盘'),fontsize=7.6,color='#444')
save(f,'cycle.png')
print('ok')
