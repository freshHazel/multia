# 30 人冻结设计

种子 42，场景 SHA-256 `d6edf64d3347074d5f42c6b810fd1394ae8f158db4d425a432ccc439676f9b3d`。Day 0 09:00 开放，Day 5 17:00 截止。四门合成课共用一张有向网络。6 人按方向兴趣取舍，24 人按考核、时间、组队或反馈取舍。这项划分来自研究设定。

按 74 份完整答卷的边际分布分配画像。Q12 只使用 50 份有效二选答卷的 100 个选项。在 30 人中分配 60 个名额，每人两项。各字段独立使用最大余数法，同余数按问卷选项次序，最后按种子将类别落到个人。

|画像字段|类别|问卷人数或提及数|本网络人数|
|---|---|---:|---:|
|q9_band|0|5|2|
|q9_band|1–2|27|11|
|q9_band|3–5|35|14|
|q9_band|6–10|5|2|
|q9_band|10+|2|1|
|sharing_style|proactively shares|3|1|
|sharing_style|mainly with close friends|48|20|
|sharing_style|usually waits for questions|13|5|
|sharing_style|usually keeps information private|10|4|
|history|changed|36|15|
|history|maintained|31|13|
|history|unaffected|1|0（本网络未覆盖）|
|history|inexperienced|6|2|
|reconsider_source|friend|13|5|
|reconsider_source|older example|39|16|
|reconsider_source|several peers|11|5|
|reconsider_source|rarely|11|4|
|handbook|1|1|0（本网络未覆盖）|
|handbook|2|2|1|
|handbook|3|17|7|
|handbook|4|35|14|
|handbook|5|19|8|
|grades|1|1|1|
|grades|2|0|0（本网络未覆盖）|
|grades|3|8|3|
|grades|4|40|16|
|grades|5|25|10|
|past exams|1|1|0（本网络未覆盖）|
|past exams|2|3|1|
|past exams|3|11|5|
|past exams|4|41|17|
|past exams|5|18|7|
|older students|1|1|0（本网络未覆盖）|
|older students|2|2|1|
|older students|3|11|5|
|older students|4|50|20|
|older students|5|10|4|
|classmates|1|1|0（本网络未覆盖）|
|classmates|2|4|2|
|classmates|3|29|12|
|classmates|4|35|14|
|classmates|5|5|2|
|student group|1|2|1|
|student group|2|6|2|
|student group|3|36|15|
|student group|4|27|11|
|student group|5|3|1|
|first class|1|1|0（本网络未覆盖）|
|first class|2|0|0（本网络未覆盖）|
|first class|3|11|5|
|first class|4|40|16|
|first class|5|22|9|
|week_one_triggers|workload|39|23|
|week_one_triggers|assessment|33|20|
|week_one_triggers|new_peer_information|12|7|
|week_one_triggers|interest_or_career|11|7|
|week_one_triggers|conflict_only|5|3|

Q9 询问一次选课中的交流人数。把该档换算为可能联系人是研究者假设。最高档均匀取 11–15，再按网络人数封顶。关系强度和 Q10 均不控制是否发言。

合成网络的实际联系人个数（度数 → 人数）为 {0: 2, 1: 5, 2: 6, 3: 6, 4: 2, 5: 6, 7: 1, 8: 1, 12: 1}。
三类联系线索人数为 {'known_course_background': 18, 'contacts_without_course_background': 10, 'no_contacts': 2}。

自然与对照共用完整私人开场、课程显示次序、外部通知及作息。偶遇候选沿用每日每人 0.25，检查时间重叠，限制每对每日一次。接触敏感性、四臂暴露及多网络本轮均为 NOT RUN。
