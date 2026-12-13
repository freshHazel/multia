import sys
S0='/tmp/claude-0/s/918753236982/scratchpad/v3/'
lang=sys.argv[1]
src=open(S0+('tbuild3t2.py' if lang=='en' else 'tbuild3t2_zh.py'),encoding='utf-8').read()
L=src.split('\n')
def idx(key,prefix=('P(',)):
    h=[i for i,l in enumerate(L) if l is not None and l.startswith(prefix) and key in l]
    assert len(h)==1,(key,len(h)); return h[0]
def S(old,new):
    global L
    t='\n'.join(L); assert t.count(old)==1,(old[:50],t.count(old)); L=t.replace(old,new).split('\n')
def after_block(key,text):
    i=idx(key,('B([',)); j=i
    while not L[j].rstrip().endswith('])'): j+=1
    L.insert(j+1,text)
def replace_line(key,lines):
    i=idx(key); L[i:i+1]=lines
def append_to(key,add):
    i=idx(key); assert L[i].endswith("')"); L[i]=L[i][:-2]+add+"')"
if lang=='en':
    i=idx("ABS=[",('ABS=[',)); j=i
    while not L[j].rstrip().endswith(']'): j+=1
    L[i:j+1]=["ABS=['An enrolment record shows only the course a student submitted, not how the decision was reached. This dissertation designs, implements and evaluates an LLM-based multi-agent simulation that records this process for synthetic undergraduates choosing among four electives. Seventy-four questionnaire responses, mostly from XJTLU students, set the profiles of a Year 2 and a Year 3 cohort of 30 students, with 18 and 21 GPA-first students. Each student, played by Qwen3-14B-AWQ, remembers only what it has read, appraises claims against cited evidence, recalls its own assessments, can review its reasoning privately and cites its sources when it submits. A discrete-event scheduler controls information exposure, model outputs are schema-constrained and validated, and every run can be replayed from its call log. Paired comparisons contrast natural communication with independent decision-making, Year 2 with Year 3, and no reply with past-student excerpts and with excerpts plus personalised senior advice.',",
     " 'Across seven full runs (3,875 model calls, 8.3 million tokens), every response was structurally valid, every appraised claim passed the evidence checks, every run replayed exactly, and a 30-agent run took about two hours on one GPU. Peer communication changed the process far more than the outcome: with and without peers, 29 of 30 students per cohort submitted the same course. Memory and reflection consolidated rather than overturned preferences, and Year 3 students deliberated longer. Past-student excerpts alone produced no new switch, whereas the same excerpts with personalised advice changed the course of eight (Year 2) and ten (Year 3) of twelve recipients, mostly GPA-first students leaving the highest-mark course. Advice worked by reinterpreting shared facts, which points to the course information and guidance students need before they choose.']"]
    S("replace_para(ps[6],'[[Supervisor’s name]]')","replace_para(ps[6],'Bo Zhao')")
    S("thank my supervisor, [[supervisor’s name]], for","thank my supervisor, Bo Zhao, for")
    after_block("**Natural-language interaction.**","P('The problem addressed is therefore twofold: to build an LLM-based multi-agent simulation in which agents interact in natural language under controlled exposure, keep individual memories and make traceable, reproducible decisions; and to use it to establish how peer communication, senior-student advice and year of study shape the way students reach an elective choice.')")
    append_to("Each cohort runs in a natural condition"," This design suits the question because it combines what neither source offers alone: the questionnaire grounds the cohorts in real students’ priorities, while the paired simulation observes the same students under controlled information conditions and records the decision process that field data cannot capture (Section 3.2.4).")
else:
    i=idx("ABS=[",('ABS=[',)); j=i
    while not L[j].rstrip().endswith(']'): j+=1
    L[i:j+1]=["ABS=['选课记录只显示学生提交了哪门课，却不显示这一决定是如何做出的。本研究设计、实现并评估了一个基于 LLM 的多智能体模拟，为从四门选修课中做选择的合成本科生记录这一过程。74 份问卷答卷（大多来自 XJTLU 学生）设定了大二和大三两个各 30 人群体的画像，其中 GPA 优先学生分别为 18 人和 21 人。每名学生由 Qwen3-14B-AWQ 扮演，只记住自己读过的内容，依据所引证据评价主张，回顾自己以往的评价，可以私下复盘，并在提交时引用所依据的来源。离散事件调度器控制信息接触，模型输出受模式约束并经过校验，每次运行都能依据调用日志回放。配对比较包括：自然交流与独立决策、大二与大三，以及无回复、往届学生经验摘录、摘录加学长个性化建议。',",
     " '在七组完整运行（3,875 次模型调用、830 万 token）中，每个回答都结构有效，每条被评价的主张都通过了证据检查，每组运行都能精确回放，30 个智能体的一组运行在一张 GPU 上约需两小时。同伴交流对过程的改变远大于对结果的改变：有无同伴，每个群体 30 人中都有 29 人提交了相同的课程。记忆与反思巩固而不是推翻了偏好，大三学生考虑得更久。只给往届经验摘录时没有产生新增改选，而同样的摘录加上个性化建议后，12 名获答复者中分别有 8 名（大二）和 10 名（大三）改变了课程，主要是 GPA 优先学生离开预估分最高的课程。建议通过重新解读共同的事实起作用，这指出了学生在选课前需要的课程信息和指导。']"]
    S("6:'[[导师姓名]]'","6:'Bo Zhao'")
    S("感谢我的导师[[导师姓名]]在","感谢我的导师 Bo Zhao 在")
    after_block("**自然语言交互。**","P('因此，本研究要解决的问题有两方面：构建一个基于 LLM 的多智能体模拟，使智能体在受控信息接触下用自然语言交互、保有个体记忆并做出可追溯、可复现的决定；并用它弄清同伴交流、学长建议和年级如何影响学生做出选修课选择的过程。')")
    append_to("每个年级组先运行自然组","这一设计适合本研究问题，因为它结合了单一数据来源都无法提供的东西：问卷使群体以真实学生的优先考虑为依据，配对模拟则在受控信息条件下观察同一批学生，并记录现实数据无法捕捉的决策过程（第 3.2.4 节）。")
