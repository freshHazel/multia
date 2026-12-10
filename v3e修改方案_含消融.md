# v3e 修改方案（重跑规格，含消融实验）

> 给有实时代码权限的 AI 执行。2026-12-11。
> 基准代码：`academic-year-6195eb91/main` 发布目录（本仓库 `experiments/december/academic-year-6195eb91/main/`；带年级 GPA 设定的版本在 `experiments/december/supplement-20261211/release/`）。行号按本仓库这份代码，修改前请对照 HPC 上的实际版本。
> 本文档可以单独使用。它和 `v4修改方案_重跑规格.md`（v4e）、`消融实验方案.md` 共用同一套代码改动：**如果 v4e 也要做，代码只改一次，v3e 和 v4e 只是运行参数不同**（`--profile-version 3` 或 `4`）。

> **已确定的参数（2026-12-11）**
> 1. 同伴经验：`--peer-experience relayed`（两个年级都只有转述经验，各 12 人持有）
> 2. 年级设定：问卷 GPA 设定，`--cohort year2` / `--cohort year3`（大二 18/30、大三 21/30 优先保 GPA，每人看得到四门课的预估分），并加对应的 `--academic-year 2|3`
> 3. v3e 与 v4e 一起做，共用同一份代码，只差 `--profile-version 3|4`
> 4. 不运行 30 人全员答复

---

## 0. v3 是什么、v3e 要做什么

**v3 与 v4 的唯一机制差别**：v4 把开场的首选 / 备选比较带进后续决策（`engine.py` 第 155 行 `preference.opening`、第 201–205 行 `compare_first`、第 237、243 行 `preference.reconsider`；`model.py` 第 66–68、260 行），v3 没有。其余（画像、动态日程、两天考察期、回复提醒、回顾评价、读后评价协议）都相同，开场首选也逐人相同。

**v3e = v3 + 证据门槛 + 同伴经验 + 提交时说明证据**，并且在 v3e 上做两组消融（无反思、无记忆回顾）。

**保持不变**：模型 Qwen3-14B-AWQ 及修订号、temperature 0、seed 42、30 人、四门课、手册、学分课表、5 天窗口、两天考察期、行动预算 10、`--recall-appraisals`（消融 A2 除外）、`--reply-notifications`、学长答复流程和 12 人名额抽样种子。**不运行 30 人全员答复。**

---

## 1. 问题清单（v3 的实际数据）

| # | 问题 | 证据（v3 大二 / 大三） | 根本原因（代码） |
|---|---|---|---|
| 1 | 读后评价允许用提问、别人的选课意向和顾虑去改课程判断 | 提交前同伴来源判断变化中，引用句全是提问 / 意向 / 顾虑的比例 **68% / 56%**（v4 为 92% / 86%） | `appraisal_v2.py`：`contract()` 第 29–61 行更新分支可引用任何句子；`error_code()` 第 64–89 行不检查句子类型；`RULES` 第 7–13 行允许 `uncertain` + `small_update`；`apply()` 第 126 行起一律写入 `src['course']` |
| 2 | 同伴手里缺少具体经验 | 学生消息中含提问 **62% / 61%**；自述修课经验仅 **11 / 9** 条 | `interaction/peer.py` 的 `prepare()` 第 10–45 行只有 4 句通用短句；回复提示（`model.py` 第 199–204 行）不列出学生持有的相关经验 |
| 3 | 大三交流量太少，两个年级差距大 | 学生消息 112 / **47**；提交前读过同伴消息 21 / **11** 人；自然组私人复查 12 / **3** 次；逐主张通过率 98.2% / **96.0%** | 两个年级只差年级标签，差距原因不明；同伴缺少可分享的内容（问题 2）可能是一部分原因 |
| 4 | 学生"去年修过"的课仍可选 | 例如 S01 持有"去年修 C01""去年修 C02"两条经验，仍在 C01–C04 中选课 | `peer.prepare()` 随机分配经验，没有和 `decision.py` 的资格检查联动 |
| 5 | 提交时不记录用了哪些信息 | 自然组 vs 独立组只有 4 / 6 人选课不同，但无法从记录看出是哪条信息起作用；提交理由几乎不提同伴 | `model.py` 第 237 行 `submit` 只有 `course`、`reason` |
| 6（可选） | 学长答复的修课经历偏向否定软件设计 | 12 人名额答复后的新增改选几乎都是离开软件设计 | `message_experiences.py` 的 `ACCOUNTS['C02']` 五条都偏负面 |

