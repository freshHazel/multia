import json, sys
sys.path.insert(0,'/tmp/claude-0/s/918753236982/scratchpad/virt')
from vlib import *
import vlib
d=setup('en'); vlib.d=d
o=json.load(open(VD+'vstats.json')); Pm=o['params']
N2,N3=o['2']['natural'],o['3']['natural']; I2,I3=o['2']['independent'],o['3']['independent']
A12,A13,A22,A23=o['2']['A1'],o['3']['A1'],o['2']['A2'],o['3']['A2']; S2,S3=o['2']['senior'],o['3']['senior']
TB='/tmp/claude-0/s/918753236982/scratchpad/work/tbuild.py'
def j(l): return ' / '.join(str(x) for x in l)
ev=lambda R,k:R['events'].get(k,0)
G2=Pm['gpa_first'].get('2',Pm['gpa_first'].get(2)); G3=Pm['gpa_first'].get('3',Pm['gpa_first'].get(3))
NM={'C01':'Data Practice','C02':'Software Design','C03':'Intelligent Systems','C04':'Interaction Research'}
KN={'gpa':'GPA-first','interest':'Interest-led','practical':'Other practical'}
from collections import Counter
deg2=Counter(len(v) for v in o['2']['friends'].values()); ties=sum(len(v) for v in o['2']['friends'].values())
# ================= COVER =================
for _ in range(3): d.add_paragraph()
p=d.add_paragraph(); p.alignment=WD_ALIGN_PARAGRAPH.CENTER; r=p.add_run('A Virtual-Data Simulation of University Students’ Course Selection Decision Processes'); r.bold=True; r.font.size=Pt(20)
p=d.add_paragraph(); p.alignment=WD_ALIGN_PARAGRAPH.CENTER; r=p.add_run('Peer communication, senior-student advice and year of study in a parametric virtual-data model'); r.italic=True; r.font.size=Pt(12.5)
d.add_paragraph()
notice_box(['**VIRTUAL DATA — FOR TEACHING USE ONLY**',
 'All results in this document are virtual. They were produced by a parametric virtual-data generator written for teaching (Chapter 4 and Appendix A), not by observing real students and not by running language-model agents. The questionnaire summarised in Section 3.2.1 is the only empirical input; it was used to set generator parameters. Numbers in this document must not be cited as empirical findings.',
 f'Generator: seed {Pm["seed"]}; two cohorts of {Pm["n"]} virtual students; all parameters are listed in Appendix A and all per-student records in Appendices B–D.'])
d.add_page_break()
# ================= ABSTRACT =================
H1('Abstract')
P(f'An enrolment record shows only the course a student submitted, not how the choice was formed. This document uses a parametric virtual-data generator to illustrate how such a decision process can be studied. Seventy-four questionnaire responses set the generator’s parameters, including the share of students who prioritise a secure grade when GPA matters ({G2} of 30 virtual students in a Year 2 cohort and {G3} of 30 in a Year 3 cohort). Each virtual student has a profile, a memory of course beliefs and items read, two reflection mechanisms and a decision rule. Three paired comparisons are generated on the same students: natural communication versus independent decision-making, Year 2 versus Year 3, and no reply versus past-student excerpts versus excerpts with personalised senior advice for twelve randomly drawn students; two component analyses remove scheduled review and recall.')
P(f'In the virtual data, Software Design was the opening choice of {N2["opening"][1]} (Year 2) and {N3["opening"][1]} (Year 3) students and the final choice of {N2["final"][1]} and {N3["final"][1]}; {len(N2["dev"])} students in each cohort departed from their opening choice after reading relayed experiences about workload. Without peers, the same students reached almost the same courses—{len(I2["paired"])} paired difference per cohort—but none learned anything about workload. Year 3 students sent more messages ({ev(N3,"sent")} against {ev(N2,"sent")}) and every late submitter was GPA-first. Past-student excerpts alone changed no recipient’s course, whereas excerpts with personalised advice changed {len(S2["diff_ad_nr"])} (Year 2) and {len(S3["diff_ad_nr"])} (Year 3) of twelve, all from Software Design to Interaction Research. Removing reflection changed single choices by keeping read information out of the decision. The example shows how paired virtual conditions, traceable mechanisms and explicit denominators make a decision process analysable.')
P('**Keywords:** course selection; virtual data; agent-based simulation; peer influence; personalised advice; memory and reflection; teaching example')
d.add_page_break()
H1('Table of Contents'); toc('Right-click and choose “Update Field” to build the table of contents.'); d.add_page_break()
# ================= CHAPTER 1 =================
H1('Chapter 1. Introduction')
P('Every term, undergraduates decide which elective courses to take. In a registration system the decision appears as a single course code, but the process that produces it is rarely simple. A student may begin with a provisional favourite, read the official module description, ask a friend who took the course last year, hear that the workload is heavier than expected, and still submit the original choice—now for different reasons. Another student may change course after a single piece of information. Two identical enrolment records can therefore conceal very different decision paths, and the information that matters most to teachers—what students wanted to know, which sources they used and what finally tipped the balance—leaves no trace.')
P('Research on elective and major choice shows that students weigh interest, career relevance, difficulty and expected grades, and that information about courses shifts their expectations and choices {{ting,babad,wiswall,zafar}}. Peer effects in education are well documented but notoriously hard to identify, because students who talk to each other are rarely comparable with those who do not {{manski,sacerdote,degiorgi}}. Agent-based models offer a controlled alternative: individuals follow explicit rules, and the analyst observes how individual behaviour produces aggregate patterns {{epstein,bonabeau}}.')
P('This document builds a small agent-based **virtual-data generator** for course choice and uses it as a worked example of how a decision process can be designed, measured, analysed and reported. Every virtual student has a profile, a memory, reflection mechanisms, communication channels and a decision rule, and every event is recorded. Because the generator is deterministic for a given seed, the same virtual student can be re-run with exactly one condition changed. The purpose is methodological and pedagogical: the numbers illustrate how an analysis is structured, not how real students behave.')
H2('1.1 Scope')
P('The example concerns undergraduates choosing one of four synthetic electives within a fixed registration window. Three stages are represented: forming a provisional preference; seeking and interpreting information from a handbook, from peers and from senior students; and committing to a course. Two virtual cohorts of 30 students—Year 2 and Year 3—are generated with parameters informed by a 74-response questionnaire, most of whose respondents were students at Xi’an Jiaotong-Liverpool University (XJTLU).')
P('The document does not predict the behaviour of a real cohort, evaluate real courses or measure learning outcomes. All results are generated by the model, and every result is reported together with the mechanism that produced it.')
H2('1.2 Problem statement')
P('Enrolment data record **what** students choose but not **how** they come to choose it, and in the field the same student cannot be observed under different information conditions. Three features of the problem make a simulation approach useful for teaching. First, **outcome records hide process**: a piece of information that changes a student’s beliefs without changing the course leaves no trace. Second, **peer and advice effects are confounded in the field**: students who seek advice differ from those who do not. Third, **priorities differ by stage of study**: in the questionnaire, agreement that a secure grade should be prioritised when GPA matters was higher among Year 3 respondents (15 of 21) than among Year 2 respondents (9 of 15).')
P('A virtual-data generator addresses all three features within the model: every belief, message and decision is recorded; the same virtual student can be run under different conditions; and cohorts can differ in exactly one parameter.')
H2('1.3 Research question and objectives')
P('Within the virtual model, the guiding question is: **how do peer communication, senior-student advice and year of study shape the process by which students form, revise and commit to an elective choice?** It is divided into four sub-questions:')
B(['**RQ1 (natural vs independent).** Starting from the same opening preference, how do information, timing and final choice differ when the same virtual students can or cannot communicate?',
   f'**RQ2 (Year 2 vs Year 3).** How do cohorts with {G2} and {G3} GPA-first students differ in openings, deliberation and final choices?',
   '**RQ3 (senior advice).** For twelve randomly drawn recipients, how do no reply, past-student excerpts and excerpts with personalised advice change the course submitted?',
   '**RQ4 (memory and reflection).** How do scheduled private review and recall of updated beliefs carry information into the decision?'])
