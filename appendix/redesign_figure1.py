"""Extend the original H1 SVG, preserving its native vector artwork and style."""
from pathlib import Path
from xml.etree import ElementTree as ET
from reportlab.graphics import renderPDF
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from svglib.svglib import svg2rlg
from svglib.fonts import register_font
import fitz

NS = 'http://www.w3.org/2000/svg'
ET.register_namespace('', NS)

def build(root):
    root = Path(root)
    svg = ET.parse(root/'original-figures/figure_H1.svg').getroot()
    svg.set('height', '980px')
    svg.set('viewBox', '0 0 971 980')
    title = svg.find(f'.//{{{NS}}}g[@data-cell-id="title"]//{{{NS}}}text')
    title.text = 'Controlled evolution & user feedback'
    # Normalize draw.io's CSS px font units for consistent SVG/PDF conversion.
    for node in svg.iter():
        size=node.get('font-size')
        if size and size.endswith('px'):node.set('font-size',size[:-2])
    pdfmetrics.registerFont(TTFont('Arial','C:/Windows/Fonts/arial.ttf'))
    pdfmetrics.registerFont(TTFont('Arial-Bold','C:/Windows/Fonts/arialbd.ttf'))
    pdfmetrics.registerFontFamily('Arial',normal='Arial',bold='Arial-Bold')
    register_font('Arial','C:/Windows/Fonts/arial.ttf',rlgFontName='Arial')
    register_font('Arial','C:/Windows/Fonts/arialbd.ttf',weight='bold',rlgFontName='Arial-Bold')
    # Keep every original workflow shape, connector and metric in place.
    ext = ET.SubElement(svg, f'{{{NS}}}g', {'id': 'server-feedback-extension'})
    def el(tag, **attrs):
        return ET.SubElement(ext, f'{{{NS}}}{tag}', {k.replace('_','-'): str(v) for k,v in attrs.items()})
    def rect(x,y,w,h,fill='#ffffff',stroke='#c8d4e3',dash=None):
        a=dict(x=x,y=y,width=w,height=h,rx=8,ry=8,fill=fill,stroke=stroke,stroke_width=1.35)
        if dash:a['stroke_dasharray']=dash
        el('rect',**a)
    def text(x,y,value,size=14,bold=False,color='#465C76',anchor='middle'):
        e=el('text',x=x,y=y,font_family='Arial',font_size=size,font_weight='bold' if bold else 'normal',fill=color,text_anchor=anchor)
        e.text=value
    def arrow(x1,y1,x2,y2,color='#526d8a',dash=None):
        a=dict(x1=x1,y1=y1,x2=x2,y2=y2,stroke=color,stroke_width=1.65)
        if dash:a['stroke_dasharray']=dash
        el('line',**a)
        points=f'{x2},{y2} {x2-8},{y2-4} {x2-8},{y2+4}' if y1==y2 else f'{x2},{y2} {x2-4},{y2-8} {x2+4},{y2-8}'
        el('polygon',points=points,fill=color)
    rect(20.5,724.5,908,234,fill='#f7f9fc')
    text(42,756,'5',18,True,'#1B365D','start')
    text(66,756,'User feedback & centralized maintenance',18,True,'#1B365D','start')
    text(906,756,'NEW DEPLOYMENT',12,True,'#526d8a','end')
    items=[
        (66,'User report','Describe the issue','Preview & confirm'),
        (280,'SciForge server','Account-bound record','Server-local storage'),
        (494,'Administrator','Triage & track progress','Record a public reply'),
        (708,'User response','View status & reply','History retained'),
    ]
    for x,heading,line1,line2 in items:
        rect(x,775,174,80,fill='#e6f5ef' if x==708 else '#ffffff',stroke='#1b8a6b' if x==708 else '#c8d4e3')
        text(x+87,799,heading,16,True,'#192D47')
        text(x+87,821,line1,13)
        text(x+87,841,line2,13)
    for x in [240,454,668]:arrow(x,815,x+40,815)
    rect(66,881,816,57,fill='#fff8e8',stroke='#d97706',dash='5 4')
    arrow(581,855,581,881,'#d97706','5 4')
    text(474,904,'Next: team reproduction, repair & release',16,True,'#192D47')
    text(474,925,'Planned team-maintenance stage',13,color='#8c510b')
    desc=ET.SubElement(svg,f'{{{NS}}}desc')
    desc.text='Adapted directly from the original H1 vector figure at commit 71f0916. Stages 1–4 retain the archived base experiment. Stage 5 adds the verified server feedback path; the dashed final box is planned follow-up.'
    out=root/'figures/figure_1_feedback_and_evolution.svg'
    ET.ElementTree(svg).write(out,encoding='utf-8',xml_declaration=True)
    assert not svg.findall(f'.//{{{NS}}}image')
    drawing=svg2rlg(str(out))
    renderPDF.drawToFile(drawing,str(out.with_suffix('.pdf')))
    doc=fitz.open(out.with_suffix('.pdf'))
    doc[0].get_pixmap(matrix=fitz.Matrix(1.5,1.5)).save(root/'preview/figure_1_feedback_and_evolution.png')
    return {'file':out.name,'source':'original-figures/figure_H1.svg','originalWorkflowPreserved':True,'editableTextElements':len(svg.findall(f'.//{{{NS}}}text')),'embeddedBitmaps':0}

if __name__=='__main__':
    print(build(Path(__file__).resolve().parent))
