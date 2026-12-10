# 同伴建议的直接评价与追问后评价

基于画像 v2（b9bbb03），每组 30 人，常规自主行动上限 10，seed 42。两组均开放同伴接触，使用 SAT 自然组归档中的同一组私人开场回应，逐人核验请求哈希，并在开放后第一批行动前核验全部开场状态。

## 条件与测量

direct 沿用直接评价。clarify 仅在学生实际读到由同伴发出、可定位到单一课程、被既有规则标记为课程相关陈述、且阅读时尚未提交时插入一轮私下追问。该规则是建议的操作化定义，会包括描述个人经历的陈述。收件预览、系统消息、手册、问题和提交后的阅读不触发追问。原实验提供的自发私聊、偶遇及应邀回复在两种条件中保留。

LangGraph 在实际阅读后选择下一事件，两种条件共用证据信念写入节点。模拟器将提问、原发言者答复、答复送达、评价分别写入原有事件队列。追问在同一模拟分钟进行，不消耗常规自主行动额度。提问者看到已读原话，答复者看到自己的原话、私有背景与提问。模型可承认不知道。提问或答复格式无效时重试一次；若仍失败或原发言者不在清醒时段，保留失败记录，只评价原文。答复与原文的证据句编号可分别核查。普通消息计数不含新增的私下追问轮次，后者独立统计。

这是两种完整交流条件之间的比较。后续阅读和行动可随分支而变化。同分钟并发时以提交事件顺序切分。自动语句标注和形式核验均不能替代语义判断。

## 使用

发布目录包含 Linux x86_64 / Python 3.12 离线 wheels。使用专用 Python 环境，运行位置为发布目录。

```bash
export FMP_STUDY_CHECKOUT="$PWD"
export FMP_APP_PYTHON="$PWD/venv/bin/python"
export FMP_CODE_COMMIT="$(cat REVISION)"
for mode in direct clarify; do
  sbatch --time=12:00:00 scripts/peer-choice-3.slurm network "advice-${mode}-s42" \
    --require-deadline-choice --appraisal-v2 --advice-mode "$mode" \
    --opening-file research/advice-graph/sat-opening.json
done
```

两组结束后运行：

```bash
"$FMP_APP_PYTHON" scripts/compare-advice.py advice-direct-s42 advice-clarify-s42
```

输出含学生分母、逐人课程与提交分钟、提交前后改变数值的主张数、提交前发生数值改变的人数、追问轮数及答复结果。原始提示、回应、证据编号和个人快照保存在各自运行目录。模型调用错误与预算使用可据此复核。

## 历史一致性检查

用 scripts/verify-peer-choice-3.py --graph-archive 指向画像 v2 的 run.json，按提示哈希与出现顺序使用已保存回应，重放整个队列。核对事件、状态快照、调用及终态。SAT/GPU 两个自然组分别重现 3335 个事件、1212 次调用；两个对照组分别重现 397 个事件、30 次调用。追问分支的程序测试使用固定测试回应，不能作为新的模型实验结果。
