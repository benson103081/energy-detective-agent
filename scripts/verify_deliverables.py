"""Release checks for the actual Office exports, evidence, media and offline package."""
from pathlib import Path
from html.parser import HTMLParser
import argparse, hashlib, json, os, re, subprocess, sys, tempfile, zipfile
from xml.etree import ElementTree as ET
import pymupdf as fitz
from docx import Document
from pptx import Presentation

ROOT=Path(__file__).resolve().parents[1]
os.chdir(ROOT)
sys.path.insert(0,str(ROOT))
from paper import plan,articles,questions,algorithm,extra,metrics,rep,refs,TEAM
from outline import rows
from robustness import breakdown
from analysis_energy import read
from submission import OUTPUTS, write_submission

dest=Path('deliverables')
review=Path('.media/review')
demo=Path('Demo.html')
PAGES={'Final':23,'Proposal-slides':27,'Report':25,'Proposal':18,'Script':8,'Infographic':1,'A2Z':1,'DIC3-analysis':2}
FILES=set(OUTPUTS)
PROOFS={f'{name}.pdf' for name in PAGES if name not in ('Report','Proposal')} | {
    'Proposal.pptx','Report.docx','Script.docx','Demo.mp4','Report.html','Proposal.html','Final.srt'}

def artifact(name):
    return (dest if name in FILES else review)/name

BUILD_SOURCES={
    'talk.txt','assets/dashboard.html','requirements-docs.txt','RefreshVideo.cmd','export.ps1',
    'deck.py','record.py','film.py','voice.ps1','scripts/office.ps1','scripts/build_all.py',
    'scripts/build_deliverables.py','scripts/assemble_proposal.py','scripts/figures.py',
    'scripts/paper.py','scripts/outline.py','scripts/finish_slides.py','scripts/slides.json',
    'scripts/slides_base.json','scripts/verify_deliverables.py','scripts/export_analysis.py','scripts/submission.py'
}
STATUS=[]
def check(ok,why):
    if not ok:raise AssertionError(why)
def done(s):
    print('PASS',s,flush=True)
    STATUS.append(s)
def compact(s):
    return re.sub(r'\s+','',s).replace('\u200b','').replace('\xad','')
def sha(data):return hashlib.sha256(data).hexdigest()
def run(cmd):
    return subprocess.run(cmd,check=True,stdout=subprocess.PIPE).stdout

def presentation(name,editorial,talk,pdf=None):
    ppt=Presentation(artifact('Final.pptx' if name=='Final' else 'Proposal.pptx'))
    check(len(ppt.slides)==PAGES[name],name)
    first=' '.join(x.text for x in ppt.slides[0].shapes if x.has_text_frame)
    check(all(member in first for member in TEAM) and not re.search(r'(?<!\d)\d{10}(?!\d)',first),name)
    if name=='Final':
        cue=' '.join(x.text for x in ppt.slides[11].shapes if x.has_text_frame)
        check('05:15–06:45' in cue and 'Final.mp4' in cue and 'Demo.mp4' not in cue,'demo fallback')
    for i,slide in enumerate(ppt.slides):
        notes=slide.notes_slide.notes_text_frame.text
        check(len(notes)>30,(name,i+1,'missing notes'))
        editorial(notes,(name,i+1,'notes'))
        if name=='Final':
            check(compact(talk[i][-1].replace('／','')) in compact(notes),(i,'script mismatch'))
            if i==11:check(any(x.shape_type==16 for x in slide.shapes),'demo on slide 12')
        for shape in slide.shapes:
            check(min(shape.top,shape.left)>=-5000 and shape.top+shape.height<=ppt.slide_height+5000 and shape.left+shape.width<=ppt.slide_width+5000,(name,i+1,'shape bounds'))
            if pdf is not None and shape.has_text_frame and shape.text.strip():
                check(compact(shape.text) in compact(pdf[i].get_text()),(name,i+1,'slide text not in PDF',shape.text))

