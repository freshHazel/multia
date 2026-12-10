"""Build a bounded personal view. The complete unabridged history stays in SQLite."""
def personal_context(state,courses,ranked,student,minute,trigger,source,isolation):
    keys=list(state['seen'])[-6:]
    if source and source not in keys:keys.append(source)
    public_courses=[{k:c[k] for k in ('id','name','description','slots','prerequisites','assessment_structure')} for c in courses]
    view={k:state[k] for k in ('name','goal','free_hours','contacts','question','commitment','actions','peer_weight')}
    for key in ('sharing_style','source_trust','relationship_type','prior_experience','choice','last_action','discussion_position'):
        if key in state:view[key]=state[key]
    view['profile']={k:state['profile'][k] for k in ('academic_stage','major','unavailable_slots','max_credits','interests','career_goals','risk_tolerance')}
    view['weights']={k:round(v,4) for k,v in state['weights'].items()}
    view['inbox']=state['inbox'][:16]
    view['seen']={k:state['seen'][k] for k in keys}
    view['questions']={key:q for key,q in state.get('questions',{}).items() if key in view['seen'] and 'read' in q}
    view['known_intentions']=state['known_intentions']
    view['beliefs']={c:{d:dict(value=round(b['value'],4),source=b['source'],unknown=b['unknown']) for d,b in beliefs.items()}
                     for c,beliefs in state['beliefs'].items()}
    view['hidden_older_evidence_count']=len(state['seen'])-len(keys)
    view['sent']=[{k:m.get(k) for k in ('message','time','text','channel')} for m in state.get('outbox',[])[-3:]]
    return dict(student=student,time=minute,state=view,courses=public_courses,ranking=ranked,trigger=trigger,
                source=source,handbooks_available=minute>=1440,isolation=isolation)
