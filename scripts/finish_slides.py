"""Editable PowerPoint layouts. All coordinates are in points on a 960 x 540 canvas."""
from pptx import Presentation
from pptx.util import Pt
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE as S
from pptx.enum.text import MSO_ANCHOR, MSO_AUTO_SIZE, PP_ALIGN
from pptx.oxml.xmlchemy import OxmlElement
from assemble_proposal import *

ink='102D40'; grey='45616D'; teal='006F64'; pale='E2F3EF'; mint='7DE9CE'
amber='B24519'; light='F0F4F5'; white='FFFFFF'; orange='FFB57F'
def rgb(c):return RGBColor.from_string(c)
def box(x,y,w,h,color):
    t=s.shapes.add_shape(S.RECTANGLE,Pt(x),Pt(y),Pt(w),Pt(h))
    t.fill.solid()
    t.fill.fore_color.rgb=rgb(color)
    t.line.fill.background()
    t.shadow.inherit=False
    return t

def tx(x,y,w,h,msg,size=18,c=None,bold=False,font='Microsoft JhengHei',url=None,center=False):
    t=s.shapes.add_textbox(Pt(x),Pt(y),Pt(w),Pt(h))
    f=t.text_frame
    f.word_wrap=True
    f.auto_size=MSO_AUTO_SIZE.NONE
    f.vertical_anchor=MSO_ANCHOR.MIDDLE
    f.margin_left=f.margin_right=f.margin_top=f.margin_bottom=0
    for k,ln in enumerate(str(msg).split('\n')):
        a=f.add_paragraph() if k else f.paragraphs[0]
        if center:a.alignment=PP_ALIGN.CENTER
        a.line_spacing=1.1
        a.space_after=a.space_before=Pt(0)
        r=a.add_run()
        r.text=ln
        r.font.name=font
        r.font.size=Pt(size)
        r.font.bold=bold
        r.font.color.rgb=rgb(c or fg)
        ea=OxmlElement('a:ea')
        ea.set('typeface','Microsoft JhengHei')
        r._r.get_or_add_rPr().append(ea)
    if url:t.click_action.hyperlink.address=url
    return t

def grid(rows,widths,y,dh,size=16):
    assert sum(widths)==870, widths
    for i,row in enumerate(rows):
        x=45
        yy=y+i*dh
        box(x,yy,870,dh-2,ink if not i else light if i%2 else pale)
        for j,(w,value) in enumerate(zip(widths,row)):
            tx(x+9,yy,w-16,dh-1,value,size if i else min(15,size),
               white if i==0 else teal if not j else ink,not i or not j)
            x+=w

