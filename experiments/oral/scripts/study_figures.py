"""Draw domain-labelled figures from exported formal tables using ReportLab graphics."""
import csv
import json
from collections import Counter
from pathlib import Path
from reportlab.graphics import renderSVG
from reportlab.graphics.shapes import Drawing, Rect, String
from reportlab.graphics.charts.barcharts import HorizontalBarChart
from reportlab.lib import colors

def draw(path,title,unit,labels,values,footnote):
    h=max(220,110+len(labels)*35)
    scene=Drawing(860,h)
    scene.add(String(18,h-30,title,fontName='Helvetica-Bold',fontSize=20,fillColor=colors.HexColor('#203d38')))
    scene.add(String(18,h-52,unit,fontSize=11))
    chart=HorizontalBarChart()
    chart.x=205;chart.y=38;chart.height=h-112;chart.width=585
    chart.data=[list(reversed(values))]
    chart.categoryAxis.categoryNames=list(reversed(labels))
    chart.categoryAxis.labels.fontSize=10
    chart.valueAxis.valueMin=0;chart.valueAxis.valueMax=max(1,max(values,default=0))*1.18
    chart.bars[0].fillColor=colors.HexColor('#357368')
    chart.bars[0].strokeColor=None;chart.barLabels.nudge=6
    chart.barLabelFormat='%g'
    scene.add(chart);scene.add(String(18,10,footnote,fontSize=9))
    renderSVG.drawToFile(scene,str(path))

def main():
    root=Path('research');out=root/'figures';out.mkdir(exist_ok=True)
    with (root/'manifests/formal_runs.csv').open(encoding='utf-8-sig') as f:runs=list(csv.DictReader(f))
    rid=runs[0]['run_id']
    def rows(name):
        with (root/'tables'/(name+'.csv')).open(encoding='utf-8-sig') as f:return [r for r in csv.DictReader(f) if r['run_id']==rid]
    foot=rid+' | one network case | counts from event-linked tables'
    def plot(file,title,unit,counts):draw(out/(file+'.svg'),title,unit,list(counts),list(counts.values()),foot)
    profile=rows('agent_profile_summary')
    plot('profiles','Prior knowledge of contacts','Students, n = '+str(len(profile)),Counter(r['lead_stratum'].replace('_',' ') for r in profile))
    actions=rows('action_opportunities')
    plot('opportunities','Recorded opportunities and actions','Scheduler records, n = '+str(len(actions)),Counter(r['outcome'] for r in actions))
    flow=rows('evidence_flow')
    plot('flow','From audience to appraisal','Message-recipient pairs (including environment)',{
        'Intended audience':len(flow),'Delivered':sum(bool(r['delivered']) for r in flow),'Read':sum(bool(r['read']) for r in flow),'Appraised':sum(bool(r['appraisal_event']) for r in flow)})
    change=rows('decision_transitions')
    plot('evolution','Changes in private judgement','Snapshots with a decision or question transition',{
        'Recorded transitions':len(change),'New private leaning':sum(r['previous']!=r['preference'] for r in change),'Same private leaning':sum(r['previous']==r['preference'] for r in change)})
    beliefs=rows('belief_transitions')
    plot('beliefs','Beliefs and private leanings','Belief-changing transitions with paired snapshots',{
        'Belief update':len(beliefs),'Leaning maintained':sum(json.loads(r['judgement'])['before']==json.loads(r['judgement'])['after'] for r in beliefs)})
    pair=json.loads((root/'paired.json').read_text())
    plot('pair','Matched natural and isolation conditions','Counts for each 30-student condition',{
        'Natural: messages':pair['network']['messages'],'Isolation: messages':pair['isolation']['messages'],
        'Natural: readers':pair['network']['unique_readers'],'Isolation: readers':pair['isolation']['unique_readers'],
        'Natural: submissions':pair['network']['decided'],'Isolation: submissions':pair['isolation']['decided']})
    stages=[('Opening preference','#848d96'),('Peer contact allowed','#28705b'),('Independent choice','#aa652d')]
    distributions=[Counter(s['opening'] for s in pair['students'])]
    distributions.extend(Counter(s[stage]['course'] for s in pair['students'] if s[stage]) for stage in ('network','isolation'))
    scene=Drawing(820,405)
    scene.add(String(18,372,'Course preferences and final submissions',fontName='Helvetica-Bold',fontSize=20))
    scene.add(String(18,350,'Students per course. Each series contains the same 30 students.',fontSize=11))
    for i,(label,shade) in enumerate(stages):
        x=18+230*i
        scene.add(Rect(x,318,13,10,fillColor=colors.HexColor(shade),strokeColor=None))
        scene.add(String(x+19,318,label,fontSize=10))
    for i,(cid,name) in enumerate(sorted(pair['course_names'].items())):
        y=283-i*66
        scene.add(String(18,y-12,name,fontSize=12,fontName='Helvetica-Bold'))
        for j,(_,shade) in enumerate(stages):
            number=distributions[j][cid]
            scene.add(Rect(185,y-j*15,number*17,9,strokeColor=None,fillColor=colors.HexColor(shade)))
            scene.add(String(191+number*17,y-j*15,str(number),fontSize=9))
    scene.add(String(18,19,'One shared opening; one paired network. See formal_runs.csv for run IDs and event-linked tables.',fontSize=9))
    renderSVG.drawToFile(scene,str(out/'course-choices.svg'))
    model=rows('model_quality')
    plot('quality','Model calls and validation','Calls with recorded inputs and outputs',{
        'All calls':len(model),'Validation failures':sum(bool(r['failure']) for r in model),'Retry calls':sum(r['retry']=='True' for r in model)})
    plot('cost','Model computation by task','Cumulative inference seconds (parallel calls overlap)',{
        task:round(sum(float(r['seconds']) for r in model if r['task']==task),1) for task in sorted(set(r['task'] for r in model))})

if __name__=='__main__':main()
