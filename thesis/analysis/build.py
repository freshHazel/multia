from docx import Document
from docx.shared import Pt, Cm, RGBColor, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_COLOR_INDEX
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
import re
F='/tmp/claude-0/s/918753236982/scratchpad/work/fig/'
d=Document()
sec=d.sections[0]; sec.page_width=Cm(21); sec.page_height=Cm(29.7)
for m in ('left_margin','right_margin'): setattr(sec,m,Cm(2.54))
sec.top_margin=sec.bottom_margin=Cm(2.54)
st=d.styles['Normal']; st.font.name='Times New Roman'; st.font.size=Pt(12)
st.element.rPr.rFonts.set(qn('w:eastAsia'),'Times New Roman')
st.paragraph_format.line_spacing=1.5; st.paragraph_format.space_after=Pt(6)
for n,sz in (('Heading 1',16),('Heading 2',13),('Heading 3',12)):
    h=d.styles[n]; h.font.name='Times New Roman'; h.font.size=Pt(sz); h.font.bold=True; h.font.color.rgb=RGBColor(0,0,0)
    h.element.rPr.rFonts.set(qn('w:eastAsia'),'Times New Roman'); h.paragraph_format.space_before=Pt(12); h.paragraph_format.space_after=Pt(6)

def runs(p,text):
    # **bold**, [[placeholder]] highlighted
    for part in re.split(r'(\*\*.+?\*\*|\[\[.+?\]\])',text):
        if not part: continue
        if part.startswith('**'): r=p.add_run(part[2:-2]); r.bold=True
        elif part.startswith('[['): r=p.add_run('['+part[2:-2]+']'); r.font.highlight_color=WD_COLOR_INDEX.YELLOW
        else: p.add_run(part)
def P(text,align=True):
    p=d.add_paragraph(); runs(p,text)
    if align: p.alignment=WD_ALIGN_PARAGRAPH.JUSTIFY
    return p
def B(items,num=False):
    for t in items:
        p=d.add_paragraph(style='List Number' if num else 'List Bullet'); runs(p,t)
def H(t,l): d.add_heading(t,l)
tc=[0,0]
def caption(kind,text):
    tc[0 if kind=='Table' else 1]+=1
    p=d.add_paragraph(); r=p.add_run(f'{kind} {tc[0 if kind=="Table" else 1]}. '); r.bold=True; r.font.size=Pt(10)
    r=p.add_run(text); r.font.size=Pt(10); p.alignment=WD_ALIGN_PARAGRAPH.CENTER if kind=='Figure' else WD_ALIGN_PARAGRAPH.LEFT
def T(title,header,rows,note=None,widths=None):
    caption('Table',title)
    t=d.add_table(rows=1,cols=len(header)); t.style='Table Grid'; t.alignment=WD_TABLE_ALIGNMENT.CENTER
    for i,h in enumerate(header):
        c=t.rows[0].cells[i]; c.text=''; r=c.paragraphs[0].add_run(h); r.bold=True; r.font.size=Pt(10)
        sh=OxmlElement('w:shd'); sh.set(qn('w:fill'),'E7EEF7'); c._tc.get_or_add_tcPr().append(sh)
    for row in rows:
        cs=t.add_row().cells
        for i,v in enumerate(row):
            cs[i].text=''; pp=cs[i].paragraphs[0]; r=pp.add_run(str(v)); r.font.size=Pt(10)
            pp.paragraph_format.line_spacing=1.0
    for row in t.rows:
        for c in row.cells: c.paragraphs[0].paragraph_format.space_after=Pt(0); c.paragraphs[0].paragraph_format.line_spacing=1.0
    if widths:
        for row in t.rows:
            for i,w in enumerate(widths): row.cells[i].width=Cm(w)
    if note:
        p=d.add_paragraph(); r=p.add_run(note); r.italic=True; r.font.size=Pt(9)
    else: d.add_paragraph()
def FIG(f,text,w=15):
    p=d.add_paragraph(); p.alignment=WD_ALIGN_PARAGRAPH.CENTER; p.add_run().add_picture(F+f,width=Cm(w))
    caption('Figure',text)

# ---------- Title page ----------
for _ in range(4): d.add_paragraph()
p=d.add_paragraph(); p.alignment=WD_ALIGN_PARAGRAPH.CENTER
r=p.add_run('A Multi-Agent Simulation of University Students’ Course Selection Decision-Making Processes'); r.bold=True; r.font.size=Pt(20)
p=d.add_paragraph(); p.alignment=WD_ALIGN_PARAGRAPH.CENTER
r=p.add_run('Peer communication, senior-student advice and year of study in a survey-informed synthetic cohort'); r.italic=True; r.font.size=Pt(13)
for _ in range(3): d.add_paragraph()
for line in ['Zhirui Fan (2036848)','PSP409 MSc Dissertation Project','[[Programme name, School and University — author to confirm]]','[[Supervisor: author to confirm]]','[[Submission date: author to confirm]]']:
    p=d.add_paragraph(); p.alignment=WD_ALIGN_PARAGRAPH.CENTER; runs(p,line)
d.add_page_break()
# Abstract
H('Abstract',1)
P('Choosing an elective is a short decision process: a student forms a provisional preference, looks for information, interprets what peers and official sources say, and finally commits to one course. Enrolment records capture only the last step. This dissertation builds a multi-agent simulation that records the whole process for a synthetic cohort of 30 undergraduates choosing among four elective courses. Student profiles are derived from 74 completed questionnaires, including the finding that most respondents prioritise a course with a more secure grade when their GPA matters for postgraduate applications (52 of 74 agreed; 9 of 15 Year 2 and 15 of 21 Year 3 respondents). Each agent is played by Qwen3-14B-AWQ under a discrete-event scheduler that controls what each student can see, when they can act and what they have actually read. Three comparisons are run on the same students: (1) a natural condition with peer communication versus an independent condition without it, (2) a Year 2 cohort versus a Year 3 cohort with survey-based GPA priorities, and (3) no reply versus past-student experience excerpts versus excerpts plus personalised advice from a senior student, at full (30) and limited (12) reply coverage.')
P('Peer communication changed the decision process far more than the decision outcome. Natural-condition students exchanged 97 (Year 2) and 248 (Year 3) messages and 16 and 20 students respectively read peer messages before submitting, yet final choices were identical for all 30 Year 2 students and differed for 2 of 30 Year 3 students relative to the independent condition. Year 3 students communicated more and showed the only between-condition differences. Personalised senior advice had the clearest effect on the course actually submitted: relative to no reply, 9 students in each year switched away from a course they would otherwise have kept (exact McNemar p = 0.004 in each year), whereas the same excerpts without advice moved only 1 student per year. GPA-first students accounted for 7 of 9 (Year 2) and 8 of 9 (Year 3) of these switches, and most moved away from the course with the highest estimated mark towards a course described as more predictable. With 12 randomly allocated reply slots, 5 students per year switched, all of them among the recipients. The results show how a traceable simulation can separate exposure, interpretation and commitment, and suggest that the framing of advice, rather than the availability of information, is what turns information into a different choice.')
P('**Keywords:** course selection; multi-agent simulation; large language model agents; peer influence; personalised advice; decision process; synthetic population')
d.add_page_break()
# TOC
H('Table of Contents',1)
p=d.add_paragraph(); r=p.add_run()
for tag,txt in (('begin',None),(None,'TOC \\o "1-3" \\h \\z \\u'),('separate',None),(None,None),('end',None)):
    if tag:
        e=OxmlElement('w:fldChar'); e.set(qn('w:fldCharType'),tag); r._r.append(e)
    elif txt:
        e=OxmlElement('w:instrText'); e.set(qn('xml:space'),'preserve'); e.text=txt; r._r.append(e)
    else:
        t=OxmlElement('w:t'); t.text='Right-click and choose “Update Field” to build the table of contents.'; r._r.append(t)
