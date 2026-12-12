import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt, numpy as np, json, math
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
W='/tmp/claude-0/s/918753236982/scratchpad/work/'
O=W+'f5zh/'
plt.rcParams.update({'font.family':'WenQuanYi Zen Hei','font.size':10,'axes.edgecolor':'#bbbbbb','xtick.color':'#555555','ytick.color':'#555555','axes.spines.top':False,'axes.spines.right':False,'axes.labelcolor':'#191919'})
C=['#257de0','#f47230','#00b894','#f2a600','#ee7fac','#008a17']
TXT='#191919'
def save(f,name): f.tight_layout(); f.savefig(O+name,dpi=200); plt.close(f)
def grid(ax): ax.yaxis.grid(True,color='#eeeeee'); ax.set_axisbelow(True)
def lab(ax,b,ymax,fmt='{}'):
    for r in b:
        v=r.get_height(); ax.text(r.get_x()+r.get_width()/2,v+ymax*0.012,fmt.format(int(v)),ha='center',va='bottom',fontsize=8.5,color=TXT)
# ---------- flowchart helpers
def box(ax,x,y,w,h,t,fc='#eaf2fc',ec='#257de0',fs=9,bold=False):
    ax.add_patch(FancyBboxPatch((x-w/2,y-h/2),w,h,boxstyle='round,pad=0.02,rounding_size=0.06',fc=fc,ec=ec,lw=1.2))
    ax.text(x,y,t,ha='center',va='center',fontsize=fs,color=TXT,wrap=True,fontweight='bold' if bold else 'normal')
def arr(ax,x1,y1,x2,y2,t=None,c='#666666',style='-|>',ls='-'):
    ax.add_patch(FancyArrowPatch((x1,y1),(x2,y2),arrowstyle=style,mutation_scale=12,color=c,lw=1.2,linestyle=ls))
    if t: ax.text((x1+x2)/2,(y1+y2)/2+0.08,t,ha='center',va='bottom',fontsize=8,color='#555555')
def canvas(w,h,xl,yl):
    f,ax=plt.subplots(figsize=(w,h)); ax.set_xlim(0,xl); ax.set_ylim(0,yl); ax.axis('off'); return f,ax
# F1 research framework
f,ax=canvas(10,3.2,10,3.2)
steps=[('学生问卷\n（n = 74）','#fff3e8','#f47230'),('基于问卷的\n合成学生群体\n（大二、大三）','#eaf2fc','#257de0'),('事件驱动的\n多智能体模拟','#eaf2fc','#257de0'),('配对实验','#e6f8f3','#00b894'),('结果与\n过程分析','#fff8e1','#f2a600')]
xs=[1,3,5,7,9]
for (t,fc,ec),x in zip(steps,xs): box(ax,x,2.1,1.7,1.25,t,fc,ec,9,True)
for a,b in zip(xs,xs[1:]): arr(ax,a+0.87,2.1,b-0.87,2.1)
sub=['偏好、信息来源、\n信任、分享、\n分年级 GPA 态度','最大余数法分配，\n种子 42，\nGPA 优先 18 / 21 人','Qwen3-14B-AWQ 智能体、\n调度器、SQLite\n事件日志','自然组 vs 独立组；\n大二 vs 大三；\n学长答复条件','配对计数、McNemar\n检验、个体\n轨迹细读']
for t,x in zip(sub,xs): ax.text(x,0.75,t,ha='center',va='center',fontsize=7.8,color='#555555')
save(f,'flow_framework.png')
# F2 architecture
f,ax=canvas(10,5.2,10,5.2)
layers=[('情景层','问卷汇总 → 画像、联系人网络、课程、\n预估分、转述经历、私人材料',4.5,'#fff3e8','#f47230'),
 ('模拟引擎','事件队列（分钟级）· 可见信息构建 · 行动菜单 ·\n模式校验 · 评价与证据规则 · 截止执行',3.3,'#eaf2fc','#257de0'),
 ('模型层','vLLM 在 RTX 3090 节点上部署 Qwen3-14B-AWQ（温度 0，8,192 tokens）',2.1,'#e6f8f3','#00b894'),
 ('存储与分析层','SQLite：队列、调用、快照 → 轨迹、对话、\n评价分析、质量报告、配对汇总',0.9,'#fff8e1','#f2a600')]
for n,t,y,fc,ec in layers:
    box(ax,1.4,y,2.4,0.95,n,fc,ec,9.5,True); box(ax,6.2,y,6.8,0.95,t,'white',ec,8.5)
