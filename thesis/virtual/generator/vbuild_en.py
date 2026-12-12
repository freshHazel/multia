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
# ---------- cover ----------
for _ in range(3): d.add_paragraph()
p=d.add_paragraph(); p.alignment=WD_ALIGN_PARAGRAPH.CENTER; r=p.add_run('A Virtual-Data Simulation of University Students’ Course Selection Decision Processes'); r.bold=True; r.font.size=Pt(20)
p=d.add_paragraph(); p.alignment=WD_ALIGN_PARAGRAPH.CENTER; r=p.add_run('Peer communication, senior-student advice and year of study in a parametric virtual-data model'); r.italic=True; r.font.size=Pt(12.5)
d.add_paragraph()
notice_box(['**VIRTUAL DATA — FOR TEACHING USE ONLY**',
 'All results in this document are virtual. They were produced by a parametric virtual-data generator written for teaching (Section 3.2 and Appendix A), not by observing real students and not by running language-model agents. The questionnaire summarised in Section 3.2.1 is the only empirical input; it was used to set generator parameters. Numbers in this document must not be cited as empirical findings.',
 f'Generator: seed {Pm["seed"]}; two cohorts of {Pm["n"]} virtual students; parameters listed in Appendix A.'])
d.add_page_break()
# ---------- abstract ----------
H1('Abstract')
P(f'An enrolment record shows only the course a student submitted, not how the choice was formed. This document uses a parametric virtual-data generator to illustrate how such a decision process can be studied. Seventy-four questionnaire responses set the generator’s parameters, including the share of students who prioritise a secure grade when GPA matters (18 of 30 virtual students in a Year 2 cohort and 21 of 30 in a Year 3 cohort). Each virtual student has a profile, a memory of course beliefs and items read, simple reflection mechanisms and a decision rule. Three paired comparisons are generated on the same students: natural communication versus independent decision-making, Year 2 versus Year 3, and no reply versus past-student excerpts versus excerpts with personalised senior advice for twelve randomly drawn students.')
P(f'In the virtual data, Software Design was the opening choice of {N2["opening"][1]} (Year 2) and {N3["opening"][1]} (Year 3) students and the final choice of {N2["final"][1]} and {N3["final"][1]}; {len(N2["dev"])} students in each cohort departed from their opening choice after reading relayed experiences about workload. Without peers, the same students reached almost the same courses—{len(I2["paired"])} paired difference per cohort—but almost none learned anything about workload. Year 3 students sent more messages ({ev(N3,"sent")} against {ev(N2,"sent")}) and every late submitter in both cohorts was GPA-first. Past-student excerpts alone changed no recipient’s course, whereas excerpts with personalised advice changed {len(S2["diff_ad_nr"])} (Year 2) and {len(S3["diff_ad_nr"])} (Year 3) of twelve, all from Software Design to Interaction Research. The example shows how paired virtual conditions, traceable mechanisms and explicit denominators make a decision process analysable.')
P('**Keywords:** course selection; virtual data; agent-based simulation; peer influence; personalised advice; teaching example')
d.add_page_break()
H1('Table of Contents'); toc('Right-click and choose “Update Field” to build the table of contents.'); d.add_page_break()
# ---------- Chapter 1 ----------
H1('Chapter 1. Introduction')
P('Every term, undergraduates decide which elective courses to take. In a registration system the decision appears as a single course code, but the process behind it—what the student wanted to know, which sources were consulted, what finally tipped the balance—leaves no trace. Two identical enrolment records can conceal very different decision paths.')
P('Research on elective and major choice shows that students weigh interest, career relevance, difficulty and expected grades, and that information about courses shifts their expectations {{ting,babad,wiswall,zafar}}. Peer effects are well documented but hard to identify {{manski,sacerdote,degiorgi}}, and agent-based models offer a controlled way to examine how individual rules produce aggregate patterns {{epstein,bonabeau}}. This document builds a small agent-based **virtual-data generator** for course choice and uses it to demonstrate how a decision process can be designed, measured and reported. Its purpose is methodological and pedagogical: the numbers illustrate how an analysis is structured, not how real students behave.')
H2('1.1 Scope')
P('The example concerns undergraduates choosing one of four synthetic electives within a fixed registration window. Three stages are represented: forming a preference, seeking and interpreting information, and committing to a course. Two virtual cohorts of 30 students—Year 2 and Year 3—are generated with parameters informed by a 74-response questionnaire. All outcomes are generated by the model.')
H2('1.2 Problem statement')
P('Enrolment data record **what** students choose but not **how**, and the same student cannot be observed under different information conditions. A virtual-data generator makes both possible: every belief, message and decision is recorded, and the same virtual student can be re-run with one condition changed.')
H2('1.3 Research question and objectives')
P('Within the virtual model, the guiding question is: **how do peer communication, senior-student advice and year of study shape the process by which students form, revise and commit to an elective choice?**')
B(['**RQ1 (natural vs independent).** How do information, timing and final choices differ when the same virtual students can or cannot communicate?',
   '**RQ2 (Year 2 vs Year 3).** How do cohorts with 18 and 21 GPA-first students differ?',
   '**RQ3 (senior advice).** For twelve recipients, how do no reply, excerpts and excerpts with advice change the course submitted?',
   '**RQ4 (memory and reflection).** How do scheduled private review and recall of earlier beliefs affect decisions?'])