def office(full):
    check(demo.is_file(),'missing standalone replay')
    check({p.name for p in dest.iterdir() if not p.name.startswith('~$') and p.name!='EnergyDetective-Final.zip'}==FILES,
          'deliverables/ should contain only five files and the optional handover ZIP')
    for f in sorted(FILES | (PROOFS if full else set())):
        path=artifact(f)
        check(path.is_file() and path.stat().st_size>500,path)
        if path.suffix in ('.docx','.pptx'):
            with zipfile.ZipFile(path) as z:
                check(z.testzip()==None,f)
                for x in z.namelist():
                    if x.endswith(('.xml','.rels')):
                        ET.fromstring(z.read(x))
                if f=='Final.pptx':
                    movies=[x for x in z.namelist() if x.endswith('.mp4')]
                    check(len(movies)==1,'embedded video count')
                    movie=z.read(movies[0])
                    if full:
                        check(movie==(review/'Demo.mp4').read_bytes(),'Demo mismatch')
    done('Five submission files, Office XML and embedded demo')
    talk=[l.split('|') for l in Path('talk.txt').read_text(encoding='utf8').splitlines()]
    check(len(talk)==23 and sum(int(l[2]) for l in talk)==720,'slide count and lecture duration')
    check(talk[11][0]=='12' and int(talk[11][2])==90 and sum(int(l[2]) for l in talk[:11])==315,'Demo placement')
    def editorial(txt,source):
        # Scientific labels such as B1, C01 and E117 refer to methods, tasks and events.
        bad=re.search(r'\b(?:A\s*[–~-]\s*[FZ]|G\s*[–~-]\s*L|PA\s*[–~-]\s*PM|W\s*[–~-]\s*Z|P[A-M]\s+[A-Z]|A\s+Attention|B\s+But|C\s+Cure|D\s+Development|E\s+Experiments|F\s+Findings|A2Z)\b',txt)
        check(not bad,(source,bad and bad.group()))
    if full:
        for key in ('final_report.md','proposal_source.md'):
            editorial((Path('research')/key).read_text(encoding='utf8'),key)
        for f in ('Report.html','Proposal.html','Final.srt'):
            editorial((review/f).read_text(encoding='utf8'),f)
    else:
        presentation('Final',editorial,talk)
    for name,pages in PAGES.items():
        if not full and name not in ('Proposal','Report'):
            continue
        with fitz.open(artifact(name+'.pdf')) as pdf:
            check(len(pdf)==pages,(name,len(pdf)))
            for j,p in enumerate(pdf):
                if name in ('Infographic','A2Z'):
                    check(p.rect.width>p.rect.height and p.get_images(),name)
                    continue
                tx=p.get_text()
                editorial(tx,(name,j+1))
                regions=[fitz.Rect(im['bbox']) for im in p.get_image_info()]
                for block in p.get_text('dict',flags=0)['blocks']:
                    for line in block['lines']:
                        words=''.join(span['text'] for span in line['spans']).strip()
                        if not words:
                            continue
                        bounds=fitz.Rect(line['bbox'])
                        for region in regions:
                            overlap=region&bounds
                            check(overlap.width*overlap.height<=0.05*bounds.width*bounds.height,
                                  (name,j+1,'text overlaps image',words))
                if name=='Report' and j==24:
                    top=min(r[1] for r in p.get_text('blocks') if r[4].strip())
                    check(len(regions)==1 and top-regions[0].y1>=12,'infographic footer clearance')
                check(len(tx.strip())>35,(name,j+1))
                check(not re.search('�|□|第\\s*25\\s*組|待填|TODO|Lorem ipsum',tx),(name,j+1,'placeholder'))
                for x,y,u,v,*_ in p.get_text('blocks'):
                    check(x>=-1 and y>=-1 and u<=p.rect.width+1 and v<=p.rect.height+1,(name,j+1,'bounds'))
            if name in ('Proposal','Report'):
                src=plan(name=='Report')
                if name=='Proposal' or full:
                    doc=Document(artifact(name+'.docx'))
                    check(len(doc.inline_shapes)>=3,name)
                cover=pdf[0].get_text()
                check(all(member in cover for member in TEAM) and not re.search(r'(?<!\d)\d{10}(?!\d)',cover),name)
                for i,(_,title,blocks) in enumerate(src,1):
                    tx=compact(pdf[i].get_text())
                    check(compact(title) in tx,(name,i+1,title))
                    for b in blocks:
                        if isinstance(b,str): parts=[b]
                        elif b[0]=='table':parts=[val for row in b[2] for val in row]
                        elif b[0]=='code':parts=b[1]
                        elif b[0]=='fig':parts=[b[2]]
                        elif b[0]=='ref':parts=[b[2]]
                        else:parts=[b[1]]
                        for s in parts:
                            # PDF extractors insert column gaps inside table cells.
                            if compact(s) not in tx:
                                check(all(ch in tx for ch in compact(s)),(name,i+1,s))
                check(len(src[0][2])>=6 and all(isinstance(b,str) for b in src[0][2][:6]),'six narrative paragraphs')
                check(all(s in compact(pdf[6].get_text()) for s in '①②③④⑤⑥⑦⑧'),'numbered architecture')
                if name=='Report':
                    check(pdf[-1].rect.width>pdf[-1].rect.height and pdf[-1].get_images(),'landscape appendix')
                    check('技術白皮書' in pdf[0].get_text(),'cover')
                    check('05:15–06:45' in compact(pdf[22].get_text()),'demo timing in white paper')
                    check(all('DIC3/' in compact(pdf[i].get_text()) for i in (22,23)),'DIC3 pages')
                if name=='Report' and full:
                    with fitz.open(review/'DIC3-analysis.pdf') as appendix:
                        for j,page in enumerate(appendix):
                            check(page.read_contents()==pdf[22+j].read_contents(),'DIC3 source commands')
                            check(page.get_text()==pdf[22+j].get_text(),'DIC3 text')
                            check(page.get_pixmap().samples==pdf[22+j].get_pixmap().samples,'DIC3 extract')
                urls={l.get('uri','') for l in pdf[21 if name=='Report' else 17].get_links()}
                check(all(url in urls for _,_,url in refs),(name,urls))
            if name in ('Final','Proposal-slides'):
                presentation(name,editorial,talk,pdf)
            if name=='Script':
                text=compact(''.join(p.get_text() for p in pdf))
                for line in talk:
                    for s in line[-1].split('／'):
                        check(compact(s) in text,('Script PDF',s))
    done(f'PDF pages and links, {50 if full else 23} slides with notes, DIC3 appendix and infographic')
    check(len(rows)==38 and len(questions)==10 and len(articles)==10,'coverage')
    for row in rows:
        for field,limit in zip(row[3:],(PAGES['Proposal'],PAGES['Report'],PAGES['Final'])):
            check(all(1<=int(i)<=limit for i in re.findall(r'\d+',field)),('mapping',row))
    check([int(l[:2]) for l in algorithm]==list(range(1,20)),'algorithm')
    check(all(len(row)==8 for row in articles),'article headers')
    check(len(extra['selected'])==16 and len(extra['sensitivity'])==12,'robustness')
    check(breakdown(read('cpu_runs.json'))==extra['agents'],'CPU summary')
    check([r['passed'] for r in rep['summary'].values()]==[30,27,27],'replication')
    check([r['tokens'] for r in rep['summary'].values()]==[0,1524,2208],'replication usage')
    done('38 A-Z entries, two eight-column evidence tables, ten questions, 19-line algorithm, frozen results')
    return movie

