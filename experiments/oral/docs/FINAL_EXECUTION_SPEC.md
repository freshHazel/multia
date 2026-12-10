# FMP 最终完整实施规格｜学生选课决策过程的多智能体模拟

**文档定位：研究设计 + 系统架构 + 数据契约 + 实验方案 + 可视化规格 + Codex 一次性交付任务书**  
**版本：2026-11-28 · End-to-End Delivery Edition（完整项目交付版）**  
**目标仓库：以 Codex 实际审计到的当前 `fmp_f` 工作副本为准，不另起无关项目**  
**优先级：本文经过确认的研究原则 > 2026-11-28 执行方案中与本文冲突的旧行为规则 > 更早各版方案与运行脚本**

> **给 Codex 的首要指令**：这是一个完整系统改造任务，不是“再调一下 `send` 提示词”。请先审计现有代码和数据、做可恢复备份，随后依据本文完成全部功能、实验协议、页面、测试、运行和清理；允许按工程依赖顺序实施与验证，但不得将研究范围自行缩减成一个能发几条消息的 MVP。不要把任何示例轨迹、mock 数据或旧实验成绩当作新协议的正式结果。若 HPC 当前不可访问，完成一切可离线交付部分并明确标 `BLOCKED/NOT RUN`，不得伪造运行或部署状态，更不得将项目总状态标记为 `DONE`。**必须按第15节持续推进：跑完一批模拟只是中间产物，研究分析、正式可视化和最终交付均属本次任务。**

---

## 阅读导航

| 部分 | 说明 |
|---|---|
| §0–1 | 已确认的原则、研究范围、RQ1–RQ4 与研究边界 |
| §2 | 四门课程、资料来源、关系网络、社会接触与时间系统 |
| **§3** | **完整 Agent Profile（含 Emma 的四门课程横条评分卡样张）及六域动态状态** |
| §4–6 | LLM 自主行动、多轮对话、评分隔离、从开场到截止的完整运行流程 |
| §7 | HPC 主自然模拟、独立对照、敏感性与受控暴露实验 |
| §8–10 | 软件架构、数据库 schema、前端页面、HPC 14B 与本地 8B |
| **§11–12** | **旧代码/HPC 数据清理恢复规范、50 类契约与回归测试** |
| §13–16 | Codex 一次性交付、持续执行到正式分析与完整交付、验收表 |
| 附录 A–B | 现有资料的事实依据与可直接复制的 Codex 开工指令 |

**阅读建议**：给 Codex 时提供完整文件，不要只截取某几节；§0 的不可变原则及 §3.2 的 Profile 格式具有最高设计约束。

---

## 0. 本次最终确定、不再因局部实验失败而改变的原则

1. **研究的是选课决策过程，不是选课推荐系统，也不是改选率预测。** 重点看个人如何形成判断、向谁表达、接触哪些信息、如何解释和重新判断。最终选课只是一种结果。
2. **先个人、后互动、再观察演化**：学生在开场前基于个人目标、经历与已可见事实独立形成私人首选、理由和疑问；开场快照冻结后才允许新的同伴传播。
3. **学生 Agent 永远看不到 Python 评分、程序排名、分项贡献、推荐首选或研究者掌握的全局真值。** 这条适用于私人初选、日常行为、证据评价、最终提交、后续模拟访谈的在场视角及所有工具返回内容。Python 计算只在独立研究观察层，不能隐性影响 Agent 选择。违反此项的运行一律研究不合格。
4. **Agent 拥有丰富且独立的 Profile、记忆、社会关系、主观课程认知、疑问、行动计划和选课状态**；它们随实际经历变化。相同底层 LLM 驱动许多不同学生，差异来自各自状态而非假设不同的模型权重。
5. **环境提供与选课相关的社会机会，不模拟无关校园生活**：主动咨询、偶然接触、群聊查看、私信查看及课程资料发布并存；无须建模食堂、宿舍地图、购物或泛化的生活剧情。
6. **Python 提供规则、日程和机会，Agent 决定是否开口、说什么、对谁说、是否阅读、是否相信、是否追问、是否维持/改变意向。** 不预置固定交流台词、强制发言比例、必须发生的改选，也不根据目标想要对话而调整提示词。
7. **消息已发送≠已送达≠已读≠被接受；私人想法≠说出口的话。** 被引用信息必须来自该 Agent 当时已实际读到/查到的文本。
8. **Python 评分是研究观察工具，不是暗中的学生决策控制器。** 其排序可与学生自述、行动或最终提交不同；同时保留差异与可核查的解释矛盾标志，绝不悄悄调分或强制让两者一致。
9. **本地 Qwen 8B 只用于小规模开发调试、mock 之后的真实接口/机制测试（一般2–6人）。20–30人的完整网络模拟、正式自然/隔离实验及重复实验一律在 HPC 使用确定版本的 Qwen 14B。** 8B 与 14B 的结果不能无条件合并。
10. **最终运行结果必须可回放、可复算、可审计。** 允许零交流、零改选、个人理由缺失或模型失败，但必须区分研究行为与技术故障。
11. **主要统计单位是独立生成的网络/配对运行**，不是网络内每个学生或每条消息；对真人行为的外推必须有明确边界。
12. **保留现有可用代码；旧结果导向实验、旧运行入口、废弃问卷流程和重复文件离开活跃路径。** 先 Git + 非 Git 数据备份、依赖审计，后归档和清理；不得损坏共享 HPC 资源、未备份研究数据或尚在运行的作业。

### 0.1 研究范围与不做的事情

- **主模拟**：同一个专业/邻近专业背景的大二、大三学生，在一段可配置的选修课选择窗口内对四门**合成英文课程**作出判断、获得信息、交流和决定。
- **主模拟结束点**：选课窗口截止时的私人意向、疑问、承诺状态及可选课程提交。**第一周 add/drop、真实课堂体验和容量争夺不是本轮主实验必经阶段**；未来如扩展须新协议、新事件及单独实验，不能暗中混入本次结果。
- **不是**：实时校园推荐服务、真实教务注册、学生真实聊天机器人、按固定时间表演完剧情的戏剧模拟、以大量最终排名作为唯一评价的批量实验。
- **可以有**：自然沉默、只查资料、不发消息、只读群消息、分享但没人读、接受理由却不改选、仍有疑问但提交、主动暂缓。

### 0.2 对现有材料的事实边界（截至上传的 2026-11-28 执行方案）

本文件以两份输入为**当前状态依据**：《FMP_同伴选课判断与交流_主方案.md》和《FMP_当前执行方案_2026-11-28.md》。Codex 必须对照仓库与 HPC 再次核实，不得把文档写到的路径和历史测试数直接当成本次验收。

- 当前协议名：`fmp-peer-choice-1`；文档称已接入私人初选、配对、事件记录及回放，复核时通过 **31 项 Python 与 3 项前端测试**。这是**旧工作树已报告状态**，不是新版本的完成证明。
- 本地 Qwen3:8b Q4_K_M 已完成 `peer-opening-6-8b-42` 的 **6 人第0分钟私人初选**；尚无该新协议的完整自然互动结果；4/6 的私人初选与独立 Python 排名不同。此前 6 人零发送日志来自较早自然协议，不能挪作当前版结果。
- HPC 14B 的作业 `3241014` 是 D1–D4 单步接口诊断（240 条动作提议、无真实消息投递），**不是**新的完整多日模拟。
- 现有六人材料审计：7 个开场疑问中仅 1 个在联系人中有相同维度的经验线索，0 个有可直接回答的当期答案；“程序知道某人有信息”不等于学生自己知道该找谁。
- 四门课程的旧手册记录含 10 个手册信息单元（包括两个“未公布”的状态），私人课程经历 8 条持有记录、去重 5 项；历史 D3/D4 偏向“提议查手册”**不能证明**手册已解决了问题。
- 问卷工程口径：当前分析 **74 份完整答卷**，严格排序 **70 份**，历史提到的 **97 份**是否包含该批未核实，不能相加。Q9 在**当前导出统计口径**为 `0 / 1–2 / 3–5 / 6–10 / 10+` 五档，人数 `5/27/35/5/2`；与更早四档问卷文本不同，必须按冻结版本核对题目而非混用。
- 用户已明确变更：**20–30人正式网络也运行在 HPC；Python 评分从首次初选直到截止全程不得出现在任何学生 Agent 可见上下文中。** 这覆盖、替代 11月28日执行方案中“后续行动可见评分”“本地可完成20–30人自然配对”的旧约定。

### 0.3 成功定义

成功不是产生足够数量的聊天/改选，而是**在正式模型上运行一套内部一致的机制，并能独立回答 RQ1–RQ4**：每名学生各有可见世界和动态状态；机会真实存在且可被放弃；已发/已读/已评价的事件可核查；个人观点演化能追到实际证据；同一冻结开场可做自然/隔离比较；研究者能看到 Profile、四门课程评分、Information Flow、Decision Evolution 和对应原话。附有真实资源与错误统计，并能再次载入重放。

---

## 1. 学术研究目标与可操作研究问题

**建议标题（英文）**：*A Multi-Agent Simulation of University Students’ Course Selection Decision-Making Processes*  
**中文**：大学生选课决策过程的多智能体模拟研究。

**总体问题**：当学生具有不同兴趣、发展目标、时间压力、已知资料、过往经历和社会关系时，他们如何独立形成课程倾向？在何种信息需求和接触机会下向谁表达什么？接收者如何把别人的陈述与自身约束相结合，以致认可、怀疑、追问、调整部分认知或维持选择？

| RQ | 具体问法 | 过程性证据 | 不应误解为 |
|---|---|---|---|
| **RQ1 个体形成判断** | 个人目标、经验、风险与课程信息如何形成私人初选、理由和疑问？ | 冻结 Profile、课程可见事实、私人初选原话、自述与未知项；辅助 Python 分项评分 | 谁选了最高分就是最优学生 |
| **RQ2 行为与社交接触** | 在可用资料、主动求助、偶然相遇与群消息等机会下，谁向谁说什么，何时选择沉默？ | 时间窗、接触机会、可选对象、实际行动、主题、主动/被动类型、无行动/失败原因 | 对话数量越多越真实 |
| **RQ3 接收与判断演化** | 同一条信息怎样被接收、质疑、采纳、继续核实或视为不适合自己？ | 原话片段、来源、读回执、逐主张评价、信念和疑问前后状态、行动后果 | 只有改选才有社会影响 |
| **RQ4 条件比较** | 相同初始学生与公开环境下，开放同伴交流与关闭后续交流，过程轨迹有哪些不同？ | 冻结 `t0` 配对、消息/阅读/评价/判断链、独立网络重复 | 单一网络就能证明真人因果效应 |

**主观察对象**：`agent × event × time × course_dimension` 的过程记录，网络比较以**独立网络**为单位。论文分别报告：（a）过程发生频率与边界；（b）选出的真实轨迹案例；（c）模型设定与接口诊断；（d）自然/隔离条件差异。不得把问卷中的学生等同为某个合成 Agent。

### 1.1 研究假设（可检验，不得预设为结果）

- 不同目标与既有负担可能改变学生关注的问题与行动机会的利用方式。
- 可信来源的经验可能被接受为**来源的亲身经历**，但其对当前学生的适用性受到个人时间和目标限制。
- 社会接触、消息阅读与实际影响是不同阶段；有机会不一定说话，有阅读不一定改判断。
- 在自然/隔离对照中，部分差异可能来自后续同伴信息；无消息时不能声称检出了社会影响。
- Python 分数对观察者有解释价值，但不是对学生“正确选择”的裁判。

### 1.2 科学有效性边界

使用合成画像、研究者设定的关系图和同一底层 LLM 的模拟不能直接证明现实校园的真实行为概率。问卷只支持描述性分布/情境倾向，不足以精确估计完整的沟通概率、朋友结构或可信度阈值。把 `survey_aggregate`、`researcher_assumption`、`synthetic`、`observed_in_simulation` 分开存储。若只运行一对网络，只能讨论该案例；若要比较稳定差异，需要多独立种子/网络，并说明统计不确定性、模型限制及算力预算。

---

## 2. 模拟世界（不是固定剧情）

### 2.1 四门合成课程及事实边界

固定采用四门英文课程名和已知描述；新作业在每次运行前冻结完整场景文件（官方资料、先修和冲突、模拟发布日期、可能的历史成绩材料）。**以下简述不是对真实大学课程的事实声明**。

| 课程 ID（建议） | 英文名 | 主题定位 | 课程信息边界 |
|---|---|---|---|
| `C01` | **Data Practice** | 统计/数据项目实践 | 旧材料提及项目与展示、展示日期与每周工时尚未公布 |
| `C02` | **Software Design** | 分阶段的软件设计实践 | 旧材料提及设计练习和书面反馈 |
| `C03` | **Intelligent Systems** | 智能系统基础、阅读和实验 | 旧材料提及实验与笔试 |
| `C04` | **Interaction Research** | 用户需求与交互研究 | 旧材料提及报告与口头展示 |

每课程数据至少有 `course_id, name, version, description, credits, eligible_years, prerequisites, timetable, assessments[], document_ids[], official_knowns[], official_unknowns[]`。与真实大学规则有关但现有材料没给的学分、时间、先修、成绩均由 Codex 在**显式标记 synthetic 且冻结**的场景配置中补齐，不能默认为学校实际数据；不得未经检查沿用旧文件中不同年份/不同问卷版本的数值。

### 2.2 信息四层，杜绝“所有人什么都知道”

1. **环境客观事实** `WorldTruth`：冻结的官方课程卡、具体版本手册、课程制度、硬约束和研究者设定的生成规则。只有发布且对该学生开放的内容可能被查阅；系统保存的真值不等于 Agent 已知。
2. **外部历史材料** `SourceRecord`：上一届学长/学姐的体验、转述、历史数据、尚不确定的传闻；包含学年、来源、适用边界和根来源 ID。可以作为合成资料，无需把所有校友建成正在选这四门课的学生 Agent。
3. **个人主观判断** `CourseBelief`：由个人目标、已知事实、对资料的解释形成的预期（例如觉得项目课可能费时）。可以有 `unknown`、弱先验或置信度，不能把主观推测写入世界真值。
4. **社交可见内容** `Message/ObservedIntent`：当事人实际说出并送达/被读到的部分；“我认识谁、谁可能曾修过课”不等于知道他的课评或现在选择。

**来源字段建议**：`source_id, source_type(official/historical_firsthand/retold/rumor/personal_observation/message), origin, root_source_id, course_id, dimension, content, author_or_holder, academic_year, valid_from, valid_to, observed_at, can_be_shared, reliability_claim, access_scope`。`reliability_claim` 不等于自动可信度。相同根来源被多次转述不能当作多个独立证据。

### 2.3 信息材料生成顺序（非常关键）

1. 先冻结课程与官方资料真值；确定历史经历库和不同来源的可用范围。
2. 生成合成学生 Profile、社交网络、行动可用时段、各自开场前真实接触过的资料或历史信息；每项都标 `origin`。
3. 独立根据学生当时已知资料形成开场判断、首选、理由和疑问，**不能根据生成的疑问倒过来给朋友安排“刚好有答案”**。
4. 计算覆盖审计：哪些疑问有官方答案、某联系人拥有相关经验、学生是否知道该联系人的相关背景、能否实际联系；这些只是**测量值**，不得据此自动补发答案。
5. 后续遇到事件、联系人交流、资料更新再自然发展。

允许信息持有者不均匀，有人多条、有人零条；允许某些开场疑问在整个网络中无人能解答。公开资料可解释“已发布但没看”“看过但不懂”“版本更新”等不同状态。

### 2.4 时间范围

- 默认 `selection_open_at = Day 0 09:00`，`selection_deadline_at = Day 14 17:00` 为**合成参数示例**，允许配置；不得把它说成学校实际流程。
- 离散事件队列按 `(simulated_at, priority, sequence_id)` 稳定排序，不要求每人每天行动，也不规定每天的剧情。
- 时间可用小时/分钟；UI 显示 `Day N HH:MM`；每名学生有个人注意力和空闲时段分布（合成假设）。
- 截止提醒可以是外部制度事件（如提前3天/1天），只提醒截止，不要求提交、发消息或改选。
- 主实验窗口内**不模拟真实第一堂课**；若将来纳入 add/drop，需定义另一个可审计协议及对照，不能偷加。

