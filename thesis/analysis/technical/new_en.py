# ---- new English content blocks for the restructured thesis (executed inside the template builder) ----
import json
M=json.load(open('/tmp/claude-0/s/918753236982/scratchpad/tech/metrics.json'))
m2,m3=M['Y2 natural'],M['Y3 natural']
def hms(s):
    h,mn,sec=[int(x) for x in s.split(':')]; return h*3600+mn*60+sec
w2,w3=hms(m2['wall']),hms(m3['wall'])
CH1='''
H1('Introduction')
P('Multi-agent systems model a population as a set of autonomous agents that perceive their environment, hold private state and act on it, so that collective patterns emerge from individual behaviour {{wooldridge,macal}}. Agent-based modelling has long used this idea to study social processes, but classical agents follow hand-written rules and represent information as numbers {{epstein,bonabeau}}. Large language models (LLMs) have changed what an agent can be: generative agents built on LLMs can read and write natural language, store and retrieve memories, reflect on experience and plan {{park2023,sumers,wang}}. This opens the possibility of simulating decisions in which the content of information—what a peer actually said—matters as much as its existence.')
P('Using LLM agents for social simulation, however, raises computational problems that are not solved by the language model itself. Agents must interact without leaking information to one another; each must maintain an individual memory that grows over time but fits a bounded context window; the researcher must control exactly which information each agent is exposed to and when; every decision must be traceable to the evidence behind it; and the simulation must be reproducible and affordable {{dillion,santurkar,zhangmem}}. This dissertation designs, implements and evaluates an LLM-based multi-agent framework that addresses these problems, and applies it to a decision process in which they are acute: undergraduates choosing an elective course while exchanging information with peers and senior students.')
H2('1.1 Scope')
P('The work concerns the **design and evaluation of an LLM-based multi-agent simulation framework** for decision processes that unfold over time through private deliberation and natural-language communication. The framework comprises a discrete-event scheduler, an agent architecture with profile, memory, reflection, communication and decision components, a locally served open-weights LLM (Qwen3-14B-AWQ via vLLM) {{qwen,kwon}}, a response-validation layer, a replayable event database and a trace viewer.')
P('The framework is applied to elective course selection. Two synthetic cohorts of 30 students—Year 2 and Year 3—are generated from 74 questionnaire responses, most from students at Xi’an Jiaotong-Liverpool University (XJTLU), and choose among four synthetic electives under controlled information conditions. The application demonstrates what the framework can reveal; it is not an attempt to predict a real cohort’s enrolment.')
H2('1.2 Problem statement')
P('Existing approaches to simulating social decision processes leave five technical problems open:')
B(['**Modelling agent interaction in natural language.** Rule-based agent models exchange numeric signals; LLM agent simulations exchange text but rarely separate sending, delivery, reading and interpretation, so it is unclear whether an agent actually processed a message {{park2023,gao}}.',
   '**Maintaining individual memory.** Each agent needs a private, growing memory that can be recalled selectively within an 8,192-token context; naive approaches either truncate history or leak information across agents {{zhangmem}}.',
   '**Controlling information exposure.** Experimental comparisons require that two conditions differ only in what agents can see; this requires the scheduler, not the model, to govern access.',
   '**Tracing decision-making.** Free-text model outputs make it difficult to link a decision to the evidence behind it, which limits explainability and auditing {{santurkar}}.',
   '**Ensuring reproducibility and efficiency.** LLM outputs vary with sampling, model version and prompt; long multi-agent runs are expensive; and without stored inputs and outputs, results cannot be verified {{grimm}}.'])
P('The problem addressed is therefore: **how to build an LLM-based multi-agent simulation in which agents interact through natural language under controlled exposure, keep individual memories, make traceable and valid decisions, and can be reproduced at feasible computational cost—and what such a framework reveals about a real decision process.**')
H2('1.3 Research question and objectives')
P('The overarching research question is: **How can an LLM-based multi-agent architecture be designed so that agents’ memory, reasoning and interaction are controllable, traceable and reproducible, and how effective is it for studying students’ course-selection decisions?** It is divided into five sub-questions—four technical and one application-oriented:')
B(['**RQ1 (architecture).** How can a multi-agent architecture combine event scheduling, individual memory, reflection and LLM inference so that information exposure is controlled and every decision is traceable to its evidence?',
   '**RQ2 (validity and explainability of LLM decisions).** How reliably do LLM agents produce valid, evidence-grounded actions and belief updates under schema-constrained decoding, response validation and an evidence gate?',
   '**RQ3 (memory and reasoning mechanisms).** What do recall of earlier assessments, scheduled reflection and peer communication contribute to agents’ decisions, as measured by controlled ablations?',
   '**RQ4 (reproducibility, robustness and performance).** Is the simulation reproducible and consistent across cohorts and conditions, and what are its computational costs in model calls, tokens, latency and run time?',
   '**RQ5 (application).** What does the framework reveal about how peer communication, senior-student advice and year of study shape students’ course-selection processes?'])
P('Six objectives follow: **(O1)** specify functional and non-functional requirements with measurable criteria; **(O2)** design and implement the architecture, its data structures and algorithms; **(O3)** generate survey-grounded cohorts; **(O4)** evaluate the framework technically against the requirements, with ablations as comparative baselines; **(O5)** run paired application experiments; and **(O6)** critically discuss the framework against the literature on generative agents and agent-based simulation.')
H2('1.4 Approach')
P('The work follows a design-and-evaluate approach (Figure 1). Requirements derived from the five technical problems drive the design of the architecture. The framework is implemented in Python with a SQLite event store and a vLLM inference service on university GPUs. Evaluation has two parts: a **technical evaluation** that measures requirement satisfaction, decision validity, information isolation, reproducibility, robustness and computational cost, using deterministic replay and ablations (no scheduled review, no recall, no peer communication) as baselines; and an **application study** that uses paired conditions to analyse course-selection processes.')
FIGR('flow_framework.png','Research framework: from requirements and survey-grounded cohorts to the multi-agent simulation, technical evaluation and application study.')
H2('1.5 Contribution and outcomes')
B(['**An LLM-based multi-agent simulation architecture** that separates the scheduler, agent state, context construction, LLM inference, response validation and state update, so that exposure is controlled by the system rather than the model.',
   '**Agent memory and reasoning mechanisms**—selective read memory, evidence-gated belief updating, recall at decision time and scheduled reflection—with algorithms and data structures specified for reproduction.',
   '**A technical evaluation methodology and evidence**: measurable criteria for validity, isolation, reproducibility and cost, applied to seven full runs comprising 3,875 model calls and 8.3 million tokens.',
   '**An application study** showing what the framework reveals about course selection: peers changed the process more than the outcome, personalised advice changed choices where excerpts did not, and Year 3 students deliberated longer.'])
H2('1.6 Outline of the thesis')
P('Chapter 2 reviews multi-agent systems, agent-based modelling, LLM-based generative agents and their memory and reflection mechanisms, structured generation and reproducibility, and the application domain. Chapter 3 justifies the LLM-based multi-agent approach, the model choice and the design of memory, belief updating, interaction and scheduling. Chapter 4 presents the system architecture, data structures and algorithms. Chapter 5 reports the technical evaluation and the application results. Chapter 6 critically discusses the computational contributions and the findings. Chapter 7 answers the research questions.')
'''
CH2_HEAD='''
H1('Literature Review')
P('This chapter reviews the computational foundations of the work—multi-agent systems and agent-based modelling, LLM-based generative agents and their memory and reflection mechanisms, LLM-based social simulation and its validity, and structured generation and reproducibility—before turning to the application domain of course choice.')
H2('2.1 Related work')
H3('2.1.1 Multi-agent systems and agent-based modelling')
P('A multi-agent system consists of autonomous agents that perceive, decide and act in a shared environment, interacting through communication or the environment {{wooldridge}}. Agent-based modelling applies this paradigm to social and economic systems: individuals follow explicit rules, and the analyst studies the aggregate patterns that emerge {{epstein,bonabeau,macal}}. Its strengths are control, transparency and the ability to run counterfactual experiments; its main limitation for decisions that depend on interpreting information is that behaviour and information must be reduced to hand-written rules and numeric signals. The ODD protocol was proposed to make such models describable and reproducible {{grimm}}, an aim this work adopts for an LLM-based model.')
H3('2.1.2 LLM-based generative agents: memory, reflection and planning')
P('Generative agents use an LLM as the reasoning core of each agent. Park et al. store each agent’s experiences in a natural-language memory stream, retrieve memories by recency, importance and relevance, and periodically synthesise them into higher-level reflections that guide planning {{park2023}}. Reflexion shows that verbal self-reflection stored in memory improves later decisions {{shinn}}. Surveys and the CoALA framework organise these designs into working, episodic and semantic memory, retrieval, reasoning and action modules {{sumers,wang,zhangmem}}. These architectures demonstrate believable behaviour but typically rely on unstructured text memories and free-text actions, which complicates verification of what an agent knew when it acted.')
H3('2.1.3 LLM-based social simulation and its validity')
P('LLMs conditioned on demographic backstories reproduce response distributions of human sub-populations {{argyle}}, replicate classic experiments {{aher,horton}} and support simulations of populated systems and social networks {{park2022,gao,chuang}}. At the same time, LLM outputs may reflect particular viewpoints, vary with prompts and model versions, and should complement rather than replace human data {{dillion,santurkar}}. These concerns make controllability, traceability and reproducibility central design requirements rather than optional features.')
H3('2.1.4 Structured generation, local inference and reproducibility')
P('Constrained decoding restricts an LLM’s output to a formal grammar or JSON schema, guaranteeing syntactic validity of structured responses {{willard}}. Efficient serving systems such as vLLM make it practical to run open-weights models locally with high throughput {{kwon}}, and weight quantisation such as AWQ reduces memory so that 14-billion-parameter models fit on a single consumer GPU {{awq}}. Combining pinned open weights, deterministic decoding and stored prompts and responses enables exact replay of a simulation—an important property given the reproducibility concerns above.')
H3('2.1.5 Application domain: course choice, peer influence and advice')
'''
CH2_GAP='''
H2('2.2 Critical analysis and research gap')
P(f'Table {nt()} compares representative approaches against the five technical problems identified in Chapter 1.')
T('Comparison of simulation approaches against the technical requirements',['Approach','Natural-language interaction','Individual memory','Controlled exposure','Traceable decisions','Reproducible'],[
 ['Rule-based agent-based models {{epstein,macal}}','No','Numeric state','Yes','Yes (rules)','Yes'],
 ['Generative agents {{park2023}}','Yes','Memory stream','Partial','Partial (free text)','Limited'],
 ['LLM social-network simulation {{gao,chuang}}','Yes','Limited','Partial','Limited','Limited'],
 ['LLM survey/experiment replication {{argyle,aher}}','Single prompts','None','Yes','Partial','Depends on model'],
 ['This framework','Yes, with delivery/read separation','Structured read, belief and working memory','Scheduler-controlled','Evidence-cited, schema-validated','Exact replay']],widths=[4.2,2.6,2.6,2.2,2.6,2])
P('Three gaps emerge. **First**, generative-agent architectures offer rich memory and reflection but represent memory and actions as free text, so it is difficult to verify which information an agent used. **Second**, LLM social simulations rarely separate message delivery from reading and interpretation or control exposure tightly enough for paired experiments. **Third**, reproducibility and computational cost are seldom evaluated systematically. In the application domain, studies of course choice and peer effects cannot observe how a particular piece of information enters a decision {{manski}}. This work addresses these gaps with a structured, scheduler-controlled and replayable LLM multi-agent framework, evaluated technically and applied to course selection—leading directly to the research questions of Section 1.3.')
'''
CH3='''
H1('Research Methodology')
H2('3.1 Research design')
P('The study follows a design-science approach: an artefact—the simulation framework—is designed to meet explicit requirements and evaluated against them, and then used to generate knowledge in an application domain. Evaluation combines **technical experiments** (requirement verification, validity metrics, ablations, replay, performance measurement) with **paired application experiments** in which the same synthetic students are run under different conditions, holding profile, network, materials, schedule and seed constant {{manski}}.')
P(f'Table {nt()} lists the runs. Each technical question is answered with measurable criteria; the ablations serve as comparative baselines for the memory and reasoning mechanisms.')
T('Runs and their role in the evaluation',['Run (per cohort)','Manipulation','Role','RQ'],[
 ['Natural (full framework)','All mechanisms enabled','Reference run; validity, performance','RQ1, RQ2, RQ4, RQ5'],
 ['Independent','Peer communication disabled after the opening','Communication ablation; isolation test','RQ3, RQ5'],
 ['A1','Scheduled review replaced by an ordinary opportunity','Reflection ablation','RQ3'],
 ['A2 (Year 3)','Recall of earlier assessments disabled','Memory-recall ablation','RQ3'],
 ['Senior replies','No reply / excerpts / excerpts + advice for 12 recipients','Application experiment','RQ5'],
 ['Offline replay','Re-execution from stored responses','Reproducibility baseline','RQ4']],widths=[3.4,5.2,4.4,2.6])
H2('3.2 Methods and justification')
H3('3.2.1 Why an LLM-based multi-agent approach')
P('Three alternatives were considered. A **survey or field study** observes real students but cannot place the same student in different information conditions or record what they read. A **conventional agent-based model** offers control and speed {{macal}}, but requires information to be encoded as numeric signals and its interpretation to be specified as rules; the research question, however, concerns how students interpret natural-language claims about workload, assessment and teaching, whose meaning depends on the reader’s goals. An **LLM-based multi-agent system** lets each agent read and appraise natural-language messages in the light of its own profile while the surrounding system keeps the experimental control of an agent-based model {{park2023,sumers}}. The design therefore uses the LLM only for the judgements that require language understanding—what to do next, how to appraise a claim, which course to submit—and assigns time, access, eligibility and memory to deterministic code.')
H3('3.2.2 Choice of Qwen3-14B-AWQ and vLLM')
P('The model had to satisfy five constraints: open weights with a pinnable revision, for reproducibility; a licence permitting research use; strong instruction following and structured-output support; capacity to run locally on the available NVIDIA RTX 3090 (24 GiB) GPUs; and acceptable throughput for runs with hundreds of calls. Commercial API models were excluded because their versions change without notice, outputs cannot be replayed bit-for-bit and prompts would leave university infrastructure. Larger open models (tens of billions of parameters) exceed a single 24 GiB GPU without heavy compression, while much smaller models follow complex schemas less reliably. Qwen3-14B {{qwen}}, quantised with AWQ {{awq}}, fits on one RTX 3090, is released under Apache 2.0, and is supported by vLLM {{kwon}}, which provides guided JSON decoding {{willard}} and efficient batching. The model’s optional “thinking” mode was disabled to keep responses short and deterministic, and temperature was set to 0 with a fixed seed.')
H3('3.2.3 Design rationale for memory, belief updating, interaction and scheduling')
P('**Memory.** Following the distinction between working, episodic and semantic memory in language-agent architectures {{sumers,zhangmem}}, each agent keeps a profile (stable traits), a read memory (episodic: only items actually opened), an assessment memory (semantic: course-by-dimension judgements with the quote that justified them) and a working memory (current comparison, open questions, latest review). Unlike a free-text memory stream {{park2023}}, these structures can be queried and audited, and they keep the visible context within 8,192 tokens.')
P('**Belief updating.** Agents appraise each read item claim by claim, citing sentence identifiers; an evidence gate admits an update only if the cited sentence’s type, course and dimension match the update. This operationalises source-sensitive belief revision {{petty}} while preventing unsupported updates—the main risk of LLM-generated reasoning {{santurkar}}.')
P('**Reflection.** Two mechanisms implement reflection: recall of the agent’s own assessments at every decision, and scheduled private reviews in which the agent re-reads its opening, previous review and read material, in the spirit of reflective generative agents {{park2023,shinn}}. Both can be ablated independently.')
P('**Interaction and scheduling.** A discrete-event scheduler with a minute-level priority queue governs when each agent acts, models delivery separately from reading, and enforces the registration window—standard practice in agent-based simulation {{macal}}. Equal-time events for different agents are batched for concurrent inference, but an agent never has two events in flight, preserving causal order.')
H3('3.2.4 Survey-grounded cohorts')
P(f'An online questionnaire (74 complete responses, mostly XJTLU students) supplied the population-level distributions used to parameterise the cohorts: discussion-network size (Q9), sharing behaviour (Q10), trust in sources (Q8), factors in elective choice (Q5) and trade-off attitudes (Q6). Table {nt()} summarises the findings used; Appendix B gives the full survey figures.')
'''
CH3_B='''
T('Questionnaire findings used to parameterise the cohorts (n = 74 unless stated)',['Item','Finding','Use in the framework'],[
 ['Q5 Factors','Difficulty 48, career relevance 46, interest 44, expected grades 40','Decision weights; course attributes'],
 ['Q6 GPA trade-off','52 agree (Year 2: 9/15; Year 3: 15/21)','GPA-first share per cohort (18 / 21 of 30)'],
 ['Q7–Q8 Sources and trust','Official descriptions 50, past students 47; past students trusted by 60','Handbook, relayed experiences, senior replies'],
 ['Q9 People consulted','0: 5; 1–2: 27; 3–5: 35; 6–10: 5; >10: 2','Contact-list sizes (largest-remainder allocation)'],
 ['Q10 Sharing','48 share mainly with close friends','Sharing style'],
 ['Q11 Reconsideration source','39 named a senior’s first-hand example','Relayed experiences; senior-reply stage']],widths=[3.4,7.3,4.8])
P('The GPA trade-off item (Q6) fixed the main difference between cohorts: agreement that a more secure grade should be prioritised when GPA matters rose from 9 of 15 Year 2 to 15 of 21 Year 3 respondents, giving 18 and 21 GPA-first students per 30 (Figure '+str(nf())+'). The reconsideration item (Q11) motivated relayed experiences and the senior-reply stage: 39 of 74 respondents named a senior student’s first-hand example as the source most likely to make them reconsider.')
FIGR('survey_q6.png','Q6 GPA trade-off: response distribution (left) and agreement by year and goal (right).',14)
'''
CH3_C='''
H3('3.2.5 Evaluation methodology')
P(f'The technical evaluation uses measurable criteria derived from the non-functional requirements (Section 4.1). Table {nt()} defines the technical metrics; the behavioural measures used in the application study are defined in Table {nt()+1}.')
T('Technical evaluation metrics',['Metric','Definition','Source'],[
 ['Schema validity','Share of model responses that parse and satisfy the action schema','calls table, validator events'],
 ['Recovery rate','Share of rejected responses recovered by the single retry','validation_failed and retry events'],
 ['Claim pass rate','Share of appraised claims passing evidence-ID and evidence-gate checks','appraisal analysis'],
 ['Invalid updates','Belief updates violating type, course or dimension rules','quality report'],
 ['Isolation','Peer messages and peer-sourced memory items in runs where communication is disabled','queue, snapshots'],
 ['Replay fidelity','Whether offline re-execution from stored responses reproduces events and states','replay verifier'],
 ['Cost','Events, model calls, tokens, latency (p50/p95) and wall-clock time','calls table, Slurm records'],
 ['Mechanism effect','Paired differences in final course and timing between full model and ablation','paired runs']],widths=[3.2,8.2,4.2])
TM=CNT['Table']
'''
CH4_NEW_START='''
H1('Design and Implementation')
H2('4.1 Requirements and design goals')
P(f'Requirements were derived from the five technical problems of Section 1.2. Functional requirements (FR) specify what the framework must do; non-functional requirements (NFR) specify measurable qualities against which it is evaluated in Section 5.2.1 (Table {nt()}).')
T('Functional and non-functional requirements with evaluation criteria',['ID','Requirement','Measurable criterion'],[
 ['FR1','Each agent sees only its own profile, memory, inbox previews and opened materials','No cross-agent fields in visible context; peer items absent when communication is disabled'],
 ['FR2','Sending, delivery, reading, appraisal, review and submission are separate timestamped events','Every read has a matching delivery; every appraisal a matching read'],
 ['FR3','Paired conditions start from an identical snapshot','Snapshot hashes equal before any paired run'],
 ['FR4','The scheduler enforces the window, eligibility and action budget','All submissions eligible and within Day 2–Day 5'],
 ['FR5','Decisions cite the read sources they rely on','Cited ids ⊆ read memory'],
 ['NFR1 Validity','Model responses are structurally valid','≥ 99 % of responses valid after one retry'],
 ['NFR2 Grounding','Belief updates are supported by cited evidence','Claim pass rate ≥ 95 %; 0 invalid updates'],
 ['NFR3 Reproducibility','Runs can be re-executed exactly','Offline replay reproduces all events and states'],
 ['NFR4 Efficiency','A 30-agent run completes within a single GPU job','≤ 3 h wall-clock on one RTX 3090'],
 ['NFR5 Robustness','Every agent completes the decision','30 / 30 submissions in every run']],widths=[2.2,7,6.4])
H2('4.2 Design')
H3('4.2.1 System architecture')
P(f'Figure {nf()} shows the system architecture. The **scenario builder** generates profiles, the contact network, courses and private materials from survey aggregates and the seed. The **event scheduler** holds a priority queue ordered by simulated minute and event identifier and dispatches events in batches to a worker pool. For each decision event the **context builder** assembles the agent’s visible information from the **agent state store** and attaches a JSON schema of the legal actions; the request is sent over HTTP to the **LLM inference service** (vLLM serving Qwen3-14B-AWQ with guided JSON decoding). The **response validator** checks the schema, evidence identifiers and evidence gate and either passes the response to the **state updater** or re-queues the event once with the error. The state updater applies appraisals, belief updates and submissions, emits follow-up events through the **message bus** and writes everything to the **SQLite study database**. A **replay and verification** module re-executes runs from stored responses and checks pairing hashes; the **trace viewer** reads the database for analysis.')
FIGR('tech_architecture.png','System architecture of the LLM-based multi-agent simulation framework.',16)
'''
CH4_DS='''
H3('4.2.3 Decision lifecycle and data structures')
P(f'Figure {nf()} traces one decision through the system. The scheduler pops the earliest event, the context builder assembles the agent’s visible information, the LLM returns a schema-constrained response, the validator checks it, the call is logged, and either the state is updated and follow-up events are scheduled or the event is re-queued with the error.')
FIGR('tech_sequence.png','Sequence diagram of one agent decision.',16)
P(f'Three data structures carry the simulation (Table {nt()}). The **event queue** is a database table indexed on (done, t, id), so that the earliest pending event is retrieved in logarithmic time and ties are broken deterministically by insertion order. The **agent state** is a JSON document per agent, versioned by a snapshot after every event. The **call log** stores, for every model call, the hash of the full request, the identifiers of the items visible to the agent, the response, token usage and latency, which together make replay and audit possible.')
T('Core data structures',['Structure','Fields','Purpose'],[
 ['Event (queue)','id, t (minute), kind, actor, payload, parent, done','Discrete-event scheduling; causal links via parent'],
 ['Agent state (snapshot)','profile, beliefs[course][dimension], seen{id: text, source, sender, course, time}, previews, open_questions, current_comparison, private_review, choice','Individual memory; versioned per event'],
 ['Call log (calls)','event, context_hash, visible ids, response, usage (tokens, finish reason, request), seconds','Replay, audit, cost measurement'],
 ['Belief entry','value, source id, quote, tentative flag, update time','Traceable belief updating']],widths=[3.2,8.4,4])
H3('4.2.4 Algorithms')
P('The core behaviour of the framework is captured by five algorithms, given in condensed pseudocode below.')
'''
def ALG(title,lines):
    return "P('**"+title+"**')\n"+"\n".join("d.add_paragraph("+repr(l)+",style='Code')" for l in lines)+"\n"
