# 第四轮最终归档

北京时间 12 月 12 日 23:19，队列已清空。[全部 19 个作业的状态和退出码](jobs.psv) · [完整实验、数据库和日志](experiment.tar.zst) · [SHA-256](SHA256SUMS)

v4e 大二和大三的自然组、独立组、学长答复和关闭私人反思条件均已完成。关闭记忆回顾条件中，大三通过验收，大二因 S13 缺少截止提交而失败。大二合并作业 3328277 的关闭私人反思部分通过验收。此前 v3e 大三自然组也因 S13、S19 缺少截止提交而失败，相关日志一并归档。

[下载答辩版逐人回放](https://raw.githubusercontent.com/freshHazel/multia/main/experiments/oral/frontend/public/sharing.html) · [下载分年级汇总与学长答复](https://raw.githubusercontent.com/freshHazel/multia/main/experiments/oral/frontend/public/v4-summary.html)。将两份 HTML 保存在同一目录即可离线切换。回放包含七个验收通过的 v4e 正式条件，每个条件 30 名学生。

在本目录执行：

```sh
shasum -a 256 -c SHA256SUMS
mkdir -p snapshot
zstd -dc experiment.tar.zst | tar -xf - -C snapshot
```

各条件的证据在 `snapshot/artifacts/fmp-peer-choice-3/`，包括失败条件的逐人记录。运行源码、调度日志和回执在快照根目录。
