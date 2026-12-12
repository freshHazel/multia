import re
S='/tmp/claude-0/s/918753236982/scratchpad/'
src=open(S+'work/tbuild.py',encoding='utf-8').read()
NEW={}; exec(open(S+'tech/new_en.py',encoding='utf-8').read().split("def ALG(")[0].split("M=json.load")[0]+"\n",NEW)
newsrc=open(S+'tech/new_en.py',encoding='utf-8').read()
def block(name):
    i=newsrc.index(name+"='''")+len(name)+4; j=newsrc.index("'''",i); return newsrc[i:j]
def sl(text,a,b=None):
    i=text.index(a); j=text.index(b,i) if b else len(text); return text[i:j]
def ins_after(s,marker,add,count=1):
    assert s.count(marker)>=1,marker[:60]
    i=s.index(marker)+len(marker); return s[:i]+add+s[i:]
def ins_before(s,marker,add):
    assert marker in s,marker[:60]
    i=s.index(marker); return s[:i]+add+s[i:]
def rep(s,a,b):
    assert a in s,a[:70]; return s.replace(a,b,1)
CH1,CH2H,CH3,CH4S,CH4DS,CH5S,CH5ISO,CH5PERF,CH5TA,CH6T,CH6C=[block(n) for n in ('CH1','CH2_HEAD','CH3','CH4_NEW_START','CH4_DS','CH5_START','CH5_ISO','CH5_PERF','CH5_TECH_ANALYSIS','CH6_TECH','CH6_CONTRIB')]
def line(text,start):  # full source line beginning with start
    i=text.index(start); j=text.index('\n',i); return text[i:j+1]
# ---------- renumber chapter 5 (analysis subsections +1, then sections +1) on original text
head,ch5=src.split("# ================= CHAPTER 5",1)
src=src  # refs in other chapters too
def shift(t):
    t=re.sub(r"(?<=[ ('])5\.3\.(\d)\b",lambda m:"5.3.%d"%(int(m.group(1))+1),t)
    t=re.sub(r"(?<=[ ('])5\.([234])(?!\d)",lambda m:"5.%d"%(int(m.group(1))+1),t)
    return t
src=shift(src)
# ---------- front matter: abstract + abbreviations
src=rep(src,"Three paired comparisons are run on the same students:","The framework is built so that information exposure is controlled by a discrete-event scheduler, model outputs are schema-constrained and validated, belief updates must cite evidence, and every run can be replayed from its call log. Three paired comparisons are run on the same students:")
src=rep(src," 'Peer communication changed the process far more than the outcome:"," 'Technically, across seven full runs (3,875 model calls, 8.3 million tokens) every response was structurally valid, every appraised claim passed the evidence checks, every run replayed exactly, and a 30-agent run took about two hours on one RTX 3090. Peer communication changed the process far more than the outcome:")
src=rep(src,"('HPC','High-Performance Computing'),","('HPC','High-Performance Computing'),('FR / NFR','Functional / Non-Functional Requirement'),('MAS','Multi-Agent System'),")
src=rep(src,"('RQ','Research Question'),","('RQ','Research Question'),('TQ','Technical Research Question'),")
# ---------- Chapter 1
tech_bg="P('"+sl(CH1,"Multi-agent systems model","')\n")+"')\n"
tech_bg2="P('"+sl(CH1,"Using LLM agents for social simulation, however,"," This dissertation designs")+" This dissertation therefore treats the simulation itself as a technical artefact to be designed and evaluated, and not only as a tool.')\n"
src=ins_before(src,"P('Research on elective and major choice shows",tech_bg)
src=ins_before(src,"H2('1.1 Scope')",tech_bg2)
src=ins_before(src,"P('The study does not attempt to predict",
 "P('Technically, the scope is the **design and evaluation of the LLM-based multi-agent framework** that produces these observations: a discrete-event scheduler, an agent architecture with profile, memory, reflection, communication and decision components, a locally served open-weights LLM (Qwen3-14B-AWQ via vLLM) with guided JSON decoding, a response-validation layer, a replayable event database and a trace viewer.')\n")
