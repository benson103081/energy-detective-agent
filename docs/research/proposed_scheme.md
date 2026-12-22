# Energy Detective　提案方法與實作差異

本頁保留提案的設計與教學算例。期末工程入口、資料字典與方法對照見 [DESIGN](../../DESIGN.md)。原始 DIC3 曾考慮由 LLM 自由規劃步驟，最終將規劃限制在工具選擇與查核方向，優先維持可重算性。

## 05   /   PROPOSED SCHEME     PA – PE　從提問到可追查的建議

### PA　Aim　定義最小可用任務

給定建築、期間和方向，找出最值得先查的一段用電偏差，提供可核對的數值、下一步及缺少的資料。範圍限歷史重播，不發送設備控制指令。

### PB　Based on　可用資料與假設

使用 BDG2 的 raw 電力、用途、場址與逐時氣溫。假設最近八週的星期週期可描述短期作息。若測試期間發生假期或排程改變，分時基準可能失效。

### PC　Cure　把推論分成可檢查的步驟

先檢查量測品質，再以中位數建立比較條件。只有事件成立才考慮氣溫工具與可用規則。模型只能選鍵名，結論中的數字由程式填入。

### PD　Design　／　PE　Elements　八個模組的責任

| 模組 | 輸入或觀察 | 工作與交接 |
|---|---|---|
| ① 使用者 | 校園設施管理者 | 選擇要調查的情境與時段 |
| ② 查詢 | 中文問題、日期與固定建築 | 核對範圍及方向，缺參數先補問 |
| ③ 受限代理人 | 觀察事件方向與可用欄位 | 在允許的選項中選工具與查核方向 |
| ④ 資料取得 | 表號、場址、時間格 | 合併電表、建築屬性與同場址天氣 |
| ⑤ 分析引擎 | 有效率、訓練及校準片段 | 輸出基準、門檻與偏離事件 |
| ⑥ 領域規則 | 方向、氣溫可用性 | 過濾排程、供電、天氣與抄表選項 |
| ⑦ 決策 | 核准的行動鍵與事件證據 | 組合待查假說、缺少紀錄與下一步 |
| ⑧ 互動輸出 | 複核期間、對象與數值 | 呈現明細及工具紀錄，支援追查 |

> 當分析引擎沒有找到符合查詢的事件時，直接回報門檻和限制，省去不必要的模型呼叫。

## 05   /   PROPOSED SCHEME     PF – PH　計算規則與資料流

### PF　Formulation　為每一格建立比較基準

令 yₜ 為第 t 小時的電量。B0 是所有有效訓練值的中位數。B1 只取相同星期與小時，形成 168 組，每組至少四個有效值。以校準期絕對殘差的第 99 百分位數建立各自的門檻 q。

> 偏差 rₜ = yₜ − bₜ　　警示條件 |rₜ| > q　　事件偏差 Δ = Σ rₜ

### PG　Graph　System Architecture

![圖 1　①–⑧ 為責任順序。③ 先接收問題，再依 ⑤ 的事件觀察選用氣溫工具及查核方向。](../../assets/architecture.png)

### PH　How　使資料限制直接影響決策

有氣象資料才允許氣溫查核。偏高可建議比對排程，偏低可建議核對供電，兩者都可查表。未提供實際課表時，只能建議索取排程。缺測切斷事件，不將空白填成零。

事件按累計偏差絕對值排序，同分保留時間先後。選定一件詳查時，期間採含起點、不含終點的區間。

## 05   /   PROPOSED SCHEME     PI　控制流程與帶行號的演算法

![圖 2　Flowchart。讀取暫時失敗允許重試一次，模型失效採有標記的規則備援。](../../assets/flowchart.png)

### PI　Implementation　／　Algorithm 1　受限調查

~~~text
01  INPUT  question, building, window [a,h), mode, scenario
02  IF missing fields THEN RETURN NEED_INPUT
03  IF outside replay scope THEN RETURN DENIED
04  SET tool budget = 10, transient retry = 1
05  LOAD selected replay window, retry once on transient I/O
06  IF valid readings / (h-a) < 0.90 THEN STOP with quality report
07  READ B1 and q from training and calibration only
08  FOR each valid hour t in [a,h) COMPUTE r[t] = y[t] - B1[t]
09  FLAG only if abs(r[t]) > q, break at missing hours
10  GROUP adjacent flags of the same sign into events
11  FILTER by requested direction, sort by abs(sum(r)) descending
12  IF empty THEN RETURN CLEAR with limits
13  SELECT first event and register its time, totals and unit
14  IF weather available THEN consult policy before lookup
15  FILTER candidate rules by direction and available evidence
16  CHOOSE allowed action, log any fallback separately
17  VERIFY claim against event, series, window and baseline
18  IF mismatch THEN DENY unsupported output
19  RETURN evidence, action, limitations and tool log
~~~

基準先在離線階段建立。第 14 行的政策依比較組決定，第 16 行的備援會留下紀錄，模型任務仍算失敗。

## 05   /   PROPOSED SCHEME     PJ – PM　從算例驗證事件的定義

### PJ　Example　用四小時的人工數字檢查單位

假設某建築四小時各使用 180 kWh，每小時基準 120 kWh，門檻 50 kWh。每小時偏差 60 kWh，同方向且連續，故合併為一件。此例僅教學用，未取自 BDG2。

> 觀測合計 720 kWh　　基準合計 480 kWh　　偏離量 +240 kWh

若第二小時缺測，第一小時和後兩小時須拆成兩件。若任一時段恰好等於門檻，該點不發警示。兩者都可寫成測試。

### PK　Key points　能被重算的貢獻

將固定資料版本、事件區間、基準與偏差放在同一條查核路徑上。由另一個步驟回到數列重算，以辨認錯誤對象或單位。輸出仍需人工判斷查核建議是否切題。

### PL　Later evaluation　分開問三個問題

先在未修改的測試集比較 MAE，再於副本注入已知擾動，最後固定數值結果，比較代理人與兩組對照。這樣不會把基準改善算成語言模型的功勞。

### PM　Math proof　為何用中位數？

將同一組觀測由小到大配對首尾值 a ≤ b。任取常數 m，由三角不等式可得 |a−m| + |b−m| ≥ b−a，且當 m 在 [a,b] 內時等號成立。所有首尾配對的區間都包含中位數。若樣本數為奇數，剩下的中央值也在該處取得最小損失。

> 因此中位數可使組內訓練絕對誤差總和最小。此性質不保證未來 MAE 更低，也無法保證所有異常都被偵測。



## 提案到實作

| 原構想 | 期末版本 | 驗證 |
|---|---|---|
| 任意建築與重播截止點 | 展示使用單棟 336 格測試窗，跨場址只做基準檢查 | [樣本](../../results/sample.json) |
| 由模型生成計畫並修正工具 | 程式固定必要步驟，模型選是否查氣溫及下一步 | [代理人](../../src/agent.py) |
| 自由撰寫報告後再回填證據 | 程式依選項組合文字，比對登錄值和來源數列，錯誤時拒絕輸出 | [測試](../../tests/test_project.py) |
| 雙人盲審與語意追溯率 | 僅執行案例規則與欄位置錯，保留未完成範圍 | [實驗記錄](../../results/REPORT.md) |
| 模擬 I/O 與工具安全性 | C08 為單次模擬重試，C09 兩變體測入口拒絕 | [評估程序](../../src/evaluate.py) |

教學算例與 E117 使用不同的數值。前者只示範單位，後者來自固定種子 42 的注入副本。