---

## 2. 代码改动（与 v4e 共用）

所有改动放在新开关后面。不加开关时必须与原 v3 / v4 逐事件一致。

### 改动 A：句子分类 + 证据门槛（开关 `--evidence-gate`）

1. 在 `appraisal_v2.py` 新增 `classify(text)`，给每个已读句子标类型，优先级从高到低：

| 类型 | 规则（英文，忽略大小写） |
|---|---|
| `no_experience` | haven't taken / have not taken / never taken |
| `experience` | I took / I've taken / when I took / last year I / in my experience / I found (the\|it) / my marks / took me N hours |
| `relayed` | a senior / my friend / someone who took / I heard / they said / was told |
| `question` | 以 `?` 结尾，或以 Has/Have/Does/Do/Is/Are/Can/Could/Would/Anyone/What/How 开头 |
| `concern` | I'm concerned / unsure / uncertain / still need / have questions / not sure |
| `intention` | I'm / I am / I was + considering / looking / interested / leaning / thinking / choosing；I chose；I'm going to |
| `fact` | 课程手册的全部句子；学生消息中点名课程或课程属性（考核、工作量、反馈、组队、时间）的其余陈述 |
| `other` | 其余 |

   分类结果放入 `ctx['sentence_types']`，并在提示中每个句子 ID 后标注类型。

2. `contract()`：
   - `maintain` 分支可以引用任何句子。
   - 课程属性维度（interest、career、teaching、workload、grade、assessment、team）的 `update` / `small_update` 分支，`evidence_ids` 的 enum 只含 `experience`、`relayed`、`fact` 类型。
   - `peer`（同伴选课意向）维度的更新分支只能引用 `intention` 句。
   - 没有可用句子时不生成对应的更新分支。
3. `error_code()` 新增 `NON_INFORMATIVE_EVIDENCE`（用非信息句更新课程属性）和 `INTENT_AS_ATTRIBUTE`（用意向句更新课程属性）。
4. 开关打开时 `RULES['uncertain'] = ('maintain',)`。
5. 更新分支增加 `course` 字段，enum 为引用句中点名的课程（无点名时只允许 `src['course']`）；`apply()` 写入 `row['course']`。
6. `apply()` 记录 `evidence_types`。

### 改动 B：同伴经验（开关 `--peer-experience {legacy,relayed,mixed}`）

1. 新建 `backend/peer_choice/network_experiences.py`：4 门课 × 5 个主题的具体经验文本。**不得与 `message_experiences.ACCOUNTS` 重复**（避免削弱学长答复实验）。每门课正负都有，每条 2–3 句，带具体数字或情境，`origin='synthetic'`。
2. 替换 `peer.prepare()` 的 4 句通用短句：
   - `relayed`：两个年级都只有转述经验，每个年级 12 人持有，文本以 "A Year 4 student told me: …" 开头，`source_type='relayed'`，不影响选课资格。
   - `mixed`：在 `relayed` 基础上，大三另有 6 人持有亲身经验（大二修过）。持有亲身经验的课程加入 `completed_courses`，并在 `decision.py` 增加"已修过不能再选"；每人最多一门亲身经验，至少保留 3 门可选。
   - `contact_background` 线索按新分配生成。
3. `reply_opportunity` 和 `encounter` 的上下文新增 `my_relevant_experience`：列出与对方点名课程 / 主题相关的本人经验（附类型）。提示："If you hold relevant experience, share the specific details and say whether it is your own or relayed. If you hold none, say you do not know."
4. `send` 提示：持有经验的学生加一句 "You may share a specific experience you hold, stating whether it is your own or relayed."

### 改动 C：提交证据（开关 `--submission-evidence`）

1. `submit` 增加 `evidence_used`：本人已读来源 ID 的数组（可为空，最多 4 个），校验 ID 在 `state['seen']` 中且读取时间早于提交。
2. 提交后追问 `remaining_question`（是否仍有一个重要的未解决问题），不影响提交。

### 改动 D：消融开关

