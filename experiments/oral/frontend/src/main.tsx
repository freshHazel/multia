import React, {useState} from 'react';
import {createRoot} from 'react-dom/client';
import {DecisionEvolution} from './DecisionEvolution';
import {EvidenceInspector} from './EvidenceInspector';
import {Encounters} from './Encounters';
import {ProcessMeasures} from './ProcessMeasures';
import {PairResults} from './PairResults';
import {Comparison} from './Comparison';
import {Flow, type TraceEvent} from './Flow';
import './time.css';

type Score = {
  course: string; name: string; total: number; excluded: string[];
  terms: Record<string,number>; peer: number; conditional: number;
};
type Snap = {
  actor: string; t: number; event: number;
  state: {
    origins?:Record<string,string>; submission_reason?:string; final_outcome?:string; name:string; goal:string; free_hours:number; question:string; commitment:string;
    private_opening?:{course:string;reason:string;questions:string[];alternative?:string;tradeoff?:string;confidence?:string};personal_leaning?:string;choice?:string;prior_experience?:string;
    contact_background?:Record<string,{course:string;basis:string}>; contacts:Record<string,number>; seen:Record<string,unknown>; beliefs:unknown;
    open_questions?:string[]; inbox?:number[];sharing_style?:string;relationship_type?:Record<string,string>; profile:{academic_stage:number;major?:string;career_goals?:string[];interests?:string[];risk_tolerance?:number;grade_priority?:number;workload_sensitivity?:number;sources?:Record<string,string>}; actions:number;
  };
  ranking:Score[];
};
type Data = {
  config:{protocol:string;run_id:string;model:string;stage:string;provider:string;seed:number;days:number;count:number};t0_snapshot_hash?:string;
  analysis?:{belief_changes?:{event:number,actor:string,same_top:boolean}[]};
  status:string;events:TraceEvent[];snapshots:Snap[];
  calls:{event:number;response:{action:string;reason?:string}}[];
};
function clock(t:number) {
  return 'Day '+(Math.floor(t/1440))+' · '+String(Math.floor(t%1440/60)).padStart(2,'0')+':'+String(t%60).padStart(2,'0');
}

function Student({snap,history}:{snap:Snap;history:Snap[]}) {
  const s=snap.state;
  const name=(id?:string)=>snap.ranking.find(r=>r.course===id)?.name ?? 'Undecided';
  return <article>
    <p className="profile-meta">Synthetic student · {snap.actor} · {clock(snap.t)}</p>
    <h2>{s.name}</h2>
    <p>Year {s.profile.academic_stage} · {s.profile.major}</p>
    <dl className="choice-strip"><div><dt>Private preference</dt><dd>{name(s.personal_leaning)}</dd></div><div><dt>Submitted course</dt><dd>{s.choice?name(s.choice):'Pending'}</dd></div></dl>
    <h3>Personal profile</h3><dl className="profile-facts">
    <dt>Main goal</dt><dd>{s.goal}</dd><dt>Available time</dt><dd>{s.free_hours} hours per week</dd>
    <dt>Interests</dt><dd>{s.profile.interests?.join(', ')||'Unrecorded'}</dd>
    <dt>Career goals</dt><dd>{s.profile.career_goals?.join(', ')||'Unrecorded'}</dd>
    <dt>Risk tolerance</dt><dd>{s.profile.risk_tolerance??'Unrecorded'}</dd>
    <dt>Grade priority / workload sensitivity</dt><dd>{s.profile.grade_priority??"Unrecorded"} / {s.profile.workload_sensitivity??"Unrecorded"}</dd>
    <dt>Communication</dt><dd>{s.sharing_style||'Unrecorded'}</dd></dl>
    <h3>Course ranking · Observer-only</h3>
    {snap.ranking.map(r=><details className="course-score" key={r.course}>
      <summary>{r.name} <meter min={0} max={Math.max(1,...snap.ranking.map(row=>row.total))} value={r.total}/> <b>{r.total.toFixed(3)}</b> {r.excluded.length>0&&<small>Ineligible · {r.excluded.join(', ')}</small>}</summary>
      <table><tbody>{Object.entries({...r.terms,conditional:r.conditional,peer:r.peer}).map(([name,value])=>
        <tr key={name}><th>{name}</th><td>{value.toFixed(4)}</td></tr>)}</tbody></table>
    </details>)}
    <p className="decision-status">Commitment · {s.commitment==='deadline unresolved'?'No submission recorded at deadline':s.commitment}</p>
    <p>Deadline response · {s.final_outcome?.replaceAll('_',' ') ?? (s.commitment==='deadline unresolved'?'Legacy / missing':'Pending')}</p>
    <p>Current question · {s.question || 'None recorded'}</p>
    {s.private_opening&&<>
      <h3>Private judgement</h3>
      <dl className="profile-facts"><dt>Opening preference</dt><dd>{name(s.private_opening.course)}</dd>
      <dt>Opening reason</dt><dd>{s.private_opening.reason}</dd>
      {s.private_opening.alternative&&<><dt>Closest alternative</dt><dd>{name(s.private_opening.alternative)}</dd>
      <dt>Trade-off at opening</dt><dd>{s.private_opening.tradeoff}</dd></>}
      <dt>Opening questions</dt><dd>{s.private_opening.questions.join(' ')||'None reported'}</dd>
      <dt>Opening confidence</dt><dd>{s.private_opening.confidence||'Unrecorded'}</dd><dt>Current leaning</dt><dd>{name(s.personal_leaning)}</dd>
      <dt>Submitted course</dt><dd>{s.choice?name(s.choice):'No submission recorded'}</dd>{s.submission_reason&&<><dt>Reason for submission</dt><dd>{s.submission_reason}</dd></>}</dl>
      <a href="#inspector">Open evidence read by {s.name}</a><h3>Experience and contacts</h3><p>{s.prior_experience}</p>
      {Object.keys(s.contacts).length?<ul>{Object.keys(s.contacts).map(id=><li key={id}>{id} · {s.relationship_type?.[id]}{s.contact_background?.[id]&&' · '+s.contact_background[id].basis+' · '+name(s.contact_background[id].course)}</li>)}</ul>:<p>No recorded contacts</p>}
    </>}
    <p>Unread at this moment · {s.inbox?.length??0}</p>
    <details><summary>Sources of profile fields</summary><dl className="profile-facts">{Object.entries({...s.profile.sources,...s.origins}).map(([field,origin])=><React.Fragment key={field}><dt>{field.replaceAll('_',' ')}</dt><dd>{origin}</dd></React.Fragment>)}</dl></details>
    <details><summary>Recorded student state</summary><pre>{JSON.stringify(s,null,2)}</pre></details>
    <Comparison key={snap.actor} history={history}/>
  </article>;
}

