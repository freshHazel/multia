exec(open('/tmp/claude-0/s/918753236982/scratchpad/work/tbuild_lib.py').read())
PEND='[[Pending: result to be inserted when the run completes]]'
def nt(): return CNT['Table']+1
def nf(): return CNT['Figure']+1
# ================= FRONT MATTER =================
ps=d.paragraphs
def settext(p,text):
    for r in p.runs[1:]: r._r.getparent().remove(r._r)
    if p.runs: p.runs[0].text=''
    runs(p,text) if not p.runs else None
    if p.runs and p.runs[0].text=='' : p.runs[0].text=''
def replace_para(p,text):
    for r in list(p.runs): r._r.getparent().remove(r._r)
    runs(p,text)
replace_para(ps[1],'A MULTI-AGENT SIMULATION OF UNIVERSITY STUDENTS’ COURSE SELECTION DECISION-MAKING PROCESSES')
replace_para(ps[3],'Zhirui Fan'); replace_para(ps[4],'2036848')
replace_para(ps[6],'[[Supervisor’s name]]'); replace_para(ps[13],'[[Month Year]]')
ABS=['Choosing an elective is a short decision process: a student forms a provisional preference, seeks information, interprets what official sources and other students say, and commits to one course. Enrolment records capture only the last step. This dissertation develops an event-driven multi-agent simulation that records the whole process for survey-informed synthetic cohorts. Seventy-four questionnaire responses, mostly from Xi’an Jiaotong-Liverpool University, determine two cohorts of 30 students: a Year 2 cohort with 18 and a Year 3 cohort with 21 GPA-first students, reflecting the higher share of Year 3 respondents who prioritise a secure grade. Each student is a language-model agent that sees only its own profile, memory and the materials it has opened; a scheduler controls time and access, and every message, reading, claim-level appraisal and submission is logged and replayable.',
 'Students consulted the handbook extensively, exchanged 38 (Year 2) and 59 (Year 3) messages and revised course judgments before submitting, yet 29 of 30 in each cohort submitted their opening choice. Relayed first-hand experiences were the information most likely to change a judgment. Year 3 students communicated more, cited more sources and deliberated longer, and every late Year 3 submitter was GPA-first. Most students still committed with a question about workload unresolved. [[Pending: one sentence on the natural–independent and senior-reply comparisons.]] The study shows how a traceable simulation separates information exposure, interpretation and commitment, and offers XJTLU teaching staff concrete guidance on the course information students need before they choose.']
replace_para(ps[15],ABS[0])
np_=copy.deepcopy(ps[15]._p); ps[15]._p.addnext(np_)
from docx.text.paragraph import Paragraph
replace_para(Paragraph(np_,ps[15]._parent),ABS[1])
ps=d.paragraphs
# remove GenAI instruction paragraph and template notes
for p in list(d.paragraphs):
    if p.text.startswith('[Delete this section if you did not use generative AI') or p.style.name=='Template Note' and p.text.startswith('['):
        p._p.getparent().remove(p._p)
    elif p.text.startswith('[Optional. Acknowledge'):
        replace_para(p,'I would like to thank my supervisor, [[supervisor’s name]], for guidance throughout this project, and the students who completed the questionnaire. I am grateful to the university’s high-performance computing service for the GPU resources used in the simulations. [[Author to personalise.]]')
    elif p.text.startswith('[Optional. List every abbreviation'):
        p._p.getparent().remove(p._p)
g=d.tables[0]
vals=['Claude (Anthropic), used through Claude Code; [[author to add any other tools used, with versions]]','[[Dates of use — author to confirm]]','Drafting and editing thesis text from my own experimental results; writing analysis and plotting scripts; support in developing and debugging the simulation code','[[Author to describe where the output was used and how it was checked, e.g. all chapters drafted with AI support and then revised and verified against the experimental records]]']
for i,v in enumerate(vals):
    c=g.rows[i+1].cells[1]; 
    for pp in c.paragraphs[1:]: pp._p.getparent().remove(pp._p)
    replace_para(c.paragraphs[0],v)
ab=d.tables[1]
for r in list(ab.rows)[1:]: r._tr.getparent().remove(r._tr)
for a,m in [('AWQ','Activation-aware Weight Quantization'),('GPA','Grade Point Average'),('GPU','Graphics Processing Unit'),('HPC','High-Performance Computing'),('JSON','JavaScript Object Notation'),('LLM','Large Language Model'),('RQ','Research Question'),('SQL','Structured Query Language'),('vLLM','Open-source LLM inference and serving engine'),('XJTLU','Xi’an Jiaotong-Liverpool University')]:
    cs=ab.add_row().cells; cs[0].text=a; cs[1].text=m
# ================= CHAPTER 1 =================
H1('Introduction')
P('Every term, undergraduates decide which elective courses to take. In a registration system the decision appears as a single course code, but the process that produces it is rarely simple. A student may begin with a provisional favourite, read the official module description, ask a friend who took the course last year, hear a classmate describe an unexpectedly heavy workload, and still submit the original choice—now for different reasons. Another student may change course after a single conversation. Two identical enrolment records can therefore conceal very different decision paths, and the reasons that matter most to teachers and universities—what students wanted to know, which sources they trusted and what finally tipped the balance—leave no trace.')
P('Research on elective and major choice shows that students weigh interest, career relevance, difficulty and expected grades, and that information about courses shifts their expectations and choices {{ting,babad,wiswall,zafar}}. Peer effects in education are well documented but notoriously hard to identify, because students who talk to each other are rarely comparable with those who do not {{manski,sacerdote,degiorgi}}. Generative agents built on large language models (LLMs) now make it possible to simulate populations whose members hold private memories, communicate in natural language and act over time {{park2023,park2022,argyle}}. This dissertation uses that capability to build a controlled and fully traceable environment in which the same synthetic students can be observed under different information conditions, and in which every step from first impression to final submission can be inspected.')
H2('1.1 Scope')
P('The study concerns the **decision process** of undergraduates choosing one elective from a small set of courses within a fixed registration window. Three stages are covered: forming a private preference; seeking and interpreting information from the module handbook, from peers and from senior students; and committing to a course. The population consists of two synthetic cohorts of 30 students each—a Year 2 cohort and a Year 3 cohort—whose characteristics are derived from 74 completed questionnaires, most of them from students at Xi’an Jiaotong-Liverpool University (XJTLU). The four elective courses are synthetic but reproduce realistic trade-offs between assessment format, workload, collaboration, feedback and expected grades.')
P('The study does not attempt to predict the enrolment of a real cohort, to rank real modules or to measure learning outcomes after enrolment. Its outputs are the actions, readings, appraisals, reasons and submissions generated by simulated students. These are analysed as evidence about how information conditions shape a decision process and about what information students need before they choose.')
H2('1.2 Problem statement')
P('Enrolment data record **what** students choose but not **how** they come to choose it, and in the field it is rarely possible to observe the same student under different information conditions. As a result, it is unclear how much peer communication and senior-student advice actually change elective choices, how these effects differ between students at different stages of study, and which kinds of course information enter the final decision.')
P('Three features of the problem motivate a simulation approach. First, **outcome records hide process**: a peer comment that changes a student’s reasoning without changing the course leaves no trace. Second, **peer and advice effects are confounded in the field**: students who seek advice differ from those who do not, and the counterfactual—the same student without the conversation—is unobservable. Third, **priorities differ by stage of study**: in the questionnaire, agreement that a more secure grade should be prioritised when GPA matters for postgraduate applications was higher among Year 3 respondents (15 of 21) than among Year 2 respondents (9 of 15).')
H2('1.3 Research question and objectives')
P('The overarching research question is: **How do peer communication, senior-student advice and year of study shape the process by which undergraduates form, revise and commit to an elective course choice?** It is divided into four sub-questions:')
B(['**RQ1 (natural vs independent).** Starting from the same private preference, how do information seeking, timing and final choice differ when the same students can communicate with peers and when they decide independently?',
   '**RQ2 (Year 2 vs Year 3).** How do a Year 2 cohort and a Year 3 cohort with survey-based GPA priorities differ in initial preferences, communication behaviour, timing and final choices?',
   '**RQ3 (senior advice).** For students who obtain a reply from senior students, how do no reply, past-student experience excerpts, and excerpts accompanied by personalised advice change the course submitted?',
   '**RQ4 (process components).** How do relayed first-hand experiences, scheduled private review and recall of earlier appraisals shape the way information enters the final decision?'])
P('Five objectives follow: **(O1)** derive two synthetic cohorts from questionnaire data; **(O2)** design and implement an event-driven multi-agent environment that records what each agent sees, reads, believes, cites and submits; **(O3)** run paired experiments for the natural/independent, year and senior-reply comparisons, together with component analyses; **(O4)** analyse outcomes and processes at the level of individual students, using traces to explain aggregate counts; and **(O5)** translate the findings into guidance on course information and advising for teaching staff and for XJTLU.')
H2('1.4 Approach')
P('The approach combines a student questionnaire with a paired simulation design (Figure 1). The questionnaire identified the factors students prioritise, the sources they consult and trust, how they share information and how GPA concerns vary by year. These aggregates were converted into the profile distributions of two cohorts using largest-remainder allocation and a fixed random seed. Each student is an LLM agent (Qwen3-14B-AWQ served by vLLM {{qwen,kwon}}) that receives only its own private context. A Python discrete-event scheduler advances simulated time from Day 0 to Day 5, offers each student a menu of legal actions, and records every event, model input, model output and state snapshot in SQLite. Students appraise what they read claim by claim, citing the sentences they rely on, and cite the sources behind their final choice.')
FIGR('flow_framework.png','Research framework: from questionnaire to paired simulation experiments and analysis.')
P('Each cohort first runs in a natural condition from a private-opening snapshot. The same snapshot is then run in an independent condition without peer exchange. From the natural condition’s pre-submission state, a senior-reply stage gives twelve randomly drawn students three arms—no reply, excerpts only, excerpts with personalised advice—and records the course submitted in each. Component analyses remove one process element at a time. Because the same student appears in every arm, all comparisons are paired.')
H2('1.5 Contribution and outcomes')
P('The dissertation makes four contributions:')
B(['**A traceable simulation framework for course choice** that separates delivery, reading, appraisal, private review, submission and cited evidence, so that “a message arrived”, “the student read it”, “the student revised a judgment” and “the student chose differently” are distinct, timestamped observations.',
   '**A survey-grounded cohort design** in which Year 2 and Year 3 cohorts differ in the share of GPA-first students (18 and 21 of 30) in line with questionnaire responses, while courses, network and model are held constant.',
   '**Process evidence on how course information is used:** which sources students consult, how they appraise peer claims and relayed experiences, which sources they cite at submission and which questions remain open when they commit.',
   '**Practical insight for teaching staff and for XJTLU** on the information students seek before choosing an elective—workload, its distribution over the term and the predictability of marking—and on the timing and reach of advising.'])
