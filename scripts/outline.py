"""A4 landscape map from the course outline to the two stages of the project."""
from figures import start,rect,txt,ink,mint,white,pale,green,soft,muted,coral
import figures
from assemble_proposal import REVIEW,ROOT

rows=[
('A','Attention','建築占全球新增用電近 45%','2','2','3'),
('B','But','總表無法辨別設備原因','2','2','3'),
('C','Cure','提出建築用電調查代理人','2','2','1、4'),
('D','Development','程式計算，模型選下一步','2','2','4、6'),
('E','Experiments','兩基準、三流程、十案例','2','2','13–19'),
('F','Findings','提案寫預期，期末報實證','2','2','19、22'),
('G','General','校園值班人員的交接問題','3','3','1–2'),
('H','However','作息、天氣、資料缺口','3','3–4','3、7'),
('I','In literature','從整棟量測到工具選擇','4','4','3–4'),
('J','Judgement','各類方法的優點與風險','3–4','3–4','3–4'),
('K','Keypoint','三個問題及檢驗條件','3','3','4、22'),
('L','List','閱讀索引與研究順序','1、3','1、3','4、23'),
('M','Methods','AI 與能源文獻各五項','14–15','17–18','3–4'),
('N','New proposed','限制模型的兩次選擇','4','4','4、11'),
('O','Organize','八欄比較表、4 × 5 SWOT','4、14–15','4、17–18','3–4'),
('PA','Aim','給定時段與查核方向','7','7','6'),
('PB','Based on','BDG2 與短期週期假設','7–8','7–8','5、8'),
('PC','Cure','分開計算與調查建議','4、7','4、7','4、11'),
('PD','Design','依事件觀察選擇工具','7','7','6、11'),
('PE','Elements','八個模組與交接','7','7','6'),
('PF','Formulation','殘差、門檻與累計偏差','8','8','8–10'),
('PG','Graph','編號架構圖與資料流','7','7','6'),
('PH','How','領域規則與停止條件','5–7','5–7','7、11'),
('PI','Implementation','分支圖、19 行演算法','9','9','7、10'),
('PJ','Example','提案假設與 E117 重算','10','10','9、12'),
('PK','Key points','從事件回查原始數列','10','10','20–21'),
('PL','Later evaluation','誤差、注入及任務三層','11','11','13–19'),
('PM','Math proof','中位數的絕對損失性質','8','8','8'),
('Q','Quality','MAE、命中、延遲與成本','11–12','11–15','13–19'),
('R','Related methods','兩種基準與三種調查流程','11–12','11、15','8、18'),
('S','Setup','8、2、2 週切分與十案','11、17','11、20','5、18'),
('T','Tuning','校準分位數與種子 42','11','11、13','9、16'),
('U','Useful results','命中、漏失與場址反例','12','12–14','13–17'),
('V','Verify','90 次複驗與證據檢查','12','15、24','19–21'),
('W','What proposed','回到當晚的交班問題','13','16','22'),
('X','eXcel','適用情境與限制','13','16','17、22'),
('Y','Yields','交付物與實驗結論','13','16、21','22–23'),
('Z','Zen','工單、盲審與未來驗證','13','16、24','22')]

def build_map():
    assert len(rows)==38
    start(2100,1485)
    rect(0,0,2100,190,ink)
    txt(58,53,'ENERGY DETECTIVE     /     第 3 組     •     物聯網數據分析與應用',27,mint)
    txt(56,127,'A–Z 研究架構與頁碼索引',53,white)
    txt(1030,64,'提案  Proposal.pdf     /     報告  Report.pdf     /     簡報  Final.pptx',26,white)
    txt(1030,126,'頁碼含封面。本表供核對用，正文依調查過程展開。',24,mint)
    for side in range(2):
        x=52+side*1014
        rect(x,222,980,55,green)
        for dx,t in zip([14,99,356,713,806,899],['代號','寫作目的','本組對應內容','提案','報告','簡報']):
            txt(x+dx,248,t,23,white)
        for k,row in enumerate(rows[side*19:(side+1)*19]):
            y=281+k*54
            rect(x,y,980,52,soft if k%2 else '#F8FAFB')
            rect(x,y,79,52,pale)
            for i,(dx,v) in enumerate(zip([14,99,356,706,799,890],row)):
                txt(x+dx,y+25,v,23 if i<3 else 17 if len(v)>6 else 20,green if i==0 else ink if i<3 else muted,i<2,maxw=[66,251,346,92,89,90][i])
    rect(52,1331,1994,61,ink)
    txt(75,1361,'深入研究     /     五個思維、三個爭點見兩份文件第 5–6 頁，十個追問見提案第 16 頁與白皮書第 19 頁。',27,white)
    txt(55,1434,'依 DIC3 的 A2Z outline example 與期末專題提案作業規範整理。簡報欄標記相關口頭說明，完整表格與推導以書面文件為準。',23,muted)
    REVIEW.mkdir(parents=True,exist_ok=True)
    figures.im.save(REVIEW/'A2Z.pdf','PDF',resolution=359.2)
    lines=['# A–Z 研究架構與頁碼索引','','頁碼含封面。提案、報告與簡報分別對應 Proposal.pdf、Report.pdf 和 Final.pptx。此表供核對架構，正文依問題、證據與結論展開。簡報欄指相關頁，完整表格與推導以書面為準。','',
           '| 代號 | 目的 | 查核內容 | 提案 | 報告 | 簡報 |','|---|---|---|---|---|---|']
    lines.extend('| '+' | '.join(row)+' |' for row in rows)
    lines.extend(['','五項思維與三項取捨見兩份文件第 5–6 頁。十題見提案第 16 頁、白皮書第 19 頁，提案階段口頭說明見校稿區提案簡報第 10–12 頁。DIC3 專題解析與資訊圖表見白皮書第 23–25 頁。'])
    (ROOT/'docs/A2Z.md').write_text('\n'.join(lines)+'\n',encoding='utf8')

if __name__=='__main__':
    build_map()