P('Five objectives follow: **(O1)** set generator parameters from questionnaire data; **(O2)** implement a transparent generator with profile, memory, reflection, communication and decision components; **(O3)** generate paired natural/independent, year, senior-reply and component conditions; **(O4)** analyse outcomes and processes with explicit denominators and individual traces; and **(O5)** demonstrate how such results are reported and interpreted.')
H2('1.4 Approach')
P(f'Figure {nf()} summarises the approach. Questionnaire aggregates define the generator’s parameters; the generator produces virtual students and their decision traces under each condition from fixed seeds; and the analysis compares the same students across conditions.')
FIGR('framework.png','Approach: from questionnaire to virtual-data generator, paired virtual conditions and analysis.')
P('Each cohort is first generated in a natural condition. The same students, with the same profiles and opening choices, are then run in an independent condition without peer exchange, in a senior-reply stage with three arms for twelve recipients, and in two component analyses that remove one reflection mechanism at a time. Because every comparison involves the same virtual students, all comparisons are paired.')
H2('1.5 Contribution and outcomes')
B(['A documented, reproducible **virtual-data generator** for course choice with five components—profile, memory, reflection, communication and decision—whose every parameter is listed.',
   '**A worked example of paired comparisons**—natural vs independent, Year 2 vs Year 3, three senior-reply arms and two component analyses—reported with tables, figures and individual traces.',
   '**A template for analysis** that distinguishes deviation from the opening choice, paired differences between conditions and new switches, and that separates belief revision from choice change.',
   '**Teaching material**: per-student records (Appendices B–D) and generator pseudocode (Appendix E) that allow students to trace every number back to a mechanism and to experiment with parameters.'])
H2('1.6 Outline of the document')
P('Chapter 2 reviews research on course choice, information and expectations, peer influence, advice and simulation. Chapter 3 describes the research design, the questionnaire, the generator, the measures and the ethical and feasibility considerations. Chapter 4 presents the generator’s requirements, design and implementation. Chapter 5 reports the virtual results and analyses individual traces. Chapter 6 discusses the results and their use in teaching. Chapter 7 concludes and proposes further exercises.')
# ================= CHAPTER 2 =================
H1('Chapter 2. Literature Review')
P('This chapter reviews five bodies of work: studies of how students choose courses; research on information, uncertainty and expectations; peer effects and social networks; advice, feedback and source credibility; and agent-based and LLM-based simulation. It then compares methods and explains why a transparent virtual-data generator suits a teaching example.')
exec(extract(TB,"H2('2.1 Related work')","H2('2.2 Critical analysis and research gap')"))
H2('2.2 Critical analysis and research gap')
P(f'Table {nt()} compares the main methods against four requirements of a teaching example about decision processes: whether the process is observable, whether the same student can be compared across conditions, whether every number can be traced to an explicit mechanism, and whether the population is grounded in data about students.')
T('Comparison of methods for studying and teaching course-choice processes',['Approach','Process observable','Same-student counterfactual','Traceable mechanism','Grounded in student data'],[
 ['Surveys and interviews {{ting}}','Self-reported','No','No','Yes'],['Choice and information experiments {{babad,wiswall}}','Partly','Partly','Partly','Yes'],
 ['Observational peer-effects studies {{sacerdote,degiorgi}}','No','No','No','Yes'],['LLM agent simulations {{park2023,gao,chuang}}','Yes','Possible','Partly (opaque model)','Rarely'],
 ['Rule-based agent models {{epstein,bonabeau}}','Yes','Yes','Yes','Sometimes'],['This example (virtual-data generator)','Yes, event-level','Yes, paired runs','Yes, every rule listed','Yes, survey-set parameters']],widths=[4.6,2.6,2.8,2.8,2.8])
P('Empirical studies establish which attributes students value but rarely observe how a particular piece of information enters a particular decision. Observational peer-effect studies face selection and the reflection problem {{manski}}. LLM-based simulations represent natural-language information but are harder to inspect and may reflect particular viewpoints {{dillion,santurkar}}. For teaching how a decision process can be analysed, a transparent rule-based generator has a decisive advantage: every rule is visible, every number can be traced to a mechanism, and conditions can be varied one at a time. This document therefore uses a parametric generator, grounds its parameters in survey data and makes no empirical claim.')
# ================= CHAPTER 3 =================
H1('Chapter 3. Research Methodology')
H2('3.1 Research design')
P('The design has two phases. **Phase 1** is a cross-sectional questionnaire that establishes what students value, whom they consult and trust, how they share information and how GPA priority varies by year. **Phase 2** is a virtual experiment in which the generator produces paired conditions for the same virtual students. The unit of comparison is the virtual student, whose profile, contacts, estimated marks and opening choice are held constant across conditions.')
P(f'Four factors are varied (Table {nt()}).')
T('Virtual conditions',['Factor','Levels','Held constant','RQ'],[
 ['Communication','Natural (questions to contacts, relayed experiences in the group) vs independent (no peer exchange)','Profiles, openings, priors, deadline','RQ1'],
 ['Year of study',f'Year 2 ({G2} GPA-first) vs Year 3 ({G3} GPA-first)','Courses, marks, contacts, seed','RQ2'],
 ['Senior reply','No reply vs past-student excerpts vs excerpts + personalised advice, for 12 random recipients','Pre-submission state','RQ3'],
 ['Reflection components','Full model vs A1 (no scheduled review) vs A2 (no recall of updated beliefs)','All other settings','RQ4']],widths=[3,6.4,4.6,1.2])
