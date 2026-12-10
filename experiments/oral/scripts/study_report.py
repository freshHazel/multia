"""Render tables, descriptive figures and traceable cases from the one validated pair."""
import csv
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from backend.peer_choice.__main__ import load
from backend.peer_choice.gates import mechanism
from backend.peer_choice.report import inspect_run
from scripts.export_study import export

def save(path,text):
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(text.rstrip()+'\n')

def case_record(d,mid,recipient):
    events={e['id']:e for e in d['events']}
    msg=events[mid]
    history=[s for s in d['snapshots'] if s['actor']==recipient]
    reads=[e for e in events.values() if e['kind']=='read' and e['payload']['message']==mid and e['actor']==recipient]
    reviews=[e for e in events.values() if e['kind']=='appraise' and e['payload']['source']==str(mid) and e['actor']==recipient]
    proof=[f"Run {d['config']['run_id']} · {msg['actor']} → {recipient} · minute {msg['t']} · message #{mid}",
           '', '> '+msg['payload']['text'],'',f"Read: {[(r['id'],r['t']) for r in reads] or '未读'}"]
    for e in reviews:
        i=next(i for i,s in enumerate(history) if s['event']==e['id'])
        a=history[i-1];b=history[i]
        c=next(c for c in d['calls'] if c['event']==e['id'])
        proof += [f"评价 #{e['id']}，先前快照 #{a['event']}。私人意向 {a['state'].get('personal_leaning')} → {b['state'].get('personal_leaning')}。",
                  '',json.dumps(c['response'],ensure_ascii=False,indent=2),'',
                  f"观察者四课总分（评价前／后）：{[(x['course'],round(x['total'],3)) for x in a['ranking']]} / {[(x['course'],round(x['total'],3)) for x in b['ranking']]}。",
                  f"同期可见来源：{', '.join(c['visible'])}。原话与评价的先后顺序只能支持过程描述。"]
    return '\n'.join(proof)