P('The concrete outcomes are the simulation software and its stored runs, a set of result tables and figures for both cohorts, and an interactive trace viewer through which any student’s decision path can be inspected event by event.')
H2('1.6 Outline of the thesis')
P('Chapter 2 reviews research on course choice, information and expectations, peer influence, advice and source credibility, and agent-based and LLM-based simulation, and identifies the research gap. Chapter 3 presents the research design, the questionnaire, the synthetic cohorts, the measures and analysis, and the ethical, legal and feasibility considerations. Chapter 4 describes the requirements, the design of the environment and its agents, the implementation and the management of the project. Chapter 5 sets out the evaluation approach and reports the results for both cohorts, with an analysis of individual decision traces. Chapter 6 interprets the findings, discusses their significance for teaching and for XJTLU, and considers threats to validity. Chapter 7 answers the research questions, reflects on the research process and proposes future work.')
# ================= CHAPTER 2 =================
H1('Literature Review')
P('This chapter reviews five bodies of work that bear on the research question: studies of how students choose courses and majors; research on information, uncertainty and expectation formation; the literature on peer effects and social networks; work on advice, feedback and source credibility; and agent-based and LLM-based simulation of human behaviour. It then compares the methods these literatures use and identifies the gap the dissertation addresses.')
H2('2.1 Related work')
H3('2.1.1 How students choose courses')
P('Elective choice has been studied mainly through surveys and choice experiments. Ting and Lee found that students weigh the perceived usefulness of an elective for their career, their interest in the subject, the expected difficulty and the lecturer, and that these considerations are combined differently by different students {{ting}}. Babad and Tayeb showed experimentally that students attend selectively to the course information made available to them and give considerable weight to expected grades and workload {{babad}}. Economic studies of major choice reach a complementary conclusion: expected earnings matter, but tastes and beliefs about one’s own ability and grades explain much of the variation {{arcidiacono,wiswall}}. Across these studies, choice is a trade-off among several attributes rather than the maximisation of a single one, and the weights placed on grades and workload differ between students. This is consistent with the questionnaire conducted for this project, in which difficulty, career relevance, interest and expected grades were the most frequently selected factors.')
H3('2.1.2 Information, uncertainty and expectations')
P('Course choices are made under uncertainty: workload, teaching quality and grading practices are only partly known in advance. Classic work on bounded rationality and decision heuristics describes how decision-makers simplify such problems by satisficing, relying on salient cues and adapting their strategy to the effort required {{simon,payne,tversky}}. Information experiments show that students update their beliefs about majors when given new information, and that these updates in turn change intended choices {{wiswall,zafar}}. Two implications follow. First, what a student knows at the moment of choice matters, so the timing of information relative to commitment must be measured. Second, belief revision and choice change are distinct: a student may revise a belief about one attribute without changing the ranking of options.')
H3('2.1.3 Peer influence and social networks')
P('Students rarely decide alone. The peer-effects literature documents that classmates and roommates influence academic outcomes and choices {{sacerdote,degiorgi}}, but identification is difficult because of selection into peer groups and the “reflection problem”—the difficulty of separating the influence of a group on an individual from shared characteristics and environment {{manski}}. Network research adds that information often travels through weak ties, which connect otherwise separate groups {{granovetter}}. For course choice, the questionnaire indicates that most students consult between one and five peers, share course information mainly with close friends, and regard senior students’ first-hand examples as the source most likely to make them reconsider. Field data, however, rarely reveal which messages a student actually read or how they interpreted them.')
H3('2.1.4 Advice, feedback and source credibility')
P('Whether information changes a decision depends on its source and form as well as its content. The elaboration likelihood model distinguishes persuasion that follows careful processing of arguments from persuasion based on peripheral cues such as source credibility {{petty}}. In education, feedback is most effective when it is specific and linked to the learner’s goals {{hattie}}. Course recommender systems have been proposed to match students with courses using past enrolment and performance data {{omahony}}, but they typically optimise a prediction rather than explain how a student weighs competing considerations. This literature suggests that personalised, goal-linked advice may influence choices more than generic information—a hypothesis that is difficult to test with observational data.')
H3('2.1.5 Agent-based and LLM-based simulation of human behaviour')
P('Agent-based modelling simulates individuals following explicit rules and observes the aggregate patterns that emerge {{epstein,bonabeau}}. Its strength is control and transparency; its weakness, for decisions that depend on interpreting natural-language information, is that behaviour must be reduced to hand-written rules. LLM-based agents relax this constraint. Generative agents with memory, reflection and planning produce believable individual and social behaviour {{park2023}}; LLMs conditioned on demographic backstories reproduce response distributions of human sub-populations {{argyle}}; and LLM “subjects” replicate classic experiments in economics and psychology {{aher,horton}}. Networks of LLM agents have been used to simulate information diffusion and opinion dynamics {{gao,chuang}}, and surveys map the rapidly growing design space of LLM agents {{wang}}. At the same time, researchers caution that LLM simulations may reflect particular viewpoints and should complement rather than replace human data {{dillion,santurkar}}.')
H2('2.2 Critical analysis and research gap')
n=nt()
P(f'Table {n} compares the main methods used in the literature against four requirements of the present research question: observing the decision process, comparing the same student under different conditions, representing information as natural-language content that must be interpreted, and grounding the population in data about real students.')
T('Comparison of methods for studying course choice and peer influence',['Approach','Process observable','Same-student counterfactual','Natural-language information','Grounded in student data'],[
 ['Surveys and interviews {{ting}}','Self-reported, retrospective','No','Yes (reported)','Yes'],
 ['Choice and information experiments {{babad,wiswall}}','Partly (stated beliefs)','Partly (before/after)','Limited, fixed stimuli','Yes'],
 ['Observational peer-effects studies {{sacerdote,degiorgi}}','No','No','No','Yes'],
 ['Rule-based agent-based models {{epstein,bonabeau}}','Yes','Yes','No','Sometimes'],
 ['LLM agent simulations {{park2023,gao,chuang}}','Yes','Possible','Yes','Rarely'],
 ['This study','Yes, event-level','Yes, paired runs','Yes, with cited evidence','Yes, survey marginals']],widths=[4.6,2.8,2.8,2.8,2.8])
P('Three gaps emerge. **First**, empirical studies of course choice establish which attributes students value but cannot show how a particular piece of information enters a particular decision, because the process is not observed. **Second**, peer and advice effects are hard to separate from selection in observational data, and information experiments use fixed stimuli rather than the conversational information students actually exchange. **Third**, LLM-based social simulations have mostly addressed opinion dynamics or general social behaviour and have seldom been grounded in survey data on a specific decision, separated delivery from reading and appraisal, or compared the same agents under controlled information conditions.')
P('The present study addresses these gaps by combining a survey-grounded cohort design with an event-level, replayable simulation in which every comparison is paired. This leads directly to the research question of Section 1.3: how peer communication, senior-student advice and year of study shape the process—and not only the outcome—of elective choice.')
# ================= CHAPTER 3 =================
H1('Research Methodology')
H2('3.1 Research design')
P('The study follows a two-phase design. **Phase 1** is a cross-sectional questionnaire that establishes what students value, whom they consult and trust, how they share information and how their priorities vary by year. **Phase 2** is a computational experiment in which synthetic cohorts informed by Phase 1 are simulated under controlled conditions. The experiment uses a **paired (within-subject) design**: the unit of comparison is the same synthetic student under two or more conditions, with profile, contact network, course materials, schedule and random seed held constant. This removes between-student differences from every comparison—the principal obstacle to identifying peer and advice effects in field data {{manski}}.')
n=nt()
P(f'Four factors are manipulated (Table {n}).')
T('Experimental factors and conditions',['Factor','Levels','Held constant','RQ'],[
 ['Communication','Natural (peer exchange available) vs independent (peer exchange disabled after the opening)','Private opening, profiles, contacts, handbook, schedule, deadline','RQ1'],
 ['Year of study','Year 2 cohort (18 GPA-first) vs Year 3 cohort (21 GPA-first)','Courses, estimated-mark baselines, network, model, seed','RQ2'],
 ['Senior-reply content','No reply vs past-student excerpts vs excerpts + personalised advice, for 12 randomly drawn students','Pre-submission state, the student’s question, excerpts','RQ3'],
 ['Process components','Full model vs A1 (scheduled review replaced by an ordinary opportunity) vs A2 (no recall of earlier appraisals at decision time)','Opening snapshot and all other settings','RQ4']],widths=[3,6.2,5,1.3])