### 2.5 社会生活环境：只模拟与选课有关的机会

同一学生可以通过三条路径接触信息：

| 路径 | 触发 | Agent 自由决定 | 记录 |
|---|---|---|---|
| **主动联系** | 个人疑问、分享意向、规划复查等 | 发私信、联系哪个人、发群消息、查资料、等待 | `ACTION_OPPORTUNITY`, `ACTION_SELECTED`, `MESSAGE_SENT` 等 |
| **偶然社交接触** | 两个有现实关系且模拟时段重叠的学生获得 `CONTACT_OPPORTUNITY` | 不说话/非选课话题/选课陈述/提问/结束 | 接触机会与实际发言分别记录 |
| **被动接收** | `GROUP_CHECK_WINDOW` / `DM_CHECK_WINDOW` 或个人主动开箱 | 是否看、看哪条、是否回应/转述/继续核实 | 实际阅读与回应、延迟 |

**不能把“相遇”理解成“必须聊选课”。** 环境生成机会不生成消息，不自动改变认知。同步交流必须真正出现句子才形成消息。学生可能因为没时间、没疑问或不熟悉而忽略机会；无理由时记录 `motivation_unknown`，不能替模型编一个沉默动机。

**社交关系图**：有向 `agent_i → agent_j` 的允许联系边，包含 `relation_type(close_friend/classmate/weak_tie)`, `strength`, `knows_background`, `last_contact`, `channel_permissions`, `origin`。关系强度不是“必须向此人发送”的概率；有关系也不自动共享信息。新联系人不能通过读到作者隐私而凭空出现。允许同一学生有多个群，先至少一个学生群。

**接触机会抽样（明确是假设）**：冻结 `contact_baseline_rate`、学生可用时间、边强度及随机流；例如每个候选时段先检测双方空闲/是否可接触，再用参数化非负机会率抽样。参数量纲、范围、样本统计和种子必须存 manifest。不要用“获得多少条消息”倒推接触率，也不允许运行后选一个最会聊天的档位当作默认真实场景。敏感性可用 `0.5× / 1× / 2×` 冻结基准机会率（仅为研究者设定），报告所有档而非筛选结果。

**Q9 的严格边界**：问卷问的是一次选课过程中“与多少名同学交流”，不是朋友总数，更不是相遇次数。可以用于事后对模拟**实际独立交流对象数**作描述性比较；把它映射为潜在网络度数只能列为额外建模假设。当前五档人数 `5,27,35,5,2` 需由实际冻结导出复核；旧四档文本不能混用。Q10 及其他题只能指导沟通倾向画像，不得强制学生发消息以匹配问卷比例。

### 2.6 时间点与权限不变量

- `created_at ≤ sent_at ≤ delivered_at ≤ read_at ≤ appraised_at`，其中每一项都可能为 `null`（未发生时）；具体依赖链同时按事件序号验证。
- **同步相遇**里若双方参与对话，实际句子的 `delivered_at = read_at`，但不自动等于 `CONTACT_OPPORTUNITY` 的时刻；先发生发言，才有听见/评价。
- **异步私信/群**：送达与读到分开；一条群消息对应多个 `recipient_read_status`，每个人可有不同阅读时间。
- **信息可访问不等于已读**；未读消息不得进入 `LLM student view`、不得提高同行收益、不得被后续回答引用。
- 已知旧意向按其原始观察日期衰减/过期；同伴私下改变选择但没有发布时，其他人仍可能持有过时认知。
- 任何中断恢复、导出导入和前端回放都不得制造已读、假消息或新的 LLM 调用。

---

## 3. Agent 数据结构：丰富的学生画像、记忆与可变状态

**核心说明**：20–30名 Agent 可以使用同一个 HPC Qwen3-14B-AWQ 模型，并非每名学生运行一个独立模型。每个 Agent 是**各自的 Profile + 私人状态 + 事件历史 + 可见文本 + 决策调用**。模型只读取当前学生当时允许看到的部分。

### 3.1 六个状态域与字段（必须可序列化并保留来源）

| 状态域 | 主要字段 | 更新方式 |
|---|---|---|
| **A. PersonalProfile** | `id`, `name`, `year`, `major`, `goals_ranked`, `gpa_priority`, `interests`, `career_goal`, `risk_tolerance`, `challenge_willingness`, `workload_tolerance`, `available_hours`, `assessment_preferences`, `prior_experiences`, `communication_style`, `sharing_tendency`, `trust_prior_by_source`, `familiar_contacts`, `origin_by_field` | 开场相对稳定，只有明确自我反思和规则允许的转变才改；不把每次消息改变成性格变异 |
| **B. CourseBeliefs** | 每门课 × 维度的 `subjective_value`, `uncertainty`, `evidence_refs[]`, `last_appraised_at`, `conflicts[]`, `is_unknown`, `belief_version` | 读/查/自身反思后逐项更新，允许维持、部分采纳或保留意见 |
| **C. KnowledgeMemory** | 已读官方材料、历史经历、可引用原话、根来源、提问、已查/未查、私人反思、待核问题、引用的 `source_id/claim_id` | 只由真正可见事件追加，记忆摘要需要可追溯，不泄露其它人的未说想法 |
| **D. SocialState** | 有向关系、关系强度、已知某人背景、以前见过的意向、群成员资格、信任变化、社交接触历史 | 仅由已知背景或实际看到/听到的消息更新；不能读别人私有状态 |
| **E. ActionConversationState** | `pending_questions`, `planned_actions`, `available_slots`, `unread_inbox`, `active_conversation`, `turn_count`, `last_trigger`, `budgets`, `wait_reason`, `error_status` | 事件驱动调度；计划不等于已执行；不发言与没机会分开 |
| **F. DecisionState** | `self_declared_top`, `self_declared_reason`, `alternatives`, `confidence`, `unresolved_questions`, `commitment_status`, `final_submitted_course`, `submitted_reason`, `observer_score_ref` | 私人初选/后续判断/明确提交分别保存；`observer_score_ref` 只属于研究存储，绝不进 Student View |

**关键分离**：学生自身的倾向 `self_declared_top`、研究者 Python 排名 `observer_rank_1`、实际提交 `submitted_course` 是三个独立字段；当前疑问还应区分 `profile_seeded_questions` 与 `student_self_reported_questions`，不能让自述覆盖原始种子而失去历史。一个学生可以 `self_declared_top=null` 但仍对部分课程有评价。

### 3.2 完整 Profile 展示格式（用户确认的设计风格，前端必须实现）

下面既是**UI验收样张**，也是数据库字段应能支撑的具体内容。**所有姓名、评分和事例仅为合成示意，不能录入正式运行冒充真实数据**。

```text
┌───────────────────────────────────────────────────────────────────────┐
│ Emma                                              Year 3 · Computing │
│ Profile ID: A007                 Day 6 14:30      Synthetic Student   │
├───────────────────────────────────────────────────────────────────────┤
│ PERSONAL PROFILE                                                      │
│ Main goal: Maintain GPA for postgraduate applications                │
│ Interests: AI, software engineering; strong preference for projects   │
│ Career: Undecided between software and data-related roles            │
│ Risk tolerance: Low            Workload tolerance: Low                │
│ Weekly available time: Limited  Assessment: Prefers individual work  │
│ Communication: Usually cautious, talks more with known classmates    │
│ Recent personal experience: Group coordination was time-consuming     │
│                                                                       │
│ CURRENT COURSES — RESEARCHER OBSERVER SCORES ONLY                     │
│ 1. Software Design        ████████████████▍       0.82                │
│ 2. Intelligent Systems    ███████████████▏        0.76                │
│ 3. Data Practice          ██████████████▏         0.71                │
│ 4. Interaction Research   ███████████▌            0.58                │
│ [Expand each course: interest | career | teaching | workload | GPA     │
│  risk | assessment | team | conditional adjustments | peer context]   │
│                                                                       │
│ HER OWN CURRENT PREFERENCE: Intelligent Systems (not forced to #1)   │
│ PRIVATE REASON: Interested in AI experiments, but unsure of workload  │
│ OPEN QUESTIONS: How much weekly lab work is expected?                 │
│ CONFIDENCE: Moderate            DECISION: Still considering          │
│                                                                       │
│ SOCIAL CONTEXT                                                        │
│ James: close friend, known to value portfolios; no current choice    │
│ Olivia: acquaintance, reportedly studied related material before     │
│ Group: Computing Students; 2 unread posts (not yet in her knowledge) │
│                                                                       │
│ EXPERIENCES → CHANGES IN JUDGEMENT → COURSE CHOICE                     │
│ Day 0: Declared preference and unresolved question                    │
│ Day 3: Read course handbook; assessment fact learned                  │
│ Day 6: Heard James's actual spoken message; accepted his personal    │
│        project goal, did NOT infer Emma must prefer Data Practice     │
│ [Compare Day 0 vs Day 6] [Open evidence] [Open information flow]      │
└───────────────────────────────────────────────────────────────────────┘
```

**布局要求**：英文主页/卡片与可展开中文研究说明可选；人物头部显示英文姓名、年级、专业、当前时间；Personal Profile 分区；四门课按当时**研究者评分**排序、每行一个**数值 + 横向条形进度**；下方单独显示“学生自己想选的课”，且允许与评分第一不同；列当前理由、疑问、主观确定性和决定状态；Social Context 列具体联系人与当时所知内容；下方按时间展示 `Profile → Experiences → Changes in Judgement → Course Choice`，点击可看前后状态/证据链。筛选未发言、未读群消息、有疑问、前后自述不变但某一维度信念变化的人。所有评分必须由观察者后端计算，UI显式写 **Observer-only**，永远不进入模型输入。

### 3.3 多样化 Agent 示例（不是七个固定人物剧本）

| Agent 合成类型示例 | 目标/经历 | 可能形成的疑问 | 可能行为（只作可能性，不作为约束） |
|---|---|---|---|
| **Emma — GPA-protective** | 申研看重成绩、学期忙，曾为组队协调烦恼 | 项目时间会否过多 | 先查公开考核，再询问有经历的熟人，也可能直接保守决定 |
| **James — career-focused** | 想积累作品、愿意投入实践 | 项目产出能否用于实习 | 有机会可能分享职业理由，但不意味着必然主动发言 |
| **Olivia — interest-driven** | 对 AI 有兴趣、愿意挑战 | 智能系统实验内容是否符合兴趣 | 可能更信任专业经历、允许较高负担 |
| **Noah — time-constrained** | 兼职/其他课程负担大 | 哪门课任务高峰可控 | 可以不交流，优先核实时间表 |
| **Ava — socially attentive** | 在意和熟人一起学习，但有自己的学习目标 | 朋友是否只是考虑、还是已经提交 | 可以区分共同上课收益与课的学术质量 |
| **Liam — undecided** | 职业方向未定、选课经验少 | 哪门课有助于探索方向 | 可以维持未决状态而不是被强制选一门 |

Archetype 只是**画像生成模板**，不是固定行为剧本、固定群聊角色、固定行动概率配额。真实 20–30 Agent 的每个字段有独立参数与来源；不要简单复制6份人格并更换姓名。选同样课程的两人可以出于完全不同的理由，听到同样消息也可以产生不同评价。

### 3.4 主观信念更新的具体契约

信念按课程和维度独立存储，例如：`interest_fit`, `career_value`, `teaching_quality`, `workload_expectation`, `grade_risk`, `assessment_fit`, `teamwork_fit`。`source_type` 与 `credibility` 不等于 `personal_applicability`：

- 同学说“我去年这个课每周花很多时间”，Emma 可承认**这确实是对方声称的经历**，但因教师/年份不同保留对本学期的未知；对“我能否承受”作个人化评估。
- James 说“我想选 Data Practice 因为项目作品有用”，这是 **James 的个人目标和意向**，不是“Data Practice 对每人都最高职业价值”的公共事实。
- “老师指导不错，但报告很重”是至少两个独立主张；可以接受前者，质疑后者；不得一次整条消息自动覆盖两项评分。
- 对于没有任何新证据的想法变化，明确标记 `self_reflection` 并保存原话；不能伪造读过消息或强行指定某条消息作为原因。

示例结构（字段语义，非已运行结果）：

```json
{
  "agent_id": "A007",
  "course_id": "C01",
  "dimension": "career_value",
  "before": {"value": 0.60, "uncertainty": 0.40},
  "after": {"value": 0.65, "uncertainty": 0.35},
  "stance": "partly_accepted",
  "claim_ids": ["claim-103"],
  "reason": "A portfolio can be useful, but my priority is GPA this term.",
  "appraised_at": "Day 6 14:32",
  "origin": "llm_appraisal",
  "audit_status": "requires_semantic_check"
}
```

程序校验字段区间、证据先后与权限、来源存在、维度允许更新；语义是否真的由原话支持须抽样人工核查。LLM 自报置信度不是经统计校准的真实概率。LLM 若返回不一致或不带证据的理由，记录 `unsupported_explanation` 或 `explanation_inconsistency`，不得默默重写原值。

---
## 4. Agent 在运行中究竟如何行动：不是“每天从菜单里选 send”

### 4.1 每次模型调用必须区分任务

同一个底层模型根据明确的任务上下文扮演不同学生。推荐**少量职责清楚的调用契约**，不得把 `act/appraise/reply/commit` 全压成一个庞大、充满偏向的动作菜单。

| 任务 | 何时调用 | LLM 可产生什么 | 程序检查什么 | 严禁 |
|---|---|---|---|---|
| `initial_private_judgement` | 冻结环境、开场交流之前，各学生一次 | 自述倾向（可空）、理由、替代选项、疑问、主观确定性 | 合格课程、字段格式、可见资料、开场内容无评分 | 展示 Python 排名、要求学生解释它 |
| `plan_or_act` | 有真实行动机会、个人计划到时、新资料可读、重要新认知等 | 查已可查的手册、联系合法对象、查看信箱/群、表达选择、分享理由、暂缓、等待/无行动、自己提交 | 行为是否可执行、目标是否存在、预算和当前时间 | 将 `send` 写成最好选择、强制一定发言 |
| `encounter_response` | 双方存在接触机会，尚无对话或本轮轮到本人 | 开口说选课/聊别的/不说话/结束，内容与发言对象 | 是否真的有接触、消息权限、谁在场、时标 | 直接生成“对方说了什么” |
| `reply` | 本人实际已读到问题或上一句发言 | 回答（包括不知道）、追问、不同意、转话题、结束、暂不回复 | 只能引用已知信息、按会话依赖顺序 | 假装查过未查的资料、替同伴回答 |
| `appraise` | 实际已读新信息、已查阅资料或有可追踪反思 | 逐主张判断：接受/部分接受/怀疑/拒绝/未处理，是否更新维度和疑问 | 引文、可见性、更新前后、时间、范围 | 直接读观察者评分后“校准”答案 |
| `private_reconsideration` | 关键状态变化、本人主动复查、截止之前的必要记录点 | 当前自述首选与理由、未解疑问、维持/改选/暂缓 | 不得引用未来消息；若只是复述信息则单独标记 | 把排名第一强制写成学生首选 |
| `commit` | 学生自主提交或截止时被询问一次 | 具体合资格课程、主动暂缓、保留意见或明确无选择 | 提交资格、完整输入、结果时间 | 到期自动将 Python 第一名当提交 |

**模型提示词实现要求**：

