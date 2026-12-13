# Flow and architecture diagrams drawn at page size (about 6.2 in wide) so that text prints at 8-10 pt.
import sys, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch, Rectangle
lang, style, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
ZH = lang=='zh'; BW = style=='bw'
plt.rcParams.update({'font.family':'WenQuanYi Zen Hei' if ZH else 'DejaVu Sans'})
PAL={'a':('#fff3e8','#e8692a'),'b':('#eaf2fc','#2f6fb5'),'c':('#e6f8f3','#16936f'),'d':('#fff8e1','#c99000'),'e':('#f1ecfb','#7a5cc0'),'f':('#fdecef','#c9557a'),'g':('#f3f3f3','#777777'),'w':('white','#999999')}
INK='#1a1a1a'; MID='#444444'
def col(k): return ('white','black') if BW else PAL[k]
def canvas(w,h):
    f=plt.figure(figsize=(w,h)); ax=f.add_axes([0,0,1,1]); ax.set_xlim(0,w); ax.set_ylim(0,h); ax.axis('off'); return f,ax
def box(ax,x,y,w,h,t,k='b',fs=9,bold=False,lw=1.1,ls='-'):
    fc,ec=col(k)
    ax.add_patch(FancyBboxPatch((x-w/2,y-h/2),w,h,boxstyle='round,pad=0,rounding_size=0.05',fc=fc,ec=ec,lw=lw,ls=ls))
    if t: ax.text(x,y,t,ha='center',va='center',fontsize=fs,color=INK,fontweight='bold' if bold else 'normal',linespacing=1.25)
def arr(ax,p,q,t=None,ls='-',both=False,fs=7.6,off=(0,0.07),ha='center'):
    c='black' if BW else MID
    ax.add_patch(FancyArrowPatch(p,q,arrowstyle='<|-|>' if both else '-|>',mutation_scale=9,color=c,lw=1,linestyle=ls,shrinkA=0,shrinkB=0))
    if t: ax.text((p[0]+q[0])/2+off[0],(p[1]+q[1])/2+off[1],t,ha=ha,va='bottom',fontsize=fs,color=INK if BW else MID)
def note(ax,x,y,t,fs=7.8,ha='center',va='center',it=False):
    ax.text(x,y,t,ha=ha,va=va,fontsize=fs,color=INK if BW else MID,style='italic' if it else 'normal',linespacing=1.25)
def save(f,name): f.savefig(OUT+'/'+name,dpi=220); plt.close(f)
T=lambda en,zh: zh if ZH else en
# 1 research framework
f,ax=canvas(6.2,1.75)
steps=[(T('Student\nquestionnaire\n(n = 74)','学生问卷\n（n = 74）'),'a',T('priorities, sources,\ntrust, sharing,\nGPA by year','优先考虑、来源、\n信任、分享、\n分年级 GPA')),
       (T('Synthetic\ncohorts\n(Y2, Y3)','合成学生群体\n（大二、大三）'),'b',T('largest remainder,\nseed 42,\nGPA-first 18 / 21','最大余数法、\n种子 42、\nGPA 优先 18 / 21')),
       (T('Multi-agent\nsimulation','多智能体\n模拟'),'b',T('Qwen3-14B-AWQ,\nscheduler,\nevent log','Qwen3-14B-AWQ、\n调度器、\n事件日志')),
       (T('Paired\nexperiments','配对实验'),'c',T('natural vs indep.,\nY2 vs Y3,\nsenior replies','自然组 vs 独立组、\n大二 vs 大三、\n学长答复')),
       (T('Evaluation\nand analysis','评估与分析'),'d',T('requirements,\nMcNemar tests,\ntrace reading','需求验证、\nMcNemar 检验、\n轨迹细读'))]
xs=[0.62+i*1.24 for i in range(5)]
for (t,k,d),x in zip(steps,xs):
    box(ax,x,1.2,1.06,0.78,t,k,fs=8.6,bold=True); note(ax,x,0.4,d,fs=7.6)
