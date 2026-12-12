# 论文重构方案（依据 Bo Zhao 的六条批注）

> 依据：批注截图、口头答辩 PDF、`experiments/` 下的代码与 `progress/` 下的实验归档。仓库里没有以往的论文草稿，下文中“原稿”只指截图里看得到的内容。
> 文中的英文标题可以直接作为章节名使用。

---

## 0. 总体调整：把论文的主角从“教育现象”换成“计算框架”

六条批注说的是同一件事：**论文现在写成了一篇用模拟作工具的教育研究，导师要的是一篇以 LLM 多智能体框架为主体、选课作为应用案例的计算机论文。**

| | 原稿 | 重构后 |
|---|---|---|
| 主体 | 学生如何形成、修改、提交选课 | 一个可审计、可复现、信息暴露受控的 LLM 多智能体事件仿真框架 |
| 选课 | 研究对象 | 应用案例（case study）与验证场景 |
| 问卷 | Phase 1 的独立研究 | 智能体画像与网络的经验校准输入（calibration input） |
| 行为结果（S18、C02 16 人等） | 主要结果 | 一个应用型 RQ 的结果；其余篇幅给技术评估 |
| 贡献 | 教育发现 | 架构、记忆与证据门控机制、事件调度、回放审计、技术评估 |

**建议题目**：
*An Auditable LLM-Based Multi-Agent Simulation Framework for Modelling Information Exchange and Decision Processes: A Case Study of University Elective Course Selection*

篇幅建议（以 15k 词计）：Ch1 8%、Ch2 15%、Ch3 12%、Ch4 25%、Ch5 25%、Ch6 10%、Ch7 5%。技术章节（3–5）占六成以上。

---

## 1. 批注与改动对照

| # | 批注位置 | 要求 | 落到哪里 |
|---|---|---|---|
| 1 | Ch1 Introduction | 更早引入 MAS / ABM / LLM 生成式智能体的技术背景；问题陈述要指出现有方法在交互建模、个体记忆、信息暴露控制、决策过程追溯、可复现五方面的技术局限 | 1.1–1.3 重写；1.2 按这五点组织 |
| 2 | 1.3 RQ | RQ 改为架构设计与有效性、记忆与推理机制、仿真有效性、可解释性、可复现性、鲁棒性、计算性能；配技术实验、对比基线、量化指标；可保留一个应用型 RQ | 新 RQ1–RQ5（见第 3 节），每个都配基线与指标 |
| 3 | Ch3 Methodology | 问卷和行为实验占比过大；要论证为何选 LLM-MAS 而非传统 ABM、为何选 Qwen3-14B-AWQ，以及记忆、信念更新、交互、事件调度的设计依据，并引文献 | 新 Ch3 = 方法论证与设计决策；问卷压缩为 3.6 一节 |
| 4 | Ch4 Design & Implementation | 太偏描述；要有总体架构图、智能体架构与决策生命周期的流程图/时序图；讲清事件调度、状态表示、记忆管理、提示构造、信息传播、信念更新、响应校验的算法与数据结构 | 新 Ch4 全部按“组件 → 数据结构 → 算法（伪代码）→ 复杂度/不变量”写 |
| 5 | Ch5 Evaluation | 行为结果为主，技术表现评估不足；需要专门的技术评估节，系统地检验需求，有可量化标准与实验证据 | 新 Ch5 拆成 5A 技术评估（主体）与 5B 应用结果 |
| 6 | Ch6 Discussion | 过于偏教育含义；要讨论架构、LLM 决策、记忆、信念更新的优缺点，一致性、可复现性、效率等挑战，并与生成式智能体和 ABM 文献对比，说明原创性 | 新 Ch6 以计算贡献为主，教育含义只留一小节 |

---

## 2. 新章节结构

### Chapter 1. Introduction