- `student_view` 严格由 agent 当前可访问的资料+已读事件+私人状态投影；不得把 observer 对象、Python 排名、score breakdown、其他学生私有记忆或未读群原文传入任何模型调用。
- 行为选项描述相对对称、顺序按学生/事件可重复随机化并记录；没有可操作选项时明确允许 `wait/no_action`，不让模型假装能发送、查阅或提交。
- 每次调用都带“模拟当前时刻 `Day N HH:MM`、距离截止还有多久、当前是否有真实可联系对象、未读箱数量、可查资料清单（仅新版本）”，但**没有隐藏的评分建议**。
- 可以用 schema/typed parsing 确保合法枚举和整数；若本机/远端实际运行的推理后端支持结构化生成则启用，若不支持则 JSON 解析校验 + **有限一次同内容修复**。失败记录 `parse_failed`，不把失败转换为等待或发送。
- 不因 8B 第一次选了等待，就循环“更强烈地鼓励发消息”。修改 Prompt 必须作为接口版本，记录 `prompt_hash`，不能与另一版结果无说明合并。
- 同时记录原始模型文本、解析后动作、执行状态、完成状态和原因；`proposed != executed != completed`。

### 4.2 事件驱动的动作触发

**程序只触发“有权行动/阅读的机会”，不做行为决定**：

1. `SELECTION_OPEN`：公开课程卡/可用资料进入各 Agent 的可访问列表；每个 Agent 独立私下初选。
2. `PERSONAL_CHECK_WINDOW`：各自节奏查看待处理事项，决定是否独立查阅、联系、复查或等待；不必统一每天调用。
3. `CONTACT_OPPORTUNITY`：与有联系的人在双方有空时可能接触，进入 `encounter_response`；没有开口也完整记录。
4. `GROUP_CHECK_WINDOW`：个人有机会查看指定学生群；只有真正打开的消息形成阅读记录。若群没有新消息，不应通过模型凭空生成“群里有人说”。
5. `DM_CHECK_WINDOW`：读取自己的收件箱；信箱可为空。接到问题后，对方可以回应、延迟或不回应。
6. `DOCUMENT_AVAILABLE` / `DOCUMENT_UPDATED`：官方材料上线；先标“可查”，只有 Agent 真正发出阅读行动才得到完整资料；变化可触发复查但不强制。
7. `QUESTION_PENDING` / `EVIDENCE_APPRAISED` / `PLAN_DUE`：仅当新信息、未答重要疑问或个人计划使行动有意义时产生新机会；同一触发去重，避免无限循环。
8. `DEADLINE_REMINDER`、`DEADLINE_REACHED`：提醒与截止是环境事件；未提交者可以主动选择、保留或暂缓；没有有效回复则记录真实缺失而非替选。

**事件可触发多种后果，但无固定七步剧情。** 一个人可以整个观察期只进行私人判断；另一个人可以先收消息、以后再主动提问；第三个人可能直接提交，再因看到信息改为“待核实”，若协议允许撤回/重提则需保存实际操作与规则。

### 4.3 以小规模 Agent 为例的自然活动（示例，不是规定顺序）

- Emma 在 Day 0 对 Intelligent Systems 有兴趣但疑虑工作量。她知道 Olivia 可能接触过相关课程，未必主动咨询。
- James 在 Day 2 有一次与 Emma 的合成接触机会。James 可选择不说话、聊非选课话题、说出“我考虑 Data Practice，因为项目作品对找实习有帮助”；只有真实生成的说话内容进入 Emma 的已听记录。
- Emma 可能认同项目作品对 James 很重要，但由于自己在准备申研、学期时间紧，对自己的课程偏好不变。此时可记录“接收并评价了新理由，但未改选”。
- 另一位学生只是打开 Handbook，解决了考核方式的疑问，但既不改变职业价值认知，也不和任何人交流；这也是可解释的路径。
- 某学生知道别人去年觉得某课费时，却明确指出“去年和今年不一定一样”，于是维持 `uncertain`，这同样是有效行为。

### 4.4 多轮自然会话（复用旧 `reply`，不另造一套互不兼容的逻辑）

1. 接触或已有真实投递使某方获得发言/回应机会；不得“环境自动替他开场”。
2. 本人可说选课相关内容、非选课话题、沉默/离开；非选课发言要记类型，但不强迫从中抽出课程主张。
3. 对方**实际听到或读到后**可回答、追问、反驳、说不知道、转话题、拒绝或结束；下一句只能引用此前真实可见发言。
4. `conversation_id`, `turn_index`, `reply_to_message_id`, `speaker_id`, `audience`, `channel`, `text`, `visible_claim_refs`, `created_at/sent_at/delivered_at/read_at` 逐句保存。
5. `max_utterances` 默认可配，例如 **6 条实际发言**（不是6个往返），但**允许0条或1条自然结束**；达到上限记 `cap_reached=true` 和 `termination=turn_cap`，不能报告成“自然结束”。
6. 异步对话可跨多个时间窗，不能为了形成“多轮”而自动把同一天内所有待答都立即唤醒；同步会话双方按顺序串行，一条发言完成送达后另一方才能回应。
7. 特定问题结束原因单列：`answered`, `partly_answered`, `unknown`, `declined`, `deferred`, `expired`, `turn_cap`, `model_failed`。
8. 会话上限是计算资源安全边界，不是行为配额；旧代码已有 `reply` 能力则适配其会话管理与数据结构。

### 4.5 避免行动接口偏差的工程规则

- 动作枚举的呈现和参数描述等长同结构，不要给 `send` 特别积极的口吻，或给 `wait` 特别消极的口吻。
- 不要求模型输出一个“应该有社交”的理由。`wait_reason` 可为空/未知；没有发消息原因未知时应如实记未知。
- `wait_for` 采用相对 `hours` / `days` 的有界整数/枚举，转换为模拟绝对时刻；记录请求、安排、裁剪、触发。不要再用容易越界的绝对分钟作为LLM可填写核心接口。
- 已读且未更新的手册不再出现在“新可查资料”候选，但应能作为记忆被引用；不要反复让模型查同一版本制造活动。
- 每名学生可选动作、候选联系人、群成员身份都从权限系统实时生成；选择对象不存在则校验拒绝并明确重试/失败，不自动选别人。
- 截止最终询问与日常 `act` 的预算分开。旧版每人8次自主行动预算可以作为初始参数，但多轮 `reply`/开场/阅读/截止需要独立上限，不能因为预算耗尽制造虚假的沉默。
- 任何解析失败、超时、无效 course ID、输出截断均生成技术事件；后续统计剔除或分组报告这些技术失败，不当作自然等待。

---

## 5. Python 研究观察评分：全程对 Agent 不可见

### 5.1 评分的唯一用途

作为研究者辅助解释**同一 Agent 在不同时间对四门课程的相对评价**，在前端可排序、显示分项、复算与比较；不用于 Agent 的选择控制、行动选择提示、说服或反馈，不是“正确答案”。学生的自然语言判断与决定具有独立地位。

### 5.2 观察者评分模型（保留已有代码，先审计再最小改动）

在硬约束合格性之外，推荐复用既有七维模型：

```text
U_observer(i, c, t) =
    Σ_k W(i,k) × aligned_belief(i,c,k,t)
  + conditional_adjustment(i,c,t)
  + peer_context_adjustment(i,c,t)

k ∈ {interest_fit, career_value, teaching_quality,
     workload_fit, grade_risk_fit, assessment_fit, teamwork_fit}
```

- `aligned_belief` 的方向必须统一“数值越高，对该学生越符合目标”；原始工作量越大，对时间紧者的适配分通常不应更高。
- 权重可来自研究者用问卷**汇总方向**指导的合成画像，不可声称从74份问卷精确估出了个人参数。主运行中权重应相对稳定，只有明确声明偏好变化事件才变。
- 条件式补偿例如“充分指导可能使愿意投入者接受更高工作量”，须有可复算触发条件；不准 LLM 随意修改计算公式。
- 朋友同行收益只能引用**本人当时已知且时间仍有效的意向**；“两个人一起上课的个人收益”和“这门课质量高”是两种不同变量，不能合并成强制大众同意的社会加分。任何一个根来源不得重复累加。
- 未知值可使用可配置、带不确定性标签的观察者先验，不可隐藏成“官方确定的中性值”。每项分值还要保存 `unknown`、来源和观察者规则版本。
- 硬约束（先修、课表冲突、开课资格）由 Python 判定；课程不可选不等于学生完全没有个人兴趣，应分别显示潜在偏好和不可提交原因。
- 每时点计算并保存四门课程**完整排名**、各维度贡献、加成项、合计、未解问题、评分版本，保证所有变化可在不调用模型的情况下复算。

### 5.3 防泄露实现：不是只删掉一个 `score` 字段

必须有物理/代码层面的双投影：

```text
WorldState ──> AgentViewBuilder(agent_id, event_time)
           └─> ResearchObserverViewBuilder(run_id, event_time)

AgentViewBuilder:        只含该学生可见事实、私人经历、已读消息、
                         自己的意向/疑问、合法行动选项
ResearchObserverView:   评分、完整排名、分项、全部真实存储、审计信息
```

明确黑名单（永不进入任何 Agent 调用）：`observer_scores`, `observer_rankings`, `top_scored_course`, `score_breakdown`, `weighted_contributions`, `best_recommended_course`, `global_course_truth_not_accessed`, `other_agents_private_position`, `unread_message_body`, `internal_control_group_label`。实际实现应使用**允许字段白名单**，不是仅依靠从大型对象中删除这些键。

在模型请求**序列化后的完整原文**里做泄露单元测试，包括 nested metadata、function/tool result、历史摘要和系统 prompt；测试特殊情况：观察者第一名与本人首选冲突、更新后第一名变化、最终提交、追问、访谈。若模型调用能看到被禁止内容，整个运行 `invalid_due_to_observer_leak=true`，不计正式研究结果。

### 5.4 评分与自述不一致时怎么处理

按状态同时保存：

1. `student_initial_preference`（本人初选与理由，观察者评分不可见）；
2. `observer_ranking`（程序自己计算的四课排序和分项）；
3. `student_current_preference`（后续自述、理由、疑问、确定性）；
4. `submitted_decision`（实际已提交/主动暂缓/主动保留/未被询问/模型失败）；
5. `difference_audit`（差异存在吗、可能原因与证据是否充分）。

**不同不是错误**：Emma 自己选择 Intelligent Systems，Python 评为 Software Design 第一，可以是重要的研究观察；但如果 Emma 说“我读到了某人私信”而事件库里没有这件事，必须标 `unsupported_explanation`。如果分项计算与公开显示不一致，必须标工程错误。绝不能为了消除偏差而替换学生的首选、篡改权重、给模型看程序首选。

---

## 6. 一次完整主模拟的实际运行生命周期

### 6.1 开始之前：冻结运行配置

创建不可变 `RunManifest`：`protocol_version`, `code_commit`, `config_hash`, `prompt_hashes`, `model_id+revision+quantization`, `backend_version`, `generation_parameters`, `scenario_id/hash`, `questionnaire_aggregate_version`, `student_population_seed`, `social_graph_seed`, `initial_material_seed`, `contact_schedule_seed`, `channel_schedule_seed`, `llm_sampling_policy`, `time_window`, `run_kind`, `conditions`, `budget_limits`, `hardware_job_id`。除真实运行结束态外，输入在开场前冻结。

**建议新协议版本**：从现有 `fmp-peer-choice-1` 演进到新的 `fmp-process-2`（正式名称可由仓库现有版本注册规则决定）。凡是仍给学生展示评分、无环境接触、两种条件没冻结同一开场的旧包，都不能标成新协议结果。

### 6.2 运行步骤与完成证明

| 步骤 | 程序动作 | Agent 可见/可做 | 保存与验收 |
|---|---|---|---|
| **S0 场景初始化** | 冻结课程、官方事实、历史资料、Agent Profile、关系图、个人可用时段、来源分布 | 尚未交流 | manifest、来源/版本/权限、初始随机状态 |
| **S1 私人初选** | 为每人构造只含自身可见材料的视图 | 英语自述首选（可空）、理由、疑问、置信度 | 每份原始输出、个人起点、Python观察者分数单独入库 |
| **S2 冻结 `t0`** | 保存所有人完整私人状态、公开环境、所有随机流、待办队列与既往观察 | 不收到其他人的开场私语 | `t0_snapshot_hash`，后续自然/隔离共用 |
| **S3 开放决策窗口** | 外部时间、资料、群与联系人规则生效；加入个人行动/接触/阅读机会 | 主动查资料、联系、偶遇、看群或沉默 | 机会、选项、执行/未执行、来源时间 |
| **S4 对话/信息传播** | 严格投递、阅读、回应、转述和去重 | 只知道真正说出且已读内容；多轮自主回应 | 消息、每收件人的读回执、claim/source链 |
| **S5 认知与意向演化** | 经 `appraise` 更新部分判断、疑问与计划；观察者独立重新算分 | 接受/质疑/核实/维持/改选/暂缓 | 前后信念、原话引用、学生自述、观察者分项变化 |
| **S6 截止** | 提醒、保存合法提交、主动暂缓、保留或真实缺失 | 可以提交或不提交 | 截止时点状态，未完成原因，不能替人提交 |
| **S7 导出与回放** | 封存 SQLite/JSONL、生成验证摘要、复制到 viewer | 不再产生在场决策 | 研究包、指标、时间轴、可追溯 Profile 与证据 |

在 S3–S5 之间可以任意次往返，取决于真实事件、个人状态与预算；**没有每人必须走一次“发消息→被影响→改选”的固定链**。

### 6.3 截止状态必须清楚区分

- `committed(course_id)`：确实执行且合法的提交；
- `deferred_by_student`：本人明确暂缓；
- `retained_without_submission`：本人表达保留原判断，但无正式提交；
- `undecided_by_student`：明确未决定；
- `not_asked`：调度故障或实验缺项而根本没被询问；
- `asked_no_valid_response`：已询问但模型失败、无合法回应；
- `budget_exhausted` / `time_expired`：技术预算或窗口截止中断；
- `run_incomplete`：作业中止或未成功封存。

不要把任何非提交状态自动写成已提交，也不能因为程序评分有第一名就代替学生选课。允许数据中出现0条消息和全部维持现有首选；这不使工程失败，前提是调度正确、机会真实、模型失败与自然沉默分开。

---

## 7. 正式实验设计：完整过程优先

### 7.1 运行环境严格划分

| 环境 | 模型 | 用途 | 规模/状态 |
|---|---|---|---|
| 本地 Mac | Ollama `Qwen3:8b`（当前记录 Q4_K_M） | mock 通过后的开场、2人对话、4–6人小型行为/证据验证、渲染与回放 | **不跑20–30人完整正式网络**；本地结果只作为开发/接口验证 |
| HPC GPU | vLLM `Qwen3-14B-AWQ`（已部署路径先核查） | **20–30人主网络完整14天自然模拟、隔离配对、独立重复、敏感性** | 正式主结果全部来自同协议、同14B版本的独立运行 |
| HPC 扩展 | 同一固定模型/不同新模型单独版本化 | 74人扩展性能或能力检验；必要时更多网络重复 | 不是因74份问卷而必须做74学生、也不与20人混算独立样本 |

**本地和 HPC 必须使用同一个 Python 仿真内核、事件协议与 schema，只替换 LLM backend/运行基础设施**。不同量化、模型、推理后端、采样设置要分别记录。不要用本地 8B 产生正式研究对话后与14B对话混合当“同条件”。

### 7.2 主实验 A：自然选课决策过程（primary）

- 20–30 个合成学生、四门课程、一套冻结的公开材料与历史来源、合成关系图、可配置14模拟日。
- 允许**主动联系 + 偶然接触 + 群/私信阅读**，且无固定剧情、无最低消息要求。完整保存每人的私人初选、行为机会、真实沟通、信念评价、意向与结果。
- 输出重点：个人初选的理由与未决项、哪些接触机会被利用、主动/被动的信息路径、接受与质疑、信息未传播原因、判断变化与维持的链条，而不是“有多少人改了第一名”。
- 自然模拟如果不发生交流，如实记录，并根据执行审计讨论“在本模型与参数下未出现交流”；不得对“社会影响是否存在”作现实结论。

### 7.3 主实验 B：自然交流 vs 独立选课（paired comparison）

