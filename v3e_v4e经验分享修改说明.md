# v3e / v4e 经验分享修改说明（第二轮）

> 给有实时代码权限的 AI 执行。2026-12-11。
> 代码基准：GitHub `main` 分支 `experiments/december/e-ablations/`（v3e、v4e、消融共用的代码）。行号按该目录当前版本，修改前请对照 HPC 上的实际文件。
> 改完后 v3e 和 v4e 都要重新试跑，通过后再提交正式作业。

---

## 1. 为什么要改

v4e 六人试跑（作业 3322295，2026-12-11 13:48 结束）：

| 指标 | 结果 | 门槛 |
|---|---|---|
| 逐主张通过率 | 100% | ≥ 95% ✅ |
| 不合规的课程属性更新 | 0 | 0 ✅ |
| 选了自己修过的课 | 0 | 0 ✅ |
| 提交前更新 / 全部更新 | 17 / 18 | — |
| 私人复查 | 6 | — |
| 提交时引用来源的人数 | 6 | — |
| **含经验的学生消息** | **1 / 14** | **≥ 2 ❌** |

试跑判为失败，两组消融没有运行；依赖它的 v4e 正式作业（3323977、3323978、3323979、3323980、3323983、3323984，以及之后的 A2、T1、T2）不会启动。

**原因**（看了全部 15 条消息和学生状态）：
1. 6 人中只有 2 人持有转述经验（S03 持 C03、S06 持 C02）。`network_experiences.py` 的 `allocate()`（约第 38–80 行）按 `round(n*12/30)` 决定持有人数，从打乱的 20 条经验里每人随机抽 1 条，**课程分布是随机的**。
2. S06 在发送菜单里看到了自己的经验，主动分享了 1 条（"A Year 4 student mentioned that C02 involves three individual design exercises…"），说明分享机制有效。
3. S03 只在回复别人的问题时有机会说，但别人问的是 C01 和 C04；`relevant()`（约第 82–86 行）只在对方问到持有者那门课时才提示经验，S03 就只能回答不知道。
4. 照这个比例推算，30 人正式运行可能只有约 10 条经验消息，原定正式验收"≥ 20 条"也很可能达不到。

---

## 2. 要做的三项修改

### 修改 1：持有者在考察期内有一次专门的分享机会（可以发到群里）

**新开关**：`--share-opportunity`（v3e、v4e 都打开）。

1. **新增事件类型** `share_opportunity`：
   - 只给持有转述经验的学生（`state['seen']` 中 `source_type` 为 `relayed` 或 `firsthand` 的条目）。
   - **每人只安排一次**，时间在第 0 天 13:00 到第 1 天 18:00 之间，用 `random.Random(f"share:{seed}:{actor}")` 抽取，并调用现有的 `next_awake()` 保证在本人清醒时段内。必须早于第 2 天 09:00 的提交开放时间。
   - 在 `engine.py` 初始化日程处添加（参考现有 `encounters()`、`situation.calendar()` 的写法，约第 95–110 行）。
   - **独立组不安排**（`stage=='isolation'` 时跳过），独立组没有同伴可分享。
   - 消融组（`network --baseline`）照常安排，和完整组一致。
2. **把它加入决策事件集合**：`engine.py` 第 18–19 行的 `DECISIONS` 加入 `share_opportunity`。
3. **菜单**（`model.py`，在处理 `encounter` / `reply_opportunity` 的分支旁边新增）：
   - 上下文：`my_shareable_accounts`（本人持有的全部经验，含课程、主题、文本、类型），`contacts`（本人联系人），`group_available`。
   - 可选动作：`share_group`（发到学生群，所有人收到）、`share_contact`（发给一个联系人，`to` 从联系人里选）、`none`（不分享）。`share_*` 需要填写 `text`。
   - 提示语："You hold the account(s) in my_shareable_accounts. You may share a concrete detail with the student group or with one contact, or decide not to share. Attribute a relayed account to the student who told you. Use your own words."
4. **执行**（`engine.py` 处理决策结果处）：
   - `share_group`：按现有群消息的方式写入一条 `sent`，`channel='group'`，收件人为全部学生（与现有群聊逻辑相同，包括送达、预览、回复机会）。
   - `share_contact`：按现有私信方式写入。
   - 新增 payload 字段 `share_opportunity=True`，方便统计。
   - **不消耗常规行动预算**（与偶遇、回复机会一致）。
5. **记录**：每次分享机会的结果（分享到哪里、原文、未分享时的理由）写入事件 payload。

### 修改 2：12 名持有者均匀分到四门课

改 `network_experiences.py` 的 `allocate()`：

1. 持有人数不变：`relayed` 模式下 `round(n*12/30)`（30 人时 12 人）。
2. **按课程轮流分配**：把持有者依次分给 C01、C02、C03、C04、C01……，30 人时每门课正好 3 人。
3. **同一门课的持有者拿不同主题**：每门课有 5 个主题，从中按固定种子抽取不重复的主题分给这门课的 3 位持有者。
4. 用 `random.Random(f"network-experience-balanced:{seed}")` 决定持有者人选和主题，**两个年级用同一组持有者编号和同一套课程–主题分配**（保证年级对比时信息条件相同）。
5. `mixed` 模式（本轮不用）保持原逻辑即可，但不要因修改而报错。
6. 新开关 `--balanced-experience`（打开时用新分配；不打开时保持原分配，保证旧试跑可复现）。
7. 六人试跑时 `round(6*12/30)=2`，按轮流规则这 2 人分别持有 C01、C02 的经验。

