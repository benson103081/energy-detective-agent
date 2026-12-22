"""Typeset the same reviewed content in editable Office and standalone web formats."""
from docx import Document
from docx.enum.section import WD_ORIENT, WD_SECTION
from docx.shared import Pt, RGBColor, Mm
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.opc.constants import RELATIONSHIP_TYPE as RT
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT
from docx.enum.text import WD_TAB_ALIGNMENT
from html import escape
from base64 import b64encode
from paper import *
from figures import diagrams

NAVY='102D40'
GREEN='006E62'
GRAY='45606F'
PALE='E3F3EF'
WHITE='FFFFFF'
ORANGE='B5471D'
FONT='Microsoft JhengHei'
W=483

def xml(name,**attrs):
    x=OxmlElement('w:'+name)
    for key,v in attrs.items():
        x.set(qn('w:'+key),str(v))
    return x

def style(run,size=11,color=NAVY,bold=False,font=FONT):
    run.font.name=font
    run._element.rPr.rFonts.set(qn('w:eastAsia'),FONT)
    run.font.size=Pt(size)
    run.font.color.rgb=RGBColor.from_string(color)
    run.font.bold=bold

def paragraph(parent,text='',size=11,color=NAVY,bold=False,pre=0,post=5,
              line=None,shade='',heading=False,first=False,font=FONT,new=False):
    p=parent.paragraphs[0] if first else parent.add_paragraph()
    if first:
        p.style='Normal'
    if heading:
        p.style='Heading 1'
    pf=p.paragraph_format
    pf.space_before=Pt(pre)
    pf.space_after=Pt(post)
    pf.line_spacing=Pt(line or size*1.57)
    pf.keep_with_next=False
    pf.widow_control=False
    pf.page_break_before=new
    prop=p._p.get_or_add_pPr()
    prop.append(xml('snapToGrid',val=0))
    if shade:
        prop.append(xml('shd',fill=shade))
        pf.left_indent=Pt(7)
        pf.right_indent=Pt(7)
    if text:
        style(p.add_run(text),size,color,bold,font)
    return p

def link(p,text,url,size):
    node=OxmlElement('w:hyperlink')
    node.set(qn('r:id'),p.part.relate_to(url,RT.HYPERLINK,is_external=True))
    r=p.add_run(text)
    style(r,size,GREEN)
    node.append(r._r)
    p._p.append(node)

def grid(doc,widths,rows,size):
    assert sum(widths)==100 and all(len(row)==len(widths) for row in rows),rows[0]
    tab=doc.add_table(rows=0,cols=len(widths))
    tab.autofit=False
    pr=tab._tbl.tblPr
    margin=xml('tblCellMar')
    for side in ['left','right','top','bottom']:
        margin.append(xml(side,w=75 if side in ('left','right') else 105,type='dxa'))
    pr.append(margin)
    for col,w in zip(tab.columns,widths):
        col.width=Pt(W*w/100)
    for i,row in enumerate(rows):
        tr=tab.add_row()
        props=tr._tr.get_or_add_trPr()
        props.append(xml('cantSplit'))
        if i==0:
            props.append(xml('tblHeader'))
        for j,(cell,t,w) in enumerate(zip(tr.cells,row,widths)):
            cell.width=Pt(W*w/100)
            cell.vertical_alignment=WD_CELL_VERTICAL_ALIGNMENT.CENTER
            keycol=j==0 or (j==2 and rows[0][0]=='組員')
            shade=NAVY if not i else ('E2F2EE' if keycol else 'F0F5F6' if i%2 else 'FAFBFB')
            cell._tc.get_or_add_tcPr().append(xml('shd',fill=shade))
            paragraph(cell,t,size,WHITE if not i else GREEN if keycol else NAVY,
                      i==0 or keycol,0,0,size*1.41,first=True)
    paragraph(doc,'',2,post=0,line=4)

def image(doc,name,alt='',w=W-1):
    p=paragraph(doc,'',post=3,line=12)
    p.paragraph_format.line_spacing=1.0
    pic=p.add_run().add_picture(str(ASSETS/(name+'.png')),width=Pt(w))
    pic._inline.docPr.set('descr',alt or name)