class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids=[];self.targets=[];self.images=[]
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if a.get('id'): self.ids.append(a['id'])
        if a.get('href'):self.targets.append(a['href'])
        if a.get('src'):self.images.append(a['src'])

def files():
    for x in sorted(Path('.').iterdir()):
        if x.is_file() and (x.name=='.gitignore' or x.name in BUILD_SOURCES or x==demo or x.suffix in ('.cmd','.py','.md','.ps1')):
            yield x
    for folder in ['assets','docs','openspec','research','scripts','results','deliverables']:
        for x in sorted(Path(folder).rglob('*')):
            if not x.is_file() or '__pycache__' in x.parts or x.name.startswith('~$'): continue
            if folder=='deliverables' and (x.parent!=dest or x.name not in FILES):continue
            if folder=='research' and x.name in ('final_report.md','proposal_source.md'):continue
            if folder=='results' and x.name not in ('LICENSE','REPORT.md','cpu_runs.json','checks.json','metrics.json','replication.json','robustness.json','sample.json'):continue
            if folder=='assets' and x.name not in ('architecture.png','flowchart.png','dashboard.html'):continue
            if folder in ('scripts','research','docs','openspec') and x.suffix not in ('.py','.json','.md','.yaml','.ps1','.txt') and x.name!='.gitkeep':continue
            yield x

