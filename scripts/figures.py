"""Plot data, system diagrams and a landscape research summary at print resolution."""
from PIL import Image, ImageDraw, ImageFont
from functools import lru_cache
from assemble_proposal import ASSETS, REVIEW, extra, metrics, result

ink='#102D40'
muted='#476271'
green='#006E62'
mint='#76E8C9'
coral='#B5471D'
pale='#E3F3EF'
soft='#F0F4F6'
white='#FFFFFF'
scale=2
@lru_cache(None)
def font(size,bold):
    return ImageFont.truetype('C:/Windows/Fonts/msjh'+('bd' if bold else '')+'.ttc',round(size*scale))
def start(w,h,c=white):
    global im,g
    im=Image.new('RGB',(w*scale,h*scale),c)
    g=ImageDraw.Draw(im)
def point(x,y):
    return round(scale*x),round(scale*y)
def rect(x,y,w,h,c):
    g.rectangle([point(x,y),point(x+w,y+h)],fill=c)
def line(x,y,x2,y2,c=muted,w=2):
    g.line([point(x,y),point(x2,y2)],fill=c,width=round(w*scale))
def txt(x,y,s,size=24,c=ink,b=True,align='lm',maxw=None):
    f=font(size,b)
    if maxw and g.textlength(s,font=f)>maxw*scale:
        raise ValueError((s,g.textlength(s,font=f)/scale,maxw))
    g.text(point(x,y),s,fill=c,font=f,anchor=align)
def poly(coords,c):
    g.polygon([point(x,y) for x,y in coords],fill=c)
def dot(x,y,r,c):
    g.ellipse([point(x-r,y-r),point(x+r,y+r)],fill=c)
def arrow(x,y,u,v,c=green):
    line(x,y,u,v,c,3)
    if y==v:
        k=10 if x<u else -10
        poly([(u,y),(u-k,y-7),(u-k,y+7)],c)
    else:
        poly([(u,v),(u-7,v-10),(u+7,v-10)],c)
def save(name):
    im.save(ASSETS/(name+'.png'),dpi=(300,300))

