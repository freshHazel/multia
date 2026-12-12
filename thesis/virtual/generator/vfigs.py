import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt, numpy as np, json, sys
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
Z=sys.argv[1]=='zh'; D='/tmp/claude-0/s/918753236982/scratchpad/virt/'; O=D+'fig/'+('zh_' if Z else 'en_')
o=json.load(open(D+'vstats.json'))
plt.rcParams.update({'font.family':'WenQuanYi Zen Hei' if Z else 'DejaVu Sans','font.size':10,'axes.spines.top':False,'axes.spines.right':False,'axes.edgecolor':'#bbbbbb','xtick.color':'#555','ytick.color':'#555'})
C=['#257de0','#f47230','#00b894','#f2a600','#ee7fac']; T=lambda e,z: z if Z else e
Y2,Y3=T('Year 2','大二'),T('Year 3','大三')
CS=[T('C01 Data\nPractice','C01\n数据实践'),T('C02 Software\nDesign','C02\n软件设计'),T('C03 Intelligent\nSystems','C03\n智能系统'),T('C04 Interaction\nResearch','C04\n交互研究')]
def bars(ax,g,ser,labs,ymax,title='',yl='',fs=8.5):
    n=len(ser); w=0.8/n; x=np.arange(len(g))
    for i,(v,l) in enumerate(zip(ser,labs)):
        b=ax.bar(x+(i-(n-1)/2)*w,v,w-0.04,color=C[i],label=l)
        for r in b: ax.text(r.get_x()+r.get_width()/2,r.get_height()+ymax*0.012,str(int(r.get_height())),ha='center',fontsize=fs)
    ax.set_xticks(x); ax.set_xticklabels(g,fontsize=8.5); ax.set_ylim(0,ymax); ax.set_title(title,loc='left',fontsize=10); ax.set_ylabel(yl)
    ax.yaxis.grid(True,color='#eee'); ax.set_axisbelow(True)
def save(f,n): f.tight_layout(); f.savefig(O+n,dpi=200); plt.close(f)
def box(ax,x,y,w,h,t,fc,ec,fs=8.5,b=False):
    ax.add_patch(FancyBboxPatch((x-w/2,y-h/2),w,h,boxstyle='round,pad=0.02,rounding_size=0.06',fc=fc,ec=ec,lw=1.2)); ax.text(x,y,t,ha='center',va='center',fontsize=fs,fontweight='bold' if b else 'normal')
