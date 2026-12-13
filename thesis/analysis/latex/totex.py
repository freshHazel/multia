import re, json, shutil, os, sys
SP='/tmp/claude-0/s/918753236982/scratchpad/'
OUT=sys.argv[1]
src=open(SP+'v3/tbuild3t5.py',encoding='utf-8').read()
# LaTeX version: no Section 4.4 (project management)
i=src.index("H2('4.4 Project management"); j=src.index('# ================= CHAPTER 5')
src=src[:i]+src[j:]
# the adaptation formerly in 4.4 is summarised in 7.2 instead
k=src.index("P('Grounding the simulation in a questionnaire"); k=src.index('\n',k)+1
src=src[:k]+"P('The design also changed during the project. Feedback at the oral presentation identified the comparison between year groups and the importance of predictable grades as the most valuable directions, so the design was extended with separate Year 2 and Year 3 cohorts whose GPA-first shares come from the questionnaire, personal estimated marks, shareable relayed experiences, citation of evidence at submission and a senior-reply stage.')\n"+src[k:]
BW={'flow_framework.png','tech_architecture.png','flow_memory.png','flow_experiment.png','tech_sequence.png'}
FIGDIR=SP+'work/f5/'
os.makedirs(OUT+'/figures',exist_ok=True)
# ---------- conversion helpers
TOK={}
def esc(s):
    s=s.replace('\\','\\textbackslash{}')
    for a,b in (('&','\\&'),('%','\\%'),('$','\\$'),('#','\\#'),('_','\\_'),('{','\\{'),('}','\\}'),('~','\\textasciitilde{}'),('^','\\textasciicircum{}')):
        s=s.replace(a,b)
    return s.replace('\\textbackslash\\{\\}','\\textbackslash{}')
CITED=[]
def tex(text):
    text=str(text)
    def c(m):
        ks=[k.strip() for k in m.group(1).split(',')]
        for k in ks:
            if k not in CITED: CITED.append(k)
        key='\x00C%d\x00'%len(TOK); TOK[key]='\\cite{'+','.join(ks)+'}'; return key
    text=re.sub(r'\{\{([a-z0-9_, ]+)\}\}',c,text)
    out=[]
    for part in re.split(r'(\*\*.+?\*\*|\[\[.+?\]\]|__.+?__)',text):
        if not part: continue
        if part.startswith('**'): out.append('\\textbf{'+esc(part[2:-2])+'}')
        elif part.startswith('__'): out.append('\\textit{'+esc(part[2:-2])+'}')
        elif part.startswith('[['): out.append('\\placeholder{'+esc(part[2:-2])+'}')
        else: out.append(esc(part))
    s=''.join(out)
    for k,v in TOK.items(): s=s.replace(esc(k) if esc(k) in s else k,v)
    s=s.replace('“','``').replace('”',"''")
    return s
# ---------- mock document
L=[]   # tex lines
CNT={'Table':0,'Figure':0}
code=[]
def flush():
    if code:
        L.append('\\begin{lstlisting}[numbers=none]'); L.extend(code); L.append('\\end{lstlisting}'); code.clear()
def emit(s): flush(); L.append(s)
def nt(): return CNT['Table']+1
def nf(): return CNT['Figure']+1
def strip(t): return re.sub(r'^[0-9.]+\s+','',t)
def H1(t): emit('\n\\chapter{'+tex(t)+'}')
def H2(t): emit('\n\\section{'+tex(strip(t))+'}')
def H3(t): emit('\n\\subsection{'+tex(strip(t))+'}')
def FH(t): pass
def P(t,style=None): emit('\n'+tex(t))
def B(items,num=False):
    env='enumerate' if num else 'itemize'
    emit('\\begin{'+env+'}'); [L.append('  \\item '+tex(x)) for x in items]; L.append('\\end{'+env+'}')
def T(title,header,rows,widths=None,note=None,fs=None):
    CNT['Table']+=1; n=len(header)
    widths=widths or [1]*n; s=sum(widths)
    cols=''.join('>{\\raggedright\\arraybackslash}p{%.3f\\linewidth}'%(w/s*(0.98-0.03*n)) for w in widths)
    emit('\\begin{table}[!htbp]\n  \\centering\\small\n  \\caption{'+tex(title)+'}\n  \\label{tab:%d}'%CNT['Table'])
    L.append('  \\renewcommand{\\arraystretch}{1.15}\\setlength{\\tabcolsep}{4pt}')
    L.append('  \\begin{tabular}{@{}'+cols+'@{}}\n    \\toprule')
    L.append('    '+' & '.join('\\textbf{'+tex(h)+'}' for h in header)+' \\\\\n    \\midrule')
    for r in rows: L.append('    '+' & '.join(tex(v) for v in r)+' \\\\')
    L.append('    \\bottomrule\n  \\end{tabular}')
    if note: L.append('  \\par\\smallskip{\\footnotesize\\textit{'+tex(note)+'}}')
    L.append('\\end{table}')
    return CNT['Table']
