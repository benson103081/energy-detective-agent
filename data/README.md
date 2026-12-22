# 資料與重現方式

本專題使用 Building Data Genome Project 2（BDG2）的逐時電表、場址氣溫與建築資料。來源固定在 [BUDS Lab 版本 9b97ccbe9009](https://github.com/buds-lab/building-data-genome-project-2/tree/9b97ccbe90096aff42ed4fd6493bf7ae692d7118)。資料集說明見 [Miller 等人，2020](https://doi.org/10.1038/s41597-020-00712-x)。

## 先用樣本驗證

[樣本](../results/sample.json)保存 Bear_education_Alfredo 的 2,016 個逐時資料點，依時間切成 8 週訓練、2 週校準、2 週測試。原值保留缺測。人工加入的實驗事件與每次計算見[主案例紀錄](../results/metrics.json)。執行 `python -X utf8 -m unittest -v` 不需要下載全量資料。

## 從來源重算

在專案根目錄依序執行下列指令。下載器依序核對 SHA-256，資料檔和授權原文共約 194 MB，存於本機的 `data/raw/`。已符合版本的檔案會直接沿用。程式會重新產生 `results/` 中的樣本、主分析與敏感度結果。

```powershell
python -X utf8 -m src.download
python -X utf8 -m src.analysis_energy
python -X utf8 -m src.robustness
```

| 原始檔案 | 功能 | 處理方式 |
|---|---|---|
| `electricity.csv` | 每棟建築的逐時用電 | 依建築 ID 和時間選取合格視窗，無效值保留為缺測 |
| `metadata.csv` | 建築用途與場址 | 限教育及辦公建築，使用場址欄位連接天氣資料 |
| `weather.csv` | 各場址氣溫 | 使用當地時間對齊，不對無值時段插補 |
| `LICENSE` | 上游授權 | 與[保留的授權原文](../results/LICENSE)核對 |

來源網址、檔案路徑及完整雜湊值見[下載器](../src/download.py)。本組的擷取、時間對齊、切分及合成注入資料沿用 CC BY-SA 4.0 授權。大型 CSV 不進入 Git 或繳交 ZIP。

[實驗與限制](../results/REPORT.md) · [設計與資料字典](../DESIGN.md) · [執行說明](../README.md)