P('Objectives: (O1) set generator parameters from questionnaire data; (O2) implement a transparent generator with profile, memory, reflection, communication and decision components; (O3) generate paired conditions; (O4) analyse outcomes and processes with explicit denominators; (O5) demonstrate how such results are reported.')
H2('1.4 Approach')
P(f'Figure {nf()} summarises the approach. Questionnaire aggregates define the generator’s parameters; the generator produces virtual students and their decision traces under each condition from fixed seeds; and the analysis compares the same students across conditions.')
FIGR('framework.png','Approach: from questionnaire to virtual-data generator, paired virtual conditions and analysis.')
H2('1.5 Contribution and outcomes')
B(['A documented, reproducible **virtual-data generator** for course choice with five components: profile, memory, reflection, communication and decision.',
   'A **worked example** of paired comparisons—natural vs independent, Year 2 vs Year 3, three senior-reply arms and two component analyses—reported with tables, figures and individual traces.',
   'A **template for analysis** that distinguishes deviation from the opening choice, paired differences and new switches.'])
H2('1.6 Outline')
P('Chapter 2 reviews related work. Chapter 3 describes the research design, the questionnaire and the generator. Chapter 4 presents the generator’s design and implementation. Chapter 5 reports the virtual results. Chapter 6 discusses them and Chapter 7 concludes.')
# ---------- Chapter 2 ----------
H1('Chapter 2. Literature Review')
P('This chapter reviews work on course choice, information and expectations, peer influence, advice and source credibility, and agent-based and LLM-based simulation.')
exec(extract(TB,"H2('2.1 Related work')","H2('2.2 Critical analysis and research gap')"))
H2('2.2 Critical analysis and research gap')
P('Empirical studies establish which attributes students value but rarely observe how particular information enters a particular decision. Observational peer-effect studies face selection and the reflection problem {{manski}}. Agent-based models provide control and transparency but represent information as numeric signals; LLM-based simulations represent natural language but are harder to inspect {{dillion,santurkar}}. For teaching how a decision process can be analysed, a transparent agent-based generator has a clear advantage: every rule is visible, every number can be traced to a mechanism, and conditions can be varied one at a time. This document therefore uses a parametric generator and makes no empirical claim.')
# ---------- Chapter 3 ----------
H1('Chapter 3. Research Methodology')
H2('3.1 Research design')
P(f'The design has two phases: a questionnaire that informs parameters, and a virtual experiment in which the generator produces paired conditions for the same virtual students. Table {nt()} lists the conditions.')
T('Virtual conditions',['Factor','Levels','Held constant','RQ'],[
 ['Communication','Natural (questions to contacts, relayed experiences) vs independent (no peer exchange)','Profiles, openings, beliefs, deadline','RQ1'],
 ['Year of study','Year 2 (18 GPA-first) vs Year 3 (21 GPA-first)','Courses, marks, network, seed','RQ2'],
 ['Senior reply','No reply vs excerpts vs excerpts + advice, 12 random recipients','Pre-submission state','RQ3'],
 ['Components','Full model vs A1 (no scheduled review) vs A2 (no recall)','All other settings','RQ4']],widths=[3,6.4,4.6,1.2])
