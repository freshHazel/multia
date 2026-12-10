"""Publish one checksum-verified native run and preserve the other round's report."""
import argparse
import json
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from backend.peer_choice.__main__ import load
from backend.peer_choice.appraisal_analysis import analysis
from backend.peer_choice.native_smoke import assess
from backend.peer_choice.design import end_minute


def ratio(a, b):
    return f'{a}/{b}（{a/b:.2%}）' if b else '0/0（无分母）'


def make_report(data):
    measures = analysis(data)
    gate = assess(data, measures)
    cfg = data['config']
    counts = gate['counts']
    status = counts['status']
    if sum(status.values()) != counts['total_claims']:
        raise ValueError('Claim states do not reconcile')
    calls = {c['event']: c['usage'] for c in data['calls']}
    groups = {'来源类型': {}, '学生': {}, '模拟日': {}}
    students = sorted({s['actor'] for s in data['snapshots']})
    end = cfg['days'] if data['status'] == 'complete' else next((day for day in cfg['smoke_observation_days']
           if max(e['t'] for e in data['events']) <= end_minute(day)), cfg['days'])
    for key, labels in zip(groups, [('official', 'environment', 'peer statement'), students, range(end + 1)]):
        groups[key] = {label: Counter() for label in labels}
    errors = Counter()
    daily = []
    for a in measures['attempts']:
        usage = calls[a['event']]
        ctx = json.loads(usage['request_context']['messages'][1]['content'])
        for key, label in zip(groups, (ctx['source']['source_type'], a['student'], a['minute']//1440)):
            counter = groups[key].setdefault(label, Counter())
            counter['attempts'] += 1
            counter.update(a['error_codes'])
        errors.update(a['error_codes'])
    for day in cfg['smoke_observation_days']:
        if day > end:
            break
        n = sum(a['minute'] <= end_minute(day) and isinstance(calls[a['event']].get('raw_output'), str)
                for a in measures['attempts'])
        daily.append(f'| {day} | {n} |')
    checks = gate['checks']
    res = '通过' if gate['passed'] else '未通过'
    def metric(label, value, key):
        return f"| {label} | {value} | {'通过' if checks[key] else '未通过'} |"
    lines = [f"# 第 {1 if cfg['seed']==7 else 2} 轮原生冒烟 · {res}", '',
             f"种子 {cfg['seed']}，5 名学生，Slurm 作业 {cfg['hardware_job_id']}，提交 `{cfg['appraisal_code_commit']}`。",
             f"数据 SHA-256 `{data['payload_sha256']}`。运行状态 `{data['status']}`。", '',
             '| 指标 | 实测 | 判定 |', '|---|---:|---|',
             f"| 原生评价回答数 | {gate['answers']} | 描述项 |",
             metric('整条可解析率 ≥98%', ratio(counts['responses_parsed'], counts['attempts']), 'response_parse_rate'),
             metric('逐主张通过率 ≥80%', ratio(counts['passed_claims'], counts['total_claims']), 'claim_pass_rate'),
             metric('finish_reason=length <1%', ratio(gate['lengths'], gate['answers']), 'length_rate'),
             f"| 重试率 | {ratio(counts['retries'],counts['evaluations'])} | 描述项 |", '',
             f"每次尝试均计入可解析率；其中 {counts['attempts']-gate['answers']} 次没有返回文本。"
             f"有文本但缺少 finish_reason 的回答 {gate['missing_finish_reason']} 条。", '',
             '| 观察至模拟日 17:00 | 累计原生回答 |', '|---|---:|', *daily, '',
             '## 主张状态与失败分布', '',
             f"已评价且更新 {status['evaluated_updated']}，已评价且未变 {status['evaluated_unchanged']}，"
             f"未评价或失败 {status['failed']}，合计 {counts['total_claims']} 条可辨认主张。",
             f"另有 {counts['attempts_without_observable_claims']} 次调用无可辨认主张，"
             f"{counts['reads_without_appraisal_attempt']} 次阅读无评价尝试；两者均按次数另计。", '',
             '以下按出现该错误代码的评价尝试计数，同一次尝试可有多个代码。',
             '总体分布：' + ('，'.join(f'{k} {n}' for k,n in errors.most_common()) or '无失败代码') + '。']
    for name, grouped in groups.items():
        codes = sorted(errors)
        lines += ['', '| ' + ' | '.join([name, '尝试数', *codes]) + ' |',
                  '|' + '---|' * (2+len(codes))]
        for label, c in grouped.items():
            lines.append('| ' + ' | '.join(map(str, [label, c['attempts'], *(c[k] for k in codes)])) + ' |')
    lines += ['', '## 信念变化敏感性分析', '',
              '保持观察到的决定顺序，分别保留和跳过暂定写入。表内按学生与信念维度统计末值相对初值的变化，'
              '同伴意向按发送者区分。', '', '| 口径 | 有数值净变化的轨迹 | 绝对净变化之和 |',
              '|---|---:|---:|']
    for label, key in [('含暂定更新','including_tentative'), ('不含暂定更新','excluding_tentative')]:
        deltas = [abs(t[key]-t['initial']) for t in measures['sensitivity']]
        lines.append(f'| {label} | {sum(d>1e-10 for d in deltas)} | {sum(deltas):.4f} |')
    lines += ['', '## 协议说明', '',
              '研究者在看到首轮结果后将逐主张门槛从 90% 调整为 80%，取消回答数下限。旧门槛下的首轮结论另存。',
              '1. v1 复制原话，v2 选择句子编号。验收从旧回答重测改为 v2 原生采样。',
              '2. 看到 v1 的失败率后修订了评价测量协议，选课机制沿用原方案。',
              '3. 来源只包括该学生已读材料中的句子编号，学生自己的目标和疑问不计作来源。',
              '4. 测量层固定小幅更新步长 0.05、每次最多 3 条主张，输出上限 4,096 tokens。上表按含与不含暂定更新两种口径检验信念变化。',
              '5. v1 仅作为附录预试，不与 v2 对照组比较。本次冒烟数据也排除在正式分析之外。']
    return '\n'.join(lines)+'\n'


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('run_id', choices=['smoke5-native-v2-s7','smoke5-native-v2-s11'])
    data = load(parser.parse_args().run_id)
    report = make_report(data)
    root = Path('smoke-v2')
    dest = root / f"seed-{data['config']['seed']}-amended"
    dest.mkdir(parents=True, exist_ok=True)
    (dest/'README.md').write_text(report)
    links = [f'- [{title}]({folder}/README.md)' for folder,title in
             [('seed-7','首轮原始判定'), ('seed-7-amended','首轮按修订规则复算'),
              ('seed-11-amended','第二轮实测')] if (root/folder/'README.md').exists()]
    if (root/'formal-manifest.json').exists():
        links.append('- [正式配对提交清单](formal-manifest.json)')
    (root/'README.md').write_text('# v2 原生采样验收\n\n' + '\n'.join(links) + '\n\n' + report)