**1.1 Background: from agent-based modelling to LLM-based generative agents**（新增，放在最前）
- ABM/MAS 的基本思想与在社会系统中的用途（Bonabeau 2002；Macal & North 2010；Epstein & Axtell 1996）。
- 传统 ABM 的局限：行为规则需手写，难以表达自然语言信息的理解与评价。
- LLM 生成式智能体的出现（Park et al. 2023；Wang et al. 2024 综述；Guo et al. 2024 多智能体综述），以及用 LLM 模拟人类被试的研究（Argyle et al. 2023；Aher et al. 2023；Horton 2023）。
- 选课只用一段话引出：它是**有截止时间、信息分散、强依赖同伴口碑**的决策过程，适合检验上述框架。原稿开头“两份相同的选课记录可以对应完全不同的决策路径”可以保留，作为“只看结果无法看到过程”的例子，但压到一段以内。

**1.2 Problem statement: technical limitations of existing approaches**（按批注 1 的五点组织）

| 局限 | 现有做法的问题 | 本框架的回应 |
|---|---|---|
| 智能体交互建模 | 规则 ABM 只传标量“观点值”；许多 LLM 多智能体系统采用轮次制或自由对话，消息何时到达、是否被读并没有建模 | 消息被拆成投递、阅读、评价三个带时间戳的事件，会话有长度上限 |
| 个体记忆维护 | 生成式智能体的记忆流靠相似度检索，看不出某个决策用到了哪条记忆；上下文窗口有限 | 每个学生只有 `seen`（已读全文）与 `previews`（未读提示）；私人反思作为一种可查询的事件保存 |
| 信息暴露控制 | 提示中常混入全局状态或研究者变量，造成跨智能体泄漏 | `model.prepare` 用字段白名单生成请求，`check_request` 拦截只供观察者使用的字段（R1） |
| 决策过程追溯 | 只能拿到最终输出或自由文本理由，无法核对 | 评价必须引用已读句子 ID；每次调用都保存请求、可见来源与原始回复，可以逐事件复算 |
| 仿真可复现 | LLM 输出不确定；运行中断后难以续跑；配对条件的起点不同 | 温度 0 加固定种子、开场快照的哈希校验、单写者事务、从断点续跑、离线回放 |

**1.3 Aim and research questions**：见本文第 3 节。

**1.4 Contributions**（3–4 条，全部写成技术贡献）
1. 一个事件驱动、单写者、可从断点续跑的 LLM 多智能体仿真引擎，可以在受控条件下做配对（within-subject）实验。
2. 一套信息暴露受控的私人记忆，以及“引用即证据”的评价协议：带句子引用的结构化评价、证据门控（evidence gate）与模式约束解码。
3. 一套可审计性与可复现性方案：完整的调用记录、快照、哈希验证和离线回放。
4. 一套技术评估：需求验证、消融、温度鲁棒性、计算性能，并把框架用于选课案例。

**1.5 Thesis structure**

---

### Chapter 2. Literature Review（重写，技术文献在前）

- **2.1 Agent-based modelling and multi-agent systems**：ABM 的设计与验证方法，包括 ODD 协议（Grimm et al. 2006/2020）和经验验证（Windrum et al. 2007）；观点动力学模型（DeGroot 1974；Deffuant et al. 2000），作为“规则式信念更新”的参照。
- **2.2 LLM-based generative agents**：Generative Agents（Park et al. 2023）的记忆流、反思与计划；Social Simulacra（Park et al. 2022）；S3（Gao et al. 2023）；社交媒体模拟（Törnberg et al. 2023；Yang et al. 2024 OASIS）；大规模社会模拟（Piao et al. 2025 AgentSociety）；LLM 智能体网络中的观点动力学（Chuang et al. 2024）。
- **2.3 Memory, reasoning and reflection in LLM agents**：ReAct（Yao et al. 2023）、Reflexion（Shinn et al. 2023）、MemGPT（Packer et al. 2023）、记忆机制综述（Zhang et al. 2024）。
- **2.4 Reliability, validity and reproducibility of LLM simulations**：LLM 代替人类被试的有效性争议，ABM 与 LLM 结合的批评性综述（Larooij & Törnberg 2025）；结构化输出与约束解码（Willard & Louf 2023）；推理不确定性。
- **2.5 Efficient LLM serving**：vLLM 的 PagedAttention（Kwon et al. 2023）、AWQ 量化（Lin et al. 2024）、Qwen3（Qwen Team 2025）。
- **2.6 Application domain: course choice and peer influence**：原稿中 Ting & Lee 2012、Wiswall & Zafar 2015 和同伴效应文献压缩到这一节，约 600 词。
- **2.7 Research gap**：用一张对比表收尾，行是代表性系统（Generative Agents、S3、OASIS、AgentSociety、规则 ABM、本框架），列是“消息投递与阅读分离 / 私人记忆与暴露控制 / 引用式证据评价 / 配对条件与快照 / 完整调用回放 / 规则约束的调度”。这张表直接回应批注 6 关于原创性的要求。

