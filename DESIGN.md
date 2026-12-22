# Energy Detective：建築用電異常調查 AI Agent

第 3 組　｜　實作設計與交接　｜　2026-12-22

## Problem 與 Requirements

校園設施管理者看見電表異動時，先找可比較的歷史，再決定要調閱哪項紀錄。原型讀取公開歷史數據，不操作實體設備。查詢限 Bear_education_Alfredo 的保留期。研究擴充的其他建築僅用於基準比較。

| 需求 | 實作行為 | 可查證據 |
|---|---|---|
| 可重算 | 所有數值來自固定 CSV、時間格及 Python 工具 | [資料版本](src/download.py)、[樣本](results/sample.json)、[結果](results/metrics.json) |
| 能停止 | 缺欄位補問，區間越界拒絕，電表不足停止，缺天氣降級 | C04–C07、C09 與 [測試](tests/test_project.py) |
| 有選擇 | 先看偏差，再選是否調氣象，最後限選具前提的建議 | [代理人](src/agent.py)、[複驗](results/replication.json) |
| 有邊界 | 不由總表確診，不把偏差當節電量 | C10、[報告](deliverables/Report.pdf) 第 15–16、20 頁 |

## 用一筆查詢驗證整條路徑

查詢「有沒有偏高事件？請查氣溫」，選用注入副本。依照白皮書第 10、15 頁可從使用者操作一路查到 C01 為何失分。查整個保留期的原始紀錄在 [cpu_runs.json](results/cpu_runs.json)，第 61 筆是受限代理人的第一次 C01。下表索引從零起算。

| 階段 | 本次觀察 | 對應程式 |
|---|---|---|
| 對齊資料 | 3 月 15 日 21 時對應樣本第 1797 格、保留期第 117 格。原始電量為 0.3325 kWh | `analysis_energy.select`、`agent.series` |
| 比較與觸發 | 同時段基準 0.1925。原偏差 +0.1400，副本增加 0.1750 後為 +0.3150，超過 0.2670625 | `fit`、`detect` |
| 選取事件 | 完整副本有三件偏高。依累計偏差絕對值排序，E117 居首 | `investigate` 篩選方向並排序 |
| 使用氣象 | 事件內均溫 12.8 °C。模型選 meter，原評分接受 schedule 或 weather | `ask`、`RULES`、`evaluate.passed` |
| 呈現與驗證 | 結構化數字可重算，但任務判定失敗。介面增加的提醒獨立呈現 | `verify_source`、`review_action`、`assets/dashboard.html` |

原始時段重播有 335 筆有效值，未出現超門檻事件。若要重現 3 月 15 日的單日查詢，使用區間 `[96,120)`。單日輸出仍用完整保留期的索引，保留事件編號 E117。

## Architecture 與 Components

![八個模組及觀察回路](assets/architecture.png)

| 模組 | 實作位置 | 契約 |
|---|---|---|
| ① 使用者 | [離線展示](demo/Demo.html) | 六個固定重播，另可透過本機服務自訂問題 |
| ② 查詢 | `app.UI.do_POST`、`agent.investigate` | 僅接收支援的模式與情境，時間採 [a,h)，方向依中文關鍵字判斷 |
| ③ 受限代理人 | `agent.ask` 與 `investigate` 的 choose | 模型只能回傳候選鍵，無權改寫時間、門檻或執行 Python |
| ④ 取得資料 | `download.validate`、`analysis_energy.select`、`agent.series` | 固定版本，對齊建築、場址、時間，按情境建立獨立副本 |
| ⑤ 分析引擎 | `fit`、`detect`、`injections` | 先用訓練期與校準期估計，再於指定範圍偵測 |
| ⑥ 領域規則 | `agent.RULES`、allowed | 按方向與可用氣溫篩選。排程是要求核對的紀錄，系統未獲得實際課表 |
| ⑦ 建議與驗證 | `verify`、`verify_source`、`review_action` | 比對登錄副本，再由原情境重算。另給意圖提示，保留原始模型選擇 |
| ⑧ 互動 | `app.build`、`assets/dashboard.html` | 顯示覆蓋率、事件、查核限制、工具順序及逐點數據，支援 JSON 匯出 |

