import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt, sys
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
Z=sys.argv[1]=='zh'; O='/tmp/claude-0/s/918753236982/scratchpad/work/'+('f5zh/' if Z else 'f5/')
plt.rcParams.update({'font.family':'WenQuanYi Zen Hei' if Z else 'DejaVu Sans'})
T=lambda e,z: z if Z else e
f,ax=plt.subplots(figsize=(11,6.4)); ax.set_xlim(0,11); ax.set_ylim(0,6.4); ax.axis('off')
def box(x,y,w,h,t,fc,ec,fs=8.6,b=False):
    ax.add_patch(FancyBboxPatch((x,y),w,h,boxstyle='round,pad=0.02,rounding_size=0.08',fc=fc,ec=ec,lw=1.3)); ax.text(x+w/2,y+h/2,t,ha='center',va='center',fontsize=fs,fontweight='bold' if b else 'normal',color='#191919')
def arr(x1,y1,x2,y2,t=None,ls='-',c='#555555',dx=0,dy=0.1):
    ax.add_patch(FancyArrowPatch((x1,y1),(x2,y2),arrowstyle='-|>',mutation_scale=12,color=c,lw=1.3,linestyle=ls))
    if t: ax.text((x1+x2)/2+dx,(y1+y2)/2+dy,t,ha='center',fontsize=7.8,color='#444444')
# profile
box(0.15,2.2,1.85,2.4,T('PROFILE\n\ngoal · 7 weights\nestimated marks\ntraits · trust\nsharing style\nschedule','画像\n\n目标 · 七项权重\n预估分\n性格特征 · 信任\n分享方式\n日程'),'#fff3e8','#f47230',8.6)
# memory container
ax.add_patch(FancyBboxPatch((2.7,1.55),4.6,3.7,boxstyle='round,pad=0.02,rounding_size=0.1',fc='#f5f8fd',ec='#257de0',lw=1.6))
ax.text(5.0,5.0,T('MEMORY (private to each student)','记忆（每名学生私有）'),ha='center',fontsize=9.5,fontweight='bold',color='#1b64be')
mem=[(T('Background memory','背景记忆'),T('prior choice experience · private\nmaterials · contacts and ties','以往选课经历 · 私人材料 ·\n联系人与关系')),
     (T('Read memory (episodic)','阅读记忆（情景记忆）'),T('only items actually opened: text, source\ntype, sender, course, time read','只保存真正打开过的内容：原文、\n来源类型、发送者、课程、阅读时间')),
     (T('Assessment memory','评价记忆'),T('course × dimension judgments with\ncited quote and source','课程 × 维度的判断，\n附所引原句和来源')),
     (T('Working memory','工作记忆'),T('private opening · current comparison ·\nopen questions · latest private review','私人开场 · 当前比较 ·\n未解决疑问 · 最近一次私人复盘'))]
for i,(h,t) in enumerate(mem):
    y=4.15-i*0.83
    box(2.9,y,1.55,0.68,h,'#eaf2fc','#257de0',7.8,True); box(4.55,y,2.55,0.68,t,'white','#9dc8f7',7.2)
# communication
box(2.95,5.55,4.1,0.7,T('COMMUNICATION\nread · consult handbook · message · share relayed experience · encounter','交流\n阅读 · 查阅手册 · 发消息 · 分享转述经历 · 偶遇'),'#e6f8f3','#00b894',8.0,False)
arr(5.0,5.55,5.0,5.27,T('opened items enter read memory','打开的内容进入阅读记忆'),dx=1.65,dy=-0.08)
# reflection
box(2.7,0.15,4.6,1.05,T('REFLECTION\n① appraisal after each reading  ② recall of own assessments at each decision\n③ scheduled private review  ④ open questions recorded after submission','反思\n① 每次阅读后的逐条评价  ② 每次决策时回顾自己的评价\n③ 安排的私人复盘  ④ 提交后记录未解决的疑问'),'#fff8e1','#f2a600',8.0)
arr(4.2,1.55,4.2,1.2,ls='-'); arr(5.8,1.2,5.8,1.55); ax.text(3.55,1.33,T('retrieve','提取'),fontsize=7.6,color='#444'); ax.text(5.95,1.33,T('write back','写回'),fontsize=7.6,color='#444')
# decision
box(8.0,2.2,2.8,2.4,T('DECISION\n\nnext action or\nsubmission among\neligible courses\n+ reason\n+ cited read sources','决策\n\n下一步行动，或在\n可选课程中提交\n＋ 理由\n＋ 引用的已读来源'),'#fdeef4','#ee7fac',8.6)
arr(2.1,3.4,2.7,3.4); ax.text(2.4,3.62,T('conditions','影响'),ha='center',fontsize=7.6,color='#444')
arr(7.3,3.4,8.0,3.4); ax.text(7.65,3.62,T('visible\ncontext','可见\n信息'),ha='center',fontsize=7.4,color='#444')
arr(9.4,2.2,9.4,0.7,ls='--'); arr(9.4,0.7,7.3,0.7,T('new opportunity','新的行动机会'),ls='--',dy=0.08)
arr(9.4,4.6,9.4,5.9,ls='--'); arr(9.4,5.9,7.05,5.9,T('send / share','发送／分享'),ls='--',dy=0.08)
f.tight_layout(); f.savefig(O+'flow_memory.png',dpi=200)
print('ok')