d.add_page_break()

# ---------- Chapter 1 ----------
H('Chapter 1. Introduction',1)
P('Every term, undergraduates decide which elective courses to take. The decision looks simple in an enrolment system, where it appears as a single course code, but the process that produces it is not. A student may start with a provisional favourite, read the official handbook, ask a friend who took the course last year, hear a classmate describe an unexpectedly heavy workload, and still submit the original choice—now for different reasons. Another student may change course after a single conversation. Two identical enrolment records can therefore conceal very different decision paths.')
P('Research on elective and major choice has shown that students weigh interest, career relevance, difficulty and expected grades, and that information about courses can shift expectations and choices (Ting and Lee, 2012; Wiswall and Zafar, 2015). Peer effects in education are well documented but difficult to identify, because peers who talk to each other are rarely comparable with peers who do not (De Giorgi, Pellizzari and Redaelli, 2010). Generative agents built on large language models (LLMs) now make it possible to simulate populations whose members hold private memories, communicate in natural language and act over time (Park et al., 2023; Chuang et al., 2024). This dissertation uses that capability to build a controlled, fully traceable environment in which the same synthetic students can be observed under different information conditions.')
H('1.1 Scope',2)
P('The study concerns the **decision process** of undergraduates choosing one elective from a small set of courses within a fixed registration window. It covers three stages: forming a private preference, seeking and interpreting information (from handbooks, peers and senior students), and committing to a course. The population consists of 30 synthetic students whose characteristics are informed by 74 completed questionnaires from real students. The four elective courses are synthetic but are designed to reproduce realistic trade-offs between assessment format, workload, collaboration, feedback and expected grades.')
P('The study does not attempt to predict the enrolment of a real cohort, to evaluate the quality of real courses or to measure learning outcomes after enrolment. Its outputs are the actions, readings, appraisals, reasons and submissions generated by simulated students, which are analysed as evidence about how different information conditions shape a decision process.')
H('1.2 Problem statement',2)
P('Three problems motivate the work. First, **outcome records hide process.** Registration data show who chose which course but not what each student knew, when they knew it, or how they interpreted it; a peer comment that changed a student’s reasoning without changing the course leaves no trace. Second, **peer and advice effects are hard to isolate in the field.** Students who seek advice differ from those who do not, and it is rarely possible to observe the same student both with and without a particular conversation. Third, **student priorities differ systematically by stage of study.** In the survey conducted for this project, most respondents agreed that they would favour a course with a more secure grade when their GPA mattered for postgraduate applications, and the share was higher among Year 3 respondents (15 of 21) than Year 2 respondents (9 of 15). How such priorities interact with peer information and advice has not been examined at the level of individual decision paths.')
P('A simulation in which every message is logged, every reading is timestamped and every student can be re-run under a different condition addresses all three problems: it makes the process observable, it allows paired within-student comparisons, and it allows cohort characteristics to be varied while everything else is held constant.')
H('1.3 Research question and objectives',2)
P('The overarching research question is: **How do peer communication, senior-student advice and year of study shape the process by which simulated undergraduates form, revise and commit to an elective course choice?** It is broken down into four sub-questions:')
B(['**RQ1 (Natural vs independent).** When the same students start from the same private preference, how do their information seeking, timing of submission and final choice differ when peer communication is available compared with when they decide independently?',
   '**RQ2 (Year 2 vs Year 3).** How do a Year 2 cohort and a Year 3 cohort with survey-based GPA priorities differ in their initial preferences, communication behaviour and final choices?',
   '**RQ3 (Senior advice).** Holding the student and the pre-decision state constant, how does receiving no reply, past-student experience excerpts, or excerpts plus personalised senior advice change the course submitted and the unresolved questions at submission?',
   '**RQ4 (Coverage).** How does the effect of senior advice change when replies are available to a randomly selected subset of 12 students rather than to all 30?'])
P('The corresponding objectives are to (O1) derive a synthetic cohort from questionnaire data; (O2) implement an event-driven multi-agent environment that records what each agent sees, reads, believes and submits; (O3) run paired experiments for the three comparisons; and (O4) analyse both outcomes and processes at the level of individual students, using illustrative traces to explain aggregate counts.')
H('1.4 Approach',2)
P('The approach combines a student survey with a paired simulation design. The questionnaire (74 complete responses) identified the factors students prioritise, the sources they consult and trust, how they share information, and how GPA concerns vary by year. These aggregates were converted into the profile distribution of 30 synthetic students using largest-remainder allocation and a fixed random seed. Each student is an LLM agent (Qwen3-14B-AWQ served by vLLM) that receives only its own private context. A Python discrete-event scheduler advances simulated time from Day 0 to Day 5, offers each student a menu of legal actions (read, consult the handbook, message a contact, wait, reflect, submit) and records every event, model input, model output and state snapshot in SQLite. Students appraise each item they read claim by claim, citing the sentences they rely on.')
P('From a shared private-opening snapshot, each cohort is run in a natural and an independent condition. From each cohort’s pre-submission state, a senior-reply stage presents every student with three arms—no reply, excerpts only, excerpts plus advice—and records the course submitted in each. Because the same student appears in every arm, all comparisons are paired.')
H('1.5 Contribution and outcomes',2)
P('The dissertation makes four contributions:')
B(['**A traceable simulation framework for course choice.** The framework separates delivery, reading, appraisal, private reflection and submission, so that “a message arrived”, “the student read it”, “the student revised a judgment” and “the student submitted a different course” are recorded as distinct events.',
   '**A survey-grounded synthetic cohort design** in which Year 2 and Year 3 cohorts differ in the share of GPA-first students (18 and 21 of 30) in line with questionnaire responses, while all other inputs are held constant.',
   '**Paired evidence on three information conditions.** Peer communication substantially increased information exposure but changed few final choices; personalised senior advice changed the submitted course of 9 students per cohort, whereas the same experience excerpts without advice changed 1.',
   '**An analysis of why advice changes choices.** Traces show that advice reframed what “protecting GPA” meant—from choosing the highest estimated mark to avoiding unpredictable workload and grading—and that this reframing, rather than new facts alone, was decisive.'])