### Data Flow

`src/download.py → data/raw → src/analysis_energy.py → results/sample.json + metrics.json → src/agent.py → src/app.py → demo/Demo.html`

`src/evaluate.py` 以相同數列跑三種策略。`src/robustness.py` 另外從已驗證的 CSV 選取跨場址樣本，並針對主案例進行門檻與位置敏感度檢查。展示按鈕讀取原始 CPU 執行紀錄，連線表單才能送出新的調查。

![流程與例外](assets/flowchart.png)

## Data　資料字典與選樣

[BDG2 版本](https://github.com/buds-lab/building-data-genome-project-2/tree/9b97ccbe90096aff42ed4fd6493bf7ae692d7118) · [作者單位說明](https://github.com/buds-lab/building-data-genome-project-2/wiki/Meters-data-features) · [資料授權](results/LICENSE)

| 上游路徑 | 欄位 | 規則 |
|---|---|---|
| data/metadata/metadata.csv | building_id、site_id、primaryspaceusage、timezone | 限 Education 或 Office 且有場址及電表欄位。主案例為 Bear，US/Pacific |
| data/meters/raw/electricity.csv | timestamp、建築 ID 寬表欄 | 當地逐時電量 kWh，未做倍率換算。零值有效，非有限值、負值、空值及衝突重複遮罩 |
| data/weather/weather.csv | timestamp、site_id、airTemperature | 同場址和同時間精確對齊，攝氏可負，無值不插補 |
| results/sample.json | building、site、time、y、temp、source、sha256、rejected | 順序為 2,016 個當地時間格，與三個原始檔雜湊及排除原因 |
| results/metrics.json | B0/B1.baseline、threshold、events、synthetic、injections | 每個基準有 336 點，events 為原始警示。合成注入另存，delay 缺失以 null 表示 |
| results/replication.json | metadata、checks、summary、runs | 程式與輸入雜湊、執行區間、模型 digest、五項負向檢查、九十次逐案紀錄 |

先按建築 ID，再按開始時間排序，取首個符合各段至少 90% 有效、每個訓練群組至少四點的 12 週。首棟首窗即合格。只以完整性選樣，不看 MAE、警示或注入率。當地時鐘不轉 UTC，衝突時間不取平均，缺測中斷事件。3/13 02 時的缺口保留，不推斷其物理原因。固定來源的單位與時區由資料字典確認，沒有支援任意上傳檔。

| 分割 | 樣本索引 | 當地日期（含首尾日） | 有效 |
|---|---|---|---|
| 訓練 | [0,1344) | 2016/01/01–02/25 | 1,342 |
| 校準 | [1344,1680) | 02/26–03/10 | 336 |
| 測試 | [1680,2016) | 03/11–03/24 | 335 |

## Algorithm　端到端演算法

令 t 從樣本首個週五 00 時起算。同星期同小時等價於 t mod 168。三段都含完整週數，切分時基準相位不移動。B0 取所有有效訓練值的中位數，B1 在 168 個群組各取中位數。校準期對絕對殘差排序，以 `p=(n−1)×0.99` 線性內插兩個相鄰順序統計量。兩組門檻獨立決定。

```text
01  驗證三份 CSV 與授權的 SHA-256，選首個合格建築與視窗
02  切分 8 / 2 / 2 週，只用訓練擬合、校準訂門檻
03  接收 question、building、window、mode 與 scenario
04  若缺欄位，回 NEED_INPUT。超出範圍則 DENIED
05  限定工具白名單、查詢範圍和十次上限
06  讀取情境副本，模擬暫時 I/O 失敗僅重試一次
07  電表有效率不足 90% 則回 INSUFFICIENT_DATA
08  在 [a,h) 計算每小時殘差，僅 |r| > q 觸發
09  相鄰同向合併，缺值、回落或方向改變中斷
10  按問題方向篩選，依 |Σr| 由大到小排序
11  沒有符合事件則回 CLEAR 並交代限制
12  取首件，登錄建築、情境、期間、電量、基準與差額
13  氣溫可用才由策略決定是否查詢事件均溫
14  篩選允許的規則，選出建議並分開記錄備援
15  核對欄位，以相同情境重算事件。失敗則 DENIED
16  回傳建議、證據、查核限制與工具紀錄
```

白皮書第 9 頁的 19 行演算法聚焦線上查詢。這裡另列離線選樣和擬合。測試索引 117 對應樣本 1797，即 2016-03-15 21:00。以 `(scenario, building, start, end, id)` 辨認證據，單一 E117 不足以區分不同副本。事件讀值與基準逐小時加總，偏差依出現次序累加，核對時沿用相同順序，顯示時才四捨五入。

## AI Model 與 Domain Knowledge

Ollama 的 `qwen2.5:3b`，本機 CPU，temperature 0、seed 42、num_ctx 2048、num_predict 30。以 JSON 選項約束回傳鍵名。超時 45 秒、服務無效或鍵名不合時，採第一個合法項目，保留 fallback，評分仍記失敗。工具記錄是程式內步驟，沒有讓模型自由產生或執行外部指令。

| 模式 | 天氣 | 候選規則 | 下一步 |
|---|---|---|---|
| template | 資料足夠時固定查 | 四條都檢查 | 取第一個合法鍵 |
| fixed | 同模板 | 四條都檢查 | 模型選鍵 |
| agent | 模型選 weather_context 或 skip | 程式依方向先篩成三條或兩條 | 模型選鍵 |

有效氣溫須涵蓋查詢區間至少 90%，且事件內至少一個有效值才提供均溫。偏高可查 schedule，取得氣溫後可查 weather。偏低可查 supply，兩者均可選 meter。沒有課表、工單與設備狀態時，建議只要求查核。新介面針對明確關鍵字追加補充提示，未納入模型原始得分。它無法完整理解否定、多重意圖或跨句語境。

## Implementation Mapping 與 How to Run

| 工作 | 入口 |
|---|---|
| 下載與驗證三份資料 | [資料說明](data/README.md) · [src/download.py](src/download.py) |
| 分時基準、事件與敏感度 | [src/analysis_energy.py](src/analysis_energy.py) · [src/robustness.py](src/robustness.py) |
| 工具決策與查詢服務 | [src/agent.py](src/agent.py) · [src/app.py](src/app.py) |
| 重跑任務和測試 | [src/evaluate.py](src/evaluate.py) · [核心測試](tests/test_project.py) · [交接測試](tests/test_handover.py) |

從根目錄執行 `python -X utf8 -m unittest -v` 和 `python -X utf8 -m src.app`。詳見 [README](README.md)。範例 HTTP 請求送至 `http://127.0.0.1:8765/ask`，Content-Type 為 application/json，限 4,096 bytes。

```json
{"q":"有沒有偏高事件？請查氣溫","mode":"template","scenario":"inject","a":96,"h":120}
```

情境為 raw、inject、zero、poor 或 noweather。表單採固定建築，測試函式另含 flat 及缺參數案例。回應含 status、question、mode、scenario、building、window、tools、llm、events、message。事件成立時有 claim、evidence、source、action，取得天氣才有 temp。`OK` 只表示完成調查，評分仍可失敗。

## Results、Limitations 與後續開發

[實驗報告](results/REPORT.md) 整理主分析、探索比較、複驗與 C01 失敗。主案例 MAE 改善 10.94%，分時原定注入命中 9/30。100 個種子的中位數為 4/30。固定模板 30/30，兩個模型組各 27/30。五項置錯均遭攔截。原版僅核對登錄副本，複驗增加序列重算。未實施自由書寫報告、任意時間規劃、多輪修復、人工盲審或節能介入。

下一步以未使用時段預先固定門檻及比較組，加入工作單與設備運轉狀態，再進行匿名雙人語意評估。原始研究構想見 [提案方法筆記](docs/research/proposed_scheme.md) 與 [原驗證協議](docs/research/evaluation_protocol.md)。目前規格見 [OpenSpec](openspec/README.md)。