CH4_ALG=ALG('Algorithm 1 — Batched discrete-event scheduling',[
 'while pending events exist:',
 '    rows ← earliest pending events ordered by (t, deadline-last, id), up to 128',
 '    batch ← longest prefix with equal t, decision kinds and distinct actors',
 '    requests ← [BuildContext(e) for e in batch]            # Algorithm 2',
 '    responses ← parallel LLM calls (worker pool)',
 '    for (e, response) in batch:',
 '        error ← Validate(e, response)                      # Algorithm 5',
 '        if error: log validation_failed; re-queue e once with error',
 '        else: Apply(e, response)                           # Algorithms 3–4',
 '        save snapshot(actor, t); mark e done'])+ALG('Algorithm 2 — Context construction (prompt building)',[
 'ctx ← profile, goal, estimated marks, eligible courses, deadline, time remaining',
 'ctx.memory ← read-memory items relevant to the task (full text only if opened)',
 'ctx.inbox ← previews of delivered but unread messages',
 'if recall enabled and not submitted: ctx.my_assessed_course_attributes ← updated beliefs with quotes',
 'if a private review exists: ctx.own_recent_review ← latest review',
 'schema ← legal actions at time t (read / consult / send / share / wait / submit)',
 'return {system prompt, ctx as JSON, schema, temperature 0, seed}'])+ALG('Algorithm 3 — Information propagation',[
 'on send(sender, audience, text): for r in audience: add delivered(r, msg) at t',
 'on delivered(r, msg): add preview to r.previews; schedule inbox window for r',
 'on read(r, msg): r.seen[msg.id] ← full text; schedule appraise(r, msg)',
 'on share(holder): post relayed experience to group → delivered to all group members',
 'encounters: sampled at 0.25 per student-day for students with overlapping schedules'])+ALG('Algorithm 4 — Appraisal and evidence-gated belief update',[
 'claims ← LLM appraisal (≤ 3 claims, each citing 1–4 sentence ids, stance, action, confidence)',
 'for claim in claims:',
 '    if cited ids ⊄ sentences of the read item: reject claim',
 '    if stance ∉ {accept, partly accept} and action = update: reject claim',
 '    if evidence type / course / dimension do not match the update: reject claim (gate)',
 '    else if action = update: belief[course][dim] ← target; store quote and source',
 'record stance and status of every claim'])+ALG('Algorithm 5 — Response validation and recovery',[
 'if response does not match schema: error ← "outside available options"',
 'if submit and cited ids ⊄ read memory or duplicated: error ← "invalid submission citation"',
 'if appraisal: run Algorithm 4 checks; error if no claim adopted',
 'if error and first attempt: re-queue event with retry flag and error message',
 'if error on retry: skip the event (agent acts at its next opportunity); at the deadline mark model_failed'])