P('The main outcomes are the simulation code and stored runs, a set of paired result tables for both cohorts, and an interactive trace viewer through which any student’s decision path can be inspected event by event.')
H('1.6 Outline of the thesis',2)
P('Chapter 2 reviews related work on course choice, peer influence and LLM-based agent simulation and identifies the research gap. Chapter 3 describes the research design, methods, ethical considerations and feasibility. Chapter 4 presents the requirements, design and implementation of the simulation, together with project management. Chapter 5 reports the evaluation approach and results for the three comparisons and analyses individual decision traces. Chapter 6 interprets the findings, discusses their contribution and implications, and considers threats to validity.')
d.add_page_break()
# ---------- Chapter 2 ----------
H('Chapter 2. Literature Review',1)
H('2.1 Related work',2)
P('[[To be written by the author.]]')
H('2.2 Critical analysis and research gap',2)
P('[[To be written by the author.]]')
d.add_page_break()
# ---------- Chapter 3 ----------
H('Chapter 3. Research Methodology',1)
H('3.1 Research design',2)
P('The study follows a two-phase, design-and-experiment approach. **Phase 1** is a cross-sectional questionnaire that establishes what students value, whom they consult and how their priorities vary by year. **Phase 2** is a computational experiment in which a synthetic cohort informed by Phase 1 is simulated under controlled conditions. The experiment uses a **paired (within-subject) design**: the unit of comparison is the same synthetic student under two or more conditions, with the profile, contact network, course materials, schedule and random seed held constant. This removes between-student differences from every comparison, which is the main obstacle to identifying peer and advice effects in field data.')
P('Three factors are manipulated (Table 1). Communication condition is manipulated by running each cohort twice from the same private-opening snapshot. Year of study is manipulated by generating two complete cohorts that differ only in academic year and in the survey-based share of GPA-first students. Reply content and coverage are manipulated in a dedicated senior-reply stage that starts from each cohort’s pre-submission state.')
T('Experimental factors and conditions',['Factor','Levels','What is held constant','Research question'],[
 ['Communication','Natural (peer contact available) vs Independent (peer contact disabled)','Private opening, profiles, contacts, handbook, schedule, deadline','RQ1'],
 ['Year of study','Year 2 cohort vs Year 3 cohort','Course set, mark estimates, network rules, model, seed','RQ2'],
 ['Senior reply content','No reply vs Experience excerpts only vs Excerpts + personalised advice','Pre-submission state, student’s question, excerpts','RQ3'],
 ['Reply coverage','12 randomly selected recipients vs all 30','Reply material and drawing rule','RQ4']],widths=[3,5.2,5.3,2.2])
P('The design yields eight runs per study: for each of the two cohorts, a natural run, an independent run, a full-coverage senior-reply run (three arms × 30 students) and a limited-coverage senior-reply run (three arms × 30 students, 12 eligible for replies).')
H('3.2 Methods and justification',2)
H('3.2.1 Questionnaire',3)
P('An online questionnaire collected 74 complete responses. It covered year and major (Q1–Q2), academic goals (Q3), past experience of choosing electives (Q4), the four most important factors in elective choice (Q5), six trade-off statements rated on five-point agreement scales (Q6), information channels (Q7), trust in sources (Q8), the number of people consulted (Q9), sharing style (Q10), sources of workload information (Q11) and triggers for reconsidering a choice in the first week (Q12). A ranking task (Q13–Q16) asked respondents to rank three electives, read the same six peer comments and rank again with reasons; 70 responses provided valid paired rankings. Each item was analysed with its own valid denominator.')
P('Table 2 summarises the findings that directly shaped the simulation. Difficulty, career relevance, interest and expected grades were the most frequently selected factors; official descriptions and students who had taken the course were the two most frequently used sources; and nearly half of respondents had previously changed an elective choice after receiving new information. Most importantly for the year comparison, 52 of 74 respondents agreed or strongly agreed that “when GPA matters for postgraduate applications, I prioritise a course with a more secure grade, even if another is more interesting or easier”; agreement was 9 of 15 among Year 2 and 15 of 21 among Year 3 respondents.')
T('Questionnaire findings used in the simulation design (n = 74 unless stated)',['Item','Finding','Use in the simulation'],[
 ['Q3 Goals (n = 73)','43 chose “maintain a high GPA for postgraduate application”; 34 career skills; 20 interest','Goal statements in profiles'],
 ['Q4 Past choices','36 had changed a choice after new information; 31 reconsidered but kept it','Prior-experience field of profiles'],
 ['Q5 Factors (up to 4)','Difficulty 48, career relevance 46, interest 44, expected grades 40, assessment format 25','Seven decision weights; course attributes'],
 ['Q6 GPA trade-off','52 agree (Year 2: 9/15; Year 3: 15/21)','Share of GPA-first students per cohort'],
 ['Q7 Channels','Official descriptions 50, past students 47, grade distributions 46','Handbook, peer messages, senior replies'],
 ['Q9 People consulted','0: 5; 1–2: 27; 3–5: 35; 6–10: 5; >10: 2','Size of each student’s contact list'],
 ['Q10 Sharing style','48 mainly share with close friends','Sharing style (20 of 30 agents)'],
 ['Q12 Reconsideration triggers','Workload and assessment most frequent','Week-one triggers; topics of questions']],widths=[3.4,7,5.3])
