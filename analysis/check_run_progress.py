"""运行中途检查 v3e / v4e 的关键验收项（只读，不影响正在运行的作业）。

用法（在 HPC 上，作业运行期间或结束后都可以）：
    python check_run_progress.py artifacts/fmp-peer-choice-3/v4e-y2-s42 [更多运行目录 ...]

输出：
  - 当前模拟到第几天、已提交人数
  - 学生消息数、含提问的比例
  - 含"亲身经验 / 转述"句子的学生消息条数（验收要求 ≥ 20；中途就是 0 时应尽早排查）
  - 读后评价次数；同伴来源的课程属性更新中，引用句全是提问 / 意向 / 顾虑的条数（验收要求 = 0）
句子分类规则与 v3e / v4e 方案第 2 节一致（这里是独立实现的粗检，以代码中的正式分类为准）。
"""
import json
import re
import sqlite3
import sys
from pathlib import Path

NO_EXP = re.compile(r"haven'?t taken|have not taken|never taken", re.I)
EXP = re.compile(r"\bi took\b|i'?ve taken|when i took|last year i|in my experience|i found (the|it)|my marks|took me \d+", re.I)
RELAYED = re.compile(r"a (year \d )?senior|my friend|someone who took|i heard|they said|was told|student told me", re.I)
QUESTION = re.compile(r"\?\s*$|^(has|have|does|do|is|are|can|could|would|anyone|what|how)\b", re.I)
CONCERN = re.compile(r"i'?m (concerned|unsure|uncertain)|still need|have questions|not sure", re.I)
INTENT = re.compile(r"\b(i'?m|i am|i was) (also )?(considering|looking|interested|leaning|thinking|choosing)|\bi chose\b|i'?m going to", re.I)


def kind(sentence):
    s = sentence.strip()
    for name, rx in (('no_experience', NO_EXP), ('experience', EXP), ('relayed', RELAYED),
                     ('question', QUESTION), ('concern', CONCERN), ('intention', INTENT)):
        if rx.search(s):
            return name
    return 'other'


def split(text):
    return [m.group() for m in re.finditer(r'\S[\s\S]*?(?:[.!?]+(?=\s|$)|(?=\n|$))', text or '')]


def check(folder):
    path = Path(folder) / 'study.sqlite'
    db = sqlite3.connect(path.resolve().as_uri() + '?mode=ro', uri=True)
    now = db.execute('select max(t) from queue where done=1').fetchone()[0] or 0
    cfg = json.loads(db.execute('select config from run').fetchone()[0])
    submitted = set()
    for actor, resp in db.execute("select q.actor,c.response from calls c join queue q on c.event=q.id"):
        try:
            r = json.loads(resp)
        except (TypeError, ValueError):
            continue
        if isinstance(r, dict) and r.get('action') == 'submit':
            submitted.add(actor)
    n = q = exp = 0
    for (payload,) in db.execute("select payload from queue where kind='sent'"):
        p = json.loads(payload)
        if p.get('origin') != 'student':
            continue
        n += 1
        q += bool(p.get('is_question'))
        if any(kind(s) in ('experience', 'relayed') for s in split(p.get('text', ''))):
            exp += 1
    appraisals = db.execute("select count(*) from queue where kind='appraise' and done=1").fetchone()[0]
    bad = 0
    for (resp,) in db.execute("select c.response from calls c join queue q on c.event=q.id where q.kind='appraise'"):
        try:
            r = json.loads(resp)
        except (TypeError, ValueError):
            continue
        for claim in (r.get('claims') or []) if isinstance(r, dict) else []:
            if claim.get('action') in ('update', 'small_update') and claim.get('dimension') not in (None, 'peer'):
                types = claim.get('evidence_types')
                if types and all(t in ('question', 'intention', 'concern', 'no_experience', 'other') for t in types):
                    bad += 1
    print(f"== {folder}")
    print(f"  配置：profile_version={cfg.get('profile_version')} cohort={cfg.get('cohort')} "
          f"evidence_gate={cfg.get('evidence_gate')} peer_experience={cfg.get('peer_experience')}")
    print(f"  进度：模拟到第 {now // 1440} 天 {now % 1440 // 60:02d}:{now % 60:02d}，已提交 {len(submitted)}/30")
    print(f"  学生消息 {n} 条，含提问 {q} 条" + (f"（{q / n:.0%}）" if n else ''))
    print(f"  含亲身经验 / 转述句子的学生消息：{exp} 条（验收 ≥ 20）" + ('  ← 仍为 0，建议尽早排查' if n >= 20 and exp == 0 else ''))
    print(f"  读后评价 {appraisals} 次；引用句全是非信息句的课程属性更新：{bad} 条（验收 = 0）")
    if not any('evidence_types' in (resp or '') for (resp,) in db.execute("select response from calls limit 200")):
        print('  注意：回答中没有 evidence_types 字段，最后一项依赖 appraisal-v2-analysis.json，作业结束后再看')


if __name__ == '__main__':
    for folder in sys.argv[1:]:
        check(folder)
