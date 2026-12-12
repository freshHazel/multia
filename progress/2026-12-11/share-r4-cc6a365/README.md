# 第四轮 HPC 提交记录

代码版本为 [cc6a365](https://github.com/freshHazel/multia/commit/cc6a365)。[第四轮原始说明](v3e_v4e引用重复修复说明_第四轮.md) 取自实验说明分支的提交 `033a186`。[修改及数量上限核查](../../../experiments/december/share-r2-20261211/CHANGELOG.md) · [新增回归测试](../../../experiments/december/share-r2-20261211/tests/test_appraisal_limits.py)

## 部署和测试

从仓库导出上述提交的实验子目录，在 HPC 新目录解包。校验源码清单后执行单元测试。本地与 HPC 各通过 17 项测试。以下命令中的提交号固定为当次部署版本。

```bash
set -o pipefail
git archive cc6a365:experiments/december/share-r2-20261211 | ssh myxjtluserver '
  cd /gpfs/work/int/zhiruifan20/fmp/course-choice-30 &&
  mkdir share-r4-cc6a365 &&
  cd share-r4-cc6a365 &&
  tar xf - &&
  sha256sum --quiet -c SOURCE.sha256 &&
  /gpfs/work/int/zhiruifan20/fmp-llm/envs/fmp-app-py312/bin/python -m unittest discover -s tests
'
```

逐事件回放了旧版 v3/v4 大二自然组（1,857 和 2,170 个事件）及第三轮 V3e/V4e（307 和 393 个事件），四组均与归档一致。按第四轮规则另行复算第三轮原始回答，V3e 通过 54/54，V4e 通过 70/70。

## 作业提交

在 HPC 登录终端中执行了以下操作。调度器先提交 V3e 和 V4e 六人试跑。两项均通过验收后，再按 [dispatch.py](../../../experiments/december/share-r2-20261211/dispatch.py) 中的依赖关系提交后续实验。

```bash
cd /gpfs/work/int/zhiruifan20/fmp/course-choice-30/share-r4-cc6a365 || exit 1
nohup /gpfs/work/int/zhiruifan20/fmp-llm/envs/fmp-app-py312/bin/python -u dispatch.py >dispatch.log 2>&1 </dev/null &
echo $! >dispatch.pid
```

北京时间 2026-12-11 23:54，V3e（3326316）与 V4e（3326317）均在运行。[提交回执](receipts.json) · [调度日志](dispatch.log) · [Slurm 状态快照](jobs.txt)
