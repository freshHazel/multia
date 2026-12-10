# 补跑实验：要求与参数（2026-12-11）

两组补跑，用来补全论文的三部分：**自然组 vs 独立组**、**不同程度的学长回答**、**大二 vs 大三**。

本目录的脚本和代码都没有在 HPC 上运行过，只在本机做过代码和参数检查（见第五节）。

---

## 一、两组补跑分别解决什么

| 补跑 | 解决的问题 | 产出 |
|---|---|---|
| **A. 分年级独立组** | 已完成的大二、大三 v3/v4 只有自然组，不能分年级比较自然组和独立组 | v4、v3 × 大二、大三，共 4 个独立组 |
| **B. 带年级 GPA 偏好的 v4** | 现有大二、大三只改了提示里的年级数字，开场首选逐人相同，年级差异无从解释 | 大二、大三各一套：自然组、独立组、30 人全员答复、随机 12 人答复 |

---

## 二、补跑 A：分年级独立组

**要求**
- 从已完成自然组的同一份私人开场出发，关闭开场后的同伴交流。其余条件与自然组完全相同。
- 必须使用原 `academic-year-6195eb91/main` 发布目录，不改代码。程序会校验独立组和自然组的代码哈希、`pair_id`、开场快照哈希、`FMP_CODE_COMMIT` 一致，不一致就拒绝运行。

**参数**

| 参数 | 值 |
|---|---|
| 运行目录 | `/gpfs/work/int/zhiruifan20/fmp/course-choice-30/academic-year-6195eb91/main` |
| 阶段 | `isolation`，`--baseline` 指向同版本、同年级的自然组 |
| 运行名 | `v4-y2-s42-control`、`v4-y3-s42-control`、`v3-y2-s42-control`、`v3-y3-s42-control` |
| 对应自然组 | `v4-y2-s42`、`v4-y3-s42`、`v3-y2-s42`、`v3-y3-s42`（已核对：均为 complete，机制和证据校验均通过） |
| 版本参数 | `--profile-version 4`（或 3）`--deliberation-window --recall-appraisals --reply-notifications` |
| 共同参数 | `--academic-year 2/3 --require-deadline-choice --appraisal-v2` |
| `FMP_CODE_COMMIT` | `source-academic-year-6195eb91`（与自然组记录一致） |
| 模型 | Qwen3-14B-AWQ，修订 `31c69efc…`，temperature 0，seed 42 |
| 资源 | sat3090，1 张 GPU，48 GB 内存，限时 3 小时（以往每个独立组约 3 分钟） |

**运行**

```bash
cd /gpfs/work/int/zhiruifan20/fmp/course-choice-30/academic-year-6195eb91
sbatch /path/to/supplement-20261211/run-controls.sh
```

只跑 v4：`VERSIONS=v4 sbatch run-controls.sh`。只跑大三：`YEARS=3 sbatch run-controls.sh`。

**产出**：`main/artifacts/fmp-peer-choice-3/<运行名>/`，内含 `run.json`、`study.sqlite`、`summary.json`、`decision-trajectories.json`。脚本最后会自动执行 `verify-peer-choice-3.py` 离线重放。

---

## 三、补跑 B：带年级 GPA 偏好的 v4

**要求**
1. 30 人全大二、30 人全大三各一套，其余设定都沿用 v4（两天考察期、回复提醒、回顾评价、10 次行动、seed 42）。
2. 按问卷第 6 题设定"升学看重 GPA、优先选成绩有保障的课"的人数：
   - 大二：15 人中 9 人认同 → 30 人中 **18 人**
   - 大三：21 人中 15 人认同 → 30 人中 **21 人**
   - 只从 24 名"现实取舍型"学生里抽，6 名兴趣主导的学生保持不变，对应"一小部分因为兴趣选别的课"。
3. GPA 优先者的目标改为 "Protect my GPA for applications…"，成绩权重设为 0.85–0.99；其他人成绩权重不超过 0.28–0.50。
4. 每人都有四门课的合成预估分（0–100）：基准 C01 68、C02 77、C03 62、C04 71，每人随机 ±4。预估分会随读后评价更新，在决策和学长答复环节对学生可见。
5. 每个年级依次运行四步，各步输入取上一步的结果：

| 步骤 | 阶段 | 运行名（以大三为例） | 回答论文哪一部分 |
|---|---|---|---|
| 1 | 自然组 `network` | `v4-y3-gpa-s42` | 自然交流 |
| 2 | 独立组 `isolation` | `v4-y3-gpa-s42-control` | 自然组 vs 独立组 |
| 3 | 30 人全员答复 `peer-advice` | `v4-y3-gpa-s42-advice` | 回答程度：无回复 / 摘录 / 摘录+建议 |
| 4 | 随机 12 人答复 `peer-advice --reply-slots 12` | `v4-y3-gpa-s42-advice-limit12` | 回答覆盖面：12 人 vs 30 人 |

最后用 `verify_advice.py` 逐人核验第 4 步。

**代码改动**（只在本目录的 `release/` 副本里改，原发布目录不动）