P('For each cohort the generator therefore produces a natural run, an independent run, a senior-reply run (three arms for each of the twelve recipients) and two component runs, all from the same seed.')
H2('3.2 Methods and justification')
qs=extract(TB,"H3('3.2.1 Questionnaire')","H3('3.2.2 Synthetic cohorts')")
qs=qs.replace("In the simulation, this finding motivated three design elements: relayed first-hand experiences that twelve students per cohort can share, a senior-reply stage, and an evidence classification that separates first-hand or relayed experience from questions and statements of intention.","In the generator, this finding motivated two design elements: relayed experiences that twelve students per cohort can share, and a senior-reply stage.")
exec(qs)
H3('3.2.2 Why a virtual-data generator')
P('Three alternatives were considered for producing the data of this example: a further survey, an LLM-based agent simulation, and a rule-based virtual-data generator. A survey cannot observe the same student under different conditions. An LLM-based simulation produces rich text but its behaviour cannot be fully traced to explicit rules, which makes it less suitable for showing students why a number comes out as it does. A rule-based generator makes every mechanism explicit, runs in seconds and can be re-run after any parameter change; it was therefore chosen. Its simplicity is a feature for teaching rather than a claim about real decision-making.')
H3('3.2.3 Virtual cohorts')
P(f'Each cohort has {Pm["n"]} virtual students (S01–S30). Following the questionnaire, {Pm["interest_led"]} students are interest-led and GPA-first students are drawn from the remainder: {G2} in Year 2 (9/15 × 30) and {G3} in Year 3 (15/21 × 30); the others have practical priorities such as workload. Base traits—weights, estimated marks, openness, interest topic and contacts—are generated from the seed and shared by both cohorts, so the cohorts differ only in the GPA-first assignment and two year-specific deliberation parameters. Table {nt()} summarises the composition.')
T('Composition of the two virtual cohorts',['Attribute','Year 2','Year 3'],[
 ['Students','30','30'],['Interest-led',o['2']['kinds'].get('interest'),o['3']['kinds'].get('interest')],['GPA-first',o['2']['kinds'].get('gpa'),o['3']['kinds'].get('gpa')],['Other practical priority',o['2']['kinds'].get('practical'),o['3']['kinds'].get('practical')],
 ['Directed contact ties (both cohorts)',ties,ties],['Students with no contacts',deg2.get(0,0),deg2.get(0,0)],['Holders of a relayed experience',len(o['2']['holders']),len(o['3']['holders'])],
 ['Course with highest estimated mark: Software Design',sum(1 for s in N2['students'] if s['top_mark']=='C02'),sum(1 for s in N3['students'] if s['top_mark']=='C02')]],widths=[9,3.3,3.3])
H3('3.2.4 Measures')
P(f'Outcome and process measures are defined in Table {nt()}. Process events are counted before each student’s own submission unless stated otherwise.')
T('Outcome and process measures',['Measure','Definition'],[
 ['Submitted course','The course in the student’s locking submission'],['Deviation from opening','Submitted course differs from the opening choice'],['Paired difference','The same student submits different courses in two conditions'],
 ['New switch','Keeps the opening choice in the baseline arm but submits another course in the treatment arm'],['Submission day','Day of the locking submission (Day 2–5)'],
 ['Exposure','Handbook consultations, messages sent, items read'],['Appraisal','Items appraised, by stance (accept, partly accept, uncertain, reject)'],['Belief update','An accepted or partly accepted item moves a belief towards the true value'],
 ['Cited sources','Read items about the chosen course (0–4)'],['Unresolved question','The student has read nothing about the chosen course’s workload when submitting']],widths=[4,11.5])
H3('3.2.5 Analysis')
P('All comparisons are paired by student identifier. For binary outcomes under two conditions, the exact McNemar test {{mcnemar}} is applied to discordant pairs. Because one generated network and one seed are used, p-values describe how one-sided the paired changes are within the virtual population. Counts are always reported with their denominators, and individual traces are used to explain how aggregate counts arise.')
H2('3.3 Ethical, legal and risk considerations')
P('**Human participants.** Only the questionnaire involved people. Responses were anonymous and are used in aggregate form to set parameters; no individual response is reproduced, and no virtual student corresponds to a real respondent. [[Author to add ethics approval and consent details for the questionnaire.]]')
P('**Virtual data.** All other data are virtual. The principal risk of a virtual-data example is that its numbers are mistaken for empirical findings. This is mitigated by the cover notice, the running header on every page, the methods description, the parameter appendix and the per-student appendices, which make the virtual origin of every number explicit.')
P('**Legal and licensing.** The generator, analysis and figure scripts are original code written in Python with open-source libraries; no third-party data or services are used.')
H2('3.4 Feasibility and limitations')
P('The generator runs in seconds on a laptop, so every table and figure can be regenerated during a class. Its rules are deliberately simple: beliefs cover only workload and predictability of marking; communication is reduced to questions and relayed experiences; appraisal is a probabilistic stance; and decisions follow a utility margin. Results depend on parameter choices (Appendix A) and say nothing about real students. Chapter 7 proposes exercises in which students vary these parameters.')
# ================= CHAPTER 4 =================
H1('Chapter 4. Design and Implementation')
H2('4.1 Requirements and design goals')
P(f'The requirements in Table {nt()} follow from the purpose of a teaching example: every number must be traceable, and every comparison must be paired.')
T('Requirements of the generator',['ID','Requirement','Rationale'],[
 ['R1','Each virtual student has a private profile, memory and decision rule','Individual-level analysis'],['R2','Reading, appraisal, review and submission are separate recorded events','Separate exposure, interpretation and commitment'],
 ['R3','Paired conditions share profiles, openings and seeds','Same-student comparison'],['R4','All parameters are explicit and listed','Transparency'],['R5','Runs are deterministic for a given seed','Reproducibility'],
 ['R6','Every table and figure is regenerated from generator output','Consistency of all numbers']],widths=[1.3,8.5,5.8])
P('Four design goals follow: **transparency** (every rule can be read), **traceability** (every number can be traced to events), **comparability** (conditions differ in one factor) and **plausibility within scope** (virtual students face the trade-offs reported by real students).')
H2('4.2 Design')
H3('4.2.1 Architecture of a virtual student')
P(f'Each virtual student has five components (Figure {nf()}). The **profile** contains a type (GPA-first, interest-led or other practical priority), four weights (grade, interest, predictability, workload), personal estimated marks for each course, an interest topic, openness to evidence and contacts. **Memory** holds beliefs about each course’s workload and predictability and a list of items read. **Communication** consists of questions to contacts and relayed experiences shared by twelve holders. **Reflection** has two forms: recall of updated beliefs at each decision and scheduled private reviews. The **decision** compares the utility of the four courses and submits when the margin exceeds a threshold or at the deadline.')
FIGR('architecture.png','Components of a virtual student.')
T('Memory of a virtual student',['Component','Content','Written when','Used when'],[
 ['Profile memory','Type, weights, estimated marks, interest topic, openness, contacts','At cohort generation','Every decision'],
 ['Belief memory','Workload and predictability of each course (0–1), starting from priors','After an accepted appraisal','Every decision (recall)'],
 ['Read memory','List of items read: source (handbook or relayed), course and dimension','When an item is read','Cited sources; unresolved question'],
 ['Review memory','Leaning recorded at the latest scheduled review','At a scheduled review','Later decisions']],widths=[3,6.6,3,3])