**唯一主要操纵：`peer_communication_enabled`。**

1. 先运行 S0–S2，获得**所有学生共同的一份冻结 t0 快照**；自然组/隔离组克隆同一个快照，不重新生成初选、画像或历史已知意向。
2. 两组保持同课程、已存在的私有经历、既往见过朋友的旧意向及时间、公开资料发布规则、合法课程、时间窗、评分规则、个人特征和冻结外部事件表。
3. 自然组允许 t0 后新 peer messages；独立组禁止同伴渠道的新消息与现场交流，但**仍允许个人阅读公开资料、私人复查、等待和提交**。旧的已知意向在两组按相同时间规则过期。
4. 为避免随机流互相影响：分开 `exogenous_schedule_rng`、`social_contact_rng`、`agent_policy_rng` 等随机源；同一外部官方资料按同一时间表应用。自然组产生的后续消息改变行为是预期差异，不得借“保持同随机数”强行同步一切模型输出。
5. 隔离组的原本可生成社交机会应记录 `suppressed_by_condition` 供审计，但不能让这些被禁用的机会凭空变成额外自行查证调用。报告两组后续模型调用数与可用行动差异。
6. 每个 `(network_seed, t0_snapshot_hash)` 形成一对完整实验。只完成一对是探索案例；要谈条件差异的稳定性，应尽资源允许执行多个独立网络配对（建议先以**不少于3个独立网络配对**作为计划下限，但实际重复数由HPC可用性与成本决定，不能声称已有统计功效）。

### 7.4 辅助实验 C：社会接触强度敏感性

冻结课程、画像分布、机会生成函数和记录规则，改变**环境机会率**三个预注册档，例如 `low=0.5×`、`baseline=1×`、`high=2×`，并让这些参数在 manifest 中可复现。目标是回答“研究现象对研究者设定的接触频率有多敏感”，不是选“能聊最多”的参数。报告每档：实际接触机会数、被利用机会、独立交流对象、非选课话题占比、有效信息主张、评价及判断变化，同时报告模型调用成本。若预算不足，可作为优先级低于主配对的有限实验，但功能必须在最终交付中支持。

### 7.5 辅助实验 D：同一快照的受控信息暴露

沿用当前主方案批准的四组素材（单独标 **controlled_exposure**，不可混入自然发言率）：

1. `no_exposure`：无同伴消息；
2. `choice_only`：只看某学生表达的选择；
3. `choice_plus_reason`：同一选择附带来源人物自己的理由；
4. `neutral_message`：同一发送者发送长度相近但不含选课信息的普通近况。

同一接收者、发送者身份、场景、时点、非社交输入和冻结信念一致；四支只改实际展示内容。研究者合成文本须标 `researcher_synthetic`；若取自真实模拟发言，标 `recorded_simulation` 并附 source ID。②③不同长度是已知混杂因素，要诚实报告。该实验可检查“知道选择”与“获得理由”对**指定材料下的反应**，不能估计自然主动分享概率或现实学生因果效应。正式结果优先在 HPC 14B 做；8B 小例只用于检查接口。

### 7.6 论文需要能报告的指标（必须有明确分母和缺失口径）

| 过程阶段 | 指标 | 分母/口径 | 典型误区 |
|---|---|---|---|
| 私人初选 | 有明确首选、没有首选、有疑问、有多个备选的人数；初选理由类别 | 成功完成且未泄露评分的私人开场 Agent | 不把程序排名当学生首选 |
| 机会层 | 接触机会、主动发送机会、群/私信检查机会、机会未使用原因 | 相应**实际生成且有效**的机会 | 不把“未获机会”写成“不愿交流” |
| 发送者 | 表达选择、分享理由、提问、转述的独立学生数 | 至少一次可合法发送且有合法对象的独立学生，动作类型可重叠 | 发送并不等于收到反馈 |
| 接收者 | delivered/read/appraised 的消息–收件人对，独立接收者 | 分别报目标受众、实际送达、实际阅读和可评价主张的人数 | 不把群成员全算已读 |
| 对话 | 选课话题的相遇、回合数、追问、拒答、结束状态、触顶比例 | 实际发生的接触/已开始会话分开 | 0句相遇不是1次会话 |
| 信源 | firsthand/retold/rumor 等接受、质疑、部分接受、未处理 | 实际已阅读且存在该类可评价主张的消息–接收者或 claim–recipient 对 | 同根转述不得当独立证据 |
| 信念 | 哪项判断改变、确定性变化、原话可追溯比例 | 具可比较 before/after 的相关状态；另列技术缺失 | 变化先后不等于单条消息造成 |
| 选课结果 | 首选维持但信念变化、改选、继续核实、暂缓、已提交、未作答 | 有成对状态的 Agent；截止另报所有 eligible Agent | 不能只报改选率 |
| 复现 | 评分复算成功、权限验证成功、回放一致、解析错误、模型请求成本 | 有相应检查项的记录 / 全部调用，失败分开 | 程序错误不当作真实沉默 |

**统计要求**：网络内 Agent、事件、消息高度相关，不能当独立样本。将每个独立网络的汇总值作为主分析单位；汇总组间差异用配对网络差，必要时给范围或在网络层不确定性区间，样本太少时只作探索性描述。报告真实完成网络数、缺失与失败、事先确定的轨迹案例选取规则；不要只挑最会聊天的学生作为“典型”。

### 7.7 预先规定的案例选取策略（没有案例就报告不存在）

- Case A：接收一条有来源的信息，并发生**分项认知改变而首选不变**；
- Case B：信息被质疑或部分接受、并有可追溯的追问/核实；
- Case C：自发主动分享选择及理由，接收者在不同个人目标下作不同评价；
- Case D：有合法交流机会但选择沉默，或只有阅读但没有发言；
- Case E：发送了消息但未读/到期、转述走样、旧意向过期；
- Case F：若发生首选改变，展示完整的其他输入与时间链；若没有发生，不可伪造案例。

每个案例要显示 run ID、protocol、所有事件 ID、时间、参与者、原话片段、实际读时间、信念前后、私人意向前后、观察者 Python 分项对照、其他可能混杂输入及**证据支持程度**；引用存在不等于因果已证实。

---
## 8. 数据契约与软件架构：工程实现必须可执行、可回放

### 8.1 架构分层（复用现有 Python + SQLite + 前端，不改技术栈）

```text
Versioned Scenario & Survey Aggregates
   ├── Courses / Official Documents / Source Records
   ├── Synthetic Agent Population / Directed Social Graph
   └── Exogenous Schedule / Access Controls
                       │
                       ▼
             Discrete Event Kernel
  time queue | trigger dedup | budget | RNG | checkpoint
                       │
       ┌───────────────┴───────────────────────┐
       ▼                                       ▼
 Student View Builder                  Research Observer
 (privacy whitelist)                   (never sent to LLM)
       │                                       │
       ▼                                       ├─ utility scores
 Qwen 8B / Qwen 14B                      ├─ ranking/contributions
 [initial / act / reply / appraise]       └─ audits/statistics
       │                                       │
       ▼                                       │
 Structured Action & Claim Validation ◄───────┘
       │
       ▼
 Event Store (append-only) + Snapshots + Source Graph
       │
       ├─ JSONL/SQLite Research Package
       ├─ Independent Replay / Integrity Validation
       ├─ Process Metrics / Paired Comparison
       └─ Web Viewer: Profiles / Timeline / Information Flow
                         / Decision Evolution / Evidence Inspector
```

**观察者层不能往左回流成学生建议。** 它只记录、审核、展示。Student View 的构建器必须有明确接口、单元测试和敏感信息白名单。

### 8.2 建议的模块责任（路径以仓库审计为准）

| 模块责任 | 现有可供检查的线索 | 最终行为 |
|---|---|---|
| `scenario` / population | `backend/interaction/natural.py`, `population.py` | 合成课程和经历、Agent Profile、社交图、版本化配置、问卷汇总输入；生成不得参考后来行为 |
| `state` / views | `backend/interaction/context.py`, `peer.py` | 六个状态域、`AgentViewBuilder`、`ObserverViewBuilder`、时点投影、只见已读消息 |
| `event_kernel` | `backend/interaction/runtime.py` | 确定性离散时间队列、外部日程、三种社交路径、幂等、断点恢复 |
| `conversation` / messaging | 现有 message/reply 相关逻辑；先检索实际路径 | direct/multicast/group/encounter、问答、read receipt、会话生命周期和来源链 |
| `llm_interface` | `backend/interaction/inference.py`, `interface.py` | 统一角色调用、结构化输出、原始请求与响应、重试、错误分类、8B/14B适配 |
| `observer_scoring` | `backend/interaction/population.py` 及旧评分函数 | 永远隐藏给 Agent 的可复算评分与完整排序 |
| `experiments` | `scripts/compare_pair.py` 与原有运行入口 | 冻结开场配对、自然网络、受控暴露、参数敏感性、manifest |
| `analytics` / `audit` | `scripts/peer_report.py`, `process_report.py`, `audit_sources.py` | 指标与分母、引用核对、失败原因、案例证据链、HPC性能 |
| `replay` | 旧 `viewer.sqlite` 与离线 HTML / frontend | 无模型读包与回放、不同运行比较、逐人状态与原话 |
| `deployment` | `scripts/interaction.slurm`, `interaction-transfer.sh` 等 | 白名单代码部署、提交与运行、结果取回、完整性验证 |

以上是**候选代码映射**，Codex 必须在第一步对实际仓库执行 import/reference/入口检查。确认旧模块可复用就迁移复用；不要只因为名称不同重造一个并行实现。

### 8.3 必需的核心表/对象

| 表/对象 | 主键 / 必需字段 | 说明 |
|---|---|---|
| `Run` | `run_id, protocol_version, config_hash, code_commit, scenario_hash, model_revision, run_kind, condition, network_seed, status` | 一个正式或测试运行，显式版本化 |
| `Agent` | `run_id, agent_id, profile_json, profile_origin_map` | 静态 Profile 和版本化合成来源 |
| `Course` | `run_id, course_id, official_fields_json, version` | 课程结构与硬约束 |
| `SourceRecord` | `source_id, root_source_id, course_id, dimension, source_type, academic_year, text, origin, access_scope` | 事实、历史经历、转述、来源界限 |
| `Relationship` | `src_agent, dst_agent, relation_type, strength, knows_background, channel_permission, origin` | 有向联系与认知范围 |
| `Event` | `event_id, run_id, simulated_at, sequence_id, type, actor, targets, trigger_id, status, payload` | 唯一不可变事件流，统一时间排序 |
| `ActionOpportunity` | `opportunity_id, agent_id, type, available_actions, legal_targets, trigger, opened_at, expired_at, used` | 能区分没机会与有机会没行动 |
| `Action` | `action_id, opportunity_id, proposed_action, executed_action, result, reason, llm_call_id` | 提议/执行/完成/失败分开 |
| `Conversation` | `conversation_id, channel, participants, start_at, end_at, utterance_cap, termination` | 支持同步/异步与0句话接触分离 |
| `Message` | `message_id, conversation_id, sender, channel, text, sent_at, reply_to, root_message_id` | 只保存确实生成的消息 |
| `MessageRecipient` | `message_id, recipient, delivered_at, read_at, read_event_id, permission` | 一条群消息多条读状态 |
| `Claim` | `claim_id, message_id_or_document_id, quote_span, dimension, assertion_type, root_source_id, academic_year, source_confidence` | 可检查的原话依据，混合消息拆项 |
| `BeliefUpdate` | `agent_id, course_id, dimension, before_json, after_json, stance, claim_ids, reason, appraised_at` | 接受/质疑/无变化均有记录 |
| `PrivatePosition` | `agent_id, time, preferred_course_or_null, alternatives, reason, confidence, questions, llm_call_id` | 私人开场和后续自述版本 |
| `ObserverScore` | `agent_id, time, course_id, eligibility, seven_dimensions, conditional, peer_adjustment, total, model_version` | **完全不进入 student view** |
| `Submission` | `agent_id, time, course_id_or_null, state, reason, eligibility_checked` | 正式提交与暂缓/未决分开 |
| `LLMCall` | `call_id, task, agent_id, model_id, backend, prompt_hash, serialized_request_hash, raw_output, parse_status, tokens, latency, retry_count, visible_source_ids` | 保护隐私的内部审计；不要把原始私人问卷带上HPC |
| `Snapshot` | `snapshot_id, agent_id, event_sequence, simulated_at, state_json, observer_json_ref, state_hash` | 任意两点可对比，研究者观察另引用 |
| `Checkpoint` | `run_id, queue_cursor, rng_state, outstanding_tasks, completed_event_ids, content_hash` | 恢复时不得重复投递/记分 |

可按实际旧 schema 合理拆分/合并表，但必须保留信息、权限、来源、时间和状态的一一对应关系。事件应 append-only；用户页“当前状态”来自保存的快照/事件折叠，不能重新叫 LLM 根据原话编造历史。

### 8.4 统一事件类型与状态转换

最低事件枚举：

```text
SELECTION_OPEN
DOCUMENT_AVAILABLE, DOCUMENT_UPDATED, DOCUMENT_REQUESTED, DOCUMENT_READ
INITIAL_PRIVATE_POSITION, INITIAL_SNAPSHOT_FROZEN
PERSONAL_CHECK_WINDOW, CONTACT_OPPORTUNITY, CONTACT_DECLINED
GROUP_CHECK_WINDOW, DM_CHECK_WINDOW
ACTION_OPPORTUNITY, ACTION_PROPOSED, ACTION_EXECUTED, ACTION_FAILED
CONVERSATION_STARTED, CONVERSATION_ENDED
MESSAGE_CREATED, MESSAGE_SENT, MESSAGE_DELIVERED, MESSAGE_READ
QUESTION_QUEUED, REPLY_SENT, QUESTION_RESOLVED, QUESTION_EXPIRED
CLAIM_EXTRACTED, CLAIM_APPRAISED, BELIEF_UPDATED
PRIVATE_RECONSIDERATION, OBSERVER_SCORE_RECOMPUTED
SUBMISSION_ATTEMPTED, COURSE_COMMITTED, DECISION_DEFERRED
DEADLINE_REMINDER, DEADLINE_REACHED
BUDGET_EXHAUSTED, ERROR_RECORDED, CHECKPOINT_WRITTEN, RUN_FINALIZED
```

不同事件中区分：`origin = official_environment | synthetic_contact | agent_action | model_output | researcher_intervention | system_failure`。`CONTACT_OPPORTUNITY` 是环境合成，并不是 Agent 已经交流；`MESSAGE_SENT` 才能形成可传递的真实文本。`CLAIM_APPRAISED` 不等于一定发生 `BELIEF_UPDATED`，无变化也可保存评价事件。

### 8.5 `RunManifest` 最小示例（仅 schema 示意）

```json
{
  "protocol_version": "fmp-process-2",
  "run_kind": "natural_main",
  "condition": "peer_enabled",
  "scenario_id": "four-courses-synthetic-v1",
  "num_agents": 24,
  "selection_window_days": 14,
  "model": {
    "name": "Qwen3-14B-AWQ",
    "backend": "vllm",
    "revision": "RECORD_ACTUAL_REVISION",
    "sampling": {"temperature": 0.2, "seed_policy": "logged"}
  },
  "privacy_contract": {"observer_scores_visible_to_agents": false},
  "seeds": {
    "population": 1101,
    "network": 1102,
    "source_distribution": 1103,
    "contact_schedule": 1104,
    "individual_schedule": 1105
  },
  "experimental_parameters": {
    "contact_rate_multiplier": 1.0,
    "max_utterances_per_encounter": 6,
    "active_action_budget_per_agent": "RECORD_ACTUAL_CONFIGURATION"
  },
  "code_commit": "RECORD_ACTUAL_GIT_COMMIT",
  "scenario_hash": "RECORD_ACTUAL_HASH",
  "prompt_hashes": "RECORD_ACTUAL_HASHES"
}
```

