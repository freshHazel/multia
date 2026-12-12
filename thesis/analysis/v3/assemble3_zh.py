import re
S='/tmp/claude-0/s/918753236982/scratchpad/'
src=open(S+'work/tbuild_zh.py',encoding='utf-8').read()
newsrc=open(S+'tech/new_zh.py',encoding='utf-8').read()
def block(name):
    i=newsrc.index(name+"='''")+len(name)+4; j=newsrc.index("'''",i); return newsrc[i:j]
def sl(text,a,b=None):
    i=text.index(a); j=text.index(b,i) if b else len(text); return text[i:j]
def ins_after(s,marker,add):
    assert marker in s,marker[:60]; i=s.index(marker)+len(marker); return s[:i]+add+s[i:]
def ins_before(s,marker,add):
    assert marker in s,marker[:60]; i=s.index(marker); return s[:i]+add+s[i:]
def rep(s,a,b):
    assert a in s,a[:70]; return s.replace(a,b,1)
def line(text,start):
    i=text.index(start); j=text.index('\n',i); return text[i:j+1]
def para(text,start):  # P('<start>...') full paragraph as P('...')\n
    return "P('"+sl(text,start,"')\n")+"')\n"
CH1,CH2H,CH3,CH4S,CH4DS,CH5S,CH5ISO,CH5PERF,CH5TA,CH6T,CH6C=[block(n) for n in ('CH1','CH2_HEAD','CH3','CH4_NEW_START','CH4_DS','CH5_START','CH5_ISO','CH5_PERF','CH5_TECH_ANALYSIS','CH6_TECH','CH6_CONTRIB')]
def shift(t):
    t=re.sub(r"(?<=[ ('])5\.3\.(\d)\b",lambda m:"5.3.%d"%(int(m.group(1))+1),t)
    t=re.sub(r"(?<=[ ('])5\.([234])(?!\d)",lambda m:"5.%d"%(int(m.group(1))+1),t)
    return t
