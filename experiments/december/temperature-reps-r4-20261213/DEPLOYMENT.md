# 第四轮温度重复实验部署

2026-12-13，经用户批准采用正式第四轮源码，基线使用 share-r4-cc6a365。T2 启动时加入 share-opportunity 与 balanced-experience。基线文件硬链接重复调用时检查是否已指向同一文件。

HPC 发布目录为 /gpfs/work/int/zhiruifan20/fmp/course-choice-30/temperature-reps-r4-20261213。

部署前 SOURCE.sha256 校验通过。17 项测试与 3 项子测试通过。大二、大三自然组和独立组的四份零温回放全部逐事件一致。两个年级零温答复均通过 verify_advice.py。

temperature=0.7，top_p=0.8，主实验 seed=42，答复名额 12。T1 每个年级 sampling-seed=1–5。T2 sampling-seed=1–3，每个种子依次运行自然组和独立组。

T2 按提交前阅读同伴消息的人数选择年级，大二 9 人、大三 12 人，因此选大三。

| 作业 | 内容 | 提交后状态 | 分区 |
|---|---|---|---|
| 3332875 | T1 大二，5 个种子 | PENDING Priority | sat3090 |
| 3332876 | T1 大三，5 个种子 | PENDING Priority | sat3090 |
| 3332877 | T2 大三，3 个种子的自然/独立配对 | PENDING Dependency，afterok:3332875:3332876 | sat3090 |

每个作业 1 GPU、6 CPU、48 GB 内存、24 小时时限。T2 使用 kill-on-invalid-dep，任一 T1 失败则不会启动。原始方案保存在同目录温度重复实验_运行说明.md。