---

### Chapter 3. Methodology（重写，回应批注 3）

- **3.1 Research approach**：design science 加 computational experiment。先设计框架，再按需求和 RQ 做技术评估，最后用于案例。选课问卷降为校准输入。
- **3.2 Why an LLM-based multi-agent approach rather than conventional ABM**（批注 3 的核心）
  - 规则 ABM 要求把“读到一段同伴描述后如何改变看法”写成函数，信息内容只能是标量；本研究的输入是自然语言（手册、同伴消息、学长建议），而且要求看到“读了哪句、信了什么”。
  - 纯 LLM 自由对话又缺少时间、权限和规则约束，没法做受控对照。
  - 因此选**混合架构**：规则由程序执行（时间窗、资格、行动预算、可见性），判断交给 LLM（偏好、评价、是否回复、何时复查）。对应需求 R4：“规则属于设计，不属于模型的判断。”
  - 局限也写在这里：LLM 的判断不等于真实学生的判断，所以 RQ3 用问卷做校准和外部效度检查。
- **3.3 Choice of language model: Qwen3-14B-AWQ**
  - 约束：单张 RTX 3090（24 GiB），本地部署（数据不出集群、权重版本可以固定）。
  - 理由：开放权重、可固定修订号；14B 是 24 GiB 下 AWQ 4-bit 量化后还能留出 KV cache 的较大规模；支持关闭 thinking；vLLM 支持 `guided_json` 约束解码；对中英文都有较好的指令遵循。
  - 对比的候选：更小的模型（7–8B）结构化遵循较差；更大的模型（32B）在单卡上放不下或吞吐太低；闭源 API 不能固定版本，成本和数据政策也不允许。**建议补一个小实验**：用同一批冻结请求在 8B 与 14B 上比较模式通过率和引用错误率（见 5.4），这样选择有数据支撑。
- **3.4 Design rationale for core mechanisms**（每项都写“备选方案 → 选择 → 文献依据”）
  - **记忆**：备选是全量历史、向量检索记忆流（Park 2023）、摘要记忆（MemGPT）。本研究采用“已读全文加未读预览，再加私人反思记录”，原因是可审计（每次决策的可见集合可以精确复原）且符合信息暴露控制；代价是上下文长度增长，见 6.2。
  - **信念更新**：备选是数值规则（DeGroot/Deffuant）或 LLM 自由改写。本研究采用 LLM 评价、引用校验、证据门控，再写入六维状态：LLM 判断“是否接受、是否适用于自己”，程序检查“引用的句子类型和课程能否支持这一维的更新”。
  - **交互机制**：相遇按 0.25 次/学生·天的基线率触发，私信与群聊作为通道，会话最多 6 句，阅读与投递分开。依据是 ABM 中的接触过程建模，以及问卷 Q7–Q12（48/74 主要与亲近朋友分享）。
  - **事件调度**：采用离散事件仿真（discrete-event simulation），不用轮次制，因为截止时间、睡眠、最短复查间隔这些时间约束是研究变量。同一时刻的独立请求并发计算，但只由一个写者按固定顺序提交，以保证确定性。
- **3.5 Experimental design for technical evaluation**：配对设计；基线与消融（A1 关闭记忆回顾、A2 关闭评价回顾、独立组）；温度重复（T1/T2）；指标定义的总表放在这里，结果放 Ch5。
- **3.6 Empirical calibration from the student survey**（原 Phase 1 压缩到 1–1.5 页）：74 份问卷、70 份有效配对排序，只说明哪些参数来自问卷（年级、优先级、分享对象的比例、信息来源），以及最大余数法分配加种子 42 的抽样过程。图表放附录。
- **3.7 Ethics and data management**

---

### Chapter 4. System Design and Implementation（重写，回应批注 4）

每个组件按同一模板写：**职责 → 数据结构 → 算法（伪代码）→ 保证的不变量 → 对应需求**。

