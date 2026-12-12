"""Build the standalone experiment viewer from an extracted round-four snapshot."""
import csv
import json
import sys
from html import escape
from pathlib import Path

root, target = map(Path, sys.argv[1:])
runs = root / 'artifacts/fmp-peer-choice-3'
def read(path):
    return json.loads(path.read_text())

def table(headers, rows):
    head = ''.join(f'<th scope="col">{escape(h)}</th>' for h in headers)
    body = ''.join('<tr>' + ''.join(f'<td>{escape(str(v))}</td>' for v in row) + '</tr>' for row in rows)
    return f'<div class="scroll"><table><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table></div>'

def condition(name):
    if name.endswith('independent'): return '独立组'
    if name.endswith('noreview'): return '去掉私人反思'
    if name.endswith('norecall'): return '去掉记忆回顾'
    return '自然交流'

def results(pilot):
    rows = []
    for path in sorted(runs.glob('*/v4e-quality.json')):
        name = path.parent.name
        q = read(path)
        if ('-pilot-' in name) != pilot or not q['acceptance']: continue
        rows.append([name[:3], '大二' if '-y2-' in name else '大三', condition(name),
                     q['experience_messages'], q['changed_from_opening'], f"{q['claim_pass_rate']:.1%}"])
    return table(['版本','年级','条件','经验消息（条）','偏离开场首选（人）','主张通过率'], rows)

jobs = list(csv.reader((root/'jobs.psv').read_text().splitlines(), delimiter='|'))
labels = {'N':'自然交流','P':'独立组＋学长答复','A1':'去掉私人反思','A2':'去掉记忆回顾'}
def job_label(name):
    import re
    key = name.removeprefix('share2-')
    if key.startswith('pilot'): return 'v'+key[-1]+'e 试跑'
    if key.startswith('A12y'): return 'v4e 大'+('二' if key[-1]=='2' else '三')+' 两项消融'
    stage, version, year = re.fullmatch(r'(N|P|A1|A2)([34])y([23])',key).groups()
    return f'v{version}e 大{"二" if year=="2" else "三"} {labels[stage]}'

states = {'PENDING':'排队','RUNNING':'运行中','FAILED':'失败','COMPLETED':'完成','CANCELLED':'取消'}
rows = [[j[0],job_label(j[1]),j[2],states[j[3].split()[0]],j[6]] for j in jobs]
rows.sort(key=lambda row: ['运行中','排队','失败','完成','取消'].index(row[3]))
advice = read(runs/'v3e-y2-s42-advice-limit12/summary.json')
arms = [('no_reply','无回复'),('excerpts','仅摘录'),('advice','摘录＋建议')]
reply_table = table(['答复条件','偏离开场首选（人）','与无回复时选择不同（人）'],
                    [[label,len(advice['counts'][key]['from_opening']),len(advice['counts'][key]['paired_difference'])] for key,label in arms])
timestamp = escape((root/'snapshot-time.txt').read_text().strip())
archive = 'https://github.com/freshHazel/multia/tree/main/progress/2026-12-12/share-r4/latest'
html = f'''<!DOCTYPE html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>选课实验 · 第四轮经验分享</title><style>
*{{box-sizing:border-box}}body{{margin:0;background:#f4f7f4;color:#183c35;font:16px/1.6 Inter,system-ui,sans-serif}}
main{{max-width:1040px;margin:auto;padding:clamp(16px,4vw,50px)}}h1{{font-size:clamp(28px,5vw,48px);margin:0}}
h2{{margin:2rem 0 .6rem}}nav{{display:flex;flex-wrap:wrap;gap:1rem;border-block:1px solid #b2c7bf;padding:.7rem 0}}a{{color:#116454}}
.scroll{{overflow-x:auto;background:white;border-radius:6px}}table{{width:100%;border-collapse:collapse;text-align:left;font-variant-numeric:tabular-nums}}th,td{{padding:.5rem .8rem;border-bottom:1px solid #d9e4df;white-space:nowrap}}th{{background:#e1eee7}}summary{{cursor:pointer;font-weight:600}}details{{margin:1rem 0}}p{{max-width:78ch}}
</style><main><h1>第四轮经验分享实验</h1><p>HPC 快照 · {timestamp}</p>
<nav><a href="#results">正式结果</a><a href="#advice">学长答复</a><a href="#jobs">作业与过程</a><a href="{archive}">下载原始记录</a></nav>
<h2 id="results">正式组结果</h2><p>每组 30 人。改选按每名学生自己的开场首选与最终选择比较。表中列出通过验收的实验条件。</p>{results(False)}
<details><summary>查看六人试跑</summary>{results(True)}</details>
<h2 id="advice">v3e 大二 · 学长答复</h2><p>从同一自然组检查点重放三种回复条件，共设 {advice['config']['reply_slots']} 个答复名额。最后一列逐人比较该条件与无回复时的最终选课。</p>{reply_table}
<h2 id="jobs">作业与过程</h2><p>v3e 大三自然组因 S13、S19 缺少截止提交而验收失败。v4e 同年级两项消融已合并调度，每项各自产出结果。</p>
{table(['作业号','实验','分区','快照状态','已用时间'],rows)}
<p>完整归档包含逐人决策轨迹、消息、评价、数据库、运行日志与提交回执。运行中作业保存至快照时点。</p></main></html>'''
target.write_text(html)
