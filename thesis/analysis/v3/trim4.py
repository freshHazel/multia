import sys
S0='/tmp/claude-0/s/918753236982/scratchpad/v3/'
lang=sys.argv[1]; EN=lang=='en'
L=open(S0+('tbuild3t3.py' if EN else 'tbuild3t3_zh.py'),encoding='utf-8').read().split('\n')
def idx(key,prefix=('P(',)):
    h=[i for i,l in enumerate(L) if l is not None and l.startswith(prefix) and key in l]
    assert len(h)==1,(key,len(h)); return h[0]
def P(key,new,f=False): L[idx(key)]=("P(f'" if f else "P('")+new+"')"
def DELCALL(key):
    i=idx(key,('T(','FIGR(','B([')); L[i]=None; j=i+1
    while j<len(L) and L[j] is not None and L[j].startswith((' ','[')): L[j]=None; j+=1
def B(key,items):
    i=idx(key,('B([',)); j=i
    while not L[j].rstrip().endswith('])'): j+=1
    L[i:j+1]=["B(["+",\n   ".join(("f'" if '{' in x and 'M.values' in x else "'")+x+"'" for x in items)+"])"]
def S(old,new):
    global L
    t='\n'.join(x for x in L if x is not None); assert t.count(old)==1,(old[:50],t.count(old)); L=t.replace(old,new).split('\n')
if EN:
    S("('TQ','Technical Research Question'),","")
    P("The overarching research question is:","The overarching question is: **how can an LLM-based multi-agent simulation be built so that students’ course decisions can be observed under controlled information conditions, and what does it reveal about how peers, year of study and senior advice shape those decisions?** It is divided into three research questions:")
    B("**RQ1 (natural vs independent).**",[
     "**RQ1 (framework).** How can event scheduling, individual memory, reflection and LLM inference be combined so that information exposure is controlled and decisions are valid, traceable and reproducible at feasible cost, and what do the memory and reflection mechanisms contribute?",
     "**RQ2 (peers and year of study).** How do peer communication and year of study change how students seek information, when they commit and which course they choose?",
     "**RQ3 (senior advice).** How do past-student excerpts, with and without personalised advice from senior students, change the course a student submits?"])
    DELCALL("**TQ1 (architecture).** How can")
    P("Six objectives follow:","Four objectives follow: **(O1)** derive two cohorts from questionnaire data; **(O2)** design, implement and evaluate the framework against measurable requirements, with ablations and offline replay as baselines; **(O3)** run the paired experiments and analyse both outcomes and individual decision traces; and **(O4)** derive guidance on course information and advising for teaching staff and XJTLU.")
    P("Four factors are manipulated:","Four factors are manipulated: **communication** (natural vs independent) and **year of study** (18 vs 21 GPA-first students) for RQ2, **senior-reply content** (no reply, excerpts, excerpts with advice for twelve students) for RQ3, and **memory and reflection** (full model vs A1 without scheduled review and A2 without recall) as part of the framework evaluation for RQ1, together with offline replay.")
    P("Each research question is evaluated against an explicit, paired baseline","RQ1 is evaluated against the requirements of Section 4.1, with offline replay and the ablations (no peer communication, no scheduled review, no recall) as baselines. RQ2 compares natural with independent runs of the same cohort, and Year 3 with Year 2. RQ3 compares the three reply arms of the same twelve students. All runs use the same 30 students, model revision, temperature and seed, and process events count only before the student’s own submission.")
    DELCALL("T('Evaluation questions, baselines and measures'")
    S("valid on first attempt; see Table {nt()+1}","valid on first attempt")
    S("P(f'Table {nt()} reports validity and grounding per run. Guided","P('Guided")
    DELCALL("T('Validity and grounding by run'")
    S("These results answer TQ2: guided decoding","Guided decoding")
    S("validity unchanged (Table {TV}).","validity unchanged.")
    S("P(f'Table {nt()} and Figure {nf()} report the cost.","P(f'Figure {nf()} reports the cost.")
    DELCALL("T('Computational cost per run'")
    P("brings the year comparison together.","With nearly identical openings and the same courses and network, the cohorts differed in how they decided rather than in what they chose: 23 and 25 students submitted Software Design, and GPA-first students chose their highest-mark course in 16 of 18 and 18 of 21 cases. Year 3 students sent more messages (59 against 38), asked more questions (25 against 9), more often cited two or more sources (19 against 10) and more often submitted on Day 3 or later (seven, all GPA-first, against four), while 24 students in each cohort left an important question unresolved.")
    DELCALL("T('Year 2 and Year 3 cohorts compared")
    S("P(f'Table {nt()} reports the component analyses. A1 replaced","P(f'As part of RQ1, A1 replaced")
    DELCALL("T('Component analysis: full process compared")
    B("**RQ1.** Peer communication changed",[
     "**RQ1 (framework).** Separating scheduling, state, context construction, inference, validation and state update, with the LLM confined to language-dependent judgements, met every requirement: exposure was controlled by the scheduler, all 3,875 responses were structurally valid, every appraised claim passed the evidence checks, every run replayed exactly, and a 30-agent run took about two hours on one GPU. Memory and reflection consolidated rather than redirected choices: recall mostly brought back judgements on assessment format, private reviews reaffirmed the existing leaning, and removing either changed no final choice.",
     "**RQ2 (peers and year of study).** Peer communication changed the process far more than the outcome: with and without peers, 29 of 30 students per cohort chose the same course, but peers replaced private review with reading and appraisal and kept decisions open longer, and the one paired difference per cohort followed concrete course detail. Year 3 students chose almost as Year 2 students did but deliberated more—more messages (59 vs 38), more questions (25 vs 9), more cited sources and later submissions, all by GPA-first students.",
     "**RQ3 (senior advice).** Past-student excerpts alone changed the course of none (Year 2) and one (Year 3) of twelve recipients, whereas the same excerpts with personalised advice changed eight and ten, including six and eight new switches, mostly GPA-first students moving away from the highest-mark course."])
    DELCALL("**TQ1 (architecture).** Separating")