def links(full):
    paths=set(files())
    missing=BUILD_SOURCES.difference(p.as_posix() for p in paths)
    check(not missing,('Missing local build inputs',sorted(missing)))
    for x in paths:
        if x.suffix=='.md':
            text=x.read_text(encoding='utf8')
            for u in re.findall(r'\]\(([^)]+)\)',text):
                if not u.startswith(('http:','https:','#','mailto:')):
                    p=(x.parent/u.split('#')[0]).resolve().relative_to(ROOT)
                    check(p in paths or p.is_dir(),(x,u))
    for x in [demo]+([review/'Report.html',review/'Proposal.html'] if full else []):
        s=x.read_text(encoding='utf8')
        parsed=Links();parsed.feed(s)
        check(len(parsed.ids)==len(set(parsed.ids)),x)
        check(all(not t.startswith('#') or t[1:] in parsed.ids for t in parsed.targets),x)
        check(all(t.startswith('data:image/png;base64,') for t in parsed.images),x)
        check('/*STATE*/' not in s and '第25組' not in s,x)
    done('Build inputs, local Markdown targets, HTML anchors, embedded figures and replay state')

def media(clip,full):
    for name,duration in [('Final',720),('Demo',90)]:
        path=dest/'Final.mp4' if name=='Final' else clip
        streams=json.loads(run(['ffprobe','-v','error','-show_streams','-of','json',str(path)]))['streams']
        check([s['codec_name'] for s in streams]==(['h264','aac','mov_text'] if name=='Final' else ['h264']),name)
        check((streams[0]['width'],streams[0]['height'])==(1440,810),name)
        for s in streams:
            check(abs(float(s['duration'])-duration)<.6,(name,s['duration']))
        run(['ffmpeg','-v','error','-xerror','-i',str(path),'-f','null','-'])
    talk=[x.split('|') for x in Path('talk.txt').read_text(encoding='utf8').splitlines()]
    embedded=run(['ffmpeg','-v','error','-i',str(dest/'Final.mp4'),'-map','0:s:0','-f','srt','-'])
    subtitles=embedded.decode('utf-8-sig').replace('\r','').strip()
    if full:
        check(subtitles==(review/'Final.srt').read_text(encoding='utf-8-sig').strip(),'embedded subtitle mismatch')
    srt=subtitles.split('\n\n')
    check(len(srt)==151,'expected 151 embedded cues')
    cursor=0;text=''
    for k,part in enumerate(srt,1):
        n,t,word=part.splitlines()
        a,b=[sum(int(a)*b for a,b in zip(re.split('[:,]',d),[3600000,60000,1000,1])) for d in t.split(' --> ')]
        check(int(n)==k and cursor<=a<b<=720000 and b-a>=400,(n,t))
        cursor=b;text+=word
    check(text==''.join(row[-1].replace('／','') for row in talk),'caption integrity')
    check(not re.search(r'(?<!\d)\d{10}(?!\d)',text),'student ID in captions')
    starts=[];elapsed=0
    for row in talk:
        starts.append(f'{elapsed//60:02d}:{elapsed%60:02d}')
        elapsed+=int(row[2])
    handover=Path('docs/video.md').read_text(encoding='utf8')
    chapters=re.findall(r'^(\d\d:\d\d) ',handover,re.M)
    check(chapters==[starts[n-1] for n in (1,2,3,5,6,8,9,12,13,16,18,20,22,23)],'video chapters')
    done(f'Full H.264 decode, 720s lecture with AAC and {len(srt)} subtitle cues, 90s demo')