def FIGR(fn,text,w=15.5):
    CNT['Figure']+=1
    shutil.copy((SP+'work/f5bw/' if fn in BW else FIGDIR)+fn,OUT+'/figures/'+fn)
    emit('\\begin{figure}[!htbp]\n  \\centering\n  \\includegraphics[width=%.2f\\textwidth]{%s}\n  \\caption{%s}\n  \\label{fig:%d}\n\\end{figure}'%(min(w/14.9,1.0),fn[:-4],tex(text),CNT['Figure']))
    return CNT['Figure']
class Dummy:
    def __getattr__(self,k): return Dummy()
    def __call__(self,*a,**k): return Dummy()
class Doc:
    paragraphs=[]
    def add_paragraph(self,text='',style=None):
        if style=='Code': code.append(text)
        elif style=='Sub Heading': emit('\n\\chapter{'+tex(re.sub(r'^Appendix [A-Z]\s+','',text))+'}')
        elif text: P(text)
        return Dummy()
    def __getattr__(self,k): return Dummy()
d=Doc()
def runs(p,t,size=None): P(t)
from docx.shared import Cm, Pt
G=dict(globals())
# ---------- front matter values
front=src[:src.index("# ================= CHAPTER 1")]
ns={}
exec(re.search(r"^ABS=\[.*?\]\n",front,re.S|re.M).group(0),ns)
ABS=ns['ABS']
ack=re.search(r"replace_para\(p,'(I would like to thank.*?)'\)",front).group(1)
exec(re.search(r"^vals=\[.*?\]\n",front,re.S|re.M).group(0),ns); vals=ns['vals']
abbr=eval(re.search(r"for a,m in (\[.*?\]):",front).group(1))
# ---------- body
body=src[src.index("exec(open('"+SP+"tech/new_en.py'"):src.index("# ================= REFERENCES")]
exec(body,G)
flush()
content=L[:]; L.clear()
REFsrc=src[src.index("REF={"):src.index("REF.update(NEWREF)")]
exec(REFsrc,G); REF=G['REF']; REF.update(G['NEWREF'])
appx=src[src.index("FH('APPENDICES')"):src.index("print('tables'")]
exec(appx,G); flush()
appendix=L[:]
hdr='% Generated from the thesis source; edit freely.\n'
open(OUT+'/content.tex','w').write(hdr+'\n'.join(content)+'\n')
open(OUT+'/appendices.tex','w').write(hdr+'\n'.join(appendix)+'\n')
# ---------- frontmatter
fm=open(OUT+'/frontmatter.tex').read() if False else None
abstract='\n\n'.join(tex(a) for a in ABS)
open(SP+'tex/_front.json','w').write(json.dumps(dict(abstract=abstract,ack=tex(ack),vals=[tex(v) for v in vals],abbr=[(tex(a),tex(m)) for a,m in abbr])))
# ---------- bibliography
def authors(a):
    a=a.strip()
    if a.endswith(' et al.'): return ' and '.join([a[:-7]])+' and others'
    a=re.sub(r',? and ',', ',a); parts=[x.strip() for x in a.split(',') if x.strip()]
    return ' and '.join(parts)
bib=[]
for k in CITED:
    r=REF[k]
    m=re.match(r'^(.*?), “(.*?),?” (.*)$',r)
    if m:
        au,ti,rest=m.groups(); ti=ti.rstrip(',')
        if ti.endswith('?'): pass
        bib.append('@misc{%s,\n  author = {%s},\n  title = {%s},\n  howpublished = {%s}\n}'%(k,tex(authors(au)) if au!='Qwen Team' else '{Qwen Team}',tex(ti),tex(rest.rstrip('.'))))
        continue
    m=re.match(r'^(.*?), __(.*?)__([.,]) (.*)$',r)
    if m:
        au,ti,sep,rest=m.groups()
        bib.append('@misc{%s,\n  author = {%s},\n  howpublished = {\\textit{%s}%s %s}\n}'%(k,tex(authors(au)),tex(ti),sep,tex(rest.rstrip('.'))))
        continue
    raise SystemExit('unparsed '+k)
open(OUT+'/references.bib','w').write('% Bibliography of the thesis (IEEE numeric via IEEEtran).\n\n'+'\n\n'.join(bib)+'\n')
allt=open(OUT+'/content.tex').read()+open(OUT+'/appendices.tex').read()+open(OUT+'/references.bib').read()+json.dumps(abstract)
print('tables',CNT,'cited',len(CITED),'nonascii',''.join(sorted(set(c for c in allt if ord(c)>127))))