P('For each cohort the design yields a natural run, an independent run, a senior-reply run (three arms for each of the 30 students, 12 of whom can receive replies) and two component runs. A further set of repeats at a non-zero sampling temperature examines the robustness of the senior-reply and natural–independent comparisons (Section 5.2.9).')
H2('3.2 Methods and justification')
H3('3.2.1 Questionnaire')
P('An online questionnaire collected 74 complete responses; most respondents were XJTLU students. It covered year and major (Q1–Q2), academic goals (Q3), past experience of choosing electives (Q4), the four most important factors in elective choice (Q5), six trade-off statements on five-point agreement scales (Q6), information channels (Q7), trust in sources (Q8), the number of people consulted (Q9), sharing behaviour (Q10), the source that would most likely prompt reconsideration (Q11) and first-week reconsideration triggers (Q12). A ranking task (Q13–Q16) asked respondents to rank three electives, read the same six peer comments and rank again with reasons; 70 responses provided valid paired rankings. Each item was analysed with its own valid denominator.')
P(f'A questionnaire was chosen over interviews because the simulation requires population-level distributions of categorical attributes—how many students consult one to two peers, how many share mainly with close friends—rather than in-depth accounts of a few students. Table {nt()} and Figures {nf()}–{nf()+1} summarise the findings used in the design.')
T('Questionnaire findings used in the simulation design (n = 74 unless stated)',['Item','Finding','Use in the simulation'],[
 ['Q3 Goals (n = 73)','43 chose “maintain a high GPA for postgraduate application”; 34 career skills; 20 interest','Goal statements in profiles'],
 ['Q4 Past choices','36 had changed a choice after new information; 31 reconsidered but kept it','Prior-experience field'],
 ['Q5 Factors (up to 4)','Difficulty 48, career relevance 46, interest 44, expected grades 40, assessment format 25','Seven decision weights; course attributes'],
 ['Q6 GPA trade-off','52 agree (Year 2: 9/15; Year 3: 15/21)','GPA-first share per cohort'],
 ['Q7 Channels','Official descriptions 50, past students 47, grade distributions 46','Handbook, peer messages, senior replies'],
 ['Q8 Trust','Grade distributions 65, first-class experience 62, past students 60 trusted','Source-trust profile field'],
 ['Q9 People consulted','0: 5; 1–2: 27; 3–5: 35; 6–10: 5; >10: 2','Size of contact lists'],
 ['Q10 Sharing','48 share mainly with close friends; 13 only when asked; 10 rarely share; 3 proactively','Sharing style'],
 ['Q11 Reconsideration source','39 named senior students’ first-hand examples','Relayed experiences; senior replies'],
 ['Q12 First-week triggers (n = 50)','Unexpected difficulty or workload 39; teaching or assessment not as expected 33','Topics of questions and concerns']],widths=[3.4,7.3,4.8])
FIGR('survey_factors.png','Questionnaire: most important factors in elective choice (Q5) and information channels used (Q7).')
FIGR('survey_trust_gpa.png','Questionnaire: sources trusted (Q8) and agreement that a more secure grade should be prioritised when GPA matters, by year (Q6).')
H3('3.2.2 Synthetic cohorts')
P('Survey aggregates were converted into 30 synthetic profiles per cohort by multiplying each category share by 30, allocating integer parts and assigning the remaining places by largest remainder. A fixed seed (42) assigned categories to student identifiers (S01–S30) and sampled directed contacts within each discussion-size band. Each profile contains a goal, interests and career themes, major and completed courses, weekly free hours and unavailable time slots, seven decision weights (interest, career, teaching, workload, grade, assessment, teamwork), grade-risk sensitivity, self-efficacy, openness to evidence, peer-influence sensitivity, a decision style, trust in seven source types and a sharing style.')
P('Six students in each cohort are interest-led; the other 24 face practical trade-offs. Following Q6, GPA-first students are drawn from these 24: **18 in the Year 2 cohort** (9/15 × 30) and **21 in the Year 3 cohort** (15/21 × 30). A GPA-first student’s goal reads “Protect my GPA for applications. I usually give a credible difference in expected marks more weight than topic or assessment preferences,” with a grade weight between 0.85 and 0.99. Every student holds a personal estimated mark for each course, drawn around course baselines (Data Practice 68, Software Design 77, Intelligent Systems 62, Interaction Research 71, ±4). The two cohorts share the network, the courses and the estimated marks, so they differ only in academic year and in the GPA-first assignment.')
P(f'Table {nt()} summarises the composition of the two cohorts.')
T('Composition of the two synthetic cohorts',['Attribute','Year 2 cohort','Year 3 cohort'],[
 ['Students','30','30'],['Interest-led students','6','6'],['GPA-first students','18','21'],['Other practical priorities (feedback timing, avoiding group work, evening time, predictable grading)','6','3'],
 ['Directed contact ties (close friend / classmate / weak tie)','100 (35 / 33 / 32)','100 (35 / 33 / 32)'],['Students holding a relayed first-hand experience','12','12'],['Course with highest estimated mark','Software Design for 28 of 30','Software Design for 28 of 30']],widths=[8,3.6,3.6])
H3('3.2.3 Agent model and environment')
P('Each student is played by Qwen3-14B-AWQ {{qwen}}, quantised with activation-aware weight quantisation {{awq}} and served with vLLM {{kwon}} at temperature 0 with an 8,192-token context. An open-weights model was chosen because it runs on university GPUs, its exact revision can be fixed, and every prompt and response can be stored for replay. At each decision point the model receives only the information available to that student at that moment and must answer in a JSON schema restricted to the legal actions. Time, access and the rules of the registration window are enforced by a Python scheduler rather than by the model. This division keeps the experimental conditions under the researcher’s control while leaving substantive judgments—what to read, whom to ask, how to interpret a claim and which course to choose—to the agent. A rule-based agent-based model was rejected because the research question concerns how natural-language information is interpreted, which hand-written rules cannot represent.')
H3('3.2.4 Measures')
P(f'Outcome and process measures are defined in Table {nt()}. Process events are classified as before or after each student’s own submission, so that only information available while the choice was open counts towards the decision.')
T('Outcome and process measures',['Measure','Definition'],[
 ['Submitted course','The course in the student’s first (locking) submission'],
 ['Deviation from opening','Submitted course differs from the private-opening first choice'],
 ['Paired difference','The same student submits different courses in two conditions'],
 ['New switch','Keeps the opening choice in the baseline arm but submits another course in the treatment arm'],
 ['Submission day','Day of the locking submission (Day 2–5)'],
 ['Exposure','Peer messages read, handbook entries consulted and messages sent before submission'],
 ['Appraisal','Claims appraised, by stance and evidence type; claims that changed a belief'],
 ['Cited evidence','Read sources (0–4) the student cites when submitting'],
 ['Unresolved question','Important question the student reports as still open after submitting']],widths=[4,11.5])
H3('3.2.5 Analysis')
P('All comparisons are paired by student identifier. For binary outcomes under two conditions, the exact McNemar test {{mcnemar}} is applied to the discordant pairs. Because every agent shares one network and one seed, p-values describe how one-sided the paired changes are rather than licensing generalisation to a population. Counts are reported with their denominators. Quantitative patterns are complemented by close reading of individual traces—the messages a student read, its appraisals, private reviews, cited sources and stated reasons—to explain how a given count arose.')
H2('3.3 Ethical, legal and risk considerations')
P('**Human participants.** Only the questionnaire involved human participants. Responses were anonymous and are used in aggregate form only. Because each profile field is allocated independently from marginal distributions, no synthetic student corresponds to a real respondent. [[Author to confirm: ethics approval status and reference number, consent wording, recruitment channel, and data storage and retention arrangements.]]')
P('**Synthetic agents.** The simulated students, courses, relayed experiences and senior replies are synthetic, and names are randomly generated. Results are reported as properties of the simulated population, not as predictions about real students or real modules.')
P('**Legal and licensing.** Qwen3 is released under the Apache 2.0 licence; vLLM, SQLite, Python and the analysis libraries are open-source. All inference ran on university HPC resources; no questionnaire data or prompts were sent to external services.')
P('**Risks and mitigation.** LLM agents may reproduce stereotypes or produce fluent but unsupported statements {{santurkar}}. Outputs are therefore constrained to schemas, appraisals must cite sentence identifiers from material the student has actually read, belief updates must match the type, course and dimension of the cited evidence, the observer’s ranking is hidden from agents, and every input and output is stored for audit. The risk of over-interpreting simulated results is addressed by paired reporting, explicit denominators and the threats discussed in Section 6.4.')
H2('3.4 Feasibility and limitations')
P('**Feasibility.** A 14-billion-parameter AWQ model fits on a single 24 GiB NVIDIA RTX 3090. A natural-condition run of 30 students required about two hours of GPU time; independent and senior-reply runs require minutes to about two hours. Jobs were submitted to two RTX 3090 partitions through Slurm with dependencies, so each stage started automatically from the verified output of the previous one, and each run was replayed offline before being accepted. The complete design therefore fits within the project timeline and the available resources.')
P('**Limitations of the method.** The design trades breadth for control. It studies one cohort size (30), one contact network generated from one seed, four synthetic courses and one language model. These choices make every comparison exactly paired and every event traceable, but limit how far magnitudes generalise. The questionnaire supplies marginal distributions rather than the joint distribution of traits within real individuals. These limits are revisited in Sections 5.4 and 6.4.')
# ================= CHAPTER 4 =================
H1('Design and Implementation')
H2('4.1 Requirements and design goals')
n=nt()
P(f'The requirements in Table {n} derive from the research questions and from the principle that every claim in the analysis must be checkable against the raw record.')
T('Requirements',['ID','Requirement','Rationale'],[
 ['R1','Each agent sees only its own profile, memory, inbox previews and the materials it has opened','Information conditions must be controlled'],
 ['R2','Delivery, reading, appraisal, review and submission are separate, timestamped events','Distinguish “arrived”, “read”, “believed” and “chose”'],
 ['R3','Paired conditions start from an identical, hash-verified snapshot','Within-student comparison'],
 ['R4','The scheduler enforces the registration window, eligibility and action budget','Rules belong to the design, not to the model'],
 ['R5','Outputs follow JSON schemas; appraisals cite sentence IDs; updates are evidence-gated','Machine-checkable, auditable reasoning'],
 ['R6','Submissions record the read sources they rely on; open questions are recorded afterwards','Link choice to evidence'],
 ['R7','All prompts, responses and snapshots are stored; runs can be replayed offline','Reproducibility and audit'],
 ['R8','Traces can be browsed per student','Qualitative analysis and communication']],widths=[1.2,8.6,5.7])