T('Reflection mechanisms',['Mechanism','Trigger','Effect'],[
 ['Appraisal','Immediately after reading an item','Stance drawn according to openness; accepted items update beliefs'],
 ['Recall at decision','Every decision from Day 2','Updated beliefs enter the utility comparison (removed in A2)'],
 ['Scheduled private review','When the margin is small and the student waits','Consolidates the current leaning and keeps the decision open (removed in A1)']],widths=[3.6,4.6,7.4])
H3('4.2.2 Courses, timeline and network')
P(f'Table {nt()} lists the four courses and their generator settings.')
T('Elective courses and their generator settings',['Course','Mark baseline','True workload','True predictability','Prior workload / predictability'],[
 [f'C01 Data Practice',Pm['mark_base']['C01'],Pm['true_load']['C01'],Pm['true_pred']['C01'],f'{Pm["prior_load"]} / {Pm["prior_pred"]["C01"]}'],
 [f'C02 Software Design',Pm['mark_base']['C02'],Pm['true_load']['C02'],Pm['true_pred']['C02'],f'{Pm["prior_load"]} / {Pm["prior_pred"]["C02"]}'],
 [f'C03 Intelligent Systems',Pm['mark_base']['C03'],Pm['true_load']['C03'],Pm['true_pred']['C03'],f'{Pm["prior_load"]} / {Pm["prior_pred"]["C03"]}'],
 [f'C04 Interaction Research',Pm['mark_base']['C04'],Pm['true_load']['C04'],Pm['true_pred']['C04'],f'{Pm["prior_load"]} / {Pm["prior_pred"]["C04"]}']],widths=[4.2,2.4,2.4,2.8,3.8],
 note=f'Workload and predictability run from 0 to 1. Personal estimated marks are baseline ±{Pm["mark_jitter"]}. Priors are beliefs before reading.')
P('The settings build in a realistic tension. Software Design has the highest estimated mark but a hidden heavy workload (true 0.85, prior 0.5) and is believed to be more predictable than it is; Interaction Research has lighter and more predictable work. Students can learn about workload only through relayed experiences or senior replies, never from the handbook.')
P(f'The registration window runs from Day 0 to Day 5 (Figure {nf()}). Days 0 and 1 are a deliberation period; submission is possible from Day 2, and any student who has not submitted does so at the Day 5 deadline.')
FIGR('timeline.png','Registration timeline used by the generator.')
P(f'Each student has between zero and five directed contacts ({ties} ties in total; {deg2.get(0,0)} students have none). Twelve students hold one relayed experience each about a course’s workload or predictability (Figure {nf()}).')
FIGR('network.png','Contact network of the virtual cohorts. Node colour shows the Year 3 type; outlined nodes hold a relayed experience.',11.5)
H3('4.2.3 Decision cycle')
P(f'Figure {nf()} shows the decision cycle. On each day an undecided student may consult the handbook and ask contacts; it then reads relayed experiences posted in the group, appraises each item and updates its beliefs. From Day 2 it recalls its beliefs and computes the utility margin between its best and second-best courses; it submits if the margin exceeds the threshold, otherwise it waits and may schedule a private review.')
FIGR('cycle.png','Decision cycle of a virtual student.')
P(f'Utility combines the four weights: the estimated mark (scaled), interest match, believed predictability and believed workload (subtracted), plus a small fixed individual noise term. Table {nt()} lists the appraisal and update rules.')
T('Appraisal and update rules',['Element','Rule'],[
 ['Reading','Each group item is read with probability '+str(Pm['read_prob'])+' per day by each undecided student'],
 ['Stance','Accept with probability proportional to openness; otherwise partly accept, uncertain or reject'],
 ['Update',f'Accept / partly accept moves the belief {Pm["accept_gain"]} of the way to the true value; uncertain and reject leave it unchanged'],
 ['Submission threshold',f'Utility margin > {Pm["submit_margin"]} (×{Pm["y3_gpa_margin_factor"]} for Year 3 GPA-first students)'],
 ['Year 3 questions',f'Question probability ×{Pm["y3_question_factor"]}'],
 ['Senior excerpts / advice',f'Belief update gain {Pm["excerpt_gain"]} / {Pm["advice_gain"]}; advice adds workload weight {Pm["advice_load_boost"]} for GPA-first students (0.1 otherwise)']],widths=[4,11.5])
H3('4.2.4 Virtual conditions')
P(f'Figure {nf()} shows the virtual conditions. In the **natural condition**, students ask contacts questions and read relayed experiences. In the **independent condition**, only the handbook and private review are available. In the **senior-reply stage**, twelve recipients drawn at random are run three times from the natural pre-submission state: with no reply, with excerpts (a weak update towards the true workload and predictability) and with excerpts plus personalised advice (a strong update, and for GPA-first students added weight on workload risk). **A1** removes scheduled review; **A2** removes recall of updated beliefs at decision time.')
FIGR('design.png','Virtual conditions.')
H2('4.3 Implementation')
P(f'The generator is implemented in Python (Table {nt()}).')
T('Implementation components',['File','Responsibility'],[
 ['vgen.py','Cohort generation, natural and independent runs, components A1/A2, senior-reply arms'],['vstats.py','Computes every statistic and writes vstats.json'],
 ['vfigs.py, vfigs2.py','Draw every figure in English or Chinese'],['vbuild_en / vbuild_zh','Build the two documents from vstats.json']],widths=[4,11.5])
P('Each run is deterministic given the seed: the same seed produces the same cohort, the same events and the same submissions, so the entire document can be regenerated in seconds. Appendix E gives the generator’s pseudocode.')
P(f'Before analysis, the virtual runs were checked against the requirements (Table {nt()}).')
T('Checks on the virtual runs',['Check','Year 2','Year 3'],[
 ['All students submitted an eligible course by the deadline','30 / 30','30 / 30'],['Openings identical across natural, independent and component runs','Yes','Yes'],
 ['All twelve holders shared their experience (natural)',f'{ev(N2,"experience")} / 12',f'{ev(N3,"experience")} / 12'],['No peer messages in the independent run','Yes','Yes'],
 ['Re-running with the same seed reproduces every number','Yes','Yes']],widths=[9.5,3,3])
H2('4.4 Project management and adaptation')
P('The example was developed in three steps: setting parameters from the questionnaire; implementing and checking each mechanism separately; and generating, analysing and reporting the paired conditions. The mark baselines were adjusted so that the course distribution resembled a plausible elective—with Software Design chosen by about half of each cohort—and every adjustment is reflected in Appendix A. Because the documents are built directly from the generator output, any change to a parameter propagates automatically to every table, figure and number.')
# ================= CHAPTER 5 =================
H1('Chapter 5. Evaluation and Results')
H2('5.1 Evaluation approach and baselines')
P(f'Each research question is evaluated against a paired baseline (Table {nt()}).')
T('Baselines and measures',['RQ','Treatment','Baseline','Primary measures'],[
 ['RQ1','Natural','Independent (same cohort)','Paired difference; deviation; timing; beliefs; unresolved questions'],['RQ2','Year 3','Year 2','Openings; messages; timing; GPA-first behaviour'],
 ['RQ3','Excerpts; excerpts + advice','No reply (same student)','Different course; new switches; unresolved questions'],['RQ4','Full model','A1; A2','Paired difference; timing; reviews']],widths=[1.4,3.6,4.2,6.4])
