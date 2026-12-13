"""Verify sources and the reusable final-question context behind each observed change."""
import csv
import json
import random
from pathlib import Path
import sqlite3
import sys

from backend.peer_choice.engine import digest
from backend.peer_choice.compact_reply import compact_pattern
from backend.peer_choice.message_experiences import ACCOUNTS
from backend.peer_choice.model import matches


def verify(folder):
    with sqlite3.connect((folder/'study.sqlite').resolve().as_uri()+'?mode=ro',uri=True) as db:
        assert db.execute('pragma integrity_check').fetchone()==('ok',)
        meta=json.loads(db.execute('select data from run').fetchone()[0])
        selected=set(meta['selected']) if 'reply_slots' in meta else None
        records={};personal={};advisers={};reviews=set();plans={}
        for h,q,r,u in db.execute('select * from calls'):
            q,r,u=map(json.loads,(q,r,u));ctx=json.loads(q['messages'][1]['content'])
            assert digest(q)==h and matches(q['schema'],r) and json.loads(u['raw_output'])==r
            wire=u['request']
            assert wire['messages']==q['messages']
            if 'guided_regex' in wire:
                assert wire['guided_regex']==compact_pattern(q['schema'])
            else:
                assert wire.get('guided_json',wire.get('format'))==q['schema']
            if 'available_topics' in ctx:
                plans[ctx['student']]=r
            elif 'volunteered_accounts' in ctx:
                bank={m['id']:m for m in ctx['volunteered_accounts']}
                assert all(m['text']==ACCOUNTS[m['course']][m['topic']] for m in bank.values())
                advisers[ctx['question'],ctx['tradeoff'],ctx['goal'],r['reply']]=[bank[k] for k in dict.fromkeys(r['excerpts'])]
            elif 'case_for_original' in r:
                reviews.add(digest((ctx,r)))
        for a,arm,opening,c,h in db.execute('select * from submissions'):
            q,r=db.execute('select request,answer from calls where hash=?',(h,)).fetchone()
            q,r=json.loads(q),json.loads(r);ctx=json.loads(q['messages'][1]['content'])
            assert ctx['student']==a and r['action']=='submit' and r['course']==c and c in ctx['eligible']
            assert ctx['earlier_first']==opening
            review=ctx.pop('my_private_assessment')
            assert digest((ctx,review)) in reviews
            notes=ctx.pop('past_student_accounts');opinion=ctx.pop('senior_students_reply')
            assert all(m['text']==ACCOUNTS[m['course']][m['topic']] for m in notes)
            plan=ctx['my_question_and_criteria']
            assert plan==plans[a]
            if plan['action']=='decline':assert not notes and not opinion
            if arm=='no_reply':assert not notes and not opinion
            if arm=='excerpts':assert not opinion
            if selected is not None and a not in selected:assert not notes and not opinion
            if arm=='advice' and plan['action']=='ask' and (selected is None or a in selected):
                assert advisers[plan['question'],plan['personal_tradeoff'],ctx['personal_goal'],opinion]==notes
            personal.setdefault(a,set()).add(digest((ctx,q['messages'][0],q['schema'],q['seed'])))
            records.setdefault(a,{})[arm]=dict(opening=opening,course=c,sources=[m['id'] for m in notes],
                                           recommendation=opinion,review=review,reason=r['reason'])
        assert len(records)==30 and all(len(v)==1 for v in personal.values())
        summary=json.loads((folder/'summary.json').read_text())
        for arm,counts in summary['counts'].items():
            for name,reported in counts.items():
                expected=[]
                for a,arms in records.items():
                    row=arms[arm];opening=row['opening'];base=arms['no_reply']['course'];final=row['course']
                    changed={'from_opening':final!=opening,'paired_difference':final!=base,
                             'new_switches':base==opening!=final}
                    if changed[name]:expected.append(a)
                assert sorted(reported)==sorted(expected)
        diffs={}
        for a,arms in records.items():
            base,quotes,advice=[arms[k] for k in ('no_reply','excerpts','advice')]
            assert quotes['sources']==advice['sources']
            if base['course']!=advice['course']:
                diffs[a]=dict(opening=base['opening'],baseline=base['course'],quotes_only=quotes['course'],
                        selected=advice['course'],sources=advice['sources'],reason=advice['reason'])
        # The same fixed coverage schedule used by the Q&A experiment. Outcomes play no role in assignment.
        if selected is not None:
            assert selected==set(random.Random(meta['draw_seed']).sample(sorted(records),meta['reply_slots']))
            recipients={a for a in selected if plans[a]['action']=='ask'}
            assert {a for a,v in records.items() if v['advice']['recommendation']}==recipients
            assert set(diffs)<=recipients
            (folder/'verified-cases.json').write_text(json.dumps(diffs,indent=2))
            return len(diffs)
        seed=42
        order=sorted(records,key=lambda a:digest(('peer-qa-availability-v1',seed,a)))
        coverage={}
        for n in (0,10,15,20,25,30):
            on_time=set(order[:n]);different=[];new=[];deviations=[]
            for a,arms in records.items():
                base=arms['no_reply'];final=arms['advice'] if a in on_time else base
                if final['course']!=base['opening']:deviations.append(a)
                if final['course']!=base['course']:different.append(a)
                if final['course']!=base['opening']==base['course']:new.append(a)
            coverage[n]=dict(from_opening=deviations,paired_difference=different,new_switches=new)
        (folder/'coverage.json').write_text(json.dumps(coverage,indent=2))
        on_time=set(order[:20])
        with (folder/'coverage-20-submissions.csv').open('w',encoding='utf-8-sig',newline='') as f:
            w=csv.writer(f)
            w.writerow(('student','timely_reply','opening','no_reply_submission','scenario_submission','new_switch','sources'))
            for a,arms in sorted(records.items()):
                base=arms['no_reply'];row=arms['advice'] if a in on_time else base
                w.writerow((a,a in on_time,base['opening'],base['course'],row['course'],
                            a in coverage[20]['new_switches'],' '.join(row['sources'])))
        (folder/'verified-cases.json').write_text(json.dumps(diffs,indent=2))
        return len(diffs)

if __name__=='__main__':print(verify(Path(sys.argv[1])))