### 修改 3：调整验收门槛

改 `review_run.py`（约第 57–79 行）：

1. **新增统计**写入 `v4e-quality.json`：
   - `holders`：持有经验的学生数
   - `holders_shared`：至少发过一条含 `experience` / `relayed` 句子消息的持有者人数
   - `share_opportunities`：安排的分享机会次数；`share_group` / `share_contact` / `share_none`：各自次数
   - `experience_messages_by_course`：按课程统计的经验消息条数
2. **试跑门槛**（`cfg['stage']=='pilot'`）改为：
   - 逐主张通过率 ≥ 95%
   - `experience_messages >= 1` **且** `holders_shared >= 1`
   - `share_opportunities == holders`（每个持有者恰好一次分享机会）
   - `invalid_updates == 0`、`completed_course_choices == 0`
3. **正式运行验收**（`network` 阶段，完整组）：
   - `experience_messages >= 10` **且** `holders_shared >= holders/2`（30 人时至少 6 人）
   - 不满足时**不中止作业**，只在报告中写 `acceptance: false` 和原因；后续独立组、消融、答复照常运行（数据仍可用于其他分析），由人工决定是否采用。
   - 满足时写 `acceptance: true`。
4. 消融组（`ablation_of` 有值）和独立组不检查经验门槛。

---

## 3. 版本标识

- `cfg['pair_id']` 在打开 `--share-opportunity` 时追加 `-share`，打开 `--balanced-experience` 时追加 `-balanced`。
- 这两个开关会改变开场之后的日程和持有者分配，**所以 v3e、v4e 的完整组、独立组、消融、温度重复都要用新开关重新运行**；之前的 v4e 试跑结果只作记录。

---

## 4. 测试（`tests/test_v4e.py`、`tests/test_ablation.py` 增加）

1. 30 人、`relayed` + `--balanced-experience`：持有者 12 人，每门课 3 人，同课程主题不重复；大二、大三持有者编号和课程–主题分配完全相同。
2. 6 人：持有者 2 人，分别持 C01、C02。
3. 每个持有者恰好 1 个 `share_opportunity` 事件，时间在第 0 天 13:00 到第 1 天 18:00，且在本人清醒时段；非持有者没有。
4. `isolation` 阶段没有 `share_opportunity` 事件。
5. `network --baseline` 的消融组与完整组的 `share_opportunity` 时间完全相同。
6. 选择 `share_group` 后，所有其他学生收到送达和预览，并按现有规则产生回复机会；`share_contact` 只送达给一人。
7. 分享机会不改变 `discretionary` 计数。
8. `review_run.py`：构造 holders=2、holders_shared=1、experience_messages=1 的试跑结果时通过；holders_shared=0 时失败；`share_opportunities != holders` 时失败。
9. 回归：不加 `--share-opportunity`、`--balanced-experience` 时，之前归档的 v4e 试跑（3322295）和旧 v3 / v4 大二自然组逐事件重放一致。

---

## 5. 重新提交

1. **取消**仍在排队、依赖旧试跑的作业：
   ```bash
   scancel 3323975 3323976 3323977 3323978 3323979 3323980 3323981 3323982 3323983 3323984 3323985 3323986 3323987
   ```
   以及 `dispatch.py` 之后提交的其他 v3e / v4e / 温度重复作业（以 `receipts.json` 为准）。停止 `dispatch.py` 进程，删除或重置 `receipts.json` 中对应条目。
2. 如果 v3e 试跑 3322293 还在排队，也取消，用新代码重新试跑。
3. **重新试跑**：v3e、v4e 各一个六人试跑，参数在原来基础上加 `--share-opportunity --balanced-experience`。
4. 两个试跑都通过后，用 `dispatch.py` 按原拆分方式提交：完整组 N → 独立组 + 答复 P、消融 A1、消融 A2；温度重复 T1、T2 依赖 v4e 的 N。
5. 正式运行共同参数：
   ```
   --academic-year 2|3 --cohort year2|year3 --require-deadline-choice --appraisal-v2
   --profile-version 3|4 --deliberation-window --reply-notifications --recall-appraisals
   --evidence-gate --peer-experience relayed --submission-evidence
   --share-opportunity --balanced-experience
   ```
   （A2 去掉 `--recall-appraisals`；A1 加 `--no-private-review`。）

---

## 6. 跑完后检查

| 项目 | 要求 |
|---|---|
| 试跑：经验消息 ≥ 1，至少 1 名持有者分享，每个持有者恰好 1 次分享机会 | 必须 |
| 正式：经验消息 ≥ 10，12 名持有者中至少 6 人分享 | `acceptance` 字段 |
| 正式：每门课都有经验消息 | 报告即可 |
| 逐主张通过率 ≥ 95%，不合规更新 0，选修过的课 0 | 必须 |
| 离线逐事件重放 | 必须 |

---

## 7. 预期

- 每个持有者至少有一次不依赖别人提问的分享机会，并且可以发到群里，预计会有一半以上的持有者分享，经验消息明显增加。
- 群里分享的经验会被很多人读到，提交前读到经验类信息的学生会增多，"有依据的同伴来源判断变化"也会增加。
- 四门课都有人持有经验，别人问到哪门课都更可能有人能答。
- 门槛降到 10 条 / 一半持有者，是按 12 名持有者、每人一次专门分享机会估计的现实水平；仍能保证经验确实在网络里流动。