- **4.1 Requirements**：保留原 Table 3（R1–R8），补充非功能需求，例如 R9 计算预算（单卡、单作业 ≤ N 小时）、R10 断点续跑、R11 模型输出失败可恢复（重试/降级）。每条需求加一列“验证方法”，与 5.2 一一对应。
- **4.2 System architecture**（**图 4.1：总体架构图**）
  组件包括：配置与种子生成（population / network） → 仿真引擎（Study、事件队列、单写者） ↔ LLM 推理服务（vLLM + Qwen3-14B-AWQ，回环 HTTP，`guided_json`） ↔ 智能体状态与记忆（snapshots / seen / previews） → SQLite 存储（run / queue / calls / snapshots） → 验证器与报告（离线回放、质量门槛、report.py） → 可视化（React 前端：Flow、MessageGraph、EvidenceInspector、DecisionEvolution、Comparison）。部署层是 Slurm、rsync，以及 GPU 作业里拉起 vLLM。
- **4.3 Agent architecture**（**图 4.2：智能体内部结构**）：画像（Profile，pydantic 模型，字段带 observed/configured/inferred 来源标注）、六域状态、私人记忆、行动集合、`personal_leaning` / `choice`。
- **4.4 Decision-making lifecycle**（**图 4.3：状态机或流程图**；**图 4.4：时序图**）
  `private_opening` → 行动机会（read handbook / send / reply / share / wait / submit）→ 收到消息（投递 → 预览 → 阅读）→ `appraise`（引用 → 校验 → 门控 → 写状态）→ `private_reconsideration` → `deadline_final`。
  时序图以 S18 为例：同伴 A 发言 → 引擎写投递事件 → S18 的行动机会 → 读 → LLM 评价 → 证据门控 → 状态更新 → 提交时引用。这个例子同时连接案例结果。
- **4.5 Event scheduling algorithm**
  - 数据结构：`queue(id, t, kind, actor, payload, parent, done)`，按 `(t, kind='deadline', id)` 排序；`parent` 构成因果链。
  - **伪代码**（取自 `engine.step_batch` / `execute`）：取同一时刻、互不相同的 actor、属于决策类且无状态改写的事件组成一批 → 线程池并发调用模型 → 按固定顺序校验、apply、写快照、标记完成，全部在一个 `BEGIN IMMEDIATE` 事务里完成。同一 actor 重复出现或遇到系统事件时作为屏障，切断这一批。
  - 不变量：(1) 单写者；(2) 同刻读的是只读世界，所以结果与并发度无关；(3) 中断后从 `done=0` 继续；(4) 第 3 日 17:00 的机制检查点不过关时，状态置为 `BLOCKED_MECHANISM`。
  - 时间约束：`awake` / `next_awake`、睡眠、个人最短复查间隔、wait 的相对时长到绝对时刻的映射（`wait_time`）。
- **4.6 Agent state representation and memory management**
  快照的 `(event, actor)` 主键、六域状态、`seen` / `previews`、`private_opening` / `personal_leaning` / `choice` 三层分离；记忆写入与读取规则；上下文长度控制（会话 6 句上限、预览只显示摘要）。还要分析 token 增长：上下文长度随已读条数大致线性增长，用 `calls.usage.total_tokens` 画分布图（见 5.5）。
- **4.7 Prompt construction**
  `model.prepare`：字段白名单 → 系统提示加任务上下文 JSON → 按任务动态生成 JSON Schema（`enum` 限定可选课程与可引用的句子 ID）。附一个完整提示示例（附录），说明哪些字段刻意不给（观察者评分、他人状态）。`check_request` 是发送前的最后一道泄漏检查。
- **4.8 Information propagation**
  相遇生成、私信与群聊、回复机会（读到问题时生成）、学长答复名额（12 人随机）、转述经历（relayed experience）与自愿分享菜单（v4e）。用一张图画信息从持有者到读者的路径，引用 MessageGraph 的截图。
