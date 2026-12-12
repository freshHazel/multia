import re
W='/tmp/claude-0/s/918753236982/scratchpad/work/'
src=open(W+'tbuild_zh.py',encoding='utf-8').read()
def cut(a,b):
    i=src.index(a); j=src.index(b,i); return src[i:j]
front=src[:src.index("# ================= 第1章")]
i=front.index("ABS=["); j=front.index("idx=[k for k,p in enumerate(d.paragraphs) if p.text=='摘要'][0]")
front=front[:i]+'''ABS=['大语言模型使构建这样一种多智能体模拟成为可能：智能体阅读、记住并依据自然语言信息行动。但这类模拟必须控制每个智能体看到什么、维护个体记忆、使决定可追溯，并保持可复现。本研究设计、实现并评估了一个满足这些需求的基于 LLM 的多智能体框架，并将其应用于大学选课。离散事件调度器控制时间和信息接触；每个智能体都有画像、结构化的阅读记忆、评价记忆和工作记忆、两种反思机制以及决策规则；在本地通过 vLLM 和 JSON 引导解码部署的 Qwen3-14B-AWQ 负责依赖语言的判断；校验层、证据门控和可回放的调用日志使每个决定都可审核。两个各 30 个智能体的群体依据 74 份问卷答卷设定参数。',
 '在七组完整运行中（3,875 次模型调用、830 万 token），每个回答都结构有效，语义校验每组最多拒绝 2.2 % 的回答，每条被评价的主张都通过了证据检查，每组运行都能精确回放；30 个智能体的一组运行在一张 RTX 3090 上约需两小时。消融表明，同伴交流是工作量信息的唯一来源，安排的反思主要影响决定的时机。在应用中，同伴改变的是决策过程而不是结果；个性化的学长建议改变了 12 名获答复者中 6 名和 8 名的选择，而同样的事实单独没有改变任何人。本研究贡献了一个可控、可追溯、可复现的基于 LLM 的社会模拟架构。']
'''+front[j:]
parts=[front,"exec(open('/tmp/claude-0/s/918753236982/scratchpad/tech/new_zh.py',encoding='utf-8').read())\nexec(CH1)\nexec(CH2_HEAD)\n"]
old21=cut("H3('2.1.1 学生如何选择课程')","H3('2.1.5 基于智能体"); old21=re.sub(r"H3\('2\.1\.\d [^']*'\)\n","",old21); parts.append(old21)
parts.append("exec(CH2_GAP)\nexec(CH3)\nexec(CH3_B)\n")
parts.append(cut("H3('3.2.2 合成学生群体')","H3('3.2.3 智能体模型与环境')").replace("H3('3.2.2 合成学生群体')","P('**合成学生群体。**')"))
parts.append("exec(CH3_C)\n")
parts.append(cut("T('结果指标与过程指标'","H3('3.2.5 分析方法')"))
parts.append(cut("H3('3.2.5 分析方法')","H2('3.3 伦理").replace("H3('3.2.5 分析方法')","P('**统计分析。**')"))
parts.append(cut("H2('3.3 伦理","# ================= 第4章"))
parts.append("exec(CH4_NEW_START)\n")
parts.append(cut("H3('4.2.3 智能体架构：画像、记忆、反思、交流与决策')","H3('4.2.4 信息、评价与证据')").replace("H3('4.2.3 智能体架构","H3('4.2.2 智能体架构"))
parts.append("exec(CH4_DS)\nexec(CH4_ALG)\n")
parts.append(cut("H3('4.2.2 课程、选课窗口与网络')","H3('4.2.3 智能体架构").replace("H3('4.2.2 课程、选课窗口与网络')","H3('4.2.5 环境：课程、选课窗口与网络')"))
parts.append(cut("H3('4.2.4 信息、评价与证据')","H3('4.2.5 实验条件')").replace("H3('4.2.4 信息、评价与证据')","H3('4.2.6 信息生命周期、评价与证据')"))
parts.append(cut("H3('4.2.5 实验条件')","H2('4.3 系统实现')").replace("H3('4.2.5 实验条件')","H3('4.2.7 实验条件')"))
parts.append(cut("H2('4.3 系统实现')","H2('4.4 项目管理")+"exec(CH4_IMPL_ADD)\n")
parts.append(cut("H2('4.4 项目管理","# ================= 第5章"))
parts.append("exec(CH5_START)\nexec(CH5_ISO)\n")
parts.append(cut("H3('5.2.6 决策时的记忆与反思')","H3('5.2.7 大二与大三的比较')").replace("H3('5.2.6 决策时的记忆与反思')",""))
parts.append("exec(CH5_PERF)\nexec(CH5_ABL_INTRO)\n")
comp=cut("H3('5.2.10 组件分析')","H2('5.3 分析')").replace("H3('5.2.10 组件分析')","")
comp=comp.replace("P(f'表 {nt()} 报告了组件分析的结果。","P(f'三项消融作为各机制的对比基准：独立组去掉同伴交流（第 5.2.13 节详细报告），A1 去掉安排的复盘，A2 去掉回顾。表 {nt()} 报告了反思和回顾的消融结果。")
parts.append(comp)
app=cut("H3('5.2.1 开场偏好')","H3('5.2.6 决策时")+cut("H3('5.2.7 大二与大三的比较')","H3('5.2.10 组件分析')")
ren={'1':'7','2':'8','3':'9','4':'10','5':'11','7':'12','8':'13','9':'14'}
app=re.sub(r"H3\('5\.2\.(\d)\b",lambda mm:"H3('5.2.@"+ren[mm.group(1)],app).replace("5.2.@","5.2.")
parts.append(app)
ana=cut("H2('5.3 分析')","# ================= 第6章")
ana=re.sub(r"H3\('5\.3\.(\d)",lambda mm:"H3('5.3.@"+str(int(mm.group(1))+1),ana).replace("5.3.@","5.3.")
ana=ana.replace("H2('5.3 分析')\n","H2('5.3 分析')\nexec(CH5_TECH_ANALYSIS)\n",1)
ana=ana.replace("H2('5.4 评估的局限')\nP('","H2('5.4 评估的局限')\nP('技术评估只涵盖一个模型、确定性解码和每种条件一个种子，因此它确立的是这一配置下的有效性、隔离和可复现性，而不是对采样或模型变化的稳健性。计算成本是在一种 GPU、两个工作线程下测得的。")
parts.append(ana)
ch6=cut("# ================= 第6章","# ================= 第7章")
i=ch6.index("P('**信息细化判断"); j=ch6.index("H2('6.2 贡献与意义')")
parts.append("exec(CH6_TECH)\n"+ch6[i:j]+"exec(CH6_CONTRIB)\n"+ch6[ch6.index("P('在实质上"):])
parts.append("exec(CH7)\n")
refs=cut("# ================= 参考文献","FH('附录')").replace("FH('参考文献')","REF.update(NEWREF)\nFH('参考文献')")
parts.append(refs)
appx=src[src.index("FH('附录')"):]
appx=appx.replace("d.add_paragraph('附录 B  受模式约束的提交示例',style='Sub Heading')","d.add_paragraph('附录 B  问卷图表',style='Sub Heading')\nFIGR('survey_factors.png','问卷：最重要的因素（Q5）与信息渠道（Q7）。')\nFIGR('survey_trust_gpa.png','问卷：信任的来源（Q8）与分年级 GPA 取舍（Q6）。')\nFIGR('survey_q11.png','Q11 最容易促使重新考虑的情况与排序任务理由。')\nd.add_paragraph('附录 C  受模式约束的提交示例',style='Sub Heading')")
appx=appx.replace("d.add_paragraph('附录 C  运行配置',style='Sub Heading')","d.add_paragraph('附录 D  运行配置',style='Sub Heading')")
parts.append(appx)
out=''.join(parts)
for a,b in (("第 5.2.6 节","第 5.2.3 节"),("第 5.3.6 节","第 5.3.7 节"),("（第 5.3.3 节）","（第 5.3.4 节）")):
    out=out.replace(a,b)
out=out.replace("/home/user/multia/thesis/PSP409_MSc_Thesis_Course_Choice_MAS_中文版.docx","/home/user/multia/thesis/PSP409_MSc_Thesis_Course_Choice_MAS_v2_technical_中文版.docx")
open(W+'tbuild2_zh.py','w',encoding='utf-8').write(out); print('ok')
