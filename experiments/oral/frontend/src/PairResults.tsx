import React, {useState} from 'react';

type Counts = Record<string, number>;
type Choice = {course:string;reason:string;event:number;minute:number};
type MatchedStudent = {student:string;name:string;opening:string;network:Choice|null;isolation:Choice|null};
type Pair = {protocol:string;unit:string;t0_snapshot_hash?:string; students?:MatchedStudent[];course_names?:Record<string,string>; network:Counts; isolation:Counts; network_run?:string; isolation_run?:string};
const metrics = [
  ['messages','Messages sent'],['read_receipts','Message reads'],
  ['unique_readers','Students who read a message'],['belief_changed_students','Students with a belief change'],
  ['decided','Submitted choices'],['participants','Students exchanging course information']
];

export function PairResults({runId,opening,actor}:{runId:string;opening?:string;actor?:string}) {
  function parse(raw:string) {
    const data=JSON.parse(raw) as Pair;
    if (!opening || data.t0_snapshot_hash!==opening || data.protocol!=='fmp-peer-choice-3'
        || data.unit!=='one matched pair of simulated networks' || ![data.network_run,data.isolation_run].includes(runId)
        || metrics.some(([key])=>typeof data.network?.[key]!=='number'||typeof data.isolation?.[key]!=='number')) {
      throw Error('Choose the paired comparison exported for this run.');
    }
    return data;
  }
  const [pair,setPair]=useState<Pair|undefined>(()=>{
    const raw=document.getElementById('saved-pair')?.textContent;
    if(raw)try{return parse(raw)}catch{return undefined}
  });
  const [error,setError]=useState('');
  const student=pair?.students?.find(s=>s.student===actor);
  async function load(file?:File) {
    if(!file)return;
    try {
      const data=parse(await file.text());
      setPair(data);
      setError('');
    } catch (e) {setPair(undefined);setError(String(e));}
  }
  return <details open={Boolean(pair)}><summary>Paired network results</summary>
    <label>Open comparison <input type="file" accept=".json" onChange={e=>load(e.target.files?.[0])}/></label>
    {error&&<p role="alert">{error}</p>}
    {pair&&<table><caption>{pair.network_run} and {pair.isolation_run}</caption>
      <thead><tr><th>Measure</th><th>Peer contact allowed</th><th>Independent choice</th><th>Difference</th></tr></thead>
      <tbody>{metrics.map(([key,label])=><tr key={key}><th>{label}</th><td>{pair.network[key]}</td>
        <td>{pair.isolation[key]}</td><td>{pair.network[key]-pair.isolation[key]}</td></tr>)}</tbody></table>}
    {student&&<><h3>{student.name} · matched submissions</h3>
      <p>Shared opening preference · {pair?.course_names?.[student.opening]||student.opening||'Undecided'}</p>
      <div className="choice-comparison">{(['network','isolation'] as const).map(stage=>{
        const c=student[stage];
        return <div key={stage}><h4>{stage==='network'?'Peer contact allowed':'Independent choice'}</h4>
          {c?<><strong>{pair?.course_names?.[c.course]||c.course}</strong><p>{c.reason}</p>
            <small>Day {Math.floor(c.minute/1440)} · {String(Math.floor(c.minute%1440/60)).padStart(2,'0')}:{String(c.minute%60).padStart(2,'0')} · Event #{c.event}</small></>:<p>No submission recorded</p>}</div>
      })}</div></>}
  </details>;
}