H('3.2.2 Synthetic cohort',3)
P('Survey aggregates were converted into 30 synthetic profiles by multiplying each category share by 30, allocating the integer parts and assigning the remaining places by largest remainder. A fixed seed (42) then assigned categories to student identifiers (S01–S30) and sampled directed contacts within each discussion-size band. Each profile contains a goal, interests and career themes, major and completed courses, weekly free hours and unavailable time slots, seven decision weights (interest, career, teaching, workload, grade, assessment, teamwork), grade-risk sensitivity, self-efficacy, openness to evidence, peer-influence sensitivity, a decision style, trust in seven source types and a sharing style.')
P('Six students in each cohort are interest-led; the other 24 face practical trade-offs. Following Q6, GPA-first students are drawn from these 24: **18 in the Year 2 cohort** (9/15 × 30) and **21 in the Year 3 cohort** (15/21 × 30). A GPA-first student’s goal reads “Protect my GPA for applications. I usually give a credible difference in expected marks more weight than topic or assessment preferences,” with a grade weight between 0.85 and 0.99. Every student also holds a personal estimated mark for each course, drawn around course baselines (Data Practice 68, Software Design 77, Intelligent Systems 62, Interaction Research 71, ±4 per student). Estimated marks are visible to the student and can be updated by appraisal.')
H('3.2.3 Agent model and environment',3)
P('Each synthetic student is played by Qwen3-14B-AWQ (Qwen Team, 2025), served with vLLM (Kwon et al., 2023) at temperature 0 with an 8,192-token context. An open-weights model was chosen because it can be run on university GPUs, its exact revision can be fixed, and every prompt and response can be stored for replay. At each decision point the model receives only the information available to that student at that moment—its profile, course cards, eligible options, its own memory of what it has read, and its current inbox previews—and must answer in a JSON schema that restricts it to the legal actions. A Python scheduler, not the model, controls time, access and the rules of the registration window. This division keeps the experimental conditions under the researcher’s control while leaving the substantive judgments to the agent.')
H('3.2.4 Measures',3)
P('The analysis uses outcome measures and process measures. **Outcome measures** are (a) the course submitted; (b) **deviation from opening**, i.e. whether the submitted course differs from the student’s private-opening first choice; (c) **paired difference**, i.e. whether the same student submits different courses in two conditions; and (d) **new switch**, i.e. a student who keeps the opening choice in the baseline condition but submits another course in the treatment condition. **Process measures** are the day of submission; messages sent; peer messages actually read; handbook consultations; claim-level appraisals; private reconsiderations; and, in the senior-reply stage, the topics of each student’s question and whether an important question remained unresolved at submission. Process events are classified as before or after each student’s own submission, so that only information available while the choice was still open counts towards the decision.')
H('3.2.5 Analysis',3)
P('Comparisons are paired by student identifier. For binary outcomes (deviation from opening) under two conditions, the exact McNemar test (McNemar, 1947) is reported on the discordant pairs; because all agents share one network and one seed, the p-values are used to describe how one-sided the paired changes are rather than to generalise to a population. Counts are always reported with their denominators. Quantitative patterns are complemented by close reading of individual traces—the messages a student read, its appraisals, its private assessment and its stated reason at submission—selected to explain how a given count arose.')
H('3.3 Ethical, legal and risk considerations',2)
P('**Human participants.** Only the questionnaire involved human participants. Responses were anonymous and are used in aggregate form only; no individual response is reproduced in the simulation, because each profile field is allocated independently from marginal distributions, so no synthetic student corresponds to a real respondent. [[Author to confirm: ethics approval status/reference number, consent procedure, recruitment channel, data storage and retention arrangements.]]')
P('**Synthetic agents.** The simulated students, courses, peer accounts and senior replies are synthetic. Names are randomly generated and do not refer to real people. Results are reported as properties of the simulated population and are not presented as predictions about real students or real courses.')
P('**Legal and licensing.** Qwen3 is released under the Apache 2.0 licence, and vLLM, SQLite and the Python libraries used are open-source. All model inference ran on university high-performance computing (HPC) resources; no student data or prompts were sent to third-party services.')
P('**Risks.** LLM agents may reproduce stereotypes or produce fluent but unsupported statements. These risks were mitigated by constraining outputs to schemas, requiring appraisals to cite sentence identifiers from material the student had actually read, keeping the observer’s course ranking hidden from agents, and storing every input and output for audit. A further risk is over-interpretation of simulated results; this is addressed by paired reporting, explicit denominators and the threats discussed in Section 6.4.')
H('3.4 Feasibility and limitations',2)
P('**Feasibility.** A 14-billion-parameter model quantised with AWQ fits on a single 24 GiB NVIDIA RTX 3090. Natural-condition runs require several hours of GPU time because every student acts and appraises repeatedly; independent runs and senior-reply runs require minutes to about two hours. Jobs were submitted to two RTX 3090 partitions through Slurm with dependencies, so that each stage started automatically from the verified output of the previous one. The complete set of runs therefore fitted within the project timeline.')
P('**Methodological limitations.** The design deliberately trades breadth for control. It studies one cohort size (30 students), one contact network generated from one seed, four synthetic courses and one language model. These choices make every comparison exactly paired and every event traceable, but they limit how far magnitudes can be generalised. The questionnaire informs marginal distributions; it does not supply the joint distribution of traits within real individuals. These limitations are revisited in Sections 5.4 and 6.4.')
d.add_page_break()
# ---------- Chapter 4 ----------
H('Chapter 4. Design and Implementation',1)
H('4.1 Requirements and design goals',2)
P('Requirements were derived from the research questions and from the need to make every claim in the analysis checkable against the raw record.')
T('Requirements',['ID','Requirement','Rationale'],[
 ['R1','Each agent sees only its own profile, memory, inbox previews and the materials it has opened','Information conditions must be controlled; no leakage between students'],
 ['R2','Delivery, reading, appraisal, reflection and submission are separate, timestamped events','“Arrived”, “read”, “believed” and “chose” must be distinguishable'],
 ['R3','Paired conditions start from an identical, hash-verified snapshot','Within-student comparisons'],
 ['R4','The scheduler enforces the registration window, eligibility and action budget','Rules are part of the design, not of the model’s judgment'],
 ['R5','Model outputs follow JSON schemas; appraisals cite sentence identifiers','Machine-checkable, auditable reasoning'],
 ['R6','All prompts, responses and state snapshots are stored','Offline replay and audit'],
 ['R7','Profiles and networks are reproducible from the seed','Repeatability'],
 ['R8','Traces can be browsed per student','Qualitative analysis and presentation']],widths=[1.2,8,6.5])
P('Four design goals follow: **control** (the researcher, not the model, sets conditions and rules), **traceability** (every number can be traced to events), **comparability** (conditions differ in one factor at a time) and **realism within scope** (agents face the trade-offs reported by real students).')
H('4.2 Design',2)
H('4.2.1 Overall architecture',3)
P('The system has four layers. The **scenario layer** generates the cohort, contact network, courses and private materials from survey aggregates and the seed. The **simulation engine** holds a time-ordered event queue and, at each event, builds the student’s visible context, calls the model, validates the answer and applies its consequences. The **model layer** serves Qwen3-14B-AWQ through vLLM. The **storage and analysis layer** writes events, calls and snapshots to SQLite and produces per-student trajectories, conversation records and summary tables; a React front-end displays profiles, timelines, information flow and decision evolution for each student.')
P('Conceptually, each agent follows a **profile → memory → communication → decision** cycle. The profile sets goals and weights; memory holds only what the student has read or experienced; communication supplies claims that can be adopted, qualified or set aside; and the decision is a submission among eligible courses together with a stated reason.')
H('4.2.2 Courses and registration window',3)
T('Elective courses presented to students',['Course','Assessment','Collaboration','Timing / feedback','Mean estimated mark'],[
 ['C01 Data Practice','Project and presentation','Individual or group project','End-of-term project; milestone comments','68'],
 ['C02 Software Design','Three design exercises','Individual submissions','Staggered deadlines; written feedback','77'],
 ['C03 Intelligent Systems','Lab work and written exam','Individual exam','Weekly labs and final exam; lab feedback','62'],
 ['C04 Interaction Research','Case report and oral presentation','Individual','Later in term; report feedback','71']],
 note='Course cards state that weekly hours and expected grades are not known from the handbook; estimated marks are each student’s personal estimates (baseline ±4).',widths=[3.3,3.4,3,4,2.2])
P('Software Design offers the highest estimated mark for 28 of 30 students and features individual work and staggered deadlines, which makes it attractive to GPA-first students and to those avoiding group coordination; its real cost—debugging time and unanticipated marking cases—is not in the handbook and can only be learned from people who have taken it. The course set thus contains a realistic tension between a visible advantage and a hidden risk.')
P('The registration window runs from Day 0, 09:00 to Day 5, 17:00. Days 0 and 1 form a **deliberation period** in which students can read, consult, message and reflect; submission opens on Day 2 at 09:00. A submission locks the course. Any student who has not submitted by the deadline is asked to submit at 17:00 on Day 5. Each student has up to 10 regular autonomous actions; private openings, invited replies, encounters, inbox windows and the final deadline event are handled separately.')
H('4.2.3 Decision cycle',3)
B(['**Private opening (Day 0, 09:00).** Each student states a first choice, the closest alternative, reasons, the trade-off between them, open questions and confidence.',
   '**Action opportunities.** At scheduled times the student chooses among the legal actions: read a message, consult the handbook, send a message to a contact or group, wait, or (after Day 2, 09:00) submit.',
   '**Delivery and reading.** Messages are delivered to inboxes with a short preview; the body enters the student’s memory only when the student reads it. Encounters between students with overlapping schedules occur at a baseline rate of 0.25 per student-day.',
   '**Claim-level appraisal.** After reading, the student evaluates up to three claims, each citing one to four sentence identifiers, with a stance (accept, partly accept, uncertain, reject, not relevant to me), an action (update, tentative update, maintain) and a confidence level.',
   '**Private reconsideration.** Students can schedule a review in which they revisit their preference and earlier appraisals without new input.',
   '**Submission.** The student submits an eligible course with a reason; the course is then locked.'],num=True)