for a,b in zip(xs,xs[1:]): arr(ax,(a+0.53,1.2),(b-0.53,1.2))
save(f,'flow_framework.png')
# 2 system architecture
f,ax=canvas(6.2,4.3)
ax.add_patch(Rectangle((0.08,0.1),4.22,4.1,fill=False,ls='--',lw=0.9,ec='black' if BW else '#888888'))
note(ax,0.16,4.06,T('Simulation host (Python)','模拟主机（Python）'),fs=7.6,ha='left')
X=[0.78,2.18,3.58]; Y=[3.45,2.35,1.25]; W,H=1.28,0.7
box(ax,X[0],Y[0],W,H,T('Scenario builder\nprofiles · network\ncourses','情景构建器\n画像 · 网络\n课程'),'a',fs=8)
box(ax,X[1],Y[0],W,H,T('Event scheduler\npriority queue\nbatched workers','事件调度器\n优先队列\n批量工作线程'),'b',fs=8,bold=True)
box(ax,X[2],Y[0],W,H,T('Condition controller\nnatural / indep.\nA1 / A2','条件控制器\n自然 / 独立\nA1 / A2'),'b',fs=7.8)
box(ax,X[0],Y[1],W,H,T('Agent state\nprofile · memory\nbeliefs','智能体状态\n画像 · 记忆\n判断'),'c',fs=8)
box(ax,X[1],Y[1],W,H,T('Context builder\nvisible info +\naction schema','上下文构建器\n可见信息 +\n行动模式'),'b',fs=8)
box(ax,X[2],Y[1]-0.12,W,H,T('Validator\nschema · evidence\ngate · retry','校验器\n模式 · 证据\n门控 · 重试'),'f',fs=8)
box(ax,X[0],Y[2],W,H,T('Message bus\nsend → deliver\n→ read','消息总线\n发送 → 投递\n→ 阅读'),'c',fs=8)
box(ax,X[1],Y[2],W,H,T('State updater\nappraisal · update\nsubmission','状态更新器\n评价 · 更新\n提交'),'b',fs=8)
box(ax,X[2],Y[2]-0.1,W,0.55,T('Replay and\nverification','回放与校验'),'d',fs=8)
box(ax,2.18,0.42,4.0,0.4,T('SQLite study database: events · model calls · state snapshots','SQLite 研究数据库：事件 · 模型调用 · 状态快照'),'g',fs=8)
LX=5.5; box(ax,LX,2.55,1.3,1.05,T('LLM service\nvLLM\nQwen3-14B-AWQ\nguided JSON','LLM 服务\nvLLM\nQwen3-14B-AWQ\nJSON 引导解码'),'e',fs=8,bold=True)
box(ax,LX,1.1,1.3,0.62,T('Trace viewer\n(React)','轨迹查看页面\n（React）'),'a',fs=8)
h=W/2; v=H/2
arr(ax,(X[0]+h,Y[0]),(X[1]-h,Y[0])); arr(ax,(X[2]-h,Y[0]),(X[1]+h,Y[0]))
arr(ax,(X[1],Y[0]-v),(X[1],Y[1]+v)); arr(ax,(X[0]+h,Y[1]),(X[1]-h,Y[1]))
arr(ax,(X[1]+0.35,Y[1]+v),(LX-0.65,2.92)); note(ax,3.6,2.86,T('request','请求'),fs=7.2)
arr(ax,(LX-0.65,2.3),(X[2]+h,2.25)); note(ax,4.55,2.32,T('response','回答'),fs=7.0)
arr(ax,(X[2],Y[1]-0.12-v),(X[1]+h,Y[2]+0.12)); note(ax,3.2,1.72,T('valid','有效'),fs=7.2)
arr(ax,(X[1]-h,Y[2]),(X[0]+h,Y[2])); arr(ax,(X[0],Y[2]+v),(X[0],Y[1]-v))
arr(ax,(X[1],Y[2]-v),(X[1],0.62)); arr(ax,(X[2],0.62),(X[2],Y[2]-0.375),both=True)
arr(ax,(4.18,0.42),(LX-0.65,0.95)); note(ax,4.6,0.55,T('read-only','只读'),fs=7.2,ha='left')
save(f,'tech_architecture.png')
# 3 agent memory architecture
f,ax=canvas(6.2,4.0)
box(ax,0.62,2.05,1.04,1.55,T('PROFILE\n\ngoal · weights\nestimated\nmarks · trust\nschedule','画像\n\n目标 · 权重\n预估分\n信任 · 分享\n日程'),'a',fs=8)
fc,ec=col('b'); ax.add_patch(FancyBboxPatch((1.36,0.95),3.4,2.25,boxstyle='round,pad=0,rounding_size=0.06',fc=fc,ec=ec,lw=1.4))
note(ax,3.06,3.02,T('MEMORY (private to each student)','记忆（每名学生私有）'),fs=8.6); ax.texts[-1].set_fontweight('bold')
rows=[(T('Background','背景记忆'),T('past choices · materials · contacts','以往经历 · 材料 · 联系人')),
      (T('Read','阅读记忆'),T('opened items only, with source, time','只含打开过的条目及来源、时间')),
      (T('Assessment','评价记忆'),T('course × dimension judgements, quotes','课程 × 维度的判断及原句')),
      (T('Working','工作记忆'),T('opening · comparison · open questions','开场 · 当前比较 · 未解决的问题'))]