def arr(ax,x1,y1,x2,y2,ls='-'): ax.add_patch(FancyArrowPatch((x1,y1),(x2,y2),arrowstyle='-|>',mutation_scale=12,color='#666',lw=1.2,linestyle=ls))
# framework
f,ax=plt.subplots(figsize=(10,2.8)); ax.set_xlim(0,10); ax.set_ylim(0,2.8); ax.axis('off')
st=[(T('Student\nquestionnaire\n(n = 74)','学生问卷\n（n = 74）'),'#fff3e8',C[1]),(T('Generator\nparameters','生成器参数'),'#eaf2fc',C[0]),(T('Virtual-data\ngenerator\n(seed 2026)','虚拟数据\n生成器\n（种子 2026）'),'#eaf2fc',C[0]),(T('Paired virtual\nconditions','配对的\n虚拟条件'),'#e6f8f3',C[2]),(T('Outcome and\nprocess analysis','结果与\n过程分析'),'#fff8e1',C[3])]
xs=np.linspace(1,9,5)
for (t,fc,ec),x in zip(st,xs): box(ax,x,1.75,1.6,1.1,t,fc,ec,9,True)
for a,b in zip(xs,xs[1:]): arr(ax,a+0.82,1.75,b-0.82,1.75)
sub=[T('priorities, sources,\nGPA attitude by year','偏好、来源、\n分年级 GPA 态度'),T('cohort sizes, weights,\nmark baselines, rates','群体规模、权重、\n预估分基准、概率'),T('profile · memory ·\nreflection · communication\n· decision','画像 · 记忆 · 反思 ·\n交流 · 决策'),T('natural / independent ·\nY2 / Y3 · reply arms ·\ncomponents','自然组／独立组 · 大二／大三 ·\n答复条件 · 组件'),T('paired counts,\nMcNemar tests,\nvirtual traces','配对计数、\nMcNemar 检验、\n虚拟轨迹')]
for t,x in zip(sub,xs): ax.text(x,0.45,t,ha='center',va='center',fontsize=7.8,color='#555')
save(f,'framework.png')
# architecture of virtual student
f,ax=plt.subplots(figsize=(10,4.2)); ax.set_xlim(0,10); ax.set_ylim(0,4.2); ax.axis('off')
box(ax,1.2,2.1,2.0,2.4,T('PROFILE\ntype (GPA-first,\ninterest-led, practical)\nfour weights\nestimated marks\nopenness · contacts','画像\n类型（GPA 优先、\n兴趣主导、现实取舍）\n四项权重\n预估分\n开放度 · 联系人'),'#fff3e8',C[1],8)
box(ax,4.3,2.1,3.0,2.4,T('MEMORY\nbeliefs per course:\nworkload, predictability\nlist of items read\n(handbook, relayed)','记忆\n每门课的判断：\n工作量、评分可预期性\n读过的条目列表\n（手册、转述经历）'),'#eaf2fc',C[0],8)
box(ax,4.3,0.4,3.0,0.6,T('REFLECTION: recall at decision · scheduled review','反思：决策时回顾 · 安排的复盘'),'#fff8e1',C[3],7.8)
box(ax,4.3,3.8,3.0,0.6,T('COMMUNICATION: questions · relayed experiences','交流：提问 · 转述经历'),'#e6f8f3',C[2],7.8)
box(ax,8.2,2.1,2.6,2.4,T('DECISION\nutility of each course\nsubmit if margin\n> threshold (from Day 2)\nor at Day 5','决策\n计算每门课的效用\n差距超过阈值即提交\n（第 2 天起）\n或第 5 天截止'),'#fdeef4',C[4],8)
arr(ax,2.2,2.1,2.8,2.1); arr(ax,5.8,2.1,6.9,2.1); arr(ax,4.3,3.5,4.3,3.3); arr(ax,4.0,0.7,4.0,0.9); arr(ax,4.6,0.9,4.6,0.7)
save(f,'architecture.png')
# design
f,ax=plt.subplots(figsize=(10,3.6)); ax.set_xlim(0,10); ax.set_ylim(0,3.6); ax.axis('off')
box(ax,5,3.2,4.8,0.5,T('Cohort generated (Year 2 or Year 3), opening choices fixed','生成群体（大二或大三），开场选择固定'),'#fff3e8',C[1],8.5)
for x,t in ((1.3,T('Natural\n(questions, relayed\nexperiences)','自然组\n（提问、转述经历）')),(3.7,T('Independent\n(no peer exchange)','独立组\n（无同伴交流）')),(6.3,T('A1: no scheduled\nreview','A1：无安排的复盘')),(8.7,T('A2: no recall\nat decision','A2：决策时不回顾'))):
    box(ax,x,2.0,2.0,0.9,t,'#eaf2fc',C[0],8); arr(ax,5,2.95,x,2.47)
box(ax,1.3,0.55,2.4,0.8,T('Senior replies, 12 random\nrecipients: no reply ·\nexcerpts · excerpts + advice','学长答复，随机 12 人：\n无回复 · 摘录 ·\n摘录＋建议'),'#e6f8f3',C[2],7.6); arr(ax,1.3,1.55,1.3,0.97)
save(f,'design.png')
for y,(yk,Yl) in enumerate((('2',Y2),('3',Y3))): pass
# opening vs final
f,axs=plt.subplots(1,2,figsize=(10,3.4),sharey=True)
for ax,(yk,Yl) in zip(axs,(('2',Y2),('3',Y3))):
    n=o[yk]['natural']; bars(ax,CS,[n['opening'],n['final']],[T('Opening','开场'),T('Final (natural)','最终（自然组）')],24,Yl,T('Students (n = 30)','人数（n = 30）') if yk=='2' else '')
