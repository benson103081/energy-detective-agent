"""Build editable final slides, speaker notes, script and a caption file."""
import argparse
from finish_slides import make
from build_deliverables import create, paragraph, grid, GREEN, NAVY, GRAY, PALE, ORANGE, REVIEW, ROOT
import re,json

def stamp(t):
    return f'{t//60:02}:{t%60:02}'

def caption(t):
    ms=round(t*1000)
    return f'{ms//3600000:02}:{ms//60000%60:02}:{ms//1000%60:02},{ms%1000:03}'

def clips(lines):
    for key,tag,d,title,words in lines:
        lengths=[10,9,10,12,9,11,10,10,9] if key=='12' else [int(d)]
        if sum(lengths)!=int(d) or len(words.split('／'))!=len(lengths):
            raise ValueError(title)
        yield lengths

def captions(lines):
    out=[]
    t=0
    for line,durations in zip(lines,clips(lines)):
        for text,d in zip(line[-1].split('／'),durations):
            phrases=re.findall(r'[^，。！？、；]+[，。！？、；]?',text)
            blocks=[]
            for phrase in phrases:
                if blocks and len(blocks[-1])+len(phrase)<=26 and not blocks[-1].endswith(('。','？')):
                    blocks[-1]+=phrase
                else:
                    blocks.append(phrase)
            pos=0
            for block in blocks:
                a=t+pos/len(text)*(d-.45)
                pos+=len(block)
                b=t+pos/len(text)*(d-.45)
                out.extend([str(len(out)//4+1),caption(a)+' --> '+caption(b),block,''])
            t+=d
    (REVIEW/'Final.srt').write_text('\n'.join(out)+'\n',encoding='utf-8-sig')

def build(captions_only=False):
    REVIEW.mkdir(parents=True,exist_ok=True)
    lines=[l.split('|') for l in (ROOT/'scripts/talk.txt').read_text(encoding='utf8').splitlines()]
    if captions_only:
        captions(lines)
        return
    defs=json.loads((ROOT/'scripts/slides.json').read_text(encoding='utf8'))
    doc=create('SPEAKER NOTES')
    rows=[]
    t=0
    first=True
    assert len(lines)==23 and sum(map(lambda line:int(line[2]),lines))==720
    for n,((key,tag,sec,title,words),lengths) in enumerate(zip(lines,clips(lines)),1):
        d=int(sec)
        kind,data,note=defs[key]
        times=stamp(t)+' – '+stamp(t+d)
        cue=('請點擊嵌入影片，以下時間相對於展示片段。' if key=='12' else '')
        rows.append([tag,title,kind,data,note,times+'　'+str(d)+' 秒\n'+(cue+'\n' if cue else '')+words.replace('／','\n')])
        if n in (1,5,9,12,13,17,21):
            paragraph(doc,'第 3 組    /    口頭報告逐字稿      •      12 分鐘      /      '+times.split(' – ')[0],12,GREEN,True,0,9,new=not first)
            first=False
        paragraph(doc,f'{n:02}    {times}    /    {tag}',11,GREEN,True,9,3)
        paragraph(doc,title,15,NAVY,True,2,5)
        if key=='12':
            paragraph(doc,cue,11,ORANGE,True,6,7)
            grid(doc,[14,86],[['片段','講稿']]+[[stamp(sum(lengths[:i])),w] for i,w in enumerate(words.split('／'))],11)
            count=0
        else:
            paragraph(doc,words,13,post=9,line=22)
        t+=d
    paragraph(doc,'答問備忘　 /　 可直接展示的證據',18,GREEN,True,3,16,new=True)
    for q,a in [
        ('單棟視窗怎麼選？','先按教育或辦公建築的 ID 排序，再找第一段三個切分都達九成有效的 12 週。主分析的首個視窗就合格，選樣未參考測試誤差。'),
        ('分時中位數能保證比較準嗎？','只能使同組訓練絕對誤差總和最小。另測 16 棟，Fox、Gator、Robin 的分時誤差都變大。請看白皮書第 14 頁。'),
        ('為什麼 9/30 不能稱為準確率？','注入只提供三種擾動的時間，沒有完整現場故障標籤。第 99 百分位下換 100 個種子，中位數 4 件，原種子在上界。'),
        ('模型答錯在哪一步？','請開 demo/Demo.html 的注入偏高案例。E117 的氣溫查對了，最後選的卻是 meter。介面增加的天氣提醒不算入原模型成績。'),
        ('為何還需要受限代理人？','它提供能依觀察變更查詢步驟的比較組，可選擇略過天氣。現在不足以取代標準模板，且多用了詞元。'),
        ('為何說資料品質和耗電是兩件事？','3/13 02 時無值，無法當成零度電。另造的六個零值都是明確觀測，需查停用、供電及通訊。'),
        ('究竟省下多少電？','未執行介入或後測。設備原因需要分表、工單及排程，節電量還需要調整過的反事實基準。')]:
        paragraph(doc,q,13,GREEN,True,9,3)
        paragraph(doc,a,11.5,post=6)
    paragraph(doc,'展示備案　若簡報內的影片未播放，請開啟 Final.mp4，從 05:15 播放至 06:45。若不能啟動模型，可開啟 demo/Demo.html 追查案例。',11,NAVY,True,10,5,shade=PALE)
    doc.save(REVIEW/'Script.docx')
    captions(lines)
    make(rows,False)
    print('total seconds',t)

if __name__=='__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--captions-only', action='store_true', help='Refresh subtitles without rewriting slides')
    build(parser.parse_args().captions_only)
