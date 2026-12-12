import re
W='/tmp/claude-0/s/918753236982/scratchpad/work/'
src=open(W+'tbuild.py',encoding='utf-8').read()
def cut(a,b):
    i=src.index(a); j=src.index(b,i); return src[i:j]
front=src[:src.index("# ================= CHAPTER 1")]
# abstract replacement
i=front.index("ABS=["); j=front.index("replace_para(ps[15],ABS[0])")
front=front[:i]+'''ABS=['Large language models make it possible to build multi-agent simulations in which agents read, remember and act on natural-language information, but such simulations must control what each agent sees, maintain individual memories, make decisions traceable and remain reproducible. This dissertation designs, implements and evaluates an LLM-based multi-agent framework that meets these requirements and applies it to university course selection. A discrete-event scheduler controls time and information exposure; each agent has a profile, structured read, assessment and working memory, two reflection mechanisms and a decision rule; Qwen3-14B-AWQ, served locally with vLLM and guided JSON decoding, makes the language-dependent judgements; and a validation layer, an evidence gate and a replayable call log make every decision auditable. Two cohorts of 30 agents were parameterised from 74 questionnaire responses.',
 'Across seven full runs (3,875 model calls, 8.3 million tokens), every response was structurally valid, semantic validation rejected at most 2.2 % of responses per run, every appraised claim passed the evidence checks, and every run replayed exactly; a 30-agent run took about two hours on one RTX 3090. Ablations showed that peer communication supplied the only workload information and that scheduled reflection mainly affected the timing of decisions. In the application, peers changed the decision process more than the outcome, and personalised senior advice changed six and eight of twelve recipients’ choices where the same facts alone changed none. The work contributes a controllable, traceable and reproducible architecture for LLM-based social simulation.']
'''+front[j:]
exec_new=open('/tmp/claude-0/s/918753236982/scratchpad/tech/new_en.py',encoding='utf-8').read()
parts=[front,"exec(open('/tmp/claude-0/s/918753236982/scratchpad/tech/new_en.py',encoding='utf-8').read())\n"]
parts.append("exec(CH1)\nexec(CH2_HEAD)\n")
# application-domain review: old 2.1.1-2.1.4 paragraphs as one subsection
old21=cut("H3('2.1.1 How students choose courses')","H3('2.1.5 Agent-based")
old21=re.sub(r"H3\('2\.1\.\d [^']*'\)\n","",old21)
parts.append(old21)
parts.append("exec(CH2_GAP)\nexec(CH3)\nexec(CH3_B)\n")
parts.append(cut("H3('3.2.2 Synthetic cohorts')","H3('3.2.3 Agent model and environment')").replace("H3('3.2.2 Synthetic cohorts')","P('**Synthetic cohorts.**')"))
parts.append("exec(CH3_C)\n")
meas=cut("T('Outcome and process measures'","H3('3.2.5 Analysis')")
parts.append(meas)
parts.append(cut("H3('3.2.5 Analysis')","H2('3.3 Ethical").replace("H3('3.2.5 Analysis')","P('**Statistical analysis.**')"))
parts.append(cut("H2('3.3 Ethical","# ================= CHAPTER 4"))
parts.append("exec(CH4_NEW_START)\n")
agent=cut("H3('4.2.3 Agent architecture: profile, memory, reflection, communication and decision')","H3('4.2.4 Information, appraisal and evidence')")
agent=agent.replace("H3('4.2.3 Agent architecture: profile, memory, reflection, communication and decision')","H3('4.2.2 Agent architecture: profile, memory, reflection, communication and decision')")
parts.append(agent)
parts.append("exec(CH4_DS)\nexec(CH4_ALG)\n")
env=cut("H3('4.2.2 Courses, registration window and network')","H3('4.2.3 Agent architecture")
env=env.replace("H3('4.2.2 Courses, registration window and network')","H3('4.2.5 Environment: courses, registration window and network')")
parts.append(env)
parts.append(cut("H3('4.2.4 Information, appraisal and evidence')","H3('4.2.5 Experimental conditions')").replace("H3('4.2.4 Information, appraisal and evidence')","H3('4.2.6 Information life-cycle, appraisal and evidence')"))
parts.append(cut("H3('4.2.5 Experimental conditions')","H2('4.3 Implementation')").replace("H3('4.2.5 Experimental conditions')","H3('4.2.7 Experimental conditions')"))
impl=cut("H2('4.3 Implementation')","H2('4.4 Project management")
parts.append(impl+"exec(CH4_IMPL_ADD)\n")
parts.append(cut("H2('4.4 Project management","# ================= CHAPTER 5"))
parts.append("exec(CH5_START)\nexec(CH5_ISO)\n")
mem=cut("H3('5.2.6 Memory and reflection at the point of decision')","H3('5.2.7 Year 2 compared with Year 3')").replace("H3('5.2.6 Memory and reflection at the point of decision')","")
parts.append(mem)
parts.append("exec(CH5_PERF)\nexec(CH5_ABL_INTRO)\n")
comp=cut("H3('5.2.10 Component analysis')","H2('5.3 Analysis')").replace("H3('5.2.10 Component analysis')","")
comp=comp.replace("P(f'Table {nt()} reports the component analyses.","P(f'Three ablations serve as comparative baselines for the mechanisms: the independent condition removes peer communication (Section 5.2.13 reports it in detail), A1 removes scheduled review and A2 removes recall. Table {nt()} reports the reflection and recall ablations.")
parts.append(comp)
app=cut("H3('5.2.1 Opening preferences')","H3('5.2.6 Memory and reflection")+cut("H3('5.2.7 Year 2 compared with Year 3')","H3('5.2.10 Component analysis')")
ren={'5.2.1':'5.2.7','5.2.2':'5.2.8','5.2.3':'5.2.9','5.2.4':'5.2.10','5.2.5':'5.2.11','5.2.7':'5.2.12','5.2.8':'5.2.13','5.2.9':'5.2.14'}
app=re.sub(r"H3\('5\.2\.(\d)\b",lambda mm:"H3('"+ren['5.2.'+mm.group(1)].replace("5.2.","5.2.@"),app).replace("5.2.@","5.2.")
parts.append(app)
ana=cut("H2('5.3 Analysis')","# ================= CHAPTER 6")
ana=re.sub(r"H3\('5\.3\.(\d)",lambda mm:"H3('5.3.@"+str(int(mm.group(1))+1),ana).replace("5.3.@","5.3.")
ana=ana.replace("H2('5.3 Analysis')\n","H2('5.3 Analysis')\nexec(CH5_TECH_ANALYSIS)\n",1)
ana=ana.replace("H2('5.4 Limitations of the evaluation')\nP('","H2('5.4 Limitations of the evaluation')\nP('The technical evaluation covers one model, deterministic decoding and one seed per condition, so it establishes validity, isolation and reproducibility for this configuration but not robustness to sampling or model changes. Computational costs were measured on one GPU type with two workers. ")
parts.append(ana)
ch6=cut("# ================= CHAPTER 6","# ================= CHAPTER 7")
i=ch6.index("P('**Information refines judgments"); j=ch6.index("H2('6.2 Contribution and significance')")
beh=ch6[i:j]
ch6new="exec(CH6_TECH)\n"+beh+"exec(CH6_CONTRIB)\n"+ch6[ch6.index("P('Substantively"):]
ch6new=ch6new.replace("**Information refines judgments more than it changes choices.**","**Information refines judgements more than it changes choices.**")
parts.append(ch6new)
parts.append("exec(CH7)\n")
refs=cut("# ================= REFERENCES","# ================= APPENDICES")
refs=refs.replace("FH('REFERENCES CITED')","REF.update(NEWREF)\nFH('REFERENCES CITED')")
parts.append(refs)
appx=src[src.index("# ================= APPENDICES"):]
appx=appx.replace("d.add_paragraph('Appendix B  Example of a schema-constrained submission',style='Sub Heading')","d.add_paragraph('Appendix B  Questionnaire figures',style='Sub Heading')\nFIGR('survey_factors.png','Questionnaire: most important factors (Q5) and information channels (Q7).')\nFIGR('survey_trust_gpa.png','Questionnaire: sources trusted (Q8) and GPA trade-off by year (Q6).')\nFIGR('survey_q11.png','Q11 sources most likely to prompt reconsideration and ranking-task reasons.')\nd.add_paragraph('Appendix C  Example of a schema-constrained submission',style='Sub Heading')")
appx=appx.replace("d.add_paragraph('Appendix C  Run configuration',style='Sub Heading')","d.add_paragraph('Appendix D  Run configuration',style='Sub Heading')")
parts.append(appx)
out=''.join(parts)
# section cross-references
for a,b in (("Section 5.2.6","Section 5.2.3"),("Section 5.3.6","Section 5.3.7"),("(Section 5.3)","(Section 5.3)")):
    out=out.replace(a,b)
open(W+'tbuild2.py','w',encoding='utf-8').write(out)
print('ok',len(out))
