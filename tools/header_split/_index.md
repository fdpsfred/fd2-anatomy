# tools/header_split/ -- 子系統 header 的拆分與版面斷言實測

- `hsplit.py` 把 `src/include/globals.h` 與 `protos.h` 中每個宣告搬到判斷者指定的子系統 header（src/ 已沒有這兩個檔，`evidence`、`apply` 只能用在仍有它們的版本）。腳本只產生證據與執行搬移，每個宣告歸屬哪個 header 由判斷者決定（判斷紀錄在 `.scratch/src-ghidra-refine-run/header_split_decisions.tsv`，歸屬規則見 `rebuild_info/src_conventions.md`「header 組織」）。
- `assert_probe.py` 實測 struct 版面斷言（`ASSERT_OFFSET`／`ASSERT_SIZE`，定義在 `src/include/common.h`）在位移或大小與原版不符時確實讓編譯失敗。

## 單位

一個單位是一筆宣告（連同緊貼在上方的註解，以及緊接在下方的 `#define`、`#pragma` 行；`#pragma aux <函式>` 不論位置都歸到宣告該函式的單位）、一個 `#ifdef`…`#endif` 區塊、一行 `#include` 與它的註解，或一段獨立的註解。舊檔中的段落標題（`/* ---- … ---- */`）不是單位、不會被搬移；標題中有實質說明的內容要在搬移前先改寫成一般註解。

## 跑法

```bash
python tools/header_split/hsplit.py evidence          # 證據：workspace/header_split/evidence.tsv
python tools/header_split/hsplit.py apply DECISIONS   # 依判斷紀錄搬移
python tools/header_split/hsplit.py check REV         # 驗證搬移結果
```

- `evidence`：以 map 建置 src/（`workspace/header_split/build/`），列出每個單位的宣告文字、每個名稱的定義模組（wlink map，符號行由 `tools/fd2_build/wlink_map.py` 讀），以及 src/ 與 tests/ 中各檔案使用該名稱的次數（依子系統分組）。不做任何歸類。
- `apply DECISIONS`：判斷紀錄每列 `unit<TAB>header<TAB>group[<TAB>basis]`。`header` 是 `src/include/` 的子系統 header 檔名，或 `-`（只有獨立註解可以丟棄）；`group` 是 `include`（放在該 header 的 `#include "common.h"` 之後）、`globals`，或定義那些函式的檔案（如 `src/anim/anicine.c`）。每個 header 在既有內容之後加一段 `/* ---- globals ---- */`，再依 group 排序每個定義檔一段，單位維持原本的順序（全域保留原本的空行分組）。有單位沒有判斷、判斷指到不存在的單位或 header、或舊檔已經搬過時拒絕執行。
- `check REV`：git 版本 `REV` 的 globals.h／protos.h 中每個宣告敘述與前置處理指令，在現在的 `src/include/` 中出現的次數完全相同（空白正規化後逐字比對），而且沒有宣告同時出現在兩個 header。`REV` 要指定拆分前的版本。

`evidence` 與 `apply` 只適用於宣告還在 globals.h／protos.h 的版本；`check` 讀指定的 git 版本，任何時候都能執行。

## assert_probe.py

```bash
python tools/header_split/assert_probe.py   # 結束碼 0 = 全部符合預期
```

需要 DOSBox-X 與 Watcom。每個案例複製一份 `src/include/`，寫一個只 include `fd2.h` 的 `CASE.C`，全部在同一個 DOSBox-X（silent）裡以正式建置給遊戲檔的編譯器（`build_fd2.DEFAULT_CC`，WPP386）與旗標編譯（經 `tools/compiler_id/compile.py` 的 `batch()`，占用 `tools/dosbox_slots/` 的名額）；目的檔由主機端以 `tools/compiler_id/` 的 `omf.py`、`cid.py` 讀，不執行任何 Watcom 工具：

- `probe`：編譯回傳 `offsetof(runtime_char, hp_current)` 與 `sizeof(runtime_char)` 的兩個函式，從目的檔的指令讀出立即數，作為下面錯誤值的基準（腳本不寫死任何版面數值）。
- `ok`：header 不改，必須編譯成功、沒有任何訊息，而且 `.obj` 的每個區段長度都是 0、沒有公開符號（斷言不產生程式碼、不佔資料）。
- `badoff`：複本中 `ASSERT_OFFSET(runtime_char, hp_current, …)` 那一行的值改成實際位移 + 1，必須只報一個「陣列大小為負」的錯誤（WPP386 是 `E035: dimension cannot be negative`，WCC386 是 E1020）、不產生 `.obj`。
- `badsize`：複本中 `ASSERT_SIZE(runtime_char, …)` 那一行的值改成實際大小 + 1，同上。

輸出在 `workspace/header_split/assert_probe/<案例>/`：header 複本、`CASE.C`、`CASE.OBJ`、`out.txt`（編譯器的輸出）。

## 驗證

`check` 是搬移本身的檢查；搬移後再依 `rebuild_info/verification.md` 的關卡建置與比對。搬移宣告的關卡是 `eqcheck.py`（`PASS[STRICT]` 或 `PASS[RELOC]`，見 verification.md 的關卡表）：以 WCC386 編譯的檔，未初始化全域的擺放順序會隨宣告的位置改變；以 WPP386 編譯的遊戲檔依定義的先後擺放，不受影響。
