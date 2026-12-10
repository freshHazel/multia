import React from 'react';
import {expect,it} from 'vitest';
import {renderToStaticMarkup} from 'react-dom/server';
import {EvidenceInspector} from './EvidenceInspector';

it('tracks a read and doubted claim while the private leaning stays the same',()=>{
 const record={text:'Last year the workload was heavy.',sender:'S02',read:700,root:'r1',year:'previous',source_type:'firsthand'};
 const history=[{event:2,actor:'S01',t:700,state:{seen:{'1':record},personal_leaning:'C02'}},
                {event:3,actor:'S01',t:700,state:{seen:{'1':record},personal_leaning:'C02'}}];
 const html=renderToStaticMarkup(<EvidenceInspector actor="S01" history={history}
 events={[{id:3,actor:'S01',kind:'appraise',parent:2,t:700,payload:{source:'1'}}]}
 calls={[{event:3,response:{claims:[{assessment:'doubt',quote:record.text,dimension:'unchanged',applicability:'Different year.'}]}}]}/>);
 expect(html).toContain('Different year.');expect(html).toContain('C02 → C02');
 expect(renderToStaticMarkup(<EvidenceInspector actor="S01" history={[]} events={[]} calls={[]}/>)).toContain('No evidence read');
});

it('labels a rejected appraisal without displaying the rejected claim as a judgement',()=>{
 const html=renderToStaticMarkup(<EvidenceInspector actor="S01"
   history={[{event:2,actor:'S01',t:700,state:{seen:{'1':{text:'Recorded message',read:699}}}}]}
   events={[{id:2,actor:'S01',kind:'appraise',parent:1,t:700,payload:{source:'1'}},
            {id:3,actor:'S01',kind:'validation_failed',parent:2,t:700,payload:{}}]}
   calls={[{event:2,response:{claims:[{assessment:'accept',quote:'Unseen words',dimension:'workload',applicability:'Unsupported'}]}}]}/>);
 expect(html).toContain('Appraisal failed validation');
 expect(html).not.toContain('Unseen words');
});

it('shows source sentences for accepted v2 claims and the reason for a rejected sibling',()=>{
 const data={attempt:1,claims:[
   {index:1,adopted:true,quotes:['Actual read sentence.'],stance:'uncertain',action:'small_update',confidence:.5,evidence_ids:['1:1']},
   {index:2,adopted:false,error_code:'EVIDENCE_ID'}]};
 const html=renderToStaticMarkup(<EvidenceInspector actor="S01"
   history={[{event:2,actor:'S01',t:700,state:{seen:{'1':{text:'Actual read sentence.',read:699}}}}]}
   events={[{id:2,actor:'S01',kind:'appraise',parent:1,t:700,payload:{source:'1'}}]}
   calls={[{event:2,usage:{appraisal_v2:data},response:{reason:'Uncertain.'}}]}/>);
 expect(html).toContain('small_update');expect(html).toContain('EVIDENCE_ID');
 expect(html).toContain('Actual read sentence.');
});
