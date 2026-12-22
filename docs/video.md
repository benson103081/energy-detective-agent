# 影片繳交說明

完整簡報採用 [Final.mp4](../deliverables/Final.mp4)，共 12 分鐘。已內嵌繁體中文字幕。05:15–06:45 為介面畫面與口頭解說。[簡報第 12 頁](../deliverables/Final.pptx)另內嵌無聲字幕版，可現場口述。

課程規範第 3 頁「六、繳交要求與 Final Handover」將 YouTube 專題簡報與 Demo 列為期末必繳，片長須超過 10 分鐘。此 MP4 為影片檔，繳交前另需取得老師可開啟的 YouTube 連結。以下為對應的標題和章節。

## 建議標題

Energy Detective｜建築用電異常調查 AI Agent｜物聯網數據分析與應用・第 3 組

## 影片說明

```text
同一棟教學樓，上午十一點用了 0.4500 kWh，晚上九點用了 0.3325 kWh。晚上的用電比較少，偏離平常的幅度卻將近上午的三倍，這筆電量值得查嗎？

這次我們用 BDG2 逐時用電資料重播調查流程，將原始紀錄與人工注入的測試情境分開。展示中的 E117 是人工增加 0.1750 kWh 的案例。系統算出偏差後，模型取得正確氣溫，最後卻選了不切題的建議。

主案例的分時基準讓平均絕對誤差降低 10.94%。換到 16 棟建築，12 棟改善、3 棟退步、1 棟持平。這些結果可以協助安排查核順序，無法直接證明設備故障或實際節電量。

00:00 早上交班，昨晚的用電要查嗎？
00:22 同一天的兩筆原始讀值
00:53 總表和語言模型各自的限制
01:50 取用 BDG2 資料與保留測試時段
02:21 系統架構和停止條件
03:15 晚上九點應該跟誰比？
03:44 從門檻、事件合併到查核方向
05:15 操作展示與 E117 事件重算
06:45 平均誤差、命中數與漏失的尖峰
08:15 更換注入位置與建築的結果
09:14 三種流程回答同一組問題
10:15 為什麼查到氣溫仍會失分？
11:11 交班結論與適用範圍
11:41 如何重現調查

程式與研究資料
https://github.com/benson103081/energy-detective-agent

原始資料來自 Miller 等人與 BUDS Lab 的 Building Data Genome Project 2。
https://doi.org/10.1038/s41597-020-00712-x
https://github.com/buds-lab/building-data-genome-project-2/tree/9b97ccbe90096aff42ed4fd6493bf7ae692d7118

資料擷取、逐時對齊、切分與人工注入的改作資料依 CC BY-SA 4.0 提供。
https://creativecommons.org/licenses/by-sa/4.0/

本片使用 Microsoft Hanhan 合成旁白。展示畫面擷取自離線案例重播，模型實驗另存於專案的 results 目錄。
```

## 提交前檢查

- 從未登入組員帳號的瀏覽器開啟專題倉庫，確認可找到 `DESIGN.md`、`tests/test_project.py`、`results/replication.json` 與 `deliverables/Final.pptx`。
- 用老師可存取的方式發布完整影片。需要另上傳字幕時可取用建置後的 `.media/review/Final.srt`，或在專案根目錄執行 `ffmpeg -i deliverables/Final.mp4 -map 0:s:0 Final.srt`。抽查 05:15 展示開始、06:45 切回實驗及 11:41 重現說明。
- 依當期課程平台公告繳交。專案資料夾沒有影片發布連結或送出紀錄，請勿將本機路徑當成繳交網址。
