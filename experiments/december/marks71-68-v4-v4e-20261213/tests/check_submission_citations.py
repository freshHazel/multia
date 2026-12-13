import json
from backend.peer_choice.model import submission_sources, submission_citations, validate, fields, enum
seen = {'511':dict(source_type='peer statement',read=1),'handbook-C01':dict(source_type='official',read=2),
        'experience-S19':dict(source_type='relayed',read=-1),'experience-S05':dict(source_type='relayed',read=-1),
        '999':dict(source_type='peer statement',read=20)}
eligible = submission_sources(seen,'S19',10)
assert eligible == ['511','handbook-C01','experience-S19']
def check(raw, ids, expected, duplicates, invalid):
    request = dict(messages=[{},dict(content=json.dumps(dict(task='deadline_final', eligible_submission_evidence=ids)))],
                   schema=fields(action=enum(['submit']),course=enum(['C01']),**({'evidence_used':dict(type='array',items=enum(ids),maxItems=4)} if ids else {})))
    chosen=dict(action='submit',course='C01',evidence_used=raw)
    clean,audit=submission_citations(chosen,request)
    validate(request,clean)
    assert clean.get('evidence_used',[])==expected and ('evidence_used' in clean)==bool(ids)
    assert audit==dict(submission_evidence_raw=raw,submission_evidence_deduplicated=duplicates,submission_evidence_invalid=invalid)
    try: validate(request,dict(clean,course='ineligible'))
    except ValueError: pass
    else: raise AssertionError('ineligible course accepted')
check(['511','handbook-C01','handbook-C01','handbook-C01'],eligible,['511','handbook-C01'],2,[])
check(['experience-S19'],eligible,['experience-S19'],0,[])
check(['experience-S05','999','511'],eligible,['511'],0,['experience-S05','999'])
check(['999'],[],[],0,['999'])
print('Submission citation checks passed')
