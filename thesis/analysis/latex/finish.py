import json,sys,re
SP='/tmp/claude-0/s/918753236982/scratchpad/tex/'
OUT=sys.argv[1]
F=json.load(open(SP+'_front.json'))
t=open(OUT+'/thesis.tex').read()
pre=r"""% --- Additions for this thesis ----------------------------------------------
\usepackage{chngcntr}
\counterwithout{figure}{chapter}   % figures and tables numbered 1, 2, 3 ...
\counterwithout{table}{chapter}    % throughout, as cited in the text
\newcommand{\placeholder}[1]{\textcolor{orange}{[#1]}}
\DeclareUnicodeCharacter{00B1}{\ensuremath{\pm}}
\DeclareUnicodeCharacter{00D7}{\ensuremath{\times}}
\DeclareUnicodeCharacter{2190}{\ensuremath{\leftarrow}}
\DeclareUnicodeCharacter{2192}{\ensuremath{\rightarrow}}
\DeclareUnicodeCharacter{2209}{\ensuremath{\notin}}
\DeclareUnicodeCharacter{2248}{\ensuremath{\approx}}
\DeclareUnicodeCharacter{2264}{\ensuremath{\leq}}
\DeclareUnicodeCharacter{2265}{\ensuremath{\geq}}
\DeclareUnicodeCharacter{2284}{\ensuremath{\not\subset}}
\DeclareUnicodeCharacter{2286}{\ensuremath{\subseteq}}
\lstset{literate={←}{{$\leftarrow$}}1 {→}{{$\rightarrow$}}1 {∉}{{$\notin$}}1 {⊄}{{$\not\subset$}}1
  {⊆}{{$\subseteq$}}1 {≤}{{$\leq$}}1 {≥}{{$\geq$}}1 {—}{{---}}1 {–}{{--}}1 {’}{{'}}1 {…}{{...}}1
  {“}{{``}}1 {”}{{''}}1, numbers=none, columns=fullflexible, keepspaces=true}
\renewcommand{\ttdefault}{lmtt}  % Latin Modern typewriter for code listings
\setcounter{tocdepth}{2}

% --- Document metadata used by title.tex and frontmatter.tex ----------------"""
t=t.replace("% --- Document metadata used by title.tex and frontmatter.tex ----------------",pre,1)
t=t.replace(r"\newcommand{\thesistitle}{The Title of Your Work}",r"\newcommand{\thesistitle}{A Multi-Agent Simulation of University Students' Course Selection Decision-Making Processes}")
t=t.replace(r"\newcommand{\authorname}{<Your name>}",r"\newcommand{\authorname}{Zhirui Fan}")
t=t.replace(r"\newcommand{\studentid}{<Your student ID>}",r"\newcommand{\studentid}{2036848}")
t=t.replace(r"\newcommand{\supervisorname}{<Your supervisor's name>}",r"\newcommand{\supervisorname}{Bo Zhao}")
t=t.replace(r"\newcommand{\submissiondate}{<Month Year>}",r"\newcommand{\submissiondate}{December 2026}")
t=t.replace("pdftitle={Thesis - <Your name>},","pdftitle={A Multi-Agent Simulation of University Students' Course Selection Decision-Making Processes},")
t=t.replace("pdfauthor={<Your name>},","pdfauthor={Zhirui Fan},")
t=t.replace("\\listoffigures\n","\\listoffigures\n\\include{abbreviations}\n")
open(OUT+'/thesis.tex','w').write(t)
v=F['vals']
fm=r"""% Front matter: abstract, declaration (including the generative AI statement)
% and acknowledgements.

\chapter*{Abstract}
\addcontentsline{toc}{chapter}{Abstract}
"""+F['abstract']+r"""

\chapter*{Declaration}
\addcontentsline{toc}{chapter}{Declaration}
I hereby certify that this \thesistype\ constitutes my own product, that where
the language of others is set forth, quotation marks so indicate, and that
appropriate credit is given where I have used the language, ideas, expressions
or writings of another.

I declare that this \thesistype\ describes original work that has not previously
been presented for the award of any other degree of any institution.

I confirm that I have read and understood the University's Academic Integrity
Policy, and that I have complied with it in preparing this work.

\vspace{6mm}
\textbf{Use of Generative AI}

\vspace{4mm}
\begin{center}
\begin{tabular}{@{}p{4.6cm}p{10.4cm}@{}}
\toprule
\textbf{Item} & \textbf{Complete here} \\
\midrule
Tool(s) and version(s) used & """+v[0]+r""" \\
Date(s) of use & """+v[1]+r""" \\
Purpose of use & """+v[2]+r""" \\
How the output was used & """+v[3]+r""" \\
\bottomrule
\end{tabular}
\end{center}

\vspace{4mm}
I confirm that all research content, analysis, results and conclusions in this
submission are my own work; that I have not used generative AI outside the
scope permitted in the module guide; and that all sources used have been
acknowledged.

\vspace{10mm}
Signed: \rule{5cm}{0.4pt} \hfill Date: \rule{4cm}{0.4pt}

"""
open(OUT+'/frontmatter.tex','w').write(fm)
ab="\\chapter*{List of Abbreviations}\n\\addcontentsline{toc}{chapter}{List of Abbreviations}\n\\begin{tabular}{@{}p{3cm}p{11.5cm}@{}}\n\\toprule\n\\textbf{Abbreviation} & \\textbf{Meaning} \\\\\n\\midrule\n"+"\n".join(f"{a} & {m} \\\\" for a,m in sorted(F['abbr'],key=lambda x:x[0].lower()))+"\n\\bottomrule\n\\end{tabular}\n"
open(OUT+'/abbreviations.tex','w').write(ab)
ti=open(OUT+'/title.tex').read().replace(r'\vspace{1.6cm}',r'\vspace{1.1cm}').replace(r'\vspace{1.4cm}',r'\vspace{1.0cm}').replace(r'\vspace{1.0cm}',r'\vspace{0.8cm}')
open(OUT+'/title.tex','w').write(ti)
mk=open(OUT+'/Makefile').read().replace("content.tex appendices.tex","content.tex abbreviations.tex appendices.tex")
open(OUT+'/Makefile','w').write(mk)
print('ok')

c=open(OUT+'/content.tex').read().replace(r'\textbf{profile–memory–reflection–communication–decision}',r'\textbf{profile--\allowbreak memory--\allowbreak reflection--\allowbreak communication--\allowbreak decision}')
open(OUT+'/content.tex','w').write(c)