def section(h_start,h_next,paras):
    i=[k for k,l in enumerate(L) if l.startswith("H2('"+h_start)][0]; j=[k for k,l in enumerate(L) if l.startswith("H2('"+h_next)][0]
    L[i+1:j]=["P('"+x+"')" for x in paras]
if lang=='en':
    section('3.3','3.4',[
     "**Human participants.** Only the questionnaire involved human participants, and it was conducted under XJTLU’s research ethics procedures. Respondents were students aged 18 or over with experience of course selection, recruited voluntarily through personal contacts and student groups. An information sheet preceded the questionnaire, consent was given electronically, participants could stop at any time before submitting, and no payment was offered. No identifying information was collected; responses were stored on a password-protected computer within mainland China and are reported only in aggregate.",
     "**Use of AI and synthetic agents.** Only aggregated findings informed the simulation; no individual response was entered into the language model, which is open-source (Apache 2.0) and ran locally on university GPUs. Simulated students, courses, experiences and replies are synthetic, and no synthetic student corresponds to a real respondent.",
     "**Risks and mitigation.** LLM agents may reproduce stereotypes or produce unsupported statements {{santurkar}}. Outputs are schema-constrained, appraisals must cite sentences the student has read, updates are evidence-gated, and every input and output is stored for audit; results are reported as properties of the simulated population with explicit denominators (Section 6.4)."])
else:
    section('3.3','3.4',[
     "**人类参与者。** 只有问卷涉及人类参与者，并按 XJTLU 的研究伦理程序开展。受访者是年满 18 岁、有选课经历的学生，通过个人联系和学生群自愿参与。问卷前附有参与者信息说明，参与者以电子方式表示同意，提交前可随时退出，没有报酬。研究不收集任何可识别身份的信息；答卷保存在中国大陆境内一台设有密码的电脑上，只以汇总形式报告。",
     "**人工智能与合成智能体。** 只有汇总后的发现用于设定模拟，没有任何个人答卷被输入语言模型；该模型为开源模型（Apache 2.0），在学校 GPU 上本地运行。模拟中的学生、课程、经历和答复都是合成的，没有任何合成学生对应真实受访者。",
     "**风险与应对。** LLM 智能体可能再现刻板印象或生成缺乏依据的陈述 {{santurkar}}。输出受模式约束，评价必须引用学生读过的原句，判断更新经证据门控，每个输入和输出都保存以供审核；结果作为模拟人群的属性报告，并给出明确的分母（第 6.4 节）。"])

if lang=='en':
    S("cited sentences (Figure '+str(nf())+').')","cited sentences (Figures '+str(nf())+' and '+str(nf()+1)+').')")
    S("FIGR('placeholder_1.png','Trace viewer: student profile and event timeline. [[Screenshot to be inserted.]]')",
      "FIGR('viewer_profile.jpg','Trace viewer: profile view of a synthetic student (S04, Year 2), with goal, interests, observer-only course ranking and private opening.',15)\nFIGR('viewer_flow.jpg','Trace viewer: information-flow view with conversation threads, replies and read receipts.',15)")
    S(" description had left open (Figure '+str(nf())+').')"," description had left open.')")
    S("FIGR('placeholder_3.png','Decision-evolution view of S11 (Year 3). [[Screenshot to be inserted.]]')\n","")
else:
    S("所引原句（图 '+str(nf())+'）。')","所引原句（图 '+str(nf())+' 和图 '+str(nf()+1)+'）。')")
    S("FIGR('placeholder_1.png','轨迹查看页面：学生画像与事件时间线。[[此处插入截图。]]')",
      "FIGR('viewer_profile.jpg','轨迹查看页面：一名合成学生（大二 S04）的画像视图，包括目标、兴趣、仅供观察者查看的课程排序和私人开场。',15)\nFIGR('viewer_flow.jpg','轨迹查看页面：信息流视图，显示会话、回复和阅读回执。',15)")
    S("没有解决的取舍（图 '+str(nf())+'）。')","没有解决的取舍。')")
    S("FIGR('placeholder_3.png','大三 S11 的决策演变视图。[[此处插入截图。]]')\n","")

if lang=='en':
    S("rank three electives before and after reading six peer comments (70 valid pairs).')",
      "rank three electives before and after reading six peer comments (70 valid pairs); Figure '+str(nf())+' shows this task as presented to respondents.')\nFIGR('survey_screen_q13.png','Questionnaire items Q13–Q15: ranking task before and after reading six student comments.',9.5)")
else:
    S("排序（70 组有效配对）。')",
      "排序（70 组有效配对）；图 '+str(nf())+' 展示了受访者看到的这一任务。')\nFIGR('survey_screen_q13.png','问卷第 13–15 题：阅读六条同学评论前后的排序任务。',9.5)")
open(S0+('tbuild3t3.py' if lang=='en' else 'tbuild3t3_zh.py'),'w',encoding='utf-8').write('\n'.join(L)); print('ok',lang)
