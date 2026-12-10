# 选课决策过程模拟实施记录

## 2026-11-28 的启动基线

活跃仓库是 `projects/fmp_f`，分支为 `master`。起始 HEAD 为 `9201228`，工作树已有未提交代码、测试和研究文档。迁移前将这些文件保全为提交 `5c554d7f4373b1bfd7d2f740c211846be60b944a`，标签为 `pre-fmp-process-rebuild-20261128`。本地实际入口为 `scripts/time.slurm` 和 `scripts/time-transfer.sh`。起始 Python 回归结果为 31 passed。

`/Users/fzr/fmp/backups/process-20261128` 保存可恢复的 Git bundle、原工作树状态，以及 models、downloads、incoming、outputs、项目 artifacts 和原始 zip 的副本。复制后已逐文件执行 SHA256 校验。source.bundle 的 SHA256 为 `781b184c5b15142b6fa387de0af10c250cf7d0fa5db16ec75e6dbb3d0a6f60df`。SHA256SUMS 自身的 SHA256 为 `efbbed257d8263fd2d5aa9d2fae81e1671a65c37f18440c28a6c6748eb313b0a`。在备份目录用 `shasum -a 256 -c SHA256SUMS` 复核非 Git 文件。用以下命令恢复到新目录。

```sh
git clone /Users/fzr/fmp/backups/process-20261128/source.bundle /private/tmp/fmp-pre-process
git -C /private/tmp/fmp-pre-process switch --detach pre-fmp-process-rebuild-20261128
```

| 范围 | 分类与调用关系 |
|---|---|
| backend/domain.py、decision.py、interaction/population.py | keep/reuse。课程约束、合成人口与独立研究者评分 |
| interaction/runtime.py、peer.py、inference.py、interface.py | modify/migrate。事务调度、可执行选项和实际请求 |
| student_view.py、request_audit.py、opportunities.py | 新增。独立学生投影、传输请求检查、重叠时段的偶遇抽样 |
| frontend/src、scripts 下的数据分析和回放 | modify/migrate。显式选择运行包、观察者分项和时序比较 |
| 原 README、旧运行命令 | archive。历史说明保存在标签中，当前 CLI 帮助只列新版实验和显式回放 |
| 旧结果、问卷、旧 HPC 部署及环境 | 保留备份及原位置。此次未删除共享远程文件 |
| 可删除文件 | 尚未批准任何不可恢复清除，历史研究包不作为新协议数据 |

## 已验证的真实记录

| 运行 | 环境 | 观察 |
|---|---|---|
| process-smoke-2-s42 | 本地 8B，早期开发快照 | 2 人、11 个事件、5 次模型调用 |
| process-smoke-4-s43 | 本地 8B，早期开发快照 | 4 人、44 个事件、28 次调用、29,919 tokens；7 次查手册；1 次无效评价，重试 1 次；3 人提交，1 人暂缓；无发送 |
| process-pilot-2-s42 / process-isolation-2-s42 | 本地 8B，同一代码与开场的配对验证 | 自然组 12 次调用、12,720 tokens，隔离组 10 次调用、10,988 tokens；两组各 4 次无效动作。自然组 1 条已送达消息、0 次阅读。隔离组记录 2 次受条件抑制的偶遇 |
| process-pilot-2-14b-42 | HPC 两人 pilot，作业 3242185 | gpudebug，RTX 3090 24 GiB，vLLM 0.8.5.post1，作业耗时 2 分 49 秒，退出码 0。31 个事件、15 次调用、17,128 tokens，3 次无效动作、2 次重试。消息事件 27 在第 2466 分钟发送，第 2467 分钟送达，截止未读。S01 提交 Data Practice，S02 暂缓 |

配对开场哈希为 `9304995521ca79b0fcead6bbd413ec9ba7435381e03b3e50658895b604c8cd26`。本地 8B 的不同开发快照分别用独立 run ID 和 code_hash 保留。HPC pilot 使用 release `93cc1bce8238d163`，本地路径为 `artifacts/time/hpc/process-pilot-2-14b-42.json`。该包已通过回传校验、观察者评分复算和逐事件来源审计。55 项 Python 测试与 3 项前端测试通过；这些数字含迁移前的历史协议回归。前端通过生产构建。四人早期开发包已用断网的无头 Chrome 验证选人及拖动时间线。