H2('3.2 Methods and justification')
qs=extract(TB,"H3('3.2.1 Questionnaire')","H3('3.2.2 Synthetic cohorts')")
qs=qs.replace("In the simulation, this finding motivated three design elements: relayed first-hand experiences that twelve students per cohort can share, a senior-reply stage, and an evidence classification that separates first-hand or relayed experience from questions and statements of intention.","In the generator, this finding motivated two design elements: relayed experiences that twelve students per cohort can share, and a senior-reply stage.")
qs=qs.replace("The questionnaire summarised","The questionnaire summarised")
exec(qs)
H3('3.2.2 Virtual-data generator')
P(f'The generator is a rule-based agent model written in Python. A rule-based model was chosen for this example because every mechanism is explicit and every number can be traced to a parameter, which is what a teaching example requires. Each cohort has {Pm["n"]} virtual students: {Pm["interest_led"]} interest-led, {Pm["gpa_first"]["2"] if "2" in Pm["gpa_first"] else Pm["gpa_first"][2]} (Year 2) or {Pm["gpa_first"]["3"] if "3" in Pm["gpa_first"] else Pm["gpa_first"][3]} (Year 3) GPA-first, and the rest with other practical priorities. The two cohorts share base traits, contacts and estimated marks, so they differ only in the GPA-first assignment and two year-specific deliberation parameters (Section 4.2).')
H3('3.2.3 Measures and analysis')
P('Outcome measures are the submitted course, deviation from the opening choice, paired difference between conditions and new switches (students who keep the opening choice in the baseline arm but switch in the treatment arm). Process measures are submission day, messages sent and read, handbook consultations, appraisals and their stances, belief updates, private reviews, sources cited at submission and whether the student’s workload question was resolved. Paired binary outcomes are compared with the exact McNemar test {{mcnemar}}; with one generated network, p-values describe how one-sided paired changes are.')
H2('3.3 Ethical, legal and risk considerations')
P('Only the questionnaire involved people; responses were anonymous and used in aggregate. All other data are virtual and labelled as such on every page. The principal risk of a virtual-data example is that its numbers are mistaken for empirical findings; this is mitigated by the cover notice, the running header, the methods description and the parameter appendix. [[Author to add any ethics information about the questionnaire.]]')
H2('3.4 Feasibility and limitations')
P('The generator runs in seconds on a laptop, so every table and figure can be regenerated. Its rules are deliberately simple: beliefs cover only workload and predictability of marking, communication is reduced to questions and relayed experiences, and decisions follow a utility margin. Results depend on parameter choices (Appendix A) and say nothing about real students.')
# ---------- Chapter 4 ----------
H1('Chapter 4. Design and Implementation')
H2('4.1 Requirements and design goals')
T('Requirements of the generator',['ID','Requirement'],[
 ['R1','Each virtual student has a private profile, memory and decision rule'],['R2','Reading, appraisal, review and submission are separate recorded events'],
 ['R3','Paired conditions share profiles, openings and seeds'],['R4','All parameters are explicit and listed'],['R5','Every table and figure is regenerated from generator output']],widths=[1.5,14])