P('Four design goals follow: **control** (the researcher, not the model, sets conditions and rules), **traceability** (every number can be traced to events), **comparability** (conditions differ in one factor at a time) and **realism within scope** (agents face the trade-offs and information sources reported by real students).')
H2('4.2 Design')
H3('4.2.1 Architecture')
n=nf()
P(f'The system has four layers (Figure {n}). The **scenario layer** generates the cohort, contact network, courses, estimated marks, relayed experiences and private materials. The **simulation engine** holds a time-ordered event queue; at each event it builds the student’s visible context, calls the model, validates the answer and applies its consequences. The **model layer** serves the LLM. The **storage and analysis layer** writes events, calls and snapshots to SQLite and produces trajectories, conversation records, appraisal analyses, quality reports and paired summaries, which a React trace viewer displays.')
FIGR('flow_architecture.png','System architecture.')
H3('4.2.2 Courses, registration window and network')
P(f'Table {nt()} lists the four elective courses as they are presented to students.')
T('Elective courses presented to students',['Course','Assessment','Collaboration','Timing / feedback','Mean est. mark'],[
 ['C01 Data Practice','Project and presentation','Individual or group project','End-of-term project; milestone comments','68'],
 ['C02 Software Design','Three design exercises','Individual submissions','Staggered deadlines; written feedback','77'],
 ['C03 Intelligent Systems','Lab work and written exam','Individual exam','Weekly labs, final exam; lab feedback','62'],
 ['C04 Interaction Research','Case report and oral presentation','Individual','Later in term; report feedback','71']],widths=[3.4,3.4,3.1,4,1.8],note='Course cards state that weekly hours, expected grades and exact dates are not available from the handbook; estimated marks are personal estimates (baseline ±4).')
P('Software Design offers the highest estimated mark for 28 of 30 students and features individual work and staggered deadlines, which makes it attractive both to GPA-first students and to those avoiding group coordination. Its costs—time spent debugging and marks lost on unanticipated cases—are not in the handbook and can only be learned from people who have taken it. The course set therefore embodies a realistic tension between a visible advantage and less visible demands.')
n=nf()
P(f'The registration window runs from Day 0, 09:00 to Day 5, 17:00 (Figure {n}). Days 0 and 1 form a **deliberation period** in which students can read, consult, message and reflect; submission opens on Day 2 at 09:00, and a submission locks the course. A student who has not submitted by the deadline is asked to submit at 17:00 on Day 5. Each student has up to 10 regular autonomous actions; the private opening, invited replies, encounters, inbox windows and the final deadline are handled separately.')
FIGR('timeline.png','Registration timeline.')
n=nf()
P(f'Each student has between zero and twelve directed contacts, labelled close friend, classmate or weak tie (Figure {n}); the 100 ties are drawn from the Q9 discussion-size bands. Students without contacts can still meet others through the student group and chance encounters, which occur between students with overlapping schedules at a baseline rate of 0.25 per student-day.')
FIGR('network.png','Contact network shared by both cohorts. Node colour shows the Year 3 GPA-first assignment; edge style shows relationship type.',11.5)
H3('4.2.3 Agent decision cycle')
n=nf()
P(f'Each agent follows a **profile → memory → communication → decision** cycle (Figure {n}). The profile sets goals, weights and estimated marks; memory holds only what the student has read or experienced; communication supplies claims that can be adopted, qualified or set aside; and the decision is a submission among eligible courses together with a stated reason and the sources it relies on.')
FIGR('flow_decision_cycle.png','Agent decision cycle.')
P(f'The actions available at each opportunity are listed in Table {nt()}.')
T('Actions available to a student',['Action','Effect','Available'],[
 ['Read','Opens a delivered message; body enters memory and triggers appraisal','Any time'],
 ['Consult handbook','Reads the official entry for a course; triggers appraisal','Any time'],
 ['Send / reply','Private message to a contact, post in the student group, or reply','Natural condition only'],
 ['Share experience','Passes on a relayed first-hand account to a contact or the group','Natural condition, holders only'],
 ['Wait / schedule review','Defers action; a private reconsideration revisits preference and earlier appraisals','Any time'],
 ['Submit','Chooses an eligible course, gives a reason and cites up to four read sources; locks the course','Day 2 09:00 onwards']],widths=[3.2,9,3.3])
H3('4.2.4 Information, appraisal and evidence')
n=nf()
P(f'Figure {n} shows the life-cycle of a message. Messages are delivered with a short preview; the body enters memory only when the student reads it. After reading, the student evaluates up to three claims, each citing one to four sentence identifiers, with a stance (accept, partly accept, uncertain, reject, not relevant to me), an action (update or maintain) and a confidence level. An **evidence gate** checks that each update matches the type of the cited sentence (for example, a stated fact, a first-hand or relayed experience, a question or an intention), the course it concerns and the dimension being updated; an uncertain stance is recorded but does not change beliefs. At submission, the student cites the read sources it relies on, and afterwards reports any important question that remains open.')
FIGR('flow_message_lifecycle.png','Life-cycle of a message from sending to citation at submission.')
P('**Relayed experiences.** Reflecting the survey finding that senior students’ first-hand examples are the source most likely to prompt reconsideration, twelve students in each cohort (the same identifiers in both) hold a short account relayed from a final-year student about one course—for example, how a design rubric rewarded explaining a rejected option, or how reconciling data from a partner added an evening of work. Holders are offered one opportunity to share it with a contact or the student group.')
H3('4.2.5 Experimental conditions')
n=nf()
P(f'Figure {n} summarises the experimental design. In the **natural condition**, students may message contacts, post in the group, reply, share relayed experiences and talk during encounters. In the **independent condition**, the scheduler disables new peer exchange after the opening; students keep the handbook, waiting and private reconsideration, and face the same deadline. In the **senior-reply stage**, starting from the natural condition’s pre-submission state, every student may ask senior students a question on one or two topics (workload, assessment, teaching, fit, timing); twelve students drawn at random receive replies, and each student is run in three arms—no reply; past-student excerpts selected for the topics asked; and the same excerpts with a short personalised interpretation from a senior student. In the **component analyses**, A1 replaces scheduled private review with an ordinary action opportunity, and A2 removes the recall of earlier appraisals at decision time.')
FIGR('flow_experiment.png','Experimental design.')
H2('4.3 Implementation')
P(f'The system is implemented in Python 3.12. Table {nt()} lists the main components.')
T('Main implementation components',['Component','Responsibility'],[
 ['design.py, population.py','Survey-based allocation, profiles, contact network, observer scores'],
 ['year3.py (cohort settings)','Year 2 and Year 3 settings: GPA-first counts, goal text, grade weights, estimated marks'],
 ['materials.py, network_experiences.py','Course cards, handbook entries, private prior experiences, relayed experiences'],
 ['model.py','Visible-context construction and schemas of legal actions'],
 ['engine.py','Event queue, opportunities, encounters, sharing, deadline, snapshots'],
 ['appraisal_v2.py, evidence_gate.py','Claim-level appraisal; evidence-ID, type, course and dimension checks'],
 ['message_submission.py, peer_advice_submission.py','Senior-reply stage: questions, excerpts, advice, private assessment, submission'],
 ['report.py, check_year_outputs.py, review_run.py','Trajectories, conversation outcomes, quality reports, paired summaries, replay checks'],
 ['React front-end','Profiles, timelines, information flow and decision evolution per student']],widths=[5.6,9.9])
P('**Event engine.** Events are stored in a queue table (identifier, simulated minute, kind, actor, payload, parent). The engine repeatedly takes the earliest pending event, builds the actor’s visible context, calls the model where a decision is required, validates the response, writes follow-up events—a send creates a delivery, a read creates an appraisal—and stores a snapshot of the actor’s state. The natural runs produced 1,638 (Year 2) and 1,737 (Year 3) events.')
P('**Model serving and replay.** vLLM serves the model on the GPU node; each request carries its schema and seed, and the engine records the context hash, full visible input, response, token usage and latency. With temperature 0 and stored inputs, any run can be replayed offline from its stored responses to confirm that the state evolution is reproduced exactly.')
P('**Appraisal and evidence rules.** A full update sets a belief to the stated target; “uncertain”, “reject” and “not relevant to me” leave beliefs unchanged. Evidence identifiers must refer to sentences in material the student has read, and the evidence gate checks type, course and dimension. In both natural runs all 191 (Year 2) and 220 (Year 3) appraised claims satisfied these checks.')
P('**Pairing checks.** Before an independent, senior-reply or component run starts, the engine verifies the code hash, model revision, pair identifier and the hash of the inherited snapshot, and stops on any mismatch.')
P('**HPC deployment.** Code was deployed with rsync over SSH; each experiment was a Slurm job requesting one RTX 3090, 48 GB of memory and a time limit. The Year 2 and Year 3 natural runs took 1 h 52 min and 2 h 9 min of wall-clock time. Job dependencies chain the natural run to its independent, senior-reply and component runs.')
P('**Trace viewer.** The React front-end, bundled as a static page, shows each student’s profile, an event timeline, conversations grouped by thread with read receipts, and the evolution of the private leaning; any appraisal can be opened to show the cited sentences.')
H2('4.4 Project management and adaptation')
n=nf()
P(f'The project was managed iteratively in five phases (Figure {n}): questionnaire design and analysis; design of the cohorts and environment; implementation of the engine and agents; formal HPC runs; and analysis and writing. Source code was kept under Git, and each formal run recorded its code revision, model revision and configuration in a manifest stored with its database.')
FIGR('gantt.png','Project plan by phase. [[Author to adjust the week numbers to the actual schedule.]]')
P('The main adaptation followed the oral presentation, where a comparison between year groups and the importance of predictable grades for students approaching postgraduate applications were identified as the most valuable directions. The design was extended accordingly: separate Year 2 and Year 3 cohorts with GPA-first shares taken from the questionnaire; personal estimated marks for every course; relayed first-hand experiences that students can share, reflecting the survey finding on senior students’ examples; citation of evidence at submission; and a senior-reply stage with a realistic limit of twelve replies per cohort.')
P(f'Risks were tracked throughout the project; Table {nt()} lists the main risks and their mitigation.')
T('Risk management',['Risk','Mitigation'],[
 ['GPU queue delays','Two RTX 3090 partitions; Slurm dependencies chain stages automatically'],
 ['Long-running jobs interrupted','Every event stored; analysis can proceed from intermediate databases'],
 ['Compared runs not sharing a starting point','Hash-based pairing checks before every dependent run'],
 ['Unsupported model statements','Schema-constrained outputs, cited evidence and the evidence gate'],
 ['Schedule pressure near submission','Analysis scripts regenerate all tables and figures from the stored runs']],widths=[5.5,10])