示例中的24人、14天、0.2温度、随机种子为**配置格式示例**，不是已有实验或建议跳过实测成本。Codex 实际按 `config`、模型支持情况与HPC试运行确定合法参数，并记录而非写死在分析脚本里。

### 8.6 完整的一条事件链示例（工程测试 fixture，绝不当研究结果）

```text
Day 0 09:00  INITIAL_PRIVATE_POSITION   Emma 自述倾向 Intelligent Systems
Day 0 09:01  OBSERVER_SCORE_RECOMPUTED   程序另存 Software Design #1，Emma 不可见
Day 2 13:00  CONTACT_OPPORTUNITY        Emma 与 James 有交谈机会
Day 2 13:01  MESSAGE_SENT               James 自己说出了选择和作品理由
Day 2 13:01  MESSAGE_DELIVERED/READ     同步听到，Emma获得实际引用权限
Day 2 13:02  CLAIM_APPRAISED            Emma 接受“James想积累作品”
Day 2 13:03  BELIEF_UPDATED?            可能没有课程信念变化，仅记了解 James 理由
Day 2 13:03  PRIVATE_RECONSIDERATION    Emma 仍倾向 Intelligent Systems
Day 14       DEADLINE_REACHED           Emma 明确提交或暂缓（按模型真实结果）
```

所有 event_id、原话、claim span、前后状态、当前已读证据必须可查询；若上例中 Emma 的偏好从未变化，则**不要**为展示曲线硬造一个课程评分变化。

### 8.7 快照、导出、导入和恢复

- 一次运行有自己的 SQLite 库和不可变 manifest，不与历史结果写同一活动数据库；输出建议：`manifest.json`, `scenario.json`, `agents.json`, `relationships.json`, `sources.json`, `events.jsonl`, `messages.jsonl`, `snapshots.jsonl`, `observer_scores.jsonl`, `metrics.json`, `validation.json`, `checkpoint.json`，必要时原 SQLite 作为权威容器。
- JSONL 保存 ID/顺序，文件和整体包各有 SHA256；Run ID 贯穿模型请求、HPC输出、可视化和分析。
- 恢复要保存待答问题、未读消息、随机状态、LLM请求缓存/已核验响应、budget、下个事件游标。重放不重新推理；同一完成包导入两次不产生双倍统计。
- 导入旧包缺 `read_at`、来源或观察者分数时显示 `legacy/missing`，不能填假值；旧协议不可与新结果混算。
- 独立模型运行在场发生的 `appraise` 与**事后 Inspector 访谈**必须分开；事后额外的 Qwen 解释标记 `posthoc`, 不得回写正式 Agent 历史。

---

## 9. 前端可视化必须可操作、且完全基于真实保存记录

前端沿用当前英文界面、已有 `Students` 与 `Information flow` 和离线 viewer，必要时重构组件，但避免创建第二套不兼容页面。主要是**研究观察界面**，不是给模拟 Agent 使用的终端；这里的 Observer Score 可以显示。

### 9.1 Overview / Simulation Timeline

- 运行切换：`run_id`, `protocol`, `natural/isolation/controlled`, `model`, `seed`, `status`, `start/end time`。HPC、8B测试、旧20人原型、2000+老实验绝不默认混合。
- 真实模拟时钟：Day、事件排序、环境资料发布日期、接触机会、实际消息、实际阅读、信念更新、等待、截止；某天无事件也可显示“没有发生相关事件”，而不是模拟剧情。
- 核心指标（点击看明细）：人数、公开资料数、接触机会、真实发言、消息/投递/阅读、活跃和沉默人数、疑问已解决/未解决、判断变化、提交/暂缓、运行错误、模型调用和耗时。
- 面向科研：对任何比率 hover/click 显示**分子、分母、去重单位、筛选条件**，小样本和缺失时正确显示 `N/A`。

### 9.2 Student Profiles / Agent Details（优先级最高）

必须达到 §3.2 的 Profile 样张，包括：

- Agent 列表可搜索姓名、目标优先级、年级、活跃度、自己目前首选、是否未决、实际联系人数量；点击进入独立详情。
- 头部：英文名、年级、专业、背景说明、当前模拟时刻、稳定性格/目标标签（标签不等于固定行为）。
- `Personal Profile`：兴趣、职业、GPA、风险、时间余量、考核偏好、个人经历及每条 Profile 字段来源。
- `Current Course Rankings — Observer Only`：四门完整**动态排序 + 数值 + 横向条**，每门可展开七维贡献、条件补偿、同伴收益、硬约束/未知值、分数来源版本；不同学生之间的分数含义和归一化方式明确、不得各自任意缩放后误导比较。
- `Her/His Own Preference`：与程序第一名**并列但分离**，展示本人自己的首选、替代课、原话理由、疑问、置信度和 `commitment_status`；若学生没给答案显示空/未决，不能显示程序猜测值。
- `Knowledge & Social Context`：已见官方资料、未见资料提示、独立根来源、与同伴关系、事前知道的联系人背景、旧意向的观察时间、已读/未读群与私信（观察者可区分，学生 Agent 不提前可见）。
- `Profile → Experiences → Changes in Judgement → Course Choice`：时间轴回放；选 Day0 与 DayN 显示每个维度数值、未知状态、主观理由、分数与证据的 before/after；若分数没有变化也要显示。
- `Open Evidence`：点某句话定位发送者、时间、原文、阅读时刻与评价，显示对应原始 source/claim 及是否有其他消息同时进入。

### 9.3 Information Flow / Information Diffusion

- 网络节点是实际 Agent，节点可展开 Profile；边代表**真实**交流/阅读，可根据私信、组播、群和相遇筛选；关系图的“可联系边”需与“已发生消息边”视觉区分。
- 对群消息用一个原始消息节点或广播事件，不画成所有成员都已读；每人分别有 delivered/read/appraised 状态。
- 单条消息追踪：`available audience → delivered → read → appraised → follow-up → judgement changes`；各阶段写明按独立用户/消息-接收者/claim-接收者哪个口径。
- `Source graph` 追根：原始来源、哪句话转述、哪位学生读到、内容是否走样、重复同根是否去重；不能把同一传闻被讲三遍显示成三份独立支持。
- 网络和时间轴均可点击弹出原文，不允许前端用虚构占位消息填满正式结果。没有消息时展示“0 actual messages”，仍可看接触机会与调度情况。

### 9.4 Decision Evolution（结果不是只看改选）

- 一名 Agent 的四门课程动态得分线/柱形时间比较、学生自述首选的时序、疑问状态、已见信息事件及 `commitment_status`。
- 重点分类：`belief_changed_preference_same`, `preference_changed`, `question_resolved_preference_same`, `question_unresolved`, `accepted_but_not_applicable`, `appraised_without_change`, `unexposed`, `technical_missing`。
- 能打开自然/隔离**相同 Agent**的配对比较：起点一致，后续各自接受/查阅/行动及想法如何分叉；不要默认写“社交导致了改选”。
- Python 得分变化与本人自述理由分列，观察者能看到但模型从不见到。

### 9.5 Evidence Inspector / Conversation Replay

- 以 `conversation_id` 或 `claim_id` 打开一条交流：左右可见参与者、关系、消息逐句、发送投递阅读时刻、所引文本、部分接受/质疑、独立后续行为。
- 提供“当时本人已知什么”视图，不显示未读私信正文；研究者管理员另可对比全局存储但明显标记“observer-only”。
- 看到 `source supported?` 的自动检查与人工审阅状态：`valid_id`, `visible_in_time`, `semantic_support_review`, `causal_attribution_limit`。
- 可以查询零消息的学生：是否有联系人、多少合法发送机会、遇到几次同学、有没有未读、等待理由是否未知、有没有模型错误。
- 事后生成解释时必须使用冻结快照、标 `posthoc`; 模型回答只是解释补充，不能替代原始证据。

### 9.6 Experiments / Results / Export

- 选择网络 seed 和配对组，显示同 t0 hash、实际完成数、不同条件消息/判断/截止及资源对照；缺组或中断时显示不完整。
- 导出含分母的 CSV/JSON、单 Agent 全事件、案例原文和截图友好的研究图表；所有图的数据可追踪到快照/事件 ID。
- 可展示模块是否真实运行：`MOCK`, `LOCAL_8B_TEST`, `HPC_14B_PILOT`, `HPC_14B_MAIN`, `CONTROLLED_EXPOSURE`，不误导评审。
- 可视化测试必须至少覆盖 §3.2 的 Profile 卡片、群消息已投递未读、同伴消息被质疑、没有改选但有判断变化、完全零消息、同一 t0 配对和不同协议不可混算。

---

## 10. HPC 14B 与本地 8B 的实际运行协议

### 10.1 技术选择固定

- **Python 后端**执行同一研究逻辑；SQLite/JSONL 保存源数据；现有前端/离线 HTML 做回放。
- **本地**：Ollama 上的 Qwen3:8b（现有记录 Q4_K_M），用于离线契约测试后 2–6 名学生短任务、边界测试、页面验证，不承担正式20–30人完整网络。
- **HPC**：复用已存在的 vLLM + `Qwen3-14B-AWQ`，以 Slurm GPU 作业启动，模型只在计算节点服务当前作业；**20–30人全程模拟及正式配对实验都在HPC跑**。
- 如现有 GPU 型号、分区、vLLM 版本或模型 revision 不一致，应先记录实际环境并验证，再选择明确可运行的资源；切换模型/后端要新版本新 run_id，不能未经允许掺入现有正式结果。

### 10.2 运行顺序（这些是工程门禁，不是拆分交付版本）

1. 只读审计仓库、当前HPC分区/路径/作业/模型文件；保留已有运行状态。
2. 纯 mock 模型覆盖数据库/权限/调度/会话/复现；无须GPU。
3. 本地 8B 的2人及4–6人短验证：私人初选不泄露评分、多轮可结束、可查看但不强制发送、来自已读原话的评价、最终提交与未决均可运行。测试运行不是自然规律证据。
4. HPC 14B 小型真实模型 pilot：检查在 GPU 上 schema、token、错误、吞吐和实际触发机制；先用真实小规模确定计算预算/运行时间，不推定旧HPC 68分钟能代表新版。
5. **HPC 14B 20–30人完整自然模拟**：14模拟日、源数据全链、结束封存、回传本地viewer。
6. **HPC 14B 自然/隔离配对**：从同一个私人初选快照分支；逐对检查差异与独立网络重复。
7. HPC 敏感性/受控暴露（预算允许时运行；完整代码与协议必须实现且 mock 可验收）。
8. 研究报告/图表以真实完成的run包生成；未运行的部分保留 `NOT RUN` 和可执行命令，不得只因入口存在而说做完实验。

### 10.3 Slurm/存储与资源安全

既有历史资料提到类似路径 `/gpfs/work/int/zhiruifan20/fmp/`、旧环境/模型目录和 `scripts/interaction.slurm` / `interaction-transfer.sh`。这些是**审计线索，不是新的硬编码保证**；Codex 应只读确认现行账号、项目配额、计算分区、模型实际路径、GPU类型、正在运行的作业和用量。历史模板 `sat3090` 和历史作业 `gpudebug` 不代表未来必然可用。不要在登录节点擅自大文件下载/构建；若需下载而校方批准节点未知，先记录阻塞并保留现有可用模型。

- Slurm 脚本从配置读取人数、协议、seed、模型、资源要求、运行类别；脚本必须把 GPU、实际模型 revision、vLLM/Python版本、作业号、退出码、队列和GPU推理时间写 manifest。
- 模型服务器 readiness 检查、超时与重试有日志；大模型多 Agent 请求可批次推理，但**严格保持同一会话的因果先后**、个人视图权限和事件时序。
- 中间作业保存 `.work/<run-id>` 并周期性 checkpoint，只有哈希通过、状态一致才发布 stable run 包；中断保留可诊断文件且标 `INCOMPLETE`。
- 部署使用白名单目录和代码哈希，禁止把真人逐行原始问卷、可识别自由文本、SSH 私钥、API token 等传到 HPC。
- 从HPC `fetch` 只取指定完整 run 包，校验后导入本地 viewer；不要覆盖旧成功运行。
- 正式 20–30 人模拟所用时间、token 数、失败/重试、GPU 型号和显存必须实测；不报没有测到的性能。

### 10.4 必须提供的可运行命令（Codex 在执行后填写实值）

Codex 负责整理一个**唯一、标准、实际可运行** CLI，而不是照抄历史脚本假定参数存在。最少覆盖以下命令功能：

```text
help / inspect-current-project
validate-scenario / validate-survey-aggregate
mock-tests / local-8b-smoke
hpc-deploy / hpc-pilot / hpc-natural / hpc-isolation / hpc-paired
hpc-contact-sensitivity / hpc-controlled-exposure
hpc-fetch / validate-run / import-run / replay-run
export-process-report / export-network-comparison / open-viewer
```

在 `README` 写**验证过的实际参数**、成功执行后的真实输出目录和运行方式。本文的命令名称是**功能契约**，不是假称目前仓库已经有这些 CLI。按现有CLI惯例合理命名，但不要同时保留多个能意外执行旧研究的默认入口。

---
## 11. 旧代码、旧研究方案、问卷和 HPC 文件：先备份，后迁移，最后清理

### 11.1 要达到的最终状态

**活跃仓库只保留支撑本次“选课决策过程模拟”的一条主流程。** 旧推荐系统、只看改选/最终分布的2000+对话任务、过期 prompt/运行入口、重复的分析脚本和失效问卷生成文件，不能再影响新运行、默认页面或实验指标；历史资料仍可被追溯，必要时复现，但必须从显式归档入口访问。

Codex **不要直接认为旧 `backend/formal`、`backend/research`、`backend/interaction` 哪个整个目录都能删**；需要检查每个函数的当前调用与导入路径、前端依赖、单测覆盖、Slurm脚本和数据迁移，再决定保留/抽取/归档/删除。用户要求“移除不需要的文件和代码”，含义是**从当前活跃系统中彻底移出**，不是销毁无法恢复的科研证据。

### 11.2 审计范围（本地 + HPC）

**本地必须列举**：

- 当前 Git 分支/commit、未提交变更、未追踪文件、当前可执行入口、依赖图、运行数据库、前端路由与组件、测试目录及 README。
- 当前 `backend/interaction/` 相关 `peer.py`, `runtime.py`, `natural.py`, `context.py`, `population.py`, `interface.py`, `inference.py`，以及实际存在的其他模块。
- `backend/research/`, `backend/formal/` 的旧流程（若存在），两千多次旧HPC对话实验、仅关注改选/结果分布的分析与脚本、旧的 A/B/C 方法诊断、旧 20人两轮原型。
- 问卷版本、导出、清洗、统计与自由文本；明确当前冻结的74份来源，历史97份重叠未知的事实；不要把原始逐行问卷随源代码发送到 HPC。
- `scripts/peer_report.py`, `scripts/process_report.py`, `audit_sources.py`, `compare_pair.py`, `interaction.slurm`, `interaction-transfer.sh`，前端 `Students`、`Information flow`、viewer 与启动脚本的真正依赖。
- 早期生成的 CSV/SQLite/JSON/HTML/日志及大型模型缓存，标记能否重建、是否被论文引用、是否在活跃读取路径。

**HPC 必须只读列举**：实际模型及 env，Slurm 当前/历史作业、活跃部署目录、仍需要的依赖文件、项目存储及 GPFS 配额、旧实验结果与归档、正在被别人或其它作业引用的共享文件。不得停止运行中的任务或清理共享环境/权重而未确认安全。

### 11.3 可恢复清理的强制顺序