src=shift(src)
# front matter
src=rep(src,"研究在同一批学生上进行三项配对比较：","框架的设计使信息接触由离散事件调度器控制，模型输出受模式约束并经过校验，判断更新必须引用证据，每次运行都能依据调用日志回放。研究在同一批学生上进行三项配对比较：")
src=rep(src," '同伴交流对过程的改变远大于对结果的改变：有无同伴"," '技术上，在七组完整运行（3,875 次模型调用、830 万 token）中，每个回答都结构有效，每条被评价的主张都通过了证据检查，每组运行都能精确回放，30 个智能体的一组运行在一张 RTX 3090 上约需两小时。同伴交流对过程的改变远大于对结果的改变：有无同伴")
src=rep(src,"('vLLM',","('TQ','技术研究问题（Technical Research Question）'),('MAS','多智能体系统（Multi-Agent System）'),('FR / NFR','功能需求 / 非功能需求（Functional / Non-Functional Requirement）'),('vLLM',")
# Chapter 1
src=ins_before(src,"P('关于选修课和专业选择的研究表明",para(CH1,"多智能体系统把一个群体建模为"))
bg2="P('"+sl(CH1,"然而，用 LLM 智能体进行社会模拟会带来","本研究设计、实现并评估了")+"因此，本研究不仅把模拟当作工具，也把它当作一个需要设计和评估的技术制品。')\n"
src=ins_before(src,"H2('1.1 研究范围')",bg2)
src=ins_before(src,"P('本研究不试图预测","P('在技术上，研究范围是产生这些观察的**基于 LLM 的多智能体框架的设计与评估**：离散事件调度器；包含画像、记忆、反思、交流和决策组件的智能体架构；用 vLLM 在本地部署、采用 JSON 引导解码的开源权重 LLM（Qwen3-14B-AWQ）；回答校验层；可回放的事件数据库；以及轨迹查看页面。')\n")
tp=sl(CH1,"P('现有的社会决策过程模拟方法","P('因此，本研究要解决的问题是").replace("P('现有的社会决策过程模拟方法留下了五个技术问题：')","P('要构建一个能回答这些问题的模拟，还需要解决现有方法尚未解决的五个技术问题：')")
src=ins_before(src,"H2('1.3 研究问题与目标')",tp)
src=rep(src,"该问题分为四个子问题：')","该问题分为四个应用子问题（RQ1–RQ4），以及三个关于使这些问题得以回答的框架本身的技术子问题（TQ1–TQ3）：')")
tq="""B(['**TQ1（架构）。** 多智能体架构如何把事件调度、个体记忆、反思和 LLM 推理结合起来，使信息接触受控、每个决定都能追溯到其依据？',
   '**TQ2（LLM 决策的有效性与依据性）。** 在模式约束解码、回答校验和证据门控下，LLM 智能体能多可靠地产生有效、有证据依据的行动和判断更新？',
   '**TQ3（可复现性与性能）。** 模拟能否复现、在不同群体和条件下是否一致？其模型调用、token、延迟和运行时间方面的成本如何？'])
"""
src=ins_before(src,"P('由此得出五个目标",tq)
src=rep(src,"P('由此得出五个目标","P('由此得出六个目标")
src=rep(src,"在课程信息与选课指导方面的建议。')","在课程信息与选课指导方面的建议；**（O6）**对照带可测量标准的需求对框架进行技术评估——有效性、隔离、可复现性和成本——以消融和离线回放为基准。')")
src=rep(src,"P('本研究有四项贡献：')","P('本研究有五项贡献：')")
src=ins_after(src,"课程、网络和模型保持不变。',","\n   '**对框架的技术设计与评估**：一个由调度器控制信息接触、采用结构化记忆、证据门控判断更新和模式校验决定的架构，以数据结构和算法加以说明，并在七组完整运行（3,875 次模型调用、830 万 token）上用可测量标准进行评估。',")
src=rep(src,"第四章介绍环境及智能体的需求、设计、实现和项目管理。第五章说明评估方法，报告两个年级组的结果，并分析个体决策轨迹。","第四章介绍功能需求与非功能需求、系统架构、智能体、核心数据结构与算法、实现和项目管理。第五章说明评估方法，报告框架的技术评估和两个年级组的结果，并分析个体决策轨迹。")
# Chapter 2
src=rep(src,"以及基于智能体和基于 LLM 的人类行为模拟。随后比较","以及基于智能体和基于 LLM 的人类行为模拟；之后介绍 LLM 智能体的技术基础——记忆、反思、结构化生成与可复现性。随后比较")
t216="H3('2.1.6 技术基础：智能体记忆、反思与结构化生成')\n"+para(CH2H,"多智能体系统由在共享环境中")+para(CH2H,"生成式智能体以 LLM 作为")+para(CH2H,"约束解码把 LLM 的输出")
src=ins_before(src,"H2('2.2 批判性分析与研究空白')",t216)
gap=sl(newsrc,"P(f'表 {nt()} 按第 1 章提出的五个技术问题","P('由此可见三个空白。").replace("按第 1 章提出的五个技术问题比较了几类代表性方法。","从技术角度、按第 1.2 节提出的五个技术问题比较了几类代表性方法。")
src=ins_before(src,"P('由此可见三个空白。**第一**，关于选课",gap)
src=rep(src,"P('本研究把基于问卷的群体设计","P('由表 '+str(CNT['Table'])+' 还可看出**第四**个技术空白：生成式智能体架构提供了丰富的记忆和反思，但把记忆和行动保存为自由文本；LLM 社会模拟很少把投递与阅读分开，也很少把信息接触控制到足以进行配对实验的程度；可复现性和计算成本也很少得到系统评估。本研究把基于问卷的群体设计")
# Chapter 3
src=rep(src,"P(f'实验操纵四个因素（表 {nt()}）。')","P(f'实验操纵四个因素（表 {nt()}）。此外，还对框架本身进行技术评估（第 3.2.6 节）：独立组和组件运行作为消融基准，离线回放作为可复现性基准。')")
just="H3('3.2.4 为什么采用基于 LLM 的多智能体方法')\n"+para(CH3,"研究考虑了三种方案。")+para(CH3,"模型必须满足五项约束")
just+="H3('3.2.5 记忆、判断更新、交互与调度的设计依据')\n"+sl(CH3,"P('**记忆。** 依据","H3('3.2.4 基于问卷的群体')")
src=ins_before(src,"H3('3.2.4 测量指标')",just)
src=rep(src,"H3('3.2.4 测量指标')","H3('3.2.6 测量指标与技术指标')")
src=rep(src,"H3('3.2.5 分析方法')","H3('3.2.7 分析方法')")
tm="P(f'框架用表 {nt()} 中的技术指标进行评估，这些指标由第 4.1 节的非功能需求得出。')\n"+sl(newsrc,"T('技术评估指标'","TM=CNT['Table']")+"TM=CNT['Table']\n"
src=ins_before(src,"H3('3.2.7 分析方法')",tm)
# Chapter 4
req=sl(CH4S,"T('带评估标准的功能需求与非功能需求'","H2('4.2 系统设计')").replace("'带评估标准的功能需求与非功能需求'","'带评估标准的需求'")
old=sl(src,"T('系统需求',['编号','需求','理由']","P('由此得出四个设计目标")
src=src.replace(old,req)
src=rep(src,"P(f'表 {nt()} 中的需求来自研究问题，也来自这样一条原则：分析中的每个结论都必须能够对照原始记录核查。')","P(f'表 {nt()} 中的需求来自研究问题、第 1.2 节的技术问题，以及这样一条原则：分析中的每个结论都必须能够对照原始记录核查。功能需求（FR）规定框架必须做什么；非功能需求（NFR）规定可测量的质量，第 5.2.1 节据此进行评估。')")
src=src.replace("需求 R2","需求 FR2")
arch="P(f'图 {nf()} 把模拟引擎展开为各个组件。"+sl(CH4S,"**情景构建器**","')\n")+"')\n"+line(CH4S,"FIGR('tech_architecture.png'")
src=ins_before(src,"H3('4.2.2 课程、选课窗口与网络')",arch)
ds=sl(CH4DS,"H3('4.2.3 决策生命周期与数据结构')").replace("H3('4.2.3 决策生命周期与数据结构')","H3('4.2.6 决策生命周期与数据结构')").replace("H3('4.2.4 算法')","H3('4.2.7 算法')")
src=ins_before(src,"H2('4.3 系统实现')",ds+"exec(CH4_ALG)\n")
loc=sl(newsrc,"P(f'表 {nt()} 按模块汇总了实现规模。')","'''\nCH5_START").replace("按模块汇总了实现规模。","汇总了实现规模；后端由 80 个单元测试覆盖。")
src=ins_before(src,"P('**事件引擎。**",loc)
# Chapter 5
c51=sl(src,"P(f'在报告实质性结果之前","H2('5.3 研究结果')")
src=src.replace(c51,"")
src=rep(src,"['RQ4','完整过程','A1（无安排的复盘）；A2（不回顾评价）','最终课程和提交时间的配对差异；评价与引用模式']]","['RQ4','完整过程','A1（无安排的复盘）；A2（不回顾评价）','最终课程和提交时间的配对差异；评价与引用模式'],\n ['TQ1–3','完整框架，全部运行','需求标准；消融；离线回放','有效性、依据性、隔离、回放、token、延迟、运行时间']]")
tech5="H2('5.2 技术评估')\nP(f'在报告应用结果之前，先使用表 {TM} 的指标，对照第 4.1 节的需求评估框架。七组完整运行共 {sum(v[\"calls\"] for v in M.values()):,} 次模型调用、{sum(v[\"tokens_total\"] for v in M.values())/1e6:.1f} 百万 token。')\n"
tech5+=sl(CH5S,"H3('5.2.1 需求验证')").replace("RQ2","TQ2")
tech5+=CH5ISO+CH5PERF.replace("FIGR('tech_latency.png','自然组中每次模型调用耗时的分布。',12.5)\n","FIGR('tech_latency.png','自然组中每次模型调用耗时的分布。',12.5)\nP('记忆与推理机制通过第 5.3.10 节的受控消融进行评估，其中去掉安排的复盘或回顾的运行作为完整框架的基准。')\n")
src=ins_before(src,"H2('5.3 研究结果')",tech5)
src=rep(src,"H2('5.3 研究结果')","H2('5.3 应用结果')")
src=rep(src,"H2('5.4 分析')\n","H2('5.4 分析')\n"+CH5TA.replace("H3('5.3.1 ","H3('5.4.1 "))
src=rep(src,"H2('5.5 评估的局限')\nP('","H2('5.5 评估的局限')\nP('技术评估只涵盖一个模型、确定性解码和每个条件一个种子，因此它确立的是这一配置下的有效性、隔离和可复现性，而不是对采样或模型变化的稳健性；计算成本是在一种 GPU、两个工作线程的条件下测得的。")
# Chapter 6
t61="".join(para(CH6T,k) for k in ("**架构的优势。**","**基于 LLM 的决策效果。**","**记忆管理。**","**一致性、可复现性与效率。**"))
src=rep(src,"H2('6.1 结果解释')\n","H2('6.1 结果解释')\nP('本节先把框架作为技术制品加以解释，再讨论它对选课的揭示。')\n"+t61)
src=rep(src,"P('在方法上，本研究展示了如何","P('"+sl(CH6C,"计算方面的贡献是","应用研究展示了框架")+"')\nP('在方法上，本研究展示了如何")
# Chapter 7
src=rep(src,"并用事件驱动的多智能体模拟记录了他们决策的每一步。')","并用一个为受控信息接触、可追溯决定和精确回放而设计的事件驱动、基于 LLM 的多智能体模拟记录了他们决策的每一步。')")
tq7="""B(['**TQ1（架构）。** 把调度、状态、上下文构建、推理、校验和状态更新分开，并让 LLM 只承担依赖语言的判断，实现了由调度器控制的信息接触（独立组中没有任何同伴信息）以及可追溯到所引证据的决定；全部功能需求均已满足。',
   f'**TQ2（有效性与依据性）。** 引导解码使全部 {sum(v["calls"] for v in M.values()):,} 次调用的回答都结构有效；语义校验拒绝的回答很少（每组运行最多 2.2 %），其中约一半经重试恢复；每条被评价的主张都通过了证据检查，没有无效更新。',
   f'**TQ3（可复现性与性能）。** 每组被采用的运行都能精确回放，有效性指标在不同群体和条件下保持稳定；30 个智能体的一组自然组需要 {m2["calls"]}–{m3["calls"]} 次调用、140–160 万 token，在一张 RTX 3090 上约需两小时。'])
"""
src=ins_before(src,"P('综合各项比较",tq7)
src=rep(src,"   '**模型与采样比较。**","   '**记忆提取与规模扩展。** 比较结构化回顾与基于相关性的记忆流提取，批量评价并把常规决策交给更小的模型，可以模拟更大的群体和更长的时间跨度。',\n   '**模型与采样比较。**")
src=rep(src,"# ================= 第1章","exec(open('"+S+"tech/new_zh.py',encoding='utf-8').read())\n# ================= 第1章")
src=rep(src,"FH('参考文献')","REF.update(NEWREF)\nFH('参考文献')")
src=src.replace("thesis/PSP409_MSc_Thesis_Course_Choice_MAS_中文版.docx","thesis/PSP409_MSc_Thesis_Course_Choice_MAS_v3_中文版.docx")
open(S+'v3/tbuild3_zh.py','w',encoding='utf-8').write(src); print('ok')