# ================= CHAPTER 5 =================
H1('Evaluation and Results')
H2('5.1 Evaluation approach and baselines')
P(f'Each research question is evaluated against an explicit, paired baseline (Table {nt()}). All runs use the same 30 student identifiers, model revision, temperature and seed. Unless stated otherwise, process events are counted only if they occurred before the student’s own submission.')
T('Evaluation questions, baselines and measures',['RQ','Treatment','Baseline','Primary measures'],[
 ['RQ1','Natural condition','Independent condition of the same cohort','Paired difference in final course; deviation from opening; submission day; exposure'],
 ['RQ2','Year 3 cohort','Year 2 cohort','Openings; communication; timing; final choices; behaviour of GPA-first students'],
 ['RQ3','Excerpts; excerpts + advice','No reply (same student, same state)','New switches among the 12 recipients; unresolved questions'],
 ['RQ4','Full process','A1 (no scheduled review); A2 (no appraisal recall)','Paired differences in final course and timing; appraisal and citation patterns']],widths=[1.2,3.4,4.6,6.3])
P('A distinction runs through all results. **Deviation from opening** compares a submission with the student’s own first choice; **paired difference** compares two conditions. A student who switches in both conditions deviates from the opening but shows no paired difference, so the switch reflects the student’s own reconsideration rather than the manipulated factor.')
P(f'Before the substantive results, the artefact itself was evaluated against requirements R1–R7 (Table {nt()}).')
T('Verification of the simulation runs (natural condition)',['Check','Year 2','Year 3'],[
 ['Students who submitted an eligible course before the deadline','30 / 30','30 / 30'],
 ['Appraisal responses parsed and adopted','161 / 161','184 / 184'],
 ['Appraised claims passing evidence-ID and evidence-gate checks','191 / 191','220 / 220'],
 ['Belief updates violating type, course or dimension rules','0','0'],
 ['Relayed-experience holders offered a sharing opportunity','12 / 12','12 / 12'],
 ['Students citing at least one read source at submission','29 / 30','28 / 30'],
 ['Offline replay reproduces the recorded state evolution','Yes','Yes']],widths=[9.5,3,3])
H2('5.2 Results')
H3('5.2.1 Opening preferences')
P(f'Table {nt()} and Figure {nf()} show the private-opening first choices and the final submissions in the natural condition. Software Design dominated the openings in both cohorts (23 and 24 of 30), followed by Data Practice (4 and 3). The two cohorts’ openings were identical for 29 of 30 students; the exception, S18, opened with Data Practice in Year 2 and with Software Design in Year 3, where S18 is GPA-first. All six interest-led students opened with the course matching their interest in both cohorts.')
T('Opening choices and final submissions in the natural condition (n = 30 per cohort)',['Course','Y2 opening','Y2 final','Y3 opening','Y3 final'],[
 ['C01 Data Practice','4','3','3','3'],['C02 Software Design','23','23','24','25'],['C03 Intelligent Systems','1','1','1','1'],['C04 Interaction Research','2','3','2','1'],
 ['Deviation from opening','—','1 (S01: C01→C04)','—','1 (S11: C04→C02)']],widths=[5,2.6,3,2.6,3])
FIGR('res_courses.png','Opening choices and final submissions by course in the natural condition.')
H3('5.2.2 Final choices and timing')
P(f'Final choices closely followed the openings: 29 of 30 students in each cohort submitted their opening choice. The one deviation in each cohort was made by a GPA-first student—S01 in Year 2 moved from Data Practice to Interaction Research, and S11 in Year 3 from Interaction Research to Software Design (both analysed in Section 5.3). GPA priority shaped the outcome: 16 of 18 GPA-first students in Year 2 and 18 of 21 in Year 3 submitted the course with their highest estimated mark, compared with 9 of 12 and 7 of 9 other students. Every interest-led student kept the opening choice.')
FIGR('res_timing.png','Day of submission in the natural condition. Submission opens on Day 2 at 09:00; Day 5 includes the 17:00 deadline.',12.5)
P(f'Most students submitted as soon as the window opened (Figure {CNT["Figure"]}): 26 in Year 2 and 23 in Year 3. Year 3 students more often kept the decision open—seven submitted on Day 3 or later, against four in Year 2—and **all seven late Year 3 submitters were GPA-first**, compared with two of the four in Year 2. Three Year 3 students submitted at the 17:00 deadline.')
H3('5.2.3 Information seeking and communication')
P(f'Table {nt()} reports information activity before and after each student’s own submission, and Figure {nf()} shows its distribution over the window.')
T('Information activity in the natural condition: events (distinct students)',['Activity','Y2 before submission','Y2 after','Y3 before submission','Y3 after'],[
 ['Handbook consultations','81 (28)','9 (7)','80 (27)','9 (7)'],
 ['Student messages sent','31 (17)','7 (5)','55 (17)','4 (3)'],
 ['Peer messages read','41 (9)','11 (8)','69 (12)','6 (5)'],
 ['Encounters','11','22','13','20'],
 ['Claim-level appraisals (responses)','138 (29)','23 (14)','165 (28)','19 (14)'],
 ['Scheduled private reconsiderations','3 (2)','0','3 (3)','0']],widths=[5.3,2.6,2.2,2.6,2.2],note='Counts are events; figures in parentheses are distinct students. Reads count message–recipient events.')
FIGR('res_activity.png','Daily information activity in the natural condition.',16)
P('The handbook was the most widely used source: nearly every student consulted it before submitting, almost always on Day 0. Communication was concentrated in the deliberation period and was markedly higher in Year 3, whose students sent 59 messages against 38 in Year 2 and read 69 peer messages before submitting against 41. Year 2 messages travelled mainly through the student group (19) and private messages (14), with 5 in encounters; Year 3 relied more on private messages (29), followed by the group (17) and encounters (13). Year 3 students also asked far more questions: 25 of their messages were questions, against 9 in Year 2.')
P(f'Relayed first-hand experiences circulated widely (Table {nt()}). Every Year 2 holder and eleven of twelve Year 3 holders shared their account, all of them in the student group, producing 24 and 26 messages carrying a first-hand experience.')
T('Relayed first-hand experiences in the natural condition',['Measure','Year 2','Year 3'],[
 ['Holders / holders who shared','12 / 12','12 / 11'],['Channel used for sharing','Student group (12)','Student group (11)'],
 ['Messages carrying an experience','24','26'],['…mentioning C01 / C02 / C03 / C04','8 / 9 / 5 / 4','11 / 9 / 4 / 3'],
 ['Appraised claims citing a relayed experience','29','35'],['…that changed a belief','11','14']],widths=[7.5,4,4],note='A message can mention more than one course.')
H3('5.2.4 Appraisal of information')
P(f'Students appraised 191 (Year 2) and 220 (Year 3) claims. Figure {nf()} shows their stances. “Uncertain” was the most common stance (87 and 108 claims), followed by acceptance (62 and 61) and partial acceptance (21 and 33); rejection and “not relevant to me” were rare. Claims came from handbook entries (89 and 88), peer messages (82 and 111) and the opening system post (20 and 21). Before submitting, 28 students in each cohort revised at least one course judgment, through 74 (Year 2) and 78 (Year 3) belief updates.')
FIGR('res_stance.png','Stance towards appraised claims in the natural condition.',15)
P(f'The evidence types cited (Table {nt()}) show what kind of information students were working with. Most cited sentences were statements of fact, largely from the handbook; questions and intentions—what classmates were considering—formed the next largest group; and relayed experiences, although fewer, were disproportionately likely to change a belief (11 of 29 and 14 of 35 claims).')
T('Evidence types of the sentences cited in appraisals',['Evidence type','Year 2','Year 3'],[
 ['Fact (e.g. handbook statement)','141','155'],['Question','38','48'],['Relayed first-hand experience','29','35'],['Intention (what a peer is considering)','26','25'],['Concern','12','15'],['Peer reporting no experience','5','9'],['Own first-hand experience','2','1'],['Other','20','21']],widths=[8,3.5,3.5],note='A claim can cite sentences of more than one type.')