| 开关 | 作用 | 位置 |
|---|---|---|
| `--no-private-review` | 学生选择"等待"后不安排私人复查，只给普通行动机会；决策时不显示 `own_recent_review` | `__main__.py` 第 125 行改为 `cfg['scheduled_private_review']=not args.no_private_review`；`model.py` 第 93–94 行在开关下跳过 |
| 不加 `--recall-appraisals` | 决策时不列出自己读后的课程判断 | 已有开关；确认 `__main__.py` 第 94 行附近的检查在去掉它时仍通过 |
| `network` 阶段允许 `--baseline` | 消融组从同一份开场出发 | `__main__.py` 第 140–156 行：`network` 也可用 `--baseline`，载入和开场哈希校验同 `isolation`；配置比较中允许消融开关和 `code_hash` 不同（记录两边的值）；`engine.py` 第 65 行允许 `network` 在有 baseline 时载入 `frozen` |

### 改动 E：版本标识

- 每个开关在 `cfg['pair_id']` 追加后缀（`-evidence-gate`、`-relayed` / `-mixed`、`-subev`、`-ablation-noreview`、`-ablation-norecall`），消融组另记 `cfg['ablation_of']`。

### 改动 F（可选）：平衡学长答复的修课经历

开关 `--balanced-accounts`：给 `ACCOUNTS['C02']` 加入正面细节，使四门课正负大致平衡。只作稳健性实验，主实验不加。

---

## 3. 测试

1. 句子分类：
   - "Has anyone taken this course recently and can share their experience?" → `question`
   - "I'm considering Software Design (C02) for its alignment with my career goals." → `intention`
   - "I haven't taken C03 yet, but I'm interested in it." → `no_experience`
   - "I took C02 last year and found the structured feedback helpful." → `experience`
   - "A Year 4 student told me the C03 labs were short." → `relayed`
   - "The current handbook lists a case report and a short oral presentation." → `fact`
   - "Let me know if you need more help!" → `other`
2. 只含问句的来源：schema 里没有课程属性的更新分支。
3. 引用问句的 update 返回 `NON_INFORMATIVE_EVIDENCE`；用意向句更新 `career` 返回 `INTENT_AS_ATTRIBUTE`。
4. `--evidence-gate` 下 `uncertain` + `small_update` 返回 `STANCE_ACTION`。
5. 引用句点名 C03、消息主课程是 C02 时，判断写到 C03。
6. 持有亲身经验的课程不在可选课程中；每人至少 3 门可选。
7. `network_experiences` 与 `ACCOUNTS` 没有相同句子。
8. `evidence_used` 含未读或提交后才读的 ID 时校验失败。
9. `--no-private-review` 下不产生 `private_reconsideration` 事件；不加 `--recall-appraisals` 时决策请求里没有 `my_assessed_course_attributes`。
10. `network --baseline` 载入的开场快照哈希与基准一致。
11. 回归：不加新开关时，归档的 v3 大二自然组（`v3-y2-s42`）逐事件重放与原记录一致；v4 同理。

---

## 4. 试跑

用 `pilot`（6 人）分别跑：v3e 完整、v3e 无反思、v3e 无记忆回顾。检查：
- 逐主张通过率 ≥ 95%
- 同伴来源课程属性更新中，引用句为 `question` / `intention` / `concern` 的比例 = 0
- 至少 2 条学生消息含 `experience` 或 `relayed` 句子
- 没有学生选到自己修过的课
- 无反思组没有 `private_reconsideration` 事件；无记忆回顾组决策请求中没有 `my_assessed_course_attributes`
- 消融组开场哈希与 v3e 完整组一致

---

## 5. 正式运行（每个年级）

| 步骤 | 阶段 | 运行名（大二为例） | 关键参数 |
|---|---|---|---|
| 1 | 自然组 | `v3e-y2-s42` | 共同参数 |
| 2 | 独立组 | `v3e-y2-s42-independent` | `isolation --baseline v3e-y2-s42` |
| 3 | 12 人名额学长答复 | `v3e-y2-s42-advice-limit12` | `peer-advice ... --reply-slots 12` |
| 4 | 消融 A1：无反思 | `v3e-y2-s42-noreview` | `network --baseline v3e-y2-s42 --no-private-review` |
| 5 | 消融 A2：无记忆回顾 | `v3e-y2-s42-norecall` | `network --baseline v3e-y2-s42`，**不加** `--recall-appraisals` |
| 6 | 核验 | — | `verify-peer-choice-3.py`、`verify_advice.py` |

共同参数：