axs[0].legend(frameon=False); save(f,'courses.png')
# natural vs independent days
days=[T('Day 2','第 2 天'),T('Day 3','第 3 天'),T('Day 4','第 4 天'),T('Day 5','第 5 天')]
f,axs=plt.subplots(1,2,figsize=(10,3.3),sharey=True)
for ax,(yk,Yl) in zip(axs,(('2',Y2),('3',Y3))):
    bars(ax,days,[o[yk]['natural']['days'],o[yk]['independent']['days']],[T('Natural','自然组'),T('Independent','独立组')],32,Yl,T('Students submitting','提交人数') if yk=='2' else '')
axs[0].legend(frameon=False); save(f,'natind.png')
# senior
f,axs=plt.subplots(1,2,figsize=(10.5,3.5),gridspec_kw={'width_ratios':[1.5,1]})
s2,s3=o['2']['senior'],o['3']['senior']
bars(axs[0],[T('Excerpts\nvs no reply','只给摘录\nvs 无回复'),T('Excerpts + advice\nvs no reply','摘录＋建议\nvs 无回复'),T('Excerpts + advice\nvs excerpts','摘录＋建议\nvs 只给摘录')],[[len(s2['diff_ex_nr']),len(s2['diff_ad_nr']),len(s2['diff_ad_ex'])],[len(s3['diff_ex_nr']),len(s3['diff_ad_nr']),len(s3['diff_ad_ex'])]],[Y2,Y3],8,T('Recipients submitting a different course (n = 12)','两种条件下选课不同的获答复者（n = 12）'),T('Students','人数'))
bars(axs[1],[T('Excerpts','只给摘录'),T('Excerpts +\nadvice','摘录＋建议')],[[len(s2['new_ex']),len(s2['new_ad'])],[len(s3['new_ex']),len(s3['new_ad'])]],[Y2,Y3],8,T('New switches','新增改选'))
axs[0].legend(frameon=False,loc='upper left'); save(f,'senior.png')
# components
f,axs=plt.subplots(1,2,figsize=(10,3.3))
bars(axs[0],[Y2,Y3],[[len(o[k]['natural']['late']) for k in '23'],[len(o[k]['A1']['late']) for k in '23'],[len(o[k]['A2']['late']) for k in '23']],[T('Full','完整'),T('A1 no review','A1 无复盘'),T('A2 no recall','A2 不回顾')],6,T('Students submitting on Day 3 or later','第 3 天及以后提交的人数'))
bars(axs[1],[Y2,Y3],[[o[k]['natural']['reviews'] for k in '23'],[o[k]['A1']['reviews'] for k in '23'],[o[k]['A2']['reviews'] for k in '23']],[T('Full','完整'),T('A1 no review','A1 无复盘'),T('A2 no recall','A2 不回顾')],8,T('Scheduled private reviews','安排的私人复盘次数'))
axs[0].legend(frameon=False,fontsize=8); save(f,'components.png')
# stance + cited/unresolved
f,axs=plt.subplots(1,2,figsize=(10.5,3.3))
order=['accept','partly','uncertain','reject']; nm=[T('Accept','接受'),T('Partly accept','部分接受'),T('Uncertain','不确定'),T('Reject','拒绝')]
x=np.arange(4)
for i,yk in enumerate('23'):
    v=[o[yk]['natural']['stance'].get(k,0) for k in order]; b=axs[0].bar(x+(i-0.5)*0.36,v,0.34,color=C[i],label=[Y2,Y3][i])
    for r in b: axs[0].text(r.get_x()+r.get_width()/2,r.get_height()+1,str(int(r.get_height())),ha='center',fontsize=8.5)
axs[0].set_xticks(x); axs[0].set_xticklabels(nm,fontsize=8.5); axs[0].set_title(T('Stance towards appraised items (natural)','对被评价材料的态度（自然组）'),loc='left',fontsize=10); axs[0].legend(frameon=False); axs[0].yaxis.grid(True,color='#eee'); axs[0].set_axisbelow(True)
g=[T('Natural','自然组'),T('Independent','独立组')]
bars(axs[1],g,[[o['2']['natural']['unresolved'],o['2']['independent']['unresolved']],[o['3']['natural']['unresolved'],o['3']['independent']['unresolved']]],[Y2,Y3],34,T('Unresolved workload question at submission','提交时工作量问题仍未解决'))
save(f,'process.png')
print('ok')
