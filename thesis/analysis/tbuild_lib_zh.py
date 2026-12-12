import re, copy
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_COLOR_INDEX
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
FIG='/tmp/claude-0/s/918753236982/scratchpad/work/f5zh/'
d=Document('/tmp/claude-0/s/918753236982/scratchpad/tpl/template.docx')
body=d.element.body
els=list(body)
# delete body content after section-break paragraph (index 87) up to final sectPr
for el in els[88:]:
    if el.tag.endswith('sectPr'): continue
    body.remove(el)
REFS={}; ORDER=[]
def cite(k):
    if k not in REFS: ORDER.append(k); REFS[k]=len(ORDER)
    return REFS[k]
def expand(text):
    def f(m):
        ks=m.group(1).split(','); return '['+', '.join(str(cite(k.strip())) for k in ks)+']'
    return re.sub(r'\{\{([a-z0-9_, ]+)\}\}',f,text)
def runs(p,text,size=None):
    text=expand(text)
    for part in re.split(r'(\*\*.+?\*\*|\[\[.+?\]\]|__.+?__)',text):
        if not part: continue
        if part.startswith('**'): r=p.add_run(part[2:-2]); r.bold=True
        elif part.startswith('__'): r=p.add_run(part[2:-2]); r.italic=True
        elif part.startswith('[['): r=p.add_run('['+part[2:-2]+']'); r.font.highlight_color=WD_COLOR_INDEX.YELLOW
        else: r=p.add_run(part)
        if size: r.font.size=Pt(size)
def P(text,style='Body Text'):
    p=d.add_paragraph(style=style); runs(p,text); return p
def H1(t): d.add_paragraph(t,style='Heading 1')
def H2(t): d.add_paragraph(t,style='Heading 2')
def H3(t): d.add_paragraph(t,style='Heading 3')
def FH(t): d.add_paragraph(t,style='Front Heading')
def B(items,num=False):
    for t in items:
        p=d.add_paragraph(style='List Number' if num else 'List Bullet'); runs(p,t)
def fld(p,instr,cached):
    for tag,txt in (('begin',None),('instr',instr),('separate',None),('text',cached),('end',None)):
        r=p.add_run()
        if tag=='instr': e=OxmlElement('w:instrText'); e.set(qn('xml:space'),'preserve'); e.text=txt; r._r.append(e)
        elif tag=='text': r.text=txt
        else: e=OxmlElement('w:fldChar'); e.set(qn('w:fldCharType'),tag); r._r.append(e)
CNT={'Table':0,'Figure':0}
def caption(kind,text):
    CNT[kind]+=1
    p=d.add_paragraph(style='Caption'); p.add_run({'Table':'表 ','Figure':'图 '}[kind])
    fld(p,f' SEQ {kind} \\* ARABIC ',str(CNT[kind])); runs(p,'  '+text)
    if kind=='Table': p.paragraph_format.keep_with_next=True
    return CNT[kind]
def shade(c,fill):
    sh=OxmlElement('w:shd'); sh.set(qn('w:val'),'clear'); sh.set(qn('w:fill'),fill); c._tc.get_or_add_tcPr().append(sh)
def T(title,header,rows,widths=None,note=None,fs=9.5):
    n=caption('Table',title)
    if widths: widths=[w*14.8/sum(widths) for w in widths]
    t=d.add_table(rows=1,cols=len(header)); t.style='Table Grid'; t.alignment=WD_TABLE_ALIGNMENT.CENTER
    for i,h in enumerate(header):
        c=t.rows[0].cells[i]; c.text=''; pp=c.paragraphs[0]; r=pp.add_run(h); r.bold=True; r.font.size=Pt(fs); shade(c,'DCE6F2')
    tr=t.rows[0]._tr; trPr=tr.get_or_add_trPr(); e=OxmlElement('w:tblHeader'); e.set(qn('w:val'),'true'); trPr.append(e)
    for row in rows:
        cs=t.add_row().cells
        for i,v in enumerate(row):
            cs[i].text=''; runs(cs[i].paragraphs[0],str(v),size=fs)
    for row in t.rows:
        for i,c in enumerate(row.cells):
            for pp in c.paragraphs:
                pp.paragraph_format.space_after=Pt(1); pp.paragraph_format.space_before=Pt(1); pp.paragraph_format.line_spacing=1.0; pp.paragraph_format.first_line_indent=Cm(0); pp.alignment=WD_ALIGN_PARAGRAPH.LEFT
            if widths: c.width=Cm(widths[i])
    if widths:
        t.autofit=False
        tblPr=t._tbl.tblPr
        lay=OxmlElement('w:tblLayout'); lay.set(qn('w:type'),'fixed'); tblPr.append(lay)
        tw=tblPr.find(qn('w:tblW')); tw.set(qn('w:type'),'dxa'); tw.set(qn('w:w'),str(int(sum(widths)*567)))
        for gc,w in zip(t._tbl.tblGrid.findall(qn('w:gridCol')),widths): gc.set(qn('w:w'),str(int(w*567)))
    if note:
        p=d.add_paragraph(style='Body Text'); runs(p,note,size=8.5); p.runs and None
        for r in p.runs: r.italic=True
    else:
        d.add_paragraph(style='Body Text').paragraph_format.space_after=Pt(0)
    return n
def FIGR(fn,text,w=15.5):
    p=d.add_paragraph(style='Body Text'); p.alignment=WD_ALIGN_PARAGRAPH.CENTER; p.paragraph_format.first_line_indent=Cm(0)
    p.add_run().add_picture(FIG+fn,width=Cm(w)); p.paragraph_format.keep_with_next=True
    return caption('Figure',text)
def PB(): d.add_page_break()