def report(nat,iso,root):
    pair,tables=export(nat,iso,root)
    rid=nat['config']['run_id']
    rows=lambda k:[r for r in tables[k] if r['run_id']==rid]
    info=inspect_run(nat);g=mechanism(nat);start=rows('initial_positions')
    def document(name,body):
        save(root/'reports'/name,body)
    save(root/'README.md',f"# 选课决策过程研究\n\n{rid} 与 {iso['config']['run_id']}，共同 t0 为 {nat['t0_snapshot_hash']}。观察单位为一对网络。表中 event_id 在同一 run_id 内定位；每名接收者的回执单独计数。空格表示未记录，零分母报告 N/A。")
    first=Counter(r['preference'] or '未决' for r in start)
    open_total=len(start)
    document('RQ1_initial_decisions.md',f"# RQ1 私人初选\n\n成功开场 {open_total} 人，私人首选人数 {dict(first)}。有自述疑问 {sum(bool(r['questions']) for r in start)} 人。\n\n"+'\n\n'.join(f"{r['student']} · #{r['event_id']} · {r['preference'] or '未决'}。{r['reason']} 疑问：{' '.join(r['questions'])}" for r in start))
    op=rows('action_opportunities'); outcomes=Counter(r['outcome'] for r in op)
    document('RQ2_communication_process.md',f"# RQ2 信息获取与交流\n\n调度记录 {len(op)} 条，各结果为 {dict(outcomes)}。其中未调用与技术失败分开。渠道记录 {dict(info['channels'])}。\n\n按联系线索分层：{json.dumps(info['strata'],ensure_ascii=False)}。每人发送或读到过的选课内容按实际发言标注。Q9 描述一次选课中交流过的人数，本网络的联系边只是合成的可能关系。\n\n详见 action_opportunities、conversations、silence_vs_missed 与 evidence_flow。")
    assessments=Counter(c['assessment'] for row in nat['calls'] for c in row['response'].get('claims',[]) if any(s['event']==row['event'] and s['state'].get('last_peer_assessment',{}).get('claims')==row['response'].get('claims') for s in nat['snapshots'] if s['event']==row['event']))
    document('RQ3_evidence_and_judgement.md',f"# RQ3 接收与判断\n\n自然组有 {g['conversations']} 条通过回执和评价连接的不同会话，发起人 {', '.join(g['initiators'])}，明确点名课程 {', '.join(g['courses'])}。各类已执行主张评价 {dict(assessments)}。有前后快照的信念更新 {len(rows('belief_transitions'))} 次。引文是否适用于接收者需结合原话核读。\n\n逐人回执见 evidence_flow，评价前后见 belief_transitions，复查用例见 cases。")
    event_by_id = {e['id']: e for e in nat['events']}
    failed_events = {e['parent'] for e in nat['events'] if e['kind'] == 'validation_failed'}
    appraisal_calls = [c for c in nat['calls'] if event_by_id[c['event']]['kind'] == 'appraise']
    failed_appraisals = sum(c['event'] in failed_events for c in appraisal_calls)
    with (root/'reports/RQ3_evidence_and_judgement.md').open('a') as out:
        out.write(f"\n正式逐主张评价调用 {len(appraisal_calls)} 次，其中 {failed_appraisals} 次未通过结构或引文校验，{len(appraisal_calls)-failed_appraisals} 次通过。失败后的简述只记录尚未解决的问题。把失败记为‘没有采纳’会夸大对判断变化的了解。人工抽核记录见 HUMAN_AUDIT_LOG.md。\n")
    appraisal_coverage=defaultdict(Counter)
    students_with_valid_appraisal=set()
    for call in appraisal_calls:
        ctx=json.loads(call['usage']['request_context']['messages'][1]['content'])
        source=('课程手册' if ctx['source_id'].startswith('handbook-') else
                '同学发言' if ctx['source']['sender'] else '环境群消息')
        appraisal_coverage[source]['attempted']+=1
        if call['event'] not in failed_events:
            appraisal_coverage[source]['passed']+=1
            students_with_valid_appraisal.add(ctx['student'])
    with (root/'reports/RQ3_evidence_and_judgement.md').open('a') as out:
        out.write(f"\n{len(students_with_valid_appraisal)}/{open_total} 名学生留下至少一次完整有效评价。各来源的有效次数／尝试次数如下。\n\n")
        for source,counts in appraisal_coverage.items():
            out.write(f"- {source}：{counts['passed']}/{counts['attempted']}。\n")
        out.write("\n评分接口要求‘质疑’与‘不改变维度值’配套，但生成时两个字段可独立组合。一条主张校验失败，整次评价就不能更新状态。失败与回答内容有关，有效子集可能存在选择偏差。具备回执与有效评价的会话可用于案例追踪。采纳率、拒绝率与群体判断变化幅度无法从这些记录可靠估计。\n")
    comparison='\n'.join(f"|{k}|{pair['network'][k]}|{pair['isolation'][k]}|" for k in pair['network'])
    document('RQ4_paired_comparison.md',f"# RQ4 共享开场后的分支\n\n共同开场 {nat['t0_snapshot_hash']}。两组各 30 人，统计单位为一个网络案例。\n\n|指标|自然|对照|\n|---|---:|---:|\n{comparison}")
    matched = [r for r in pair['students'] if r['network'] and r['isolation']]
    different = [r for r in matched if r['network']['course'] != r['isolation']['course']]
    path = root/'reports/RQ4_paired_comparison.md'
    with path.open('a') as out:
        out.write(f"\n两遍均有提交的学生共 {len(matched)} 人。其中 {len(different)} 人最终选择了不同课程。下表给出每名学生的实际提交事件编号。\n\n")
        out.write("|学生|私人初选|允许交流的提交|独立选课的提交|\n|---|---|---|---|\n")
        for r in matched:
            out.write(f"|{r['student']} {r['name']}|{r['opening']}|{r['network']['course']} · #{r['network']['event']}|{r['isolation']['course']} · #{r['isolation']['event']}|\n")
    evidence=rows('evidence_flow');sources=Counter(r['source_root'] for r in evidence)
    decisions=rows('decision_evidence')
    routes=Counter(r['route'] for r in rows('information_search') if r['private_questions'])
    exposed=rows('intent_exposure')
    contact_hist=Counter(r['count'] for r in rows('course_information_contacts'))
    considered=sum(bool(r['official_reads'] or r['peer_reads']) for r in decisions)
    unfinished=sum(bool(r['remaining_questions']) for r in decisions)
    appraised=sum(r['after_appraisal'] is not None for r in exposed)
    changed=sum(r['after_appraisal'] is not None and r['prior_leaning']!=r['after_appraisal'] for r in exposed)
    document('RESULTS_AND_DISCUSSION.md',
        f"# 结果与讨论\n\n自然组 {open_total} 人的开场分布为 {dict(first)}。两组共有一次冻结开场，配对指标见 RQ4。"
        f"\n\nO1 决策依据。截止时，{considered}/{len(decisions)} 人已查阅官方手册或读到同伴消息，{unfinished}/{len(decisions)} 人仍记录有疑问。"
        "decision_evidence 逐人并列目标、选择理由、已读资料和未解问题，供核对个人取舍。"
        f"\n\nO2 疑问与搜寻。私人疑问非空时，实际查手册或发出问题的次数按渠道为 {dict(routes)}，共 {sum(routes.values())} 次。"
        "每次检索前的问题及实际公开文本见 information_search。该时间顺序不能单独证明动机。"
        f"实际读到或被读到选课内容的独立同伴数分布（同伴数→学生数）为 {dict(sorted(contact_hist.items()))}。"
        f"\n\nO3 同伴意向。共 {len(exposed)} 个带明确课程和意向标签的消息–读者对，其中 {appraised} 对有有效评价，"
        f"{changed} 对在阅读与评价快照之间私人首选发生变化。"
        "intent_exposure 保留发件人、根来源与最终提交，规则可能漏标隐含意向。"
        f"逐人投递表含 {len(sources)} 个不同根来源，同一条广播的多份回执不可当作独立传播证据。"
        f"\n\nEnglish writing points: The paired trajectories shared one frozen opening. The natural network produced {g['conversations']} distinct source-linked conversations. "
        f"At the deadline, {unfinished} of the {len(decisions)} students still had recorded questions. 中文说明：计数均来自单次合成网络。")
    document('METHODS_AND_REPRODUCIBILITY.md',f"# 方法与复算\n\n{nat['config']['protocol']}，种子 42，30 人，6 人以兴趣为主、24 人以实际取舍为主。模型 {nat['config']['model']}，固定版本 {nat['config']['revision']}。参见 manifests/formal_runs.csv 及 experiment_registry.json。使用 scripts/verify-peer-choice-3.py 对两个 run_id 分别复算。")
    document('LIMITATIONS_AND_THREATS.md',"# 限制\n\n同一底层模型、合成关系和一对运行限制了解释范围。问卷只校准画像边际，Q9 到联系边为建模假设。轻量话题与意向标注会漏掉泛指和转述。逐字引用不能证明语义支持。接触强度敏感性、受控暴露及多网络重复均为 NOT RUN。")
    with (root/'reports/LIMITATIONS_AND_THREATS.md').open('a') as out:
        out.write(f"\n在自然组 {len(appraisal_calls)} 次逐主张评价中，{failed_appraisals} 次未通过校验。可复现的运行也可能缺少有解释力的判断记录。采纳与质疑仅作逐案展示，不能从成功记录推断班级比例。\n")
    control_events={e['id']:e for e in iso['events']}
    with (root/'reports/RQ4_paired_comparison.md').open('a') as out:
        times=[r['isolation']['minute'] for r in matched]
        out.write(f"\n独立选课分支共 {len(iso['calls'])} 次新模型调用，其中 {sum(control_events[c['event']]['kind']=='opportunity' for c in iso['calls'])} 次为自主行动。实际提交时间为模拟分钟 {min(times)}–{max(times)}。官方手册实际查阅 {sum(e['kind']=='document_read' for e in iso['events'])} 次。本次对照中的学生早早提交，后续两组获得的信息与调用量差异很大，结论限于本次模拟。\n")
    conv=rows('conversations'); cases={}
    valid={row['appraisal']:(row,group) for group in g['chains'].values() for row in group}
    for e in rows('belief_transitions'):
        if e['event_id'] in valid:
            row,_=valid[e['event_id']]
            if row['before']==row['after']:cases.setdefault('A',case_record(nat,row['message'],row['recipient']))
    events={e['id']:e for e in nat['events']}
    calls={c['event']:c['response'] for c in nat['calls']}
    for eid,(row,group) in valid.items():
        if row['before']!=row['after']:cases.setdefault('F',case_record(nat,row['message'],row['recipient']))
        if (any(c['assessment'] in ('doubt','partly_accept') for c in calls[eid].get('claims',[]))
                and any(e['kind']=='sent' and e['actor']==row['recipient'] and str(e['payload']['reply_to'])==str(row['message']) and e['payload']['is_question'] for e in events.values())):
            cases.setdefault('B',case_record(nat,row['message'],row['recipient']))
    scores=defaultdict(list)
    for eid,(row,_) in valid.items():
        if events[row['message']]['payload']['intent']:
            scores[row['message']].append((row['recipient'],tuple(c['assessment'] for c in calls[eid].get('claims',[]))))
    for mid,observed in scores.items():
        if len(set(v for _,v in observed))>1 and len(set(a for a,_ in observed))>1:
            cases['C']='\n\n'.join(case_record(nat,mid,a) for a,_ in observed);break
    sil=next((r for r in rows('silence_vs_missed') if r['category']=='none'),None)
    if sil:cases['D']=json.dumps(sil,ensure_ascii=False,indent=2)
    unread=next((r for r in evidence if r['student']!='environment' and r['read'] is None),None)
    if unread:cases['E']=case_record(nat,unread['event_id'],unread['recipient'])
    for key in 'ABCDEF':save(root/'cases'/f'{key}.md',f'# 案例 {key}\n\n'+cases.get(key,'未检出满足预设筛选条件的可追溯案例。'))
    sample=sorted(valid)[:5]
    log=root/'reports/HUMAN_AUDIT_LOG.md'
    if not log.exists():
        review=['# 引用语义人工核读','',f'自然组 {rid}，运行哈希 {nat["payload_sha256"]}。按实际评价事件序号抽取前五项。核对逐字支持、来源学年、个人适用性、同时可见的其他材料。人工判断列为待核读。','']
        for eid in sample:
            row,_=valid[eid]
            review.extend([f'## 评价 #{eid}',case_record(nat,row['message'],row['recipient']),
                           '人工判断：待核读。可记录 supported、partly_supported 或 unsupported_explanation，并附理由。',''])
        save(log,'\n'.join(review))
    return pair,tables

if __name__=='__main__':
    natural=load('natural30-required-deadline-five-day-s42');control=load('control30-required-deadline-five-day-s42')
    report(natural,control,Path('research'))
