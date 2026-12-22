# Energy Detective｜建築用電異常調查 AI Agent

物聯網數據分析與應用　·　第 3 組　·　侯如蓁、蔡奇勳、施秉榕、陳睿彪

## 期末成果

| [01　期末簡報](deliverables/Final.pptx) | [02　技術白皮書](deliverables/Report.pdf) | [03　完整影片](deliverables/Final.mp4) | [04　提案編輯版](deliverables/Proposal.docx) | [04　提案閱讀版](deliverables/Proposal.pdf) |
|:---:|:---:|:---:|:---:|:---:|
| PPTX · 23 頁 | PDF · 25 頁 | MP4 · 12 分鐘 | Word · 18 頁 | PDF · 18 頁 |

**[離線互動展示](demo/Demo.html)**　·　[系統設計](DESIGN.md)　·　[實驗紀錄](results/REPORT.md)　·　[影片章節](docs/video.md)　·　[評分項目對照](docs/acceptance.md)

下載簡報後，以 PowerPoint 放映並點擊第 12 頁，即可播放 90 秒示範。完整影片的同一段落位於 **05:15–06:45**。白皮書第 23–24 頁是 DIC3 解析，第 25 頁是 A4 橫式資訊圖。

## 晚上九點，這筆用電值得追查嗎？

3 月 15 日，教學大樓上午十一點用了 0.4500 kWh，晚上九點只有 0.3325 kWh。晚間用電比較少，偏離平常的幅度卻接近上午的三倍。值班人員明早應該派人去查嗎？

![教學大樓逐時用電。白線是同星期與時段的基準，綠色為原值，橘色為晚上九點在測試副本加入的 0.1750 kWh。](assets/event.png)

**原始電表的兩筆偏差都在門檻內。** 只有在測試副本人為增加 0.1750 kWh 後，系統才報出 E117。代理人接著查到當晚的氣溫，卻選了不切題的電表查核建議。這個案例讓我們能分開檢驗數字是否算對，以及建議是否回答了使用者的問題。

## Demo　先重現 E117

1. 下載 [demo/Demo.html](demo/Demo.html)，用瀏覽器開啟即可操作六個案例。原始測試集有 335 / 336 格有效，兩週未出現超過門檻的事件。
2. 選「注入偏高」。2016/03/15 21 時原值 0.3325，人工增加 0.1750，再減基準 0.1925，偏差為 +0.3150 kWh。用滑桿逐時查閱，按「查看全段」切換尺度。
3. 模型取得 12.8 °C，卻選了核對電表，C01 判定失敗。補充查核提示與原始選擇分列，按「匯出證據」可下載 JSON。
4. 比較「缺測過多」與「缺少天氣」。前者停止，後者仍能判讀電量。六個按鈕重播已保存的案例，不會即時呼叫模型。

## 安裝與執行

在含 `src/` 和 `tests/` 的專案根目錄執行下列指令。核心分析、伺服器與測試只需 **Python 3.12** 標準函式庫。已附[樣本](results/sample.json)、[原始輸出](results/cpu_runs.json)與[複驗紀錄](results/replication.json)，可先離線測試。

```powershell
python -X utf8 -m unittest -v
python -X utf8 -m src.app
```

開啟 <http://127.0.0.1:8765/>。選「注入偏高」、日期 03-15、方法「固定模板」，輸入「有沒有偏高事件？請查氣溫」。日期與場景以選單為準，中文方向詞用於篩選事件。按 Ctrl+C 關閉服務。

受限代理人與固定流程加模型使用本機 Ollama。要執行模型實驗，先啟動 Ollama 並執行 `ollama pull qwen2.5:3b`。無服務、超時或選項無效時，介面會標示規則備援，模型評估記為失敗。

## 實驗與重現

| 比較 | 觀察 | 限制 |
|---|---|---|
| 主案例 | 335 點 MAE 從 0.046776 降至 0.041657 kWh，相對改善 10.94% | 原始期間兩種方法皆零警示，無故障標籤 |
| 合成事件 | 種子 42 的 B1 命中 9/30。100 個種子中位數 4/30，範圍 1–9 | 重複使用同一測試期，不能外推現場故障率 |
| 同期跨場址 | 每場址首棟合格建築獨立擬合，12 棟改善、3 棟退步、1 棟持平 | 16 棟包含主案例，未測跨棟模型移轉 |
| 任務 | 模板 30/30，其餘兩組各 27/30。本機另跑 90 次，通過數相同 | 每組僅十個不同問題，未做雙人盲審 |

主案例的分析方法與限制見[實驗報告](results/REPORT.md)。如需從原始資料重算，可依[資料來源與版本](data/README.md)下載約 194 MB 的檔案。以下操作會更新樣本、分析結果及離線頁。

```powershell
python -X utf8 -m src.download
python -X utf8 -m src.analysis_energy
python -X utf8 -m src.robustness
python -X utf8 -m src.app --build
python -X utf8 -m unittest -v
```

要另外重跑三組模型比較，執行 `python -X utf8 -m src.evaluate`。正常完成會寫入 `results/rerun.json`。若使用備援則寫入 `results/retry_failed.json` 並回傳失敗狀態。兩者都保留原始實驗及獨立複驗紀錄。

## 重建文件和影音

一般使用者可以直接開啟頁首五份成果。完整建置另需 Windows、Word、PowerPoint、Chrome、Microsoft JhengHei、Hanhan Desktop、FFmpeg 和 FFprobe。建置會重寫文件與影片，執行前先關閉輸出文件並保留手改版本。

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r scripts/requirements-docs.txt
python scripts/build_all.py
python scripts/verify_deliverables.py --package
```

- 書面內容在 `scripts/assemble_proposal.py` 和 `scripts/paper.py`。簡報由 `scripts/slides.json`、`scripts/talk.txt` 及 `scripts/finish_slides.py` 產生。
- 僅修改期末投影片外觀時，保持 23 頁、原順序與第 12 頁展示，執行 `scripts/RefreshVideo.cmd` 可保留手改投影片並更新影片。校稿文件與字幕另存於 `.media/review`。
- 公開版封面列出組員姓名。打包前先備份既有課堂版本。`--package` 會重建 `deliverables/EnergyDetective-Final.zip`，把五份成果放在第一層，系統與測試則收在「專案程式與文件」。

## 專案目錄

| 目錄 | 內容 |
|---|---|
| [deliverables/](deliverables/) | 簡報、白皮書、完整影片、兩種提案格式 |
| [src/](src/) · [tests/](tests/) | 分析、代理人、應用服務、評估及離線測試 |
| [demo/](demo/) · [assets/](assets/) | 可獨立操作的展示頁、介面模板及圖表 |
| [data/](data/) · [results/](results/) | 資料取得方式、固定樣本、實驗輸出與重現依據 |
| [docs/](docs/) · [openspec/](openspec/) | 研究筆記、文件來源、驗收紀錄、需求和情境 |
| [scripts/](scripts/) | 文件製作、影音處理、封裝與檢查工具 |

[研究架構索引](docs/A2Z.md) · [技術白皮書文字版](docs/research/final_report.md) · [驗收紀錄](docs/verification.md) · [資料授權](results/LICENSE)