for y1,y2 in ((4.5,3.3),(3.3,2.1),(2.1,0.9)):
    arr(ax,1.4,y1-0.5,1.4,y2+0.5)
arr(ax,9.75,0.9,9.75,3.3,c='#999999'); ax.text(9.85,2.1,'轨迹查看页面\n（React）',fontsize=7.5,color='#555555',va='center')
save(f,'flow_architecture.png')
# F3 decision cycle
f,ax=canvas(10,4.6,10,4.6)
nodes=[(1.25,3.4,'私人开场\n首选、备选、\n取舍、疑问'),(3.75,3.4,'行动机会\n阅读 · 查阅手册 ·\n发送 · 分享 · 等待'),(6.25,3.4,'阅读消息或\n手册条目\n（进入记忆）'),(8.75,3.4,'逐条主张评价\n态度 · 证据编号'),
       (8.75,1.2,'判断更新\n（证据门控）'),(6.25,1.2,'安排的私人\n复盘'),(3.75,1.2,'提交\n（第 2 天 09:00 –\n第 5 天 17:00）'),(1.25,1.2,'课程锁定；\n引用来源；\n剩余疑问')]
for x,y,t in nodes: box(ax,x,y,2.15,1.15,t,'#eaf2fc','#257de0',8.2)
for (a,b) in ((0,1),(1,2),(2,3),(3,4),(4,5),(5,6),(6,7)):
    x1,y1,_=nodes[a]; x2,y2,_=nodes[b]
    if y1==y2: arr(ax,x1+(1.1 if x2>x1 else -1.1),y1,x2+(-1.1 if x2>x1 else 1.1),y2)
    else: arr(ax,x1,y1-0.6,x2,y2+0.6)
arr(ax,6.25,1.8,4.2,2.8,'下一次机会',ls='--'); 
ax.text(5,0.3,'画像（目标、权重、预估分）和私人记忆影响每一步',ha='center',fontsize=8,color='#555555',style='italic')
save(f,'flow_decision_cycle.png')
# F4 message lifecycle
f,ax=canvas(10,2.4,10,2.4)
st=['发送','投递\n（仅预览）','阅读\n（正文进入记忆）','评价\n（引用主张）','判断\n更新','提交时\n被引用']
xs=np.linspace(0.85,9.15,6)
for i,(t,x) in enumerate(zip(st,xs)): box(ax,x,1.45,1.35,0.9,t,['#fff3e8','#fff3e8','#eaf2fc','#eaf2fc','#e6f8f3','#fff8e1'][i],['#f47230','#f47230','#257de0','#257de0','#00b894','#f2a600'][i],8.5)
for a,b in zip(xs,xs[1:]): arr(ax,a+0.69,1.45,b-0.69,1.45)
ax.text(5,0.35,'每一步都是独立、带时间戳的事件；只有发生在读者本人提交之前的事件才计入决策。',ha='center',fontsize=8,color='#555555',style='italic')
save(f,'flow_message_lifecycle.png')
# F5 experimental design
f,ax=canvas(10,5.6,10,5.6)
box(ax,5,5.05,5.6,0.7,'生成学生群体（大二：18 人 GPA 优先 · 大三：21 人 GPA 优先）','#fff3e8','#f47230',9,True)
box(ax,5,4.05,3.4,0.7,'共同的私人开场快照（第 0 天 09:00）','#eaf2fc','#257de0',8.8)
arr(ax,5,4.7,5,4.42)
box(ax,2.6,2.9,3.2,0.8,'自然组\n同伴消息、群聊、偶遇、\n转述经历、手册','#eaf2fc','#257de0',8.2)
box(ax,7.4,2.9,3.2,0.8,'独立组\n手册、等待、私人复盘；\n无同伴交流','#eaf2fc','#257de0',8.2)
arr(ax,4.4,3.7,2.9,3.32); arr(ax,5.6,3.7,7.1,3.32)
ax.annotate('',xy=(6.3,2.9),xytext=(3.7,2.9),arrowprops=dict(arrowstyle='<->',color='#999999',ls='--'))
ax.text(5,3.0,'RQ1 配对比较',ha='center',fontsize=7.8,color='#555555')
box(ax,2.6,1.75,3.2,0.6,'提交前状态','#e6f8f3','#00b894',8.5)
arr(ax,2.6,2.48,2.6,2.07)
for x,t in ((1.15,'无回复'),(2.6,'往届经验\n摘录'),(4.05,'摘录＋\n个性化建议')):
    box(ax,x,0.6,1.35,0.75,t,'white','#00b894',7.8); arr(ax,2.6,1.43,x,0.99)