def diagrams():
    ASSETS.mkdir(exist_ok=True)
    start(1200,420)
    nodes=[('設施管理者','指定場景與任務'),('查詢範圍','問題、日期、方向'),('受限代理人','依觀察選下一步'),('資料取得','電表、場址、氣溫'),
           ('分析引擎','品質、基準、事件'),('領域規則','限定可用查核項目'),('建議與複核','行動鍵、數值契約'),('互動報告','證據、限制、明細')]
    for i,(title,desc) in enumerate(nodes):
        x=6+307*(i if i<4 else 7-i)
        y=12 if i<4 else 258
        dark=i in (2,4,7)
        rect(x,y,265,148,ink if dark else pale)
        txt(x+18,y+32,'①②③④⑤⑥⑦⑧'[i],26,mint if dark else green)
        txt(x+18,y+74,title,30,white if dark else ink)
        txt(x+18,y+119,desc,23,mint if dark else green,False)
        if i in (0,1,2):arrow(x+270,y+74,x+302,y+74)
        if i in (4,5,6):arrow(x-5,y+74,x-35,y+74)
    arrow(1058,164,1058,252)
    line(970,252,970,209,coral,3);line(970,209,750,209,coral,3)
    poly([(750,165),(743,177),(757,177)],coral);line(750,176,750,209,coral,3)
    txt(715,208,'⑤ 回傳事件方向與可用欄位，③ 決定是否查氣溫',23,coral,True,'rm')
    save('architecture')
    start(1200,384)
    names=['輸入完整？','載入資料','電表達九成？','找到事件？','選查核方向','證據一致？']
    branches=['補問 / 拒絕','暫時失敗','停止分析','回報未越界','缺天氣則略過','拒絕送出']
    for i,n in enumerate(names):
        x=i*200+4
        rect(x,34,166,82,ink if i in (1,4) else green)
        txt(x+83,75,n,23,white,True,'mm',163)
        if i<5:arrow(x+168,75,x+197,75)
        arrow(x+83,120,x+83,199,coral)
        txt(x+98,158,'否' if i not in (1,4) else '例外',18,coral)
        rect(x,204,166,67,'#FFF0E5')
        txt(x+83,237,branches[i],22,coral,True,'mm')
    line(286,275,286,314,coral,3);line(286,314,195,314,coral,3)
    line(195,314,195,100,coral,3);arrow(195,100,204,100,coral)
    txt(304,315,'原參數重試一次',21,coral)
    line(1171,75,1192,75,green,3);line(1192,75,1192,329,green,3)
    arrow(1191,329,1164,329)
    rect(715,293,445,72,pale)
    txt(937,329,'通過　→　回傳事件、證據與限制',23,green,True,'mm')
    save('flowchart')
    start(1200,354)
    for x,s in [(16,'注入型態'),(300,'B0　全域中位數'),(760,'B1　分時中位數')]:
        txt(x,37,s,26,ink)
    for k,(s,l) in enumerate([('1 h　尖峰',1),('4 h　增加',4),('6 h　零值',6)]):
        y=116+k*88
        txt(16,y,s,27)
        for j,key in enumerate(('B0','B1')):
            x=(300,760)[j]
            n=sum(c[key]['delay'] is not None for c in metrics['injections'] if c['length']==l)
            for a in range(10):
                rect(x+a*31,y-17,25,34,(green if j else muted) if a<n else '#DDE7EA')
            txt(x+330,y,f'{n} / 10',25,green if j else muted)
    save('hits')
    start(1200,370)
    for x,s in [(14,'分位數'),(226,'命中件數  /  30'),(820,'中位數'),(1000,'種子 42')]:
        txt(x,24,s,23)
    for j,r in enumerate(extra['sensitivity'][6:]):
        y=j*49+80
        if j==3:rect(2,y-23,1194,46,pale)
        txt(16,y,f"{100*r['quantile']:g}%",24,ink)
        X=lambda v:222+18*v
        line(X(0),y,X(30),y,'#CEDCDE')
        line(X(r['minimum']),y,X(r['maximum']),y,green,6)
        dot(X(r['median_hits']),y,10,green)
        x=X(r['runs'][42]['hits'])
        poly([(x,y-11),(x+11,y),(x,y+11),(x-11,y)],coral)
        txt(830,y,str(int(r['median_hits'])),24,green)
        txt(1020,y,str(r['runs'][42]['hits']),24,coral)
    save('sensitivity')
    # The only modified point in this close-up is E117. Plot raw readings
    # in mint and only the extra 0.1750 kWh as an orange segment.
    baseline=metrics['B1']['baseline']
    z=metrics['synthetic']
    raw=result('sample')['y'][-336:]
    q=metrics['B1']['threshold']
    focus=117
    assert [i for i in range(109,126) if raw[i]!=z[i]]==[focus]
    assert abs(raw[117]-.3325)<1e-8 and abs(z[117]-.5075)<1e-8
    assert abs(raw[107]-.45)<1e-8 and abs(baseline[107]-.40375)<1e-8
    assert abs(baseline[117]-.1925)<1e-8 and abs(q-.2670625)<1e-8
    start(1200,315,ink)
    for i in range(17):
        x=64+i*67
        rect(x-16,256-raw[109+i]*401,32,raw[109+i]*401,mint if i==8 else '#4EB4A6')
        if i==8:
            rect(x-16,256-z[117]*401,32,(z[117]-raw[117])*401,'#FFA867')
        if i:line(x-67,256-baseline[108+i]*401,x,256-baseline[109+i]*401,white,3)
    for x,s in [(45,'03.15   /   13:00'),(569,'21:00'),(985,'03.16   /   05:00')]:
        txt(x,285,s,20,white)
    txt(45,33,'2016.03.15      /      Bear_education_Alfredo',21,mint)
    line(622,61,690,61,'#FFBB8E',2)
    txt(706,61,'E117    人工增加 0.1750 kWh',25,'#FFBB8E')
    txt(706,104,'原始電量 0.3325 kWh',22,white,False)
    save('event')
    start(1200,258,soft)
    txt(31,37,'與平常相差多少？',27)
    tx=lambda n:246+n*1950
    for y,name,delta in [(112,'原始電表',raw[117]-baseline[117]),(194,'人工測試副本',z[117]-baseline[117])]:
        txt(31,y,name,27,ink)
        rect(246,y-19,680,38,'#DCE6E8')
        rect(246,y-19,tx(delta)-246,38,green if delta<q else coral)
        txt(949,y,f'+{delta:.4f} kWh',27,green if delta<q else coral)
    line(tx(q),70,tx(q),237,ink,3)
    txt(tx(q),37,'警示門檻  0.2670625 kWh',24,ink,True,'mm')
    save('comparison')
    start(1200,324)
    rect(128,28,32,15,'#8BC7BD')
    txt(175,34,'過去八週同時段的中位數',23,green)
    dot(550,34,7,ink)
    txt(570,34,'3 月 15 日原始電量',23,ink)
    dot(896,34,8,coral)
    txt(915,34,'11 時與 21 時',23,coral)
    for v in (0,.2,.4):
        y=261-380*v
        line(94,y,1180,y,'#CAD8DC',1)
        txt(78,y,f'{v:g}',22,muted,False,'rm')
    for i in range(24):
        x=115+i*45
        v=baseline[96+i]
        rect(x-13,261-380*v,26,380*v,'#8BC7BD')
        dot(x,261-380*raw[96+i],8 if i in(11,21) else 6,coral if i in(11,21) else ink)
        if i%3==0 or i==11:
            txt(x,293,f'{i:02}',22,coral if i in(11,21) else muted,True,'mm')
    txt(1156,293,'時',21,muted)
    save('weekday')
    # A motif for the proposal uses only a schematic weekly waveform.
    start(1200,315,ink)
    for i in range(72):
        x=40+i*15.65
        v=39+max(0,12-abs(i%24-13)*2)*(11+(i//24)*2)
        rect(x,245-v,9,v,mint if i%24 in range(8,18) else '#53878E')
    for x,s in [(40,'DAY   01'),(415,'DAY   02'),(790,'DAY   03')]:txt(x,274,s,20,white)
    save('concept')
    # A4 handout. All plotted lengths use the same scales as the case study.
    start(1680,1188,white)
    rect(0,0,1680,190,ink)
    txt(56,47,'ENERGY DETECTIVE     /     建築用電異常調查 AI Agent     •     物聯網數據分析與應用    第 3 組',25,mint)
    txt(53,121,'晚上九點，這筆用電值得追查嗎？',53,white)
    txt(1618,68,'2016.03.15   /   21:00',30,mint,True,'rm')
    txt(1618,123,'BDG2    ·    Bear_education_Alfredo',25,white,False,'rm')
    def heading(x,y,n,title):
        rect(x,y-22,55,44,green)
        txt(x+27,y,n,24,white,True,'mm')
        txt(x+72,y,title,31,ink)
    heading(56,251,'01','較少的用電，較大的偏差')
    txt(56,311,'同一棟樓、同一個星期二，單位為 kWh。',24,muted,False)
    for i,row in enumerate([('時段','電量','平常用量','偏差'),('11 時','0.4500','0.40375','+0.04625'),('21 時','0.3325','0.19250','+0.14000')]):
        y=348+51*i
        rect(56,y,657,49,pale if i==2 else soft if i else ink)
        for j,(x,v) in enumerate(zip([73,218,380,550],row)):
            txt(x,y+24,v,23,white if not i else green if i==2 else ink)
    txt(56,539,'平常用量取過去八週同星期、同小時的中位數。',23,muted,False)
    line(762,225,762,550,'#CDDDDE',2)
    heading(812,251,'02','只有人工增加後，才跨過警示門檻')
    txt(812,311,'測試副本另加 0.1750 kWh。原始紀錄完整保留。',24,muted,False)
    ox=982
    for y,v,title in [(409,raw[117]-baseline[117],'原始電表'),(475,z[117]-baseline[117],'測試副本')]:
        txt(812,y,title,25)
        rect(ox,y-17,480,34,soft)
        rect(ox,y-17,v*1460,34,coral if v>q else green)
        txt(1490,y,f'+{v:.4f}',24,coral if v>q else green)
    line(ox+q*1460,380,ox+q*1460,507,ink,3)
    txt(ox+q*1460,363,'門檻 0.2670625 kWh',21,ink,True,'mm')
    txt(812,539,'E117 的偏差   0.3325 + 0.1750 - 0.1925 = 0.3150 kWh',24,coral)
    rect(0,582,1680,157,ink)
    txt(56,628,'03    從問題到查核建議',29,mint)
    txt(56,693,'① 管理者   →   ② 提問   →   ③ 代理人   →   ④ 讀取資料   →   ⑤ 算事件   →   ⑥ 篩選規則   →   ⑦ 複核建議   →   ⑧ 交付報告',26,white,True,'lm',1560)
    txt(1617,628,'⑤ 回傳事件方向，③ 再決定是否查氣溫。',23,white,False,'rm')
    heading(56,793,'04','三種證據，三個不同的問題')
    for i,(v,s) in enumerate([('10.94%','主案例的平均絕對誤差降幅，335 筆有效值。'),('9 / 30','分時基準命中的人工變化，換位置後中位數 4 件。'),('27 / 30','代理人任務通過次數。固定模板通過 30 次。')]):
        y=860+i*58
        txt(56,y,v,32,green)
        txt(231,y,s,22,ink,False,'lm',620)
    heading(902,793,'05','查到氣溫，仍選錯查核方向')
    txt(902,859,'使用者問「有沒有偏高事件？請查氣溫」',26,ink)
    txt(902,917,'代理人查到 12.8 °C，接著卻選擇核對電表。',25,coral)
    txt(902,975,'應先比對當晚預約或氣溫與空調紀錄。',25,ink,False)
    rect(56,1028,1568,78,pale)
    txt(79,1067,'06    交班結論     原始電表沒有越界。若現場出現類似警示，先查排程與氣溫，確認設備原因還需要分表和工單。',26,green,True,'lm',1525)
    txt(58,1146,'資料改作   Miller et al. (2020)   /   BDG2   ·   CC BY-SA 4.0       方法   Yao et al. (2023)   /   ReAct       實驗   技術白皮書第 10–15 頁，100 個種子，16 棟建築。',19,muted,False,'lm',1560)
    save('Infographic')
    REVIEW.mkdir(parents=True,exist_ok=True)
    im.save(REVIEW/'Infographic.pdf','PDF',resolution=287.4)

if __name__=='__main__':
    diagrams()
