# v3e / v4e 引用重复问题修复说明（第四轮）

> 给有实时代码权限的 AI 执行。2026-12-11。代码基准：GitHub `main` 分支 `experiments/december/share-r2-20261211/`（含提交 `ba0bfa1`）。

## 1. 第三轮为什么没修好

第三轮试跑（3325858 v3e、3325859 v4e）结果与第二轮完全相同：通过率 90.74% / 87.14%，失败全部是 `DUPLICATE_ID`（v4e 连带 `COMPARISON_CITATION`）。

已核对 v3e 第三轮数据库：
- 事件 231 的请求 schema 中，更新分支的 `evidence_ids` 已是 `{"items":{"enum":["226:1"]},"maxItems":1,"minItems":1,"type":"array"}`。
- 模型回答仍是 `['226:1','226:1']`；事件 239 是 `['232:1','232:1','232:1']`。
- 两个事件的回答与第二轮**逐字相同**。

**结论**：vLLM 的引导解码没有执行数组的 `maxItems`（以及 `uniqueItems`）限制，只执行了元素的 `enum`。所以靠改 schema 的数量限制无效。早先答辩版实验中"19 次回答写了 4 条疑问，超过 `maxItems=3`"也是同一原因。

## 2. 修改（二选一，推荐方案 A）

### 方案 A（推荐）：完全相同的编号去重后再校验

在 `appraisal_v2.py` 的 `evaluate()` 中，调用 `error_code()` 之前：

```python
ids = c.get('evidence_ids')
if isinstance(ids, list) and all(isinstance(i, str) for i in ids):
    unique = list(dict.fromkeys(ids))
    if len(unique) != len(ids):
        c = dict(c, evidence_ids=unique)
        dedup = len(ids) - len(unique)
    else:
        dedup = 0
```

- 只去掉**完全相同**的编号，保留首次出现的顺序；去重后的编号仍必须全部在可选范围内，其余校验不变。
- 在该主张的记录行写入 `deduplicated_ids: <去掉的个数>`，`raw_evidence_ids` 保存原始输出。
- 理由：重复引用同一句话不改变证据内容；原始输出完整保留，可审计。
- `check_comparison()` 不用改：主张不再因重复作废，`COMPARISON_CITATION` 的连带失败会消失。
- `review_run.py` 的报告增加 `deduplicated_claims`（发生去重的主张数）和 `deduplicated_ids`（去掉的编号总数）。

### 方案 B：门槛分支改用单个编号字段

在 `evidence_gate.py` 的 `writing_branches()` 中，更新分支不再用数组，改为 `evidence_id`（字符串 enum，只能选一个句子），`evaluate()` 里再转成 `[evidence_id]`。引导解码对 enum 是执行的，所以不可能重复。代价：门槛分支每条主张只能引用一句。

## 3. 测试

1. 构造 `evidence_ids=['226:1','226:1']` 的主张：方案 A 下通过校验，记录 `deduplicated_ids=1`、`raw_evidence_ids` 为原值。
2. 构造 `['226:1','999:9']`（含不在范围内的编号）：仍然返回 `EVIDENCE_ID`。
3. 用第三轮 v3e 事件 231、239 和 v4e 事件 301 的原始请求和回答离线重算：主张全部采纳，v4e 事件 301 不再出现 `COMPARISON_CITATION`。
4. 回归：旧 v3 / v4 大二自然组、第三轮试跑的离线重放仍逐事件一致（去重只影响评价结果的判定，不改变已保存的模型回答）。

## 4. 重新试跑和提交

1. 用修改后的代码重跑 v3e、v4e 六人试跑。
2. 验收：逐主张通过率 ≥ 95%、经验消息 ≥ 1、至少 1 名持有者分享、每个持有者恰好一次分享机会、不合规更新 0、选修过的课 0。报告里列出去重次数。
3. 通过后用 `dispatch.py` 提交正式作业和温度重复。

## 5. 预期

按第三轮数据离线估算：v3e 5 条、v4e 9 条重复引用的主张都会被采纳，通过率约 100%；v4e 的 8 次 `COMPARISON_CITATION` 消失。经验分享部分（5 / 6 条经验消息、2 / 2 名持有者分享）不受影响。

## 6. 其他依赖数量限制的地方（顺带检查）

既然引导解码不执行 `maxItems`，请检查代码中其他依赖它的字段，例如读后评价的 `questions`（`maxItems=3`）、`claims`（`maxItems=MAX_CLAIMS`）、提交时的 `evidence_used`（最多 4 个）。这些地方现有的事后校验会把超限判为失败；如果某处没有事后校验，要补上，或像方案 A 一样明确处理并记录。