H2('4.2 Design')
P(f'Each virtual student has five components (Figure {nf()}). The **profile** contains a type (GPA-first, interest-led or other practical priority), four weights (grade, interest, predictability, workload), personal estimated marks for each course (baselines {", ".join(f"{k} {v}" for k,v in Pm["mark_base"].items())}, ±{Pm["mark_jitter"]}), openness to evidence and contacts. **Memory** holds beliefs about each course’s workload and predictability and a list of items read. **Communication** consists of questions to contacts and relayed experiences shared by twelve holders. **Reflection** has two forms: recall of updated beliefs at each decision and scheduled private reviews. The **decision** compares the utility of the four courses and submits when the margin exceeds a threshold (from Day 2) or at the Day 5 deadline.')
FIGR('architecture.png','Components of a virtual student.')
T('Elective courses and their generator settings',['Course','Mark baseline','True workload','True predictability','Prior workload / predictability'],[
 [f'C01 Data Practice',Pm['mark_base']['C01'],Pm['true_load']['C01'],Pm['true_pred']['C01'],f'{Pm["prior_load"]} / {Pm["prior_pred"]["C01"]}'],
 [f'C02 Software Design',Pm['mark_base']['C02'],Pm['true_load']['C02'],Pm['true_pred']['C02'],f'{Pm["prior_load"]} / {Pm["prior_pred"]["C02"]}'],
 [f'C03 Intelligent Systems',Pm['mark_base']['C03'],Pm['true_load']['C03'],Pm['true_pred']['C03'],f'{Pm["prior_load"]} / {Pm["prior_pred"]["C03"]}'],
 [f'C04 Interaction Research',Pm['mark_base']['C04'],Pm['true_load']['C04'],Pm['true_pred']['C04'],f'{Pm["prior_load"]} / {Pm["prior_pred"]["C04"]}']],widths=[4.2,2.4,2.4,2.8,3.8],
 note='Workload and predictability run from 0 to 1. Priors are what students believe before reading; Software Design’s workload is hidden (true 0.85, prior 0.5).')
P('The settings build in a realistic tension: Software Design has the highest estimated mark but a hidden heavy workload, while Interaction Research has lighter and more predictable work. Students learn about workload only through relayed experiences or senior replies.')
P(f'Figure {nf()} shows the virtual conditions. In the natural condition, students ask contacts questions and read relayed experiences shared in the group; an item read is appraised (accept, partly accept, uncertain or reject) and accepted items move the student’s belief towards the true value. In the independent condition, only the handbook and private review are available. For senior replies, twelve recipients drawn at random are run three times from the natural pre-submission state: with no reply, with excerpts (a weak update towards the true workload and predictability) and with excerpts plus personalised advice (a strong update, and for GPA-first students an added emphasis on workload risk). A1 removes scheduled review; A2 removes recall of updated beliefs at decision time. Year 3 students ask {Pm["y3_question_factor"]} times as many questions, and Year 3 GPA-first students require a {Pm["y3_gpa_margin_factor"]}-times larger margin before submitting, representing the higher stakes reported in the survey.')
FIGR('design.png','Virtual conditions.')
H2('4.3 Implementation')
P('The generator is implemented in about 200 lines of Python (vgen.py); a second script (vstats.py) computes every statistic and a third (vfigs.py) draws every figure. Each run is deterministic given the seed, so the whole document can be regenerated in seconds. Appendix A lists all parameters.')
H2('4.4 Project management and adaptation')
P('The example was developed in three steps: setting parameters from the questionnaire; implementing and checking the generator mechanisms one at a time; and generating, analysing and reporting the paired conditions. Parameters such as the mark baselines were adjusted so that the course distribution resembled a plausible elective, and every adjustment is recorded in Appendix A.')
# ---------- Chapter 5 ----------
H1('Chapter 5. Evaluation and Results')
H2('5.1 Evaluation approach and baselines')
P('Each comparison is paired by student. **Deviation from opening** compares a submission with the student’s own first choice; **paired difference** compares two conditions; a **new switch** is a student who keeps the opening choice in the baseline but switches in the treatment.')
H2('5.2 Results')
H3('5.2.1 Opening and final choices')
P(f'Table {nt()} and Figure {nf()} show openings and final submissions in the natural condition. Software Design dominated the openings ({N2["opening"][1]} and {N3["opening"][1]} of 30) because it had the highest estimated mark for most students. In the final submissions it was chosen by {N2["final"][1]} (Year 2) and {N3["final"][1]} (Year 3) students. In each cohort {len(N2["dev"])} students departed from their opening choice—S12 to Interaction Research and S18 to Data Practice—and both were GPA-first. All {N2["interest_kept"]} interest-led students kept their opening choice.')
T('Opening and final choices, natural condition (n = 30 per cohort)',['Course','Y2 opening','Y2 final','Y3 opening','Y3 final'],[
 ['C01 Data Practice',N2['opening'][0],N2['final'][0],N3['opening'][0],N3['final'][0]],['C02 Software Design',N2['opening'][1],N2['final'][1],N3['opening'][1],N3['final'][1]],
 ['C03 Intelligent Systems',N2['opening'][2],N2['final'][2],N3['opening'][2],N3['final'][2]],['C04 Interaction Research',N2['opening'][3],N2['final'][3],N3['opening'][3],N3['final'][3]],
 ['Deviation from opening','—',f'{len(N2["dev"])} (S12, S18)','—',f'{len(N3["dev"])} (S12, S18)']],widths=[5,2.6,2.8,2.6,2.8])