- **4.9 Belief updating and evidence gating**
  - 句子切分并编号（`appraisal_v2.sentences`）。
  - 句子类型分类（`evidence_gate.classify`：experience / relayed / fact / question / concern / intention / no_experience），用正则规则实现。
  - **写入分支构造**（`writing_branches`）：对每门课 × 是否同伴维度，只允许引用类型和课程都匹配的句子，再把这个限制编进 JSON Schema。也就是说，约束在解码阶段生效，而不是事后过滤。
  - 校验错误码：`INTENT_AS_ATTRIBUTE`、`NON_INFORMATIVE_EVIDENCE`、`EVIDENCE_COURSE`，加上引用不在原文中、引用超出可用 ID 范围、引用重复等。
  - 更新规则：只有 accept / partly_accept 才能改维度值；`evidence_weight` 结合画像中的 openness / peer_influence。
- **4.10 Response validation and failure handling**
  三层防线：约束解码（`guided_json` / `guided_regex`）→ 语义校验（`validate`、`appraisal_v2.evaluate`）→ 失败处理（写 `validation_failed` 事件 → 重试一次 → 评价失败标记 `evaluation_failed`，截止失败标记 `model_failed`）。画一张流程图。
- **4.11 Persistence, replay and audit**
  SQLite 模式（ER 图）；`calls` 保存请求哈希、可见来源、完整请求、原始回复、token 与耗时；离线回放机制（缓存的回答加原始调度器重新跑，逐事件比对）；GitHub Actions 的复现工作流。
- **4.12 Deployment on HPC**：Slurm 作业依赖链、vLLM 拉起与健康检查、配额感知的拆分提交（`split-20261211`）。
- **4.13 Visualisation interface**：每人轨迹回放、证据检查器，各配一张截图。

> 原稿 4.x 中纯描述性的内容（各条件怎样配置、课程介绍）移到 3.5 或附录。

---

### Chapter 5. Evaluation and Results（拆成两部分，回应批注 5）

**5.1 Evaluation framework**：一张总表，列出 RQ → 指标 → 基线/对照 → 数据来源 → 通过标准。

**Part A — Technical evaluation（主体，约占本章 70%）**

- **5.2 Requirements verification**（逐条验证 R1–R11，每条给出方法、指标和结果）

| 需求 | 验证方法 | 指标（示例） | 现有数据 |
|---|---|---|---|
| R1 信息隔离 | 对所有 `calls` 请求跑 `check_request` 与 `request_audit`；把请求可见集合与 `seen` 比对 | 泄漏请求数 = 0 | 全部正式数据库 |
| R2 事件分离 | 统计投递、阅读、评价、提交的时间差分布 | 例如 363 条消息 → 342 条阅读回执 | 答辩自然组 |
| R3 配对一致 | 开场快照哈希比对 | 配对组哈希一致率 100% | manifest / opening_hash |
| R4 规则执行 | 在截止后、不合资格、已修课程上的提交数 | `completed_course_choices = 0` 等 | quality.json |
| R5 结构与引用 | 模式通过率、逐主张通过率、各错误码频次 | claim_pass_rate（v4e 试跑 58/59 → 修复后 1.0）；答辩组 466 次评价用了 468 次尝试，无效引用 24 | quality.json、calls |
| R6 全量存储 | 每个事件都有对应的调用与快照 | 覆盖率 | 数据库 |
| R7 复现 | 离线回放逐事件一致；同种子重跑 | 一致事件比例 | reproduce 工作流 |
| R8 可浏览 | 前端测试通过、功能清单 | 测试数 | frontend tests |
| R9 计算预算 | Slurm 用时 | 例如答辩自然组 4:07:58、隔离组 0:02:32；第四轮各作业 1–4 小时 | jobs.psv |
| R10 续跑 | 人为中断再续跑，与连续运行比对 | 结果一致 | **需补做** |
| R11 失败恢复 | validation_failed → 重试成功率 | 首次通过率与重试后通过率 | calls |

- **5.3 Mechanism evaluation: ablation study**（对应 RQ2）
  基线是 v4e 完整版；A1 关闭记忆回顾（norecall），A2 关闭评价回顾（noreview）；v3e 与 v4e 两个版本互为对照。
  指标：与完整版最终选择不同的学生数（如 v4e-norecall 中 S01 不同）、提交时引用数、经验消息数、去重主张数、逐主张通过率、无效更新数、行为一致性（例如“已接受的证据是否在提交理由中出现”的比例）。
  另外建议**补一个证据门控消融**（`--evidence-gate` 关闭），这样才能直接说明门控降低了 `INTENT_AS_ATTRIBUTE` 这类错误更新，这是本框架最有原创性的机制，目前缺少它的对照。
