import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt, numpy as np, json, sys, sqlite3
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch, Rectangle
Z=sys.argv[1]=='zh'; O='/tmp/claude-0/s/918753236982/scratchpad/work/'+('f5zh/' if Z else 'f5/')
M=json.load(open('/tmp/claude-0/s/918753236982/scratchpad/tech/metrics.json'))
plt.rcParams.update({'font.family':'WenQuanYi Zen Hei' if Z else 'DejaVu Sans','font.size':10,'axes.spines.top':False,'axes.spines.right':False,'axes.edgecolor':'#bbbbbb'})
C=['#257de0','#f47230','#00b894','#f2a600','#ee7fac','#6a4ce2']; T=lambda e,z: z if Z else e
def box(ax,x,y,w,h,t,fc,ec,fs=8.4,b=False):
    ax.add_patch(FancyBboxPatch((x,y),w,h,boxstyle='round,pad=0.02,rounding_size=0.06',fc=fc,ec=ec,lw=1.3)); ax.text(x+w/2,y+h/2,t,ha='center',va='center',fontsize=fs,fontweight='bold' if b else 'normal')
def arr(ax,x1,y1,x2,y2,t=None,ls='-',dx=0,dy=0.08,both=False):
    ax.add_patch(FancyArrowPatch((x1,y1),(x2,y2),arrowstyle='<|-|>' if both else '-|>',mutation_scale=11,color='#555',lw=1.2,linestyle=ls))
    if t: ax.text((x1+x2)/2+dx,(y1+y2)/2+dy,t,ha='center',fontsize=7.4,color='#333')