tp=sl(CH1,"P('Existing approaches to simulating","P('The problem addressed is therefore")
tp=tp.replace("P('Existing approaches to simulating social decision processes leave five technical problems open:')","P('Building a simulation that can answer these questions raises five technical problems that existing approaches leave open:')")
src=ins_before(src,"H2('1.3 Research question and objectives')",tp)
src=rep(src,"It is divided into four sub-questions:')","It is divided into four application sub-questions (RQ1–RQ4) and three technical sub-questions (TQ1–TQ3) about the framework that makes them answerable:')")
tq="""B(['**TQ1 (architecture).** How can a multi-agent architecture combine event scheduling, individual memory, reflection and LLM inference so that information exposure is controlled and every decision is traceable to its evidence?',
   '**TQ2 (validity and grounding of LLM decisions).** How reliably do LLM agents produce valid, evidence-grounded actions and belief updates under schema-constrained decoding, response validation and an evidence gate?',
   '**TQ3 (reproducibility and performance).** Is the simulation reproducible and consistent across cohorts and conditions, and what does it cost in model calls, tokens, latency and run time?'])
"""
src=ins_before(src,"P('Five objectives follow:",tq)
src=rep(src,"P('Five objectives follow:","P('Six objectives follow:")
src=rep(src,"and **(O5)** translate the findings into guidance on course information and advising for teaching staff and for XJTLU.')","**(O5)** translate the findings into guidance on course information and advising for teaching staff and for XJTLU; and **(O6)** evaluate the framework technically against requirements with measurable criteria—validity, isolation, reproducibility and cost—using ablations and offline replay as baselines.')")
src=rep(src,"P('The dissertation makes four contributions:')","P('The dissertation makes five contributions:')")
src=ins_after(src,"while courses, network and model are held constant.',",
 "\n   '**A technical design and evaluation of the framework:** a scheduler-controlled architecture with structured memory, evidence-gated belief updating and schema-validated decisions, specified through data structures and algorithms, and evaluated with measurable criteria on seven full runs (3,875 model calls, 8.3 million tokens).',")
src=rep(src,"Chapter 4 describes the requirements, the design of the environment and its agents, the implementation and the management of the project. Chapter 5 sets out the evaluation approach and reports the results for both cohorts, with an analysis of individual decision traces.",
 "Chapter 4 describes the functional and non-functional requirements, the system architecture, the agents, the core data structures and algorithms, the implementation and the management of the project. Chapter 5 sets out the evaluation approach, reports a technical evaluation of the framework and the results for both cohorts, and analyses individual decision traces.")
# ---------- Chapter 2
src=rep(src,"and agent-based and LLM-based simulation of human behaviour. It then compares","and agent-based and LLM-based simulation of human behaviour, followed by the technical foundations of LLM agents—memory, reflection, structured generation and reproducibility. It then compares")
t216="H3('2.1.6 Technical foundations: agent memory, reflection and structured generation')\n"+ \
 "P('"+sl(CH2H,"A multi-agent system consists of autonomous agents","')\n")+"')\n"+ \
 "P('"+sl(CH2H,"Generative agents use an LLM as the reasoning core","')\n")+"')\n"+ \
 "P('"+sl(CH2H,"Constrained decoding restricts","')\n")+"')\n"