- **5.4 Decision quality and explainability**（对应 RQ3、RQ4）
  - 引用忠实度（faithfulness）：引用原文必须出现在已读来源中（程序可查，100%）；引用对主张的语义支持度用人工抽样核读，例如抽 100 条，两人标注，报告 Cohen's κ。
  - 决策与理由一致性：提交理由引用的来源 ⊆ 已读来源；提交课程与最终倾向一致的比例。
  - 与规则式基线比较：用观察者评分（四课排序）作简单的效用最大化基线，报告 LLM 智能体选择与它的一致率，以及偏离时给出的理由类型。这是一条可以立刻做的“对比基线”。
  - 外部效度：问卷 70 份配对排序中“读同伴评论后改排序”的比例，与仿真中“读同伴消息后改倾向”的比例对比；理由类别分布（问卷中 45/68 提到考核形式）与仿真理由的类别分布对比。只作合理性检查（plausibility check），不当作验证。
  - 模型对比（可选）：同一批冻结请求换 8B 模型，对比模式通过率与引用错误率。
- **5.5 Reproducibility and robustness**（对应 RQ4）
  - 温度 0 加种子：离线回放一致率；同配置重跑一致率。
  - 温度鲁棒性：T1（固定检查点，学长答复 × 5 个种子）、T2（大二自然组与独立组 × 3 个种子）。报告最终选择的跨种子一致率（Fleiss' κ 或众数一致比例）、配对差异的方向是否稳定。
  - 失败模式：第四轮中大二关闭记忆条件因 S13 缺少截止提交而失败，v3e 大三因 S13、S19 失败。如实列为鲁棒性问题并分析原因，这正好回应批注 6 关于一致性挑战的要求。
- **5.6 Computational performance**（对应 RQ5 的计算部分）
  各条件墙钟时间、模型调用次数、每次调用的 token 与时延分布（来自 `calls.usage`、`seconds`）、每个模拟学生的成本、并发批大小与吞吐的关系、GPU 显存占用。可以加一个简单的规模实验：6 / 18 / 30 人的耗时曲线（6 人试跑和 30 人正式运行的数据已有）。

**Part B — Application case study（约占本章 30%，保留一个应用型 RQ）**

- **5.7 Peer communication vs independent decision**：原 RQ1 的结果压缩成一节，包括开场分布、提交时间（27 人在截止时 vs 30 人在第 0 天）、手册查阅 98 vs 0、最终选择表与 S18/S28 个案。
- **5.8 Year-of-study and senior advice conditions**：原 RQ2/RQ3 的结果压缩。
- **5.9 Summary of findings by RQ**

---

### Chapter 6. Discussion（重写，回应批注 6）

- **6.1 Strengths of the proposed architecture**：可审计（每个判断都能追到原句）、信息暴露可控、配对实验可行、规则与判断分离。
- **6.2 Limitations and challenges**
  - LLM 决策：顺从、过度一致（同伴消息很少改变最终选择，可能部分来自模型本身的惯性而不是真实行为）、位置与措辞偏差。
  - 记忆管理：全文已读记忆的上下文增长，规模上限在哪里；与检索式记忆的取舍。
  - 信念更新：句子类型分类是正则规则，存在误分类；门控可能过度保守。
  - 一致性：个别智能体漏交截止提交（S13/S19）。
  - 可复现性：温度 0 也不保证跨硬件、跨 vLLM 版本完全一致；本框架靠缓存回放来保证“可审计复现”，而不是“重新生成一致”。
  - 计算效率：单卡吞吐、自然组与隔离组耗时相差约 100 倍。
- **6.3 Comparison with existing work**：与 Generative Agents、S3、OASIS、AgentSociety、规则 ABM 逐项比较，承接 2.7 的对比表，再用实验结果说明本框架多了什么（引用约束的评价、配对快照、逐调用回放）、少了什么（规模、长期记忆检索）。
- **6.4 Validity of LLM-based social simulation**：结合 Argyle、Aher 和 Larooij & Törnberg 的讨论，说明本研究的结论只针对“模拟学生在该框架下的行为”。
- **6.5 Implications for course-selection research**（原稿 6.1 的教育解释压缩到这里，约 400 词，例如“同伴交流丰富了过程而不是改变结果”）。