FIGR('courses.png','Opening and final choices by course in the natural condition.')
P(f'GPA priority shaped the outcome: {N2["gpa_top"]} of {N2["n_gpa"]} GPA-first students in Year 2 and {N3["gpa_top"]} of {N3["n_gpa"]} in Year 3 submitted the course with their highest estimated mark, against {N2["oth_top"]} of {N2["n_oth"]} and {N3["oth_top"]} of {N3["n_oth"]} other students.')
H3('5.2.2 Information and appraisal in the natural condition')
P(f'Table {nt()} summarises process measures. Every student consulted the handbook; {N2["event_students"]["sent"]} Year 2 and {N3["event_students"]["sent"]} Year 3 students sent at least one message. All twelve holders in each cohort shared their relayed experience in the group. Students appraised {ev(N2,"appraise")} and {ev(N3,"appraise")} items, accepting or partly accepting most of them (Figure {nf()}), and made {N2["updates"]} and {N3["updates"]} belief updates.')
T('Process measures, natural condition',['Measure','Year 2','Year 3'],[
 ['Handbook consultations',ev(N2,'handbook'),ev(N3,'handbook')],['Messages sent (students)',f'{ev(N2,"sent")} ({N2["event_students"]["sent"]})',f'{ev(N3,"sent")} ({N3["event_students"]["sent"]})'],
 ['Relayed experiences shared',ev(N2,'experience'),ev(N3,'experience')],['Items read',ev(N2,'read'),ev(N3,'read')],['Items appraised',ev(N2,'appraise'),ev(N3,'appraise')],
 ['Accept / partly / uncertain / reject',j([N2['stance'].get(k,0) for k in ('accept','partly','uncertain','reject')]),j([N3['stance'].get(k,0) for k in ('accept','partly','uncertain','reject')])],
 ['Belief updates (students)',f'{N2["updates"]} ({N2["update_students"]})',f'{N3["updates"]} ({N3["update_students"]})'],
 ['Scheduled private reviews (students)',f'{N2["reviews"]} ({N2["review_students"]})',f'{N3["reviews"]} ({N3["review_students"]})'],
 ['Students citing ≥1 / ≥2 sources at submission',f'{N2["cited_any"]} / {N2["cited2"]}',f'{N3["cited_any"]} / {N3["cited2"]}'],
 ['Workload question unresolved at submission (GPA-first)',f'{N2["unresolved"]} ({N2["unresolved_gpa"]})',f'{N3["unresolved"]} ({N3["unresolved_gpa"]})']],widths=[8.5,3.5,3.5])