P('An observer score combining the seven weights with the student’s current beliefs ranks the four courses for analysis only; agents never see it.')
H('4.2.4 Natural and independent conditions',3)
P('Both conditions start from the same hash-verified private-opening snapshot. In the **natural condition**, students may message contacts, post in the student group, reply to messages and talk during encounters. In the **independent condition**, the scheduler disables all new peer exchange after the opening; students retain the handbook, waiting and private reconsideration, and face the same deadline and submission rules.')
H('4.2.5 Senior-reply stage',3)
P('The senior-reply stage starts from the natural condition’s pre-submission state. Every student is offered the chance to ask senior students a question and chooses one or two topics (workload, assessment, teaching, fit, timing). Each student is then run in three arms:')
B(['**No reply.** The student receives no answer, writes a private assessment (case for the original choice, case for the alternative, judgment) and submits.',
   '**Excerpts only.** The student receives first-hand accounts from past students of the courses concerned, selected for the topics asked, then writes the private assessment and submits.',
   '**Excerpts + personalised advice.** The student receives the same excerpts plus a short reply from a senior student that interprets them in the light of the student’s stated question and trade-off, then writes the private assessment and submits.'])
P('After submitting in each arm, the student reports whether an important question remains unresolved. In the **full-coverage** run all 30 students can receive replies. In the **limited-coverage** run only 12 students, drawn at random with a fixed rule, receive replies; the others are given the no-reply experience in all arms. The same 12 identifiers are drawn for both cohorts, which keeps the year comparison paired.')
H('4.3 Implementation',2)
P('The system is implemented in Python 3.12. The main components and their responsibilities are listed in Table 6.')
T('Main implementation components',['Component','Responsibility'],[
 ['design.py / population.py','Survey-based allocation, profile generation, contact network, observer scores'],
 ['year3.py (cohort settings)','Year 2 and Year 3 cohort settings: GPA-first counts, goal text, grade weights, estimated marks'],
 ['materials.py','Course cards, handbook entries, private prior experiences, past-student accounts'],
 ['model.py','Builds each student’s visible context and the schema of legal actions'],
 ['engine.py','Event queue, scheduling of opportunities and encounters, deadline enforcement, state snapshots'],
 ['appraisal_v2.py','Claim-level appraisal: evidence-ID checks, stance–action rules, belief updates'],
 ['message_submission.py','Senior-reply stage: questions, excerpts, advice, private assessment, submission, remaining questions'],
 ['report.py / analysis scripts','Trajectories, conversation outcomes, message life-cycles, paired summaries'],
 ['React front-end','Per-student profile, timeline, information-flow and decision-evolution views']],widths=[4.5,11.2])
P('**Event engine.** Events are stored in a queue table (identifier, simulated minute, kind, actor, payload, parent). The engine repeatedly takes the earliest pending event, builds the actor’s visible context, calls the model if a decision is required, validates the response against the schema, writes follow-up events (for example, a send creates a delivery; a read creates an appraisal) and stores a snapshot of the actor’s state. Each run of 30 students produced roughly 1,500–3,000 events in the natural condition.')
P('**Model serving and constraints.** vLLM serves the model locally on the GPU node; every request includes the schema and the seed, and the engine records the context hash, the full visible input, the response, token usage and latency. Because temperature is 0 and inputs are stored, any run can be replayed offline from the stored responses to confirm that the state evolution is reproduced exactly.')
P('**Appraisal rules.** A full update moves a belief to the stated target value; a tentative update moves it at most 0.05 towards the target; “reject” and “not relevant to me” maintain the belief. Higher workload values denote heavier expected burden. Evidence identifiers must refer to sentences in material the student has read; claims that fail this check are not applied.')
P('**Pairing checks.** Before an independent or senior-reply run starts, the engine verifies the code hash, model revision, pair identifier and the hash of the snapshot it inherits; a mismatch stops the run. This guarantees that the compared runs genuinely share their starting point.')
P('**HPC deployment.** Code was deployed to the university cluster with rsync over SSH; each experiment was a Slurm batch job requesting one RTX 3090 GPU, 48 GB memory and a time limit. Natural runs took about five (Year 2) and seven and a half (Year 3) hours of wall-clock time including the subsequent stages; job dependencies chained natural → independent → full-coverage reply → limited-coverage reply.')
P('**Trace viewer.** The front-end, built with React and bundled as a static page, displays each student’s profile, a timeline of events, conversations grouped by thread with read receipts, and the evolution of the private leaning. Any appraisal can be opened to show the cited sentences.')
H('4.4 Project management and adaptation',2)
P('The project was managed iteratively in four phases: (1) questionnaire design, distribution and analysis; (2) design of the synthetic cohort and environment, with small local test runs; (3) formal HPC runs of the natural and independent conditions, analysed for the oral presentation; and (4) extension of the design to year-of-study cohorts and senior replies. Source code was kept under Git, and each formal run recorded the code revision, model revision and configuration in a manifest stored with its database.')
P('The main adaptation followed the oral presentation, where the absence of a year-group comparison and the importance of predictable grades for students approaching postgraduate applications were identified as the most valuable directions for further work. The design was therefore extended in three ways: separate Year 2 and Year 3 cohorts of 30 students each, with GPA-first shares taken from the questionnaire; personal estimated marks for every course; and a senior-reply stage that separates the effect of experience information from that of personalised advice. To reflect the realistic constraint that not every student can obtain an answer from a senior, a limited-coverage condition with 12 randomly chosen recipients was added.')
P('Risks were tracked throughout. GPU queue delays were mitigated by using two RTX 3090 partitions and by chaining dependent jobs; long runs were protected by storing every event, so that analysis could proceed from intermediate databases; and the risk of comparing runs that did not share a starting point was removed by the hash-based pairing checks described in Section 4.3.')
d.add_page_break()
# ---------- Chapter 5 ----------
H('Chapter 5. Evaluation and Results',1)
H('5.1 Evaluation approach and baselines',2)
P('Each research question is evaluated against an explicit paired baseline (Table 7). All runs use the same 30 student identifiers, model revision, temperature and seed. Process events are counted only if they occurred before the student’s own submission unless stated otherwise.')
T('Baselines and measures',['RQ','Treatment','Baseline','Primary measures'],[
 ['RQ1','Natural condition','Independent condition of the same cohort','Paired difference in final course; deviation from opening; submission day; pre-submission exposure'],
 ['RQ2','Year 3 cohort','Year 2 cohort','Opening preferences; communication volume; final choices; between-condition differences'],
 ['RQ3','Excerpts only; Excerpts + advice','No reply (same student, same state)','New switches; deviation from opening; unresolved questions'],
 ['RQ4','12 reply slots','30 reply slots','New switches among recipients and in the cohort']],widths=[1.2,3.5,4.5,6.5])
