# 大学生选课决策过程的多智能体模拟研究

这个项目研究的是，一名学生怎样从“我初步想选这门课”，走到“我最终决定提交这门课”。例如，一个学生既喜欢某门课的内容，又担心小组作业难以协调。他可能去查课程手册，也可能询问修过课的同学。即使最后仍选了原来那门课，他作决定的理由也可能已经改变。项目把初选、查资料、与人交流、重新判断和最终提交连成一条可以回看的记录。

整个项目可以沿着这条主线理解：**用问卷了解真实学生如何选课 → 根据问卷设计模拟学生和课程环境 → 让同一批学生分别在可以交流和独立选课的条件下作决定 → 对照每个人的决策过程。**

| 环节 | 具体实现 |
|---|---|
| 问卷 | 74 份完整学生问卷，了解学生重视什么、找谁商量、信任哪些来源 |
| 模拟学生与课程 | 按问卷比例生成 30 名合成学生的画像和联系人（种子 42），四门虚构选修课各有不同的考核、协作和反馈安排 |
| 私人初选 | Qwen3-14B-AWQ 以每个学生的身份给出首选、备选、取舍和尚未解决的问题 |
| 按时间推进 | Python 事件队列安排查手册、读消息、联系同学、等待、提交；发送、送达、阅读分开记录 |
| 读后判断 | 学生对读到的说法表示接受、部分接受、尚不确定、不接受或无关，并引用原句编号 |
| 保存与回放 | SQLite 保存事件、模型输入输出和状态快照；React 前端沿时间线回看每个学生 |

**各版本结果与论文选用建议见 [项目总结](项目总结.md)，逐版本明细见 [版本结果详细对比](版本结果详细对比.md)。**

---

## 实验材料与复现

[口头答辩原件（PDF）](2036848_OralPresentation.pdf) · [完整实验归档](FMP-experiments-20261210.tar.zst) · [项目总结](项目总结.md)

## 在 GitHub 运行

打开 [Actions 工作流](https://github.com/freshHazel/multia/actions/workflows/reproduce.yml)，选择 **Run workflow → main → Run workflow**。任务会校验输入文件，使用原始事件调度器和保存的模型回答重放两组实验，从原始记录重新生成报告，与论文的逐人结果比较，再验证十二个回复名额实验的八组数据库。从运行页面的 **Artifacts → course-choice-report** 下载重新生成的 JSON 和 CSV。

[在 Codespaces 打开项目](https://codespaces.new/freshHazel/multia)。等待依赖安装完成后运行：

```bash
bash scripts/reproduce.sh
python -m http.server 8000 --directory 'build/FMP-experiments/口头答辩实验/PPT引用的正式分析'
```

打开转发的 8000 端口，选择 `natural-profiles.html` 或 `control-profiles.html` 查看学生轨迹。普通 Linux/macOS 使用 Python 3.12、zstd，先运行 `python -m pip install -r experiments/oral/requirements.txt`。

## 源代码与记录

- [答辩实验源码](experiments/oral)包括模拟引擎、事件队列、模型调用、研究设计、测试、React 前端和 Slurm 脚本。模拟器取自正式运行清单指定的提交 `104751b8707392b256695967b76208854d11794b`，报告导出脚本使用交付版。前端工程在 `frontend`，交互报告还可以通过上面的 8000 端口直接浏览。
- [12 月实验源码](experiments/december)保留不同实验的后端版本和启动脚本，含直接建议与澄清、分年级、限额回复、反馈时间和网络结构实验。
- [Codex 项目消息](codex-messages/README.md)按北京时间逐日整理。
- **重新生成模型回答**需要模型服务。正式实验使用 Slurm GPU 作业、vLLM 和 Qwen3-14B-AWQ。模型版本见数据库旁的 manifest.json。模型服务路径、环境布局、集群资源配置见 [正式运行脚本](experiments/oral/scripts/peer-choice-3.slurm)。GitHub 托管 CPU 工作流复用归档的回答，能够逐事件验证既有实验。

## 答辩对应的实验

PDF 第 13–20 页使用 30 名模拟学生、种子 42、相同私人开场的自然交流与隔离配对。自然组 Slurm 作业为 3248508，对照组为 3249143。解压后打开“口头答辩实验/PPT引用的正式分析/README.md”查看报告，“正式实验数据库”内有两份 study.sqlite。

| PDF 页码 | 可以核对的记录 |
| --- | --- |
| 14、16 | 开场 C01–C04 各 2、15、9、4 人。S18 在第 5 天 10:29 引用关于错峰截止和书面反馈的同伴经验，最后提交 C02。 |
| 17–18 | 自然组发出 363 条学生消息，产生 342 条同伴消息阅读回执，查阅手册 98 次。自然组 3 人在第 0 天提交，27 人在截止时提交；隔离组 30 人全部在第 0 天提交。 |
| 20 | 两组各有 16 人选 C02。S18 仅在自然组选 C02，S28 仅在隔离组选 C02。逐人结果在 paired.json。 |

## 12 月 9–10 日实验

HPC_12-09至10/course-choice-30/academic-year-6195eb91 保存年级实验；reply-limit12-893fc393-sat/artifacts/fmp-peer-choice-3 保存 Year 2、Year 3 四个版本的八组回复实验。每组包含逐人提交、汇总、核验案例和数据库。归档另含正式反馈时间实验、网络结构实验及本地分析。网络结构实验 72 收录打包时已完成的跨圈分支。

## 解压与校验

在安装了 zstd 的环境执行以下命令。

```sh
shasum -a 256 -c SHA256SUMS
zstd -dc FMP-experiments-20261210.tar.zst | tar -xf -
```
