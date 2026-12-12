# v4e 大二"无记忆回顾"补跑说明（含提交引用修复）

> 给有实时代码权限的 AI 执行。2026-12-12。代码基准：GitHub `main` 分支 `experiments/december/share-r2-20261211/`（第四轮代码 `cc6a365`）。

## 1. 失败情况

| 运行 | 作业 | 结果 | 原因 |
|---|---|---|---|
| `v4e-y2-s42-norecall` | 3328277（合并作业中的无记忆回顾部分） | 失败：`required_deadline_submission` S13 | S13 提交时 `evidence_used=["511","handbook-C01","handbook-C01","handbook-C01"]`，同一来源重复 3 次 |
| `v3e-y3-s42`（参考） | 3326628 | 失败：S13、S19 | S13 `evidence_used` 里 `handbook-C02` 重复 3 次；S19 引用了自己持有的经验 `experience-S19` |

S13（v4e 大二）在第 2 天 09:00 到截止共 7 个时点提交都被判 `invalid submission citation`（事件 1431–1581），每次温度 0 下回答相同，最后没有提交，整组验收失败。

## 2. 原因（代码位置）

- `backend/peer_choice/model.py` 约第 254–258 行：`evidence_used` 的可选 ID 只包含 `source_type` 为 `official` 或 `peer statement` 且已读的来源，**不包括学生自己持有的转述经验**（`source_type='relayed'`，`read=-1`）；可选列表为空时退化为任意字符串。
- 同一处 `maxItems=min(4,len(ids))`：和读后评价一样，引导解码不执行数组数量 / 去重限制。
- `model.py` 约第 327–330 行：`len(set(ids))!=len(ids)` 或含不在列表中的 ID，就整条提交判为无效；在截止时点没有兜底，学生会因此没有任何提交。

## 3. 修改

1. **允许引用自己持有的经验**：`eligible_submission_evidence` 加入本人 `seen` 中 `source_type` 为 `relayed` / `firsthand` 的条目（它们是学生一开始就知道的信息）。可选列表为空时不提供 `evidence_used` 字段，而不是退化为任意字符串。
2. **完全相同的 ID 去重后再校验**（与读后评价第四轮的处理一致）：保留首次出现的顺序；记录 `submission_evidence_raw`（原始输出）和 `submission_evidence_deduplicated`（去掉的个数）。
3. **引用来源出错不再导致没有提交**：去重后仍含不在可选列表中的 ID 时，提交本身照常生效（课程选择合法），`evidence_used` 只保留合法 ID，另记 `submission_evidence_invalid`（被剔除的 ID 列表）。引用来源只是附带记录，不应决定学生能否提交。
4. `review_run.py` 的质量报告增加三项计数：去重次数、剔除非法引用次数、引用了自己持有经验的人数。

## 4. 测试

1. `["511","handbook-C01","handbook-C01","handbook-C01"]` → 提交成功，`evidence_used=["511","handbook-C01"]`，去重计数 2。
2. 引用 `experience-S19`（本人持有）→ 合法。
3. 引用他人的 `experience-S05` 或未读 ID → 提交成功，该 ID 进入 `submission_evidence_invalid`。
4. 回归：用新代码离线重放 `v4e-y2-s42`、`v4e-y3-s42`、`v4e-y2-s42-noreview`、`v4e-y3-s42-norecall`，事件和提交与原记录完全一致（这些运行中没有出现过引用错误，修改不应改变它们）。

## 5. 补跑

只补一组：

```
network v4e-y2-s42-norecall --baseline v4e-y2-s42
  --academic-year 2 --cohort year2 --require-deadline-choice --appraisal-v2
  --profile-version 4 --deliberation-window --reply-notifications
  --evidence-gate --peer-experience relayed --submission-evidence
  --share-opportunity --balanced-experience
```

- **不加** `--recall-appraisals`（这是本组要关掉的环节）。
- 输出目录用新名字或先移走旧的失败目录，避免与失败记录混在一起。
- 消融的配置比较允许 `code_hash` 不同（记录两边的值）；开场快照哈希必须与 `v4e-y2-s42` 一致。
- 预计约 2 小时。

## 6. 验收

- 30 人全部提交；逐主张通过率 ≥ 95%；不合规更新 0；开场哈希与完整组一致；离线回放通过。
- 报告与完整组 `v4e-y2-s42` 逐人比较的 `different_final_choices`。

## 7. 可选：v3e 大三

同一修复也能解决 v3e 大三自然组的失败。v3e 只作稳健性检验，是否补跑由研究者决定；如补跑，需依次运行自然组 → 独立组 + 12 人名额答复 → 两组消融。