P('A useful distinction runs through all results: **deviation from opening** compares the submission with the student’s own first choice, whereas **paired difference** compares two conditions. A student who switches in both conditions deviates from the opening but shows no paired difference; such a switch reflects the student’s own reconsideration rather than the manipulated factor.')
H('5.2 Results',2)
H('5.2.1 Initial preferences in the two cohorts',3)
T('Private-opening first choices by cohort (n = 30 per cohort)',['Course','Year 2','Year 3'],[
 ['C01 Data Practice','4','3'],['C02 Software Design','22','23'],['C03 Intelligent Systems','2','2'],['C04 Interaction Research','2','2']],widths=[6,3,3])
P('Software Design dominated the opening preferences in both cohorts (22 and 23 of 30). The two cohorts’ openings were identical for 29 of 30 students; the exception, S18, preferred Data Practice in Year 2 and Software Design in Year 3, where S18 was assigned GPA-first. Among GPA-first students, 14 of 18 (Year 2) and 17 of 21 (Year 3) opened with Software Design, the course with the highest estimated mark for 28 of 30 students. Interest-led students opened with the course matching their interest (Software Design or Intelligent Systems).')
H('5.2.2 Natural versus independent condition (RQ1)',3)
T('Final choices in the natural and independent conditions',['Course','Y2 Natural','Y2 Independent','Y3 Natural','Y3 Independent'],[
 ['C01 Data Practice','3','3','3','2'],['C02 Software Design','23','23','25','24'],['C03 Intelligent Systems','2','2','1','2'],['C04 Interaction Research','2','2','1','2'],
 ['Deviation from opening','2 (S01, S11)','2 (S01, S11)','2 (S03, S11)','2 (S01, S11)'],
 ['Paired difference (natural vs independent)','0 / 30','','2 / 30 (S01, S03)','']],widths=[5,2.6,2.6,2.6,2.6])
P('In Year 2 the two conditions produced the same final course for all 30 students. Two students deviated from their opening (S01 from Data Practice to Interaction Research; S11 from Interaction Research to Software Design), but they did so identically in both conditions, so the change stems from their own reconsideration rather than from peer contact. In Year 3, two students submitted different courses in the two conditions: S03 moved from Intelligent Systems to Software Design only in the natural condition, and S01 moved from Data Practice to Interaction Research only in the independent condition (Section 5.3 analyses both traces). The number of students deviating from their opening was the same in both conditions (2 of 30; exact McNemar p = 1.00 in each cohort).')
FIG('fig1.png','Day of submission in the natural and independent conditions. Submission opens on Day 2 at 09:00; Day 5 includes the 17:00 deadline.')
P('Timing differed modestly. In both conditions about two-thirds of students submitted as soon as the window opened on Day 2 and most of the rest at the Day 5 deadline (Figure 1). Natural-condition students submitted at the deadline slightly more often (11 vs 9 in Year 2; 9 vs 8 in Year 3), and in Year 3 three natural-condition students submitted during Day 3 after inbox windows, a pattern absent from the independent condition.')
T('Information activity before each student’s own submission: events (distinct students)',['Activity','Y2 Natural','Y2 Independent','Y3 Natural','Y3 Independent'],[
 ['Student messages sent (all times)','97','0','248','0'],
 ['Messages sent before own submission','76 (14)','0','216 (19)','0'],
 ['Peer messages read','104 (16)','0','263 (20)','0'],
 ['Handbook consultations','81 (25)','73 (26)','93 (29)','75 (28)'],
 ['Claim-level appraisals','209 (27)','73 (26)','389 (30)','75 (28)'],
 ['Private reconsiderations','12 (6)','24 (11)','10 (8)','17 (10)']],
 note='Counts are events; figures in parentheses are numbers of distinct students. Reads count message–recipient events.',widths=[5.2,2.6,2.6,2.6,2.6])
P('The process differed far more than the outcome (Table 10). In the natural condition, 16 (Year 2) and 20 (Year 3) students read at least one peer message before submitting, and appraisal activity was roughly three and five times that of the independent condition. Most messages travelled through direct messages (56 in Year 2; 180 in Year 3) and encounters (37; 59), with few group posts. Handbook use was similar in both conditions, so peer contact added to, rather than replaced, official information. Without peers, students relied more on private reconsideration: 11 and 10 independent students scheduled reviews of their own reasoning, against 6 and 8 in the natural condition.')
H('5.2.3 Year 2 versus Year 3 (RQ2)',3)
P('With almost identical openings, the cohorts differed mainly in behaviour. The Year 3 cohort sent 2.6 times as many messages (248 vs 97), more of its students read peers before submitting (20 vs 16), and every Year 3 student appraised at least one item before submitting (30 vs 27). Only the Year 3 cohort showed differences between the natural and independent conditions (2 of 30 vs 0 of 30). Final natural-condition choices differed between the cohorts for three students (S01, S03, S18).')
P('GPA priority shaped outcomes in both cohorts in a similar way. In the natural condition, 15 of 18 Year 2 and 18 of 21 Year 3 GPA-first students submitted the course with their highest estimated mark, compared with 8 of 12 and 7 of 9 other students; the corresponding figures in the independent condition were 15 of 18, 8 of 12, 18 of 21 and 6 of 9. Software Design was the final choice of 23 (Year 2) and 25 (Year 3) natural-condition students.')
H('5.2.4 Senior replies (RQ3)',3)
P('Every student in both cohorts chose to ask senior students a question. Questions concentrated on assessment (29 of 30 in Year 2; 30 of 30 in Year 3) and workload (28 of 30 in each), with a few on fit and teaching—consistent with the survey, in which difficulty and expected grades were among the leading factors.')
FIG('fig2.png','Students submitting a course other than their private-opening choice in each senior-reply arm (n = 30 per cohort).',13)
T('Senior-reply arms: paired comparisons within each cohort (n = 30)',['Comparison','Year 2','Year 3'],[
 ['Deviation from opening: no reply / excerpts / excerpts + advice','3 / 4 / 12','2 / 3 / 11'],
 ['Excerpts vs no reply: new switches (exact McNemar p)','1 (p = 1.00)','1 (p = 1.00)'],
 ['Excerpts + advice vs no reply: new switches (p)','9 (p = 0.004)','9 (p = 0.004)'],
 ['Excerpts + advice vs no reply: paired differences','9','10'],
 ['Excerpts + advice vs excerpts: discordant pairs (p)','9 vs 1 (p = 0.021)','9 vs 1 (p = 0.021)'],
 ['GPA-first students among advice-induced switches','7 of 9','8 of 9'],
 ['Unresolved important question at submission: no reply / excerpts / advice','2 / 2 / 0','3 / 4 / 1']],widths=[9,3.3,3.3])
P('Experience excerpts alone barely changed submissions: one student per cohort switched (S11 in Year 2; S10 in Year 3). Adding personalised advice to the same excerpts produced nine new switches in each cohort—students who kept their opening choice with no reply but submitted another course after receiving advice—and no student moved in the opposite direction (exact McNemar p = 0.004). In Year 3 one further student (S28), who already departed from the opening with no reply, changed course again with advice. Compared directly with the excerpts arm, advice produced nine changes against one in the other direction in each cohort (p = 0.021). Advice also resolved questions: the number of students submitting with an important question unresolved fell from 2 to 0 (Year 2) and from 3 to 1 (Year 3).')
T('Direction of advice-induced changes (submission with no reply → with advice)',['Change','Year 2','Year 3'],[
 ['Software Design → Interaction Research','5','3'],['Software Design → Data Practice','2','2'],['Software Design → Intelligent Systems','1','2'],
 ['Interaction Research → Intelligent Systems','0','2'],['Data Practice → Interaction Research','1','1'],['Total','9','10']],widths=[8,3,3])