P('A distinction runs through all results. **Deviation from opening** compares a submission with the student’s own first choice; **paired difference** compares two conditions; a **new switch** keeps the opening choice in the baseline but switches in the treatment.')
H2('5.2 Results')
H3('5.2.1 Opening and final choices')
P(f'Table {nt()} and Figure {nf()} show openings and final submissions in the natural condition. Software Design dominated the openings ({N2["opening"][1]} and {N3["opening"][1]} of 30) because it had the highest estimated mark for most students. It was the final choice of {N2["final"][1]} (Year 2) and {N3["final"][1]} (Year 3) students. In each cohort {len(N2["dev"])} students departed from their opening choice—S12 to Interaction Research and S18 to Data Practice—and both were GPA-first. All {N2["interest_kept"]} interest-led students kept their opening choice.')
T('Opening and final choices, natural condition (n = 30 per cohort)',['Course','Y2 opening','Y2 final','Y3 opening','Y3 final'],[
 ['C01 Data Practice',N2['opening'][0],N2['final'][0],N3['opening'][0],N3['final'][0]],['C02 Software Design',N2['opening'][1],N2['final'][1],N3['opening'][1],N3['final'][1]],
 ['C03 Intelligent Systems',N2['opening'][2],N2['final'][2],N3['opening'][2],N3['final'][2]],['C04 Interaction Research',N2['opening'][3],N2['final'][3],N3['opening'][3],N3['final'][3]],
 ['Deviation from opening','—',f'{len(N2["dev"])} (S12, S18)','—',f'{len(N3["dev"])} (S12, S18)']],widths=[5,2.6,2.8,2.6,2.8])
FIGR('courses.png','Opening and final choices by course in the natural condition.')
P(f'GPA priority shaped the outcome: {N2["gpa_top"]} of {N2["n_gpa"]} GPA-first students in Year 2 and {N3["gpa_top"]} of {N3["n_gpa"]} in Year 3 submitted the course with their highest estimated mark, against {N2["oth_top"]} of {N2["n_oth"]} and {N3["oth_top"]} of {N3["n_oth"]} other students. Most students submitted as soon as the window opened ({N2["days"][0]} and {N3["days"][0]} on Day 2); the remainder waited, and all of them were GPA-first.')
H3('5.2.2 Information seeking and communication')
P(f'Table {nt()} and Figure {nf()} summarise information activity in the natural condition. Every student consulted the handbook on Day 0. {N2["event_students"]["sent"]} Year 2 and {N3["event_students"]["sent"]} Year 3 students sent at least one message, and all twelve holders in each cohort shared their relayed experience in the group. Reading continued over the first three days, as relayed experiences reached students who had not yet decided.')
T('Information activity, natural condition',['Measure','Year 2','Year 3'],[
 ['Handbook consultations',ev(N2,'handbook'),ev(N3,'handbook')],['Messages sent (students)',f'{ev(N2,"sent")} ({N2["event_students"]["sent"]})',f'{ev(N3,"sent")} ({N3["event_students"]["sent"]})'],
 ['Relayed experiences shared',ev(N2,'experience'),ev(N3,'experience')],['Items read',ev(N2,'read'),ev(N3,'read')],['Mean items in read memory per student',round(sum(s['nread'] for s in N2['students'])/30,1),round(sum(s['nread'] for s in N3['students'])/30,1)],
 ['Items appraised',ev(N2,'appraise'),ev(N3,'appraise')],['Belief updates (students)',f'{N2["updates"]} ({N2["update_students"]})',f'{N3["updates"]} ({N3["update_students"]})'],
 ['Updates from relayed experiences',ev(N2,'relayed_update'),ev(N3,'relayed_update')]],widths=[8.5,3.5,3.5])
FIGR('activity.png','Daily information activity in the natural condition.',16)
H3('5.2.3 Appraisal, cited sources and unresolved questions')
P(f'Students accepted or partly accepted most items they appraised ({N2["stance"].get("accept",0)+N2["stance"].get("partly",0)} of {ev(N2,"appraise")} in Year 2; {N3["stance"].get("accept",0)+N3["stance"].get("partly",0)} of {ev(N3,"appraise")} in Year 3), and many were uncertain ({N2["stance"].get("uncertain",0)} and {N3["stance"].get("uncertain",0)}); rejections were rare (Figure {nf()}, left). At submission, {N2["cited_any"]} Year 2 and {N3["cited_any"]} Year 3 students had read at least one item about the course they chose, but only {N2["cited2"]} and {N3["cited2"]} had read two or more (Figure {nf()+1}). As a result, {N2["unresolved"]} Year 2 and {N3["unresolved"]} Year 3 students submitted without having read anything about their chosen course’s workload (Figure {nf()}, right).')
FIGR('process.png','Stance towards appraised items (left) and unresolved workload questions at submission (right).')
FIGR('cited.png','Read sources about the chosen course at submission, natural condition.',12)
H3('5.2.4 Memory and reflection at the point of decision')
P(f'Every student entered the decision with updated beliefs in memory ({N2["update_students"]} and {N3["update_students"]} of 30). Scheduled private reviews were rare—{N2["reviews"]} by {N2["review_students"]} students in Year 2 and {N3["reviews"]} by {N3["review_students"]} in Year 3—because most students’ margins were large enough to submit on Day 2. The students who did review were exactly those deciding late: S12 and S18 in Year 2, and S08, S12 and S18 in Year 3. In {N2["review_match"]} of {N2["review_n"]} (Year 2) and {N3["review_match"]} of {N3["review_n"]} (Year 3) cases the leaning recorded at the last review was the course finally submitted; the exception, S18 in Year 3, was still leaning towards Software Design at its last review and switched only when further workload information arrived before the deadline.')
H3('5.2.5 Year 2 compared with Year 3')
P(f'Table {nt()} brings the year comparison together.')
T('Year 2 and Year 3 compared (natural condition)',['Measure','Year 2','Year 3'],[
 ['GPA-first students',G2,G3],['Software Design: opening / final',f'{N2["opening"][1]} / {N2["final"][1]}',f'{N3["opening"][1]} / {N3["final"][1]}'],['Deviation from opening',len(N2['dev']),len(N3['dev'])],
 ['GPA-first choosing highest estimated mark',f'{N2["gpa_top"]} / {N2["n_gpa"]}',f'{N3["gpa_top"]} / {N3["n_gpa"]}'],['Messages sent',ev(N2,'sent'),ev(N3,'sent')],['Items read',ev(N2,'read'),ev(N3,'read')],
 ['Submitted Day 3 or later (GPA-first)',f'{len(N2["late"])} ({N2["late_gpa"]})',f'{len(N3["late"])} ({N3["late_gpa"]})'],['Private reviews',N2['reviews'],N3['reviews']],['Workload question unresolved',N2['unresolved'],N3['unresolved']]],widths=[8.5,3.5,3.5])