CH4_IMPL_ADD='''
P(f'Table {nt()} summarises the implementation by module.')
T('Implementation size by component',['Component','Files','Lines of Python'],[
 ['Simulation engine and scheduler','engine.py','379'],['Context construction and schemas','model.py','374'],['Appraisal protocol and evidence gate','appraisal_v2.py, evidence_gate.py','≈ 300'],
 ['Population, network and materials','population.py, design.py, materials.py, …','≈ 900'],['Senior-reply stage','message_submission.py, peer_advice_submission.py','355'],
 ['Reports, quality checks and replay','report.py, review_run.py, verify scripts','≈ 600'],['Total backend','—','≈ 3,800'],['Unit tests','tests/','80 test functions']],widths=[6.5,6,3])
'''
CH5_START='''
H1('Evaluation and Results')
H2('5.1 Evaluation approach and baselines')
P(f'The evaluation has two parts. The **technical evaluation** (Sections 5.2.1–5.2.6) tests the framework against the requirements of Section 4.1 using the metrics of Table {TM}: requirement verification, validity and grounding of LLM decisions, information isolation and memory, reproducibility and consistency, computational performance, and controlled ablations of the memory and reasoning mechanisms. Its baselines are the ablated runs (no peer communication, no scheduled review, no recall) and deterministic offline replay. The **application study** (Sections 5.2.7–5.2.14) uses paired conditions to analyse course selection. All runs use the same 30 student identifiers, model revision, temperature 0 and seed 42; the seven full runs comprise {sum(v["calls"] for v in M.values()):,} model calls and {sum(v["tokens_total"] for v in M.values())/1e6:.1f} million tokens.')
P('A distinction runs through the application results: **deviation from opening** compares a submission with the student’s own first choice; **paired difference** compares two conditions; a **new switch** keeps the opening choice in the baseline but switches in the treatment.')
H2('5.2 Results')
H3('5.2.1 Requirement verification')
P(f'Table {nt()} reports each requirement against its criterion across the seven full runs.')
T('Requirement verification',['Requirement','Criterion','Result','Met'],[
 ['FR1 Private visibility','No peer items when communication disabled',f'Independent runs: 0 student messages; read memory {M["Y2 independent"]["mem_mean"]} / {M["Y3 independent"]["mem_mean"]} items (handbook and private only)','Yes'],
 ['FR2 Separate events','Reads follow deliveries; appraisals follow reads','All reads and appraisals linked to parent events','Yes'],
 ['FR3 Identical snapshots','Hash equality before paired runs','All paired runs started after hash verification','Yes'],
 ['FR4 Rules enforced','Eligible submissions within window','All submissions eligible, Day 2–Day 5','Yes'],
 ['FR5 Cited sources','Cited ids ⊆ read memory','All submission citations validated; 26–29 students per run cited ≥ 1 source','Yes'],
 ['NFR1 Validity','≥ 99 % valid after retry',f'{sum(v["calls"] for v in M.values())-sum(v["validation_failed"] for v in M.values())} of {sum(v["calls"] for v in M.values())} responses valid on first attempt; see Table {nt()+1}','Yes'],
 ['NFR2 Grounding','Claim pass ≥ 95 %; 0 invalid updates','Claim pass rate 100 % in all runs; 0 invalid updates','Yes'],
 ['NFR3 Reproducibility','Replay reproduces events and states','Offline replay passed for every accepted run','Yes'],
 ['NFR4 Efficiency','≤ 3 h per 30-agent run',f'Natural runs {int(m2["wall"][:2])} h {int(m2["wall"][3:5])} min and {int(m3["wall"][:2])} h {int(m3["wall"][3:5])} min','Yes'],
 ['NFR5 Robustness','30 / 30 submissions','30 / 30 in every accepted run','Yes']],widths=[3.4,4,6.6,1.2])
H3('5.2.2 Validity and grounding of LLM decisions')
P(f'Table {nt()} reports response validity and evidence grounding per run. Guided JSON decoding made every response parseable: all {sum(v["calls"] for v in M.values()):,} responses terminated normally and none was truncated. Semantic validation rejected few responses: none in the Year 2 runs and the Year 3 independent run, and 8–16 in the other Year 3 runs ({m3["validation_failed"]} of {m3["calls"]} calls, {100*m3["validation_failed"]/m3["calls"]:.1f} %, in the Year 3 natural run). All rejections were decision responses that selected an action not offered at that moment; they came from two or three agents per run, and about half were recovered by the retry. When a retry also failed, the event was skipped and the agent acted at its next opportunity, so every agent still submitted. Appraisals passed the evidence checks in every case: 191 and 220 claims in the natural runs, with no invalid belief update.')
T('Validity and grounding by run',['Run','Calls','Rejected (first attempt)','Recovered by retry','Appraisal parse rate','Claims passed','Invalid updates'],[
 [k,v['calls'],v['validation_failed'],{'Y3 natural':'8 of 16','Y3 A1':'8 of 16','Y3 A2':'5 of 8'}.get(k,'—'),f'{v["appraisal"]["parse"]*100:.0f} %',f'{v["appraisal"]["passed"]} / {v["appraisal"]["claims"]}',v['quality'].get('invalid_updates',0)] for k,v in M.items()],widths=[3,1.6,2.4,2.4,2.2,2.2,1.8])
TV=CNT['Table']
P('These results answer the validity part of RQ2: schema-constrained decoding guarantees structural validity, while semantic checks—legal actions, evidence identifiers and the evidence gate—catch the residual errors that structural constraints cannot express. Every decision and belief update in the final data is therefore linked to an allowed action and to cited evidence that the agent had actually read.')
'''
CH5_ISO='''
H3('5.2.3 Information isolation and memory management')
P(f'Isolation was tested by comparing the natural runs with the independent runs, in which the scheduler disables peer communication. As required, the independent runs contained no student messages, and agents’ read memory contained only handbook and private items: {M["Y2 independent"]["mem_mean"]} and {M["Y3 independent"]["mem_mean"]} items on average at the end of the run, against {m2["mem_mean"]} and {m3["mem_mean"]} in the natural runs (maximum {m2["mem_max"]} and {m3["mem_max"]}). Because memory holds only opened items, the visible context stayed well within the 8,192-token window: requests averaged {m2["tokens_mean"]:,} (Year 2) and {m3["tokens_mean"]:,} (Year 3) tokens including the response, with a 95th percentile of {m2["tokens_p95"]:,} and {m3["tokens_p95"]:,}.')
'''
CH5_PERF='''
H3('5.2.4 Reproducibility and consistency')
P('Three properties support reproducibility. **Exact replay:** every accepted run was re-executed offline from its stored responses, reproducing all events, model calls and state snapshots. **Pairing integrity:** every independent, ablation and senior-reply run verified the code hash, model revision, pair identifier and inherited snapshot hash before starting. **Deterministic decoding:** with temperature 0, a fixed seed and a pinned model revision, identical requests yield identical responses, which is also what makes paired comparisons meaningful.')
P(f'Consistency across conditions provides a robustness check. The two cohorts, which differ only in academic year and the GPA-first assignment, produced identical openings for 29 of 30 students; and the ablations changed final choices for at most one student per run while leaving every metric of validity unchanged (Table {TV}). Structural validity, claim pass rate and token usage per call were stable across all seven runs.')
H3('5.2.5 Computational performance')
P(f'Table {nt()} and Figures {nf()}–{nf()+1} report the computational cost. A natural run of 30 agents generated {m2["events"]:,}–{m3["events"]:,} events and {m2["calls"]}–{m3["calls"]} model calls, consumed {m2["tokens_total"]/1e6:.2f}–{m3["tokens_total"]/1e6:.2f} million tokens and completed in {w2/3600:.2f}–{w3/3600:.2f} hours on one RTX 3090, i.e. about {m2["calls"]/(w2/60):.1f} calls and {m2["tokens_total"]/w2:.0f} tokens per second of wall-clock time. Median call latency was {m2["latency_p50"]} s, with a long tail (95th percentile ≈ {m2["latency_p95"]:.0f} s), likely reflecting longer appraisal outputs and two workers sharing one GPU. Disabling communication roughly halved the cost: the independent runs needed {M["Y2 independent"]["calls"]}–{M["Y3 independent"]["calls"]} calls and about 0.5 million tokens. Action opportunities, inbox windows and appraisals dominated the call count.')
rows=[[k,f'{v["events"]:,}',v['calls'],f'{v["tokens_total"]/1e6:.2f}',f'{v["tokens_mean"]:,}',v['latency_p50'],v['latency_p95'],v['snapshots']] for k,v in M.items()]
T('Computational cost per run',['Run','Events','Model calls','Tokens (M)','Tokens / call','Latency p50 (s)','Latency p95 (s)','Snapshots'],rows,widths=[2.9,1.6,1.7,1.7,1.8,2,2,1.9])
FIGR('tech_calls_tokens.png','Model calls by task in the natural runs (left) and token consumption per run (right).',16)
FIGR('tech_latency.png','Distribution of latency per model call in the natural runs.',12.5)
'''
CH5_ABL_INTRO='''
H3('5.2.6 Ablation of memory, reflection and communication mechanisms')
'''
CH5_TECH_ANALYSIS='''
H3('5.3.1 What the technical evaluation shows')
P('The technical results indicate where the framework’s reliability comes from. Structural validity is guaranteed by guided decoding, but it is the division of labour between model and code—deterministic scheduling, access control and validation around a single LLM judgement per event—that makes behaviour controllable: the remaining semantic errors are rare, concentrated in a few agents, detected and either recovered or contained. The evidence gate never had to reject an update in the final runs, suggesting that citing sentence identifiers already constrains the model’s reasoning. Cost scales with the number of decision events rather than with the number of messages: opportunities, inbox checks and appraisals account for most calls, which points to batching appraisals or shortening contexts as the main levers for scaling beyond 30 agents.')
'''
CH6_TECH='''
H1('Discussion')
H2('6.1 Interpretation')
P('**Strengths of the architecture.** The central design decision was to confine the LLM to judgements that require language understanding and to give time, access, eligibility, memory and validation to deterministic code. The technical evaluation shows the benefits: exposure is controlled by the scheduler (independent runs contained no peer information), every decision is linked to an allowed action and to evidence the agent had read, and runs can be replayed exactly. Compared with generative agents that keep a free-text memory stream and act through free text {{park2023}}, this structured design trades some expressiveness for auditability—a trade-off that suits simulations used as experiments rather than demonstrations of believability.')
P('**Effectiveness of LLM-based decision-making.** With schema-constrained decoding, the 14-billion-parameter model produced structurally valid responses in every case and semantically valid ones in more than 97 % of first attempts; the residual errors—actions not offered at that moment—were concentrated in two or three agents, suggesting prompt sensitivity for particular profiles rather than a general failure. The agents’ appraisals were cautious (“uncertain” was the most frequent stance), which stabilised behaviour but may understate the persuasiveness of some messages. These properties are consistent with concerns that LLM agents reflect model-specific tendencies {{santurkar,dillion}}, and they argue for treating the model as one component whose behaviour must be measured, not assumed.')
P('**Memory management.** Selective read memory kept contexts compact (about 2,200 tokens per call, 95th percentile about 3,100) because only opened items enter memory. Recall of structured assessments made earlier conclusions available at every decision without replaying full texts—an alternative to retrieval by relevance scoring in memory-stream architectures {{park2023,zhangmem}}. Its limitation is coverage: memory held mostly handbook information on assessment, so recall reinforced what the handbook said and rarely surfaced workload, the topic students most wanted to know about.')
P('**Belief updating.** Evidence-gated updating made every change in an agent’s beliefs traceable to a quoted sentence of a specified type, course and dimension. Because the gate never had to reject an update in the final runs, its main value lay in guaranteeing auditability; whether it would constrain a less disciplined model remains to be tested.')
P('**Reflection.** The ablations show that reflection mechanisms matter less for which course is chosen than for when and on what basis: removing scheduled review made agents decide earlier and communicate less, and removing recall left choices almost unchanged because recalled assessments mostly confirmed existing preferences. This differs from reports in which reflection substantially changes agent behaviour {{park2023,shinn}} and suggests that reflection’s effect depends on how much new, decision-relevant information memory contains.')
P('**Consistency, reproducibility and efficiency.** Deterministic decoding and stored requests provided exact replay, but they also mean that the results describe one deterministic trajectory; variability across sampling settings and seeds is not yet measured. Computationally, a 30-agent run took about two GPU-hours and roughly 1.5 million tokens; cost grows with the number of decision events, so scaling to larger cohorts would require batching, shorter contexts or a smaller model for routine decisions.')
P('**What the framework revealed about course selection.**')
'''
CH6_CONTRIB='''
H2('6.2 Contribution and significance')
P('The computational contribution is a reference architecture for LLM-based multi-agent simulation in which controllability and traceability are designed in rather than added afterwards. Relative to generative agents {{park2023}} and LLM social-network simulations {{gao,chuang}}, its distinctive elements are the separation of delivery, reading and appraisal; structured, auditable memory; evidence-gated belief updating; schema-validated decisions with a retry policy; and exact replay from a call log. Together with the technical evaluation methodology—requirements with measurable criteria, ablations as baselines and cost measurement—it offers a template for building simulations whose outputs can be checked. The application study shows the framework’s value for social research: it distinguished exposure, interpretation and commitment, and showed that personalised advice changed choices where the same facts alone did not.')
'''
CH7='''
H1('Conclusions and Future Work')
H2('7.1 Conclusions')
P('This dissertation asked how an LLM-based multi-agent architecture can be designed so that agents’ memory, reasoning and interaction are controllable, traceable and reproducible, and how effective it is for studying course selection.')
B(['**RQ1 (architecture).** Separating scheduling, state, context construction, inference, validation and state update—with the LLM confined to language-dependent judgements—yielded scheduler-controlled exposure and decisions traceable to cited evidence; all functional requirements were met.',
   f'**RQ2 (validity and explainability).** Guided decoding produced structurally valid responses in all {sum(v["calls"] for v in M.values()):,} calls; semantic validation rejected few responses (at most 2.2 % per run), half of which were recovered by retry, and every appraised claim passed the evidence checks with no invalid update.',
   '**RQ3 (memory and reasoning).** Removing peer communication eliminated workload information from memory; removing scheduled review made decisions earlier and reduced communication; removing recall changed no choices. Reflection affected the timing and basis of decisions more than their outcome.',
   f'**RQ4 (reproducibility and performance).** Every accepted run replayed exactly; metrics were stable across cohorts and conditions; a 30-agent natural run required {m2["calls"]}–{m3["calls"]} calls, 1.4–1.6 million tokens and about two hours on one RTX 3090.',
   '**RQ5 (application).** Peer communication changed the process far more than the outcome; past-student excerpts alone produced no new switch, whereas personalised advice changed six and eight of twelve recipients’ choices; and Year 3 students deliberated longer.'])
H2('7.2 Reflection on the research process')
P('Designing for control and traceability from the start proved decisive: because the scheduler, not the model, governed exposure, and because every call was logged, each technical and behavioural claim could be verified against the record. Using an open-weights model on university GPUs made exact replay possible at the cost of working with a mid-sized model. If the project were repeated, I would build the technical evaluation—cost logging, validity dashboards and replay checks—into the first prototype, and plan runs with several seeds and sampling settings from the outset.')
H2('7.3 Future work')
B(['**Sampling robustness.** Repeat the paired design at non-zero temperatures and with several seeds to estimate the variability of both technical metrics and behavioural outcomes.',
   '**Model comparison.** Run the same architecture with other open-weights models of different sizes to separate architectural from model-specific effects.',
   '**Memory retrieval.** Compare structured recall with relevance-based retrieval from a memory stream, and test memory summarisation for longer horizons.',
   '**Scaling.** Batch appraisals, shorten contexts and route routine decisions to a smaller model to simulate larger cohorts.',
   '**Validation against real data.** Configure the framework with real module specifications and compare simulated decisions with anonymised enrolment patterns.'])
'''
NEWREF={'wooldridge':'M. Wooldridge, __An Introduction to MultiAgent Systems__, 2nd ed. Chichester, U.K.: John Wiley & Sons, 2009.',
 'macal':'C. M. Macal and M. J. North, “Tutorial on agent-based modelling and simulation,” __Journal of Simulation__, vol. 4, no. 3, pp. 151–162, 2010.',
 'sumers':'T. R. Sumers, S. Yao, K. Narasimhan, and T. L. Griffiths, “Cognitive architectures for language agents,” __Transactions on Machine Learning Research__, 2024.',
 'zhangmem':'Z. Zhang et al., “A survey on the memory mechanism of large language model based agents,” arXiv:2404.13501, 2024.',
 'grimm':'V. Grimm et al., “A standard protocol for describing individual-based and agent-based models,” __Ecological Modelling__, vol. 198, no. 1–2, pp. 115–126, 2006.',
 'willard':'B. T. Willard and R. Louf, “Efficient guided generation for large language models,” arXiv:2307.09702, 2023.'}