H3('5.2.5 Evidence at submission and unresolved questions')
P(f'At submission, 29 Year 2 and 28 Year 3 students cited at least one source they had read (Figure {nf()}, left). Handbook entries were cited by 27 and 25 students; peer messages by 9 and 12. Year 3 students cited more sources per decision: 19 of 30 cited two or more, against 10 of 30 in Year 2.')
FIGR('res_evidence_questions.png','Sources cited at submission (left) and topics of unresolved questions after submission (right).',16)
P('Committing did not mean that every question had been answered. In each cohort, 24 of 30 students reported an important question still open after submitting (Figure above, right). Workload and time were by far the most common topic (14 in each cohort), followed by difficulty (5) and assessment or grading (3 and 4). GPA-first students accounted for 13 of the 24 in Year 2 and 16 of the 24 in Year 3. Typical questions were “What is the weekly project workload for Software Design?” and “How does the workload of C02 compare to other courses?”—precisely the information the handbook does not provide.')
H3('5.2.6 Year 2 compared with Year 3')
P(f'Table {nt()} brings the year comparison together. With nearly identical openings and the same courses and network, the cohorts differed mainly in how they reached their decisions rather than in what they chose.')
T('Year 2 and Year 3 cohorts compared (natural condition)',['Measure','Year 2','Year 3'],[
 ['GPA-first students','18','21'],['Openings identical across cohorts','29 / 30','29 / 30'],['Final choice of Software Design','23','25'],
 ['Deviation from opening','1','1'],['GPA-first choosing highest estimated mark','16 / 18','18 / 21'],
 ['Submitted on Day 3 or later (of whom GPA-first)','4 (2)','7 (7)'],['Student messages / questions','38 / 9','59 / 25'],
 ['Students reading peer messages before submitting','9','12'],['Students citing two or more sources','10','19'],['Unresolved question after submitting','24','24']],widths=[8,3.5,3.5])
H3('5.2.7 Natural compared with independent condition')
P(f'Table {nt()} will report the paired comparison of the natural and independent conditions for each cohort. {PEND}')
T('Natural and independent conditions compared [pending]',['Measure','Y2 natural','Y2 independent','Y3 natural','Y3 independent'],[
 ['C01 / C02 / C03 / C04 final','3 / 23 / 1 / 3','[[pending]]','3 / 25 / 1 / 1','[[pending]]'],
 ['Deviation from opening','1','[[pending]]','1','[[pending]]'],
 ['Paired difference (natural vs independent)','[[pending]]','','[[pending]]',''],
 ['Exact McNemar p (deviation)','[[pending]]','','[[pending]]',''],
 ['Submitted Day 2 / 3 / 4 / 5','26 / 1 / 2 / 1','[[pending]]','23 / 1 / 2 / 4','[[pending]]'],
 ['Handbook consultations before submission','81','[[pending]]','80','[[pending]]'],
 ['Private reconsiderations before submission','3','[[pending]]','3','[[pending]]']],widths=[4.8,2.7,2.7,2.7,2.7])
P('[[Pending: figure of submission timing in the two conditions, and two to three sentences interpreting the paired differences.]]')
H3('5.2.8 Senior replies')
P(f'Table {nt()} will report, for the twelve students in each cohort who receive a reply, the courses submitted in the three arms. {PEND}')
T('Senior-reply arms for the twelve recipients [pending]',['Comparison','Year 2','Year 3'],[
 ['Deviation from opening: no reply / excerpts / excerpts + advice','[[pending]]','[[pending]]'],
 ['Excerpts vs no reply: new switches (exact McNemar p)','[[pending]]','[[pending]]'],
 ['Excerpts + advice vs no reply: new switches (p)','[[pending]]','[[pending]]'],
 ['Excerpts + advice vs excerpts: discordant pairs (p)','[[pending]]','[[pending]]'],
 ['GPA-first students among switchers','[[pending]]','[[pending]]'],
 ['Unresolved question: no reply / excerpts / advice','[[pending]]','[[pending]]']],widths=[9,3.3,3.3])
P('[[Pending: figure of switches by arm and year; table of the direction of changes; one illustrative trace.]]')
H3('5.2.9 Component analysis and robustness')
P(f'Table {nt()} will report the component analyses and the temperature repeats. {PEND}')
T('Component analysis and robustness [pending]',['Run','Year 2','Year 3'],[
 ['A1 – scheduled review replaced: paired differences vs full process','[[pending]]','[[pending]]'],
 ['A2 – no appraisal recall: paired differences vs full process','[[pending]]','[[pending]]'],
 ['Senior replies, five temperature-0.7 repeats: range of new switches','[[pending]]','[[pending]]'],
 ['Natural vs independent, three temperature-0.7 repeats: range of paired differences','[[pending]]','[[pending]]']],widths=[9,3.3,3.3])