FIGR('process.png','Stance towards appraised items (left) and unresolved workload questions at submission (right).')
H3('5.2.3 Natural compared with independent condition')
P(f'Table {nt()} compares the conditions. Final choices were almost identical: {len(I2["paired"])} student in each cohort chose differently (S12, who switched to Interaction Research only with peers). Without peers, students appraised only handbook entries ({ev(I2,"appraise")} and {ev(I3,"appraise")} items), made far fewer belief updates ({I2["updates"]} and {I3["updates"]} against {N2["updates"]} and {N3["updates"]}), and **every student submitted without having learned anything about workload** (30 of 30 unresolved in both cohorts). Timing changed little (Figure {nf()}).')
T('Natural and independent conditions compared',['Measure','Y2 natural','Y2 indep.','Y3 natural','Y3 indep.'],[
 ['C01 / C02 / C03 / C04 final',j(N2['final']),j(I2['final']),j(N3['final']),j(I3['final'])],
 ['Deviation from opening',len(N2['dev']),len(I2['dev']),len(N3['dev']),len(I3['dev'])],
 ['Paired difference (natural vs indep.)',f'{len(I2["paired"])} / 30','',f'{len(I3["paired"])} / 30',''],['Exact McNemar p',I2['mcnemar'],'',I3['mcnemar'],''],
 ['Submitted Day 2 / 3 / 4 / 5',j(N2['days']),j(I2['days']),j(N3['days']),j(I3['days'])],
 ['Belief updates',N2['updates'],I2['updates'],N3['updates'],I3['updates']],['Private reviews',N2['reviews'],I2['reviews'],N3['reviews'],I3['reviews']],
 ['Students citing ≥1 source',N2['cited_any'],I2['cited_any'],N3['cited_any'],I3['cited_any']],['Workload question unresolved',N2['unresolved'],I2['unresolved'],N3['unresolved'],I3['unresolved']]],widths=[5,2.6,2.6,2.6,2.6])
FIGR('natind.png','Day of submission in the natural and independent conditions.')
H3('5.2.4 Year 2 compared with Year 3')
P(f'With the same courses, network and marks, the cohorts chose almost identically. The differences lay in deliberation: Year 3 students sent {ev(N3,"sent")} messages against {ev(N2,"sent")}, and {len(N3["late"])} Year 3 students submitted on Day 3 or later against {len(N2["late"])} in Year 2; in both cohorts every late submitter was GPA-first. Year 3 also had more unresolved workload questions ({N3["unresolved"]} against {N2["unresolved"]}): although its students sent more messages, they read fewer items ({ev(N3,"read")} against {ev(N2,"read")}), so fewer of them encountered the relayed workload experiences.')
H3('5.2.5 Senior replies')
P(f'The same twelve students in each cohort received replies ({S2["gpa_recipients"]} and {S3["gpa_recipients"]} of them GPA-first). Table {nt()} and Figure {nf()} compare the three arms.')
T('Senior-reply arms for the twelve recipients',['Comparison (same student, two arms)','Year 2','Year 3'],[
 ['Excerpts vs no reply: different course',len(S2['diff_ex_nr']),len(S3['diff_ex_nr'])],
 ['Excerpts + advice vs no reply: different course',len(S2['diff_ad_nr']),len(S3['diff_ad_nr'])],
 ['Excerpts + advice vs excerpts: different course',len(S2['diff_ad_ex']),len(S3['diff_ad_ex'])],
 ['New switches with excerpts',len(S2['new_ex']),len(S3['new_ex'])],['New switches with excerpts + advice',len(S2['new_ad']),len(S3['new_ad'])],
 ['Exact McNemar p: advice vs no reply / advice vs excerpts',f'{S2["p_ad_nr"]} / {S2["p_ad_ex"]}',f'{S3["p_ad_nr"]} / {S3["p_ad_ex"]}'],
 ['GPA-first among new switchers',f'{S2["gpa_new"]} of {len(S2["new_ad"])}',f'{S3["gpa_new"]} of {len(S3["new_ad"])}'],
 ['Workload question unresolved: no reply / excerpts / advice',j(S2['unres']),j(S3['unres'])]],widths=[9.6,3,3])
