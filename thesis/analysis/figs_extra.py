import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt, numpy as np, sys
from matplotlib.patches import Rectangle
lang=sys.argv[1]; Z=lang=='zh'
O='/tmp/claude-0/s/918753236982/scratchpad/work/'+('f5zh/' if Z else 'f5/')
plt.rcParams.update({'font.family':'WenQuanYi Zen Hei' if Z else 'DejaVu Sans','font.size':10,'axes.spines.top':False,'axes.spines.right':False,'axes.edgecolor':'#bbbbbb','xtick.color':'#555555','ytick.color':'#555555'})
C=['#257de0','#f47230','#00b894','#f2a600','#8a8a8a']
T=lambda e,z: z if Z else e
# Q6 GPA item
f,axs=plt.subplots(1,2,figsize=(10,3.3),gridspec_kw={'width_ratios':[1.35,1]})
lab=[T('Strongly\ndisagree','非常\n不同意'),T('Disagree','不同意'),T('Unsure','不确定'),T('Agree','同意'),T('Strongly\nagree','非常\n同意')]
v=[0,3,19,30,22]; col=['#c9c9c9','#a8a8a8','#d9d9d9','#84b9f3','#257de0']
b=axs[0].bar(lab,v,color=col,width=0.62)
for r in b: axs[0].text(r.get_x()+r.get_width()/2,r.get_height()+0.6,str(int(r.get_height())),ha='center',fontsize=9)
axs[0].set_ylabel(T('Respondents (n = 74)','人数（n = 74）')); axs[0].set_ylim(0,36); axs[0].yaxis.grid(True,color='#eeeeee'); axs[0].set_axisbelow(True)
axs[0].set_title(T('“When GPA matters for postgraduate applications, I prioritise\na course with a more secure grade”','“当 GPA 对升学很重要时，我会优先选成绩更有保障的课程”'),loc='left',fontsize=9.5)
grp=[T('Year 2\n(n = 15)','大二\n（n = 15）'),T('Year 3\n(n = 21)','大三\n（n = 21）'),T('High-GPA goal\nin Q3 (n = 43)','Q3 选择高 GPA\n目标（n = 43）'),T('All\n(n = 74)','全部\n（n = 74）')]
p=[9/15,15/21,31/43,52/74]; t=['9/15','15/21','31/43','52/74']
b=axs[1].bar(grp,[x*100 for x in p],color=[C[0],C[1],C[2],C[4]],width=0.6)
for r,s in zip(b,t): axs[1].text(r.get_x()+r.get_width()/2,r.get_height()+1.5,f'{r.get_height():.0f}%\n({s})',ha='center',fontsize=8.5)
axs[1].set_ylim(0,100); axs[1].set_ylabel(T('% agree or strongly agree','同意或非常同意（%）')); axs[1].yaxis.grid(True,color='#eeeeee'); axs[1].set_axisbelow(True)
axs[1].tick_params(axis='x',labelsize=8.5)
f.tight_layout(); f.savefig(O+'survey_q6.png',dpi=200); plt.close(f)
# Q11 + reasons shift
f,axs=plt.subplots(1,2,figsize=(10,3.4))
src=[T('A senior who took the course\ngives a first-hand example','修过课的学长学姐\n举出亲身例子'),T('A close friend says so\nfrom their own judgment','好友根据自己的\n判断这样说'),T('Several same-year\nclassmates say so','几位同年级同学\n都这样说'),T('Such comments would not\nusually affect my choice','这类评价通常\n不会影响我的选择')]
v=[39,13,11,11]
b=axs[0].barh(src[::-1],v[::-1],color=[C[4],C[4],C[4],C[1]],height=0.6)
for r in b: axs[0].text(r.get_width()+0.6,r.get_y()+r.get_height()/2,str(int(r.get_width())),va='center',fontsize=9)
axs[0].set_xlim(0,46); axs[0].set_xlabel(T('Respondents (n = 74)','人数（n = 74）')); axs[0].tick_params(axis='y',labelsize=8.5)
axs[0].set_title(T('Q11 Hearing “the actual workload is much heavier than\nexpected”: which source would most make you reconsider?','Q11 听到“这门课实际工作量比预期大很多”时，\n哪种情况最容易使你重新考虑？'),loc='left',fontsize=9.5)
th=[T('Assessment\nformat','考核形式'),T('Grades','成绩'),T('Workload\nand time','难度与\n工作量'),T('Teaching','教学'),T('Interest\nand career','兴趣与\n职业')]
before=[66.2,32.4,8.8,2.9,5.9]; after=[21.9,10.9,28.1,26.6,15.6]
x=np.arange(5); b1=axs[1].bar(x-0.19,before,0.36,color=C[0],label=T('Before peer comments (Q14, n = 68)','阅读同伴评论前（Q14，n = 68）')); b2=axs[1].bar(x+0.19,after,0.36,color=C[1],label=T('After peer comments (Q16, n = 64)','阅读同伴评论后（Q16，n = 64）'))
for bb in (b1,b2):
    for r in bb: axs[1].text(r.get_x()+r.get_width()/2,r.get_height()+1,f'{r.get_height():.0f}',ha='center',fontsize=8)
axs[1].set_xticks(x); axs[1].set_xticklabels(th,fontsize=8.5); axs[1].set_ylim(0,80); axs[1].set_ylabel(T('% of reasons mentioning theme','提及该主题的理由占比（%）'))
axs[1].legend(frameon=False,fontsize=8); axs[1].yaxis.grid(True,color='#eeeeee'); axs[1].set_axisbelow(True)
axs[1].set_title(T('Ranking task: themes in respondents’ reasons','排序任务：受访者理由中的主题'),loc='left',fontsize=9.5)
f.tight_layout(); f.savefig(O+'survey_q11.png',dpi=200); plt.close(f)
# placeholders
for i,(e,z) in enumerate([('Screenshot to be inserted: trace viewer — student profile and event timeline','此处插入截图：轨迹查看页面——学生画像与事件时间线'),
                          ('Screenshot to be inserted: information-flow view — conversation threads with read receipts','此处插入截图：信息流视图——按会话分组的对话与阅读回执'),
                          ('Screenshot to be inserted: decision-evolution view of S11 (Year 3)','此处插入截图：大三 S11 的决策演变视图'),
                          ('Screenshot to be inserted: S01 (Year 2) trace with cited handbook entries','此处插入截图：大二 S01 的轨迹及所引用的手册条目')]):
    f,ax=plt.subplots(figsize=(10,4.6)); ax.axis('off'); ax.set_xlim(0,1); ax.set_ylim(0,1)
    ax.add_patch(Rectangle((0.01,0.02),0.98,0.96,fc='#f4f6f9',ec='#9aa7b8',lw=1.5,ls='--'))
    ax.text(0.5,0.5,T(e,z),ha='center',va='center',fontsize=13,color='#4a5568',wrap=True)
    f.savefig(O+f'placeholder_{i+1}.png',dpi=150); plt.close(f)
print('ok')