H2('5.3 Analysis')
P('This section explains the results by reading individual traces. Each example is taken directly from the event record; quotations are the agent’s own output or the material it read.')
H3('5.3.1 Why most students kept their opening choice')
P('Three features of the traces explain the stability of choices. **First**, the openings were already aligned with the students’ priorities: for 28 of 30 students Software Design had the highest estimated mark, and its individual submissions and staggered deadlines suited students avoiding group work. **Second**, the information students obtained mostly confirmed what they already knew. Handbook entries restate the visible attributes on which the opening was based; many peer messages were questions or statements of what the sender was considering, which convey popularity but not new facts. **Third**, students were cautious appraisers: “uncertain” was the most frequent stance, and an uncertain claim does not change a belief. Information therefore refined judgments—28 students per cohort updated at least one belief before submitting—without overturning the ranking of courses.')
P('Relayed first-hand experiences were the exception. Although they made up a minority of the cited evidence, they changed a belief more often than any other type, because they offered concrete, course-specific detail of the kind the handbook lacks.')
H3('5.3.2 A relayed experience tips a decision: S11, Year 3')
P('S11 is a GPA-first student who opened with Interaction Research and named Software Design as the alternative, noting that its staggered deadlines might reduce workload risk and that past difficulty and the exam format still needed checking. On Day 0 S11 read the opening group post, several classmates’ questions, and three relayed experiences shared in the group—about pair work in Data Practice, about a partner review in Software Design, and about the Software Design rubric: “A Year 4 student told me about C02: The design rubric rewarded explaining one rejected option. The sample answer showed how much detail to give.” S11 consulted the handbook entries for all four courses and continued reading relayed experiences on Days 1 to 3.')
P('S11 kept its options open until an inbox window on Day 4 at 11:46, then submitted Software Design, explaining that it “has staggered deadlines which may reduce workload risk, and the design rubric rewards explaining rejected options”, and that “the workload risk in C02 seems more manageable based on peer feedback”. Both reasons can be traced to sentences S11 had read: the first to its own opening trade-off and the handbook, the second to the relayed rubric account. The case shows how a concrete first-hand detail about assessment can resolve a trade-off that the official description left open.')
H3('5.3.3 Reinterpreting “protecting GPA”: S01, Year 2')
P('S01 is a GPA-first student who opened with Data Practice, with Interaction Research as the alternative. On Day 0, S01 read the opening group post and then consulted the handbook entries for Data Practice, Interaction Research and Intelligent Systems. When submission opened on Day 2 at 09:00, S01 submitted Interaction Research, citing those three handbook entries and explaining: “While C01 has higher estimated marks, the structured assessment in C04 provides a clearer path to success, which is crucial for protecting my GPA.”')
P('The trace shows that a GPA-first goal does not reduce to choosing the highest estimated mark. S01 interpreted protecting GPA as choosing a course whose assessment structure looked predictable—an interpretation supported by official information alone. The same reasoning appears in the survey, where students reported that they would consider dropping a course with a high average if its assessment format did not suit them.')
H3('5.3.4 Accepting new information while keeping a choice: S02, Year 3')
P('S02, also GPA-first, opened with Software Design. At 11:19 on Day 0, S02 read a private message from S13 relaying a final-year student’s account that the Software Design rubric “rewarded explaining one rejected option, and the sample answer showed how much detail to give”, accepted the claim with high confidence and revised its judgment of the course’s assessment. S02 nevertheless waited, and on Day 4 submitted Software Design because it “has a higher estimated mark (75) compared to other options” and “includes structured assessments with written feedback”. Here new information changed a judgment about one dimension of a course without changing its rank—an illustration of why belief revision and choice change must be measured separately {{zafar}}.')
H3('5.3.5 Why Year 3 deliberated longer')
P('The year comparison points to the intensity of deliberation rather than its direction. Year 3 students, with more GPA-first members, sent more messages, asked nearly three times as many questions, cited more sources and more often delayed submission; every late Year 3 submitter was GPA-first. This pattern is consistent with the survey: students closer to postgraduate applications place more weight on predictable grades and appear to seek more reassurance before committing. Yet the openings and final distributions were almost identical, because the course that maximised estimated marks was the same for both cohorts.')
H2('5.4 Limitations of the evaluation')
P('The evaluation is paired and exhaustive within each cohort, but several boundaries apply. Each cohort is one network of 30 students generated from one seed, so counts describe this simulated population, and p-values describe how one-sided paired changes are rather than population-level significance. The evaluation measures whether the submitted course changes and which information was used; it does not assess whether the chosen course suits the student better, which would require outcome data such as grades or satisfaction. Relayed experiences and senior-reply excerpts were written for the study and emphasise workload and assessment information; different material could lead to different patterns. Finally, the classification of unresolved questions by topic is based on keywords in the students’ own wording.')
# ================= CHAPTER 6 =================
H1('Discussion')
H2('6.1 Interpretation')
P('**Information refines judgments more than it changes choices.** In both cohorts students consulted the handbook, read classmates’ messages and appraised dozens of claims, and almost all of them revised at least one judgment—yet 29 of 30 submitted their opening choice. This fits research showing that students update beliefs in response to information {{wiswall,zafar}} while also showing that updates on single attributes need not change the ranking of options. When the initial choice already satisfies a student’s dominant priority, as Software Design did for most GPA-first students, confirming information is easy to find and disconfirming information is scarce.')
P('**Concrete first-hand detail is the information that matters.** Among all evidence types, relayed first-hand experiences were the most likely to change a belief, and they supplied the reasons behind the most clearly traceable switch (S11). This agrees with the survey, in which senior students’ first-hand examples were named most often as the source that would prompt reconsideration, and with the literature on feedback and persuasion: information that is specific and connected to the receiver’s goals is processed more deeply {{petty,hattie}}. Generic peer messages—questions and statements of intention—mostly signalled popularity.')
P('**Year of study changes how students deliberate.** Year 3 students did not choose differently, but they communicated more, asked more questions, cited more sources and took longer, and the students who held their decision open were all GPA-first. Students facing postgraduate applications appear to compensate for higher stakes by searching harder, which matches the survey finding that GPA priority increases with year.')
P('**Students commit with open questions.** Four in five students submitted while still unsure about workload, difficulty or grading. Commitment under residual uncertainty is consistent with bounded rationality {{simon}}: students satisfice once the remaining questions cannot be answered from available sources. That the open questions concerned weekly workload—information neither the handbook nor most classmates could provide—identifies a specific information gap.')
P('[[Pending: two paragraphs interpreting the natural–independent comparison (RQ1) and the senior-reply comparison (RQ3) once the runs complete.]]')
H2('6.2 Contribution and significance')
P('Methodologically, the dissertation shows how an LLM-based multi-agent simulation can be built so that every claim about influence is checkable: delivery, reading, appraisal, submission and cited evidence are separate events, compared conditions provably share their starting point, and each student’s reasoning is stored together with the sentences it relies on. This allows distinctions rarely available in field data—between receiving and reading a message, between revising a judgment and changing a choice, and between a source that was available and one that was actually used {{manski}}. It also responds to calls for LLM simulations that are grounded in data on real populations and transparent about their mechanisms {{argyle,dillion}}.')
P('Substantively, the study identifies what students seek and use when choosing electives: workload and its distribution over the term, the predictability of marking, and concrete first-hand detail from students who have taken a course.')
H3('6.2.1 Insights for teachers and course design')
P('The results give module leaders and teaching staff concrete guidance on course information. **First**, they show what students want to know before they commit: questions and unresolved concerns centred on weekly workload, when it peaks and how predictably work is marked—the items the course cards marked as unknown. **Second**, they show which information changes a judgment: general descriptions confirmed existing impressions, whereas concrete detail about rubrics, exemplar answers and time spent changed beliefs. **Third**, the Software Design case shows how a course with a visible advantage (individual work, high expected marks) can attract students before its demands are understood.')
P('Module descriptions could therefore state typical weekly hours and when workload peaks, show marking rubrics and exemplar work, and explain when and how feedback is returned. Available before selection opens, such information would let students match courses to their constraints from official sources rather than depending on whom they happen to ask. Because the framework records which items each student read and how each changed their judgments, it can also serve as a low-cost testbed: a revised course description can be run through the same synthetic cohorts to see which questions it answers and whether it changes students’ reasoning before it is published.')
H3('6.2.2 Implications for the university and for XJTLU')
P('At institutional level the results suggest three levers. **Timing:** information mattered most during the deliberation period, before submission opened, so information sessions, peer mentoring and advising are most useful between the publication of electives and the opening of selection. **Targeting:** GPA-oriented students—52 of 74 respondents and a higher share in Year 3—deliberated longest and cared most about predictable grading, which suggests publishing grade distributions together with assessment rubrics and offering year-specific guidance for students approaching postgraduate applications. **Access:** first-hand experiences were influential but held by few students; structured channels such as moderated question-and-answer sessions with students who have completed a module can make this information available to everyone.')
P('These implications are particularly relevant to XJTLU. Most questionnaire respondents were XJTLU students, so the priorities built into the cohorts—the weight on GPA for postgraduate applications, reliance on official module descriptions and on students who have taken a module, and the importance of assessment format and workload—reflect the XJTLU context most closely. The findings can inform how XJTLU presents elective information in module specifications and on its learning platforms, how it schedules elective guidance for Year 2 and Year 3, and how it organises peer mentoring around module selection. The framework could also be configured with XJTLU’s real module specifications and selection calendar and validated against anonymised enrolment data, giving the university a tool for examining how changes to course information or advising may affect students’ decision processes.')
H2('6.3 Ethical, social and environmental implications')
P('**Ethical.** Simulated students are not real students; their behaviour reflects both the survey-informed design and the tendencies of the language model {{santurkar}}. The results should not be used to make decisions about individual students or to rank real modules. The finding that concrete first-hand accounts shift judgments also carries a responsibility: any system that delivers advice, human or automated, can steer students away from interests they value. Practical applications should keep students’ own goals visible and present advice as one input among several.')
P('**Social.** First-hand experiences were held by twelve students per cohort and reached others mainly through the student group. In real settings, students without access to such networks—first-generation students, transfer students or those with few contacts—may decide with less information. Making first-hand information available through official channels would reduce this inequality.')
P('**Environmental.** All inference used a single quantised 14-billion-parameter model on existing university GPUs, avoiding the larger footprint of frontier-scale models and external data centres. A natural run required about two GPU-hours; stored responses allow results to be re-verified by replay without repeating inference.')
H2('6.4 Threats to validity')
P('**Internal validity.** Paired runs start from hash-verified common states, use temperature 0 and differ only in the manipulated factor, which rules out differences in starting conditions or sampling noise as explanations for paired differences. Some behaviour may reflect the model’s sensitivity to the wording of its context; this is mitigated by requiring explicit reasons and cited evidence and by the evidence gate, and examined further by the temperature repeats.')
P('**Construct validity.** Changes of choice are measured directly from submissions and complemented by process measures, but internal states are inferred from generated text and structured appraisals. Estimated marks and the GPA-first goal operationalise survey statements in simplified form.')
P('**External validity.** Each cohort is one synthetic population of 30 students in one network, with four synthetic courses and one language model. Survey marginals inform the profiles but not the joint distribution of traits within real students, and the survey sample—74 responses, mostly from XJTLU, of which 36 reported Year 2 or Year 3—is modest. The magnitudes should be read as properties of this setting; the qualitative pattern—extensive information use, refinement rather than reversal of choices, the influence of concrete first-hand detail and longer deliberation among Year 3 GPA-first students—is the result intended to transfer, most directly to XJTLU.')
P('**Conclusion validity.** With 30 paired agents per cohort, exact tests detect only strongly one-sided changes. Replicating the design across further seeds, networks and models would allow the variability of the effects to be estimated directly.')
# ================= CHAPTER 7 =================
H1('Conclusions and Future Work')
H2('7.1 Conclusions')
P('This dissertation asked how peer communication, senior-student advice and year of study shape the process by which undergraduates form, revise and commit to an elective choice. A survey of 74 students, mostly at XJTLU, was used to construct Year 2 and Year 3 synthetic cohorts, and an event-driven multi-agent simulation recorded every step of their decisions.')
B(['**RQ1.** [[Pending: answer from the natural–independent comparison.]] In the natural condition itself, students drew on the handbook and on classmates extensively but refined rather than reversed their choices: 29 of 30 in each cohort submitted their opening choice.',
   '**RQ2.** Year 3 students, with more GPA-first members, chose almost exactly as Year 2 students did but deliberated more intensively: they sent more messages (59 vs 38), asked more questions (25 vs 9), cited more sources and more often delayed submission, and all seven late Year 3 submitters were GPA-first.',
   '**RQ3.** [[Pending: answer from the senior-reply comparison for the twelve recipients per cohort.]]',
   '**RQ4.** Relayed first-hand experiences spread through the student group and were the evidence most likely to change a belief; they supplied the reasons for the clearest traceable switch. [[Pending: effect of removing scheduled review and appraisal recall.]]'])
P('Across the comparisons, the study shows that what changes a decision is not the availability of information in general, but concrete detail that connects a course’s demands to a student’s own goal—and that students still commit with questions about workload unanswered.')
H2('7.2 Reflection on the research process')
P('Grounding the simulation in a questionnaire proved valuable: it supplied defensible proportions for network size, sharing and GPA priority, and it made the year comparison meaningful by fixing the GPA-first share of each cohort from data rather than assumption. Separating delivery, reading, appraisal and submission from the outset made it possible to answer “did the student actually use this?” for every case, and the hash-checked pairing of runs made comparisons straightforward to defend.')
P('Two decisions shaped the study most. Using an open-weights model on university GPUs kept every run reproducible and auditable, at the cost of working with a mid-sized model. Designing the course set around a realistic tension—a high-mark course with less visible demands—made the information question concrete. If the project were repeated, I would collect year of study and major for all respondents in a form that supports joint distributions, so that profile traits could be sampled jointly, and I would plan the full sequence of experiments, including component analyses and repeats, at the start so that all runs share one schedule.')
H2('7.3 Future work')
B(['**Replication across networks and seeds.** Running the paired design on several independently generated networks and seeds would show how consistently the observed patterns recur and allow their variability to be estimated.',
   '**Real module information.** Configuring the courses with real XJTLU module specifications and selection calendars, and comparing simulated choices with anonymised enrolment patterns, would test the external validity of the cohorts.',
   '**Course-description experiments.** Using the cohorts to compare alternative module descriptions—with and without weekly-hour estimates, rubrics or exemplar work—would directly test the guidance proposed for teaching staff in Section 6.2.1.',
   '**Outcome follow-up.** Extending the simulation beyond enrolment to the first weeks of a course would link decision processes to satisfaction and to the reconsideration triggers reported in the survey.',
   '**Model comparison.** Repeating the design with other open-weights models would establish which findings depend on the particular model.'])