1. **冻结现场**：记录 `git status --porcelain`, `git log`, 当前分支/commit，列出现有运行包及校验清单。若未提交变更，保留工作内容后再建立可恢复备份；不得 `git reset --hard`、`git clean -fdx` 清空用户文件。
2. **备份代码**：创建描述明确的本地 Git 提交与 tag（例如 `pre-fmp-process-rebuild-2026-11-28`；名称与实际日期/现有tag冲突时调整）。校验可从该tag恢复，不要仅说“已备份”。
3. **备份非 Git 资产**：大 SQLite、日志、问卷、模型/缓存、HPC运行包、用户自由文本等分别在有权限的归档位置保存含路径、大小、SHA256的清单；原始个人数据按伦理和权限保留，不随意搬进开放仓库或公开下载区。
4. **生成四分类台账**：`keep/reuse`、`modify/migrate`、`archive`、`delete_after_verification`，逐个目录列所有者、被谁调用、保留/移除理由、备份位置、删除后的恢复办法。先提交审计清单，再执行高风险动作。
5. **建立唯一新版运行路径**：一个主协议 registry、一个默认 CLI/配置入口、一套事件 schema、一个正式包格式。旧代码从 import path、CLI、前端默认路由、自动扫描、HPC白名单、测试自动发现的活跃路径退出。归档库不要仍被自动依赖导入。
6. **迁移复用**：只保留实际需要的 Python 评分、事件存储、权限、消息、模型适配、HPC transfer、回放及 UI 组件；删除失效的临时提示词和被替代的重复实现。修改旧逻辑时保留可迁移的数据读取规则，但不要把老包字段假造为新包。
7. **清理归档**：删除活跃目录中已备份、无依赖的旧副本；论文/伦理保留材料可归档但不得默认参与新实验；HPC 先创建独立新版部署白名单与结果目录，再清除经核实不用的项目副本。
8. **完整回归验收**：重新运行测试、前端构建、mock E2E、本地8B smoke、viewer导入及旧/新运行隔离，确认运行入口不会调用废弃方案。报告实际删除/移动清单与恢复命令。

### 11.4 明确的“保留 vs 退出”原则

| 保留/迁移至活跃系统 | 退出活跃系统或归档 |
|---|---|
| 课程硬约束、可复算Python评分（仅研究者）、五/六层Agent状态与私人初选 | 给学生模型看 Python 排名并要求解释程序首选的旧流程 |
| 现有 Qwen/vLLM 接口、消息投递/已读、回复、事件队列、快照、viewer | 只按最终课程是否改变做批量统计的旧主实验脚本 |
| 问卷冻结汇总输入、合成画像生成、资料与来源权限 | 未核实版本的旧问卷默认导入、混合74与97份分母的脚本 |
| English Students/Profile、Information Flow、Timeline 组件 | 硬编码演示数据当实际运行、旧前端过时路由/独立viewer副本 |
| 本地与HPC同协议部署脚本、正式模型配置、研究导出 | 2000+旧HPC对话任务入口、D1–D4接口诊断默认入口（可归档留历史） |
| 合成运行包、证据链及当前可引用的历史证明材料 | 无依赖的临时输出、过期缓存、重复build与过时依赖 |

**重要**：旧的 2000+ 实验数据/文档本身具有研究过程追溯价值，不能因为方法废弃就不留备份；删除的是活跃执行和重复副本，正式原始记录按保存要求归档。对于未经确认可删除的原始数据、共享HPC文件、模型权重和他人文件，宁可保持现状并列阻塞，绝不擅自损坏。

### 11.5 交付清理报告格式（Codex必须填）

```text
path | current_references | classification | action | reason
     | git_tag_or_archive | sha256_if_binary | recovery_step

active_entrypoint_before -> active_entrypoint_after
active_imports_before -> active_imports_after
legacy_results_in_default_viewer_before -> after (must be 0)
questionnaire_default_version_before -> after
hpc_deploy_whitelist_before -> after
repeated_old_protocol_autoload_after (must be false)
```

---

## 12. 全量测试与质量验收（不可只报“测试通过”）

### 12.1 核心契约和权限测试

| # | 测试场景 | 必须断言 |
|---|---|---|
| T01 | 同一冻结课程、Profile、随机种子 | 初始化状态与公开事实哈希稳定；不偷看未来事件 |
| T02 | 私人初选与观察者第一名冲突 | LLM 完整请求（含工具结果、摘要、schema提示）没有任何观察者分数或排名，仍保留本人的原话 |
| T03 | 后续主动行动和最终提交 | 全程不向 Student View 泄露 observer score，尤其避免旧 `appraise` 路径复活 |
| T04 | 课程卡随机展示顺序 | 同一 Agent 在配对两组保持同序，不固定 Data Practice 第一；课程选项标签与ID对应 |
| T05 | 旧 Profile 给定疑问、自述的新疑问不同 | 两者分别保存，来源和更新历史可复查，后者不覆盖前者原值 |
| T06 | 官方手册已可访问但未查 | Agent 只知道“可查及概述”，不知道手册未读正文 |
| T07 | 手册已读且版本不变 | 不再反复作为“新材料”供模型查阅，可继续引用旧证据 |
| T08 | 一条私信只给 Emma | 第三人、群成员、无权限读者都看不到正文、claim、摘要 |
| T09 | 群消息可访问但尚未读 | `read_at=null` 时该 Agent 不引用、不评价、不改变 peer utility |
| T10 | multicast 同一原消息多接收者 | 一条原始 Message、多条独立 recipient delivered/read 记录 |
| T11 | 某 Agent 私下改变首选未告诉任何人 | 其他人仍保留自己先前知道的旧意向，不可透视对方实时状态 |
| T12 | 同根来源经多人转述 | 来源链可追溯且去重，不能当多份独立 firsthand |
| T13 | “有人以前修过课” | 可知道修课背景，但没有透露其未表达的课程评价 |
| T14 | 来源去年、课程本学期新版 | 保留学年与适用条件，不能自动将历史经验改写成当期官方事实 |

### 12.2 社交机会、会话和调度测试

| # | 测试场景 | 必须断言 |
|---|---|---|
| T15 | 两人有关系但时间不重合 | 不产生合法相遇机会；不能对话 |
| T16 | 有接触机会但无人开口 | 记录 `CONTACT_OPPORTUNITY`、无消息，沉默合法 |
| T17 | 有接触机会、有人说非选课内容 | 文本真实存在，话题类型正确，不制造课程主张/信念变化 |
| T18 | 一人开口、对方说“不知道” | 问题状态 `unknown`，不自动补出不存在的回答 |
| T19 | 两人多轮追问/质疑 | 顺序和 `reply_to` 正确，接收者不能引用未来的发言 |
| T20 | 6条发言上限 | 达上限 `cap_reached=true`，自然结束标记不得混淆 |
| T21 | 仅1句结束或主动不回应 | 合法结束；不会强行追加第二句 |
| T22 | 群检查窗口里没有新消息 | 不生成虚构群消息，也不将“看群”当已读新信息 |
| T23 | 个人主动发送消息 | 即使没有偶然相遇也能合法联系有权限对象 |
| T24 | 固定人未有联系人或未调度 | 统计能区分无联系人/没机会/选择沉默/接口失败 |
| T25 | `wait_hours/wait_days` 转绝对时间 | 整数合法、有边界、裁剪标识正确，不无限触发 |
| T26 | 重复触发ID、事件恢复 | 不重复投递、阅读、评分、发言或增加预算 |
| T27 | 预算耗尽/模型失败 | 不能被统计成自然选择等待；技术状态清楚 |

### 12.3 信念、评分和提交测试

| # | 测试场景 | 必须断言 |
|---|---|---|
| T28 | 同一消息包含教学好 + 工作量重 | 分成可独立评价主张，可只采纳其中一项 |
| T29 | 学生承认朋友有作品目标但自己仍选别的 | 记录“已理解他人理由、私人首选不变”，不是错误 |
| T30 | 未读消息或未公布资料 | 无该信息支持的信念变化，禁止引用 |
| T31 | 只用已有来源仍然变想法 | 标 `self_reflection`；不伪造传播因果 |
| T32 | Observer 正负方向/工作量维度 | 工作量增大不会因符号错误自动提高时间紧学生的效用 |
| T33 | 观察者评分复算 | 每课分项、条件、同行收益与总分/排名在允许误差内完全一致 |
| T34 | 硬约束不允许提交 | LLM可表达兴趣，但真正提交失败且留合法状态/原因 |
| T35 | 程序第一不同于私人首选和提交 | 三个字段独立保存，UI明显区分，LLM不知道评分 |
| T36 | 截止时主动暂缓/保留/无回复 | 均有不同状态，不会按 Python 第一名自动提交 |
| T37 | 引文ID正确但语义不支持 | 自动权限验证可过，语义审核会标 `unsupported_explanation` |

### 12.4 实验、回放和输出测试

| # | 测试场景 | 必须断言 |
|---|---|---|
| T38 | 自然/独立配对 | `t0_snapshot_hash` 逐字段相同，独立组 t0 之后没有同伴消息 |
| T39 | 隔离组仍能查 Handbook/提交 | 不因关闭同伴渠道失去私人查询和制度事件 |
| T40 | 共同外部事件、独立随机流 | 冻结公开资料时间一致；条件间随机调用顺序不会错误修改预设环境 |
| T41 | 低/中/高接触强度 | 实际参数与接触事件可回查，未据输出对话数重设参数 |
| T42 | 受控暴露四分支 | 只有指定处理变量不同，origin 标注，不能计入自然消息率 |
| T43 | 0消息/0改选完整运行 | 无报表除零、无UI假数据，信息流照实显示0 |
| T44 | 导入导出/回放两次 | 内容哈希/事件数量/得分完全一致，不调用 LLM |
| T45 | 时间过滤与未读状态 | Day N 查看不到 Day N+1 才读到的消息内容和信念 |
| T46 | 旧 run 包 | 标 `legacy/missing`，不会默认进入新协议分析或假补时间戳 |
| T47 | 研究指标 | 分母/分子/去重单位可点击查看，缺失或0分母显示 N/A |
| T48 | Profile UI | 头部、六域、四门条形动态分数、自述首选、疑问、联系人、时间事件、前后对照均有真实记录支撑 |
| T49 | 模型和资源记录 | run包含实际模型版本、token、latency、失败、GPU/作业信息；未运行显示 NOT RUN |
| T50 | 旧代码清理后 | 新CLI/前端默认路径不会 import/读取2000+旧实验、旧问卷、旧推荐逻辑 |

这些至少50类行为测试可在现有测试体系中实现，多数 mock 驱动，必要时拆成更多子用例。**不能**将 mock 的消息计入自然实验；真实 LLM pilot 是补充验证，不代替规则与权限单测。

### 12.5 质量门禁与验收判断

- **工程正确性是硬门槛**：T01–T50相关用例全部通过，或每项记录明确的合理 `NOT APPLICABLE`；权限、评分泄漏、时间/来源错误必须零容忍。新增模块引起原测试破坏时必须修复/迁移，不能简单删除失败测试。
- **模型真实运行质量**：对自然/隔离 HPC 真实包抽样审阅请求原文、模型响应、机会与来源；无发言不是失败，但若发送总为0，要看是模型选择、机会不足、资料分布、预算还是技术错误，不能改提示词直到凑够对话。
- **链条可表达能力**：受控 mock 和小规模真实模型可验证“表达→送达→读→评价→部分更新或维持→后续行动”链，测试通过不意味着自然主运行一定产生该轨迹。
- **科研结果完整性**：每个正式包含配置、模型版本、事件、Profile、分项、读状态、独立统计、错误、人工审阅标志；同一包可以生成实际 Profile、Information Flow 与 Decision Evolution。
- **结果解释限制**：自然模拟如果没有交流，不能从“零消息”直接推出真人不受社交影响；网络数量小不报告不合适的置信结论。

---

## 13. Codex 最终交付文件、项目结构与报告格式

### 13.1 建议的活跃目录（可与现有仓库适配，避免重复创建）

```text
fmp_f/
├── README.md                       # 当前唯一入口：安装/测试/本地/HPC/回放
├── pyproject.toml / requirements... # 按真实仓库使用的依赖方式
├── configs/
│   ├── scenario_four_courses.yaml   # 四门课程合成事实、资料、权限
│   ├── population_20_30.yaml        # Profile分布/来源/网络生成
│   ├── process_protocol.yaml        # 事件、接触机会、预算、时钟
│   └── experiments.yaml             # 主实验、隔离、敏感性、受控曝光
├── backend/interaction/
│   ├── ...                           # 保留复用过的既有模块
│   └── ...                           # 只新增确实缺失的状态/通信/观察者模块
├── frontend/                      # 旧英文前端，保留并升级
│   └── ...                          # Profile / Flow / Evolution / Inspector
├── scripts/
│   ├── ...                          # 唯一活跃 CLI、Slurm、transfer、fetch
│   └── ...
├── tests/                          # 50类契约与端到端覆盖
├── docs/
│   ├── FINAL_RESEARCH_DESIGN.md      # 与本文研究问题一致的简洁科研版
│   ├── ARCHITECTURE_AND_SCHEMAS.md   # 数据模型、事件、输入输出、权限
│   ├── EXPERIMENT_PROTOCOL.md       # 条件、种子、指标及分母
│   ├── HPC_RUNBOOK.md               # 真实环境可用命令与资源
│   ├── CLEANUP_AND_RECOVERY.md      # 保留/移除/恢复明细
│   └── VALIDATION_REPORT.md         # 已运行/未运行/测试实际结果
└── artifacts/
    ├── active-runs/<run-id>/         # 当前协议完成或中断的研究包
    └── viewer/                       # 仅显式导入的可回放数据
```

上述是**目标结构示意**，若现有目录更合理，优先在原路径升级，不要同时保留 `old/new/final/final_v2` 多套主程序。旧数据库与归档应在**活跃自动读取范围之外**。README 中使用实际存在路径，不可用本文示意路径欺骗用户。

### 13.2 一次性交付清单（Code + Data + Frontend + Research）

Codex 必须交付：

1. 可运行的完整20–30人事件驱动选课过程模拟框架：六域 Agent 状态、合成材料与关系、私人初选、主动/偶然/被动三种接触、消息与多轮会话、证据评价、私人判断演化、截止。
2. 永不向 Agent 暴露的 Python 观察者评分与四门完整排序；每次状态变化可复算，UI能展开分项。
3. 一个版本化、可从 t0 分支的正式实验框架，具备自然/隔离、三档接触敏感性、四分支受控暴露的**全部执行能力**（正式HPC执行顺序按成本和前置门禁确定）。
4. 完整的 SQLite/JSONL schema、显式权限/时间/来源链、事件日志、checkpoint、结果导入导出与独立回放。
5. 英文研究前端：Overview、Student Profiles（按§3.2样张）、Information Flow、Decision Evolution、Evidence Inspector、配对结果和导出。
6. 本地 Qwen 8B 开发模式与 HPC vLLM Qwen 14B 的同协议可运行部署脚本，实际已跑的smoke/作业记录、run ID、校验结果与成本。
7. 完整研究指标与分母、流程图和典型轨迹导出；明确零消息、零变化、未读和技术失败处理。
8. 项目/旧问卷/旧HPC文件的 Git+非Git备份、保留/迁移/归档/删除报告、旧代码退出活跃路径的证明。
9. 从零到可运行的 README、研究解释文档、实验协议、技术schema、HPC runbook、验证报告、可恢复性说明。

### 13.3 Codex 结束时必须提交的最终回复格式

```text
A. 实际审计到的仓库/HPC现状（与输入文档不符之处逐项说明）
B. 本次 Git 备份 commit/tag + 非Git档案位置/哈希/恢复步骤
C. 主要保留/新增/修改/归档/移除文件清单及其调用关系
D. 实现的全部研究机制（Profile/资料/接触/多轮/评价/观察者评分）
E. 当前协议版本、schema变更、迁移、双投影及隐私泄露测试
F. 50类测试的真实通过/失败/跳过数字，实际执行命令
G. 本地8B smoke的真实结果与完整事件链（run_id）
H. HPC 14B真实pilot、20–30人自然网络、隔离配对与可用重复的作业号
   - 若未执行，逐一写 NOT RUN / BLOCKED BY + 准确阻塞与可执行命令
I. 导出/导入/前端回放的真实验证：可打开的入口与run包
J. 数据分析：每个RQ对应字段/图表/统计单位与边界
K. 人工抽查的原话和证据链结果、未解的模型行为偏差
L. 废弃代码与旧数据如何确保不会再被默认加载
```