ax.text(2.6,0.05,'随机抽取 12 个回复名额（RQ3）',ha='center',fontsize=7.8,color='#555555')
box(ax,7.4,1.3,3.2,1.2,'组件分析（RQ4）\nA1：安排的复盘 → 普通行动机会\nA2：决策时不回顾以往评价\n稳健性：温度 0.7 重复运行','white','#f2a600',7.8)
arr(ax,4.2,2.6,5.8,1.7,ls='--')
ax.text(9.0,4.2,'RQ2：大二 vs 大三\n贯穿所有条件',ha='center',fontsize=7.8,color='#555555')
save(f,'flow_experiment.png')
# F6 timeline
f,ax=plt.subplots(figsize=(10,2.2)); ax.set_xlim(-0.2,6.2); ax.set_ylim(0,2); ax.axis('off')
ax.add_patch(FancyBboxPatch((0.375,0.8),1.625,0.5,boxstyle='round,pad=0.01',fc='#eaf2fc',ec='#257de0'))
ax.add_patch(FancyBboxPatch((2.375,0.8),3.33,0.5,boxstyle='round,pad=0.01',fc='#e6f8f3',ec='#00b894'))
ax.text(1.19,1.05,'考察期（第 0–1 天）\n阅读 · 查阅 · 交流 · 反思',ha='center',va='center',fontsize=8.5)
ax.text(4.04,1.05,'提交窗口（第 2 天 09:00 – 第 5 天 17:00）\n提交后课程锁定',ha='center',va='center',fontsize=8.5)
for d in range(7): ax.plot([d,d],[0.6,0.7],color='#999999'); ax.text(d,0.35,f'第 {d} 天' if d<6 else '',ha='center',fontsize=8.5,color='#555555')
ax.plot([0,6],[0.65,0.65],color='#999999')
for x,t in ((0.375,'第 0 天 09:00\n私人开场'),(2.375,'第 2 天 09:00\n开放提交'),(5.71,'第 5 天 17:00\n截止')):
    ax.plot([x,x],[0.65,1.45],color='#f47230',lw=1.3); ax.text(x,1.55,t,ha='center',fontsize=8,color=TXT)
save(f,'timeline.png')
# ---------- survey charts
f,axs=plt.subplots(1,2,figsize=(10,3.6))
fac=['课程难度','职业相关性','个人兴趣','预期成绩','考核方式','工作量','学生评价','教学质量','朋友同选','时间安排']
val=[48,46,44,40,25,16,12,10,3,2]
b=axs[0].barh(fac[::-1],val[::-1],color=C[0],height=0.65); axs[0].set_title('Q5 最重要的因素（最多选 4 项）',loc='left',fontsize=10)
for r in b: axs[0].text(r.get_width()+0.6,r.get_y()+r.get_height()/2,str(int(r.get_width())),va='center',fontsize=8.5)
ch=['官方课程介绍','修过课的学长学姐','历史成绩分布','往年试卷','同年级同学','学生社群','第一节课体验']
cv=[50,47,46,20,19,17,17]
b=axs[1].barh(ch[::-1],cv[::-1],color=C[1],height=0.65); axs[1].set_title('Q7 信息获取渠道',loc='left',fontsize=10)
for r in b: axs[1].text(r.get_width()+0.6,r.get_y()+r.get_height()/2,str(int(r.get_width())),va='center',fontsize=8.5)
for a in axs: a.set_xlim(0,58); a.set_xlabel('人数（n = 74）'); a.xaxis.grid(True,color='#eeeeee'); a.set_axisbelow(True)
save(f,'survey_factors.png')
f,axs=plt.subplots(1,2,figsize=(10,3.3))
src=['历史成绩分布','往年试卷','第一节课体验','学长学姐评价','学校课程介绍','同年级同学评价','学生社群评价']
hi=[65,59,62,60,54,40,30]
b=axs[0].barh(src[::-1],hi[::-1],color=C[2],height=0.65); axs[0].set_xlim(0,80); axs[0].set_title('Q8 信任的来源（比较或非常信任）',loc='left',fontsize=10)
for r in b: axs[0].text(r.get_width()+0.6,r.get_y()+r.get_height()/2,str(int(r.get_width())),va='center',fontsize=8.5)
axs[0].set_xlabel('人数（n = 74）')
yrs=['大二（n = 15）','大三（n = 21）','全部（n = 74）']; pct=[9/15*100,15/21*100,52/74*100]
b=axs[1].bar(yrs,pct,color=[C[0],C[1],'#8a8a8a'],width=0.55); axs[1].set_ylim(0,100); axs[1].set_ylabel('同意比例（%）'); grid(axs[1])
for r,t in zip(b,['9/15','15/21','52/74']): axs[1].text(r.get_x()+r.get_width()/2,r.get_height()+1.5,f'{r.get_height():.0f}% ({t})',ha='center',fontsize=8.5)
axs[1].set_title('Q6 “GPA 重要时优先选成绩更有保障的课程”',loc='left',fontsize=10)
save(f,'survey_trust_gpa.png')
# ---------- network
net=json.load(open(W+'net.json')); S=sorted(net['G'],key=lambda s:int(s[1:]))
ang={s:2*math.pi*i/len(S) for i,s in enumerate(S)}; P={s:(math.cos(a),math.sin(a)) for s,a in ang.items()}
f,ax=plt.subplots(figsize=(6.2,6.2)); ax.set_aspect('equal'); ax.axis('off')
sty={'close_friend':('#257de0',1.4,'-'),'classmate':('#8a8a8a',0.9,'-'),'weak_tie':('#bbbbbb',0.8,'--')}
for a,b,r in net['E']:
    if a in P and b in P:
        c,lw,ls=sty[r]; ax.plot([P[a][0],P[b][0]],[P[a][1],P[b][1]],color=c,lw=lw,ls=ls,alpha=0.8,zorder=1)