P('The changes were directional. Eight of nine changes in Year 2 and seven of ten in Year 3 moved away from Software Design, the course with the highest estimated mark, most often towards Interaction Research. GPA-first students were over-represented: 7 of 18 GPA-first Year 2 students switched (39%) against 2 of 12 others (17%); in Year 3 the figures were 8 of 21 (38%) and 1 of 9 (11%). The reasons given at submission repeatedly cited the past-student report of 12–14 hours a week of debugging in Software Design, marks of 58 and 62 on the later exercises, and the more predictable workload and sample-based marking in Interaction Research—but, as the next section shows, the same excerpts without advice rarely led to a switch.')
H('5.2.5 Reply coverage (RQ4)',3)
FIG('fig3.png','New switches relative to the no-reply arm with 12 randomly allocated reply slots and with replies for all 30 students.',12)
P('With 12 reply slots, 5 students in each cohort switched relative to no reply (Year 2: S06, S09, S13, S20, S25; Year 3: S04, S06, S13, S20, S25), and in Year 3 one further recipient (S28) changed course again, giving 5 of 12 and 6 of 12 changed submissions among recipients. No non-recipient changed. These were exactly the recipients who also switched under full coverage, so the effect scaled with the number of students reached rather than spilling over: reducing coverage from 30 to 12 reduced new switches from 9 to 5 in each cohort (Figure 3).')
H('5.3 Analysis',2)
P('Three traces illustrate the mechanisms behind the aggregate results. Each is taken directly from the event record; quoted text is the agent’s own output or the material it read.')
H('5.3.1 How advice turns information into a different choice: S09, Year 2',3)
P('S09 is a GPA-first Software Engineering student with seven free hours a week and estimated marks of 78 for Software Design and 67 for Interaction Research. S09 opened with Software Design and asked seniors about “the workload and grading in C02 (Software Design) and C04 (Interaction Research)”, stating the trade-off as workload and grading reliability. The three arms unfolded as follows:')
B(['**No reply.** S09’s private judgment was that Software Design “is more favorable for protecting your GPA due to its structured assessment and potentially more predictable grading”; S09 submitted Software Design.',
   '**Excerpts only.** S09 read that debugging the second and third Software Design exercises “took me twelve to fourteen hours a week”, that marks on the last two exercises were 58 and 62, and that an Interaction Research student spent “three or four hours a week on the report” and could compare their work with “a sample report and marking comments”. S09’s judgment still favoured Software Design “due to its potentially more predictable grading and workload”, and S09 again submitted Software Design.',
   '**Excerpts + advice.** The senior replied that Software Design “had uneven workload… while C04 had more predictable work… Based on grading reliability and workload predictability, C04 may better protect your GPA.” S09’s judgment reversed—Interaction Research “appears to be the more favorable option”—and S09 submitted Interaction Research despite an estimated mark 11 points lower.'])
