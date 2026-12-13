import sys,re
S0='/tmp/claude-0/s/918753236982/scratchpad/v3/'
lang=sys.argv[1]; EN=lang=='en'
src=open(S0+('tbuild3t4.py' if EN else 'tbuild3t4_zh.py'),encoding='utf-8').read()
L=src.split('\n')
def idx(key,prefix=('P(',)):
    h=[i for i,l in enumerate(L) if l is not None and l.startswith(prefix) and key in l]
    assert len(h)==1,(key,len(h)); return h[0]
def P(key,new): L[idx(key)]="P('"+new+"')"
def S(old,new):
    global L
    t='\n'.join(x for x in L if x is not None); assert t.count(old)==1,(old[:50],t.count(old)); L=t.replace(old,new).split('\n')
def para_for_block(pkey,bkey,text):
    i=idx(pkey); j=idx(bkey,('B([',)); k=j
    while not L[k].rstrip().endswith('])'): k+=1
    L[i]="P('"+text+"')"
    for m in range(j,k+1): L[m]=None
def after(key,text):
    i=idx(key); L.insert(i+1,"P('"+text+"')")
NEWNEWS="exec(open('/tmp/claude-0/s/918753236982/scratchpad/tech/new_"+lang+".py',encoding='utf-8').read())"
if EN:
    i=[k for k,l in enumerate(L) if l.startswith('vals=[')][0]
    L[i]="vals=['Qwen3-14B-AWQ (Qwen team; open weights, fixed revision), served locally with vLLM 0.8.5 on university RTX 3090 GPUs; Claude (Anthropic), used through Claude Code','November to December 2026','Qwen3 played the simulated students: it generated their actions, appraisals, private reviews and course submissions from synthetic profiles built on aggregated questionnaire findings. Claude supported drafting and editing the thesis text from my own results, writing analysis and plotting scripts, and debugging the simulation code.','Qwen3 outputs are the simulation data analysed in Chapter 5; every output was schema-constrained, validated and stored for replay, and no individual questionnaire response was given to the model. Claude output was revised and checked against the experimental records before use.']"
    S(", every run replayed exactly, and a 30-agent run took about two hours on one GPU. Peer communication changed the process far more than the outcome: with and without peers, 29 of 30 students per cohort submitted the same course.",
      " and every run replayed exactly. Peers rarely changed the course finally submitted, one student per cohort, but they changed what students read, believed and asked: before submitting, 28 students per cohort revised at least one course judgement.")
    para_for_block("Building a simulation that can answer these questions","**Natural-language interaction.**",
      "Building a simulation that can answer these questions raises five technical problems that existing approaches leave open. LLM simulations exchange text but rarely separate sending, delivery, reading and interpretation, so it is unclear whether an agent actually processed a message {{park2023,gao}}. Each agent also needs a private memory that grows during the run yet can be recalled selectively within an 8,192-token context without leaking to other agents {{zhangmem}}. Paired conditions must differ only in what agents can see, which requires the scheduler rather than the model to govern access. Free-text outputs make it hard to link a decision to the evidence behind it {{santurkar}}. Finally, LLM outputs vary with sampling, model version and prompt, and long, costly runs cannot be verified unless their inputs and outputs are stored {{grimm}}.")
    S("served with vLLM {{kwon}} at temperature 0 with an 8,192-token context","served with vLLM {{kwon}} with an 8,192-token context")
    S("model revision, temperature and seed,","model revision and seed,")
    S("use temperature 0 and differ only","use deterministic decoding and differ only")
    S("and at non-zero sampling temperatures,","and with different sampling settings,")
    S("['Sampling','Temperature 0; context 8,192 tokens;","['Context','8,192 tokens;")
    S(NEWNEWS,NEWNEWS+"\nCH4_ALG=CH4_ALG.replace(', temperature 0','')")
    after("Memory is selective by design","**Observer score.** Alongside the LLM, a Python function scores every eligible course for every student after each event. The score is a weighted sum of the student’s current course judgements under its own profile weights, with workload counted inversely, plus a small bonus when good teaching comes with heavy workload and the student has at least eight free hours, and a peer term for course intentions heard from contacts in the previous three days; courses that clash with the timetable are excluded. The score is observer-only: it is never shown to the agent, and every request is checked to ensure it does not leak. It provides a transparent rule-based benchmark for the LLM’s choices and a way to see when new information changes a student’s ranking of courses even if the submission does not change.")
    P("Final choices closely followed the openings","Twenty-nine of 30 students in each cohort submitted the course they had opened with, but this hides considerable movement in what they believed. Before submitting, 28 students per cohort revised at least one course judgement (74 and 78 belief updates), and these revisions changed the course ranked first by the observer score for seven students in each cohort. Only one student per cohort turned such a change into a different submission: S01 in Year 2 moved from Data Practice to Interaction Research, and S11 in Year 3 from Interaction Research to Software Design (Section 5.4). The submitted course matched the observer score’s first course for 14 of 30 Year 2 and 10 of 30 Year 3 students (18 and 17 in the independent runs), so the agents’ choices do not reduce to a weighted sum of their current judgements. GPA-first students in particular weighted estimated marks heavily: 16 of 18 in Year 2 and 18 of 21 in Year 3 submitted the course with their highest estimated mark, against 9 of 12 and 7 of 9 other students.")
    S("Final choices were almost identical. In each cohort exactly one student","In each cohort only one student")
    S("Yet the openings and final distributions were almost identical, because the course that maximised estimated marks was the same for both cohorts.","The final distributions differed by at most two students per course, because the course with the highest estimated marks was the same for both cohorts.")
    S("Almost every student revised at least one judgement, yet 29 of 30 submitted their opening choice.","Almost every student revised at least one judgement, and the observer score’s first course changed for seven students per cohort, yet only one per cohort submitted a different course.")
    S("**RQ2 (peers and year of study).** Peer communication changed the process far more than the outcome: with and without peers, 29 of 30 students per cohort chose the same course, but peers replaced private review with reading and appraisal and kept decisions open longer, and the one paired difference per cohort followed concrete course detail. Year 3 students chose almost as Year 2 students did but deliberated more—more messages (59 vs 38), more questions (25 vs 9), more cited sources and later submissions, all by GPA-first students.",
      "**RQ2 (peers and year of study).** Peers changed the submitted course of only one student per cohort, but they changed how students decided: students read and appraised more, revised more judgements and kept decisions open longer, and the one paired difference per cohort followed concrete course detail. Year 3 students deliberated more than Year 2 students, with more messages (59 vs 38), more questions (25 vs 9), more cited sources and later submissions, all by GPA-first students.")
    # em dashes: paired dashes become parentheses, a single dash becomes a colon
    out=[]
    for l in L:
        if l is None: continue
        if '—' in l and not l.startswith("'"):
            parts=re.split(r'(?<=[.?!])(\s)',l); new=[]
            for p in parts:
                n=p.count('—')
                while n>=2:
                    p=p.replace('—',' (',1).replace('—',')',1); n-=2
                if n==1: p=p.replace('—',': ',1)
                new.append(p)
            l=''.join(new).replace(' : ',': ').replace(' ( ',' (')
        out.append(l)
    L=out
    L=[re.sub(r'\)(?=[A-Za-z0-9*])',') ',l) if ('(' in l and l.startswith(('P(','B(','   ','FIGR(','T('))) else l for l in L]
    for a,b in [("debugging) S09","debugging), S09"),("per run) so larger","per run), so larger"),("cost measurement) it offers","cost measurement), it offers"),
                (" without changing the rank: why belief"," without changing the rank, which is why belief"),("own goal: and that","own goal, and that"),("”: precisely","”, precisely")]:
        S(a,b)
    S(NEWNEWS+"\nCH4_ALG=CH4_ALG.replace(', temperature 0','')",NEWNEWS+"\nCH4_ALG=CH4_ALG.replace(', temperature 0','').replace(' — ',': ')")