for s in S:
    g=net['G'][s]; ax.scatter(*P[s],s=330,color=C[1] if g else C[2],edgecolor='white',linewidth=2,zorder=3)
    ax.text(P[s][0]*1.13,P[s][1]*1.13,s,ha='center',va='center',fontsize=7.5,color=TXT)
from matplotlib.lines import Line2D
h=[Line2D([],[],marker='o',ls='',color=C[1],ms=9,label='GPA 优先（大三组）'),Line2D([],[],marker='o',ls='',color=C[2],ms=9,label='其他优先考虑'),
   Line2D([],[],color='#257de0',lw=1.4,label='好友'),Line2D([],[],color='#8a8a8a',lw=0.9,label='同学'),Line2D([],[],color='#bbbbbb',ls='--',label='弱关系')]
ax.legend(handles=h,loc='lower center',bbox_to_anchor=(0.5,-0.13),ncol=3,frameon=False,fontsize=8)
save(f,'network.png')
# ---------- results
cs=['C01\n数据实践','C02\n软件设计','C03\n智能系统','C04\n交互研究']
f,axs=plt.subplots(1,2,figsize=(10,3.4),sharey=True)
for ax,(t,op,fi) in zip(axs,(('大二',[4,23,1,2],[3,23,1,3]),('大三',[3,24,1,2],[3,25,1,1]))):
    x=np.arange(4); b1=ax.bar(x-0.19,op,0.36,color=C[0],label='私人开场'); b2=ax.bar(x+0.19,fi,0.36,color=C[1],label='最终提交')
    lab(ax,b1,30); lab(ax,b2,30); ax.set_xticks(x); ax.set_xticklabels(cs,fontsize=8.5); ax.set_title(t,loc='left'); ax.set_ylim(0,30); grid(ax)
axs[0].set_ylabel('人数（n = 30）'); axs[0].legend(frameon=False,loc='upper right')
save(f,'res_courses.png')
f,ax=plt.subplots(figsize=(7.5,3.2)); days=['第 2 天','第 3 天','第 4 天','第 5 天']; x=np.arange(4)
b1=ax.bar(x-0.19,[26,1,2,1],0.36,color=C[0],label='大二'); b2=ax.bar(x+0.19,[23,1,2,4],0.36,color=C[1],label='大三')
lab(ax,b1,30); lab(ax,b2,30); ax.set_xticks(x); ax.set_xticklabels(days); ax.set_ylim(0,30); ax.set_ylabel('提交人数'); grid(ax); ax.legend(frameon=False)
save(f,'res_timing.png')
st=json.load(open(W+'stats4.json'))
f,axs=plt.subplots(1,4,figsize=(11,2.9),sharey=False)
for ax,(k,t) in zip(axs,(('sent','学生发出的消息'),('read','阅读的消息'),('document_read','查阅手册'),('appraise','评价'))):
    for i,y in enumerate(('2','3')):
        dd=st[y]['act_by_day'][k]; v=[dd.get(str(d),dd.get(d,0)) for d in range(6)]
        ax.plot(range(6),v,marker='o',ms=4,lw=2,color=C[i],label=f'大{"二" if y=="2" else "三"}')
    ax.set_title(t,loc='left',fontsize=9.5); ax.set_xticks(range(6)); ax.set_xticklabels([f'第{d}天' for d in range(6)],fontsize=8); grid(ax)
