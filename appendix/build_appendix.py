from pathlib import Path
import json, shutil, html, statistics, csv, hashlib
from xml.etree import ElementTree as ET
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.graphics import renderPDF
from svglib.svglib import svg2rlg
import fitz

ROOT = Path(__file__).resolve().parent
CASE_URL = 'https://github.com/MultiHugo/sciforge-self-evolution/tree/appendix-2026-12-10-v1'
for d in ['figures','original-figures','evidence','preview']:
    (ROOT/d).mkdir(exist_ok=True)

data = json.loads((ROOT/'evidence/table_H1_data.json').read_text(encoding='utf-8'))
timing = json.loads((ROOT/'evidence/table_H2_summary.json').read_text(encoding='utf-8'))
rows = [(k,v['no_feedback']['public_passed'],v['with_feedback']['public_passed'],v['no_feedback']['hidden_passed'],v['with_feedback']['hidden_passed']) for k,v in data['trials'].items()]
with (ROOT/'evidence/paired-results.csv').open('w',newline='',encoding='utf-8') as f:
    w=csv.writer(f);w.writerow(['trial','public_no_feedback','public_with_feedback','hidden_no_feedback','hidden_with_feedback']);w.writerows(rows)
pdfmetrics.registerFont(TTFont('Arial', 'C:/Windows/Fonts/arial.ttf'))
pdfmetrics.registerFont(TTFont('Arial-Bold', 'C:/Windows/Fonts/arialbd.ttf'))

