# FMP 迁移与恢复清单

活跃工程是 `/Users/fzr/fmp/projects/fmp_f`。其上层工作区不是 Git 仓库。

|范围|处理与依据|
|---|---|
|课程和约束|保留 domain、decision 的课程/画像结构和硬约束函数。保留既有四门英文课程、手册材料、React/Vite 工程和 Python 环境。|
|研究引擎|旧 formal、research、engine、worker、固定轮次 interaction simulation/model/bundle 和旧 API 随原目录归档。新版 CLI 只导入时间协议。|
|实验和输出|本地原 artifacts 整体归档，包含 batch、final-batch、verified-batch、formal、research-verification、synthetic20 和 hpc-interaction。旧 data、前端页面、脚本、测试、文档均保留历史副本。|
|历史库|旧 fmp.sqlite、fmp-cloud.sqlite、HPC 回放 viewer.sqlite 归档后通过 SQLite integrity_check。旧 fmp.sqlite 中的 survey_participants 为 34 条，不用于新版画像。|
|问卷|74 份完整答卷、70 份严格完整排序分别记录。Q3 用 73 份有效多选答卷，Q8 与 Q10 用各自 74 份作答。旧问卷模板、码本和处理脚本归档。最新清洗表、70 行 CSV、统计工作簿保留在工作区 outputs，下游仅使用汇总。|
|安装副本|先前工作区根部的 fmp_f 分发副本移至备份目录 distribution-checkout。原压缩包、安装缓存、模型和安装日志保留。|
|HPC|账号私有旧源码、脚本、数据库和实验结果在旧作业完成后归档。新运行使用 time-code 的白名单版本目录和 artifacts/time。未移动 Qwen 权重或 Python/vLLM 环境。|

## 本地恢复

Git 标签 `pre-74agent-cleanup-20261126` 对应 `86b602b926ad177a52bfe0f4f9a573ccf57df80c`。工作区归档目录为 `/Users/fzr/fmp/backups/pre74-20261126/`。workspace.tgz 包含当时的未跟踪数据、模型缓存及私有文件。code.bundle 保存已提交的代码历史。SHA256SUMS 与 members.txt 分别用于校验和查找归档成员。

实际验证包括校验两份归档、从独立 bundle 克隆并检出标签，以及从 tar 解出旧主数据库和问卷输出目录并与原文件逐字节比较。恢复命令见项目 README。备份与工作区在同一台 Mac。

## HPC 恢复

归档目录是 `/gpfs/work/int/zhiruifan20/fmp-history/`。pre-time-20261127.tar.gz 是首次只读盘点后的项目快照。legacy-final-20261127.tar.gz 是旧作业 3230086 自行完成后的最终归档，另有同名解包目录、成员清单和 SHA-256。两个归档都已在远端校验。最终归档只含原属该账号的项目文件。恢复时从空目录解包，避免覆盖运行中的新版项目。

本次未永久删除原始科研数据。