src=ins_before(src,"H2('2.2 Critical analysis and research gap')",t216)
gap=sl(newsrc,"P(f'Table {nt()} compares representative approaches","P('Three gaps emerge.")
gap=gap.replace("compares representative approaches against the five technical problems identified in Chapter 1.","compares the same approaches from the technical side, against the five technical problems identified in Section 1.2.")
src=ins_before(src,"P('Three gaps emerge. **First**, empirical studies",gap)
src=rep(src,"P('The present study addresses these gaps by combining","P('A **fourth**, technical gap follows from Table '+str(CNT['Table'])+': generative-agent architectures offer rich memory and reflection but keep memory and actions as free text, LLM social simulations rarely separate delivery from reading or control exposure tightly enough for paired experiments, and reproducibility and computational cost are seldom evaluated systematically. The present study addresses these gaps by combining")
# ---------- Chapter 3
src=rep(src,"P(f'Four factors are manipulated (Table {n}).')","P(f'Four factors are manipulated (Table {n}). In addition, the framework itself is evaluated technically (Section 3.2.6), with the independent and component runs serving as ablation baselines and offline replay as the reproducibility baseline.')")
just="H3('3.2.4 Why an LLM-based multi-agent approach')\n"+"P('"+sl(CH3,"Three alternatives were considered.","')\n")+"')\n"
just+="P('"+sl(CH3,"The model had to satisfy five constraints","')\n")+"')\n"
just+="H3('3.2.5 Design rationale for memory, belief updating, interaction and scheduling')\n"+sl(CH3,"P('**Memory.** Following","H3('3.2.4 Survey-grounded")
src=ins_before(src,"H3('3.2.4 Measures')",just)
src=rep(src,"H3('3.2.4 Measures')","H3('3.2.6 Measures and technical metrics')")
src=rep(src,"H3('3.2.5 Analysis')","H3('3.2.7 Analysis')")
tm="P(f'The framework is evaluated with the technical metrics in Table {nt()}, derived from the non-functional requirements of Section 4.1.')\n"+sl(newsrc,"T('Technical evaluation metrics'","TM=CNT['Table']")+"TM=CNT['Table']\n"
src=ins_before(src,"H3('3.2.7 Analysis')",tm)
# ---------- Chapter 4
req=sl(CH4S,"T('Functional and non-functional requirements","H2('4.2 Design')")
req=req.replace("'Functional and non-functional requirements with evaluation criteria'","'Requirements with evaluation criteria'")
old_req=sl(src,"T('Requirements',['ID','Requirement','Rationale']","P('Four design goals follow:")
src=src.replace(old_req,req)
src=rep(src,"P(f'The requirements in Table {n} derive from the research questions and from the principle that every claim in the analysis must be checkable against the raw record.')",
 "P(f'The requirements in Table {n} derive from the research questions, from the technical problems of Section 1.2 and from the principle that every claim in the analysis must be checkable against the raw record. Functional requirements (FR) specify what the framework must do; non-functional requirements (NFR) specify measurable qualities against which it is evaluated in Section 5.2.1.')")
src=src.replace("required by R2","required by FR2")
arch="P(f'Figure {nf()} expands the engine into its components. "+sl(CH4S,"The **scenario builder** generates","')\n")+"')\n"+line(CH4S,"FIGR('tech_architecture.png'")
src=ins_before(src,"H3('4.2.2 Courses, registration window and network')",arch)
ds=sl(CH4DS,"H3('4.2.3 Decision lifecycle and data structures')").replace("H3('4.2.3 Decision lifecycle and data structures')","H3('4.2.6 Decision lifecycle and data structures')").replace("H3('4.2.4 Algorithms')","H3('4.2.7 Algorithms')")
src=ins_before(src,"H2('4.3 Implementation')",ds+"exec(CH4_ALG)\n")
loc=sl(newsrc,"P(f'Table {nt()} summarises the implementation by module.')","'''\nCH5_START")
loc=loc.replace("summarises the implementation by module.","summarises the size of the implementation; the backend is covered by 80 unit tests.")
src=ins_before(src,"P('**Event engine.**",loc)
# ---------- Chapter 5
c51=sl(src,"P(f'Before the substantive results, the artefact itself","H2('5.3 Results')")
src=src.replace(c51,"")
src=rep(src,"['RQ4','Full process','A1 (no scheduled review); A2 (no appraisal recall)','Paired differences in final course and timing; appraisal and citation patterns']]",
 "['RQ4','Full process','A1 (no scheduled review); A2 (no appraisal recall)','Paired differences in final course and timing; appraisal and citation patterns'],\n ['TQ1–3','Full framework, all runs','Requirement criteria; ablations; offline replay','Validity, grounding, isolation, replay, tokens, latency, run time']]")
