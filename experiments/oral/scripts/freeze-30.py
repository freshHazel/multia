"""Rebuild the public aggregate allocation and synthetic scenario before any model call."""
import json
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from backend.peer_choice.design import MARGINS, TRUST, apportion
from backend.peer_choice.engine import digest
from backend.peer_choice.gates import REGISTRY
from backend.peer_choice.materials import cohort, stratum, inventory
from backend.interaction.natural import Q12

root=Path('docs/peer-choice-30')
cards,students=cohort(REGISTRY['population'],REGISTRY['seed'])
data=dict(protocol=REGISTRY['protocol'],seed=REGISTRY['seed'],courses=cards,students=students)
(root/'scenario.json').write_text(json.dumps(data,ensure_ascii=False,indent=2))
(root/'source-inventory.json').write_text(json.dumps(inventory(cards,students),ensure_ascii=False,indent=2))
rows=['# 30 人冻结设计','',f"种子 42，场景 SHA-256 `{digest(data)}`。Day 0 09:00 开放，Day 5 17:00 截止。四门合成课共用一张有向网络。6 人按方向兴趣取舍，24 人按考核、时间、组队或反馈取舍。这项划分来自研究设定。",'',
'按 74 份完整答卷的边际分布分配画像。Q12 只使用 50 份有效二选答卷的 100 个选项。在 30 人中分配 60 个名额，每人两项。各字段独立使用最大余数法，同余数按问卷选项次序，最后按种子将类别落到个人。','','|画像字段|类别|问卷人数或提及数|本网络人数|','|---|---|---:|---:|']
for field,counts in {**MARGINS,**TRUST,'week_one_triggers':Q12}.items():
    n=60 if field=='week_one_triggers' else 30
    for label,value in apportion(counts,n).items():
        rows.append(f'|{field}|{label}|{counts[label]}|{value or "0（本网络未覆盖）"}|')
rows+=['','Q9 询问一次选课中的交流人数。把该档换算为可能联系人是研究者假设。最高档均匀取 11–15，再按网络人数封顶。关系强度和 Q10 均不控制是否发言。','',
       f'合成网络的实际联系人个数（度数 → 人数）为 {dict(sorted(Counter(len(s["contacts"]) for s in students.values()).items()))}。',
       f'三类联系线索人数为 {dict(Counter(stratum(s) for s in students.values()))}。','',
       '自然与对照共用完整私人开场、课程显示次序、外部通知及作息。偶遇候选沿用每日每人 0.25，检查时间重叠，限制每对每日一次。接触敏感性、四臂暴露及多网络本轮均为 NOT RUN。']
(root/'FMP_30人冻结设计.md').write_text('\n'.join(rows)+'\n')