### Chapter 7. Conclusion and Future Work
按 RQ 逐条回答；未来工作包括检索式记忆、更大规模、多模型交叉验证、真实学生纵向数据校准。

---

## 3. 新研究问题

**总问题**：How can an LLM-based multi-agent simulation framework be designed to model information exchange and decision processes with controlled information exposure, traceable reasoning and reproducible execution, and how effective is it when applied to university elective course selection?

| RQ | 问题 | 主要指标 | 基线/对照 | 数据 |
|---|---|---|---|---|
| **RQ1 Architecture** | How can an event-driven LLM multi-agent architecture enforce information isolation, temporal rules and paired experimental control? | R1–R4、R6、R10 的验证结果；泄漏数；哈希一致率 | 需求清单 | 全部正式数据库 |
| **RQ2 Memory & reasoning** | How do private memory, private reflection and evidence-gated belief updating affect the consistency and quality of agent decisions? | 选择变化、引用数、无效更新、主张通过率、理由一致性 | A1 norecall、A2 noreview、（补）no-gate；v3e vs v4e | share-r4 消融 |
| **RQ3 Validity & explainability** | To what extent are agents' appraisals faithful to the evidence they read, and how plausible are their decision processes compared with survey data? | 引用忠实度、人工语义支持度 κ、与效用基线的一致率、与问卷的分布比较 | 观察者评分基线；问卷 | calls + 问卷 |
| **RQ4 Reproducibility & robustness** | How reproducible and robust are simulation outcomes under replay, re-execution and sampling temperature variation? | 回放一致率、跨种子一致率、失败率 | 温度 0 vs 0.7 | temperature-reps、replay |
| **RQ5 Performance & application** | What computational cost does the framework incur, and how does peer communication change simulated students' information seeking and final choices compared with independent decision-making? | 墙钟时间、token、吞吐；配对选择差异、提交时机、查阅数 | 独立组 | jobs.psv、答辩配对 |

RQ5 前半部分是性能，后半部分是导师允许保留的那一个应用型问题。如果想更干净，也可以把性能并入 RQ4，RQ5 只放应用问题。

---

## 4. 需要补的图表

| 编号 | 内容 | 来源 |
|---|---|---|
| 图 4.1 | 系统总体架构图（引擎、vLLM、记忆、调度器、SQLite、前端、Slurm） | 新画 |
| 图 4.2 | 智能体内部结构 | 新画 |
| 图 4.3 | 决策生命周期状态机 | engine.apply 中的事件类型 |
| 图 4.4 | 一次消息到评价再到提交的时序图（S18） | 答辩 p16 |
| 图 4.5 | 评价与证据门控流程（三层校验加重试） | appraisal_v2 / evidence_gate |
| 图 4.6 | 数据库 ER 图 | ARCHITECTURE_AND_SCHEMAS.md |
| 算法 1 | `step_batch` 批处理调度 | engine.py:297 |
| 算法 2 | 写入分支构造与门控 | evidence_gate.py |
| 表 5.x | 需求验证总表、消融表、温度鲁棒性表、性能表 | quality.json、jobs.psv、calls |
| 图 5.x | token / 时延分布；规模–耗时曲线；跨种子一致率 | calls、jobs |

画图建议用 draw.io 或 Mermaid，时序图用 Mermaid `sequenceDiagram` 最快。

---

## 5. 还缺的实验或统计（按优先级）

1. **从现有数据库直接统计，不必重跑**：泄漏审计、首次与重试通过率、错误码分布、token 与时延分布、事件时间差、观察者评分基线一致率。只需写一个 `scripts/technical_metrics.py`，遍历各 `study.sqlite`。
2. **人工核读**：引用语义支持度抽样 100 条，两人标注。
3. **小规模补跑（6 人试跑规模，各约 1–2 GPU 小时）**：证据门控消融（no-gate）；8B 模型对比；断点续跑一致性测试。
4. 失败条件（S13/S19 漏交）的原因分析。