# ---- system architecture
f,ax=plt.subplots(figsize=(11,6.6)); ax.set_xlim(0,11); ax.set_ylim(0,6.6); ax.axis('off')
ax.add_patch(Rectangle((0.1,0.1),7.3,6.4,fc='none',ec='#bbbbbb',ls='--')); ax.text(0.25,6.3,T('Simulation host (Python 3.12)','模拟主机（Python 3.12）'),fontsize=8.5,color='#666')
box(ax,0.3,4.9,2.2,1.1,T('Scenario builder\nprofiles · network ·\ncourses · materials','情景构建器\n画像 · 网络 ·\n课程 · 材料'),'#fff3e8',C[1])
box(ax,2.8,4.9,2.4,1.1,T('Event scheduler\npriority queue (t, id)\nbatched workers','事件调度器\n优先队列（t, id）\n批量并行'),'#eaf2fc',C[0],8.4,True)
box(ax,5.5,4.9,1.7,1.1,T('Condition\ncontroller\nnatural / indep. /\nA1 / A2','条件控制器\n自然／独立／\nA1／A2'),'#eaf2fc',C[0],7.8)
box(ax,0.3,3.2,2.2,1.2,T('Agent state store\nprofile · read memory ·\nbeliefs · working memory','智能体状态存储\n画像 · 阅读记忆 ·\n判断 · 工作记忆'),'#e6f8f3',C[2])
box(ax,2.8,3.2,2.4,1.2,T('Context builder\nvisible information +\naction schema (JSON)','上下文构建器\n可见信息 +\n行动模式（JSON）'),'#eaf2fc',C[0])
box(ax,5.5,3.2,1.7,1.2,T('Response\nvalidator\nschema · evidence\ngate · retry','回答校验器\n模式 · 证据门控 ·\n重试'),'#fdeef4',C[4],7.8)
box(ax,0.3,1.5,2.2,1.2,T('Message bus\nsend → deliver →\npreview → read','消息总线\n发送 → 投递 →\n预览 → 阅读'),'#e6f8f3',C[2])
box(ax,2.8,1.5,2.4,1.2,T('State updater\nappraisal · belief update ·\nsubmission · follow-ups','状态更新器\n评价 · 判断更新 ·\n提交 · 后续事件'),'#eaf2fc',C[0])
box(ax,5.5,1.5,1.7,1.2,T('Replay &\nverification\nhash pairing ·\nquality report','回放与核验\n哈希配对 ·\n质量报告'),'#fff8e1',C[3],7.8)
box(ax,0.3,0.3,6.9,0.8,T('SQLite study database: queue (events) · calls (prompt hash, visible ids, response, tokens, latency) · snapshots (agent state)','SQLite 研究数据库：queue（事件）· calls（提示哈希、可见条目、回答、token、耗时）· snapshots（智能体状态）'),'#f4f4f4','#888',7.2)
box(ax,8.0,3.6,2.8,1.8,T('LLM inference service\nvLLM · Qwen3-14B-AWQ\nRTX 3090 (24 GiB)\nguided JSON decoding\ntemperature 0','LLM 推理服务\nvLLM · Qwen3-14B-AWQ\nRTX 3090（24 GiB）\nJSON 引导解码\n温度 0'),'#efeafd',C[5],8.4,True)
box(ax,8.0,1.3,2.8,1.4,T('Trace viewer (React)\nprofiles · timelines ·\ninformation flow ·\ndecision evolution','轨迹查看页面（React）\n画像 · 时间线 ·\n信息流 · 决策演变'),'#fff3e8',C[1])
arr(ax,2.5,5.45,2.8,5.45); arr(ax,5.5,5.45,5.2,5.45); arr(ax,4.0,4.9,4.0,4.4,T('event','事件'),dx=0.3)
arr(ax,2.5,3.8,2.8,3.8,T('state','状态'),dy=0.1); arr(ax,5.2,4.1,8.0,4.6,T('request (HTTP)','请求（HTTP）'),dy=0.12); arr(ax,8.0,4.0,7.2,3.75,T('response','回答'),dy=-0.25)
arr(ax,6.35,3.2,5.2,2.4,T('valid','通过'),dx=0.25); arr(ax,5.6,4.4,5.0,4.9,T('retry','重试'),ls='--',dx=-0.3,dy=0.0)
arr(ax,2.8,2.1,2.5,2.1); arr(ax,1.4,2.7,1.4,3.2); arr(ax,4.0,2.7,4.0,3.2,ls='--'); arr(ax,4.0,1.5,4.0,1.1); arr(ax,6.35,1.1,6.35,1.5,both=True)
arr(ax,7.2,0.7,8.0,1.6,T('read-only','只读'),dy=0.1)
f.tight_layout(); f.savefig(O+'tech_architecture.png',dpi=200); plt.close(f)
# ---- sequence diagram
f,ax=plt.subplots(figsize=(11,6.2)); ax.set_xlim(0,11); ax.set_ylim(0,6.4); ax.axis('off')
lanes=[T('Scheduler','调度器'),T('Agent state','智能体状态'),T('Context builder','上下文构建器'),T('vLLM (Qwen3)','vLLM（Qwen3）'),T('Validator','校验器'),T('SQLite','SQLite')]
xs=np.linspace(0.9,10.1,6)
for x,l in zip(xs,lanes):
    ax.add_patch(FancyBboxPatch((x-0.75,5.8),1.5,0.45,boxstyle='round,pad=0.02',fc='#eaf2fc',ec=C[0])); ax.text(x,6.02,l,ha='center',va='center',fontsize=8.3,fontweight='bold'); ax.plot([x,x],[0.2,5.8],color='#bbb',ls='--',lw=1)
msgs=[(0,1,T('1 pop earliest event (t, id); load actor state','1 取出最早事件（t, id）；读取智能体状态')),(1,2,T('2 profile, memory, inbox previews, eligible actions','2 画像、记忆、收件预览、可选行动')),(2,3,T('3 prompt + JSON schema (guided decoding, seed)','3 提示 + JSON 模式（引导解码、种子）')),
      (3,4,T('4 structured response','4 结构化回答')),(4,5,T('5 log call: prompt hash, visible ids, response, tokens, latency','5 记录调用：提示哈希、可见条目、回答、token、耗时')),(4,1,T('6a valid → apply: appraisal, belief update, submission','6a 通过 → 执行：评价、判断更新、提交')),
      (4,0,T('6b invalid → re-queue once with error message','6b 不通过 → 附错误信息重新排队一次')),(1,5,T('7 save state snapshot','7 保存状态快照')),(1,0,T('8 schedule follow-up events (delivery, appraisal, next opportunity)','8 安排后续事件（投递、评价、下一次机会）'))]