def make(rows,proposal):
    global s,fg
    prs=Presentation()
    prs.slide_width=Pt(960)
    prs.slide_height=Pt(540)
    prs.core_properties.author='第 3 組'
    prs.core_properties.last_modified_by='第 3 組'
    prs.core_properties.title=TITLE+(' / Proposal' if proposal else ' / Final')
    prs.core_properties.comments=''
    for n,(tag,title,kind,data,note,speech) in enumerate(rows,1):
        s=prs.slides.add_slide(prs.slide_layouts[6])
        s.notes_slide.notes_text_frame.text=speech
        dark=kind in ('cover','formula','closing','movie')
        fg=white if dark else ink
        accent=mint if dark else teal
        s.background.fill.solid()
        s.background.fill.fore_color.rgb=rgb(ink if dark else white)
        tx(44,19,760,23,('PROJECT PROPOSAL' if proposal else 'ENERGY DETECTIVE')+'    /    '+tag,12,accent,True)
        tx(842,19,85,23,f'{n:02}  /  {len(rows):02}',12,accent,True)
        box(45,51,870,1,'3B5866' if dark else 'D1DEDE')
        box(45,51,870*n/len(rows),2.6,accent)
        if kind!='cover':
            tx(43,63,882,62,title,29 if len(title)<26 else 26,fg,True)
            box(45,464,870,1,'41616B' if dark else 'D1DEDE')
            tx(45,472,870,51,note,14 if len(note)>49 else 15,accent,True)
        if kind=='cover':
            tx(44,82,840,50,'Energy Detective',27,mint,True)
            tx(42,130,890,76,title,42,white,True)
            tx(45,216,880,40,'晚上九點，這棟樓的用電值得追查嗎？',21,white)
            if proposal:
                s.shapes.add_picture(str(ASSETS/'concept.png'),Pt(42),Pt(257),width=Pt(735))
            else:
                s.shapes.add_picture(str(ASSETS/'event.png'),Pt(42),Pt(257),width=Pt(735))
            tx(45,462,885,30,'第 3 組    /    '+'      '.join(TEAM),14,white,True)
            tx(45,495,860,23,'物聯網數據分析與應用     •     '+('專題提案　 /　 概念示意' if proposal else '期末成果　 /　 白線為分時基準，橘色是人工增加的電量'),12,mint)
        elif kind=='fig':
            from PIL import Image
            with Image.open(ASSETS/(data+'.png')) as im:
                h=870*im.height/im.width
            s.shapes.add_picture(str(ASSETS/(data+'.png')),Pt(45),Pt(292-h/2),width=Pt(870))
        elif kind=='pair':
            for k,(a,b) in enumerate(data):
                x=45+k*445
                box(x,152,422,273,pale if k else light)
                tx(x+22,164,365,50,f'0{k+1}',17,teal,True)
                tx(x+22,220,375,54,a,23,ink,True)
                tx(x+22,280,373,126,b,18)
        elif kind in ('rows','closing'):
            h=293/len(data)
            for j,(head,body) in enumerate(data):
                y=143+j*h
                box(45,y,4,h-8,accent if j%2==0 else '7298A0')
                tx(62,y,192,h-8,head,18,accent,True)
                tx(257,y,653,h-8,body,17 if len(data)>3 else 18)
        elif kind=='stat':
            a,b,c,d=data
            box(45,150,420,282,ink)
            tx(68,192,385,95,a,44 if len(a)>7 else 55,mint,True)
            tx(69,308,369,84,b,18,white,True)
            tx(503,167,417,88,c,22 if len(c)<18 else 19,teal,True)
            tx(504,250,394,148,d,19)
        elif kind=='formula':
            tx(45,145,864,60,'逐時偏差  =  讀值  -  同時段基準',28,white,True)
            tx(45,220,868,105,'| 偏差 |  >  '+('校準絕對偏差的第 99 百分位' if proposal else '0.2670625 kWh'),35,mint,True)
            tx(46,353,860,69,'連續同方向的警示合併成一件，缺測、回落與方向改變都會中斷。' if proposal else 'E117　人工注入　 /　 0.5075  -  0.1925  =  0.3150 kWh',20,white)
        elif kind=='code':
            a,b=data
            dh=min(43,310/(b-a))
            for j,row in enumerate(algorithm[a:b]):
                y=290-(b-a)*dh/2+j*dh
                box(45,y,870,dh-1,pale if row[:2] in ('06','09','11','17') else light)
                tx(60,y,48,dh,row[:2],16,teal,True,'Consolas')
                tx(116,y,795,dh,row[2:].strip(),16.5,ink,False,'Consolas')
        elif kind=='movie':
            s.shapes.add_movie(str(REVIEW/'Demo.mp4'),Pt(45),Pt(131),Pt(566),Pt(318.375),
               poster_frame_image=str(ROOT/'.media/frame0.png'),mime_type='video/mp4')
            tx(646,164,266,65,'六個案例重播',23,mint,True)
            tx(646,237,266,151,'01　原始資料與尖峰\n\n02　零值與缺測分流\n\n03　氣溫與判讀限制',17,white)
        elif kind=='articles':
            grid([['出處','問題','方法','觀察','限制']]+[[a[0]+'  '+a[1],a[2],a[3],a[6],a[7]] for a in articles[data:data+5]],[112,165,201,191,201],131,54,14)
        elif kind=='swot':
            grid(swot,[111,126,139,160,161,173],145,57,14.5)
        elif kind=='questions':
            for j,(q,_) in enumerate(questions):
                x=45+j//5*444
                y=143+j%5*60
                tx(x,y,39,55,f'{j+1:02}',16,teal,True)
                tx(x+40,y,382,55,q,15.5,ink,True)
        elif kind=='refs':
            for j,i in enumerate(data):
                k,desc,url=refs[i-1]
                dh=316/len(data)
                y=131+dh*j
                tx(45,y,63,dh,k,15,teal,True)
                if k=='[2]':
                    desc=desc.replace('Project 2, energy','Project 2,\nenergy')
                tx(112,y,801,dh,desc,12.5 if len(data)>5 else 14,ink,url=url)
        elif kind=='timeline':
            if not proposal:
                tx(45,129,865,37,'Bear_education_Alfredo    /    2,016 個小時，沿用場址當地時間',17,teal,True)
            for j,(head,when,body) in enumerate([('訓練 8 週','01.01 – 02.25','擬合基準'),('校準 2 週','02.26 – 03.10','決定門檻'),('測試 2 週','03.11 – 03.24','評估誤差')]):
                x=[45,625,770][j]
                tx(x,171,146,42,head,19,ink,True)
                if not proposal:tx(x,209,146,30,when,15,grey)
                tx(x,341,148,38,body,17,teal,True)
            for k in range(12):
                x=45+k*72.5
                box(x,247,67,80,teal if k<8 else amber if k<10 else ink)
                tx(x,247,67,80,k+1,19,white,True,center=True)
            if proposal:
                tx(45,394,875,45,'訓練與校準只使用前十週。最後兩週保留給相同資料上的兩種基準。',16,grey)
            else:
                for x,v in [(45,'有效讀值   1,342 / 1,344'),(625,'336 / 336'),(770,'335 / 336')]:
                    tx(x,387,247 if x==45 else 150,42,v,16,grey)
        elif kind=='injections':
            for j,(a,l,b) in enumerate([('短尖峰',1,'提高讀值'),('持續偏高',4,'提高讀值'),('連續零值',6,'設為零值')]):
                y=150+j*102
                tx(45,y,167,75,a,21,ink,True)
                tx(218,y,130,75,f'{l} 小時',18,grey)
                for k in range(8):
                    on=1<=k<=l
                    h=(6 if l==6 else 70) if on else 36
                    box(365+k*42,y+72-h,35,h,amber if on else '9FBDC1')
                tx(724,y,200,75,'10 件　'+b,17,teal,True)
        elif kind=='daily':
            raw=result('sample')['y'][-336:]
            b=metrics['B1']['baseline']
            tx(45,127,875,36,'2016.03.15    /    星期二的兩筆原始電表讀值，單位為 kWh',16,grey,True)
            for j,(hour,label) in enumerate([(11,'上午 11 時'),(21,'晚上 9 時')]):
                x=45+j*446
                n=96+hour
                val,base=raw[n],b[n]
                box(x,180,423,250,pale if j else light)
                tx(x+19,187,370,48,label,19,teal if j else grey,True)
                for k,(tag,v) in enumerate([('電量',val),('平常',base)]):
                    y=244+k*40
                    tx(x+20,y,60,34,tag,15,ink)
                    box(x+84,y+7,420*v,20,teal if not k else '74959F')
                    tx(x+282,y,128,34,f'{v:.5f}',16,ink,True)
                box(x+19,339,380,1,'BAD0D4')
                tx(x+20,354,102,50,'偏差',17,ink,True)
                tx(x+114,345,279,70,f'+{val-base:.5f}',32,amber if j else ink,True)
        elif kind=='medians':
            sample=result('sample')
            test=1680+117
            same=sorted(sample['y'][test-168*k] for k in range(3,11))
            assert len(same)==8 and (same[3]+same[4])/2==metrics['B1']['baseline'][117]
            tx(45,146,870,49,'全域基準    /    全部時段共用同一個中位數       0.1750 kWh',20,grey,True)
            tx(45,214,870,46,'分時基準    /    過去八個星期二的 21 時用電，由小到大排列',20,teal,True)
            for i,v in enumerate(same):
                x=45+i*109
                box(x,278,104,62,teal if i in (3,4) else light)
                tx(x,278,104,62,f'{v:.4f}',17,white if i in (3,4) else ink,True,center=True)
            tx(45,365,870,70,'(0.1800 + 0.2050) ÷ 2  =  0.1925 kWh',28,ink,True,center=True)
        elif kind in ('contrast','miss'):
            raw=result('sample')['y'][-336:]
            b=metrics['B1']['baseline']
            q=metrics['B1']['threshold']
            targets=([('3/15  晚上九點',117,True),('3/13  上午十點',58,True)] if kind=='miss'
                     else [('原始電表',117,False),('測試副本',117,True)])
            tx(46,132,460,42,'偏差  =  用電量  −  分時基準',18,teal,True)
            left=245
            factor=1460
            threshold=left+q*factor
            tx(threshold-175,132,350,42,'門檻  0.2670625 kWh',17,ink,True,center=True)
            for j,(name,idx,synth) in enumerate(targets):
                y=195+132*j
                v=metrics['synthetic'][idx] if synth else raw[idx]
                delta=v-b[idx]
                tone=amber if delta>q else teal
                tx(45,y,198,49,name,18,ink,True)
                box(left,y+6,510,39,light)
                box(left,y+6,delta*factor,39,tone)
                tx(768,y,160,48,f'+{delta:.4f}',21,tone,True)
                expression=(f"{raw[idx]:.4f} + {v-raw[idx]:.4f}" if synth else f"{v:.4f}")
                tx(left,y+52,381,41,expression+f" − {b[idx]:.4f}",17,grey)
                tx(765,y+49,152,44,'超過門檻' if delta>q else '未超過',16,tone,True)
            box(threshold,177,2,245,ink)
        elif kind=='choice':
            tx(45,135,860,50,'「有沒有偏高事件？請查氣溫」',24,teal,True)
            tx(45,200,864,53,'三件偏高事件中，E117 的偏差最大。模型先選擇使用氣溫工具。',18,ink)
            for j,(head,body) in enumerate([('查預約','當晚是否有借用教室或臨時活動？'),('查天氣','附近時段的氣溫和空調負載是否同步變化？'),('查電表','總表和分表的時間是否對齊？')]):
                x=45+294*j
                box(x,278,281,158,light if j!=1 else pale)
                tx(x+16,289,248,54,head,21,teal,True)
                tx(x+16,344,248,77,body,16,ink)
        elif kind=='bars':
            for j,key in enumerate(['B0','B1']):
                x=metrics[key]['mae']
                y=170+j*103
                tx(46,y,137,62,key+'　'+('分時' if j else '全域'),19,ink,True)
                box(190,y,x*11200,62,teal if j else '73939D')
                tx(204+x*11200,y,194,62,f'{x:.6f} kWh',17,ink,True)
            tx(190,369,718,54,'平均絕對誤差  =  335 筆有效讀值的絕對偏差總和 ÷ 335',17,grey,True)
        elif kind=='resid':
            for v in (metrics['B1']['threshold'],0,-metrics['B1']['threshold']):
                yy=285-v*409
                box(138,yy,764,1.8,amber if v else grey)
                tx(45,yy-16,87,32,f'{v:+.3f}' if v else '0',16,grey,True)
            for k,v in enumerate(result('sample')['y'][-336:]):
                if v==None: continue
                h=(v-metrics['B1']['baseline'][k])*409
                box(138+k*764/336,285-max(0,h),2.0,max(.2,abs(h)),teal)
            for j in range(7):
                tx(138+j*109,403,92,39,'3/'+str(11+2*j),14,grey)
            tx(139,130,620,34,'B1 逐時偏差　 /　 kWh',16,teal,True)
        elif kind=='sites':
            tx(45,146,275,85,'12 / 16',47,teal,True)
            tx(45,232,240,142,'12 棟改善\n3 棟退步\n1 棟持平',21,ink,True)
            for j,(site,v) in enumerate(sorted(extra['selected'].items(),key=lambda s:-(s[1]['improvement_pct'] or 0))):
                y=129+20*j
                tx(295,y,108,20,site,12,grey,True)
                p=v['improvement_pct']
                h=2.05*(p or 0)
                box(625+min(h,0),y+4,max(1,abs(h)),12,teal if h>=0 else amber)
                tx(808,y,110,20,f'{p:+.1f}%' if p!=None else '兩者為 0',12,ink,True)
            box(624,129,1,320,grey)
            tx(45,383,243,42,'MAE 相對改善率',15,grey)
        elif kind=='agent':
            grid([['流程','通過次數','規則評估','模型呼叫','總詞元']]+[[label,str(r['passed'])+' / 30',r['rule_checks'],r['model_calls'],f"{r['tokens']:,}"] for label,r in zip(['固定模板','固定流程＋模型','受限代理人'],original.values())],[230,160,160,160,160],155,63,18)
            tx(45,413,875,36,'Qwen2.5 3B    /    CPU，溫度 0，種子 42    ·    原始紀錄 results/cpu_runs.json',15,grey)
        elif kind=='repeat':
            box(45,153,359,271,ink)
            tx(68,177,319,80,'5 / 5',46,mint,True)
            tx(69,258,313,69,'刻意改錯的欄位均遭拒絕',18,white,True)
            tx(69,324,296,84,'事件編號、建築、開始時間、單位與偏差',16,white)
            tx(449,150,457,58,'重跑 90 次，失分仍在同一題',21,teal,True)
            for j,(label,(key,v)) in enumerate(zip(['固定模板','固定流程＋模型','受限代理人'],original.items())):
                y=257+j*55
                box(448,y,469,53,light if j%2==0 else pale)
                tx(460,y,216,53,label,16,ink,True)
                tx(688,y,92,53,str(v['passed'])+'/30',16,teal,True)
                tx(806,y,104,53,str(rep['summary'][key]['passed'])+'/30',16,teal,True)
            for x,t in [(460,'組別'),(687,'原始'),(805,'複驗')]:
                tx(x,214,95,41,t,15,grey,True)
        elif kind=='fail':
            tx(45,133,867,65,'「有沒有偏高事件？請查氣溫」',24,teal,True)
            for j,(a,b) in enumerate([('觀察','E117　3/15 晚上九點，偏差 +0.3150 kWh，氣溫 12.8 °C。'),('模型原答','核對分表與總表時間戳，排除抄表問題。'),('原判準','查預約排程，或比對氣溫與空調紀錄。兩組模型都選了電表。')]):
                yy=220+74*j
                box(45,yy,156,59,amber if j==1 else teal)
                tx(46,yy,154,59,a,17,white,True,center=True)
                tx(226,yy,683,59,b,17,ink)
        elif kind=='last':
            for j,(a,b,url) in enumerate([('01　看案例','demo/Demo.html　 /　 注入偏高　 /　 E117',None),('02　查數據','results 目錄下的 metrics.json、robustness.json、replication.json',None),('03　讀方法','白皮書第 10 頁重算 E117，第 22 頁提供完整來源。',None),('04　重現','github.com/benson103081/energy-detective-agent',REPO)]):
                y=142+j*73
                tx(46,y,175,60,a,18,teal,True)
                tx(211,y,705,60,b,16,ink,url=url)
        else:
            raise ValueError(kind)
    name='Proposal' if proposal else 'Final'
    folder=REVIEW if proposal else OUT
    folder.mkdir(parents=True,exist_ok=True)
    prs.save(folder/(name+'.pptx'))
    print(name,len(rows),'slides')

def proposal_deck():
    rows=json.loads((ROOT/'scripts/slides_base.json').read_text(encoding='utf8'))
    assert len(rows)==27 and all(len(r)==6 and len(r[5])>30 for r in rows)
    make(rows,True)

if __name__=='__main__':
    proposal_deck()