HPC 发送者原话中询问 “the specific projects involved and how the course prepares students for real-world data analysis tasks”。该消息的送达日志有对应受众，没有读回执，因而不能用于推断接收者的观点。四人 8B 样本中，S02 查到的 Intelligent Systems 手册原文为 “The current handbook lists laboratory work and an individual written exam.”。记录支持评价考核形式，无法单独支持每周工时或本人成绩预测。

## 实施差距和适用范围

HPC pilot 有两次评价动作在声明保留判断时仍提交了数值更新，另一次试图从手册推断同伴意向。引擎拒绝这三次动作。后续代码修订了评价选项，限制当前证据与允许维度。对“已阅读、暂不采纳”保留独立合法出口。新的收件箱窗口、有限回复链和请求泄漏失败状态也已进入本地合同测试。初版 pilot 的性能数据仅适用于当时版本。

首次 20 人正式规模配对的最新调度见下节。独立网络重复及正式辅助实验尚未运行。T01–T50 的逐项证据映射、多方转述的全面验证、跨作业中断恢复实测、语义人工审阅及全部 Profile 筛选项仍待验收。试跑日志和既有回归数量不能替代这些验收证据。正式分析按网络或网络对报告，当前结果只供工程验证。


## 继续实施与最新作业

本地四人开发复验 `process-r2-4-s43` 记录 58 个事件、29 次调用，其中 8 次无效动作。部分评分超出 0–1 范围，部分尝试从手册推断同伴意向。修订版记录具体字段错误，按来源限制评价维度，分开收件及回复预算，并在六条实际发言上限处封口。本地两人 `process-r3-2-s42` 记录 30 个事件、14 次调用、2 次无效动作。

HPC 当前部署为 `52b8e3ff1ea96413`。两人、两天的自然及隔离配对已经封存，本地真实浏览器已验证导入、配对表及时间线回退。开场 SHA256 为 `b9bc99bccd5430c5dbe6bb5bc5e90d81182be4e6b714b2b47d28a9ebf2a80b25`。

| 条件 | 作业号 | 事件 | 调用 | tokens | 无效动作 | 结果 |
|---|---|---:|---:|---:|---:|---|
| 自然 pilot | 3244077 | 32 | 14 | 17,457 | 0 | S01 暂缓，S02 提交 Software Design。2 次偶遇都碰到自主行动预算上限。 |
| 隔离 pilot | 3244094 | 27 | 12 | 15,775 | 0 | S01 保留意见，S02 提交 Software Design。2 次偶遇按条件抑制。 |

两个 pilot 都是零发送。自然组的两个相遇没有触发模型发言选择，不能计为学生主动选择沉默。14B 自然组事件 20 中，模型引用 Data Practice 手册却在理由中讨论 Software Design。原始响应和观察者数值保留。运行后使用 `scripts/review_judgements.py` 导出含事件、课程、原话和风险标记的审阅表；人工复核时应单独判定解释对研究问题的支持程度。

**首个正式规模配对已启动。** 自然组 `process-r3-natural-20-14d-s42`，作业 3244102，已在 sat3090 分区 gpu3090n8 运行。隔离组 `process-r3-isolation-20-14d-s42`，作业 3244104，依赖 `afterok:3244102`。冻结配置为 20 名学生、14 模拟日、seed 42、每名学生 8 次自主调用预算、每作业一块 GPU、上限 90 分钟。Slurm 在 .work 中保留中间库，校验成功后以独占文件名发布 JSON。正式配对尚待双包封存、回传、逐字段比较及语义复核。单对结果只能做探索性描述。

本轮回归为 63 项 Python 与 4 项前端测试通过，包括完整 CLI 的 20 人 14 天 mock 配对、6 条真实发言顺序及封顶、受控暴露四分支和回放重算。按规格编号的证据及余项见 process-contract-checks.md。其余独立网络和正式辅助实验未提交。