for i,(a,b) in enumerate(rows):
    y=2.62-i*0.45
    box(ax,1.95,y,0.95,0.36,a,'w',fs=7.8,bold=True); box(ax,3.58,y,2.18,0.36,b,'w',fs=7.3)
box(ax,5.55,2.05,1.15,1.55,T('DECISION\n\nnext action, or\nsubmission with\nreason and\ncited sources','决策\n\n下一步行动，\n或附理由和\n引用来源的\n提交'),'f',fs=8)
box(ax,3.06,3.68,3.4,0.42,T('COMMUNICATION: read · handbook · message · share','交流：阅读 · 查阅手册 · 发消息 · 分享'),'c',fs=7.8)
box(ax,3.06,0.4,3.4,0.58,T('REFLECTION: appraisal after reading · recall at decision\nprivate review · open questions after submitting','反思：阅读后评价 · 决策时回顾\n私人复盘 · 提交后记录未解决的问题'),'d',fs=7.4)
arr(ax,(1.14,2.05),(1.36,2.05)); arr(ax,(4.76,2.05),(4.975,2.05))
arr(ax,(3.06,3.47),(3.06,3.2)); note(ax,3.16,3.34,T('opened items enter memory','打开的条目进入记忆'),fs=7.2,ha='left')
arr(ax,(2.56,0.95),(2.56,0.69)); arr(ax,(3.56,0.69),(3.56,0.95))
note(ax,2.46,0.82,T('retrieve','提取'),fs=7.2,ha='right'); note(ax,3.66,0.82,T('write back','写回'),fs=7.2,ha='left')
arr(ax,(5.55,2.83),(5.55,3.68),ls='--'); arr(ax,(5.55,3.68),(4.76,3.68),ls='--')
arr(ax,(5.55,1.27),(5.55,0.4),ls='--'); arr(ax,(5.55,0.4),(4.76,0.4),ls='--')
note(ax,5.62,3.25,T('send /\nshare','发送 /\n分享'),fs=7.2,ha='left'); note(ax,5.62,0.85,T('next\nturn','下一次\n机会'),fs=7.2,ha='left')
save(f,'flow_memory.png')
# 4 experimental design
f,ax=canvas(6.2,3.9)
box(ax,3.1,3.6,4.4,0.42,T('Cohorts: Year 2 (18 GPA-first) and Year 3 (21 GPA-first)','群体：大二（18 名 GPA 优先）与大三（21 名 GPA 优先）'),'a',fs=8.4,bold=True)
box(ax,3.1,2.95,3.0,0.4,T('Shared private-opening snapshot (Day 0)','共同的私人开场快照（第 0 天）'),'b',fs=8.2)
box(ax,1.5,2.1,2.6,0.62,T('Natural condition\npeers, group, encounters, handbook','自然组\n同伴、学生群、偶遇、手册'),'b',fs=8)
box(ax,4.7,2.1,2.6,0.62,T('Independent condition\nhandbook and private review only','独立组\n只有手册和私人复盘'),'b',fs=8)
arr(ax,(3.1,3.39),(3.1,3.15)); arr(ax,(2.6,2.75),(1.8,2.41)); arr(ax,(3.6,2.75),(4.4,2.41))
arr(ax,(2.8,2.2),(3.4,2.2),both=True,ls='--'); note(ax,3.1,2.28,T('RQ2\npaired','RQ2\n配对'),fs=7.4,va='bottom')
box(ax,1.5,1.25,2.6,0.4,T('Pre-submission checkpoint','提交前检查点'),'c',fs=8)
arr(ax,(1.5,1.79),(1.5,1.45))
for x,t in ((0.55,T('No reply','无回复')),(1.5,T('Excerpts','摘录')),(2.45,T('Excerpts +\nadvice','摘录 +\n建议'))):
    box(ax,x,0.48,0.82,0.5,t,'w',fs=7.8); arr(ax,(1.5,1.05),(x,0.73))
