# Energy Detective：建築用電異常調查 AI Agent

**物聯網數據分析與應用　｜　第 3 組　｜　期末成果**

侯如蓁　蔡奇勳　施秉榕　陳睿彪

3 月 15 日，教學大樓上午十一點用電 0.4500 kWh，晚上九點只有 0.3325 kWh。晚間用得較少，偏離平常的幅度卻接近上午的三倍。值班人員明早需要派人去查嗎？

**[期末簡報](deliverables/Final.pptx)　｜　[技術白皮書](deliverables/Report.pdf)　｜　[12 分鐘影片](deliverables/Final.mp4)　｜　[提案 Word](deliverables/Proposal.docx)　｜　[提案 PDF](deliverables/Proposal.pdf)**

放映簡報時，點擊第 12 頁即可播放 90 秒操作示範。也可在完整影片的 **05:15–06:45** 觀看。白皮書第 23–24 頁是 DIC3 解析，第 25 頁是橫式資訊圖。

## 從電表讀值到交班建議

Energy Detective 用公開歷史電表、場址氣溫和每週作息，協助管理者決定從哪一小時查起。原始電表的兩筆偏差都沒有超過門檻。當測試副本人為增加 0.1750 kWh，系統才報出 E117。模型找到了氣溫，卻選了一個不切題的查核方向。白皮書從這個例子說明計算、判斷和驗證各自的限制。

| 想了解的內容 | 從這裡開始 |
|---|---|
| 重播一次調查 | 下載 [Demo.html](Demo.html) 後在瀏覽器開啟，選擇「注入偏高」，不必安裝模型。 |
| AI 何時能調用工具 | [系統設計](DESIGN.md)說明八個模組、資料流、決策條件與限制。 |
| 用什麼方法驗證 | [實驗紀錄](results/REPORT.md)整理基準比較、100 個種子、16 個場址和模型的失敗案例。 |
| 追查結果 | [程式測試](test_project.py)可直接重跑。[原始輸出](results/cpu_runs.json)與[複驗紀錄](results/replication.json)分開保存。 |

[影片章節](docs/video.md) · [研究架構索引](docs/A2Z.md) · [課程規範核對](docs/acceptance.md) · [驗收紀錄](docs/verification.md)

## Demo　先重現 E117

1. 用瀏覽器開啟專案根目錄的 [Demo.html](Demo.html)。原始測試集有 335 / 336 格有效，兩週未出現超過門檻的事件。
2. 選「注入偏高」。2016/03/15 21 時原值 0.3325，人工增加 0.1750，再減基準 0.1925，偏差為 +0.3150 kWh。用滑桿逐時查閱，按「查看全段」切換尺度。
3. 模型取得 12.8 °C，卻選了核對電表，C01 判定失敗。補充查核提示與原始選擇分列，按「匯出證據」可下載 JSON。
4. 比較「缺測過多」與「缺少天氣」。前者停止，後者仍能判讀電量。六個按鈕是固定案例，並未即時呼叫模型。

## Installation 與 How to Run

下載或複製專案後，所有指令都在含 `agent.py` 的目錄執行。分析、伺服器與測試只需 **Python 3.12** 標準函式庫。已附樣本、模型歷史輸出及授權，無需下載原始資料即可測試。

```powershell
python -X utf8 -m unittest -v
python -X utf8 app.py
```

開啟 <http://127.0.0.1:8765/>。選「注入偏高」、日期 03-15、方法「固定模板」，輸入「有沒有偏高事件？請查氣溫」。日期與場景以選單為準，中文方向詞用於篩選事件，介面不解析任意日期。按 Ctrl+C 結束。連接埠占用時先關閉先前的本機服務。

受限代理人與固定流程加模型使用本機 Ollama。若未安裝模型，先啟動 Ollama，執行 `ollama pull qwen2.5:3b`。無服務、超時或選項無效時使用規則備援並標示，模型評估記失敗。只想離線操作可直接使用固定模板。

## 實驗與重現

| 比較 | 觀察 | 限制 |
|---|---|---|
| 主案例 | 335 點 MAE 從 0.046776 降至 0.041657 kWh，相對改善 10.94% | 原始期間兩種方法皆零警示，無故障標籤 |
| 合成事件 | 種子 42 的 B1 命中 9/30。100 個種子中位數 4/30，範圍 1–9 | 重複使用同一測試期，不能外推現場故障率 |
| 同期跨場址 | 每場址首棟合格建築獨立擬合，12 棟改善、3 棟退步、1 棟持平 | 16 棟包含主案例，未測跨棟模型移轉 |
| 任務 | 模板 30/30，其餘兩組各 27/30。本機另跑 90 次，通過數相同 | 每組僅十個不同問題，未做雙人盲審 |

以下是選用步驟。下載約 194 MB 資料並核對雜湊，重新計算會更新樣本、數值結果、探索分析與離線頁。`evaluate.py` 另寫 `results/rerun.json`，若使用備援則寫 `retry_failed.json` 並回傳失敗狀態。兩者都不覆蓋原始 `cpu_runs.json` 及交付複驗 `replication.json`。

```powershell
python -X utf8 download.py
python -X utf8 analysis_energy.py
python -X utf8 robustness.py
python -X utf8 evaluate.py
python -X utf8 app.py --build
python -X utf8 -m unittest -v
```

[資料來源與版本](https://github.com/buds-lab/building-data-genome-project-2/tree/9b97ccbe90096aff42ed4fd6493bf7ae692d7118) · [Miller et al. (2020)](https://doi.org/10.1038/s41597-020-00712-x) · [CC BY-SA 4.0 原文](results/LICENSE)。資料改作包括擷取、對齊、切分及合成注入，沿用原授權。未將大型 CSV 放入交付包。

## 重建文件和影音

倉庫提供完整建置來源。繳交用 ZIP 只保留系統執行與實驗重現所需的檔案。

已附完成檔。只有要修改輸出才需要 Windows、Word、PowerPoint、Chrome、Microsoft JhengHei、Hanhan Desktop、FFmpeg 和 FFprobe。檔案建置需關閉欲更新的輸出文件。請先保留手改版本。

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements-docs.txt
python scripts/build_all.py
python scripts/verify_deliverables.py --package
```

- 書面文件的內容見 `scripts/assemble_proposal.py` 與 `scripts/paper.py`。期末簡報由 `scripts/slides.json`、`talk.txt` 和 `scripts/finish_slides.py` 產生。
- 重新建置只將表列五份成果放入 `deliverables`。報告的可編輯原稿、提案階段簡報、逐字稿、字幕和校稿檔會另外寫到 `.media/review`，不列入期末 ZIP。需要提案簡報時使用其中的 `Proposal.pptx`。
- 僅修改期末投影片外觀時，保持 23 頁、原順序與第 12 頁展示，執行 `RefreshVideo.cmd` 可保留手改簡報並更新影片。需要新壓縮包時再執行 `python scripts/verify_deliverables.py --package`。
- 公開版封面保留組員姓名。打包會重建 `deliverables/EnergyDetective-Final.zip`，請先保留既有課堂版本。ZIP 第一層提供簡報、白皮書、完整影片及兩種提案格式，程式和樣本放在「專案程式與文件」。
