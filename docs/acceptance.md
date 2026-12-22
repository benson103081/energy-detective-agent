# 期末專題規範與繳交核對

**第 3 組　｜　Energy Detective：建築用電異常調查 AI Agent**

## A–Z 是否要逐項寫成標題？

本次提供的規範建議用六個環節組織摘要，沒有逐字標記每個字母的要求。本案將動機、限制、方案、方法、實驗與發現連成六段，提案只寫預期成果。正文以場景、證據、設計及結果串接，另備頁碼索引供檢查。系統模組和偽碼的編號依明文要求保留。

簡表所列「20 頁、10 分鐘」另有較明確的「超過 20 頁、超過 10 分鐘」條文。期末版本為 23 頁和 12 分鐘，排除封面與末頁仍有 21 頁內容。影片包含 90 秒操作示範。

## 交付格式

規範第 3 頁分列提案與期末交付項目，沒有要求同一份文件同時匯出 Word、PDF、PPTX 和 HTML。期末繳交區只列 [Final.pptx](../deliverables/Final.pptx)、[Report.pdf](../deliverables/Report.pdf)、[Final.mp4](../deliverables/Final.mp4) 和提案的 [Word](../deliverables/Proposal.docx) 與 [PDF](../deliverables/Proposal.pdf)。另需提供 GitHub 和 YouTube 連結。

交付 ZIP 第一層有 5 份成果與 1 個「專案程式與文件」資料夾。其中的 `README.md` 提供操作方式和檔案索引，`DESIGN.md` 說明系統設計。檔案上的中文名稱與編號僅供辨識，兩種提案格式共用 04。

提案階段另需簡報。完整建置後可在 `.media/review/Proposal.pptx` 取得該版本。下表如列提案簡報及逐字稿頁碼，均指本機建置的校稿資料。期末使用的操作畫面已內嵌於 Final.pptx 與 Final.mp4，互動程式入口為 [Demo.html](../demo/Demo.html)。

## 課程依據與解讀