P('The facts were identical in the second and third arms. What changed was that the advice connected those facts to S09’s own goal and **redefined what protecting GPA meant**: not the highest estimated mark, but lower exposure to workload spikes and unpredictable marking. The same pattern appears in the reasons of other switchers; S06, for example, wrote that although Software Design “offers a higher estimated grade (79), the reported workload (12–14 hours weekly on debugging) poses a significant risk to GPA stability”. This explains why GPA-first students dominated the switches and why most moved away from the highest-mark course.')
H('5.3.2 How peer discourse can shift a choice: S03, Year 3',3)
P('S03 is an interest-led student whose goal is to study artificial intelligence. At the private opening S03 chose Intelligent Systems because it matched this interest, while noting that Software Design “may be a safer option”. In the independent condition, S03 consulted the handbook once and submitted Intelligent Systems when the window opened on Day 2, because it “aligns with my interest in artificial intelligence”.')
P('In the natural condition S03 asked contacts about workload and grading and, before submitting, read dozens of peer messages. Many of these framed Software Design in terms of marks—“I’m considering Software Design (C02)… and higher estimated marks”; “I chose Software Design (C02) because it… has higher estimated marks (73)”—and one peer reported that Interaction Research could be heavy “if not managed early”. S03 kept its private leaning through repeated handbook consultations but, at the Day 5 deadline, submitted Software Design, citing “higher estimated marks (79)” and noting that “the written feedback and individual submissions may help me manage the course”. The reasons S03 gave echo the dominant themes of the conversation rather than its own opening goal, illustrating how a peer climate centred on grades can draw even an interest-led student towards the popular course.')
H('5.3.3 Independent reflection can also move a choice: S01, Year 3',3)
P('S01, a GPA-first student, weighed Data Practice against Interaction Research from the opening. In the natural condition, S01 read peer messages and three handbook entries and submitted Data Practice as soon as submission opened, citing a high grade priority. In the independent condition, S01 waited, reconsidered privately on Days 1 and 4, and at the deadline submitted Interaction Research because its workload appeared “more manageable… given my limited free hours and the need to protect my GPA”. The case shows that removing peers does not freeze a decision: with more time for private reflection, the student’s own trade-off can tip the other way. Together with S03, it explains why the Year 3 between-condition difference consists of changes in both directions rather than a uniform peer effect.')
H('5.3.4 Synthesis',3)
P('Across the three comparisons, the results separate three layers of the decision process. **Exposure** was strongly affected by peer communication: the natural condition multiplied reading and appraisal. **Interpretation** was affected most by personalised advice, which reframed shared facts in terms of the individual student’s goal. **Commitment** changed only when interpretation changed: peer exposure alone left 58 of 60 paired choices unchanged, experience excerpts alone moved 2 of 60, and advice moved 18 of 60 (9 per cohort). Year of study mattered more for how much students talked than for what they chose; the higher GPA-first share in Year 3 did not increase the advice effect, which was the same in both cohorts.')
H('5.4 Limitations of the evaluation',2)
P('The evaluation is paired and exhaustive within each cohort, but several boundaries apply. Each cohort consists of one network of 30 students generated from one seed, so counts describe this simulated population and the p-values describe the one-sidedness of paired changes rather than population-level significance. The comparison measures whether the submitted course changes; it does not assess whether the new course is a better fit for the student, which would require outcome data such as grades or satisfaction. The senior-reply stage starts from a common pre-submission state and offers every student the opportunity to ask, which isolates the effect of reply content but does not model whether seniors would be reachable or willing to answer in a natural network. Finally, the experience excerpts were written for the study and highlight specific workload and assessment information; different excerpts might produce different directions of change.')
d.add_page_break()
# ---------- Chapter 6 ----------
H('Chapter 6. Discussion',1)
H('6.1 Interpretation',2)
P('**Peer communication enriches the process more than it changes the outcome (RQ1).** When students could talk to each other, they read, asked and appraised much more, yet almost all of them submitted the same course they would have chosen alone. A plausible interpretation is that peers in the same cohort largely share the same uncertainty: most peer messages were questions or second-hand impressions about workload and marks rather than first-hand experience. Such messages confirm what a student already believes and raise further questions, but rarely provide a decisive reason to change. Where peer contact did matter (S03), it worked by shaping the frame in which a course was discussed—here, estimated marks—rather than by supplying new facts.')
P('**Year 3 students talk more, but year alone does not change who moves (RQ2).** The Year 3 cohort, with more GPA-first students, communicated far more and was the only cohort in which communication changed final choices. This is consistent with the survey finding that students closer to postgraduate applications care more about predictable grades and may therefore seek more reassurance. However, the opening preferences of the two cohorts were nearly identical and the advice effect was the same, suggesting that the year-related difference lies in the intensity of information seeking rather than in the direction of preferences.')
P('**Advice changes choices because it interprets, not because it informs (RQ3).** The most robust result is the contrast between the excerpts and advice arms. Identical first-hand accounts changed one submission per cohort; the same accounts accompanied by a short, personalised interpretation changed nine. The traces show that advice linked the facts to the student’s own stated trade-off and, for GPA-first students, redefined GPA protection as risk avoidance. This mirrors findings that information affects choices through the way it updates beliefs about personal outcomes (Wiswall and Zafar, 2015): the advice made the consequence of a 12–14-hour debugging load concrete for this particular student.')
P('**Advice effects are local to those who receive it (RQ4).** Halving coverage roughly halved the effect, and all changes occurred among recipients. In a setting where only some students can reach seniors, the influence of advice is therefore concentrated, which has implications for equity of access to informal guidance.')
H('6.2 Contribution and significance',2)
P('Methodologically, the dissertation shows that an LLM-based multi-agent simulation can be built so that every claim about influence is checkable: delivery, reading, appraisal and submission are separate events, compared conditions provably share their starting point, and each student’s reasoning is stored with the evidence it cites. This allows distinctions that field data rarely permit—between a student who received a message and one who read it, between a revised judgment and a revised choice, and between a switch caused by the manipulated factor and one the student would have made anyway.')
P('Substantively, the results identify the **framing of personalised advice** as the point at which information becomes a different decision, and show that GPA-oriented students are the most responsive to advice that reframes risk. For universities, this suggests that course information systems might do more than publish handbooks and grade distributions: structured opportunities for students to receive interpreted, goal-specific advice from those who have taken a course—such as peer-mentoring schemes or moderated Q&A sessions—may matter more than additional raw information. Making such opportunities widely available would also reduce the concentration of influence among students who happen to have access to seniors.')
H('6.3 Ethical, social and environmental implications',2)
P('**Ethical.** Simulated students are not real students, and their behaviour reflects both survey-informed design and the tendencies of the language model. Results should not be used to make decisions about individual students or to rank real courses. The finding that advice strongly steers choices also carries a responsibility: advice systems, whether human or automated, can nudge students away from interests they value, as the S03 trace illustrates for peer discourse. Any practical use should keep students’ own goals visible and present advice as one input among several.')
P('**Social.** The coverage results highlight a fairness issue. If informal advice from seniors changes choices, students without such networks—first-generation students, transfer students or those with fewer contacts—may make systematically different decisions. Institutions could use simulation of this kind to explore how widening access to advice changes outcomes before introducing new schemes.')
P('**Environmental.** All inference ran on a single quantised 14B model on existing university GPUs, avoiding the larger footprint of frontier-scale models and external data centres. The natural-condition runs, which dominate computation, required several GPU-hours each; independent and reply runs required minutes to about two hours. Storing all responses allows results to be re-verified by replay without repeating inference.')
H('6.4 Threats to validity',2)
P('**Internal validity.** All paired runs start from hash-verified common states, use temperature 0 and differ only in the manipulated factor, which rules out differences in starting conditions or sampling noise as explanations. Some changes may nonetheless reflect the model’s sensitivity to the wording of its context rather than a substantive judgment; this is mitigated by requiring explicit reasons and evidence citations, which were recorded and read for every switching student.')
P('**Construct validity.** “Switching” is measured as a change in the submitted course and is complemented by process measures and unresolved questions, but the internal states of agents are inferred from generated text and structured appraisals. Estimated marks and GPA-first goals operationalise survey statements in a simplified form.')
P('**External validity.** The population is one synthetic cohort of 30 per year, one network, four synthetic courses and one language model. Survey marginals inform the profiles but not the joint distribution of traits in real individuals, and the survey sample (74 responses, 36 with a reported year of Year 2 or 3) is modest. The magnitudes reported should therefore be read as properties of this simulated setting; the qualitative pattern—large process effects of peer contact, small outcome effects, and strong effects of personalised advice—is the result intended to transfer.')
P('**Conclusion validity.** With 30 paired agents per cohort, exact tests detect only strongly one-sided changes; the advice effect met this standard in both cohorts (9 to 0), whereas the natural–independent and year differences did not. Replicating the design across additional seeds, networks and models would allow the variability of these effects to be estimated directly.')
d.add_page_break()
# References
H('References',1)
for ref in [
 'Chuang, Y.-S., Goyal, A., Harlalka, N., Suresh, S., Hawkins, R., Yang, S., Shah, D., Hu, J. and Rogers, T.T. (2024) ‘Simulating opinion dynamics with networks of LLM-based agents’, in Findings of the Association for Computational Linguistics: NAACL 2024, pp. 3326–3346.',
 'De Giorgi, G., Pellizzari, M. and Redaelli, S. (2010) ‘Identification of social interactions through partially overlapping peer groups’, American Economic Journal: Applied Economics, 2(2), pp. 241–275.',
 'Kwon, W., Li, Z., Zhuang, S., Sheng, Y., Zheng, L., Yu, C.H., Gonzalez, J.E., Zhang, H. and Stoica, I. (2023) ‘Efficient memory management for large language model serving with PagedAttention’, in Proceedings of the 29th ACM Symposium on Operating Systems Principles (SOSP ’23), pp. 611–626.',
 'McNemar, Q. (1947) ‘Note on the sampling error of the difference between correlated proportions or percentages’, Psychometrika, 12(2), pp. 153–157.',
 'Park, J.S., O’Brien, J.C., Cai, C.J., Morris, M.R., Liang, P. and Bernstein, M.S. (2023) ‘Generative agents: Interactive simulacra of human behavior’, in Proceedings of the 36th Annual ACM Symposium on User Interface Software and Technology (UIST ’23).',
 'Qwen Team (2025) Qwen3 technical report. arXiv:2505.09388.',
 'Ting, D.H. and Lee, C.K.C. (2012) ‘Understanding students’ choice of electives and its implications’, Studies in Higher Education, 37(3), pp. 309–325.',
 'Wiswall, M. and Zafar, B. (2015) ‘Determinants of college major choice: Identification using an information experiment’, Review of Economic Studies, 82(2), pp. 791–824.',
 '[[Literature Review references to be added by the author.]]']:
    p=d.add_paragraph(); runs(p,ref); p.paragraph_format.left_indent=Cm(1); p.paragraph_format.first_line_indent=Cm(-1)
# page numbers footer
fp=sec.footer.paragraphs[0]; fp.alignment=WD_ALIGN_PARAGRAPH.CENTER; r=fp.add_run()
for tag,txt in (('begin',None),(None,'PAGE'),('end',None)):
    if tag: e=OxmlElement('w:fldChar'); e.set(qn('w:fldCharType'),tag); r._r.append(e)
    else: e=OxmlElement('w:instrText'); e.text=txt; r._r.append(e)
d.save('/home/user/multia/thesis/Course_Choice_MAS_Thesis_Draft.docx')
print('ok')