y=5.35
for a,b,t in msgs:
    ax.add_patch(FancyArrowPatch((xs[a],y),(xs[b],y),arrowstyle='-|>',mutation_scale=11,color=C[4] if '6b' in t else '#444',lw=1.2,linestyle='--' if '6b' in t else '-'))
    ax.text((xs[a]+xs[b])/2,y+0.07,t,ha='center',fontsize=7.6); y-=0.6
f.tight_layout(); f.savefig(O+'tech_sequence.png',dpi=200); plt.close(f)
# ---- performance: calls by kind and tokens by kind
f,axs=plt.subplots(1,2,figsize=(11,3.6))
kinds=['opportunity','inbox_window','appraise','reply_opportunity','encounter','private_opening','share_opportunity']
kl=[T('Action\nopportunity','行动\n机会'),T('Inbox\nwindow','收件\n窗口'),T('Appraisal','评价'),T('Reply','回复'),T('Encounter','偶遇'),T('Private\nopening','私人\n开场'),T('Share','分享')]
x=np.arange(len(kinds))
for i,r in enumerate(('Y2 natural','Y3 natural')):
    v=[M[r]['calls_by_kind'].get(k,0) for k in kinds]; b=axs[0].bar(x+(i-0.5)*0.38,v,0.36,color=C[i],label=T(r.replace('Y2 natural','Year 2').replace('Y3 natural','Year 3'),'大二' if r.startswith('Y2') else '大三'))
    for rr in b: axs[0].text(rr.get_x()+rr.get_width()/2,rr.get_height()+3,str(int(rr.get_height())),ha='center',fontsize=7.5)
axs[0].set_xticks(x); axs[0].set_xticklabels(kl,fontsize=8); axs[0].set_ylabel(T('Model calls','模型调用次数')); axs[0].legend(frameon=False); axs[0].set_title(T('Model calls by task (natural condition)','按任务划分的模型调用（自然组）'),loc='left',fontsize=10)
runs=['Y2 natural','Y3 natural','Y2 independent','Y3 independent','Y2 A1','Y3 A1','Y3 A2']
rl=[T('Y2\nnat.','大二\n自然'),T('Y3\nnat.','大三\n自然'),T('Y2\nindep.','大二\n独立'),T('Y3\nindep.','大三\n独立'),T('Y2\nA1','大二\nA1'),T('Y3\nA1','大三\nA1'),T('Y3\nA2','大三\nA2')]
v=[M[r]['tokens_total']/1e6 for r in runs]; b=axs[1].bar(range(len(runs)),v,0.6,color=[C[0],C[0],C[2],C[2],C[3],C[3],C[4]])
for rr,val in zip(b,v): axs[1].text(rr.get_x()+rr.get_width()/2,rr.get_height()+0.02,f'{val:.2f}',ha='center',fontsize=8)
axs[1].set_xticks(range(len(runs))); axs[1].set_xticklabels(rl,fontsize=8); axs[1].set_ylabel(T('Total tokens (millions)','token 总数（百万）')); axs[1].set_title(T('Token consumption per run','每组运行的 token 消耗'),loc='left',fontsize=10)
for a in axs: a.yaxis.grid(True,color='#eee'); a.set_axisbelow(True)
f.tight_layout(); f.savefig(O+'tech_calls_tokens.png',dpi=200); plt.close(f)
# ---- latency distribution
B='/tmp/claude-0/s/918753236982/scratchpad/r5/artifacts/fmp-peer-choice-3/'
f,ax=plt.subplots(figsize=(8,3.2))
for i,(r,run) in enumerate((('Y2','v4e-y2-s42'),('Y3','v4e-y3-s42'))):
    s=[x[0] for x in sqlite3.connect(B+run+'/study.sqlite').execute('select seconds from calls') if x[0]]
    ax.hist(s,bins=np.arange(0,80,2.5),alpha=0.6,color=C[i],label=T(f'Year {r[1]} (n = {len(s)})',f'{"大二" if r=="Y2" else "大三"}（n = {len(s)}）'))
ax.set_xlabel(T('Latency per model call (seconds)','每次模型调用耗时（秒）')); ax.set_ylabel(T('Calls','调用次数')); ax.legend(frameon=False); ax.yaxis.grid(True,color='#eee'); ax.set_axisbelow(True)
f.tight_layout(); f.savefig(O+'tech_latency.png',dpi=200); plt.close(f)
print('ok')