def create(label):
    doc=Document()
    doc.core_properties.title=TITLE+' | '+label
    doc.core_properties.author='第 3 組'
    doc.core_properties.last_modified_by='第 3 組'
    doc.core_properties.comments=''
    sec=doc.sections[0]
    sec.page_width=Mm(210)
    sec.page_height=Mm(297)
    sec.top_margin=Mm(21)
    sec.bottom_margin=Mm(19)
    sec.left_margin=sec.right_margin=Pt(55.5)
    sec.header_distance=Mm(10)
    sec.footer_distance=Mm(9)
    p=paragraph(sec.header,'ENERGY DETECTIVE     /     '+label+'\t物聯網數據分析與應用     •     第 3 組',9,GREEN,True,first=True)
    p.paragraph_format.tab_stops.add_tab_stop(Pt(482),WD_TAB_ALIGNMENT.RIGHT)
    p=paragraph(sec.footer,'建築用電異常調查 AI Agent     /     2026.12\t',9,GRAY,first=True)
    p.paragraph_format.tab_stops.add_tab_stop(Pt(482),WD_TAB_ALIGNMENT.RIGHT)
    p._p.append(xml('fldSimple',instr='PAGE'))
    return doc

def word(final,pages):
    doc=create('TECHNICAL WHITE PAPER' if final else 'PROJECT PROPOSAL')
    paragraph(doc,'TECHNICAL WHITE PAPER     /     期末技術白皮書' if final else 'PROJECT PROPOSAL     /     期末專題提案',14,GREEN,True,21,15)
    paragraph(doc,'Energy Detective',38,NAVY,True,0,0,56)
    paragraph(doc,'建築用電異常調查 AI Agent',25,NAVY,True,0,18,42)
    image(doc,'event' if final else 'concept','晚間電量與同時段基準' if final else '三天用電型態示意')
    paragraph(doc,'綠色為原始電量，白線為分時基準。橘色僅標出測試副本中額外增加的電量。' if final else '概念示意　｜　相同時段的歷史用電型態可作為比較起點。',9,GRAY,False,2,18)
    paragraph(doc,'晚上九點，這棟樓的用電值得追查嗎？',17,GREEN,True,0,5)
    paragraph(doc,'同一棟教學大樓，晚上的用電比白天少，離平常的用量卻更遠。我們從這一小時開始，追查一則警示怎麼產生，以及代理人為什麼查對氣溫卻選錯建議。' if final else '從一棟教學大樓的晚間用電出發，設計能辨認偏差、查找證據並交代限制的調查工具，讓值班人員知道下一步該調閱哪一份紀錄。',12,NAVY,False,0,15)
    paragraph(doc,'第 3 組　 /　 '+'　　　'.join(TEAM),12,NAVY,True,9,9,24,shade=PALE)
    paragraph(doc,'閱讀索引',12,GREEN,True,14)
    index=('02　摘要    /    03　緒論    /    04　相關研究    /    05　領域判斷    /    07　系統設計\n'+
           ('11　實驗設計    /    12　結果    /    16　結論    /    17　附錄    /    22　參考文獻\n23　DIC3 專題解析    /    25　研究資訊圖表' if final else '11　實驗設計    /    12　驗收    /    13　預期貢獻    /    14　附錄    /    18　參考文獻'))
    paragraph(doc,index,10.5,GRAY)
    p=paragraph(doc,'',pre=8)
    link(p,REPO,REPO,10)
    for page,(tag,title,blocks) in enumerate(pages,2):
        if final and page==25:
            sec=doc.add_section(WD_SECTION.NEW_PAGE)
            sec.orientation=WD_ORIENT.LANDSCAPE
            sec.page_width=Mm(297)
            sec.page_height=Mm(210)
            sec.left_margin=sec.right_margin=Pt(60)
            sec.top_margin=Pt(18)
            sec.bottom_margin=Pt(40)
            sec.header.is_linked_to_previous=False
            sec.footer.is_linked_to_previous=False
            sec.footer_distance=Pt(14)
            p=paragraph(sec.footer,title+'     /     '+blocks[0][2]+'\t',9,GRAY,first=True)
            p.paragraph_format.tab_stops.add_tab_stop(Pt(720),WD_TAB_ALIGNMENT.RIGHT)
            p._p.append(xml('fldSimple',instr='PAGE'))
            image(doc,'Infographic',blocks[0][2],720)
            continue
        paragraph(doc,tag,11,GREEN,True,0,7,new=True)
        paragraph(doc,title,23,NAVY,True,0,17,37,heading=True)
        for b in blocks:
            if isinstance(b,str):
                paragraph(doc,b,12,post=8,line=20.5)
            elif b[0]=='sub':
                paragraph(doc,b[1],14,GREEN,True,11,5,23)
            elif b[0]=='call':
                paragraph(doc,b[1],12,GREEN,True,12,8,22,shade=PALE)
            elif b[0]=='table':
                grid(doc,b[1],b[2],b[3]+(1.4 if 'ARTICLE SUMMARY' in tag else 0 if final and page==14 else 0.5))
            elif b[0]=='code':
                paragraph(doc,'\n'.join(b[1]),10,NAVY,False,3,6,15,shade='EFF4F6',font='Consolas')
            elif b[0]=='fig':
                image(doc,b[1],b[2])
                paragraph(doc,b[2],9.5,GRAY,False,1,6)
            elif b[0]=='ref':
                p=paragraph(doc,b[1]+'    ',11,NAVY,True,5,8,18)
                link(p,b[2],b[3],11)
    doc.save(REVIEW/'Report.docx' if final else OUT/'Proposal.docx')