function App() {
  const [data,setData]=useState<Data|undefined>(() => {
    const saved=document.getElementById('saved-run')?.textContent;
    const parsed=saved ? JSON.parse(saved) as Data : undefined;
    return parsed?.config?.protocol==='fmp-peer-choice-3' ? parsed : undefined;
  });
  const [loaded,storeRuns]=useState<Data[]>(data?[data]:[]);
  const [index,seek]=useState((data?.events.length??1)-1),[actor,select]=useState('S01');
  const [dayCursor,setDay]=useState<number|null>(null);
  const [filter,setFilter]=useState('all');
  const [evidence,setEvidence]=useState('');
  const [query,search]=useState(''),[error,fail]=useState('');
  const events=data?.events.slice(0,index+1)??[], now=events.at(-1);
  const active=new Set(events.map(e=>e.id));
  const snapshots=data?.snapshots.filter(s=>active.has(s.event))??[];
  const states=new Map(snapshots.map(s=>[s.actor,s]));
  const current=states.get(actor);
  const decisions=data?.calls.filter(c=>active.has(c.event))??[];

  const senders=new Set(events.filter(e=>e.kind==='sent').map(e=>e.actor));
  const groups=new Set(events.filter(e=>e.kind==='sent'&&e.payload.channel==='group').map(e=>e.id));
  const sameLeaning=new Set<string>();
  const previous=new Map<string,Snap>();
  const changes=new Set(data?.analysis?.belief_changes?.map(c=>c.event));
  for (const snap of snapshots) {
    const prev=previous.get(snap.actor);
    if (changes.has(snap.event)&&prev?.state.personal_leaning&&prev.state.personal_leaning===snap.state.personal_leaning)
      sameLeaning.add(snap.actor);
    previous.set(snap.actor,snap);
  }
  function matchesFilter(s:Snap) {
    if(filter==='silent')return !senders.has(s.actor);
    if(filter==='questions')return Boolean(s.state.open_questions?.length);
    if(filter==='unread')return s.state.inbox?.some(id=>groups.has(id));
    if(filter==='stable')return sameLeaning.has(s.actor);
    return true;
  }

  function showRun(d:Data) {
    setData(d);setDay(null);seek(d.events.length-1);select(d.snapshots[0].actor);search('');setFilter('all');fail('');
  }
  async function openRun(file?:File) {
    if(!file)return;
    try {
      const d=JSON.parse(await file.text()) as Data;
      if(d.config?.protocol!=='fmp-peer-choice-3'||!d.events?.length||!Array.isArray(d.calls)||!d.snapshots?.length)
        throw Error('Select an fmp-peer-choice-3 replay.');
      storeRuns(runs=>[...runs.filter(r=>r.config.run_id!==d.config.run_id),d]);showRun(d);
    } catch(e) {fail(String(e));}
  }
  return <main>
    <header><h1>Student decisions</h1><label>Open a saved run <input type="file" accept=".json" onChange={e=>openRun(e.target.files?.[0])}/></label></header>
    {data ? <p><a href="./sharing.html">查看 v4e 正式实验结果</a></p> :
      <iframe title="v4e 分年级选课结果" src="./sharing.html" style={{width:'100%',height:'85vh',border:0}}/>}
    {error&&<p role="alert">{error}</p>}
    {data&&now&&<>
      <nav aria-label="Research views">{[['overview','Overview'],['profiles','Student profiles'],['evolution','Decision evolution'],['inspector','Evidence inspector'],['encounters','Conversations'],['channels','Channels'],['silence','Silence'],['flow','Information flow'],['control','Control comparison']].map(([id,name])=><a key={id} href={'#'+id}>{name}</a>)}</nav>
      <h2 id="overview">Overview</h2>
      <label>Current run <select value={data.config.run_id} onChange={e=>{const run=loaded.find(r=>r.config.run_id===e.target.value);if(run)showRun(run)}}>
        {loaded.map(r=><option key={r.config.run_id}>{r.config.run_id}</option>)}</select></label>
      <p>{data.config.stage==='pilot'?(data.config.provider==='ollama'?'LOCAL_8B_TEST':'HPC_14B_PILOT'):'HPC_14B_MAIN'} · {data.config.stage} · Seed {data.config.seed}</p>
      <p>{[data.config.run_id,data.config.protocol,data.config.model,data.status].join(' · ')}</p>
      <h2>Timeline</h2>
      <label>{dayCursor===null?clock(now.t):'End of day '+dayCursor} · {now.kind} · Event #{now.id}
        <input type="range" min="0" max={data.events.length-1} value={index} onChange={e=>{setDay(null);seek(+e.target.value)}}/>
      </label>
      <label>Simulation day <select value={dayCursor??Math.min(data.config.days,Math.floor(now.t/1440))}
        onChange={e=>{const day=+e.target.value;setDay(day);const next=day===data.config.days?-1:data.events.findIndex(x=>x.t>=(day+1)*1440);seek(next===-1?data.events.length-1:Math.max(0,next-1))}}>
        {Array.from({length:data.config.days+1},(_,i)=><option key={i}>{i}</option>)}
      </select></label>
      <p>{states.size} students · {events.filter(e=>e.kind==='sent'&&e.actor).length} student messages · {decisions.length} recorded responses</p>
      <details><summary>Event and model record</summary><pre>{JSON.stringify({event:now,response:decisions.find(c=>c.event===now.id)},null,2)}</pre></details>
      <section id="profiles"><aside><h2>Students</h2><input aria-label="Search students" placeholder="Name, goal, year or top course" value={query} onChange={e=>search(e.target.value)}/>
        <label>Filter students <select value={filter} onChange={e=>setFilter(e.target.value)}>
          <option value="all">All students</option><option value="silent">No sent messages</option>
          <option value="questions">Has open questions</option><option value="unread">Has unread group messages</option>
          <option value="stable">Belief changed with same private leaning</option></select></label>
        {[...states.values()].filter(matchesFilter).filter(s=>[s.state.name,s.state.goal,s.state.personal_leaning||'undecided',s.actor,Object.keys(s.state.contacts).length+' contacts',s.state.actions+' actions','year '+s.state.profile.academic_stage,s.ranking[0]?.name].join(' ').toLowerCase().includes(query.toLowerCase()))
          .map(s=><button aria-pressed={s.actor===actor} key={s.actor} onClick={()=>select(s.actor)}><strong>{s.state.name}</strong><small>{s.actor} · {s.state.goal}</small></button>)}
      </aside>{current&&<Student snap={current} history={snapshots.filter(s=>s.actor===actor)}/>}</section>
      <h2 id="evolution">Decision evolution</h2>
      {current&&<Comparison key={actor} history={snapshots.filter(s=>s.actor===actor)}/>}
      <DecisionEvolution history={snapshots.filter(s=>s.actor===actor)} events={events}/>
      <h2 id="inspector">Evidence inspector</h2>
      <EvidenceInspector key={actor+evidence} initialSource={evidence} actor={actor} events={events} calls={decisions} history={snapshots.filter(s=>s.actor===actor)}/>
      <div id="encounters"/><Encounters events={events} calls={decisions} cohort={data.config.count}/>
      <ProcessMeasures events={events}/>
      <h2 id="control">Control comparison</h2><p>One network case · Frozen opening {data.t0_snapshot_hash||'Unavailable'}</p>
      <p>Contact sensitivity, controlled exposure and additional networks · NOT RUN</p>
      {index===data.events.length-1 ? <PairResults opening={data.t0_snapshot_hash} key={data.config.run_id} runId={data.config.run_id} actor={actor}/> : <p>Move the timeline to the end to compare final submissions.</p>}
      <div id="flow"/><Flow onInspect={(student,source)=>{select(student);setEvidence(source);document.getElementById('inspector')?.scrollIntoView()}} events={events} calls={decisions} changes={data.analysis?.belief_changes?.filter(c=>active.has(c.event))} invalid={events.filter(e=>['invalid_action','invalid_response','validation_failed'].includes(e.kind)).map(e=>e.parent)}/>
    </>}
  </main>;
}
createRoot(document.getElementById('root')!).render(<App/>);