FIGR('senior.png','Senior-reply arms: different courses in each pairwise comparison (left) and new switches (right).')
P(f'Excerpts alone changed no recipient’s course: their weak update narrowed the gap between courses without reversing it, although they resolved most workload questions. Adding personalised advice changed {len(S2["diff_ad_nr"])} (Year 2) and {len(S3["diff_ad_nr"])} (Year 3) courses, every one from Software Design to Interaction Research, and all of them new switches. Because the “advice vs no reply” and “advice vs excerpts” counts are identical, the effect in the virtual model comes entirely from the advice mechanism. With twelve recipients, these one-sided changes give p = {S2["p_ad_nr"]} and {S3["p_ad_nr"]}.')
H3('5.2.6 Memory and reflection components')
P(f'Table {nt()} reports the component analyses.')
T('Component analysis',['Measure','Y2 full','Y2 A1','Y2 A2','Y3 full','Y3 A1','Y3 A2'],[
 ['Paired difference vs full','—',len(A12['paired']),len(A22['paired']),'—',len(A13['paired']),len(A23['paired'])],
 ['Software Design final',N2['final'][1],A12['final'][1],A22['final'][1],N3['final'][1],A13['final'][1],A23['final'][1]],
 ['Submitted Day 3 or later',len(N2['late']),len(A12['late']),len(A22['late']),len(N3['late']),len(A13['late']),len(A23['late'])],
 ['Private reviews',N2['reviews'],A12['reviews'],A22['reviews'],N3['reviews'],A13['reviews'],A23['reviews']]],widths=[4.6,1.8,1.8,1.8,1.8,1.8,1.8])