class SVG:
    def __init__(self,w,h,title):
        self.w,self.h=w,h;self.boxes=[]
        self.parts=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img"><title>{html.escape(title)}</title><rect width="{w}" height="{h}" fill="white"/>']
    def text(self,x,y,s,size=16,bold=False,anchor='start',color='#192D47'):
        size=max(size,15)
        weight='bold' if bold else 'normal'
        font='Arial-Bold' if bold else 'Arial'; width=pdfmetrics.stringWidth(s,font,size)
        left=x-width/2 if anchor=='middle' else x-width if anchor=='end' else x
        self.boxes.append((left,y-size*.8,left+width,y+size*.2,s))
        self.parts.append(f'<text x="{x}" y="{y}" font-family="Arial" font-size="{size}" font-weight="{weight}" text-anchor="{anchor}" fill="{color}">{html.escape(s)}</text>')
    def rect(self,x,y,w,h,fill='#F3F6F8',stroke='#C9D2D9',radius=6,dash=False):
        self.parts.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{radius}" fill="{fill}" stroke="{stroke}" stroke-width="1.2"'+(' stroke-dasharray="6 4"' if dash else '')+'/>')
    def line(self,x1,y1,x2,y2,color='#657684',dash=False,width=1.5):
        self.parts.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{color}" stroke-width="{width}"'+(' stroke-dasharray="6 4"' if dash else '')+'/>')
    def arrow(self,x1,y1,x2,y2,color='#385D75',dash=False):
        self.line(x1,y1,x2,y2,color,dash,1.8)
        import math
        a=math.atan2(y2-y1,x2-x1); pts=[(x2,y2),(x2-8*math.cos(a)+3.7*math.sin(a),y2-8*math.sin(a)-3.7*math.cos(a)),(x2-8*math.cos(a)-3.7*math.sin(a),y2-8*math.sin(a)+3.7*math.cos(a))]
        self.parts.append('<polygon points="'+' '.join(f'{x:.1f},{y:.1f}' for x,y in pts)+f'" fill="{color}"/>')
    def circle(self,x,y,r=4,color='#197C75'):
        self.parts.append(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{color}"/>')
    def box(self,x,y,w,title,lines,fill='#F3F6F8',dash=False):
        self.rect(x,y,w,92,fill,dash=dash);self.text(x+w/2,y+28,title,17,True,'middle')
        for i,s in enumerate(lines):self.text(x+w/2,y+53+i*20,s,14,anchor='middle')
    def save(self,name):
        overlaps=[]
        for i,a in enumerate(self.boxes):
            assert a[0]>=0 and a[1]>=0 and a[2]<=self.w and a[3]<=self.h, ('out-of-bounds',a)
            for b in self.boxes[i+1:]:
                dx=min(a[2],b[2])-max(a[0],b[0]);dy=min(a[3],b[3])-max(a[1],b[1])
                if dx>1 and dy>1:overlaps.append((a[4],b[4]))
        assert not overlaps,overlaps
        p=ROOT/'figures'/f'{name}.svg';p.write_text('\n'.join(self.parts+['</svg>']),encoding='utf-8')
        r=ET.parse(p).getroot();assert not r.findall('.//{http://www.w3.org/2000/svg}image')
        drawing=svg2rlg(str(p));renderPDF.drawToFile(drawing,str(p.with_suffix('.pdf')))
        doc=fitz.open(p.with_suffix('.pdf'));doc[0].get_pixmap(matrix=fitz.Matrix(1.5,1.5)).save(ROOT/'preview'/f'{name}.png')
        return {'file':p.name,'editableTextElements':len(self.boxes),'textOverlaps':0,'outOfBounds':0,'embeddedBitmaps':0}

qa=[]
from redesign_figure1 import build as build_figure1
qa.append(build_figure1(ROOT))

from redesign_figures23 import build as build_figures23
qa.extend(build_figures23(SVG,rows,data,timing))

from report_content import CN, EN, caps_cn, caps_en

names=['figure_1_feedback_and_evolution','figure_2_archived_results','figure_3_server_feedback_sequence']
title_cn='科研绘图能力的受控自进化：从评测反馈到集中维护'
title_en='Controlled evolution of a scientific plotting capability: from evaluator feedback to centralized maintenance'
def esc(t):
    for a,b in [('&',r'\&'),('%',r'\%'),('_',r'\_'),('#',r'\#')]:t=t.replace(a,b)
    return t
def figure(i,cn=False):
    cap=(caps_cn if cn else caps_en)[i]
    return '\n\\begin{figure}[htbp]\n\\centering\n\\includegraphics[width=\\linewidth]{figures/'+names[i]+'.pdf}\n\\caption{'+esc(cap)+'}\n\\label{fig:plugin-evolution-'+str(i+1)+'}\n\\end{figure}\n'
for lang,paras,title in [('en',EN,title_en),('zh',CN,title_cn)]:
    cn=lang=='zh'; out=['% Appendix fragment: inherits numbering, fonts and caption style from the parent report.',r'\section{'+title+'}',r'\label{app:plotting-evolution-extension}']
    for i,(head,p) in enumerate(paras):
        if i==3:out.append(r'\clearpage')
        if head:out.append(r'\subsection{'+head+'}')
        body=esc(p)
        for j in range(1,4):
            body=body.replace(('图 ' if cn else 'Figure ')+str(j),('图~' if cn else 'Fig.~')+r'\ref{fig:plugin-evolution-'+str(j)+'}')
        out.append(body+'\n')
        if i==2:out.append(r'\clearpage'+figure(0,cn)+r'\clearpage')
        if i==4:out.append(figure(1,cn))
    out.append(r'\clearpage'+figure(2,cn))
    out.append(r'\subsection{'+('数据与材料来源' if cn else 'Data and material availability')+'}')
    out.append(('本案例的中英文报告、配图、数据与生成脚本见 ' if cn else 'The bilingual reports, figures, data and generation scripts for this case are available at ')+r'\url{'+CASE_URL+'}.')
    out.append(('仓库保留基础实验的原始记录与来源署名，并提供本次反馈服务部署的公开验收摘要。' if cn else 'The repository preserves the original experimental records and attribution, together with a public acceptance summary for the feedback-service deployment.'))
    out.append(r'\FloatBarrier')
    (ROOT/f'case_appendix.{lang}.tex').write_text('\n\n'.join(out),encoding='utf-8')
    plain=[title,'']
    for h,p in paras:
        if h:plain.extend([h,''])
        plain.extend([p,''])
    plain+=['配图说明' if cn else 'Figure captions','']+[f'{i+1}. {v}\n' for i,v in enumerate(caps_cn if cn else caps_en)]
    plain+=['数据与材料来源' if cn else 'Data and material availability','',CASE_URL,'']
    (ROOT/f'case_text.{lang}.txt').write_text('\n'.join(plain),encoding='utf-8')
    pre=r'''\documentclass[10pt,a4paper]{article}
\usepackage{fontspec}
\setmainfont{Times New Roman}
\setsansfont{Arial}
CNPKG
\usepackage[margin=1.9cm]{geometry}
\usepackage{graphicx,booktabs,array,xcolor,flafter,placeins}
\usepackage{titlesec,caption,fancyhdr}
\usepackage{xurl}
\usepackage[colorlinks=true,urlcolor=blue,linkcolor=black]{hyperref}
\setlength{\parindent}{1em}
\setlength{\parskip}{3pt}
\linespread{1.06}
\titleformat{\section}{\sffamily\large\bfseries\color{blue!45!black}}{Appendix \thesection}{0.6em}{}
\titleformat{\subsection}{\sffamily\normalsize\bfseries}{}{0pt}{}
\titlespacing*{\subsection}{0pt}{9pt}{3pt}
\captionsetup{font={small,sf},labelfont=bf,justification=raggedright,singlelinecheck=false}
\pagestyle{fancy}\fancyhf{}\fancyhead[L]{\small\sffamily SciForge | Technical report appendix draft}\fancyhead[R]{\small\sffamily 10 December 2026}\fancyfoot[C]{\thepage}
\setlength{\headheight}{14pt}
\setcounter{secnumdepth}{1}
\emergencystretch=2em
\renewcommand{\topfraction}{0.95}\renewcommand{\bottomfraction}{0.95}\renewcommand{\textfraction}{0.05}\renewcommand{\floatpagefraction}{0.75}
\begin{document}\appendix
\renewcommand{\thefigure}{\thesection\arabic{figure}}
\input{CASEFILE}
\end{document}
'''
    pre=pre.replace('CNPKG',r'\usepackage[UTF8,fontset=windows]{ctex}' if cn else '').replace('CASEFILE',f'case_appendix.{lang}.tex')
    (ROOT/f'preview.{lang}.tex').write_text(pre,encoding='utf-8')

evidence={
 'case_repository':'https://github.com/MultiHugo/sciforge-self-evolution',
 'case_snapshot':'appendix-2026-12-10-v1',
 'base_repository':'https://github.com/jiweichen28-web/sciforge-self-evolution',
 'base_commit':'71f09166e17284c35a1427256ea90976fef25ea5',
 'claims':[
  {'claim':'Calibration task and multi-panel error-bar defect','source':'provenance/phase0_probe_report.md; outputs/appendix_H_final.en.md','scope':'archived base experiment'},
  {'claim':'Paired public/hidden scenario counts and follow-up token use','source':'evidence/table_H1_data.json','scope':'archived base experiment, redrawn without rerunning trials'},
  {'claim':'Activation/cold-restart/rollback readiness','source':'evidence/table_H2_summary.json','scope':'archived base experiment, no new timing benchmark'},
  {'claim':'Previous check result provided to further revision; stale feedback cleared','source':'evidence/workbench-update.json','scope':'implementation and focused regression; not a repeated five-trial experiment'},
  {'claim':'2 migrated reports, 1 new report, 2 admin changes, reply persistence','source':'evidence/deployment-verification.json','scope':'live deployment acceptance on 2026-12-08'},
 ],
 'not_demonstrated':['Multiple real reporters aggregated into a repair experiment','Scheduled daily reproduction','New plugin generated and released from the new server reports','Fresh full dialogue summarization recheck after this deployment','Windows local candidate isolation and self-evolution'],
 'operational_note':'Fresh model execution encountered HTTP 429. This deployment acceptance submitted through the plugin detail form. Prior dialogue feedback was tested before the storage migration. No credentials, user tokens, server administrator notes or private report contents are packaged.',
 'original_figures':'Unmodified copies, attributed to the base case and identified by repository commit.'
}
(ROOT/'evidence/source-index.json').write_text(json.dumps(evidence,ensure_ascii=False,indent=2),encoding='utf-8')
(ROOT/'preview/figure-qa.json').write_text(json.dumps(qa,indent=2),encoding='utf-8')
(ROOT/'使用说明.txt').write_text('''本材料是同一科研绘图自进化案例的延续稿。公开仓库：https://github.com/MultiHugo/sciforge-self-evolution
固定版本：appendix-2026-12-10-v1。

正文：case_text.zh.txt（中文审阅）；case_text.en.txt（英文正文）。
LaTeX：case_appendix.en.tex / case_appendix.zh.tex，可在技术报告 appendix 块中 input；引用 figures/*.pdf。
PDF：preview.en.pdf / preview.zh.pdf，为独立预览。预览暂从 Appendix A 编号，集成时继承报告编号，不擅自确定它为 H 或新案例编号。
新增配图：figures 内三张 SVG，文字、线条和形状可编辑，同时提供矢量 PDF。
原始配图：original-figures 内原仓库 H1、H2 SVG；H1 另有 draw.io 源。原图未改动，不代表新部署结果。
证据：evidence/source-index.json 对应正文事实；paired-results.csv 是图 2 的精简数据。
复现：python -X utf8 build_appendix.py；xelatex -interaction=nonstopmode -halt-on-error preview.en.tex（两次），中文同理。

制作口径：基础实验是本案例已有证据，不冒充本次新跑结果。新扩展已验证上报与管理员回复，尚未证明多用户反馈驱动新版本发布。图 1 直接沿用原版 H1 的前四层，在第五层扩展用户反馈；末尾虚线框标出这一步。
编辑说明：图 1 在原版 H1 SVG 上扩展，由 redesign_figure1.py 生成；图 2、3 由 redesign_figures23.py 生成；图 2 直接读取归档 JSON。中英文正文由 report_content.py 维护。英文字体 Arial，白底、低饱和色、无位图。原始配图保留来源与固定版本信息。
''',encoding='utf-8')
print(json.dumps({'output':str(ROOT),'figures':qa,'public_scores':rows},ensure_ascii=False,indent=2))