else:
    S("('TQ','技术研究问题（Technical Research Question）'),","")
    P("总体研究问题是：","总体问题是：**如何构建一个基于 LLM 的多智能体模拟，使学生的选课决定能在受控信息条件下被观察；它又揭示了同伴、年级和学长建议如何影响这些决定？** 该问题分为三个研究问题：")
    B("**RQ1（自然组 vs 独立组）。**",[
     "**RQ1（框架）。** 如何把事件调度、个体记忆、反思和 LLM 推理结合起来，使信息接触受控、决定有效、可追溯、可复现且成本可承受？记忆与反思机制又起了什么作用？",
     "**RQ2（同伴与年级）。** 同伴交流和年级如何改变学生搜寻信息的方式、做出决定的时间以及选择的课程？",
     "**RQ3（学长建议）。** 往届学生经验摘录在有无学长个性化建议的情况下，会如何改变学生提交的课程？"])
    DELCALL("**TQ1（架构）。** 多智能体架构如何")
    P("由此得出六个目标","由此得出四个目标：**（O1）**依据问卷数据生成两个群体；**（O2）**设计、实现框架，并以消融和离线回放为基准，对照可测量的需求进行评估；**（O3）**开展配对实验，同时分析结果和个体决策轨迹；**（O4）**为任课教师和 XJTLU 提出课程信息与选课指导建议。")
    P("实验操纵四个因素：","实验操纵四个因素：**交流条件**（自然组 vs 独立组）和**年级**（18 vs 21 名 GPA 优先学生）对应 RQ2，**学长答复内容**（对 12 名学生：无回复、摘录、摘录加建议）对应 RQ3，**记忆与反思**（完整模型 vs 去掉安排复盘的 A1、去掉回顾的 A2）连同离线回放作为 RQ1 框架评估的一部分。")
    P("每个研究问题都对照一个明确的配对基准","RQ1 对照第 4.1 节的需求进行评估，以离线回放和消融（无同伴交流、无安排复盘、无回顾）为基准。RQ2 比较同一群体的自然组与独立组，以及大三与大二。RQ3 比较同样 12 名学生在三种答复条件下的结果。所有运行使用相同的 30 名学生、模型版本、温度和种子，过程事件只计入学生本人提交之前的部分。")
    DELCALL("T('评估问题、基准与指标'")
    S("首次即有效；见表 {nt()+1}","首次即有效")
    S("P(f'表 {nt()} 逐组报告了有效性和依据性。引导解码","P('引导解码")
    DELCALL("T('各组运行的有效性与依据性'")
    S("这些结果回答了 TQ2：引导解码","引导解码")
    S("保持不变（表 {TV}）。","保持不变。")
    S("P(f'表 {nt()} 和图 {nf()} 报告了成本。","P(f'图 {nf()} 报告了成本。")
    DELCALL("T('每组运行的计算成本'")
    P("汇总了年级比较。","在开场几乎相同、课程和网络也相同的情况下，两个群体的差异在于如何做出决定，而不在于选择了什么：分别有 23 人和 25 人提交了软件设计，GPA 优先学生选择自己预估分最高课程的比例分别为 18 人中 16 人和 21 人中 18 人。大三学生发出更多消息（59 对 38）、提问更多（25 对 9）、更常引用两个或以上来源（19 对 10），也更常在第 3 天或之后提交（7 人且全部是 GPA 优先者，大二为 4 人）；两个群体都有 24 名学生在提交后仍有重要问题未解决。")
    DELCALL("T('大二组与大三组比较")
    S("P(f'表 {nt()} 报告了组件分析的结果。A1 在","P(f'作为 RQ1 的一部分，A1 在")
    DELCALL("T('组件分析：完整过程与")
    B("**RQ1。** 同伴交流对过程的改变",[
     "**RQ1（框架）。** 把调度、状态、上下文构建、推理、校验和状态更新分开，并让 LLM 只承担依赖语言的判断，满足了全部需求：信息接触由调度器控制，全部 3,875 个回答结构有效，每条被评价的主张都通过了证据检查，每组运行都能精确回放，30 个智能体的一组运行在一张 GPU 上约需两小时。记忆与反思巩固而不是改变了选择：回顾主要带回关于考核形式的判断，私人复盘确认了已有倾向，去掉其中任何一项都没有改变最终选择。",
     "**RQ2（同伴与年级）。** 同伴交流对过程的改变远大于对结果的改变：有无同伴，每个群体 30 人中都有 29 人选了同一门课，但同伴以阅读和评价取代了私人复盘，并让决定保持开放更久，每个群体唯一的配对差异都跟随了具体的课程细节。大三学生的选择与大二几乎相同，但考虑得更多——更多消息（59 对 38）、更多提问（25 对 9）、引用更多来源、更晚提交，且较晚提交者全部是 GPA 优先者。",
     "**RQ3（学长建议）。** 只给往届经验摘录时，12 名获答复者中分别只有 0 名（大二）和 1 名（大三）改变了课程；同样的摘录加上个性化建议后则有 8 名和 10 名改变，其中新增改选 6 名和 8 名，主要是 GPA 优先学生离开预估分最高的课程。"])
    DELCALL("**TQ1（架构）。** 把调度")