| 本機課程材料 | 讀到的要求 | 本組採用方式 |
|---|---|---|
| DIC3／期末專題提案作業規範.pdf，頁 1–2 | AI Agent、領域知識、資料分析及實際問題。摘要建議 A–F。緒論另列引題、背景、問題、限制、創新與貢獻 | 白皮書第 2 頁用六個自然段落交代研究。第 3–4 頁說明問題、限制、方法差異、貢獻與檢驗方式。 |
| 同檔頁 2–3 | 八欄文獻比較、五思維、三爭點、十題、架構圖、流程圖、有行號偽碼 | 正文第 4–10 頁，提案附錄第 14–16 頁、白皮書附錄第 17–19 頁，提案簡報第 6–21 頁 |
| 同檔頁 3–4 | 提案文件、PPT、GitHub、DESIGN。期末程式與資料、README、DESIGN、超過 20 頁簡報、超過 10 分鐘 YouTube 簡報及 Demo、實驗與結論 | 下表分列本機成果和需對外發布的項目 |
| DIC3／A2Z outline example.pdf，第 1 頁 | Abstract A–F、Introduction G–L、Related Work M–O、Proposed Scheme PA–PM、Simulation Q–V、Conclusion W–Z | [38 項對照表](A2Z.md)。此為查核工具，完整推導見技術白皮書 |
| DIC3／DIC3.md 開頭 1–5 點 | OpenSpec、摘要、五核心、三取捨、十細節、設計轉工作流程及緒論與文獻重構 | [工作流程](../openspec/README.md) 及白皮書第 2–10、19、23–24 頁 |
| DIC3／DIC3.md 課堂第一段 | 依架構與專題規則解析提案，另做 A4 橫式、具編號的資訊圖表 | [白皮書第 23–24 頁](../deliverables/Report.pdf#page=23)對照本組提案和實作。[第 25 頁資訊圖表](../deliverables/Report.pdf#page=25)分六區呈現本組計算與結果 |
| DIC3／DietSense Word、簡報與解析範例 | 示範摘要、問題、八模組與技術表示 | 僅參考組織方法，本案不沿用其他專題的數據或目標 |
| DIC5／ChatGPT-深度學習成功路徑十大排行-20261209-1149.pdf，頁 129–135 | 第 129 頁提示有 Article Summary Table 與資訊圖。後文為對話中的 LabSteward 範例，包含 4 × 5 SWOT | 採作補充示例。[A4 資訊圖](../deliverables/Report.pdf#page=25)見白皮書第 25 頁，SWOT 見報告第 4 頁。未把範例當成正式新增評分項 |
| HW1 教學圖、HW2 作業截圖 1–2、DIC1 與 DIC2 說明 | HW1 重視 GitHub、測試與說明。HW2 要求 CRISP-DM、來源、特徵選擇與評估。未見本案 A–Z 的其他定義 | 採用可執行與來源可追查原則。HW2 的對話 PDF、NotebookLM 摘要、命名方式只適用該次作業 |
| Quiz1／2022 教學大綱第 3 頁 | 舊版有教案、程式、影片、引用、RAR 命名與兩人組敘述 | 白皮書附教案。未據舊規定更動既有四人名單或宣稱 RAR 為本次必繳 |

## Proposal 評分對照

比例是原規範對提案的配分，並非自評得分。提案占課程 10%。

| 原項目 | 配分 | 核對位置 |
|---|---:|---|
| Introduction | 20% | 提案第 2–3 頁。IEA 年增量、管理者問題及三個可否證的 RQ |
| Related Work | 20% | 第 4、14–15、18 頁。五篇 AI、五份領域來源、八欄表、SWOT、缺口與原始連結 |
| Deep Research | 20% | 第 5–6、16 頁。每項思維有證據和設計影響，爭議列正反與未解，十題附判讀依據 |
| Agent 與架構 | 20% | 第 7–8 頁。①–⑧、工具條件與回饋箭頭 |
| 流程、偽碼與可行性 | 15% | 第 8–12、17 頁。19 行演算法、停止分支、算例、推導、時間切分與時程 |
| GitHub、DESIGN 與完整度 | 5% | [GitHub 倉庫](https://github.com/benson103081/energy-detective-agent)、[實作設計](../DESIGN.md)、[README](../README.md) |

## Final Handover

| 項目 | 本機證據 | 狀態 |
|---|---|---|
| 程式、資料、安裝與測試 | [核心程式](../src/)、[資料來源](../data/README.md)、[測試](../tests/)、[實驗與結果](../results/REPORT.md) | 可離線執行測試。原始 CSV 採固定來源與雜湊 |
| 技術白皮書 | [Report.pdf](../deliverables/Report.pdf) | 共 25 頁。正文 1–16 頁、佐證與來源 17–22 頁、DIC3 專題解析 23–24 頁、橫式資訊圖表 25 頁 |
| Final PPT | [Final.pptx](../deliverables/Final.pptx)，第 12 頁嵌入展示 | 23 頁，超過 20 頁 |
| 完整簡報與 Demo | [Final.mp4](../deliverables/Final.mp4) 內含中文字幕。逐頁講稿見簡報備忘稿 | 本機 12 分鐘，05:15–06:45 為操作展示。YouTube 仍須發布 |
| 實驗 | [詳表](../results/REPORT.md)、白皮書第 11–15、20 頁 | 主分析、探索與複驗分列 |
| 結論 | [報告](../deliverables/Report.pdf) 第 16 頁、期末簡報第 22 頁 | 交代可用範圍、反例、限制及後續驗證 |
| 交接教案 | [報告第 21 頁](../deliverables/Report.pdf#page=21)、簡報第 12 頁和備忘稿 | 含操作指引和展示備案 |
| 對外提交 | 既有 GitHub、YouTube、課程平台 | [專案倉庫](https://github.com/benson103081/energy-detective-agent)提供程式、成果與重現方式。另需發布 YouTube 影片並在課程平台繳交連結 |

本機材料未提供本學期的截止日、指定壓縮檔名或組內分工，這些欄位均未代填。AI 協作和限制見白皮書第 16 頁。正式繳交時請確定授課者能讀取 GitHub 與 YouTube，並核對組別。

[本機驗收紀錄](verification.md)記載文件、影音與實際解壓測試。[影片繳交說明](video.md)附上片名、時間章節、研究摘要與資料來源。