---

## 6. 参考文献（建议引用，写入前请逐条核对出处与年份）

- Bonabeau, E. (2002). Agent-based modeling: Methods and techniques for simulating human systems. *PNAS*, 99(suppl 3).
- Macal, C. M., & North, M. J. (2010). Tutorial on agent-based modelling and simulation. *Journal of Simulation*, 4(3).
- Epstein, J. M., & Axtell, R. (1996). *Growing Artificial Societies*. MIT Press.
- Grimm, V. et al. (2020). The ODD protocol for describing agent-based and other simulation models: A second update. *JASSS*, 23(2).
- Windrum, P., Fagiolo, G., & Moneta, A. (2007). Empirical validation of agent-based models. *JASSS*, 10(2).
- DeGroot, M. H. (1974). Reaching a consensus. *JASA*, 69(345).
- Deffuant, G. et al. (2000). Mixing beliefs among interacting agents. *Advances in Complex Systems*, 3.
- Park, J. S. et al. (2023). Generative agents: Interactive simulacra of human behavior. *UIST '23*.
- Park, J. S. et al. (2022). Social simulacra. *UIST '22*.
- Gao, C. et al. (2023). S3: Social-network simulation system with large language model-empowered agents. arXiv:2307.14984.
- Wang, L. et al. (2024). A survey on large language model based autonomous agents. *Frontiers of Computer Science*, 18.
- Guo, T. et al. (2024). Large language model based multi-agents: A survey of progress and challenges. *IJCAI-24*.
- Xi, Z. et al. (2023). The rise and potential of large language model based agents: A survey. arXiv:2309.07864.
- Argyle, L. P. et al. (2023). Out of one, many: Using language models to simulate human samples. *Political Analysis*, 31(3).
- Aher, G., Arriaga, R. I., & Kalai, A. T. (2023). Using large language models to simulate multiple humans and replicate human subject studies. *ICML 2023*.
- Horton, J. J. (2023). Large language models as simulated economic agents: What can we learn from homo silicus? NBER WP 31122.
- Törnberg, P. et al. (2023). Simulating social media using large language models to evaluate alternative news feed algorithms. arXiv:2310.05984.
- Chuang, Y.-S. et al. (2024). Simulating opinion dynamics with networks of LLM-based agents. *Findings of NAACL 2024*.
- Yang, Z. et al. (2024). OASIS: Open agent social interaction simulations with one million agents. arXiv:2411.11581.
- Piao, J. et al. (2025). AgentSociety: Large-scale simulation of LLM-driven generative agents. arXiv:2502.08691.
- Larooij, M., & Törnberg, P. (2025). Do large language models solve the problems of agent-based modeling? arXiv.
- Yao, S. et al. (2023). ReAct: Synergizing reasoning and acting in language models. *ICLR 2023*.
- Shinn, N. et al. (2023). Reflexion: Language agents with verbal reinforcement learning. *NeurIPS 2023*.
- Packer, C. et al. (2023). MemGPT: Towards LLMs as operating systems. arXiv:2310.08560.
- Zhang, Z. et al. (2024). A survey on the memory mechanism of large language model based agents. arXiv:2404.13501.
- Willard, B. T., & Louf, R. (2023). Efficient guided generation for large language models. arXiv:2307.09702.
- Kwon, W. et al. (2023). Efficient memory management for large language model serving with PagedAttention. *SOSP '23*.
- Lin, J. et al. (2024). AWQ: Activation-aware weight quantization for LLM compression and acceleration. *MLSys 2024*.
- Qwen Team (2025). Qwen3 technical report. arXiv:2505.09388.
- Ting, T.-S. & Lee, C. (2012)；Wiswall, M. & Zafar, B. (2015)：沿用原稿。

---

## 7. 下一步建议的顺序

1. 先定 RQ（第 3 节）并发给导师确认，因为它决定后面每一章的结构。
2. 写 `technical_metrics.py`，从现有数据库算出 5.2、5.4、5.6 的数字。
3. 画图 4.1 到 4.5，重写 Ch4。
4. 补跑 no-gate 消融、8B 对比和续跑测试。
5. 重写 Ch1、Ch2、Ch3，最后写 Ch5 和 Ch6。
