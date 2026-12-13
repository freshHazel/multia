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
    replace_line("**Human participants.**",[
     "P('**Ethical review.** The questionnaire was submitted through XJTLU’s research ethics application for research involving human participants (project “Multi-agent simulation of student module selection”, supervised by Bo Zhao) [[approval reference number and date]]. The risk-assessment checklist identified no vulnerable participants, deception, covert data collection, sensitive topics, intrusive procedures or risks to participants or the researcher, and no external permission was required. The study was designed with reference to national requirements, XJTLU’s Policy on Ethical Conduct in Research and UK guidance (UKRIO, UKRI, ESRC).')",
     "P('**Participants and consent.** University students aged 18 or over with experience of course selection, most of them at XJTLU, were invited by voluntary convenience sampling through personal contacts and student groups, using a link or QR code to a questionnaire on the Wenjuanxing platform; the analysis uses the 74 complete responses received. The participant information sheet appeared on the first page; participants confirmed electronically that they were 18 or over, had understood the information and agreed to take part, and could stop at any time before submitting. Participation took about 5–8 minutes and was unpaid.')",
     "P('**Data protection.** No identifying information was collected. Responses were exported from Wenjuanxing (servers in mainland China) to a password-protected computer accessible only to the researcher and supervisor, are not transferred outside mainland China and will be deleted three years after the project ends. Because responses are anonymous, they cannot be withdrawn once submitted. Results are reported only in aggregate, and no synthetic student corresponds to a real respondent.')",
     "P('**Use of AI.** Only aggregated findings—response distributions and summary statistics—informed the simulation; no individual response was entered into the language model, which is open-source and runs locally on university computing resources. Participants did not interact with any AI system.')"])
else:
    i=idx("ABS=[",('ABS=[',)); j=i
    while not L[j].rstrip().endswith(']'): j+=1
    L[i:j+1]=["ABS=['选课记录只显示学生提交了哪门课，却不显示这一决定是如何做出的。本研究设计、实现并评估了一个基于 LLM 的多智能体模拟，为从四门选修课中做选择的合成本科生记录这一过程。74 份问卷答卷（大多来自 XJTLU 学生）设定了大二和大三两个各 30 人群体的画像，其中 GPA 优先学生分别为 18 人和 21 人。每名学生由 Qwen3-14B-AWQ 扮演，只记住自己读过的内容，依据所引证据评价主张，回顾自己以往的评价，可以私下复盘，并在提交时引用所依据的来源。离散事件调度器控制信息接触，模型输出受模式约束并经过校验，每次运行都能依据调用日志回放。配对比较包括：自然交流与独立决策、大二与大三，以及无回复、往届学生经验摘录、摘录加学长个性化建议。',",
     " '在七组完整运行（3,875 次模型调用、830 万 token）中，每个回答都结构有效，每条被评价的主张都通过了证据检查，每组运行都能精确回放，30 个智能体的一组运行在一张 GPU 上约需两小时。同伴交流对过程的改变远大于对结果的改变：有无同伴，每个群体 30 人中都有 29 人提交了相同的课程。记忆与反思巩固而不是推翻了偏好，大三学生考虑得更久。只给往届经验摘录时没有产生新增改选，而同样的摘录加上个性化建议后，12 名获答复者中分别有 8 名（大二）和 10 名（大三）改变了课程，主要是 GPA 优先学生离开预估分最高的课程。建议通过重新解读共同的事实起作用，这指出了学生在选课前需要的课程信息和指导。']"]
    S("6:'[[导师姓名]]'","6:'Bo Zhao'")
    S("感谢我的导师[[导师姓名]]在","感谢我的导师 Bo Zhao 在")
    after_block("**自然语言交互。**","P('因此，本研究要解决的问题有两方面：构建一个基于 LLM 的多智能体模拟，使智能体在受控信息接触下用自然语言交互、保有个体记忆并做出可追溯、可复现的决定；并用它弄清同伴交流、学长建议和年级如何影响学生做出选修课选择的过程。')")
    append_to("每个年级组先运行自然组","这一设计适合本研究问题，因为它结合了单一数据来源都无法提供的东西：问卷使群体以真实学生的优先考虑为依据，配对模拟则在受控信息条件下观察同一批学生，并记录现实数据无法捕捉的决策过程（第 3.2.4 节）。")
    replace_line("**人类参与者。**",[
     "P('**伦理审查。** 问卷已通过 XJTLU 涉及人类参与者研究的伦理申请提交审查（项目“Multi-agent simulation of student module selection”，指导教师 Bo Zhao）[[批准编号与日期]]。风险评估清单显示，本研究不涉及弱势参与者、欺骗、隐蔽收集数据、敏感话题、侵入性程序，也不会给参与者或研究者带来风险，且无需外部机构许可。研究设计参考了国家相关要求、XJTLU《研究伦理行为政策》以及英国的相关指南（UKRIO、UKRI、ESRC）。')",
     "P('**参与者与知情同意。** 研究以自愿方便抽样，通过个人联系和学生群邀请年满 18 岁、有选课经历的大学生（大多为 XJTLU 学生），经链接或二维码填写问卷星问卷；分析使用收到的 74 份完整答卷。参与者信息说明位于问卷首页；参与者以电子方式确认年满 18 岁、已理解说明并自愿参加，提交前可随时退出。填写约需 5–8 分钟，无报酬。')",
     "P('**数据保护。** 不收集任何可识别身份的信息。答卷从问卷星（服务器位于中国大陆）导出到一台设有密码、仅研究者和导师可访问的电脑上，不传输到中国大陆以外，并将在项目结束三年后删除。由于答卷是匿名的，提交后无法撤回。结果只以汇总形式报告，没有任何合成学生对应真实受访者。')",
     "P('**人工智能的使用。** 只有汇总后的发现——回答分布和汇总统计——用于设定模拟；没有任何个人答卷被输入语言模型，该模型为开源模型，在学校计算资源上本地运行。参与者不与任何人工智能系统交互。')"])
if lang=='en':
    S("d.add_paragraph('Appendix B  Example of a schema-constrained submission',style='Sub Heading')",
      "P(f'Figures {nf()} and {nf()+1} show two questionnaire items as presented to respondents: the trust rating (Q8) and the ranking task (Q13–Q15).')\nFIGR('survey_screen_q8.png','Questionnaire item Q8: trust in sources of module information.',13)\nFIGR('survey_screen_q13.png','Questionnaire items Q13–Q15: ranking task before and after reading six student comments.',13)\nd.add_paragraph('Appendix B  Example of a schema-constrained submission',style='Sub Heading')")
else:
    S("d.add_paragraph('附录 B  受模式约束的提交示例',style='Sub Heading')",
      "P(f'图 {nf()} 和图 {nf()+1} 展示了受访者看到的两道问卷题目：对信息来源的信任评分（Q8）和排序任务（Q13–Q15）。')\nFIGR('survey_screen_q8.png','问卷第 8 题：对课程信息来源的信任程度。',13)\nFIGR('survey_screen_q13.png','问卷第 13–15 题：阅读六条同学评论前后的排序任务。',13)\nd.add_paragraph('附录 B  受模式约束的提交示例',style='Sub Heading')")
open(S0+('tbuild3t3.py' if lang=='en' else 'tbuild3t3_zh.py'),'w',encoding='utf-8').write('\n'.join(L)); print('ok',lang)
