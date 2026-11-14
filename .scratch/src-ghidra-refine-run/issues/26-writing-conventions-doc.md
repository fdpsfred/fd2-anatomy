# 26: 寫法慣例寫成正式規則

Status: resolved
Blocked by: (none)

## What to build

把規劃票 08 的寫法慣例寫進知識庫，成為正式寫作規則（[規劃票 08](../../src-ghidra-refine/issues/08-vocabulary-conventions.md)、ADR 0002）。

## Acceptance criteria

- [x] 命名、struct 版面與斷言、enum 與旗標、巨集與常數、欄位選擇器、畫面位址、文字 ID、全域型別、header 組織都寫成規則
- [x] 內容只寫最後的結論，與既有文件不重複，相關 `_index.md` 已更新

依據：[spec](../spec.md)。

## Comments

- 第 21 張交接：`tools/ghidra_align/` 辨認函式標頭與 enum 註解的方式要寫進寫法慣例：標頭是上一個定義之後、內文以函式名稱開頭的區塊註解（雙實作函式放在第一份定義前，兩份共用）；參數與回傳值的 `/* enum X */` 寫在該宣告之內（例如 `uint8 /* enum team */ team`）。plate 與標頭的對應規則見 `tools/ghidra_align/_index.md`。
- 第 22 張交接：struct 欄位與全域的 `/* enum X */` 寫在宣告之內，或寫在分號之後的同一行（`uint8 team; /* enum team */`），前一行的註解不算；`extern` 宣告與定義兩處都要寫。一個 enum 常數名只能屬於一個 enum。整數常數一律是 enum 常數，`#define` 只用於帶參數的巨集與非整數常數（`ghidra_align` 報 `define-int`）。規則見 `tools/ghidra_align/_index.md`。
- 第 26 張完成：正式寫作規則寫成 `rebuild_info/src_conventions.md`，涵蓋規格「寫法慣例」一節的全部項目：真相來源與英文規定、命名（小寫底線、不加匈牙利前綴與 `_t`、常數大寫底線、專有名詞常數的類別前綴與 `CH01`–`CH30`）、函式標頭與 plate（含第 21 張交接的辨認方式與雙實作共用標頭）、struct 版面與 `offsetof`／`sizeof` 斷言、enum 常數搭配固定寬度整數與 `/* enum X */` 的位置（含第 22 張交接）、一個常數名只屬於一個 enum、遮罩旗標與 bitfield 例外（asm 理由寫在提出它的資料物件紀錄或詞彙補充請求中，並先擴充 `tools/ghidra_align/`）、`#define` 只用於帶參數巨集與非整數常數、欄位選擇器、畫面位址、文字 ID、全域的型別、依子系統拆分的 header 與 Ghidra category（含第 29 張記下的「子系統 header 以資料夾命名、不能有同名而都定義型別的檔案、每個定義 struct 的 header 自己包 `#pragma pack(1)`」）、Ghidra 中寫法不同的資料（規劃票 24 第 2 節）。規劃票 08 中屬於待辦工作的項目（125 個 `uint32` 全域、Ghidra 匈牙利式欄位改名、header 拆分、斷言）已在第 29～32 張，不寫進規則；src/ `glyph_blit_state` 的欄位改名原本沒有票，交接寫進第 32 張。英文規定的階段分工屬於排程，留在第 32、36 張，不寫進規則。
  - 同步：`rebuild_info/_index.md`、`README.md` 閱讀起點、`rebuild_info/src_map.md`「命名規則」、`tools/ghidra_align/_index.md` 的依據改指向新文件；`assets/proper_nouns.md` 開頭「類別前綴與 enum 寫法」一句改指向新文件（改 `tools/proper_noun_inventory/render_table.py` 後三支腳本從頭重跑、複製產出，只有這一行不同）；`tools/english_check/_index.md` 的依據改指向新文件；`rebuild_info/equivalence/watcom_abi.md` 的斷言寫法改成註明「條件不成立時是否編譯失敗尚未實測」。
  - 斷言「條件不成立時編譯失敗」還沒在 9.5a 實測，交接寫進第 31 張。
  - code review 後修正：「熱迴圈」改成 GLOSSARY 的「時序敏感函式」；詞彙補充請求限定在逐函式改寫時，資料物件設計時在資料物件紀錄中設計與審核；補上欄位語意衝突時兩邊一起改、英文檢查對不上時的處理與拼音由靜態 review 負責；刪掉開頭會過時的現況例子。