```
--profile-version 3 --deliberation-window --recall-appraisals --reply-notifications
--require-deadline-choice --appraisal-v2 --academic-year 2|3
--evidence-gate --peer-experience relayed --submission-evidence --cohort year2|year3
```

**年级 GPA 设定**：采用问卷 GPA 设定时加 `--cohort year2|year3`；采用"只给大三提高成绩权重"时按 3321731 的参数。两种都要就各跑一套。**提交前请确定 `--peer-experience` 用 `relayed` 还是 `mixed`**（`mixed` 会让年级对比里混进"手上信息多少"的差别）。

**作业安排与耗时**：步骤 1 完成后，步骤 2、3 可接着在同一作业里跑；步骤 4、5 依赖步骤 1，可以各自单独提交并行。每个年级：自然组约 4–5 小时，独立组约 1 小时，答复约 1 小时，两组消融各约 4–5 小时。两个年级、两张卡并行，总计约 15–18 小时。

---

## 6. 验收指标

| 指标 | 原 v3（大二 / 大三） | v3e 要求 |
|---|---|---|
| 逐主张通过率 | 98.2% / 96.0% | ≥ 95% |
| 提交前同伴来源课程属性更新中，引用全是提问 / 意向 / 顾虑的比例 | 68% / 56% | **0%** |
| 学生消息中含 `experience` / `relayed` 句子的条数 | 约 11 / 9 | ≥ 20 |
| 学生消息总数 | 112 / 47 | 每个年级 ≥ 60（检查大三过少的问题是否缓解） |
| 判断变化发生在提交前的比例 | 81% / 84% | ≥ 80% |
| 人工核读 30 条提交前同伴来源判断变化，"支持 + 部分支持" | — | ≥ 70% |
| 有学生选了自己修过的课 | 存在 | 0 |
| 消融组开场哈希与完整组一致 | — | 一致 |
| 离线逐事件重放 | 通过 | 通过 |

---

## 7. 跑完后的分析（消融部分）

每组消融和 v3e 完整自然组**逐人配对**（同一开场、同一学生）：

| 指标 | 用来回答 |
|---|---|
| 私人复查次数、等待次数、行动预算使用 | 反思环节被拿掉后，学生的行动方式怎样变 |
| 提交时间分布 | 没有反思 / 回顾时，学生是否更早提交 |
| 提交前判断变化条数和人数 | 记忆回顾是否改变读后判断（预计影响小） |
| 提交前首选变化人数、最终偏离开场首选人数、与完整组逐人选课不同的人数 | 环节对最终选择的影响 |
| 提交理由编码：是否提到自己读后的判断、是否提到疑问、`evidence_used` 是否为空 | 环节对"信息怎样进入决定"的影响 |
| 提交时仍有重要疑问的人数 | 反思是否帮助解决疑问 |

**额外的一组对比（不需要多跑）**：如果 v4e 也按同一份代码运行，**v3e vs v4e 就是"首选比较"这个环节的干净消融**（两者开场相同，只差这一机制）。

---

## 8. 交付物

1. 代码改动和测试，附 CHANGELOG（每个开关对应哪些改动）。
2. 试跑结果和第 4 节检查表。
3. 每个运行目录：`run.json`、`study.sqlite`、`summary.json`、`decision-trajectories.json`、`appraisal-v2-analysis.json`（含 `evidence_types`）、作业日志。
4. 第 6 节验收表的实际数值。
5. 同步到 GitHub `main` 分支的 `experiments/december/v3e-results-<日期>/`。

---

## 9. 预期

| 方面 | 预期 |
|---|---|
| 提交前判断变化条数 | 明显减少：无依据的变化被门槛挡掉，这是预期效果 |
| 同伴消息内容 | 经验类句子增加；大三消息量是否回升要看结果 |
| 自然交流后的改选 | 约 1–5 人；原 v3 为 2 / 4，门槛去掉的变化原本没有推动改选 |
| 自然组 vs 独立组差异 | 约 2–6 / 30；原 v3 为 4 / 6 |
| 12 人名额答复 | 与原 v3 接近（建议 vs 无答复 5 / 5）；答复环节不经过读后评价，门槛不作用于它 |
| 消融 A1 无反思 | 复查为 0；可能更早提交、提交时疑问更多；最终选择变化预计很小 |
| 消融 A2 无记忆回顾 | 提交理由中引用课程具体特点的比例可能下降；最终选择变化预计很小（本机 8B 复测为 0/30 对 0/30） |
