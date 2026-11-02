# 07: 證據工作清單

Status: ready-for-agent
Blocked by: 05, 06

## What to build

任一個函式（或一組）都能產生判斷者逐筆走過的工作清單（[規劃票 10](../../src-ghidra-refine/issues/10-execution-orchestration.md) 第 4 節）。

前置票：[05：框架位移](05-frame-offsets.md)、[06：立即數與位址來源證據](06-immediate-and-address-evidence.md)

## Acceptance criteria

- [ ] 列出該函式在全集中的每個 key 與指令文字，附框架位移、片段的進入者位移、立即數使用點、位址來源證據
- [ ] 一組函式（遞迴圈、片段與其進入者、ANI 解碼）能合併成一份清單
- [ ] 間接呼叫的可能目標從 fixup 列出，當排序證據；能依呼叫圖產生由葉往根的處理順序
- [ ] 清單只列舉，不含任何預填的歸類
- [ ] 工具與測試放在 `tools/` 下的工作資料夾，中間產物寫到 `workspace/` 下的對應資料夾；不假設暫存區已有任何資料
- [ ] 通過自己的測試與嚴格 review，對應的 `_index.md` 與文件已更新

依據：[spec](../spec.md)。

## Comments

- 來自實作票 06：立即數使用點與位址來源的證據由 `tools/evidence/evidence.py` 產生，每個 `I:` key 一列在 `imm.tsv`（封閉事實、使用點、主體、方法、與反編譯器的交叉比對、閱讀順序的組號），每個非堆疊 `M:`／`D:` key 一列在 `addr.tsv`（位址形式與拆解、`G`／`A` 項的描述、直接位址的標籤、範圍內符號、動態符號、資料項目）；分組在 `groups.tsv`、延伸路徑在 `links.tsv`（以主體為鍵）。欄位意義見 `tools/evidence/_index.md`。
