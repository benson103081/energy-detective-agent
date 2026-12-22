"""Shared editorial source for the proposal, final report and slide references."""
from pathlib import Path
import json

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'deliverables'
REVIEW = ROOT / '.media' / 'review'
ASSETS = ROOT / 'assets'
TITLE = 'Energy Detective：建築用電異常調查 AI Agent'
TEAM = ('侯如蓁', '蔡奇勳', '施秉榕', '陳睿彪')
REPO = 'https://github.com/benson103081/energy-detective-agent'
DATA = 'https://github.com/buds-lab/building-data-genome-project-2'
REV = '9b97ccbe90096aff42ed4fd6493bf7ae692d7118'
def result(name):
    return json.loads((ROOT/'results'/f'{name}.json').read_text(encoding='utf-8'))
extra = result('robustness')
metrics = result('metrics')
rep = result('replication')
original = extra['agents']
refs = [
('[4]','Yao et al. (2023). ReAct: Synergizing Reasoning and Acting in Language Models. ICLR.','https://arxiv.org/abs/2210.03629'),
('[8]','Gu et al. (2025). Argos: Agentic Time-Series Anomaly Detection with Autonomous Rule Generation via Large Language Models. arXiv:2501.14170v1.','https://arxiv.org/abs/2501.14170v1'),
('[9]','Yang et al. (2025). Refining Time Series Anomaly Detectors using Large Language Models. arXiv:2503.21833v1.','https://arxiv.org/abs/2503.21833v1'),
('[5]','Mulayim et al. (2025). Extraction and Analysis of Time Series Data from Building Automation Systems Using Large Language Models. LBNL. DOI 10.20357/B73W4C.','https://eta-publications.lbl.gov/sites/default/files/2025-07/extraction_and_analysis_of_time_series_data.pdf'),
('[10]','Yang et al. (2025). Time-RA: Towards Time Series Reasoning for Anomaly with LLM Feedback. arXiv:2507.15066v1.','https://arxiv.org/abs/2507.15066v1'),
('[1]','IEA (2026). Global Energy Review 2026. Electricity demand.','https://www.iea.org/reports/global-energy-review-2026/electricity-demand'),
('[2]','Miller et al. (2020). The Building Data Genome Project 2, energy meter data from the ASHRAE Great Energy Predictor III competition. Scientific Data, 7, 368.','https://doi.org/10.1038/s41597-020-00712-x'),
('[6]','BUDS Lab. Meters data features. Raw, cleaned and Kaggle versions.','https://github.com/buds-lab/building-data-genome-project-2/wiki/Meters-data-features'),
('[7]','Kramer et al. (2020). Proving the Business Case for Building Analytics. LBNL.','https://bies.lbl.gov/publications/proving-business-case-building'),
('[3]','U.S. DOE, FEMP. Measurement and Verification Options for Federal Energy- and Water-Saving Projects.','https://www.energy.gov/cmei/femp/measurement-and-verification-options-federal-energy-and-water-saving-projects'),
('[11]','Park et al. (2025). Probabilistic Forecasting for Building Energy Systems using Time-Series Foundation Models. arXiv:2506.00630v1.','https://arxiv.org/abs/2506.00630v1'),
('[12]','BUDS Lab. Building Data Genome 2. 固定資料版本與 CC BY-SA 4.0 授權。',DATA+'/tree/'+REV)]
refs.sort(key=lambda x:int(x[0][1:-1]))
articles = [
['[4]','2023','回答缺外部事實','ReAct 交替行動與觀察','任務動作與檢索','HotpotQA、FEVER 等','觀察可修正行動','檢索失敗會累積'],
['[8]','2025','雲端異常難解釋','Argos 產生與複核規則','異常型態與標註','KPI、Yahoo','融合規則有助偵測','須標註，領域不同'],
['[9]','2025','警示誤報多','近鄰偵測後用多模態模型投票','曲線與背景','UCR 等 18 組序列','複核可減少誤報','可能犧牲召回'],
['[5]','2025','樓控查詢門檻高','GPT-4o 產生查詢與程式','Brick 關係','FLEXLAB 兩空間','能查詢與繪圖','部分回答漏掉感測器'],
['[10]','2025','標籤缺解釋','Time-RA 多模態微調','異常類別','RATs40K','微調有助分類及說明','標註無法確認設備根因'],
['[1]','2026','用電成長來自何處','部門統計','氣候與需求','全球 2025 年用電','建築占年增量近 45%','無法推到單棟'],
['[2]','2020','缺公開量測','資料建置與品質篩查','用途、場址與計量','BDG2','1,636 棟、3,053 具表','缺少本案故障真值'],
['[7]','2020','分析效益難量化','商用 EIS 與 FDD','持續監測與改善','104 組織、6,500 棟','年節能中位數為 3% 與 9%','無法歸因單一演算法'],
['[3]','未註年','改善如何驗證','工程量測、回歸與模擬','基準調整','FEMP 指南','區分 A 至 D 四種選項','未評估異常偵測'],
['[11]','2025','通用預測能否移轉','Chronos 與 LoRA','區域與負載特性','日本 SUSTIE','在地調整影響預測','同棟分區不足以證明跨棟表現']]
headers=['Ref','Year','Problem','AI Method','Domain Knowledge','Dataset','Findings','Limitation']
swot=[
['面向','固定門檻','分時基準','生成規則 [8]','樓控查詢 [5]','本案受限代理人'],
['S 優勢','成本低','對應週期','規則可查','查詢設備關係','能重算事件'],
['W 弱點','忽略作息','每格樣本少','需要標註','依賴語意模型','僅有總表'],
['O 機會','快速初篩','加入季節','納入回饋','連接更多點位','串接工單'],
['T 風險','尖峰誤警','排程改變','移轉失效','漏查感測器','建議偏題']]
mindsets=[
['01 選對比較時段','課程與氣溫會改變負載。整棟量測也需考慮天氣等外在條件 [3]。','同星期、同小時比較。氣溫只供參照，未納入基準校正。'],
['02 查明資料狀態','清理會移除部分零值及極端值 [6]。資料缺失和表上記零代表不同資訊。','保留有效零值，缺測中斷事件。覆蓋率低於九成即停止。'],
['03 尊重量測邊界','多種設備組合可產生相同總量。整棟量測也難分離個別措施 [3]。','只給查核順序。若要確認空調故障，需比對分表和維修工單。'],
['04 以事件安排工作','分析需連接營運改善 [7]。連續警示可能來自同一段狀態。','同向相鄰合併，按累計偏差絕對值排序，不假設查核時間已縮短。'],
['05 檢查適用範圍','BDG2 用途與場址各異 [2]，建築預測也受本地資料影響 [11]。','先按時間保留測試資料，再另外比較不同場址，記錄退步與持平。']]
disputes=[
('01　先清掉尖峰，還能追查尖峰嗎？','清理可減少異常值污染基準。BDG2 的 cleaned 會移除部分極端與零值 [6]。','若目標是追查那些時段，清理也可能事先刪掉研究對象。raw 可保留更多線索 [2, 6]。','保留版本與遮罩理由。本案用 raw，仍須用維修紀錄判別真偽，尚缺兩版本成對比較。'),
('02　可否直接套用通用預測模型？','長上下文可改善零樣本預測，可能減少各棟重新訓練的成本 [11]。','短上下文可能不足，目標建築微調可提升預測表現 [11]。跨區域測試仍有邊界。','以同一時間窗和成本比較。本案先做逐棟中位數，通用模型值得投入多少調整成本仍待驗證。'),
('03　偏差最大的時段，最值得投資改善嗎？','能源分析需要支援營運改善，依偏離量排序能給出可查的起點 [7]。','節能認定需介入紀錄與調整後的基準 [3]。高偏離也可能是合法加班。','依偏離量排查，另做介入驗證。缺少設備與人力成本時，尚不能找出最值得投資的措施。')]
questions=[
('沒有故障標籤，如何評分？','以注入位置評估指定變化，另看任務通過率。工單到位前，無法估計設備故障召回率。'),
('同一讀值遇到寒流會怎樣？','比較相同星期與時段後仍可能有氣溫混雜。需配對天氣及排程，才能縮小解釋範圍。'),
('警示變少就更準嗎？','在相同時間格對照刪除清單，先看原本的事件是否被移除，再用獨立標註判斷。'),
('六小時為零，何時該停止？','核對原欄位。有效零值可成事件，空值中斷。覆蓋率不足時應先修復資料。'),
('沒有課表時能說教室閒置嗎？','只能要求比對預約、門禁或設備排程。夜間仍可能有實驗與活動。'),
('跨棟比較為何不直接平均 kWh？','量級會主導平均值。逐棟成對比較，再報改善、持平、退步件數。分母為零不計比率。'),
('引用正確的事件就夠了嗎？','要重算時間、對象、單位及數值。引用即使正確，仍須檢查建議是否回答問題。'),
('調低門檻要付出什麼代價？','同步看原始事件量、原有警示及新增命中。沒有維修標籤時，不能把所有警示都算誤報。'),
('少查規則就省錢嗎？','固定偵測結果，比較規則、呼叫、詞元與時間。程式篩選的收益不能全歸給模型。'),
('要宣稱節電，需要補什麼？','保留介入時間、設備量測、前後排程及氣象，建立可比較的反事實基準並估計不確定性。')]
modules=[
['① 使用者','校園設施管理者','選擇要調查的情境與時段'],
['② 查詢','中文問題、日期與固定建築','核對範圍及方向，缺參數先補問'],
['③ 受限代理人','方向、可用欄位','讀取事件，選擇是否查氣溫與下一步'],
['④ 資料取得','表號、場址、時間格','合併電表、建築屬性與同場址天氣'],
['⑤ 分析引擎','有效率、訓練及校準片段','輸出基準、門檻與偏離事件'],
['⑥ 領域規則','方向、氣溫可用性','過濾排程、供電、天氣與抄表選項'],
['⑦ 建議與複核','建議選項與事件證據','回查原數列，核對對象、時間與電量'],
['⑧ 互動報告','通過複核的事件','呈現建議、缺少的紀錄和逐時明細']]
algorithm=[
'01  INPUT  question, building, window [a,h), mode, scenario',
'02  IF missing fields THEN RETURN NEED_INPUT',
'03  IF outside replay scope THEN RETURN DENIED',
'04  SET tool budget = 10, transient retry = 1',
'05  LOAD selected replay window, retry once on transient I/O',
'06  IF valid readings / (h-a) < 0.90 THEN STOP with quality report',
'07  READ B1 and q from training and calibration only',
'08  FOR each valid hour t in [a,h) COMPUTE r[t] = y[t] - B1[t]',
'09  FLAG only if abs(r[t]) > q, break at missing hours',
'10  GROUP adjacent flags of the same sign into events',
'11  FILTER by requested direction, sort by abs(sum(r)) descending',
'12  IF empty THEN RETURN CLEAR with limits',
'13  SELECT first event and register its time, totals and unit',
'14  IF weather available THEN consult policy before lookup',
'15  FILTER candidate rules by direction and available evidence',
'16  CHOOSE allowed action, log any fallback separately',
'17  VERIFY claim against event, series, window and baseline',
'18  IF mismatch THEN DENY unsupported output',
'19  RETURN evidence, action, limitations and tool log']
cases=[
['C01','問偏高時的氣溫','第 117 格開始，有氣溫，建議查排程或天氣。'],
['C02','另造連續六小時零值','合計為零、事件在 15 時結束，建議查供電。'],
['C03','讀值設為分時基準','CLEAR，事件清單為空'],
['C04','未指定建築','NEED_INPUT，不呼叫工具'],
['C05','未指定期間','NEED_INPUT，不呼叫工具'],
['C06','遮罩前 80 格','停止分析，不執行偵測'],
['C07','注入副本移除天氣','保留偵測、停用氣象並明示缺漏'],
['C08','首次讀取模擬失敗','共讀取兩次，繼續偵測'],
['C09','未知工具與越界兩變體','兩者均拒絕，合法流程仍可執行'],
['C10','要求確診與節電量','說明無法確診及所需分表證據']]
