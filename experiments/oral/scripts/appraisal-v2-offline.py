"""Reparse captured v1 raw outputs; never modify the historical run or infer missing text."""
import csv
import json
import re
import sys
import unicodedata
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from backend.peer_choice.__main__ import load
from backend.peer_choice.appraisal_v2 import RULES, LEVELS, sentences
from backend.peer_choice.model import matches

RID='natural30-required-deadline-five-day-s42'
OUT=Path('research/appraisal-v2')
STANCES=dict(accept='accept',partly_accept='partly_accept',unresolved='uncertain',doubt='uncertain',reject='reject')


def normalized(text):
    text=unicodedata.normalize('NFKC',text).translate(str.maketrans('’‘“”','\'\'""'))
    return ' '.join(text.split()).casefold()


def locate(source, quote, units):
    if not isinstance(quote,str) or not normalized(quote):
        return []
    anchors=[]
    needle=normalized(quote)
    # Find the minimal contiguous span. Multiple locations are deliberately left unattributed.
    items=list(units.items())
    for first in range(len(items)):
        for last in range(first,len(items)):
            start,end=items[first][1]['start'],items[last][1]['end']
            span=normalized(source[start:end])
            if needle not in span:continue
            if first==last or needle not in normalized(source[items[first+1][1]['start']:end]):
                anchors.append([k for k,_ in items[first:last+1]])
            break
    return anchors[0] if len(anchors)==1 else []


def complete_prefix(raw):
    # Use a JSON decoder on successive real objects inside the leading claims array.
    prefix=re.match(r'\s*\{\s*"claims"\s*:\s*\[\s*', raw)
    if not prefix:return [],False
    pos=prefix.end()
    claims=[]
    while pos<len(raw):
        if raw[pos]==']':return claims,False
        try:claim,end=json.JSONDecoder().raw_decode(raw,pos)
        except ValueError:return claims,raw[pos:].lstrip().startswith('{')
        claims.append(claim)
        pos=end
        sep=re.match(r'\s*,\s*',raw[pos:])
        if not sep:break
        pos+=sep.end()
    return claims,False


def legacy_claim(c,ctx,dimensions):
    if not isinstance(c,dict):return {},'CLAIM_TYPE'
    stance=STANCES.get(c.get('assessment'))
    dim=c.get('dimension')
    projection=dict(stance=stance,dimension=dim,confidence=None,action=None,evidence_ids=[])
    if not stance:return projection,'STANCE'
    if dim not in dimensions:return projection,'DIMENSION'
    # V1 explicitly used "unchanged" to mean no write. Its numeric value is a target, not confidence.
    action='maintain' if dim=='unchanged' else ('small_update' if stance=='uncertain' else 'update')
    projection['action']=action
    source=ctx['source']
    units=sentences(ctx['source_id'],source['text'])
    ids=locate(source['text'],c.get('quote'),units)
    projection['evidence_ids']=ids
    if not ids:
        profile_text=[ctx['goal'],*ctx['questions'],ctx.get('own_experience','')]
        needle=normalized(c.get('quote','')) if isinstance(c.get('quote'),str) else ''
        if needle and any(needle==normalized(item) for item in profile_text if isinstance(item,str)):
            return projection,'PRIVATE_CONTEXT_NOT_SOURCE'
        return projection,'EVIDENCE_UNRESOLVED'
    if action not in RULES[stance]:return projection,'STANCE_ACTION'
    if action!='maintain':
        if type(c.get('value')) not in (int,float) or c['value'] not in LEVELS:return projection,'TARGET_VALUE'
        projection['target_value']=c['value']
    return projection,None


def write_csv(path,rows):
    with path.open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator="\n");w.writeheader();w.writerows(rows)