tech5="H2('5.2 Technical evaluation')\nP(f'Before the application results, the framework is evaluated against the requirements of Section 4.1 using the metrics of Table {TM}. The seven full runs comprise {sum(v[\"calls\"] for v in M.values()):,} model calls and {sum(v[\"tokens_total\"] for v in M.values())/1e6:.1f} million tokens.')\n"
tech5+=sl(CH5S,"H3('5.2.1 Requirement verification')").replace("validity part of RQ2","validity part of TQ2")
tech5+=CH5ISO+CH5PERF.replace("FIGR('tech_latency.png','Distribution of latency per model call in the natural runs.',12.5)\n","FIGR('tech_latency.png','Distribution of latency per model call in the natural runs.',12.5)\nP('The memory and reasoning mechanisms are evaluated through controlled ablations in Section 5.3.10, where removing scheduled review or recall serves as the baseline for the full framework.')\n")
src=ins_before(src,"H2('5.3 Results')",tech5)
src=rep(src,"H2('5.3 Results')","H2('5.3 Application results')")
src=rep(src,"H2('5.4 Analysis')\n","H2('5.4 Analysis')\n"+CH5TA.replace("H3('5.3.1 What","H3('5.4.1 What"))
src=rep(src,"H2('5.5 Limitations of the evaluation')\nP('","H2('5.5 Limitations of the evaluation')\nP('The technical evaluation covers one model, deterministic decoding and one seed per condition, so it establishes validity, isolation and reproducibility for this configuration but not robustness to sampling or model changes; costs were measured on one GPU type with two workers. ")
# ---------- Chapter 6
t61="P('"+sl(CH6T,"**Strengths of the architecture.**","')\n")+"')\n"+"P('"+sl(CH6T,"**Effectiveness of LLM-based decision-making.**","')\n")+"')\n"+"P('"+sl(CH6T,"**Memory management.**","')\n")+"')\n"+"P('"+sl(CH6T,"**Consistency, reproducibility and efficiency.**","')\n")+"')\n"
src=rep(src,"H2('6.1 Interpretation')\n","H2('6.1 Interpretation')\nP('The interpretation first considers the framework as a technical artefact and then what it revealed about course selection.')\n"+t61)
src=rep(src,"P('Methodologically, the dissertation shows how","P('"+sl(CH6C,"The computational contribution is","The application study shows")+"')\nP('Methodologically, the dissertation shows how")
# ---------- Chapter 7
src=rep(src,"and an event-driven multi-agent simulation recorded every step of their decisions.')","and an event-driven LLM-based multi-agent simulation, designed for controlled exposure, traceable decisions and exact replay, recorded every step of their decisions.')")
tq7=f"""B(['**TQ1 (architecture).** Separating scheduling, state, context construction, inference, validation and state update—with the LLM confined to language-dependent judgements—yielded scheduler-controlled exposure (no peer information in the independent runs) and decisions traceable to cited evidence; all functional requirements were met.',
   f'**TQ2 (validity and grounding).** Guided decoding produced structurally valid responses in all {{sum(v["calls"] for v in M.values()):,}} calls; semantic validation rejected few responses (at most 2.2 % per run), about half of which were recovered by retry, and every appraised claim passed the evidence checks with no invalid update.',
   f'**TQ3 (reproducibility and performance).** Every accepted run replayed exactly and validity metrics were stable across cohorts and conditions; a 30-agent natural run required {{m2["calls"]}}–{{m3["calls"]}} calls, 1.4–1.6 million tokens and about two hours on one RTX 3090.'])
"""
src=ins_before(src,"P('Across the comparisons, the study shows",tq7)
src=rep(src,"   '**Model and sampling comparison.**","   '**Memory retrieval and scaling.** Comparing structured recall with relevance-based retrieval from a memory stream, batching appraisals and routing routine decisions to a smaller model would allow larger cohorts and longer horizons.',\n   '**Model and sampling comparison.**")
# ---------- exec new blocks + references
src=rep(src,"# ================= CHAPTER 1","exec(open('"+S+"tech/new_en.py',encoding='utf-8').read())\n# ================= CHAPTER 1")
src=rep(src,"FH('REFERENCES CITED')","REF.update(NEWREF)\nFH('REFERENCES CITED')")
src=src.replace("thesis/PSP409_MSc_Thesis_Course_Choice_MAS.docx","thesis/PSP409_MSc_Thesis_Course_Choice_MAS_v3.docx")
open(S+'v3/tbuild3.py','w',encoding='utf-8').write(src); print('ok')