axs[0].legend(frameon=False,fontsize=8); axs[0].set_ylabel('每天事件数')
save(f,'res_activity.png')
order=['accept','partly_accept','uncertain','reject','not_applicable']; nm=['接受','部分接受','不确定','拒绝','与我无关']
f,ax=plt.subplots(figsize=(9,2.3))
for j,y in enumerate(('3','2')):
    tot=sum(st[y]['stance_all'].values()); left=0
    for i,k in enumerate(order):
        v=st[y]['stance_all'].get(k,0); ax.barh(j,v/tot*100,left=left,color=C[i],edgecolor='white',height=0.55,label=nm[i] if j==0 else None)
        if v/tot>0.06: ax.text(left+v/tot*50,j,f'{v}',ha='center',va='center',fontsize=8.5,color='white')
        left+=v/tot*100
ax.set_yticks([0,1]); ax.set_yticklabels(['大三（n = 220）','大二（n = 191）']); ax.set_xlim(0,100); ax.set_xlabel('占全部评价主张的比例（%）')
ax.legend(frameon=False,ncol=5,fontsize=8,loc='upper center',bbox_to_anchor=(0.5,1.35)); ax.spines['left'].set_visible(False)
save(f,'res_stance.png')
f,axs=plt.subplots(1,2,figsize=(10,3.2))
x=np.arange(5)
for i,y in enumerate(('2','3')):
    dd=dict((int(a),b) for a,b in st[y]['sub_nev']); v=[dd.get(k,0) for k in range(5)]
    b=axs[0].bar(x+(i-0.5)*0.36,v,0.36,color=C[i],label=f'大{"二" if y=="2" else "三"}'); lab(axs[0],b,22)
axs[0].set_xticks(x); axs[0].set_xticklabels(['0','1','2','3','4']); axs[0].set_xlabel('提交时引用的来源数'); axs[0].set_ylabel('人数'); axs[0].set_ylim(0,22); grid(axs[0]); axs[0].legend(frameon=False)
axs[0].set_title('引用的已读来源数量',loc='left',fontsize=10)
tp=['workload/time','difficulty','assessment/grading','other']; tn=['工作量／时间','难度','考核／评分','其他']
x=np.arange(4)
for i,y in enumerate(('2','3')):
    v=[st[y]['remaining_topic'].get(k,0) for k in tp]; b=axs[1].bar(x+(i-0.5)*0.36,v,0.36,color=C[i],label=f'大{"二" if y=="2" else "三"}'); lab(axs[1],b,18)
axs[1].set_xticks(x); axs[1].set_xticklabels(tn,fontsize=8.5); axs[1].set_ylim(0,18); grid(axs[1]); axs[1].set_title('提交后仍未解决的疑问（按主题）',loc='left',fontsize=10)
save(f,'res_evidence_questions.png')
# Gantt
f,ax=plt.subplots(figsize=(10,3.2))
tasks=[('问卷设计与发放',0,3),('问卷分析',2,2),('群体与环境设计',3,3),('引擎与智能体实现',4,4),('HPC 正式运行：自然组／独立组',7,2),('口头答辩',9,0.4),('年级组与学长答复扩展',9.4,1.6),('经验分享与组件实验',10.4,1.2),('分析与写作',10,2)]
for i,(t,s,d) in enumerate(tasks[::-1]):
    ax.barh(i,d,left=s,color=C[i%4],height=0.55)
ax.set_yticks(range(len(tasks))); ax.set_yticklabels([t for t,_,_ in tasks[::-1]],fontsize=8.5); ax.set_xlabel('项目周次（示意）'); ax.xaxis.grid(True,color='#eeeeee'); ax.set_axisbelow(True)
save(f,'gantt.png')
print('done')