P(f'With the same courses, contacts and marks, the cohorts chose almost identically. The differences lay in deliberation: Year 3 students sent {ev(N3,"sent")} messages against {ev(N2,"sent")} and more of them waited until the deadline ({len(N3["late"])} against {len(N2["late"])}), all GPA-first, reflecting the larger margin Year 3 GPA-first students require before committing. Year 3 nevertheless had more unresolved workload questions ({N3["unresolved"]} against {N2["unresolved"]}): its students read fewer items ({ev(N3,"read")} against {ev(N2,"read")}), so fewer of them encountered the relayed workload experiences.')
H3('5.2.6 Natural compared with independent condition')
P(f'Table {nt()} compares the conditions. Final choices were almost identical: {len(I2["paired"])} student in each cohort chose differently—S12, who switched to Interaction Research only with peers. Without peers, students appraised only handbook entries ({ev(I2,"appraise")} and {ev(I3,"appraise")} items), made far fewer belief updates ({I2["updates"]} and {I3["updates"]} against {N2["updates"]} and {N3["updates"]}) and **every student submitted without having learned anything about workload**. Timing changed little (Figure {nf()}).')
T('Natural and independent conditions compared',['Measure','Y2 natural','Y2 indep.','Y3 natural','Y3 indep.'],[
 ['C01 / C02 / C03 / C04 final',j(N2['final']),j(I2['final']),j(N3['final']),j(I3['final'])],['Deviation from opening',len(N2['dev']),len(I2['dev']),len(N3['dev']),len(I3['dev'])],
 ['Paired difference (natural vs indep.)',f'{len(I2["paired"])} / 30','',f'{len(I3["paired"])} / 30',''],['Exact McNemar p (deviation)',I2['mcnemar'],'',I3['mcnemar'],''],
 ['Submitted Day 2 / 3 / 4 / 5',j(N2['days']),j(I2['days']),j(N3['days']),j(I3['days'])],['Items appraised',ev(N2,'appraise'),ev(I2,'appraise'),ev(N3,'appraise'),ev(I3,'appraise')],
 ['Belief updates',N2['updates'],I2['updates'],N3['updates'],I3['updates']],['Private reviews',N2['reviews'],I2['reviews'],N3['reviews'],I3['reviews']],
 ['Students with ≥1 source about chosen course',N2['cited_any'],I2['cited_any'],N3['cited_any'],I3['cited_any']],['Workload question unresolved',N2['unresolved'],I2['unresolved'],N3['unresolved'],I3['unresolved']]],widths=[5,2.6,2.6,2.6,2.6])
FIGR('natind.png','Day of submission in the natural and independent conditions.')
P('In the independent condition S18 still moved to Data Practice: the handbook alone shifted its predictability beliefs enough. S12, by contrast, needed the relayed experience that Interaction Research is light; without it, S12 stayed with Software Design. Peer exchange therefore changed what students knew far more than what they chose.')
H3('5.2.7 Senior replies')
P(f'The same twelve students in each cohort received replies ({S2["gpa_recipients"]} and {S3["gpa_recipients"]} of them GPA-first). Table {nt()} and Figure {nf()} compare the three arms.')
T('Senior-reply arms for the twelve recipients',['Comparison (same student, two arms)','Year 2','Year 3'],[
 ['Excerpts vs no reply: different course',len(S2['diff_ex_nr']),len(S3['diff_ex_nr'])],['Excerpts + advice vs no reply: different course',len(S2['diff_ad_nr']),len(S3['diff_ad_nr'])],
 ['Excerpts + advice vs excerpts: different course',len(S2['diff_ad_ex']),len(S3['diff_ad_ex'])],['New switches with excerpts',len(S2['new_ex']),len(S3['new_ex'])],['New switches with excerpts + advice',len(S2['new_ad']),len(S3['new_ad'])],
 ['Exact McNemar p: advice vs no reply / advice vs excerpts',f'{S2["p_ad_nr"]} / {S2["p_ad_ex"]}',f'{S3["p_ad_nr"]} / {S3["p_ad_ex"]}'],
 ['GPA-first among new switchers',f'{S2["gpa_new"]} of {len(S2["new_ad"])}',f'{S3["gpa_new"]} of {len(S3["new_ad"])}'],['Workload question unresolved: no reply / excerpts / advice',j(S2['unres']),j(S3['unres'])]],widths=[9.6,3,3])
FIGR('senior.png','Senior-reply arms: different courses in each pairwise comparison (left) and new switches (right).')
P(f'Excerpts alone changed no recipient’s course: their weak update narrowed the gap between courses without reversing it, although it resolved most workload questions ({S2["unres"][0]}→{S2["unres"][1]} and {S3["unres"][0]}→{S3["unres"][1]}). Adding personalised advice changed {len(S2["diff_ad_nr"])} (Year 2) and {len(S3["diff_ad_nr"])} (Year 3) courses, every one from Software Design to Interaction Research and every one a new switch. Because the “advice vs no reply” and “advice vs excerpts” counts are identical, the whole effect comes from the advice mechanism. Table {nt()} lists every recipient.')
rows=[]
for a,b in zip(S2['rows'],S3['rows']):
    rows.append([a['id'],KN[a['kind']]+(' / '+KN[b['kind']] if b['kind']!=a['kind'] else ''),a['opening'],f"{a['no_reply']} / {a['excerpts']} / {a['advice']}",f"{b['no_reply']} / {b['excerpts']} / {b['advice']}"])
T('Courses submitted by each recipient in the three arms (no reply / excerpts / excerpts + advice)',['Student','Type (Y2 / Y3)','Opening','Year 2','Year 3'],rows,widths=[1.8,4.4,2,3.6,3.6])
P('S30 illustrates the role of the profile: in Year 2 S30 has an “other practical” priority with a high workload weight and switches with advice, whereas in Year 3 the same student is GPA-first and its estimated-mark advantage for Software Design outweighs the advice.')
H3('5.2.8 Memory and reflection components')
P(f'Table {nt()} and Figure {nf()} report the component analyses.')
T('Component analysis',['Measure','Y2 full','Y2 A1','Y2 A2','Y3 full','Y3 A1','Y3 A2'],[
 ['Paired difference vs full','—',len(A12['paired']),len(A22['paired']),'—',len(A13['paired']),len(A23['paired'])],
 ['Software Design final',N2['final'][1],A12['final'][1],A22['final'][1],N3['final'][1],A13['final'][1],A23['final'][1]],
 ['Submitted Day 2 / 3 / 4 / 5',j(N2['days']),j(A12['days']),j(A22['days']),j(N3['days']),j(A13['days']),j(A23['days'])],
 ['Private reviews',N2['reviews'],A12['reviews'],A22['reviews'],N3['reviews'],A13['reviews'],A23['reviews']]],widths=[4.2,1.9,1.9,1.9,1.9,1.9,1.9])