| 文件 | 改动 |
|---|---|
| `backend/peer_choice/year3.py` | 从只支持大三改为大二、大三两个设定（`COHORTS`），人数按问卷比例计算；大三沿用原来的抽样标签，同种子下抽到的人与原 `year3.py` 相同 |
| `backend/peer_choice/__main__.py` | `--cohort` 可选 `year2`/`year3`；允许 `--cohort` 用在独立组（原代码只允许自然组，导致带 GPA 设定的组没法配独立组）；`--cohort` 必须和 `--academic-year` 一致 |
| `backend/peer_choice/engine.py`、`model.py` | 识别两个年级设定 |
| `backend/peer_choice/message_submission.py` | 学长答复和最终提交时，学生也能看到自己的预估分 |
| 其余 | 与 `reply-limit12-893fc393` 完全相同（含 `--reply-slots`） |

**参数**

| 参数 | 值 |
|---|---|
| 共同参数 | `--academic-year 2/3 --cohort year2/year3 --require-deadline-choice --appraisal-v2 --profile-version 4 --deliberation-window --recall-appraisals --reply-notifications` |
| 12 人名额抽样 | 种子 `senior-replies-v1:42:year2/3`，与已完成的 12replies 相同 |
| `FMP_CODE_COMMIT` | 默认 `supplement-20261211-year-gpa-v4`，可改为实际 Git 提交号 |
| 资源 | sat3090，1 张 GPU，48 GB，限时 24 小时（自然组约 4–5 小时，答复阶段约 1–2 小时） |

**运行**

把 `release/` 上传到 HPC，例如 `/gpfs/work/int/zhiruifan20/fmp/course-choice-30/year-gpa-v4`，然后：

```bash
cd /gpfs/work/int/zhiruifan20/fmp/course-choice-30/year-gpa-v4
export FMP_STUDY_CHECKOUT="$PWD"
sbatch /path/to/supplement-20261211/run-year-gpa.sh 2
sbatch /path/to/supplement-20261211/run-year-gpa.sh 3
```

两个年级可以同时排队。也可以把 `#SBATCH --partition` 改成 gpu3090，把一个年级放到另一张卡上。

---

## 四、跑完后看什么

| 论文部分 | 指标 | 来源文件 |
|---|---|---|
| 自然组 vs 独立组 | 两组逐人最终选课不同的人数；各组偏离开场首选的人数；第 0、2、5 天提交人数；提交前读过同伴消息的人数 | 两组的 `decision-trajectories.json`、`study.sqlite` |
| 回答程度 | 同一学生在 无回复 / 仅摘录 / 摘录+建议 三种条件下提交是否不同；新增改选 | `*-advice/summary.json`、`submissions.csv` |
| 回答覆盖面 | 12 人名额与 30 人全员的新增改选对比 | `*-advice-limit12/summary.json` |
| 大二 vs 大三 | 开场首选分布；GPA 优先者与其他人的改选人数分开统计；按预估分最高的课是否被选中 | `run.json` 快照中的 `gpa_first`、`personal_grade_estimates` |
| 提交时仍有疑问 | 三种回答条件下自报仍有重要疑问的人数 | `*-advice/remaining-questions.json` |

---

## 五、本机已做的检查

- 用归档里 v4 大二自然组的配置，在本机构建两个年级的 30 人：年级字段分别全为 2、全为 3；GPA 优先者大二 18 人、大三 21 人；兴趣主导 6 人不变。
- 学长答复和提交环节的学生输入里能看到 GPA 目标和四门课的预估分。
- 参数校验：`--cohort year3 --academic-year 2` 会被拒绝；独立组带 `--cohort` 时可以通过参数检查。
- 两个脚本通过 `bash -n` 语法检查。
- **没有调用模型，也没有在 HPC 上运行。** 第一次提交后，请先看自然组日志确认正常启动。

---

## 六、v3 和 v4 的完整性对照（2026-12-11 更新）

不再运行 30 人全员答复。两个版本都按下表补齐：

| 部分 | v3 | v4 |
|---|---|---|
| 大二、大三自然组（原画像） | ✅ 已有 | ✅ 已有 |
| 大二、大三独立组（原画像） | ✅ 已完成（3321718、3321723） | ✅ 已完成（3321719、3321727） |
| 大二、大三 12 人名额答复（原画像） | ✅ 已有（3319777、3319778） | ✅ 已有 |
| 年级做法 B：大三提高成绩权重 | ⏳ 3321731（v3 部分） | ⏳ 3321731（v4 部分） |
| 年级做法 A：问卷 GPA 设定（大二 18/30、大三 21/30） | ❌ **待提交**：`VERSION=3 sbatch run-year-gpa.sh 2` 和 `VERSION=3 sbatch run-year-gpa.sh 3` | ⏳ 3321777_2 / _3 |

**3321731 需要确认的一点**：这个批次里，大三提高权重的 v3 / v4 是否同时跑了独立组和 12 人名额答复。如果只跑了自然组，要另外补：

```bash
# 在 3321731 的发布目录里，对每个版本（以 v3 为例；运行名按该批次实际命名替换）
bash scripts/peer-choice-3.slurm isolation <自然组运行名>-independent --baseline <自然组运行名> <与自然组相同的参数>
bash scripts/peer-choice-3.slurm peer-advice <自然组运行名>-advice-limit12 artifacts/fmp-peer-choice-3/<自然组运行名>/study.sqlite --reply-slots 12
```

`run-year-gpa.sh` 现在用 `VERSION=3|4` 选择版本（默认 4），并已去掉 30 人全员答复这一步。本机已验证 v3 画像加问卷 GPA 设定后，大二 18 人、大三 21 人为 GPA 优先，年级字段正确。
