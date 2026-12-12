# 第四轮经验分享 · 12 月 12 日 17:52 北京快照

[下载完整归档](experiment.tar.zst) · [校验码](SHA256SUMS) · [全部作业及退出码](jobs.psv) · [当时的队列](queue.psv) · [消融合并记录](merged-ablation-receipts.log)

打开 [可视化页面](../../../../experiments/oral/frontend/public/sharing.html)（在 GitHub 文件页点 Download raw file，下载后用浏览器打开）。页面包含正式结果、六人试跑、学长答复和全部 19 个作业的历史状态。

v4e 大二、大三自然组分别产生 24、26 条经验消息，各有 1 人偏离开场首选。v3e 大二自然组产生 17 条经验消息，0 人偏离开场首选。v3e 大三自然组的 S13、S19 缺少截止提交，作业验收失败，证据保存在归档内。

归档包含本轮运行所用源码、调度回执、日志、已有报告及数据库。运行中数据库使用 SQLite 在线备份分别读取，属于这一时点附近的过程快照。

在本目录校验并解压：

```sh
shasum -a 256 -c SHA256SUMS
mkdir -p snapshot
zstd -dc experiment.tar.zst | tar -xf - -C snapshot
```

逐人轨迹、消息、评价及数据库位于 `snapshot/artifacts/fmp-peer-choice-3/<实验名>/`。可在原有研究界面导入该目录的 `run.json` 查看逐事件回放。