FIGR('components.png','Late submission and private reviews under the component analyses.')
P(f'Removing scheduled review (A1) made students decide at once: no Year 2 student and only {len(A13["late"])} Year 3 student submitted after Day 2. In Year 3 this changed one choice: S18 committed on Day 2, before the workload information about Software Design had changed its ranking, and kept Software Design. Removing recall (A2) also changed one choice per cohort—S18 in Year 2 and S12 in Year 3 stayed with Software Design because the workload information they had read was no longer used at the decision. In each case, information was in memory but did not reach the decision without the reflection mechanism.')
H3('5.2.9 Sensitivity and robustness')
SS=json.load(open(VD+'vsens.json')); import statistics as _st
def rng(y,k): v=[r[k] for r in SS['seeds'][y]]; return f'{min(v)}–{max(v)} (median {_st.median(v):g})'
P(f'Because every result follows from parameters, a teaching example should show how much the results depend on them. Three analyses were run (Figure {nf()}, Table {nt()}). **Mark baseline:** raising Software Design’s baseline from 74 to 80 raised the number of students choosing it from {SS["mark"]["74"]["2"]["C02"]} to {SS["mark"]["80"]["2"]["C02"]} in Year 2 and from {SS["mark"]["74"]["3"]["C02"]} to {SS["mark"]["80"]["3"]["C02"]} in Year 3; the baseline of 78 used in this document gives about half of each cohort. **Advice gain:** with a gain of 0.25—equal to the excerpt gain—advice changed no course, and the effect grew with the gain, confirming that the senior-reply result is produced by the advice mechanism. **Seeds:** across ten seeds, the main conclusions held—few paired differences between natural and independent conditions, no or almost no effect of excerpts, and a clear effect of advice—while the exact counts varied.')
T('Results across ten seeds (2026–2035)',['Measure','Year 2','Year 3'],[
 ['Students choosing Software Design',rng('2','C02'),rng('3','C02')],['Deviation from opening (natural)',rng('2','dev'),rng('3','dev')],
 ['Paired difference, natural vs independent',rng('2','pd'),rng('3','pd')],['Recipients changing course: excerpts vs no reply',rng('2','ex'),rng('3','ex')],
 ['Recipients changing course: advice vs no reply',rng('2','adv'),rng('3','adv')],['Workload question unresolved (natural)',rng('2','unres'),rng('3','unres')]],widths=[8,3.8,3.8])
FIGR('sensitivity.png','Sensitivity of the virtual results to the Software Design mark baseline (left), the advice gain (centre) and the random seed (right). Dashed lines mark the values used in this document.',16)
P('The seed analysis also places the main run in context: seed 2026 lies at the lower end of the range for Software Design, so the exact counts reported in this document should be read as one realisation of the generator rather than as its typical outcome.')
H2('5.3 Analysis')
H3('5.3.1 Why most virtual students kept their opening choice')
P('Most students’ openings already maximised their utility. For GPA-first students, Software Design’s estimated-mark advantage was large; interest-led students chose their topic; and the handbook confirmed visible attributes rather than revealing hidden ones. Information could change a choice only when it concerned a course near the top of the student’s ranking, when the student was open enough to accept it, and when a reflection mechanism carried it into the decision.')
H3('5.3.2 Learning that the alternative is lighter: S12, Year 2')
P('S12 is GPA-first with estimated marks of 80 for Software Design and 73 for Interaction Research, the course matching its interest. In the natural condition S12 read eight items, including a relayed experience that Interaction Research’s workload is light, and accepted it; its belief about that workload fell from 0.50 to 0.44. S12’s belief about Software Design was never updated, but the narrowed gap was enough: after two private reviews it submitted Interaction Research on Day 4. In the independent condition S12 never read that experience and submitted Software Design; without recall (A2, Year 3) it also stayed with Software Design.')
H3('5.3.3 Learning that the first choice is heavy: S18')
P('S18 is GPA-first with estimated marks of 76 for Software Design and 70 for Data Practice, the course matching its interest. In both cohorts S18 read relayed experiences reporting heavy workload in Software Design and accepted them, raising its workload belief from 0.50 to 0.71. Combined with its interest in Data Practice, the higher expected workload closed the six-point mark gap; S18 waited until the deadline and submitted Data Practice. Without scheduled review (A1, Year 3) or without recall (A2, Year 2), S18 submitted Software Design.')
H3('5.3.4 Information that does not change the choice: S08, Year 3')
P('S08 is GPA-first with an estimated mark of 81 for Software Design, 10 points above any alternative. S08 read relayed experiences about Software Design’s heavy workload twice and accepted them, reviewed its position once and still submitted Software Design at the deadline: the mark advantage dominated. The case shows why belief revision and choice change must be measured separately.')
H3('5.3.5 Advice versus excerpts: S15')
P('S15 is GPA-first in both cohorts and opened with Software Design. With no reply and with excerpts it kept Software Design; the excerpts moved its workload belief only part of the way. With personalised advice the full update, together with the added weight on workload risk, reversed its ranking and it submitted Interaction Research. The same facts produced different choices depending on how strongly they were applied—the core contrast of the senior-reply stage.')
H2('5.4 Limitations of the evaluation')
P('All results are virtual and follow from the generator’s rules and parameters. The main run uses one network and one seed, so p-values describe the one-sidedness of paired changes in this generated population only; Section 5.2.9 shows how counts vary across seeds. The unresolved-question measure depends on the read-memory rule, and the senior-reply effects depend on the gains chosen for excerpts and advice. Changing mark baselines, update gains or reading probabilities would change the numbers (Appendix A).')
# ================= CHAPTER 6 =================
H1('Chapter 6. Discussion')
H2('6.1 Interpretation')
P('**Peers change what students know more than what they choose.** In the virtual model, peer exchange was the only source of workload information. It changed beliefs widely—every student updated at least one belief—but choices rarely, because most openings were already well aligned with students’ priorities. This mirrors the distinction drawn in the literature between belief updating and choice {{wiswall,zafar}}.')
P('**Advice matters through how strongly it updates beliefs.** Excerpts and advice carried the same facts, but the advice mechanism updated beliefs more strongly and, for GPA-first students, added weight to workload risk. The result mirrors the hypothesis that goal-linked, specific advice is more persuasive than generic information {{hattie,petty}}—here as a modelling assumption that the example makes visible, not as an empirical finding.')
P('**Reflection carries information into the decision.** The component analyses show that information in memory affects a choice only if a reflection mechanism brings it back at the moment of decision. Without scheduled review students commit before information arrives; without recall, information that has arrived is ignored.')
P('**Year of study changes deliberation, not destination.** Year 3 students, with more GPA-first members and a larger margin requirement, communicated more and waited longer but chose almost the same courses as Year 2.')
H2('6.2 Contribution and significance')
P('As a teaching example, the document demonstrates how to design paired conditions, define outcome and process measures, report denominators and use individual traces to explain counts. Because the data are generated from listed parameters, students can see exactly why each number arises and how it would change.')
H3('6.2.1 Use in teaching')
B(['**Paired designs.** Students can compare Tables in Chapter 5 with the per-student Appendices B–D to see how paired differences and new switches are counted.',
   '**Belief versus choice.** Cases S08 and S12 show that the same information may or may not change a choice depending on the profile.',
   '**Mechanisms and parameters.** Changing one parameter in Appendix A—for example the Software Design mark baseline or the advice gain—and regenerating the document shows which results are robust.',
   '**Reporting standards.** Every percentage has its denominator, and every comparison names its baseline.'])
