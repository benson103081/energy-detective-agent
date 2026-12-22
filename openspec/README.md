# Energy Detective　OpenSpec 工作流程

[變更提案](changes/energy-investigation-workflow/proposal.md) → [設計決策](changes/energy-investigation-workflow/design.md) → [需求與情境](changes/energy-investigation-workflow/specs/energy-investigation/spec.md) → [任務](changes/energy-investigation-workflow/tasks.md)。

使用 OpenSpec 2.0.0，從專案根目錄執行下列檢查。應用程式與展示不依賴此 CLI。

```powershell
npx --yes @fission-ai/openspec@2.0.0 validate energy-investigation-workflow --strict
```

[格式檢查](validation.txt) 和功能測試分開。現行規格描述單棟重播、固定必要流程和受限模型決策。尚未做雙人語意盲審與設備驗證，保留變更紀錄供後續迭代。實作與原提案差異載於 [方法筆記](../docs/research/proposed_scheme.md)。