def web(name,pages):
    def img(key,caption):
        data=b64encode((ASSETS/(key+'.png')).read_bytes()).decode()
        return '<figure><img alt="'+escape(caption)+'" src="data:image/png;base64,'+data+'"><figcaption>'+escape(caption)+'</figcaption></figure>'
    md=['# '+TITLE,'第 3 組　｜　物聯網數據分析與應用','　 /　 '.join(TEAM)]
    edition='期末技術白皮書' if name=='Report' else '專題提案'
    cover=img('event','三月十五日的原始讀值。橘色為人工測試增量，白線為分時基準。') if name=='Report' else img('concept','三天的用電型態概念示意。')
    md[0]+='　｜　'+edition
    md.append('![調查情境](../../assets/'+('event' if name=='Report' else 'concept')+'.png)')
    sections=[]
    links=[]
    for i,(tag,title,blocks) in enumerate(pages,1):
        links.append(f'<a href="#p{i}">{i+1:02}　{escape(title)}</a>')
        lines=[f'<section id="p{i}"><small>{tag}</small><h2>{title}</h2>']
        md.append(f'## {tag}　{title}')
        for b in blocks:
            if isinstance(b,str):
                md.append(b)
                lines.append('<p>'+escape(b)+'</p>')
            elif b[0] in ('sub','call'):
                t='h3' if b[0]=='sub' else 'blockquote'
                md.append(('### ' if t=='h3' else '> ')+b[1])
                lines.append('<'+t+'>'+escape(b[1])+'</'+t+'>')
            elif b[0]=='table':
                rows=b[2]
                text=['| '+' | '.join(row)+' |' for row in rows]
                text.insert(1,'|'+'---|'*len(rows[0]))
                md.append('\n'.join(text))
                lines.append('<div class="scroll"><table>')
                for j,row in enumerate(rows):
                    t='td' if j else 'th'
                    lines.append('<tr>'+''.join('<'+t+'>'+escape(cell)+'</'+t+'>' for cell in row)+'</tr>')
                lines.append('</table></div>')
            elif b[0]=='fig':
                md.append(f'![{b[2]}](../../assets/{b[1]}.png)')
                lines.append(img(b[1],b[2]))
            elif b[0]=='code':
                text='\n'.join(b[1])
                md.append('~~~text\n'+text+'\n~~~')
                lines.append('<pre>'+escape(text)+'</pre>')
            elif b[0]=='ref':
                lines.append(f'<p><b>{b[1]}</b>　<a href="{b[3]}">{escape(b[2])}</a></p>')
                md.append(f'- {b[1]} [{b[2]}]({b[3]})')
        sections.append(''.join(lines)+'</section>')
    research = ROOT/'docs'/'research'
    research.mkdir(parents=True, exist_ok=True)
    (research/('proposal_source.md' if name=='Proposal' else 'final_report.md')).write_text('\n\n'.join(md)+'\n',encoding='utf-8')
    head='''<!doctype html><html lang="zh-Hant-TW"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Energy Detective</title><style>
*{box-sizing:border-box}body{font:17px/1.82 "Segoe UI","Microsoft JhengHei",sans-serif;margin:0;color:#102d40;background:#edf3f3}
header{background:#102d40;color:white;padding:44px 6%}header small{color:#79e2c6}header figure{max-width:800px;margin-bottom:0}header figcaption{color:#c3e9e0}h1{line-height:1.3;font-size:clamp(26px,4vw,48px)}
main{display:grid;grid-template-columns:270px minmax(0,1fr);gap:25px;max-width:1400px;margin:24px auto;padding:0 22px}
nav{position:sticky;top:20px;max-height:95vh;overflow:auto;align-self:start}a{color:#00695f;text-underline-offset:4px;overflow-wrap:anywhere}
header{padding-bottom:24px}nav a{display:block;text-decoration:none;padding:6px 0;font-size:14px}nav a:hover{text-decoration:underline}
section{padding:clamp(20px,4vw,54px);background:white;margin-bottom:18px;border-radius:9px;scroll-margin-top:14px}
h2{font-size:1.6em;line-height:1.45;margin:8px 0 24px}h3,small{color:#006e62;font-weight:700}h3{margin-bottom:5px}p{margin:4px 0 16px}
blockquote,pre{padding:15px 20px;margin:15px 0;background:#e5f4ee;border-left:4px solid #007563;font-weight:bold}
figure{margin:22px 0}img{display:block;width:100%;height:auto}figcaption{font-size:14px;color:#486170}
.scroll,pre{overflow:auto}pre{font:15px/1.6 Consolas,monospace}table{font-size:15px;width:100%;border-collapse:collapse;line-height:1.6}
th,td{padding:11px 10px;min-width:74px;text-align:left}tr:nth-child(even){background:#eff5f5}th{background:#113345;color:white}
@media(max-width:950px){main{display:block;padding:0 12px}nav{position:static;max-height:230px;margin:20px 0}body{font-size:16px}}
@media print{@page{size:A4;margin:16mm}body{font-size:10pt;background:white;line-height:1.5}nav{display:none}main{display:block;padding:0}section{break-before:page;padding:0}table,pre{font-size:9pt}th,td{padding:4px;min-width:0}pre{white-space:pre-wrap}tr,figure{break-inside:avoid}*{print-color-adjust:exact}}
</style></head><body>'''
    html=head.replace('<title>Energy Detective</title>', '<title>Energy Detective ｜ '+edition+'</title>')+'<header><small>物聯網數據分析與應用　 /　第 3 組　 /　'+('期末技術白皮書' if name=='Report' else '專題提案')+'</small><h1>'+TITLE+'</h1>'+md[2]+cover+'</header><main><nav aria-label="目錄">'+''.join(links)+'</nav><article>'+''.join(sections)+'</article></main></body></html>'
    (REVIEW/(name+'.html')).write_text(html,encoding='utf8')

if __name__=='__main__':
    OUT.mkdir(exist_ok=True)
    REVIEW.mkdir(parents=True,exist_ok=True)
    diagrams()
    for final in [False,True]:
        pages=plan(final)
        name='Report' if final else 'Proposal'
        print(name,'target pages',1+len(pages))
        word(final,pages)
        web(name,pages)