FIGR('components.png','Late submission and private reviews under the component analyses.')
P(f'Removing scheduled review (A1) made students decide at once: no Year 2 student and only {len(A13["late"])} Year 3 student submitted after Day 2. In Year 3 this changed one choice: S18 committed on Day 2, before the workload information about Software Design had changed its ranking, and kept Software Design. Removing recall (A2) also changed one choice per cohort—S18 in Year 2 and S12 in Year 3 stayed with Software Design because the workload information they had read was no longer used at the decision.')
H2('5.3 Analysis')
H3('5.3.1 Why most virtual students kept their opening choice')
P('Most students’ openings already maximised their utility: Software Design’s estimated mark advantage was large for GPA-first students, and interest-led students chose their topic. Information could only change a choice when it concerned the courses at the top of a student’s ranking and when the student was open enough to accept it.')
H3('5.3.2 Learning that the alternative is lighter: S12, Year 2')
P('S12 is GPA-first with estimated marks of 80 for Software Design and 73 for Interaction Research, the course matching its interest. In the natural condition S12 read eight items, including a relayed experience that Interaction Research’s workload is light, and accepted it; its belief about that workload fell from 0.50 to 0.44. S12’s belief about Software Design was never updated, but the narrowed gap was enough: after waiting, it submitted Interaction Research on Day 4. In the independent condition S12 never read that experience and submitted Software Design.')
H3('5.3.3 Learning that the first choice is heavy: S18')
P('S18 is GPA-first with estimated marks of 76 for Software Design and 70 for Data Practice, the course matching its interest. In both cohorts S18 read relayed experiences reporting heavy workload in Software Design and accepted them, raising its workload belief from 0.50 to 0.71. Combined with its interest in Data Practice, the higher expected workload closed the six-point mark gap; S18 waited until the deadline and submitted Data Practice. Without scheduled review (A1, Year 3) or without recall (A2, Year 2), S18 submitted Software Design: the information was in memory, but without reflection it did not reach the decision.')
H3('5.3.4 Information that does not change the choice: S08, Year 3')
P('S08 is GPA-first with an estimated mark of 81 for Software Design, 10 points above any alternative. S08 read relayed experiences about Software Design’s heavy workload twice and accepted them, but the mark advantage still dominated, and S08 submitted Software Design at the deadline. The case shows why belief revision and choice change must be measured separately.')
H2('5.4 Limitations of the evaluation')
P('All results are virtual and follow from the generator’s rules and parameters. One network and one seed are used, so p-values describe the one-sidedness of paired changes in this generated population only. Changing mark baselines, update gains or reading probabilities would change the numbers (Appendix A).')
# ---------- Chapter 6 ----------
H1('Chapter 6. Discussion')
H2('6.1 Interpretation')
P('**Peers change what students know more than what they choose.** In the virtual model, peer exchange was the only source of workload information; it changed beliefs widely but choices rarely, because most openings were already well aligned with students’ priorities.')
P('**Advice matters through how strongly it updates beliefs.** Excerpts and advice carried the same facts, but the advice mechanism updated beliefs more strongly and, for GPA-first students, added weight to workload risk. This mirrors the hypothesis from the literature that goal-linked advice is more persuasive than generic information {{hattie,petty}}—here as a modelling assumption, not a finding.')
P('**Reflection carries information into the decision.** The component analyses show that information in memory affects a choice only if a reflection mechanism brings it back at the moment of decision.')
H2('6.2 Contribution and significance')
P('As a teaching example, the document demonstrates how to design paired conditions, define outcome and process measures, report denominators and use individual traces to explain counts. The same structure can be applied when real data are available.')
H2('6.3 Ethical, social and environmental implications')
P('Virtual results must never be presented as empirical findings; this document labels every page accordingly. The generator runs on a laptop in seconds and has negligible environmental cost.')
H2('6.4 Threats to validity')
P('The numbers are only as valid as the generator’s assumptions. Internal consistency is guaranteed by construction, but external validity is not claimed: the example illustrates analysis, not behaviour.')
# ---------- Chapter 7 ----------
H1('Chapter 7. Conclusions and Future Work')
H2('7.1 Conclusions')
B([f'**RQ1.** In the virtual data, peer communication changed beliefs far more than choices: {len(I2["paired"])} paired difference per cohort, while without peers no student learned about workload.',
   f'**RQ2.** Year 3 deliberated more—more messages and more late submitters—but chose almost the same courses as Year 2.',
   f'**RQ3.** Excerpts alone changed no recipient’s course; excerpts with advice changed {len(S2["diff_ad_nr"])} and {len(S3["diff_ad_nr"])} of twelve, all from Software Design to Interaction Research.',
   '**RQ4.** Removing scheduled review or recall changed one choice in the affected cohorts and made decisions earlier.'])
H2('7.2 Reflection')
P('A virtual-data generator makes every assumption explicit, which is its main value for teaching: students can change a parameter, rerun the generator and see which results move.')
H2('7.3 Future work')
B(['Vary the mark baselines and update gains to show students how sensitive each result is.','Generate several networks and seeds to illustrate sampling variability.','Replace the virtual data with real data, keeping the same analysis structure.'])
# ---------- references ----------
ns={}; exec(extract(TB,"REF={","FH('REFERENCES CITED')"),ns)
H1('References')
for k in ORDER:
    p=d.add_paragraph(); p.paragraph_format.left_indent=Cm(0.9); p.paragraph_format.first_line_indent=Cm(-0.9); runs(p,f'[{REFS[k]}]  '+ns['REF'][k],10)
# ---------- appendix ----------
H1('Appendix A. Generator parameters')
rows=[[k,json.dumps(v) if isinstance(v,dict) else v] for k,v in Pm.items()]
T('All parameters of the virtual-data generator',['Parameter','Value'],rows,widths=[5,10.5],fs=8.5)
P('Running `python vstats.py` regenerates every number in this document; `python vfigs.py en` regenerates every figure.')
d.save('/home/user/multia/thesis/virtual/Virtual_Course_Choice_Teaching_Example_EN.docx'); print('saved',CNT)