H3('6.2.2 Implications for course information (illustrative)')
P('Within the model, workload information reached students only through peers and senior replies, and most students still committed without it. If the same pattern held in practice, module descriptions that state typical weekly hours, workload peaks and marking rubrics would let students compare courses on the dimensions they care about. Because most questionnaire respondents were XJTLU students, the scenario is closest to the XJTLU context; testing whether the virtual pattern holds there would require real data.')
H2('6.3 Ethical, social and environmental implications')
P('Virtual results must never be presented as empirical findings; this document labels every page accordingly and lists every parameter. The generator runs on a laptop in seconds and has negligible environmental cost.')
H2('6.4 Threats to validity')
P('**Internal validity** is guaranteed by construction: paired runs share every input except the manipulated factor. **Construct validity** is limited: workload, predictability and advice are represented by single numbers and update gains. **External validity** is not claimed: the example illustrates analysis, not behaviour. **Conclusion validity** is limited by the size of each cohort; the ten-seed analysis in Section 5.2.9 shows that the qualitative conclusions hold while exact counts vary.')
# ================= CHAPTER 7 =================
H1('Chapter 7. Conclusions and Future Work')
H2('7.1 Conclusions')
B([f'**RQ1.** In the virtual data, peer communication changed beliefs far more than choices: {len(I2["paired"])} paired difference per cohort, while without peers no student learned about workload.',
   f'**RQ2.** Year 3 deliberated more—{ev(N3,"sent")} against {ev(N2,"sent")} messages and {len(N3["late"])} against {len(N2["late"])} late submitters, all GPA-first—but chose almost the same courses as Year 2.',
   f'**RQ3.** Excerpts alone changed no recipient’s course; excerpts with advice changed {len(S2["diff_ad_nr"])} and {len(S3["diff_ad_nr"])} of twelve, all from Software Design to Interaction Research.',
   '**RQ4.** Removing scheduled review or recall changed one choice in the affected cohorts by keeping information out of the decision, and removing review made decisions earlier.'])
H2('7.2 Reflection on the process')
P('Building the example from a generator rather than from hand-entered numbers made consistency automatic: every number in the text, tables and figures comes from the same run. Writing the mechanisms explicitly also forced each assumption—for example how strongly advice updates beliefs—to be stated, which is precisely what a teaching example should do.')
H2('7.3 Future work and exercises')
B(['**Sensitivity exercise.** Vary the Software Design mark baseline between 74 and 80 and record how many students choose it.','**Advice exercise.** Set the advice gain equal to the excerpt gain and check whether the senior-reply effect disappears.',
   '**Seed exercise.** Extend the ten-seed analysis to one hundred seeds and estimate the distribution of each count.','**Real-data extension.** Replace the virtual data with real data while keeping the same analysis structure.'])
# ================= REFERENCES =================
ns={}; exec(extract(TB,"REF={","FH('REFERENCES CITED')"),ns)
H1('References')
for k in ORDER:
    p=d.add_paragraph(); p.paragraph_format.left_indent=Cm(0.9); p.paragraph_format.first_line_indent=Cm(-0.9); runs(p,f'[{REFS[k]}]  '+ns['REF'][k],10)
# ================= APPENDICES =================
H1('Appendix A. Generator parameters')
rows=[[k,json.dumps(v) if isinstance(v,dict) else v] for k,v in Pm.items()]
T('All parameters of the virtual-data generator',['Parameter','Value'],rows,widths=[5,10.5],fs=8.5)
def per_student(y,title):
    N=o[y]['natural']; I={s['id']:s for s in o[y]['independent']['students']}
    rows=[[s['id'],KN[s['kind']],s['topic'],s['est']['C02'],s['opening'],s['final'],I[s['id']]['final'],s['day'],s['nread'],'yes' if s['unresolved'] else 'no'] for s in N['students']]
    T(title,['ID','Type','Interest','Est. C02','Opening','Natural','Indep.','Day','Items read','Unresolved'],rows,widths=[1.2,2.6,1.5,1.5,1.6,1.6,1.6,1.1,1.6,1.9],fs=8)
H1('Appendix B. Per-student records, Year 2')
per_student('2','Year 2 virtual students (natural and independent conditions)')
H1('Appendix C. Per-student records, Year 3')
per_student('3','Year 3 virtual students (natural and independent conditions)')
H1('Appendix D. Questionnaire structure')
T('Questionnaire structure',['Items','Content','Format'],[
 ['Q1–Q2','Year of study; major','Single choice; open text'],['Q3','Main goals','Up to two'],['Q4','Past experience of choosing electives','Single choice'],['Q5','Four most important factors','Up to four of ten'],
 ['Q6','Six trade-off statements','Five-point agreement'],['Q7','Information channels','Multiple choice'],['Q8','Trust in seven sources','Five-point scale'],['Q9','Number of peers consulted','Single choice'],
 ['Q10','Sharing behaviour','Single choice'],['Q11','Source most likely to prompt reconsideration','Single choice'],['Q12','First-week triggers','Two choices'],['Q13–Q16','Ranking task before and after six peer comments','Ranking; open text']],widths=[2,9.5,4])
H1('Appendix E. Generator pseudocode')
for line in ['for each cohort (Year 2, Year 3):','    generate 30 students from seed: type, weights, estimated marks, topic, openness, contacts','    choose 12 holders, each with one relayed fact (course, workload or predictability)','    opening = argmax utility under prior beliefs',
 '    for day in 0..5 (each undecided student):','        consult handbook (Day 0) -> appraise -> maybe update predictability','        natural only: ask a contact; holders share their fact in the group (Days 0-1)','        natural only: read each group item with probability read_prob -> appraise -> maybe update belief',
 '        from Day 2: recall beliefs (not in A2); if margin > threshold or day == 5: submit','        else: wait, and schedule a private review with probability review_prob (not in A1)','senior replies: for 12 random recipients, re-decide with no reply / excerpts (weak update) / advice (strong update + workload weight)']:
    p=d.add_paragraph(); r=p.add_run(line); r.font.name='Consolas'; r.font.size=Pt(9); p.paragraph_format.space_after=Pt(0)
P('Running `python vstats.py` regenerates every number in this document; `python vfigs.py en` and `python vfigs2.py en` regenerate every figure.')
d.save('/home/user/multia/thesis/virtual/Virtual_Course_Choice_Teaching_Example_EN.docx'); print('saved',CNT)
