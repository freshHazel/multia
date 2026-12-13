"""The event queue, decisions and their consequences commit together."""
import hashlib
import json
import re
import random
import sqlite3
from concurrent.futures import ThreadPoolExecutor

from ..interaction.design import HANDBOOK
from ..interaction.opportunities import encounters
from ..interaction.population import ranking
from ..interaction.store import EventStore, encode
from . import VERSION, appraisal_v2, situation, preference
from . import year3
from .materials import cohort
from .design import end_minute
from .model import prepare, validate, submission_citations

DECISIONS={'share_opportunity','private_opening','opportunity','encounter','inbox_window','reply_opportunity',
           'deadline_final','appraise','appraisal_fallback','private_reconsideration'}
CAP=6


def digest(value):
    return hashlib.sha256(encode(value).encode()).hexdigest()


def awake(s,t):
    return s['sleep']['wake']<=t%1440<s['sleep']['bed']


def next_awake(s,t):
    if awake(s,t):return t
    return (t//1440+int(t%1440>=s['sleep']['bed']))*1440+s['sleep']['wake']


def annotation(text,cards,seen):
    named=[c['id'] for c in cards if c['name'].casefold() in text.casefold() or re.search(r'\b'+c['id']+r'\b',text,re.I)]
    refs=[k for k,e in seen.items() if e['text'].strip() and e['text'].casefold() in text.casefold()]
    cid=named[0] if len(named)==1 else ''
    if not cid and len(refs)==1:cid=seen[refs[0]]['course']
    question=bool('?' in text or re.match(r'\s*(?:what|which|how|why|when|where|who|could you|do you|can you|would you)\b',text,re.I))
    course_topic=bool(named or refs or re.search(r'\b(course|class|elective|assessment|grading|exam|workload|feedback|assignment|project|enrol\w*|prerequisites?)\b',text,re.I))
    intent=''
    if cid and re.search(r"\bI (?:am |'m )?(?:considering|leaning toward)|I.m considering",text,re.I):
        intent='considering'
    if cid and re.search(r"\bI (?:chose|selected|have chosen|have submitted)\b",text,re.I):
        intent='decided'
    return dict(intent=intent,course=cid,courses=named,source=refs[0] if len(refs)==1 else '',references=refs,
                speech='question' if question else 'statement',is_question=question,course_topic=course_topic,
                topic_class='course_related' if course_topic else 'non_course',annotation_origin='posthoc_rules_v2')


class Study(EventStore):
    def __init__(self,path,cfg):
        if cfg.get('protocol')!=VERSION:raise ValueError('incompatible protocol')
        super().__init__(path)
        self.cfg=cfg
        if self.db.execute("select 1 from sqlite_master where name='run'").fetchone():
            old=json.loads(self.db.execute('select config from run').fetchone()[0])
            if old!=cfg:raise ValueError('checkpoint configuration or protocol mismatch')
            self.cards=json.loads(self.db.execute('select courses from run').fetchone()[0])

    def initialize(self,frozen=None):
        cfg=self.cfg
        matched=cfg['stage']=='isolation' or bool((cfg.get('ablation_of') or cfg.get('repeat_of')))
        if matched!=(frozen is not None):
            raise ValueError('matched run requires frozen opening')
        if (cfg.get('ablation_of') or cfg.get('repeat_of')) and digest(frozen)!=cfg['opening_hash']:
            raise ValueError('invalid ablation opening')
        # Build one common pre-treatment background before applying either survey cohort.
        background_year = None if cfg.get('cohort') in year3.COHORTS else cfg.get('academic_year')
        self.cards,agents=cohort(cfg['count'],cfg['seed'],profile_version=cfg.get('profile_version',1),
                                academic_year=background_year)
        if cfg.get('cohort') in year3.COHORTS:
            year3.apply(agents,cfg['seed'],cfg['cohort'])
        if cfg.get('peer_experience') in ('relayed','mixed'):
            from .network_experiences import allocate
            allocate(agents,self.cards,cfg)
        if frozen:
            if set(agents)!=set(frozen):raise ValueError('opening population mismatch')
            agents=frozen
        self.db.executescript("""
        create table run(config text,courses text,status text);
        create table queue(id integer primary key,t integer,kind text,actor text,payload text,parent integer,done integer default 0);
        create index pending on queue(done,t,id);
        create table snapshots(event integer,actor text,t integer,state text,ranking text,primary key(event,actor));
        create index recent on snapshots(actor,t desc,event desc);
        create table calls(event integer primary key,context_hash text,visible text,response text,usage text,seconds real);
        """)
        with self.db:
            self.db.execute('insert into run values(?,?,?)',(encode(cfg),encode(self.cards),'running'))
            start=self.add(540,'selection_open')
            deadline=end_minute(cfg['days'])
            published=self.add(600,'document_available',parent=start)
            submission_open=cfg.get('submission_open_minute')
            for actor,s in agents.items():
                self.save(start,actor,540,s,self.cards)
                if not frozen:self.add(540,'private_opening',actor,parent=start)
                elif (cfg.get('ablation_of') or cfg.get('repeat_of')):
                    self.add(540,'frozen_opening',actor,parent=start)
                self.add(540+s['check_delay'],'opportunity',actor,parent=start)
                self.add(600+s['check_delay'],'notice_read',actor,parent=published)
                for days_left in (2,1):
                    if cfg.get('appraisal_protocol')=='v2' and deadline-days_left*1440 < 540:continue
                    self.add(deadline-days_left*1440,'deadline_reminder',actor,dict(days_left=days_left),start)
                for day in range(cfg['days']+1):
                    self.add(day*1440+s['contact_window'][0],'inbox_window',actor,parent=start)
                if 'situation' in s:
                    for when, delta, reason in situation.calendar(actor, cfg['seed'], cfg['days'], s['free_hours'], cfg['personal_calendar']):
                        self.add(when,'availability_changed',actor,dict(hours_delta=delta,reason=reason),start)
                if submission_open is not None:
                    when=next_awake(s,submission_open)
                    if when<deadline:
                        self.add(when,'opportunity',actor,dict(source='submission_open'),start)
                self.add(deadline,'deadline_final',actor,parent=start)
            isolation=cfg['stage']=='isolation'
            self.add(600,'suppressed_by_condition' if isolation else 'group_background',payload={'opportunity':'group_background'},parent=start)
            if cfg.get('share_opportunity') and not isolation:
                for actor,state in agents.items():
                    if any(row['source_type'] in ('firsthand','relayed') for row in state['seen'].values()):
                        rng=random.Random(f"share:{cfg['seed']}:{actor}")
                        minute=next_awake(state,rng.randint(13*60,1440+18*60))
                        assert minute<=1440+18*60 and minute<submission_open
                        self.add(minute,'share_opportunity',actor,parent=start)
            pairs=set()
            for t,a,b in sorted(encounters(agents,cfg['seed'],cfg['days']+1,'baseline')):
                key=(t//1440,*sorted((a,b)))
                if 540<t<deadline and key not in pairs:
                    pairs.add(key)
                    self.add(t,'suppressed_by_condition' if isolation else 'encounter',a,dict(partner=b,opportunity='encounter'),start)
            if cfg['stage']=='network':
                from .gates import REGISTRY
                self.add(REGISTRY['chain']['checkpoint_minute'],'mechanism_checkpoint',parent=start)
            self.add(deadline,'deadline',parent=start)
        # Match a checkpoint reopened by the CLI, including serialized field order in prompts.
        self.cards=json.loads(encode(self.cards))

    def state(self,a):
        return json.loads(self.db.execute('select state from snapshots where actor=? order by t desc,event desc limit 1',(a,)).fetchone()[0])

    def actors(self):
        return [r[0] for r in self.db.execute('select distinct actor from snapshots order by actor')]

    def message(self,actor,t,to,text,parent,channel,state,reply=None,share=False):
        info=annotation(text,self.cards,state.get('seen',{}))
        audience=[a for a in self.actors() if a!=actor] if to=='student_group' else [to]
        turn=reply['turn']+1 if reply else 1
        src=state.get('seen',{}).get(info['source'],{})
        data=dict(info,text=text,channel=channel,audience=audience,origin='synthetic' if not actor else 'student',
                  turn=turn,cap_reached=turn>=CAP,reply_to=reply['message'] if reply else '',
                  root=src.get('root') or f'utterance-{parent}',conversation=reply['conversation'] if reply else parent)
        if share:
            data['share_opportunity']=True
        mid=self.add(t,'sent',actor,data,parent)
        for a in audience:self.add(t if channel=='encounter' else t+1,'delivered',a,dict(message=mid),mid)

    def one(self,e):
        s=self.state(e['actor']) if e['actor'] else {}
        if e['kind'] not in DECISIONS:return s,None
        if e['kind']=='opportunity' and s.get('discretionary',0)>=self.cfg['budget']:return s,None
        if e['kind']=='inbox_window' and not s.get('inbox'):return s,None
        if e['kind'] in ('deadline_final','opportunity') and s.get('choice'):return s,None
        if not awake(s,e['t']):return s,None
        return s,prepare(self.cards,s,e,self.cfg)

    def apply(self,e,s,r,appraisal=None):
        eid,t,k,a,p=[e[key] for key in ('id','t','kind','actor','payload')]
        def add(kind,delay=0,**payload):
            return self.add(t+delay,kind,a,payload,eid)
        if k in DECISIONS and not awake(s,t):
            self.add(next_awake(s,t),k,a,p,eid)
            return
        if k=='private_opening':
            s['private_opening']=dict(r,event=eid)
            if self.cfg.get('profile_version')==4:
                preference.opening(s,r)
            s['personal_leaning']=r['course']
            s['open_questions']=list(dict.fromkeys(s['open_questions']+r['questions']))
            s['question']=' '.join(s['open_questions'])
            if 'situation' in s and r['course']:
                situation.record_confidence(s,e,r['course'],r['confidence'],r['reason'])
        elif k=='availability_changed':
            situation.record_hours(s,e)
            if not s.get('choice') and s.get('discretionary',0)<self.cfg['budget']:
                add('opportunity',source='calendar')
        elif k=='notice_read':
            s.update(handbook_available=True,last_notice='Official course handbooks for all four courses are now available to read.')
            add('opportunity',source='official_notice')
        elif k=='deadline_reminder':
            s['last_notice']=f"The course selection window closes in {p['days_left']} day(s)."
        elif k=='opportunity' and r is None and not s.get('choice') and s.get('discretionary',0)>=self.cfg['budget']:
            add('budget_exhausted')
        elif k=='group_background':
            self.message('',t,'student_group',"I'm looking through the elective options this week. Anyone else still deciding?",eid,'group',{})
        elif k=='delivered':
            mid=p['message']; row=self.db.execute('select actor,payload from queue where id=?',(mid,)).fetchone()
            msg=json.loads(row[1]);s['inbox'].append(mid)
            s.setdefault('previews',{})[str(mid)]=dict(sender=row[0] or 'Student group',is_question=msg['is_question'],channel=msg['channel'])
            if msg['channel']=='encounter':
                add('read',message=mid)
            elif self.cfg.get('reply_notifications') and msg.get('reply_to') and not s.get('choice'):
                parent = self.db.execute('select actor,payload from queue where id=?', (msg['reply_to'],)).fetchone()
                if parent and parent[0] == a and json.loads(parent[1])['is_question']:
                    s['previews'][str(mid)]['reply_to_my_question'] = True
                    when = next_awake(s, t)
                    if when < end_minute(self.cfg['days']) and not self.db.execute(
                        "select 1 from queue where actor=? and t=? and kind='inbox_window' and done=0",
                        (a, when)).fetchone():
                        self.add(when, 'inbox_window', a, dict(source='reply_notification'), eid)
        elif k=='read':
            mid=p['message']
            if mid not in s['inbox']:
                # The request was legal when made. A prior request already consumed this message.
                self.db.execute("update queue set kind='already_read' where id=?", (eid,))
                return
            s['inbox'].remove(mid);del s['previews'][str(mid)]
            row=self.db.execute('select actor,t,payload from queue where id=?',(mid,)).fetchone()
            msg=json.loads(row[2]);s['seen'][str(mid)]=dict(msg,sender=row[0],sent=row[1],read=t,
                    source_type='peer statement' if row[0] else 'environment',year='current',message=mid)
            group_question = self.cfg.get('group_reply_choice') and msg['channel']=='group'
            compare_first=bool(self.cfg.get('profile_version')==4 and row[0] and not s.get('choice'))
            if compare_first:add('appraise',source=str(mid))
            if (row[0] or group_question) and (msg['is_question'] or msg['channel']=='encounter') and not msg['cap_reached']:
                add('reply_opportunity',source=str(mid),partner=row[0])
            if not compare_first:add('appraise',source=str(mid))
        elif k=='document_read':
            cid=p['course'];key='handbook-'+cid
            if key not in s['seen']:
                s['seen'][key]=dict(text=HANDBOOK[[c['id'] for c in self.cards].index(cid)],course=cid,root=key,read=t,
                                    year='current',sender='handbook',source_type='official',origin='synthetic')
                add('appraise',source=key)
        elif k=='appraise':
            if appraisal is not None:
                appraisal_v2.apply(s,p['source'],r,appraisal,t,eid)
            else:
                src=s['seen'][p['source']]
                previous=s.get('personal_leaning','')
                s['personal_leaning']=r['leaning']
                s['last_peer_assessment']=dict(source=p['source'],before=previous,after=r['leaning'],**r)
                s['open_questions']=r['questions']
                s['question']=' '.join(r['questions'])
                for claim in r['claims']:
                    dim=claim['dimension']
                    cid=src['course']
                    if dim=='peer':
                        s['known_intentions'][src['sender']]=dict(course=cid,strength=claim['value']*(1 if src['intent']=='decided' else .5),
                            sent=src['sent'],source=p['source'],intent_status=src['intent'],origin='read_peer_intention')
                    elif cid and dim!='unchanged':
                        s['beliefs'][cid][dim]=dict(value=claim['value'],quote=claim['quote'],source=p['source'],root=src['root'],updated=t,unknown=False)
            if 'situation' in s and (appraisal is None or
                    appraisal['parsed'] and all(c['adopted'] for c in appraisal['claims'])):
                review=r['course_confidence_review']
                claims = appraisal['claims'] if appraisal is not None else r['claims']
                evidence = [{k:c[k] for k in ('evidence_ids','quotes','quote','reported_basis') if k in c}
                            for c in claims]
                situation.record_confidence(s,e,review['course'],review['level'],r['reason'],p['source'],evidence)
            if 'current_comparison' in s and not s.get('choice') and (appraisal is None or appraisal['header_valid']):
                preference.reconsider(s,eid,r,p['source'])
            # One follow-up opportunity per fresh source, within the existing discretionary budget.
            if s.get('discretionary',0)<self.cfg['budget'] and not s.get('choice') and t+1<end_minute(self.cfg['days']):
                add('opportunity',1,source=p['source'])
        elif k=='private_reconsideration':
            if 'current_comparison' in s and not s.get('choice'):
                preference.reconsider(s,eid,r)
            if 'situation' in s and r['leaning']:
                situation.record_confidence(s,e,r['leaning'],r['confidence'],r['reason'])
            s['private_review']=dict(r,origin='self_reflection',event=eid,before=s.get('personal_leaning'))
            s['personal_leaning']=r['leaning']
            s['open_questions']=r['questions']
            s['question']=' '.join(r['questions'])
            if t<end_minute(self.cfg['days']) and not s.get('choice'):
                add('opportunity')
        elif k=='appraisal_fallback':
            s['last_peer_assessment']=dict(source=p['source'],reason=r['reason'],assessment='unresolved')
        elif r is not None:
            action=r['action']
            if 'situation' in s:
                s['last_situated_action']=dict(r,event=eid,
                    review_event=(s['situation']['last_change'] or {}).get('event'))
            if k=='opportunity':s['discretionary']=s.get('discretionary',0)+1
            if k=='share_opportunity':
                outcome=dict(action=action,reason=r['reason'])
                if action in ('share_group','share_contact'):
                    to='student_group' if action=='share_group' else r['to']
                    outcome.update(to=to,text=r['text'])
                    self.message(a,t,to,r['text'],eid,'group' if action=='share_group' else 'direct',s,share=True)
                self.db.execute('update queue set payload=? where id=?',(encode(dict(p,outcome=outcome)),eid))
            elif action=='send':
                reply=s['seen'][p['source']] if k=='reply_opportunity' else None
                channel='encounter' if k=='encounter' or reply and reply['channel']=='encounter' else ('group' if r['to']=='student_group' else 'direct')
                self.message(a,t,r['to'],r['text'],eid,channel,s,reply)
            elif action=='read':add('read',message=int(r['message']))
            elif action=='consult':add('document_read',course=r['course'])
            elif action=='submit':
                if t<self.cfg.get('submission_open_minute',0):
                    raise ValueError('submission attempted before the window opened')
                if self.cfg.get('submission_evidence'):
                    s['submission_evidence']=list(r.get('evidence_used', []))
                s.update(choice=r['course'],commitment='decided',final_outcome='submitted',submission_reason=r['reason'])
            elif k=='deadline_final':
                s.update(final_outcome={'defer':'deferred','hold':'reserved','none':'no_choice'}[action],
                         commitment=action,deadline_reason=r.get('reason'))
            elif action=='wait' and k=='opportunity' and s['discretionary']<self.cfg['budget']:
                minutes=r.get('wait_hours',0)*60+r.get('wait_days',0)*1440
                when=min(end_minute(self.cfg['days']),next_awake(s,t+max(minutes,s['review_interval'])))
                add('wait_scheduled',requested_minutes=minutes,scheduled_at=when,clamped=when!=t+minutes)
                if when<end_minute(self.cfg['days']):
                    task='private_reconsideration' if self.cfg.get('scheduled_private_review') else 'opportunity'
                    self.add(when,task,a,{},eid)
        elif k=='deadline':
            states = [self.state(actor) for actor in self.actors()]
            complete = all(s.get('final_outcome') and s.get('private_opening') for s in states)
            if self.cfg.get('require_deadline_choice'):
                complete = complete and len(states) == self.cfg['count'] and all(
                    s.get('final_outcome') == 'submitted' and s.get('choice') for s in states
                )
            self.db.execute('update run set status=?',('complete' if complete else 'incomplete',))

    def step_batch(self,model,pool):
        # One writer owns this transaction. Equal-time actor inputs can be computed
        # concurrently; a repeated actor or a state-changing system event is a barrier.
        with self.db:
            self.db.execute('begin immediate')
            rows=self.db.execute("select * from queue where done=0 order by t,(kind='deadline'),id limit 128").fetchall()
            if not rows:return False
            batch=[];actors=set()
            for row in rows:
                e=dict(row);e['payload']=json.loads(e['payload'])
                if batch and (row['t']!=rows[0]['t'] or not batch[0][2] or row['kind'] not in DECISIONS or row['actor'] in actors):break
                s,req=self.one(e)
                if batch and not req:break
                batch.append((e,s,req));actors.add(row['actor'])
                if not req:break
            futures=[pool.submit(model,req) if req else None for _,_,req in batch]
            for (e,s,req),future in zip(batch,futures,strict=True):
                response=None;error=None;appraisal=None
                if future:
                    response,usage,seconds=future.result()
                    recorded_response = response
                    if self.cfg.get('appraisal_protocol')=='v2' and e['kind']=='appraise':
                        appraisal=appraisal_v2.evaluate(req,response,2 if e['payload'].get('retry') else 1)
                        usage=dict(usage,appraisal_v2=appraisal)
                        if not appraisal['adopted']:error=','.join(appraisal['error_codes'])
                    else:
                        try:
                            if self.cfg.get('submission_citation_revision') == 2 and response.get('action') == 'submit':
                                response, citation_audit = submission_citations(response, req)
                                usage = dict(usage, **citation_audit)
                                # Validate the decision independently of the optional citation count.
                                checked = dict(response)
                                if 'evidence_used' in checked:
                                    checked['evidence_used'] = checked['evidence_used'][:4]
                                validate(req, checked)
                            else:
                                validate(req,response)
                        except ValueError as exc:error=str(exc)
                    usage=dict(usage,request_context=req)
                    self.db.execute('insert into calls values(?,?,?,?,?,?)',(e['id'],digest(req),encode(list(s['seen'])),encode(recorded_response),encode(usage),seconds))
                    s['actions']+=1
                if error:
                    self.add(e['t'],'validation_failed',e['actor'],dict(reason=error,task=e['kind']),e['id'])
                    if appraisal is not None:
                        if appraisal['attempt']==1:
                            self.add(e['t'],'appraise',e['actor'],dict(e['payload'],retry=True,error=error),e['id'])
                        else:
                            s['last_peer_assessment']=dict(source=e['payload']['source'],event=e['id'],status='evaluation_failed',error_codes=appraisal['error_codes'])
                    elif e['kind']=='appraise':self.add(e['t'],'appraisal_fallback',e['actor'],e['payload'],e['id'])
                    elif not e['payload'].get('retry') and e['kind']!='appraisal_fallback':
                        self.add(e['t'],e['kind'],e['actor'],dict(e['payload'],retry=True,error=error),e['id'])
                    elif e['kind']=='deadline_final':
                        s['final_outcome']='model_failed'
                else:self.apply(e,s,response,appraisal)
                if e['actor']:self.save(e['id'],e['actor'],e['t'],s,self.cards)
                self.db.execute('update queue set done=1 where id=?',(e['id'],))
        return True

    def execute(self,model,workers):
        if self.db.execute('select status from run').fetchone()[0]=='BLOCKED_MECHANISM':
            return self.export()
        observation_days=iter(self.cfg.get('smoke_observation_days',[]))
        observation_day=next(observation_days,None)
        with ThreadPoolExecutor(max_workers=workers) as pool:
            while True:
                next_row=self.db.execute('select min(t) from queue where done=0').fetchone()
                if next_row[0] is None:break
                while observation_day is not None and next_row[0]>end_minute(observation_day):
                    answers=self.db.execute(
                        "select count(*) from calls c join queue q on q.id=c.event where q.kind='appraise' "
                        "and q.t<=? and json_type(c.usage,'$.raw_output')='text'",
                        (end_minute(observation_day),)).fetchone()[0]
                    if answers>=self.cfg['smoke_response_target'] and observation_day<self.cfg['days']:
                        with self.db:self.db.execute("update run set status='smoke_sampled'")
                        return self.export()
                    observation_day=next(observation_days,None)
                if next_row[0]>540 and not getattr(self,'openings_checked',False):
                    if not all('private_opening' in self.state(a) for a in self.actors()):
                        with self.db:self.db.execute("update run set status='INCOMPLETE_OPENING'")
                        break
                    if self.cfg['stage']=='network' and self.cfg.get('opening_hash'):
                        if digest({a:self.state(a) for a in self.actors()})!=self.cfg['opening_hash']:
                            raise ValueError('Natural opening differs from the frozen manifest')
                    self.openings_checked=True
                if not self.step_batch(model,pool):break
                if self.cfg['stage']=='network' and self.db.execute("select 1 from queue where kind='mechanism_checkpoint' and done=1").fetchone():
                    if not getattr(self,'checkpoint_passed',False):
                        from .gates import mechanism
                        result=mechanism(self.export())
                        if not result['passed']:
                            with self.db:self.db.execute("update run set status='BLOCKED_MECHANISM'")
                            break
                        self.checkpoint_passed=True
        return self.export()
