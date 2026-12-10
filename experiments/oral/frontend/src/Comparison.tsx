import React,{useState} from 'react';
export type ComparisonState={actor:string,t:number,event:number,state:{seen:Record<string,unknown>,question:string,commitment:string,personal_leaning?:string,last_peer_assessment?:{reason?:string}},ranking:{course:string,name:string,total:number}[]};
export function Comparison({history}:{history:ComparisonState[]}){
 const [selected,choose]=useState(0);
 const before=history[Math.min(selected,history.length-1)],after=history.at(-1);
 if(!after||!before)return null;
 return <details><summary>Changes in judgement</summary><label>Compare current state with <select value={Math.min(selected,history.length-1)} onChange={e=>choose(Number(e.target.value))}>{history.map((s,i)=><option key={s.event} value={i}>Minute {s.t} · Event {s.event}</option>)}</select></label><table><thead><tr><th>Course</th><th>Before</th><th>Current</th></tr></thead><tbody>{after.ranking.map(r=><tr key={r.course}><td>{r.name}</td><td>{before.ranking.find(b=>b.course===r.course)?.total.toFixed(4)}</td><td>{r.total.toFixed(4)}</td></tr>)}</tbody></table><p>Private leaning · {before.state.personal_leaning||'Unrecorded or undecided'} → {after.state.personal_leaning||'Unrecorded or undecided'}</p>
 <p>Latest appraisal · {after.state.last_peer_assessment?.reason||'None recorded'}</p><p>New evidence · {Object.keys(after.state.seen).filter(k=>!(k in before.state.seen)).join(', ')||'None'}</p><p>Earlier question · {before.state.question||'None recorded'}</p></details>
}