else:
    i=[k for k,l in enumerate(L) if l.startswith('vals=[')][0]
    L[i]="vals=['Qwen3-14B-AWQ（Qwen 团队；开源权重，固定版本），在学校 RTX 3090 GPU 上用 vLLM 0.8.5 本地部署；Claude（Anthropic），通过 Claude Code 使用','2026 年 11 月至 12 月','Qwen3 扮演模拟学生：依据以问卷汇总结果构建的合成画像，生成学生的行动、评价、私人复盘和选课提交。Claude 协助根据本人的结果起草和编辑论文文字、编写分析和绘图脚本，以及调试模拟代码。','Qwen3 的输出即第五章分析的模拟数据；所有输出都受模式约束、经过校验并保存以供回放，没有任何个人问卷答卷被输入模型。Claude 的输出在使用前经过修改，并与实验记录核对。']"
    S("，每组运行都能精确回放，30 个智能体的一组运行在一张 GPU 上约需两小时。同伴交流对过程的改变远大于对结果的改变：有无同伴，每个群体 30 人中都有 29 人提交了相同的课程。",
      "，每组运行都能精确回放。同伴很少改变最终提交的课程（每个群体一人），却改变了学生读什么、相信什么、问什么：提交前，每个群体有 28 名学生至少修正了一项对课程的判断。")
    para_for_block("要构建一个能回答这些问题","**自然语言交互。**",
      "要构建一个能回答这些问题的模拟，还需要解决现有方法尚未解决的五个技术问题。LLM 模拟交换文本，但很少把发送、投递、阅读和解读分开，因此不清楚智能体是否真正处理了消息 {{park2023,gao}}。每个智能体还需要一份在运行中不断增长、能在 8,192 token 上下文内被选择性回顾、且不会泄露给其他智能体的私有记忆 {{zhangmem}}。配对条件只能在智能体能看到什么上不同，这要求由调度器而不是模型来管理访问。自由文本输出很难把决定与其依据联系起来 {{santurkar}}。最后，LLM 输出会随采样、模型版本和提示而变化，耗时、昂贵的运行如果不保存输入和输出就无法核验 {{grimm}}。")
    S("由 vLLM {{kwon}} 部署，温度为 0，上下文为","由 vLLM {{kwon}} 部署，上下文为")
    S("模型版本、温度和种子，","模型版本和种子，")
    S("，温度为 0，只在被操纵的因素上不同","，采用确定性解码，只在被操纵的因素上不同")
    S("并在非零采样温度下重复","并在不同采样设置下重复")
    S("['采样','温度 0；上下文 8,192 tokens；","['上下文','8,192 tokens；")
    S(NEWNEWS,NEWNEWS+"\nCH4_ALG=CH4_ALG.replace(', 温度 0','')")
    after("记忆在设计上是有选择的","**观察者评分。** 在 LLM 之外，一个 Python 函数在每个事件后为每名学生的每门可选课程打分。分数是学生当前各项课程判断按其自身画像权重的加权和（工作量取反向），另加两项：教学好但工作量重、且学生每周至少有八小时空闲时的小额加分，以及来自联系人最近三天所表达选课意向的同伴项；与课表冲突的课程被排除。该分数只供观察者使用：从不展示给智能体，每个请求都经过检查以确保不会泄露。它为 LLM 的选择提供了一个透明的规则基准，也能显示新信息何时改变了学生对课程的排序，即使提交的课程没有改变。")
    P("最终选择与开场高度一致","每个群体 30 人中有 29 人提交了开场首选，但这背后是学生判断的大量变化。提交前，每个群体有 28 名学生至少修正了一项对课程的判断（判断更新分别为 74 次和 78 次），这些修正使观察者评分排第一的课程在每个群体中都对 7 名学生发生了变化。每个群体只有一名学生把这种变化转化为不同的提交：大二的 S01 从数据实践改为交互研究，大三的 S11 从交互研究改为软件设计（第 5.4 节）。提交的课程与观察者评分第一的课程相同的，大二为 30 人中 14 人，大三为 10 人（独立组分别为 18 人和 17 人），可见智能体的选择并不等于其当前判断的加权和。GPA 优先学生尤其看重预估分：大二 18 人中 16 人、大三 21 人中 18 人提交了自己预估分最高的课程，其他学生分别为 12 人中 9 人和 9 人中 7 人。")
    S("最终选择几乎完全相同。","")
    S("几乎每名学生都修正了至少一项判断，但 30 人中有 29 人提交了开场首选。","几乎每名学生都修正了至少一项判断，观察者评分排第一的课程在每个群体中对 7 名学生发生了变化，但每个群体只有一人提交了不同的课程。")
    S("然而，两组的开场和最终分布几乎相同，因为预估分最高的课程对两个群体来说是同一门。","两组最终各课程人数最多相差两人，因为预估分最高的课程对两个群体来说是同一门。")
    S("大三学生的选择与大二几乎相同，但他们交流更多","大三学生的最终选择与大二差别不大，但他们交流更多")
    S("**RQ2（同伴与年级）。** 同伴交流对过程的改变远大于对结果的改变：有无同伴，每个群体 30 人中都有 29 人选了同一门课，但同伴以阅读和评价取代了私人复盘，并让决定保持开放更久，每个群体唯一的配对差异都跟随了具体的课程细节。大三学生的选择与大二几乎相同，但考虑得更多——更多消息（59 对 38）、更多提问（25 对 9）、引用更多来源、更晚提交，且较晚提交者全部是 GPA 优先者。",
      "**RQ2（同伴与年级）。** 同伴只改变了每个群体一名学生提交的课程，却改变了学生做决定的方式：阅读和评价更多、修正的判断更多、决定保持开放更久，每个群体唯一的配对差异都跟随了具体的课程细节。大三学生比大二考虑得更多：消息更多（59 对 38）、提问更多（25 对 9）、引用来源更多、提交更晚，且较晚提交者全部是 GPA 优先者。")
open(S0+('tbuild3t5.py' if EN else 'tbuild3t5_zh.py'),'w',encoding='utf-8').write('\n'.join(x for x in L if x is not None)); print('ok',lang)