不接受“已完成”但没有 run ID、测试结果、实际路径和截图/演示入口的概括。也不能把早期旧HPC job 3241014 的240个动作提议写成新自然主实验。

---

## 14. 给 Codex 的最终执行顺序和禁止事项

### 14.1 一次性交付、按依赖次序完成

**阶段 A — 审计与保护**：只读盘点本地/HPC；确认两份最新文档与现有代码的出入，备份/Git tag/非Git校验，建立文件分类台账；旧协议先隔离而非冲动删除。

**阶段 B — 完整数据和机制**：建立冻结课程/信息/关系/Profile六域状态，修复当前固定课程卡展示顺序、自述疑问覆盖等已知缺口；把 student-view 与 observer-view 真正拆开；重用原消息内核，实现主动/偶然/被动完整机会、多人通信、多轮、提问与分项评价、提交和截止。

**阶段 C — 正式实验和数据契约**：完成 t0分支、独立随机流、自然与隔离运行、联系率敏感性、四组曝光、指标/分母、快照恢复、run包、审计与样例fixture。

**阶段 D — 所有页面**：按照 Profile 样张和 §9 全部界面完成图、表、消息原文、时间回放、配对比较和真实导出；旧UI必须能正确读新版run包，不能用假数据填正式界面。

**阶段 E — 回归验收与HPC**：先跑 mock T01–T50，再本地8B 2–6人，随后HPC14B pilot和20–30人正式完整运行，按实际可用GPU执行自然/隔离配对与独立重复；输出真实状态和成本。**20–30人完整运行不再交给本地8B。**

**阶段 F — 归档与清理收口**：确认新路径成功、旧依赖已迁移、结果/问卷按伦理备份、HPC作业不再使用旧目录，然后移走/清理可删除旧副本，生成最终报告。清理完成后再跑一次全套回归测试和必要的前端/导入验收。

这些阶段是任务依赖和验证顺序，**不是“第一版只能做一点功能”**；最终交付必须覆盖所有任务，不得因单个 pilot 没对话就擅自发明新方案。

### 14.2 不允许 Codex 自行变动的科学原则

- 不允许将研究重新改为“能否改变课程”“最终选择预测准确率”“最优课程推荐”。
- 不允许为产生漂亮传播图安排每人至少说几句话、每天固定聊天、指定某个学生必须告诉某人某条答案。
- 不允许根据学生开场疑问**反向补造**其朋友刚好拥有的答案，或为提高消息率挪动信息/关系分布。
- 不允许将 `observer_score`、程序课程排序、全局真值或秘密推荐传给学生 Agent，包括初选之后的任何步骤。
- 不允许认为`0 messages`就是提示词错误，先审查机会、资料覆盖、Agent已知关系、接口、预算与真实模型意图。
- 不允许强迫“开场初选=最后提交”，也不允许自动用Python第一名补足截止遗漏。
- 不允许为了“看起来像多智能体”做多个角色辩论模型取代学生之间的真实交流；同一模型服务不同学生是合法的MAS实现。
- 不允许把 Agent 内的记忆、未读群消息、别人的私人想法和研究者的全局存储混成一个上下文。
- 不允许用旧 2000+ 任务与当前正式实验合并计数，不允许把本地8B的试验行为混成HPC14B正式研究数据。
- 不允许未经恢复性验证永久删除真实问卷、历史研究证据或共享 HPC 文件；不可在未获许可的登录节点下载大模型。
- 不允许把科研结论写成真人行为的已证实因果律，或把一个网络中的20–30人当作20–30次独立实验。

### 14.3 哪些地方留给工程自主决定

可在遵守以上科学契约下自行确定：具体Python模块名称、数据表拆分、前端组件组织、队列实现细节、日志库、CLI命令参数、Slurm模板命名、schema约束实现、UI细节、已证明等价的接口优化。所有选择都要在 `ARCHITECTURE_AND_SCHEMAS.md` 解释并可回归测试。若出现未知信息，不用虚构学校事实；采用显式 `synthetic/researcher_assumption`、冻结版本和审计字段。

### 14.4 冻结后的变更控制

新研究设计和协议一经落地，后续任何会改变 Agent 行为分布的改动（提示词、默认行动选项、接触频率、信息持有分布、模型版本、可见资料、评分可见性、会话上限）都要：

1. 说明是 bug fix 还是研究变量/新协议；
2. 增加 `protocol_version/config_hash/prompt_hash`；
3. 新建 run_id，不悄悄覆盖已完成实验；
4. 如果要比较，采用冻结起点与预先确定指标；
5. 不因单次结果“没出现足够对话”就修改研究问题或筛选最好看的运行。

---

## 15. 最终交付闭环：从“跑通一次”到“整个 FMP 项目全部完成”【强制执行】

> **本节是最终交付门槛，优先于此前任何“跑完 pilot 即可汇报”“HPC 暂时没跑也可称完成”的宽松表述。** “一次模拟运行结束”只代表单个 `Run` 的状态变为 `finalized`，**绝不代表 FMP 项目已经完成**。Codex 必须继续完成正式 HPC 实验、实际数据核验、统计与过程分析、网页集成与交互验收、论文可引用的研究材料、旧代码清理和最终整体验收。除外部权限/资源等客观阻塞，不能仅因跑完当前命令就停止；如有客观阻塞，项目状态为 `BLOCKED` 而不是 `DONE`。

### 15.1 “一个 run 成功”与“整个项目 DONE”严格分离

| 状态层级 | 含义 | 是否可声称项目完成 |
|---|---|---|
| `IMPLEMENTED` | 核心代码、页面、实验脚本已存在 | **否**，尚未证明真实运行及研究输出 |
| `ENGINEERING_VALIDATED` | mock 回归、真实本地8B小测、HPC14B端到端 pilot 通过 | **否**，尚无完整正式网络结果 |
| `FORMAL_RUNS_COMPLETE` | 预定的 HPC 20–30人正式网络/配对/辅助实验均按协议完成并通过数据完整性校验 | **否**，尚需分析、页面与交付核验 |
| `ANALYSIS_COMPLETE` | RQ1–RQ4 的真实数据表、图表、个案、限制和解释全部生成并核查 | **否**，还需整体系统与交付验收 |
| `DELIVERY_VERIFIED` | 真实数据网页、复算、导出、恢复、清理、操作文档、演示均通过 | **是**，统一状态 `DONE` |
| `BLOCKED` | 缺少必须的 GPU 权限/凭据/网络/外部授权或无法恢复的项目资产 | **否**，必须给出客观阻塞、现有已完成项、解除阻塞后的一条恢复命令 |
| `FAILED` | 数据损坏、隐私泄露、引用越权、模型输出协议失败或测试未通过 | **否**，必须修复/记录，不得继续将坏数据用于分析 |

**检查 `DONE` 时缺一不可**：完整程序、真实HPC正式结果、实验差异与过程分析、真实数据前端、复现/回放、清理与恢复文档、最后一轮回归，以及指向具体文件/运行ID/作业ID的验收矩阵。没有真实实验时只能交付“工程已完成，项目未完成”的真实状态，不能换个词声称完成。

### 15.2 Codex 不得在第一次运行结束后停下：实现统一执行/续跑入口

在当前仓库中**复用现有批处理能力，必要时新增一套唯一的 `complete-project` 任务编排入口**。以下为要求实现的操作契约，不是假称当前仓库已经存在的命令；具体实际 CLI 名称与帮助须写进最终 `README.md`：

```text
complete-project plan       # 只读：对照验收矩阵列出已完成、未完成、阻塞、预计作业清单
complete-project verify     # 验证当前代码、归档、run包、研究产物、UI与状态
complete-project run        # 从当前检查点继续缺失步骤，按依赖门禁推进完整交付
complete-project resume     # 断开连接/重启进程后幂等恢复；不可重跑已经通过的步骤
complete-project report     # 生成当前实际状态报告和可直接执行的下一动作
```

- 如果已存在同等命令或脚本，只统一包装并验证，不重复造一个 `final_v3` 子系统。
- `plan` 不触发模型调用或HPC作业；`run` 读取仓库状态与 `project_status.json`/SQLite 状态机，逐项执行，不凭空假定本次聊天之前所有工作都完成或失败。
- 每个工作项包含 `task_id、depends_on、inputs_hash、command、start/end、attempts、exit_code、outputs、output_hash、status、blocking_reason`。成功须有可核验产物，不能根据日志出现 `complete` 字样直接通过。
- 所有 `Run` 均以唯一 `run_id + protocol_version + config_hash + code_commit` 标识；只重试未完成/失败单元，**不可覆盖**已经产生的正式结果。恢复与正常执行在可控条件下产生一致的可验证事件包。
- `HPC` 长作业通过已获授权的 Slurm 作业机制完成；提交后记录作业号、等待/运行/成功/失败与结果位置，通过作业状态、退出码和产物校验推进依赖。**不要只写一段看似自动化但需要用户每跑一步再告诉 Codex 的说明**。允许跨会话续跑，但任务状态和恢复命令必须实际持久化。
- 不允许“模型仍在计算”就假称实验已结束；不允许无权限时私下在登录节点下载、超配额提交或擅自修改共享资源。需要外部授权时保持 `BLOCKED` 并明确一条具体解锁动作。
- 项目总状态必须由**验收事实**自动计算，而不是由 LLM 的总结文本手动设为 `DONE`。

### 15.3 固定的端到端执行流水线（必须从当前真实进度继续）

| 门禁 ID | 工作与结束条件 | 主要实际产物 | 通过才可进入 |
|---|---|---|---|
| G0 | **审计 + 保护**：核实真实仓库和HPC状态，Git tag、未跟踪大文件备份、历史作业检查、旧流程依赖清单 | `AUDIT.md`, `CLEANUP_MANIFEST.csv`, 备份清单与哈希 | G1 |
| G1 | **完整系统实现**：Profile、学生视图隔离、课程/经历、主动/接触/群聊/私信、多轮、评价与判断演化、期限、观察者评分 | 可运行后端、配置、schema、真实前端 | G2 |
| G2 | **工程与安全验证**：T01–T50及相关回归；私有信息、观察者评分、阅读先后、时间、归档和复算检查 | `VALIDATION_REPORT.md`, 测试日志、具体失败记录 | G3 |
| G3 | **模型与HPC端到端验收**：本地8B 2–6人smoke；HPC14B少量Agent完整生命周期 pilot，采样原始请求/回复、错误和费用；不能拿单步D1–D4代替 | `pilot` run包、HPC job ID、token/耗时/GPU实测 | G4 |
| G4 | **正式HPC模拟**：正式20–30人网络、自然/隔离共享开场的多个独立配对；必要的参数敏感性和受控暴露 | 全部HPC run包、配对键、manifest、validation | G5 |
| G5 | **研究结果分析**：按RQ1–RQ4自动生成真实统计、信息传播、机制审核、具体案例、配对差异、模型局限 | `research/`下 CSV/JSON/PNG/SVG/MD 报告 | G6 |
| G6 | **全量可视化集成**：导入正式HPC数据、真实Profile数值条、Timeline、Flow、Decision Evolution、Inspector及配对比较；按样本逐页交互检查 | 页面入口、构建日志、演示截图、回放验收 | G7 |
| G7 | **安全清理与复测**：旧入口不再被自动运行；原始问卷/HPC研究数据有独立备份；适当归档/安全删除，复测全部功能 | `CLEANUP_AND_RECOVERY.md`, Git恢复命令、最后一次测试 | G8 |
| G8 | **最终交付核对**：逐项打开文件、运行重算与导入、核对run数量/报告表格来源/截图与研究图表、生成给导师演示和论文使用的材料 | `FINAL_DELIVERY_REPORT.md`, `project_status.json=DONE`, 演示步骤与研究材料 | 结束 |

如果某个阶段已经真实通过，应引用现有日志、数据包或前端实测证明并跳过；**不要为遵循表格顺序重复烧 GPU**。若某个阶段未通过，先修复后续跑。G4 之后不能简单输出“20人模拟成功”然后终止：必须进入 G5–G8。

### 15.4 G4 正式HPC实验的预设交付范围：不是只提交一组网络

**必须在正式运行前冻结** `experiment_registry.json` 或等价配置：课程/版本、Agent画像/社会关系生成规则、公开材料、LLM版本及采样、接触机会分布、预算、种子、评价指标与失败排除规则。所有正式批次使用相同冻结代码/协议与相容模型；无论结果是否热闹均保留，不能选择性报告消息较多的网络。

**主实验最低完成集**（不是统计显著性保证）：

1. `natural_main`：每个独立网络 **20–30 人**（默认可配置24人），在 HPC Qwen3-14B-AWQ + vLLM 上完整走完选课窗口和截止状态。
2. `isolation_control`：同一网络的**同一个冻结开场快照**分支，不允许开场后的同伴交流，但保留可用官方资料、个人判断与提交渠道。每一个自然运行都应有一一匹配的独立组，按 `pair_id` 核验同源快照哈希。
3. 至少 **3组完整、有效的独立网络配对**作为研究结果的最低完成集；建议目标 **5组配对**增强稳健性。低于3组时必须标明正式比较数据不足、不能宣称研究完成。三个网络仍是探索性规模，不允许以此对真人作推断；如果HPC配额不足，要用真实成本和剩余预算报告 `BLOCKED`，不能通过合并旧8B样本凑数量。
4. 社会接触强度敏感性：采用预设低/中/高配置（例如固定基准率的0.5/1/2倍），以**至少2个冻结网络与相容随机流**比较，报告实际机会数、实际交流数、信息评价和判断变化；可复用符合设置的正式主实验基线，避免重复运行。不因低档对话少而删掉它。
5. 四组受控暴露：无消息、仅有同伴意向、同样意向加理由、同一发送者无关消息。应在**同一正式模型**和可比的接收者冻结状态上执行，至少使用若干不同接收者状态（具体数目由成本实测预注册），原文记录 `origin`，结果独立分析，不把该实验行为并入自然交流发生率。
6. 每个运行必须完成 `start -> deadline -> finalized -> validated -> fetched/imported`；因调度、模型和超时造成的**部分完成**不能当作完整的正式运行。应支持恢复，重试/技术失败与自然沉默分列。

**执行顺序**：先做 HPC 14B 完整生命期 pilot → 冻结正式配置 → 主配对批次 → 敏感性/受控暴露 → G5。实验数量是本项目的工作目标，实际HPC资源问题要明确报告，但不能悄悄把 “运行一组” 改成 “项目完成”。

**统计解释**：独立网络才是配对比较单位。3–5组网络可提供描述性趋势与案例，不足以保证稳健显著性或真实人群外推；不能把每个 Agent 当作独立实验观测以虚增显著性。完整项目可以有不显著、零沟通或无改选的结果，前提是机制、运行和解释完整。

### 15.5 G5 自动分析：必须从真实事件生成完整研究产物

正式运行后，Codex **不得止步于生成 JSON/SQLite**。必须实现可反复执行、无LLM也能读取正式研究包的分析管线，并交付下列文件，按实际代码命名但保持等价内容：

```text
research/
  README.md                       # 指定正式run_id、协议、数据口径、全部图表来源
  manifests/formal_runs.csv       # 包括正式、失败、排除和中断的所有批次
  tables/agent_profile_summary.csv
  tables/initial_positions.csv    # 学生私下首选/理由/疑问；程序评分另列
  tables/action_opportunities.csv # 主动/相遇/群/私信机会和实际利用
  tables/conversations.csv        # 会话/消息/轮数/追问/非选课话题
  tables/evidence_flow.csv        # sent/delivered/read/appraised/updated的真实链条
  tables/belief_transitions.csv   # 哪些维度接受/质疑/不变、读取前后状态
  tables/decision_transitions.csv # 自述、排名、提交、未决分别列
  tables/paired_comparison.csv    # natural vs isolation 的逐网络配对差异
  tables/contact_sensitivity.csv  # 接触率参数、真实机会、后续结果
  tables/controlled_exposure.csv  # 四支受控暴露独立分析
  tables/model_quality.csv        # token、耗时、失败、重试、引用检查和泄露审计
  figures/                       # 对应以上表的真实图表PNG/SVG，清楚标注n和单位
  cases/                         # 按预注册顺序抽取的可追溯案例，含原话与事件ID
  reports/RQ1_initial_decisions.md
  reports/RQ2_communication_process.md
  reports/RQ3_evidence_and_judgement.md
  reports/RQ4_paired_experiments.md
  reports/RESULTS_AND_DISCUSSION.md
  reports/METHODS_AND_REPRODUCIBILITY.md
  reports/LIMITATIONS_AND_THREATS.md
  reports/HUMAN_AUDIT_LOG.md
```

