"""Transactional minute-resolution simulation. One database is one protocol run."""
import hashlib
import json
import sqlite3
import time
import httpx
from . import natural, interface, peer, student_view, opportunities
from .request_audit import ObserverLeak
from .inference import validate_natural_action,action_schema
from .context import personal_context
from .design import HANDBOOK, VERSION
from .population import practical_cohort, population, ranking, DIMENSIONS

from .store import EventStore, encode


class Run(EventStore):
    def initialize(self,config,frozen=None):
        courses,agents=population(config['count'],config['seed'])
        is_natural=config.get('protocol') in (natural.VERSION,interface.VERSION,peer.VERSION)
        if is_natural:natural.initialize_profiles(agents,courses,config['seed'])
        if config.get('task_contract_revision') == 5:
            practical_cohort(courses,agents,config['seed'])
        if config.get('protocol')==peer.VERSION:
            if frozen is None:
                if config['stage']=='isolation':raise ValueError('isolation needs a frozen private opening')
                peer.prepare(agents,courses,config['seed'])
            else:
                if set(frozen)!=set(agents) or any('private_opening' not in s for s in frozen.values()):
                    raise ValueError('incomplete private baseline')
                agents=frozen
        self.db.executescript("""
        create table run(config text,courses text,status text);
        create table queue(id integer primary key,t integer,kind text,actor text,payload text,parent integer,done integer default 0);
        create index pending on queue(done,t,id);
        create table snapshots(event integer,actor text,t integer,state text,ranking text,primary key(event,actor));
        create table calls(event integer primary key,context_hash text,visible text,response text,usage text,seconds real);
        """)
        with self.db:
            self.db.execute('insert into run values(?,?,?)',(encode(config),encode(courses),'running'))
            opening=self.add(0,'selection_open')
            if config.get('discussion'):
                ties=[(a,b) for a,s in agents.items() for b in sorted(s['contacts'])]
                tops={aid:ranking(s,courses,0)[0]['course'] for aid,s in agents.items()}
                pair=max(ties,key=lambda tie:(tie[0] in agents[tie[1]]['contacts'],
                                              tops[tie[0]]!=tops[tie[1]],agents[tie[0]]['goal']!=agents[tie[1]]['goal']))
                for aid in pair:agents[aid]['invited']=True
            for aid,s in agents.items():
                self.save(opening,aid,0,s,courses)
                if config.get('protocol')==peer.VERSION and frozen is None:self.add(0,'private_opening',aid,parent=opening)
                self.add(s['check_delay'] if is_natural else 1,'opportunity',aid,parent=opening)
                if config.get('protocol')==peer.VERSION:
                    for day in range(config['days']):
                        self.add(day*1440+s['contact_window'][0],'inbox_window',aid,parent=opening)
                if is_natural:
                    for minute in config['reminders']:self.add(minute,'deadline_approaching',aid,parent=opening)
                    self.add(config['days']*1440,'deadline_final',aid,parent=opening)
            if config.get('protocol')==peer.VERSION:
                for minute, actor, partner in opportunities.encounters(agents, config['seed'], config['days'], config.get('contact_intensity','baseline')):
                    kind='encounter' if config['stage'] in ('pilot','network','sensitivity') else 'suppressed_by_condition'
                    self.add(minute,kind,actor,dict(partner=partner),opening)
                if config['stage']=='exposure':
                    sender,recipient=sorted(agents)[:2]
                    arm=config['exposure_arm']
                    statement={'choice_only':'I am considering Data Practice.',
                               'choice_plus_reason':'I am considering Data Practice because I want experience with practical data projects.',
                               'neutral_message':'I went for a short walk after class and spent the rest of the afternoon at home.'}.get(arm)
                    stimulus=self.add(1,'controlled_exposure',payload=dict(arm=arm,sender=sender,recipient=recipient,origin='researcher_synthetic'),parent=opening)
                    if statement:
                        self.add(2,'sent',sender,dict(text=statement,course='1' if arm!='neutral_message' else '',root='controlled-material',
                            speech='statement',channel='direct',intent='considering' if arm!='neutral_message' else '',
                            reply_to='',source='',audience=[recipient],external=True,controlled_exposure=True,created=1),stimulus)
                    self.add(6,'exposure_review',recipient,parent=stimulus)
            if config.get('discussion'):
                # Choose an existing reciprocal tie before observing any model output.
                sender,recipient=pair
                self.add(2,'discussion_opening',sender,dict(partner=recipient),opening)
                if config['stage']=='isolation':
                    self.add(6,'discussion_response',recipient,dict(partner=sender),opening)
                for aid in agents:self.add(config['days']*1440-2,'final_review',aid,parent=opening)
            if config['stage']=='pilot-intervention':
                # Explicit experimental stimulus. These are researcher messages.
                for i,(channel,audience) in enumerate([('direct',['S01']),('multicast',['S02','S03']),('group',list(agents))]):
                    message=dict(text='The current Data Practice handbook lists a presentation. The date is unknown.',
                                 course='1',root='official-pilot-notice',intent='',channel=channel,reply_to='',
                                 audience=audience,source='official-pilot-notice',external=True,created=1441+i)
                    intervention=self.add(1441+i,'external_intervention',payload=message,parent=opening)
                    sent=self.add(1442+i,'sent',payload=message,parent=intervention)
                    for j,agent in enumerate(audience):
                        self.add(1443+i+j,'delivered',agent,dict(message=sent),sent)
            if config['stage']=='pilot-dialogue':
                # Assign a single test question. Subsequent reading, replying and checking remain optional.
                stimulus=self.add(2,'external_intervention',payload=dict(test='private question'),parent=opening)
                self.add(3,'sent','S01',dict(text='Do you know how Software Design is assessed? It is okay if you do not know.',
                         speech='question',course='2',root='pilot-assigned-question',channel='direct',intent='',
                         reply_to='',source='',external=True,created=2,audience=['S02']),stimulus)
            release=None if config.get('protocol')==peer.VERSION else self.add(1440,'handbooks_available',payload={'external_event':True} if config.get('protocol')==interface.VERSION else {})
            if config.get('protocol')==interface.VERSION:
                for aid in agents:self.add(1440,'official_delivery',aid,parent=release)
            if not is_natural:self.add(config['days']*1440,'deadline')

    def step(self,model):
        with self.db:
            self.db.execute('begin immediate')
            row=self.db.execute('select * from queue where done=0 order by t,id limit 1').fetchone()
            if not row:return False
            eid,t,k,a,p,parent,_=row
            p=json.loads(p)
            cfg,cs,status=self.db.execute('select * from run').fetchone()
            if status!='running':return False
            cfg=json.loads(cfg);cs=json.loads(cs)
            is_natural=cfg.get('protocol') in (natural.VERSION,interface.VERSION,peer.VERSION)
            def schedule(delay,kind,actor=a,payload=None):
                return self.add(t+delay,kind,actor,payload,eid)
            def state(actor):
                return json.loads(self.db.execute('select state from snapshots where actor=? order by t desc,event desc limit 1',(actor,)).fetchone()[0])
            ids=[r[0] for r in self.db.execute('select distinct actor from snapshots')]
            if k=='deadline':
                incomplete = False
                for actor in ids:
                    s=state(actor)
                    for q in s.get('questions',{}).values():
                        if q['status']=='pending':q['status']='expired'
                    if is_natural:
                        s['deadline_top']=ranking(s,cs,t)[0]['course']
                        s['final_outcome']=('submitted' if s['commitment']=='decided' else
                            s.get('final_answer','asked_without_valid_record' if s.get('final_asked') else 'no_record_not_asked'))
                    elif s['commitment']!='decided':s['commitment']='deadline unresolved'
                    incomplete |= cfg.get("task_contract_revision") in (4,5) and s.get("final_outcome")!="submitted"
                    self.save(eid,actor,t,s,cs)
                self.db.execute("update run set status=?", ("submission_incomplete" if incomplete else "complete",))
            elif a:
                s=state(a)
                if k=='private_opening':
                    ctx=student_view.build(a,s,cs,t,k,None,False)
                    ctx.update(private_opening=True,task='initial_private_judgement',current_clock='Day 1 00:00',minutes_remaining=cfg['days']*1440)
                    if cfg.get('task_contract_revision')==5:ctx['record_tradeoff']=True
                    try:answer,usage,seconds=model(ctx)
                    except ObserverLeak:
                        self.db.execute("update run set status='invalid_due_to_observer_leak'")
                        self.db.execute('update queue set done=1 where id=?',(eid,))
                        return True
                    except (ValueError,httpx.HTTPError,TypeError,KeyError) as exc:answer,usage,seconds=dict(error=str(exc)),{},0
                    self.db.execute('insert into calls values(?,?,?,?,?,?)',(eid,hashlib.sha256(encode(ctx).encode()).hexdigest(),
                        encode(list(s['seen'])),encode(answer),encode(usage),seconds))
                    if (isinstance(answer,dict) and answer.get('course') in ['',*ctx['eligible']] and
                        isinstance(answer.get('reason'),str) and answer['reason'].strip() and isinstance(answer.get('questions'),list)
                        and all(isinstance(q,str) for q in answer['questions']) and (not ctx.get('record_tradeoff') or
                            answer.get('alternative') in ctx['eligible'] and answer['alternative']!=answer['course'] and bool(str(answer.get('tradeoff','')).strip()))):
                        s['private_opening']=dict(course=answer['course'],reason=answer['reason'],questions=answer['questions'],event=eid,run=cfg['run_id'])
                        if ctx.get('record_tradeoff'):s['private_opening'].update(alternative=answer['alternative'],tradeoff=answer['tradeoff'])
                        s['personal_leaning']=answer['course']
                        s['profile_questions']=list(s['open_questions'])
                        s['open_questions']=list(dict.fromkeys([*s['profile_questions'],*answer['questions']]))
                        s['question']=' '.join(s['open_questions']) or natural.NO_QUESTION
                    else:
                        schedule(0,'invalid_action',payload=dict(error='invalid private opening'))
                        if not p.get('retry'):schedule(0,k,payload=dict(retry=True))
                        else:self.db.execute("update run set status='opening_failed'")
                elif k=='inbox_window':
                    if s['inbox']:schedule(0,'inbox_opportunity')
                elif k=='official_delivery':
                    schedule(s['check_delay'],'official_read')
                elif k=='official_read':
                    s['official_notice']=dict(text=interface.NOTICE,read=t,delivered=1440,external_event=True)
                    schedule(0,'official_opportunity')
                elif k=='sent':
                    s.setdefault('outbox',[]).append(dict(message=eid,time=t,**p))
                    for recipient in p['audience']:
                        schedule(1,'delivered',recipient,{'message':eid})
                elif k=='delivered':
                    s['inbox'].append(p['message'])
                    sent=json.loads(self.db.execute('select payload from queue where id=?',(p['message'],)).fetchone()[0])
                    if sent.get('speech')=='question' or cfg.get('protocol')==peer.VERSION and sent.get('speech')=='reply' and not sent.get('cap_reached'):
                        s.setdefault('questions',{})[str(p['message'])]=dict(status='pending',delivered=t)

                    if sent.get('controlled_exposure'):
                        schedule(1,'read',a,dict(message=p['message'],assigned_exposure=True))
                    elif sent.get('discussion_turn'):
                        schedule(1,'read',a,dict(message=p['message'],assigned_exposure=True))
                    elif cfg['stage']=='pilot-dialogue' and sent.get('root')=='pilot-assigned-question' and sent.get('external'):
                        schedule(2,'read',a,dict(message=p['message'],external_intervention='assigned exposure'))
                    elif is_natural and s.get('wait_target')=='reply' and sent.get('speech')=='reply':
                        s.pop('pending_review',None)
                        schedule(s['check_delay'],'review_opportunity',a,dict(cause='reply',message=p['message']))
                    elif cfg.get('protocol')!=peer.VERSION:schedule(1,'opportunity',a)
                elif k in ('read','document_read'):
                    if k=='read':
                        mid=p['message'];s['inbox'].remove(mid)
                        source=self.db.execute('select actor,t,payload from queue where id=?',(mid,)).fetchone()
                        data=json.loads(source[2]); key=str(mid)
                        evidence={x:data[x] for x in ('text','course','root','intent','channel','reply_to')}
                        if cfg.get('protocol')==peer.VERSION:
                            evidence.update(turn=data.get('turn',1),cap_reached=data.get('cap_reached',False))
                        if is_natural:
                            evidence.update(source_type='relayed' if data.get('source') else 'peer statement',
                                            year=data.get('applicable_year','unspecified'))
                        evidence.update(sender=source[0],sent=source[1],speech=data.get('speech','statement'),conversation=data.get('conversation') or mid)
                    else:
                        key='handbook-'+p['course']
                        evidence=dict(text=cfg.get('documents',{}).get(p['course'],{}).get('text',HANDBOOK[int(p['course'])-1]),course=p['course'],root=key,sender='handbook')
                        if is_natural:evidence.update(source_type='official',year='current academic year')
                    new_evidence=key not in s['seen']
                    if new_evidence:s['seen'][key]=dict(evidence,read=t)
                    if key in s.get('questions',{}):s['questions'][key]['read']=t
                    if k=='read' and data.get('discussion_turn')=='opening':
                        schedule(1,'discussion_response',a,dict(partner=source[0],source=key))
                    elif new_evidence and not (cfg['stage']=='exposure' and k=='read' and data.get('controlled_exposure')):schedule(1,'appraise',a,dict(source=key))
                elif k=='peer_expired':
                    known=s['known_intentions'].get(p['sender'])
                    if known and known['source']==p['source']:known['expired']=True
                elif is_natural and k in ('encounter','reply_opportunity','inbox_opportunity','exposure_review','official_opportunity','opportunity','review_opportunity','appraise','deadline_approaching','deadline_final'):
                    self.natural_act(eid,t,k,a,p,s,cs,cfg,ids,model,schedule)
                    if k=='deadline_final' and not self.db.execute(
                            "select 1 from queue where kind='deadline_final' and done=0 and id!=?",(eid,)).fetchone():
                        schedule(0,'deadline',actor='')
                elif k in ('opportunity','appraise','discussion_opening','discussion_response','final_review'):
                    if k=='final_review' and s['commitment']=='decided':
                        self.db.execute('update queue set done=1 where id=?',(eid,))
                        return True
                    # The invited turns and closing decision have reserved calls.
                    reserved=0
                    if cfg.get('discussion') and k!='final_review':
                        reserved=1
                        if k in ('opportunity','appraise') and s.get('invited') and 'discussion_position' not in s:
                            reserved+=1
                    if s['actions']>=cfg['budget']-reserved:
                        schedule(0,'budget_exhausted')
                    else:
                        ctx=personal_context(s,cs,ranking(s,cs,t),a,t,k,p.get('source'),cfg['stage']=='isolation')
                        if p.get('position_error'):ctx['retry']=p['position_error']
                        if cfg.get('discussion'):
                            ctx['discussion']=cfg['discussion']
                            ctx['read_handbooks']=[key for key in s['seen'] if key.startswith('handbook-')]
                        if k in ('discussion_opening','discussion_response'):
                            ctx['discussion_turn']=k.removeprefix('discussion_')
                            ctx['current_first_choice']=ctx['ranking'][0]['name']
                        ctx['calendar']=dict(unit='minutes since opening',handbook_release=1440,selection_deadline=cfg['days']*1440)
                        cause=self.db.execute('select kind,t from queue where id=?',(parent,)).fetchone()
                        if 'notification' in p:ctx['notification']=p['notification']
                        if cause:ctx['trigger_event']=dict(kind=cause['kind'],minute=cause['t'],event_id=parent)
                        if cfg['stage']=='pilot-intervention':
                            ctx['researcher_instruction']='Engineering intervention: examine any unread notice if willing; evaluate only its actual wording and look up unresolved details if needed. You may decline.'
                        if cfg['stage']=='pilot-dialogue' and a=='S02':
                            ctx['researcher_instruction']='Engineering trial. Check the delivered private question if willing. If you reply, link the question, distinguish unknown from verified information, and use only your own evidence. You may decline or wait.'
                        start=time.monotonic()
                        try:
                            answer,usage,seconds=model(ctx)
                            if not isinstance(answer,dict):raise ValueError('response must be an object')
                        except (ValueError,httpx.HTTPError,KeyError,IndexError) as exc:
                            seconds=time.monotonic()-start
                            answer=dict(action='model_error',error=type(exc).__name__)
                            usage=dict(unavailable=True)
                        self.db.execute('insert into calls values(?,?,?,?,?,?)',(eid,hashlib.sha256(encode(ctx).encode()).hexdigest(),encode(list(ctx['state']['seen'])),encode(answer),encode(usage),seconds))
                        s['actions']+=1
                        try:
                            if answer.get('action')=='model_error':
                                schedule(0,'request_failed',a,dict(error=answer['error']))
                                if not p.get('retry') and s['actions']<cfg['budget']:
                                    schedule(1,k,a,dict(p,retry=True))
                            elif ctx.get('discussion_turn'):
                                cid=str(answer.get('course',''))
                                text=answer.get('text','')
                                if answer.get('action')!='position' or not isinstance(text,str) or not text.strip() or not any(
                                    r['course']==cid and not r['excluded'] for r in ctx['ranking']):
                                    raise ValueError('invalid invited position')
                                position=dict(course=cid,text=text,event=eid)
                                if p.get('source'):
                                    quote=answer.get('peer_quote','')
                                    if not isinstance(quote,str) or not quote.strip() or quote not in s['seen'][p['source']]['text']:
                                        raise ValueError('response must cite the received note')
                                    if text.strip().casefold()==s['seen'][p['source']]['text'].strip().casefold():
                                        raise ValueError('use the recipient’s own reasoning instead of copying the received note')
                                    position.update(peer_quote=quote,responds_to=p['source'])
                                s['discussion_position']=position
                                if p.get('source'):
                                    schedule(1,'appraise',a,dict(source=p['source']))
                                if not ctx['isolation']:
                                    schedule(1,'sent',a,dict(channel='direct',audience=[p['partner']],course=cid,text=text,
                                        root=f'invited-{eid}',intent='considering',reply_to='',conversation=s['seen'][p['source']]['conversation'] if p.get('source') else eid,
                                        source='',speech='statement',created=t,discussion_turn=ctx['discussion_turn'],
                                        responds_to=p.get('source')))
                            else:self.apply(answer,ctx,s,ids,schedule)
                        except (KeyError,ValueError,TypeError) as exc:
                            schedule(0,'invalid_response',a,dict(error=str(exc)))
                            if ctx.get('discussion_turn') and not p.get('retry') and s['actions']<cfg['budget']-1:
                                schedule(1,k,a,dict(p,retry=True,position_error=str(exc)))
                self.save(eid,a,t,s,cs)
            self.db.execute('update queue set done=1 where id=?',(eid,))
            return True

    def natural_act(self,eid,t,kind,actor,event,state,courses,cfg,ids,model,schedule):
        if state['commitment']=='decided' and kind in ('deadline_approaching','deadline_final','review_opportunity'):
            return
        if event.get('wait_id') and state.get('pending_review')!=event['wait_id']:
            schedule(0,'review_superseded')
            return
        process=cfg['protocol']==peer.VERSION
        counters={'reply_opportunity':'reply_calls','inbox_opportunity':'inbox_calls'} if process else {}
        counter=counters.get(kind,'discretionary_calls')
        if kind=='reply_opportunity' and state['questions'].get(event['source'],{}).get('status')!='pending':
            return
        checkpoint=kind in ('official_opportunity','deadline_approaching','deadline_final') or cfg['protocol']==peer.VERSION and kind in ('appraise','exposure_review')
        if not checkpoint and not event.get('retry') and state.get(counter,0)>=cfg['budget']:
            schedule(0,'budget_exhausted',payload=dict(counter=counter))
            return
        if process:
            ctx=student_view.build(actor,state,courses,t,kind,event.get('source'),cfg['stage'] in ('pilot','network','sensitivity'))
            if cfg.get('task_contract_revision') in (4,5):
                ctx['required_choice'] = True
                ctx['state'].pop('private_opening', None)
                if cfg.get('task_contract_revision')==5 and kind=='deadline_final':ctx['state'].pop('personal_leaning',None)
            if cfg.get('task_contract_revision')==5 and kind=='appraise':ctx['course_grounded_appraisal']=True
            if event.get('retry'):ctx['validation_hint']=event.get('validation_error','Provide a valid response to the same task.')
            if kind=='encounter':ctx['present_contact']=event['partner']
            if kind=='reply_opportunity':ctx['reply_sender']=state['seen'][event['source']]['sender']
            ctx.update(natural=True,peer_protocol=True,minutes_remaining=cfg['days']*1440-t,
                       task={'inbox_opportunity':'check_inbox','exposure_review':'private_reconsideration','encounter':'encounter_response','reply_opportunity':'reply','deadline_approaching':'private_reconsideration','deadline_final':'commit','appraise':'appraise'}.get(kind,'plan_or_act'))
        else:
            ranks=ranking(state,courses,t)
            ctx=personal_context(state,courses,ranks,actor,t,kind,event.get('source'),cfg['stage']=='isolation')
            natural.extend_context(ctx,state,cfg)
        end=cfg['days']*1440
        ctx['calendar']=dict(selection_deadline=end,handbook_release=1440,reminders=cfg['reminders'])
        ctx['initial_act']=kind=='opportunity' and 'initial_position' not in state
        if not process:ctx['trigger_detail']=event
        if kind=='deadline_final':state['final_asked']=True
        if cfg['protocol'] in (interface.VERSION,peer.VERSION):
            interface.setup(ctx,(cfg['seed'],state['actions'] if cfg['protocol']==peer.VERSION else eid,actor))
            if process:
                ctx.update(initial_act=False)
                ctx['calendar']['handbook_release']=0
            else:
                ctx['handbooks_available']='official_notice' in state
                if ctx['handbooks_available']:ctx['official_notice']=state['official_notice']
            state.setdefault('option_orders',{})[str(eid)]=list(dict.fromkeys(b['properties']['action']['enum'][0] for b in action_schema(ctx)['oneOf']))
        started=time.monotonic()
        try:
            answer,usage,seconds=model(ctx)
            if not isinstance(answer,dict):raise ValueError('expected one JSON object')
        except ObserverLeak:
            self.db.execute("update run set status='invalid_due_to_observer_leak'")
            return
        except (ValueError,httpx.HTTPError,KeyError,TypeError) as exc:
            answer=dict(action='model_error',error=type(exc).__name__)
            usage={'unavailable':True}
            seconds=time.monotonic()-started
        self.db.execute('insert into calls values(?,?,?,?,?,?)',
            (eid,hashlib.sha256(encode(ctx).encode()).hexdigest(),encode(list(ctx['state']['seen'])),encode(answer),encode(usage),seconds))
        state['actions']+=1
        if not checkpoint and not event.get('retry'):state[counter]=state.get(counter,0)+1
        error=None
        if answer.get('action')=='model_error':
            error=answer.get('error','parse failure')
            schedule(0,'request_failed',payload=dict(error=error))
        else:
            before=encode(state)
            self.db.execute('savepoint proposed_action')
            try:
                validate_natural_action(ctx,answer)
                if ctx.get("required_choice"):peer.validate_decision(ctx,answer)
                action=answer['action']
                reason=answer.get('reason','')
                if not isinstance(reason,str) or not reason.strip():raise ValueError('missing reason')
                if ctx.get('peer_protocol'):peer.response_trace(ctx,answer,state,ids,eid)
                if not process and ctx.get('interface_v3') and (ctx['initial_act'] or action=='commit'):
                    state.setdefault('explanations',{})[str(eid)]=interface.explanation(ctx,answer)
                if ctx['initial_act']:
                    explanation=answer.get('initial_reason','')
                    if not isinstance(explanation,str) or not explanation.strip():raise ValueError('missing initial preference explanation')
                    terms=dict(ranks[0]['terms'],peer=ranks[0]['peer'],conditional=ranks[0]['conditional'])
                    maximum=max(terms.values())
                    term=answer.get('largest_score_term')
                    state['initial_position']=dict(course=ranks[0]['course'],reason=explanation,event=eid,
                        stated_largest_term=term,conflict_with_score_terms=term is not None and terms.get(term)!=maximum,
                        conflict_with_reported_course=bool(answer.get('explained_course',ranks[0]['course'])!=ranks[0]['course']))
                if kind=='deadline_final' and action not in ('commit','defer','reserve','undecided'):
                    raise ValueError('expected a final response')
                if kind=='deadline_final' and action in ('reserve','defer','undecided'):
                    state.update(final_answer=action,commitment=action)
                elif action=='other_topic' and process:
                    state.setdefault('encounter_notes',[]).append(dict(event=eid,partner=event['partner'],text=answer['text'],topic='non_course'))
                elif action=='reflect' and process:
                    state.setdefault('reflections',[]).append(dict(event=eid,before=state['personal_leaning'],after=answer['course'],reason=reason,origin='self_reflection'))
                    state['personal_leaning']=answer['course']
                elif ctx.get('interface_v3') and action in ('none','other_topic','reserve','defer'):
                    pass
                elif action=='wait':
                    if ctx.get('interface_v3'):
                        delta=answer['wait_hours']*60 if 'wait_hours' in answer else answer['wait_days']*1440
                        requested=t+delta;minute=min(end,max(t+state['review_interval'],requested))
                        state.setdefault('wait_schedule',{})[str(eid)]=dict(requested=requested,scheduled=minute,raw=answer)
                    else:requested,minute=natural.wait_time(answer,ctx,state)
                    if requested!=minute:schedule(0,'wait_clamped',payload=dict(requested=requested,scheduled=minute))
                    state.update(wait_target=answer.get('wait_for','time'),pending_review=eid)
                    if minute not in cfg['reminders'] and minute<end:
                        schedule(minute-t,'review_opportunity',payload=dict(wait_id=eid))
                    state['wait_review']=dict(minute=minute,reason=reason,trigger=eid)
                else:
                    self.apply(answer,ctx,state,ids,schedule,max_utterances=cfg.get('max_utterances',6))
                if 'resolved_question' in answer:
                    question=answer['resolved_question']
                    quote=answer.get('resolution_quote','')
                    source=event.get('source')
                    if kind!='appraise' or question not in state['open_questions'] or not quote or quote not in state['seen'][source]['text']:
                        raise ValueError('question resolution needs a matching visible quote')
                    state['open_questions'].remove(question)
                    state.setdefault('resolved_questions',[]).append(dict(question=question,quote=quote,source=source,event=eid))
                concern=answer.get('concern','').strip()
                new_question=bool(concern and concern not in state['open_questions'])
                if new_question:state['open_questions'].append(concern)
                state['question']=' '.join(state['open_questions']) or natural.NO_QUESTION
                state['last_action']=dict(action=action,reason=reason,time=t,event=eid)
                if kind=='appraise':
                    source=state['seen'][event['source']]
                    important=None if process else max(state['weights'],key=state['weights'].get)
                    unknown=not process and state['beliefs'][source['course']][important]['unknown']
                    new_intent=bool(source.get('intent') in ('considering','decided') and
                        ctx['state']['known_intentions'].get(source.get('sender'),{}).get('source')!=event['source'])
                    trigger=event.get('original_event',eid)
                    if process and source.get('speech') in ('question','reply') and source.get('sender') in ids and not source.get('cap_reached'):
                        schedule(1,'reply_opportunity',payload=dict(source=event['source']))
                    if (new_question or unknown or new_intent) and trigger not in state.setdefault('followed_triggers',[]):
                        state['followed_triggers'].append(trigger)
                        schedule(1,'opportunity',payload=dict(trigger_id=trigger,new_question=new_question,
                                  key_unknown=important if unknown else None,new_intention=new_intent))
                    else:schedule(0,'no_new_trigger',payload=dict(trigger_id=trigger))
            except (ValueError,KeyError,TypeError,AttributeError) as exc:
                self.db.execute('rollback to proposed_action')
                state.clear();state.update(json.loads(before))
                error=str(exc)
                schedule(0,'invalid_action',payload=dict(error=error))
            finally:self.db.execute('release proposed_action')
        retry_limit = 3 if ctx.get('required_choice') and kind=='deadline_final' else 1
        if error and int(event.get('retry',0)) < retry_limit:
            schedule(0 if kind=='deadline_final' else 1,kind,payload=dict(event,retry=int(event.get('retry',0))+1,
                original_event=eid,validation_error=error))

    def apply(self,r,ctx,s,ids,schedule,max_utterances=6):
        kind=r['action']; cid=str(r.get('course','')); text=str(r.get('text','')).strip()
        source=str(r.get('source','')); a=ctx['student']
        if source and source not in ctx['state']['seen']:raise ValueError('unread source')
        if kind in ('send','consult','judge','commit') and cid not in s['beliefs']:raise ValueError('invalid course')
        if ctx['trigger']=='final_review' and kind not in ('commit','wait'):raise ValueError('invalid closing decision')
        if kind=='send':
            channel=r['channel']; audience=r.get('recipients',[])
            if ctx.get('isolation') or not (ctx.get('group_available',True) or ctx.get('reply_sender')) or not text:raise ValueError('unavailable send')
            if channel=='group':audience=[i for i in ids if i!=a]
            elif (channel not in ('direct','multicast') or not set(audience)<=set(s['contacts']).union([ctx.get('reply_sender')])
                  or len(set(audience))!=len(audience) or len(audience)<(2 if channel=='multicast' else 1)
                  or channel=='direct' and len(audience)!=1):raise ValueError('invalid audience')
            reply=str(r.get('reply_to',''))
            if r.get('speech')=='reply' and not reply:raise ValueError('reply requires a read question')
            if reply and reply not in s.get('questions',{}):raise ValueError('reply requires a question')
            if reply and (reply not in ctx['state']['seen'] or s['seen'][reply]['sender'] not in audience):raise ValueError('invalid reply')
            if reply and reply in s.get('questions',{}):
                s['questions'][reply].update(status=r.get('outcome','answered'),reply_created=ctx['time'])
            root=s['seen'][source]['root'] if source else f"utterance-{a}-{ctx['time']}-{s['actions']}"
            attribution={}
            if ctx.get('peer_protocol'):
                limit=max_utterances
                turn=1
                if reply:
                    conversation=s['seen'][reply]['conversation']
                    # Count queued sends too so simultaneous replies share the cap.
                    turn=2+self.db.execute(
                        "select count(*) from queue where kind='sent' and json_extract(payload,'$.conversation')=?",
                        (conversation,)).fetchone()[0]
                    if turn>limit:raise ValueError('conversation turn limit')
                attribution.update(turn=turn,cap_reached=turn==limit,termination='turn_cap' if turn==limit else None,shares=r.get('shares'))
            if ctx.get('natural') and source:
                attribution['applicable_year']=s['seen'][source].get('year','unspecified')
            schedule(1,'sent',a,dict(**attribution,channel=channel,audience=audience,text=text,course=cid,root=root,intent=r.get('intent',''),reply_to=reply,conversation=s['seen'][reply].get('conversation',reply) if reply else None,source=source,speech=r.get('speech','statement'),created=ctx['time']))
        elif kind=='read':
            mid=int(r['message'])
            if mid not in s['inbox']:raise ValueError('not delivered')
            # Multiple opportunities may coincide. Reserve this read once.
            pending=self.db.execute("select 1 from queue where done=0 and actor=? and kind='read' and json_extract(payload,'$.message')=?",(a,mid)).fetchone()
            if not pending:schedule(1,'read',a,dict(message=mid))
        elif kind=='consult':
            if not ctx['handbooks_available']:raise ValueError('unreleased document')
            if (ctx.get('discussion') or ctx.get('natural')) and 'handbook-'+cid in s['seen']:raise ValueError('edition already read')
            if ctx.get('natural') and self.db.execute(
                "select 1 from queue where actor=? and kind='document_read' and done=0 and payload=?",(a,encode(dict(course=cid)))).fetchone():
                raise ValueError('consult already scheduled')
            schedule(1,'document_read',a,dict(course=cid))
        elif kind=='judge':
            e=s['seen'][source];quote=r['quote'];dim=r['dimension'];v=float(r['value'])
            if not quote or quote not in e['text'] or cid!=e['course'] or not 0<=v<=1:raise ValueError('unsupported judgment')
            if ctx.get('peer_protocol') and ctx['task']=='appraise':
                if source!=ctx['source']:raise ValueError('judge the current evidence')
                if r.get('peer_assessment') not in ('accept','partly_accept'):raise ValueError('a belief update requires accepting the claim')
            if ctx.get('natural') and not ctx.get('peer_protocol'):
                trust,threshold=natural.evidence_weight(s,e,dim)
                s['last_evidence_assessment']=dict(source=source,trust=trust,threshold=threshold,accepted=trust>=threshold)
                if trust<threshold:return
            if dim=='peer':
                if e.get('intent') not in ('considering','decided') or e['sender'] not in s['contacts']:raise ValueError('no known peer intention')
                s['known_intentions'][e['sender']]=dict(course=cid,strength=v*(1 if e['intent']=='decided' else .5),source=source,sent=e['sent'])
                expiry=e['sent']+3*1440-ctx['time']
                if expiry>0:schedule(expiry,'peer_expired',a,dict(sender=e['sender'],source=source))
            elif dim in DIMENSIONS:
                old=s['beliefs'][cid][dim]
                if old.get('root')==e['root'] and old['value']==v:return
                s['beliefs'][cid][dim]=dict(value=v,source=source,root=e['root'],quote=quote,unknown=False,
                    **({'applicable_year':e.get('year','unspecified'),'source_type':e.get('source_type','unknown')} if ctx.get('natural') else {}),
                    confidence=r.get('confidence'),previous_value=old['value'],previous_source=old['source'],
                    conflict=not old['unknown'] and abs(old['value']-v)>.2,updated=ctx['time'])
            else:raise ValueError('unknown dimension')
            if not ctx.get('natural') or ctx['trigger']!='appraise':schedule(1,'opportunity')
        elif kind=='commit':
            eligible=ctx['eligible'] if ctx.get('peer_protocol') else [x['course'] for x in ctx['ranking'] if not x['excluded']]
            if cid not in eligible:raise ValueError('ineligible')
            s.update(commitment='decided',choice=cid)
        elif kind=='plan':
            delay=int(r['delay'])
            if delay<1:raise ValueError('invalid delay')
            schedule(delay,'opportunity')
        elif kind=='wait':
            if r.get('notify')=='handbook_release' and not ctx['handbooks_available'] and not s.get('handbook_subscription'):
                s['handbook_subscription']=True
                schedule(1440-ctx['time'],'opportunity',a,dict(notification='requested handbook release alert'))
        else:raise ValueError('unknown action')
        if not ctx.get('natural'):s['question']=str(r.get('concern',s['question']))
        s['last_action']=dict(time=ctx['time'],action=kind,reason=r.get('reason',''))