if EN:
    S("Table {nt()} summarises the findings used in the design.","Beyond the two items below, the findings set the profile distributions: difficulty (48), career relevance (46), interest (44) and expected grades (40) were the most chosen factors; most respondents consulted one to five peers (62 of 74) and shared mainly with close friends (48); and past students were among the most consulted (47) and trusted (60) sources.")
    DELCALL("T('Questionnaire findings used in the simulation design")
    S("holds four kinds of content (Table {nt()}).","holds four kinds of content: background memory (prior experience, private materials, contacts), read memory (only opened items, with source and time), assessment memory (course-by-dimension judgements with the quotes that justified them) and working memory (opening, current comparison, open questions, latest review).")
    DELCALL("T('Memory components of each agent'")
    S("Three data structures carry the simulation (Table {nt()}).","Three data structures carry the simulation.")
    DELCALL("T('Core data structures'")
else:
    S("表 {nt()} 汇总了用于设计的发现。","除下面两道题外，问卷结果还设定了画像分布：难度（48）、职业相关性（46）、兴趣（44）和预期成绩（40）是最常被选的因素；大多数受访者与一到五名同学交流（74 人中 62 人），主要与好友分享（48 人）；学长学姐是最常咨询（47 人）和最受信任（60 人）的来源之一。")
    DELCALL("T('用于模拟设计的问卷发现")
    S("包含四类内容（表 {nt()}）。","包含四类内容：背景记忆（以往经历、私人材料、联系人）、阅读记忆（只含打开过的条目及其来源和时间）、评价记忆（按课程和维度记录的判断及其依据原句）和工作记忆（开场、当前比较、未解决的问题、最近一次复盘）。")
    DELCALL("T('每个智能体的记忆组成'")
    S("三个数据结构承载了整个模拟（表 {nt()}）。","三个数据结构承载了整个模拟。")
    DELCALL("T('核心数据结构'")
