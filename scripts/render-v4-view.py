"""Render the offline v4e viewer from its checked-in HPC result extract."""
import json
from collections import Counter
from html import escape
from pathlib import Path

repo = Path(__file__).resolve().parents[1]
data = json.loads((repo / 'progress/2026-12-13/v4-view.json').read_text())
runs = data['runs']
states = dict(row.split('|') for row in data['jobs'])
status = {'PENDING':'排队中','RUNNING':'运行中','COMPLETED':'已完成','FAILED':'失败','CANCELLED':'已取消'}
courses = data['courses']

def table(headers, rows):
    def row(values, tag):
        return '<tr>'+''.join(f'<{tag}>{escape(str(v))}</{tag}>' for v in values)+'</tr>'
    return '<div class="scroll"><table><thead>'+row(headers,'th')+'</thead><tbody>'+''.join(row(r,'td') for r in rows)+'</tbody></table></div>'

def bars(choices):
    counts = Counter(choices.values())
    return ''.join(f'<div class="bar"><span>{c} · {name}</span><meter min="0" max="30" value="{counts[c]}"></meter><b>{counts[c]} 人</b></div>' for c,name in courses.items())

def grade(year):
    prefix=f'v4e-y{year}-s42'
    labels={'':'自然交流','-independent':'独立组','-noreview':'关闭私人反思','-norecall':'关闭记忆回顾'}
    if prefix+'-norecall-citationfix' in runs:
        labels['-norecall-citationfix']='关闭记忆回顾（引用修复）'
    paired,ablation=('3326631','3328277') if year==2 else ('3326632','3328278')
    natural=runs[prefix]
    q=natural['quality']
    panels=[]
    for suffix,label in labels.items():
        run=runs.get(prefix+suffix,{})
        if run.get('failure'):
            panels.append(f'<tr><th>{label}</th><td colspan="4">{escape(run["failure"])}</td></tr>')
            continue
        if not run.get('quality',{}).get('acceptance'):
            jid=paired if suffix=='-independent' else ablation
            panels.append(f'<tr><th>{label}</th><td colspan="4">作业 {jid} · {status.get(states[jid],states[jid])}，本条件尚无验收结果</td></tr>')
            continue
        quality=run['quality']
        panels.append(f'<tr><th>{label}</th>'+''.join(f'<td>{v}</td>' for v in [quality['experience_messages'],quality['private_reviews'],quality['changed_from_opening'],f"{quality['claim_pass_rate']:.0%}"])+'</tr>')
    final=natural['choices']
    changed=[(actor,natural['openings'][actor],choice) for actor,choice in sorted(final.items()) if choice!=natural['openings'][actor]]
    assert len(changed)==q['changed_from_opening'] and len(final)==30
    summary=f'<p class="lead">30 名学生中，<strong>{len(changed)} 人</strong>最终选择了不同于开场首选的课程。</p>'
    panels=''.join(panels)
    advice=runs.get(prefix+'-advice-limit12',{}).get('arms')
    reply=f'<p>作业 {paired} · {status[states[paired]]}。三个答复条件尚无最终结果。</p>'
    if advice:
        reply='<p>从同一检查点比较三种答复方式，共设 12 个答复名额。最后一列按学生逐人对照无回复时的最终选择。</p>'+table(['答复条件','偏离开场首选','相对无回复改变选择'],[(label,len(advice[key]['from_opening']),len(advice[key]['paired_difference'])) for key,label in [('no_reply','无回复'),('excerpts','仅摘录'),('advice','摘录＋建议')]])
    return f"""<article class="y{year}">{summary}<div class="grid"><section><h2>自然组最终选课</h2>{bars(final)}</section>
    <section><h2>经验分享过程</h2><dl><dt>有经验的学生中实际分享</dt><dd>{q['holders_shared']} / {q['holders']} 人</dd>
    <dt>学生消息</dt><dd>{q['student_messages']} 条</dd><dt>其中经验消息</dt><dd>{q['experience_messages']} 条</dd>
    <dt>提交前的评价更新</dt><dd>{q['updates_before_submission']} 次</dd></dl></section></div>
    <details><summary>查看自然组改选学生</summary>{table(['学生','开场首选','最终选课'],changed)}</details>
    <section><h2>自然组、独立组与消融</h2><div class="scroll"><table><thead><tr><th>条件</th><th>经验消息（条）</th><th>私人反思（次）</th><th>改选（人）</th><th>主张通过率</th></tr></thead><tbody>{panels}</tbody></table></div></section>
    <section><h2>学长答复</h2>{reply}</section></article>"""

css="""
*{box-sizing:border-box}body{margin:0;background:#f3f6f3;color:#173c36;font:16px/1.55 Inter,-apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif}main{max-width:1000px;margin:auto;padding:clamp(16px,4vw,48px)}h1{font-size:clamp(27px,4vw,44px);margin:0}h2{font-size:20px;margin:0 0 12px}header p{margin:4px 0 24px;color:#526962}.tabs>input{position:absolute;opacity:0}.tabs>label{display:inline-block;cursor:pointer;padding:7px 25px;border:1px solid #96aba2}.tabs>input:checked+label{background:#185648;color:white}.tabs>input:focus-visible+label{outline:3px solid #c68332}.tabs article{display:none}#year2:checked~.y2,#year3:checked~.y3{display:block}.lead{font-size:20px;margin:22px 0}.grid{display:grid;grid-template-columns:1.15fr 1fr;gap:14px}section,details{background:white;border:1px solid #d1ded7;border-radius:8px;padding:18px;margin-bottom:14px}.bar{display:grid;grid-template-columns:minmax(135px,1.3fr) 1fr 40px;gap:8px;align-items:center;margin:8px 0}.bar span{font-size:14px}.bar b{text-align:right}meter{width:100%;accent-color:#267866}dl{display:grid;grid-template-columns:1fr auto;gap:6px;margin:0}dd{margin:0;font-weight:650}.scroll{overflow:auto}table{width:100%;border-collapse:collapse;text-align:left;font-variant-numeric:tabular-nums}th,td{padding:8px;border-bottom:1px solid #e0e8e3;white-space:nowrap}thead{background:#ecf3ee}summary{cursor:pointer}section p{margin:0 0 10px}@media(max-width:700px){.grid{display:block}main{padding:16px}.bar{grid-template-columns:minmax(126px,1fr) 1fr 38px}}
"""
html=f"""<!DOCTYPE html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>v4e 选课实验</title><style>{css}</style><main>
<header><h1>v4e 选课实验</h1><p>正式实验 · 每个年级 30 人 · 数据截至北京时间 {escape(data['at'])}</p></header>
<div class="tabs"><input type="radio" name="year" id="year2" aria-label="大二" checked><label for="year2">大二</label>
<input type="radio" name="year" id="year3" aria-label="大三"><label for="year3">大三</label>{grade(2)}{grade(3)}</div></main></html>"""
(repo/'experiments/oral/frontend/public/v4-summary.html').write_text(html)
