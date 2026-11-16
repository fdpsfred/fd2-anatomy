# tools/header_split/ -- 把 globals.h／protos.h 的宣告搬進子系統 header

`hsplit.py` 把舊的 `src/include/globals.h` 與 `protos.h` 中每個宣告搬到判斷者指定的子系統 header，搬完後兩個舊檔只 include 新檔。腳本只產生證據與執行搬移，每個宣告歸屬哪個 header 由判斷者決定（判斷紀錄在 `.scratch/src-ghidra-refine-run/header_split_decisions.tsv`，歸屬規則見 `rebuild_info/src_conventions.md`「header 組織」）。

## 單位

一個單位是一筆宣告（連同緊貼在上方的註解，以及緊接在下方的 `#define`、`#pragma` 行；`#pragma aux <函式>` 不論位置都歸到宣告該函式的單位）、一個 `#ifdef`…`#endif` 區塊、一行 `#include` 與它的註解，或一段獨立的註解。舊檔中的段落標題（`/* ---- … ---- */`）不是單位、不會被搬移；標題中有實質說明的內容要在搬移前先改寫成一般註解。

## 跑法

```bash
python tools/header_split/hsplit.py evidence          # 證據：workspace/header_split/evidence.tsv
python tools/header_split/hsplit.py apply DECISIONS   # 依判斷紀錄搬移
python tools/header_split/hsplit.py check REV         # 驗證搬移結果
```

- `evidence`：以 map 建置 src/（`workspace/header_split/build/`），列出每個單位的宣告文字、每個名稱的定義模組（wlink map），以及 src/ 與 tests/ 中各檔案使用該名稱的次數（依子系統分組）。不做任何歸類。
- `apply DECISIONS`：判斷紀錄每列 `unit<TAB>header<TAB>group[<TAB>basis]`。`header` 是 `src/include/` 的子系統 header 檔名，或 `-`（只有獨立註解可以丟棄）；`group` 是 `include`（放在該 header 的 `#include "common.h"` 之後）、`globals`，或定義那些函式的檔案（如 `src/anim/anicine.c`）。每個 header 在既有內容之後加一段 `/* ---- globals ---- */`，再依 group 排序每個定義檔一段，單位維持原本的順序（全域保留原本的空行分組）。有單位沒有判斷、判斷指到不存在的單位或 header、或舊檔已經搬過時拒絕執行。
- `check REV`：git 版本 `REV` 的 globals.h／protos.h 中每個宣告敘述與前置處理指令，在現在的 `src/include/` 中出現的次數完全相同（空白正規化後逐字比對），而且沒有宣告同時出現在兩個 header。`REV` 要指定拆分前的版本。

`evidence` 與 `apply` 只適用於拆分前、宣告還在 globals.h／protos.h 的版本。

## 驗證

`check` 是搬移本身的檢查；搬移後再依 `rebuild_info/verification.md` 的關卡建置與比對。搬移宣告會改變同一模組內未初始化全域的擺放順序，FD2.EXE 不會逐 byte 相同，關卡是 `eqcheck.py` 的 `PASS[RELOC]`（見 verification.md 的關卡表）。
