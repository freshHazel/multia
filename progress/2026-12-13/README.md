# 12 月 13 日实验结果与部署状态

快照时间见 [snapshot-time.txt](snapshot-time.txt)，作业状态见 [jobs.psv](jobs.psv) 和 [queue.psv](queue.psv)。所有数据来自合成学生模拟。

## 已完成：大二关闭记忆回顾，提交引用修复后重跑

作业 **3330910** 于北京时间 2026-12-13 12:00:50 完成，退出码为 `0:0`，耗时 1 小时 48 分 10 秒。

- [完整原始数据、数据库、运行源码与日志](norecall-citationfix/experiment.tar.zst)
- [核验摘要](norecall-citationfix/verification.json) · [离线回放结果](norecall-citationfix/offline-replay.json) · [质量报告](norecall-citationfix/v4e-quality.json)
- [对应源码](../../experiments/december/v4e-y2-norecall-citation-fix)
- [逐人回放下载](https://raw.githubusercontent.com/freshHazel/multia/main/experiments/oral/frontend/public/sharing.html) · [分年级汇总下载](https://raw.githubusercontent.com/freshHazel/multia/main/experiments/oral/frontend/public/v4-summary.html)

两份 HTML 下载到同一目录后可离线切换。逐人回放已加入“大二 · 关闭记忆回顾（引用修复）”，共八个验收通过的正式条件。原先失败的运行仍保存在 12 月 12 日归档及汇总中。

| 核验项目 | 结果 |
| --- | --- |
| 最终提交 | 30 / 30 人 |
| 原始事件 / 模型调用 | 1547 / 616 |
| 离线回放 | 事件、快照、调用、最终状态全部一致 |
| 与原自然组的私人开场哈希 | 一致 |
| 主张通过率 | 100% |
| 学生消息 / 经验消息 | 33 / 23 条 |
| 提交前评价更新 | 76 次 |
| 提交时引用证据 | 29 人 |
| 偏离本人开场首选 | 0 人 |
| 与自然组最终选课不同 | S01，共 1 人 |

本次重跑修复提交引用处理，源码哈希与原自然组不同；配对比较保留这一版本差异。相同开场不代表运行源码完全相同。

## 已部署，快照时仍在排队

| 作业号 | 内容 | 状态 |
| --- | --- | --- |
| 3332875 | 第四轮温度重复 T1，大二，5 个种子 | PENDING，Priority |
| 3332876 | 第四轮温度重复 T1，大三，5 个种子 | PENDING，Priority |
| 3332877 | T2 大三，3 个自然 / 独立配对 | PENDING，Dependency |
| 3332962 | 软件设计 71、智能系统 68，v4 大二 | PENDING，Priority |
| 3332963 | 同上，v4 大三 | PENDING，Priority |
| 3332964 | 同上，v4e 大二 | PENDING，Priority |
| 3332965 | 同上，v4e 大三 | PENDING，Priority |

对应发布源码与部署记录：[第四轮温度重复](../../experiments/december/temperature-reps-r4-20261213/DEPLOYMENT.md)、[71/68 分完整实验](../../experiments/december/marks71-68-v4-v4e-20261213/DEPLOYMENT.md)。这些作业尚无已完成的新结果。重复作业 3331381 已在启动前取消。

在本目录运行 `shasum -a 256 -c SHA256SUMS` 校验本批文件。