def compare_frames():
    """Sample every encoded shot after a full build with Office and Chrome."""
    import io
    from PIL import Image,ImageChops,ImageStat
    from record import parts
    demo=[(f'frame{i}',sec) for i,(_,sec,_) in enumerate(parts)]
    talk=[row.split('|') for row in Path('talk.txt').read_text(encoding='utf8').splitlines()]
    lecture=[]
    for n,row in enumerate(talk,1):
        lecture.extend(demo if row[0]=='12' else [(f'slide{n}',int(row[2]))])
    for name,shots,duration in [('Final',lecture,720),('Demo',demo,90)]:
        errors=[];t=0
        for source,sec in shots:
            png=run(['ffmpeg','-loglevel','error','-ss',str(t+sec/2),'-i',str(artifact(name+'.mp4')),
                     '-frames:v','1','-f','image2pipe','-vcodec','png','-'])
            with Image.open(io.BytesIO(png)) as frame, Image.open(Path('.media')/(source+'.png')) as ref:
                error=max(ImageStat.Stat(ImageChops.difference(frame.convert('RGB'),ref.convert('RGB'))).mean)
            check(error<=4,(name,source,t,error))
            errors.append(error)
            t+=sec
        check(t==duration,(name,t))
        done(f'{name} {len(shots)} shots, worst mean channel error {max(errors):.2f}/255')

def browser_checks(full):
    from playwright.sync_api import sync_playwright
    from threading import Thread
    from app import UI,HTTPServer
    errors=[]
    with sync_playwright() as pw:
        browser=pw.chromium.launch(channel='chrome',headless=True)
        page=browser.new_page(viewport={'width':1440,'height':850})
        page.set_default_timeout(5000)
        page.on('pageerror',lambda e:errors.append(e))
        for name in (['Report','Proposal','Demo'] if full else ['Demo']):
            path=demo if name=='Demo' else review/(name+'.html')
            page.goto(path.resolve().as_uri())
            for width in [390,768,1024,1440]:
                page.set_viewport_size({'width':width,'height':850})
                check(page.evaluate('document.documentElement.scrollWidth<=innerWidth'),(name,width,'overflow'))
                if name=='Demo':
                    for i in range(6):
                        page.locator('nav button').nth(i).click()
                        check(page.evaluate('document.documentElement.scrollWidth<=innerWidth'),(name,width,i))
                        check(page.locator('#rows tr').count()==336,(width,i,'rows'))
                    page.locator('nav button').nth(1).click()
                    check('E117' in page.locator('#proof').inner_text(),width)
                    page.locator('#zoom').click()
                    check(page.locator('#cursor').get_attribute('max')=='335',width)
                    page.locator('#cursor').fill('50')
                    check('缺測' in page.locator('#tip').inner_text(),width)
                else:
                    check(page.evaluate('Array.from(document.images).every(i=>i.complete&&i.naturalWidth>0)'),name)
                    check(page.locator('nav a').count()==PAGES[name]-1,name)
                    page.locator('nav a').last.click()
                    check('#p' in page.url,name)
        with HTTPServer(('127.0.0.1',0),UI) as server:
            thread=Thread(target=server.serve_forever,daemon=True)
            thread.start()
            try:
                page.goto(f'http://127.0.0.1:{server.server_port}/')
                page.locator('nav button').nth(1).click()
                page.locator('#days').select_option('4')
                page.locator('#mode').select_option('template')
                page.locator('input[type=text]').fill('查偏高和氣溫')
                with page.expect_response('**/ask') as resp:
                    page.locator('#send').click()
                check(resp.value.json()['claim']['id']=='E117','live template response')
                page.wait_for_function("document.querySelectorAll('#rows tr').length===24")
                with page.expect_download() as dl:
                    page.locator('#download').click()
                exported=json.loads(Path(dl.value.path()).read_text(encoding='utf8'))
                check(len(exported['raw'])==24 and exported['report']['window']==[96,120], 'download window')
            finally:
                server.shutdown();thread.join()
        browser.close()
    check(not errors,errors)
    done('Chrome at 390/768/1024/1440 px, offline examples, website form, 24-hour JSON export')

def package():
    target=dest/'EnergyDetective-Final.zip'
    count=write_submission(target)
    done(f'{count} ZIP entries, five top-level documents and one project folder, all links and offline tests')
    print(target,sha(target.read_bytes()))

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--package',action='store_true')
    parser.add_argument('--frames',action='store_true',help='Compare against .media after building all outputs')
    args=parser.parse_args()
    movie=office(args.frames)
    links(args.frames)
    browser_checks(args.frames)
    with tempfile.TemporaryDirectory(prefix='movie-') as tmp:
        clip=Path(tmp)/'Demo.mp4'
        clip.write_bytes(movie)
        media(clip,args.frames)
    if args.frames:
        compare_frames()
    if args.package:
        package()