**每份分析必须回答具体问题，而不是只写“成功运行”**：

- RQ1：不同Profile形成了哪些私人初选、理由、疑虑和权衡？必须展示真实可见材料、开场自述与Python观察者排序分离；缺少依据时只作描述，不能事后推测人格心理。
- RQ2：在多少次合法行动/接触机会中发生了什么？谁主动提问/分享、向谁、为什么没有发送？区分无联系人、未获得机会、模型不回应、明确选择沉默。消息数和独立接触人数均写分母；不编造没有记录的沉默动机。
- RQ3：消息原话如何被接收、追问、采纳或质疑？报告哪种维度真正更新，哪种只改变确定性，哪种认可别人的理由但个人首选未变；引用确实支持解释的比例须人工抽查并记录判断标准。
- RQ4：同一个 `t0` 下自然/隔离在信息获取、疑问、判断演化、最后状态方面有何配对差异？用独立网络为统计单位，样本数少时只描述方向、分布、范围，不得滥用显著性。
- 讨论：明确区分观察到的事件、基于模型的解释、研究者构建的合成条件、无法判定的原因、模型/网络/问卷限制。数据不存在的类别写 `not observed`；不能造出“典型案例”或漂亮曲线。

图表最低涵盖：1张完整研究流程图、Profile分布、社交机会与实际行动漏斗、信息传播与阅读过程、信念/疑问演化、维持与改变选课状态、自然/隔离比较、相遇率敏感性、模型质量与成本；如果某类全部为0则画真实零值并解释，不省略该结果。

分析脚本必须附带**自动核查器**：每个统计表可溯源 `run_id/event_id`，每个分母定义明确；检查研究目录中所有图表是否由当前协议、当前正式run包生成；检查排除项、缺失、重复消息与同源转述；`n=0` 时报NA而不除零；重算前后保持一致。最后生成导师可读的中文研究总结与英文结果写作要点（英文段落附中文解释）；学术判断须建立在实际结果上，不得预填预期结论。

### 15.6 G6 真正可用的前端：从正式 HPC 结果展示完整学生过程

应以当前仓库真实UI为基础复用升级，不做只有漂亮静态图的空壳：

- **Overview**：真实24人等运行参数、模型/协议、模拟时长、截止、事件、机会、消息、已读、评价、判断变化、失败和零值、运行状态。
- **Profiles / Student details**：每名学生的完整六域Profile、目标、风险、时间、经历、已知联系人；**Emma样张风格**的四课程数值与横条、完整排名及每项分数贡献（明确标 `Researcher-only observer score`）；学生自己当时的首选、理由、疑问、提交状态与不同时间点比较。两种“首选”绝不混成一个字段。
- **Timeline / Replay**：用真实事件时间滑块回放，无消息的时段也能显示；任意时刻可看到某人当时真正已读的材料、行动机会及待答问题。回放不调用LLM。
- **Information Flow**：节点为学生、边/群节点为真实通信，区分接触机会、消息发送、投递、阅读、评价和后续行为；点击后显示原句、转述链、来源年级/学年与时间。
- **Decision Evolution**：同一 Agent 在多个时点的分项课程认知、确定性、疑问、个人意向与最终提交对比，显示维持判断也是结果；不同自然/隔离运行可对齐配对起点和后续事件。
- **Evidence Inspector**：给出选定主张的 `root_source_id -> sender -> sent -> delivered -> read -> appraised -> state_before/after -> next_action`，显示来源不支持的解释和其他同期输入。
- **Experiments**：自然/隔离逐网络对照、敏感性三档、受控曝光四支，以有效分母/独立网络数呈现。无数据、未执行的分支显示 `NOT RUN`，不能展示mock或旧协议当真结果。

至少在**一个正式自然网络、其对应隔离网络、一个案例、一个零消息或低活动案例**上完成可点选的 E2E UI 验收：可选择具体 `run_id`、指定学生和模拟日，页面上任何展示数字均可在原始包里查到。前端须可启动或提供符合现有技术栈的离线回放入口，README含真实命令和说明。若运行不是恰好24人，必须按实际数量渲染。

### 15.7 G7 老代码和文件清理：不是“我整理过了”，而是做完且不影响正式研究

按§11既定先备份后清理策略执行。最终要可证明：

1. Git 工作树/清理tag和当前协议版本可恢复；未纳入Git的数据库、日志、模型权重、问卷文件按许可分离备份，保留哈希与恢复入口。
2. 早期2000+结果导向实验、已废弃 `backend.formal` 及旧协议、旧问卷模板、D1–D4临时接口实验，不在默认CLI、默认前端运行选择器、导入器、HPC部署白名单中出现。允许明确选择历史档案查看，但不得参与当前统计。
3. 活跃项目只剩一条经验证可运行的完整协议及所需的开发测试工具；删除不再引用且已备份的临时生成物、重复脚本和过时构建产物，提供路径级别的移动/删除清单。
4. HPC只处理当前项目的可控目录，先确认仍在运行的作业和依赖；不得动共享分区、他人文件及未得到批准的模型缓存。任何高风险不可恢复删除保持待确认，不把“不能删除共享资源”作为整个代码项目失败的理由。
5. 清理结束重新跑全套单测、mock E2E、真实前端读取，以及一个已有真实正式run包的离线复放。与清理前结果一致，且新系统不导入废弃模块。

### 15.8 G8 最终交付包、导师演示与论文可用材料

完成后至少提供以下**能真实打开**的内容：

```text
FINAL_DELIVERY/
  FINAL_DELIVERY_REPORT.md        # 每一门禁状态 + 证据路径 + 测试/作业ID
  PROJECT_COMPLETION_CHECKLIST.md # 本节逐项签收；从数据自动生成PASS/FAIL
  PROJECT_OVERVIEW_CN.md          # 中文项目设计、实现、主要结果与限制
  PROJECT_OVERVIEW_EN.md          # 英文项目简介与简要研究贡献（附中文对应材料）
  DEMO_GUIDE.md                   # 如何启动、选择正式run、点击Profile/Flow/Evolution
  REPRODUCE.md                    # 从冻结输入恢复、运行HPC、获取/校验/分析的全部命令
  PROJECT_ARCHIVE_AND_RECOVERY.md # 旧代码清理及备份恢复
  EVIDENCE_INDEX.csv              # 所有表格/图/案例对应run_id与源文件
  screenshots/                    # 实际网页截图，不用合成图冒充运行
  formal_run_manifest.csv         # 正式网络全部样本，含失败/未完成/排除
  project_status.json             # 当前门禁及总状态，不得手动假设DONE
```

最终演示路线必须能实测完成：

`打开Overview（选择正式HPC run） → 点击Emma样式的某名真实Agent → 看到其Profile与真实私人初选 → 选择某个时点查看其读到的信息 → 点击一条真实消息进入Flow/Inspector → 检查该学生如何评价 → 比较前后判断及四课研究者评分 → 进入配对实验比较 → 导出对应研究图表和证据索引。`

若某次自然网络中没有任何真实消息，就如实选择零消息轨迹演示，并在受控验证运行（明显标记非自然）里展示消息链**实现能力**；不得拿测试通信伪装成正式自然结果。导师演示的每个截图/数字必须对应真实run ID、事件和时间。

最终 README 给出**一条从当前仓库状态完成尚未完成工作**的真实命令或入口、`plan/status`、`resume`、`verify`，以及测试、HPC、fetch、import、web启动、分析与恢复的实际命令；README 不得引用本规范的示意命令当作已经存在的接口。

### 15.9 完成判定：最后一条任务应该是“验证整个项目”，不是“再跑一次模拟”

必须在代码里实现最终检查器（无模型推理），逐项核验：

```text
[ ] 目标研究协议冻结，历史项目未被默认加载
[ ] 完整代码 + Agent Profile + 观察者评分完全隔离
[ ] 所有强制单元/接口/隐私/回放测试通过
[ ] 本地8B真实小测试 + HPC14B真实完整生命周期pilot
[ ] 正式HPC 20–30人自然/隔离 >= 3组有效独立配对
[ ] 接触率敏感性与受控曝光按冻结方案执行并导出
[ ] 正式run包全部拉取，校验、复算、导入成功
[ ] RQ1/RQ2/RQ3/RQ4报告、表格、图和可追溯案例完成
[ ] 英文可视化全部可访问，Profile/Flow/Evolution/Inspector用正式数据验收
[ ] 旧代码/旧问卷/HPC项目输出按安全策略归档，活跃路径无旧协议混入
[ ] Git + 非Git恢复清单和真实命令完整
[ ] 最后一轮全量回归/前端构建/数据复算与演示通过
[ ] FINAL_DELIVERY全部文件存在、引用路径有效、截图可核验
[ ] project_status.json为DONE且每个门禁有真实通过证据
```

任何一项不成立，项目状态不是 `DONE`：应自动列出**尚未完成的任务ID、对应失败的检查、已存在的可复用资产、准确下一动作和恢复命令**。不应停在“跑完一批了，下一步是什么？”；对于非外部阻塞项，Codex应直接继续执行直至验收通过。对不可获得的外部HPC权限不能假装完成，只能提供真实阻塞和解锁办法。


---

## 16. 一页纸验收摘要（用于和 Codex 核对有没有真正做完）

| 必须看到的产物 | 通过标准 |
|---|---|
| **研究定义** | RQ1–RQ4围绕个人判断、表达、信息评价和决策演化；不只看改选 |
| **Profile** | 每名 Agent 有丰富六域状态；UI按§3.2显示四课数值/横条、自己首选、理由、疑问、联系人、前后轨迹 |
| **评分隐私** | 全部真实序列化 student LLM 请求中没有 Python评分、排序、隐藏推荐或未读内容 |
| **交流环境** | 可主动联系、偶然遇到、被动读群/私信；有机会可以不开口；没有固定剧本 |
| **信息边界** | 来源、学年、持有者、已发/投递/读/评价各自独立，引用真实可查 |
| **真实对话** | 能发生多轮、追问、拒答、结束或触顶；不强制一定多轮；来源链不越权 |
| **判断演化** | 维度更新、没有更新、维持首选、改选、继续核实、暂缓都可完整记录 |
| **主实验** | HPC 14B运行20–30人完整自然网络，使用与独立组相同开场快照的配对机制；数据单位明确 |
| **本地** | 8B只跑小型工程/机制验证，不当作20–30人的正式网络结果 |
| **可视化** | Profiles、Information Flow、Decision Evolution、Evidence Inspector可打开真实消息/分项/前后状态 |
| **工程** | T01–T50检验、可复算、可回放、不重复投递，实测成功/失败有据可查 |
| **清理** | Git与数据备份、旧代码退出活跃路径、HPC不乱删、移除明细和恢复方法齐全 |

### 最终一句话

**单次HPC模拟结束≠项目完成。完整项目必须依第15节做到正式实验、结果分析、真实前端、归档与全量验收的闭环，并有可复用的续跑入口。**

**最终系统应当让研究者能够选中任意一名学生，看到他带着怎样的目标与经历进入选课、初始倾向和疑问是什么、之后有哪些真正可见的交流或资料机会、他说出和听到哪些原话、怎样接受或拒绝部分理由、每一步如何改变（或没有改变）他的课程认知和意向；同时对全网络可回放传播与对照过程。** Python的评分和完整排名只是给研究者解释与复算的透镜，绝不是隐形替学生做决定的控制器。

---

## 附录 A. 数据与前版方案的审计来源说明

以下是本次制定规范时能直接核对到的当前输入及历史描述。未来 Codex 需要对实际文件、代码和HPC结果做只读复核；这里只列定位，不把旧版本结果提升为当前实验事实。

- `FMP_同伴选课判断与交流_主方案.md`：当前研究问题、独立私人初选、主对照、读回执与评价链、六人旧材料审计、受控曝光设计。
- `FMP_当前执行方案_2026-11-28.md`：当前 `fmp-peer-choice-1` 实现声明、31项Python/3项前端测试、`peer-opening-6-8b-42` 私人初选、HPC接口作业3241014、最新Q9/Q10口径及待修的课程排序/疑问覆盖问题。
- `FMP_74Agent_时间事件驱动_完整实施方案_Codex.md`：**历史参考**；有价值的状态/事件/传播/可视化/审计设计可以复用，但74人强制规模、旧研究范围及向 Agent 展示分数的任何逻辑在本文已被覆盖。
- 更早“2000+ HPC对话任务”和旧结果导向实验：仅保留归档与工程追溯，不作为现在的主要科研证据或默认运行入口。
- 当前问卷汇总与旧问卷版本可能不同：Codex 必须确认冻结的最新74份数据及题号/选项/有效分母；原始逐行答卷和可识别信息按伦理与项目授权留在受控环境。

## 附录 B. Codex 接手当前仓库后直接执行到全部完成的总指令

> 请以本文件《FMP 最终完整实施规格｜学生选课决策过程的多智能体模拟》作为本次工程与研究设计的最高优先级。先只读审计当前 `fmp_f` 本地/HPC 项目并建立Git与非Git可恢复备份，确认2026-11-28现行协议的真实实现；再在现有代码上一次性完成六域Agent Profile、独立私人初选、纯研究者Python评分（任何学生LLM步骤都不能看见）、主动联系/偶然接触/被动阅读、真实多轮回复、逐主张证据评价、事件回放、20–30人HPC14B自然/隔离配对、辅助实验能力、英文Profile四课评分卡/Information Flow/Decision Evolution/Evidence Inspector、完整研究指标及测试。按本文件完成旧结果导向实验及过时问卷/代码在本地和HPC活跃路径的归档与安全清理。工程分阶段验证，但不要只做MVP、不要用提示词硬催交流、不要安排固定剧本、不要伪造跑过的HPC实验。最终回复必须列真实修改文件、Git tag、归档清单、测试、运行ID、Slurm作业与数据入口、成本、阻塞和恢复办法。若当前HPC不可访问，完成全部可离线部分并明确标NOT RUN，不能声称已完成HPC正式运行。


### 附录 B.1 强制续做声明（可直接粘给正在运行的 Codex）

> **不要在一次 pilot、一个HPC作业或一次模拟结束后停下并宣布项目完成。** 从当前真实仓库进度继续，不要重复已验证的工作。现在请按照本文件第15节的 G0–G8 完整交付闭环，自动梳理未完成项并依赖顺序执行：完成所有代码和页面→全套测试→HPC14B真实pilot→至少3组20–30人自然/隔离正式配对→接触率敏感性与受控曝光→正式结果下载/校验/导入→生成RQ1–RQ4的真实统计、图表与案例、方法与局限报告→全部页面用正式数据端到端验证→Git/HPC旧项目安全归档清理→完成导师演示材料与FINAL_DELIVERY→最终统一验收。实现并使用可幂等续跑的任务编排入口。只有交付包逐项验证通过才能标记`DONE`。如某项因外部GPU/权限/配额客观阻塞，准确标记`BLOCKED`及恢复命令，并继续完成其他独立事项；不得用模拟“已经跑完”代替科研分析，不得用`NOT RUN`当作已完成。不要反复向我征求已在本规范中给出的设计选择，不要把任务切回局部`send`/`wait`提示词修复。所有结果必须绑定实际run_id、HPC job ID、文件路径和测试证据。