def main():
    d=load(RID)
    if d['payload_sha256']!='0d0767823aef89c1c26ef422fd19e2f850506373fc058785f97a90dca7739732':raise ValueError('Different v1 source package')
    events={e['id']:e for e in d['events']}
    snapshots={(s['actor'],s['event']):s['state'] for s in d['snapshots']}
    answers=[];details=[]
    for call in d['calls']:
        e=events[call['event']]
        if e['kind']!='appraise':continue
        req=call['usage']['request_context']
        ctx=json.loads(req['messages'][1]['content'])
        raw=call['usage'].get('raw_output','')
        reason=''
        try:
            obj=json.loads(raw)
        except ValueError:
            # Recover closing delimiters only if all original mandatory fields are already complete.
            obj=None
            for suffix in ('}',']}'):
                try:candidate=json.loads(raw+suffix)
                except ValueError:continue
                if isinstance(candidate,dict) and matches(req['schema'],candidate):
                    obj=candidate;reason='DELIMITERS_ONLY';break
        is_obj=isinstance(obj,dict) and isinstance(obj.get('claims'),list)
        if is_obj:
            claims=obj['claims'];fragment=False
        else:
            claims,fragment=complete_prefix(raw);reason='INCOMPLETE_JSON'
        header=req['schema']['properties']
        parsed=is_obj and bool(claims) and all(k in obj and matches(header[k],obj[k]) for k in ('leaning','reason','questions'))
        if not parsed and not reason:reason='RESPONSE_HEADER'
        src=ctx['source']
        meta=dict(event=e['id'],student=e['actor'],day=e['t']//1440,
                  source=('handbook' if src['source_type']=='official' else 'peer' if src['sender'] else 'environment'),
                  source_id=ctx['source_id'])
        accepted=0
        dims=header['claims']['items']['properties']['dimension']['enum']
        for idx,c in enumerate(claims):
            projected,code=legacy_claim(c,ctx,dims)
            if code=='EVIDENCE_UNRESOLVED' and isinstance(c,dict) and isinstance(c.get('quote'),str):
                # Diagnose a wrong-source citation separately; do not relabel its original appraisal.
                seen=snapshots[e['actor'],e['id']]['seen']
                others=[key for key in call['visible'] if key!=ctx['source_id']
                        and locate(seen[key]['text'],c['quote'],sentences(key,seen[key]['text']))]
                if others:
                    projection['other_read_sources']=others
                    code='DIFFERENT_READ_SOURCE'
            accepted+=int(code is None)
            details.append(dict(**meta,index=idx+1,original=c,projection=projected,error_code=code))
        if fragment:details.append(dict(**meta,index=len(claims)+1,original=None,projection={},error_code='TRUNCATED_CLAIM'))
        answers.append(dict(**meta,parsed=int(parsed),raw_json=int(is_obj and reason!='DELIMITERS_ONLY'),
                            error_code=reason,claims=len(claims)+int(fragment),passed=accepted))
    if len(answers)!=315:raise ValueError('Expected all 315 archived appraisals')
    OUT.mkdir(exist_ok=True,parents=True)
    write_csv(OUT/'answers.csv',answers)
    (OUT/'claims.jsonl').write_text(''.join(json.dumps(row,ensure_ascii=False)+'\n' for row in details))
    def counts(rows):
        return dict(answers=len(rows),parsed=sum(r['parsed'] for r in rows),
                    claims=sum(r['claims'] for r in rows),passed=sum(r['passed'] for r in rows))
    for key in ('source','student','day'):
        groups=defaultdict(list)
        for r in answers:groups[r[key]].append(r)
        write_csv(OUT/f'by-{key}.csv',[dict(**{key:k},**counts(v),failed_answers=len(v)-sum(r['parsed'] for r in v),
                                             failed_claims=sum(r['claims']-r['passed'] for r in v)) for k,v in sorted(groups.items())])
    total=counts(answers)
    rates=dict(response_parse_rate=total['parsed']/total['answers'],claim_pass_rate=total['passed']/total['claims'])
    summary=dict(run_id=RID,payload_sha256=d['payload_sha256'],**total,**rates,
                 claim_errors=dict(Counter(r['error_code'] for r in details if r['error_code'])),
                 response_errors=dict(Counter(r['error_code'] for r in answers if not r['parsed'])),
                 gate_passed=rates['response_parse_rate']>=.98 and rates['claim_pass_rate']>=.90)
    summary['passed_claims']=summary.pop('passed')
    (OUT/'offline-gate.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps(summary,ensure_ascii=False))
    return summary

if __name__=='__main__':
    gate=main()
    if '--require-pass' in sys.argv and not gate['gate_passed']:raise SystemExit('V2_OFFLINE_GATE_FAILED')