# ================= REFERENCES =================
REF={
'ting':'D. H. Ting and C. K. C. Lee, “Understanding students’ choice of electives and its implications,” __Studies in Higher Education__, vol. 37, no. 3, pp. 309–325, 2012.',
'babad':'E. Babad and A. Tayeb, “Experimental analysis of students’ course selection,” __British Journal of Educational Psychology__, vol. 73, no. 3, pp. 373–393, 2003.',
'wiswall':'M. Wiswall and B. Zafar, “Determinants of college major choice: Identification using an information experiment,” __Review of Economic Studies__, vol. 82, no. 2, pp. 791–824, 2015.',
'zafar':'B. Zafar, “How do college students form expectations?,” __Journal of Labor Economics__, vol. 29, no. 2, pp. 301–348, 2011.',
'manski':'C. F. Manski, “Identification of endogenous social effects: The reflection problem,” __Review of Economic Studies__, vol. 60, no. 3, pp. 531–542, 1993.',
'sacerdote':'B. Sacerdote, “Peer effects with random assignment: Results for Dartmouth roommates,” __Quarterly Journal of Economics__, vol. 116, no. 2, pp. 681–704, 2001.',
'degiorgi':'G. De Giorgi, M. Pellizzari, and S. Redaelli, “Identification of social interactions through partially overlapping peer groups,” __American Economic Journal: Applied Economics__, vol. 2, no. 2, pp. 241–275, 2010.',
'park2023':'J. S. Park, J. C. O’Brien, C. J. Cai, M. R. Morris, P. Liang, and M. S. Bernstein, “Generative agents: Interactive simulacra of human behavior,” in __Proc. 36th Annu. ACM Symp. User Interface Software and Technology (UIST ’23)__, San Francisco, CA, USA, 2023.',
'park2022':'J. S. Park, L. Popowski, C. J. Cai, M. R. Morris, P. Liang, and M. S. Bernstein, “Social simulacra: Creating populated prototypes for social computing systems,” in __Proc. 35th Annu. ACM Symp. User Interface Software and Technology (UIST ’22)__, Bend, OR, USA, 2022.',
'argyle':'L. P. Argyle, E. C. Busby, N. Fulda, J. R. Gubler, C. Rytting, and D. Wingate, “Out of one, many: Using language models to simulate human samples,” __Political Analysis__, vol. 31, no. 3, pp. 337–351, 2023.',
'qwen':'Qwen Team, “Qwen3 technical report,” arXiv:2505.09388, 2025.',
'kwon':'W. Kwon et al., “Efficient memory management for large language model serving with PagedAttention,” in __Proc. 29th ACM Symp. Operating Systems Principles (SOSP ’23)__, Koblenz, Germany, 2023, pp. 611–626.',
'arcidiacono':'P. Arcidiacono, “Ability sorting and the returns to college major,” __Journal of Econometrics__, vol. 121, no. 1–2, pp. 343–375, 2004.',
'simon':'H. A. Simon, “A behavioral model of rational choice,” __Quarterly Journal of Economics__, vol. 69, no. 1, pp. 99–118, 1955.',
'payne':'J. W. Payne, J. R. Bettman, and E. J. Johnson, __The Adaptive Decision Maker__. Cambridge, U.K.: Cambridge University Press, 1993.',
'tversky':'A. Tversky and D. Kahneman, “Judgment under uncertainty: Heuristics and biases,” __Science__, vol. 185, no. 4157, pp. 1124–1131, 1974.',
'granovetter':'M. S. Granovetter, “The strength of weak ties,” __American Journal of Sociology__, vol. 78, no. 6, pp. 1360–1380, 1973.',
'petty':'R. E. Petty and J. T. Cacioppo, “The elaboration likelihood model of persuasion,” __Advances in Experimental Social Psychology__, vol. 19, pp. 123–205, 1986.',
'hattie':'J. Hattie and H. Timperley, “The power of feedback,” __Review of Educational Research__, vol. 77, no. 1, pp. 81–112, 2007.',
'omahony':'M. P. O’Mahony and B. Smyth, “A recommender system for on-line course enrolment: An initial study,” in __Proc. ACM Conf. Recommender Systems (RecSys ’07)__, Minneapolis, MN, USA, 2007, pp. 133–136.',
'epstein':'J. M. Epstein and R. Axtell, __Growing Artificial Societies: Social Science from the Bottom Up__. Washington, DC, USA: Brookings Institution Press, 1996.',
'bonabeau':'E. Bonabeau, “Agent-based modeling: Methods and techniques for simulating human systems,” __Proceedings of the National Academy of Sciences__, vol. 99, suppl. 3, pp. 7280–7287, 2002.',
'aher':'G. V. Aher, R. I. Arriaga, and A. T. Kalai, “Using large language models to simulate multiple humans and replicate human subject studies,” in __Proc. 40th Int. Conf. Machine Learning (ICML)__, Honolulu, HI, USA, 2023.',
'horton':'J. J. Horton, “Large language models as simulated economic agents: What can we learn from homo silicus?,” National Bureau of Economic Research, Cambridge, MA, USA, Working Paper 31122, 2023.',
'gao':'C. Gao et al., “S3: Social-network simulation system with large language model-empowered agents,” arXiv:2307.14984, 2023.',
'chuang':'Y.-S. Chuang et al., “Simulating opinion dynamics with networks of LLM-based agents,” in __Findings of the Association for Computational Linguistics: NAACL 2024__, Mexico City, Mexico, 2024, pp. 3326–3346.',
'wang':'L. Wang et al., “A survey on large language model based autonomous agents,” __Frontiers of Computer Science__, vol. 18, no. 6, Art. no. 186345, 2024.',
'dillion':'D. Dillion, N. Tandon, Y. Gu, and K. Gray, “Can AI language models replace human participants?,” __Trends in Cognitive Sciences__, vol. 27, no. 7, pp. 597–600, 2023.',
'santurkar':'S. Santurkar, E. Durmus, F. Ladhak, C. Lee, P. Liang, and T. Hashimoto, “Whose opinions do language models reflect?,” in __Proc. 40th Int. Conf. Machine Learning (ICML)__, Honolulu, HI, USA, 2023.',
'awq':'J. Lin et al., “AWQ: Activation-aware weight quantization for on-device LLM compression and acceleration,” in __Proc. Machine Learning and Systems (MLSys)__, Santa Clara, CA, USA, 2024.',
'mcnemar':'Q. McNemar, “Note on the sampling error of the difference between correlated proportions or percentages,” __Psychometrika__, vol. 12, no. 2, pp. 153–157, 1947.'}
FH('REFERENCES CITED')
for k in ORDER:
    p=d.add_paragraph(style='Body Text'); p.paragraph_format.first_line_indent=Cm(-0.9); p.paragraph_format.left_indent=Cm(0.9)
    runs(p,f'[{REFS[k]}]\t'+REF[k])
unused=[k for k in REF if k not in REFS]; print('unused refs',unused)
# ================= APPENDICES =================
FH('APPENDICES')
d.add_paragraph('Appendix A  Questionnaire items',style='Sub Heading')
T('Questionnaire structure',['Items','Content','Format'],[
 ['Q1–Q2','Year of study; major','Single choice; open text'],['Q3','Main academic or career goals','Up to two choices'],['Q4','Past experience of choosing between electives','Single choice'],
 ['Q5','Four most important factors in elective choice','Up to four of ten'],['Q6','Six trade-off statements (interest, career, assessment, teaching, GPA, friends)','Five-point agreement'],
 ['Q7','Information channels used','Multiple choice'],['Q8','Trust in seven information sources','Five-point scale'],['Q9','Number of peers consulted','Single choice'],
 ['Q10','Sharing of useful course information','Single choice'],['Q11','Source most likely to prompt reconsideration','Single choice'],['Q12','First-week triggers for changing course','Two choices'],
 ['Q13–Q16','Rank three electives, read six peer comments, rank again with reasons','Ranking; open text']],widths=[2,9.5,4])
d.add_paragraph('Appendix B  Example of a schema-constrained submission',style='Sub Heading')
P('The response below is S01’s submission in the Year 2 natural condition (Section 5.3.3). The schema restricts the course to the eligible options, requires a reason and allows up to four read sources to be cited.')
for line in ['{','  "action": "submit",','  "course": "C04",','  "evidence_used": ["handbook-C04", "handbook-C01", "handbook-C03"],','  "reason": "C04 has a more defined assessment structure with a case report and presentation, which aligns with my interests in data analysis and interaction research. While C01 has higher estimated marks, the structured assessment in C04 provides a clearer path to success, which is crucial for protecting my GPA."','}']:
    p=d.add_paragraph(line,style='Code')
d.add_paragraph('Appendix C  Run configuration',style='Sub Heading')
T('Configuration shared by all runs',['Setting','Value'],[
 ['Model','Qwen3-14B-AWQ, fixed revision 31c69efc…, served by vLLM'],['Sampling','Temperature 0; context 8,192 tokens; appraisal output limit 4,096 tokens'],
 ['Seed','42 (profiles, network, schedules, reply-slot draw)'],['Students per cohort','30; Year 2 cohort 18 GPA-first; Year 3 cohort 21 GPA-first'],
 ['Window','Day 0 09:00 – Day 5 17:00; submission opens Day 2 09:00'],['Action budget','10 regular autonomous actions per student'],
 ['Encounters','Baseline 0.25 per student-day; time-overlap required'],['Appraisal','Up to 3 claims per item; 1–4 sentence IDs per claim; evidence gate on'],
 ['Relayed experiences','12 holders per cohort; one sharing opportunity each'],['Senior replies','12 recipients drawn at random per cohort; three arms'],
 ['Hardware','One NVIDIA RTX 3090 (24 GiB) per job; Slurm scheduling']],widths=[4,11.5])
print('tables',CNT)
st=d.settings.element
uf=OxmlElement('w:updateFields'); uf.set(qn('w:val'),'true'); st.append(uf)
d.save('/home/user/multia/thesis/PSP409_MSc_Thesis_Course_Choice_MAS.docx'); print('saved')