note(ax,1.5,0.1,T('12 recipients drawn at random (RQ3)','随机抽取 12 名获答复者（RQ3）'),fs=7.6)
box(ax,4.7,0.9,2.6,0.78,T('Component analysis (RQ1)\nA1: no scheduled review\nA2: no recall at decision','组件分析（RQ1）\nA1：去掉安排的复盘\nA2：决策时不回顾'),'d',fs=8)
arr(ax,(2.8,1.84),(3.4,1.1),ls='--')
note(ax,5.55,2.92,T('RQ2: Year 2 vs Year 3\nacross all arms','RQ2：大二 vs 大三\n贯穿所有条件'),fs=7.6)
save(f,'flow_experiment.png')
# 5 sequence diagram
f,ax=canvas(6.2,4.0)
names=[T('Scheduler','调度器'),T('Agent state','智能体状态'),T('Context\nbuilder','上下文\n构建器'),T('vLLM\n(Qwen3)','vLLM\n（Qwen3）'),T('Validator','校验器'),T('SQLite','SQLite')]
xs=[0.55+i*1.02 for i in range(6)]
for x,n in zip(xs,names):
    box(ax,x,3.68,0.88,0.44,n,'b',fs=7.8,bold=True); ax.plot([x,x],[3.46,0.12],ls='--',lw=0.8,color='black' if BW else '#999999')
msgs=[(0,1,T('1 pop event','1 取出事件')),(1,2,T('2 visible info','2 可见信息')),(2,3,T('3 prompt + schema','3 提示 + 模式')),(3,4,T('4 response','4 回答')),
      (4,5,T('5 log call','5 记录调用')),(4,1,T('6a valid → apply update','6a 有效 → 应用更新')),(4,0,T('6b invalid → re-queue once','6b 无效 → 重新排队一次'),'--'),
      (1,5,T('7 save snapshot','7 保存快照')),(1,0,T('8 schedule follow-ups','8 安排后续事件'))]
for i,m in enumerate(msgs):
    a,b,t=m[:3]; y=3.15-i*0.36
    arr(ax,(xs[a],y),(xs[b],y),ls=m[3] if len(m)>3 else '-')
    note(ax,(xs[a]+xs[b])/2,y+0.1,t,fs=7.6)
save(f,'tech_sequence.png')
print('ok',lang,style)