def para_for_block(key,paras):
    i=idx(key,('B([',)); j=i
    while not L[j].rstrip().endswith('])'): j+=1
    L[i:j+1]=["P('"+x+"')" for x in paras]
if EN:
    para_for_block("**Replication across networks and seeds.**",[
     "Several extensions follow from the limits of this study. The most immediate is robustness: running the paired design on several independently generated networks and seeds, with other open-weights models and at non-zero sampling temperatures, would show how consistently the observed patterns recur and which findings depend on the particular model and decoding settings. On the technical side, comparing structured recall with relevance-based retrieval from a memory stream, batching appraisals and routing routine decisions to a smaller model would allow larger cohorts and longer time horizons.",
     "A second direction concerns validity and practical use. Configuring the courses with real XJTLU module specifications and selection calendars, and comparing simulated choices with anonymised enrolment patterns, would test the external validity of the cohorts. The same cohorts could then be used to compare alternative module descriptions—with and without weekly-hour estimates, rubrics or exemplar work—directly testing the guidance proposed in Section 6.2.1. Finally, extending the simulation into the first weeks of a course would link decision processes to later satisfaction and to the reconsideration triggers reported in the survey."])
else:
    para_for_block("**跨网络和种子的重复。**",[
     "本研究的局限指出了几个延伸方向。最直接的是稳健性：在多个独立生成的网络和种子上、用其他开源权重模型并在非零采样温度下重复配对设计，可以显示观察到的模式重复出现的一致程度，并确定哪些发现依赖于特定模型和解码设置。在技术上，比较结构化回顾与基于相关性的记忆流提取、批量处理评价并把常规决策交给更小的模型，可以支持更大的群体和更长的时间跨度。",
     "另一个方向涉及效度和实际应用。用 XJTLU 真实的课程大纲和选课日程配置课程，并把模拟选择与匿名选课模式比较，可以检验群体设定的外部效度。随后可以用同样的群体比较不同版本的课程介绍——有无每周学时估计、评分标准或范例作业——直接检验第 6.2.1 节提出的建议。最后，把模拟延伸到开课后的头几周，可以把决策过程与之后的满意度以及问卷中报告的重新考虑触发因素联系起来。"])
DROP_ACK="""for _p in list(d.paragraphs):
    if _p.style.name=='Front Heading' and _p.text.strip() in ('ACKNOWLEDGEMENTS','致谢'):
        _n=_p._p.getnext()
        _p._p.getparent().remove(_p._p)
        if _n is not None and _n.tag.endswith('}p'): _n.getparent().remove(_n)
"""
if EN:
    S("replace_para(ps[13],'[[Month Year]]')","replace_para(ps[13],'December 2026')")
    S("# ================= CHAPTER 1",DROP_ACK+"# ================= CHAPTER 1")
else:
    S("13:'[[年月]]'","13:'2026 年 12 月'")
    S("# ================= 第1章",DROP_ACK+"# ================= 第1章")
open(S0+('tbuild3t4.py' if EN else 'tbuild3t4_zh.py'),'w',encoding='utf-8').write('\n'.join(x for x in L if x is not None)); print('ok',lang)
