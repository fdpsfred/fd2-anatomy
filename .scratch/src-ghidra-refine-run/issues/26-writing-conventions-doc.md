# 26: 寫法慣例寫成正式規則

Status: ready-for-agent
Blocked by: (none)

## What to build

把規劃票 08 的寫法慣例寫進知識庫，成為正式寫作規則（[規劃票 08](../../src-ghidra-refine/issues/08-vocabulary-conventions.md)、ADR 0002）。

## Acceptance criteria

- [ ] 命名、struct 版面與斷言、enum 與旗標、巨集與常數、欄位選擇器、畫面位址、文字 ID、全域型別、header 組織都寫成規則
- [ ] 內容只寫最後的結論，與既有文件不重複，相關 `_index.md` 已更新

依據：[spec](../spec.md)。

## Comments

- 第 21 張交接：`tools/ghidra_align/` 辨認函式標頭與 enum 註解的方式要寫進寫法慣例：標頭是上一個定義之後、內文以函式名稱開頭的區塊註解（雙實作函式放在第一份定義前，兩份共用）；參數與回傳值的 `/* enum X */` 寫在該宣告之內（例如 `uint8 /* enum team */ team`）。plate 與標頭的對應規則見 `tools/ghidra_align/_index.md`。
- 第 22 張交接：struct 欄位與全域的 `/* enum X */` 寫在宣告之內，或寫在分號之後的同一行（`uint8 team; /* enum team */`），前一行的註解不算；`extern` 宣告與定義兩處都要寫。一個 enum 常數名只能屬於一個 enum。整數常數一律是 enum 常數，`#define` 只用於帶參數的巨集與非整數常數（`ghidra_align` 報 `define-int`）。規則見 `tools/ghidra_align/_index.md`。
