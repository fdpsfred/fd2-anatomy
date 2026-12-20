# 46：fd2_get_chapter_intro_metadata_entry 的原型改成 `const chapter_intro_metadata_entry *fd2_get_chapter_intro_metadata_entry(int /* enum chapter_id */ chapter_id)`

## 提議寫法

1. `src/include/table.h` 第 457 行的原型改成 `const chapter_intro_metadata_entry *fd2_get_chapter_intro_metadata_entry(int /* enum chapter_id */ chapter_id);`。第 458 行的 `#pragma aux ... modify [eax ebx ecx edx]` 不變。`chapter_intro_metadata_entry` 在同一個 header 的第 348-368 行，位置在原型之前；`enum chapter_id` 在 common.h。
2. 連帶的改動，由提出的單位在 worktree 做：
   - `src/table/table.c` 的兩份實作。C 版寫成 `return &data_fd2_chapter_intro_metadata_table[chapter_id - CH02];`，不再用 `(uint8 *)` 轉型去掉 const。組語版 `fd2_get_chapter_intro_metadata_entry_body` 的宣告與外層定義改用同一個回傳型別。
   - 七個呼叫點拿掉 `(const chapter_intro_metadata_entry *)` 轉型：`src/field/chtrans.c` 第 410 行與第 575 行、`src/gfx/rndmenu.c` 第 169-170 行、`src/save/save.c` 第 571 行、`src/ui_menu/chintro.c` 第 127-129 行、第 303-304 行、第 451-452 行。chtrans.c 第 730 行的註解「the byte array returned by」改成「the entry returned by」。
   - `tests/table/table.c` 第 136-150 行：結果與期望值改成同一個型別再比較，期望值仍依原版的位移寫（參數 1 對應表的起點，參數 5 對應起點加 `4 * 0x1F` byte）。test_chapter_intro_ch1 與 test_chapter_intro_ch5 改名成 test_chapter_intro_ch02 與 test_chapter_intro_ch06（含第 264-265 行的 RUN_TEST）。
   - 改完照常建置並走關卡。預期 FD2.EXE 不變。

## 理由與 asm 位址（提出者）

- 本體 0x4E4B9-0x4E4D0：PUSH EBP、MOV EBP,ESP、0x4E4BC MOV EAX,[EBP+8]、0x4E4BF DEC EAX、0x4E4C0 MOV EDX,0x1F、0x4E4C5 MUL EDX、0x4E4C7 LEA EDX,[0x6238D]、0x4E4CD ADD EAX,EDX、POP EBP、RET。回傳值是 `data_fd2_chapter_intro_metadata_table`（`const chapter_intro_metadata_entry[26]`，每筆 31 byte）第（參數 − 1）筆的位址。
- 七個呼叫者對回傳值只讀 `chapter_intro_metadata_entry.category` +0，或把它存進 `const chapter_intro_metadata_entry *` 的 `data_fd2_chapter_intro_active_metadata_entry_ptr`。現在的 src/ 回傳 `uint8 *`，七個呼叫者都要轉型，table.c 也用 `(uint8 *)` 去掉了表的 const。
- 參數是 `data_fd2_chapter_current_chapter_id`（`int32 /* enum chapter_id */`，從 0 起算），第 0 筆屬於 CH02。
- 表在全程式只有 0x4E4C7 一處取址、沒有寫入，維持 const。指標寬度不變，拿掉轉型與 `->category` 存取都不產生指令。

## 相關的 key

- 函式 fd2_get_chapter_intro_metadata_entry @ 0x4E4B9（S:0004e4bc:R、I:0004e4c0:1）
- 全域 `data_fd2_chapter_intro_metadata_table` @ 0x6238D；struct `chapter_intro_metadata_entry`（`src/include/table.h`）；`data_fd2_chapter_intro_active_metadata_entry_ptr` @ 0x54137
- 資料物件紀錄 `object3_00060000.md`、`object2_00053f42.md`

## 提出者

單位 fd2_get_chapter_intro_metadata_entry 的改寫者（第 63 張），worktree 分支 rewrite/fd2_get_chapter_intro_metadata_entry，HEAD 953817a2。

## 狀態

通過。審核者：詞彙補充請求審核 agent（Ghidra 對齊佇列）。header 與 src/ 的改動都由提出的單位在它的 worktree 做，不在主線先改（理由見「套用的分工」）。沒有遊戲函式改名（`rename.py` 沒有執行）。沒有意義被推翻：回傳的是同一筆記錄的位址，參數名稱與索引方式不變，只把型別寫成它實際指向的記錄。

## 審核結果

審核者獨立讀了下列 asm：

- fd2_get_chapter_intro_metadata_entry 的全部 10 條指令（0x4E4B9-0x4E4D0），與提出者所寫相同：回傳 0x6238D + 0x1F ×（參數 − 1），是一筆 31 byte 記錄的位址。
- get_xrefs_to：0x6238D 只有 0x4E4C7 一筆（DATA，取址），全程式沒有對這張表的寫入；0x4E4B9 有 0x2CD1C、0x2CF85、0x2D0AC、0x2E367、0x2FC9F、0x303BC、0x30749 七筆呼叫。
- 七個呼叫點前一條都是 `PUSH dword ptr [0x53C03]`（`data_fd2_chapter_current_chapter_id`）；之後：
  - 0x2CD24 `MOV [0x54137],EAX` 存進 `data_fd2_chapter_intro_active_metadata_entry_ptr`，0x2CD29 `MOV BL,[EAX]` 讀 +0。
  - 0x2CF8D、0x2D0B4、0x2E36F、0x2FCA7、0x30751 都是 `MOV AL,[EAX]` 讀 +0（`category`）存到堆疊。
  - 0x303C4 `MOV [0x54137],EAX`，之後不再用 EAX 的值（0x303CE 重新載入 EAX）。
  回傳值只當成一筆 `chapter_intro_metadata_entry` 的位址使用，宣告成 `const chapter_intro_metadata_entry *` 是正確的表達。
- 參數的值域：0x25ED6 `MOV dword ptr [0x53C03],0`（新遊戲），0x231F2 `INC dword ptr [0x53C03]`（章節結束）；`enum chapter_id` 的 `CH02 = 0x01`，所以 `chapter_id - CH02` 與 asm 的 `DEC EAX` 相同，第 0 筆屬於 CH02 前的城鎮，與 header 第 348-353 行的區塊註解一致。`/* enum chapter_id */` 標在 `int` 上，與 `src/include/field.h` 第 175 行、`src/include/rsrc.h` 第 242 行的寫法相同。
- 測試名稱 test_chapter_intro_ch1／ch5 傳入的是章節 ID 1、5（CH02、CH06），改名成 ch02／ch06 與 `enum chapter_id` 一致。

判斷：

- 表沒有寫入，維持 const，C 版不再以轉型去掉 const。指標寬度不變，轉型刪除與 `->category` 存取 +0 不產生不同的指令；對機器碼的影響由單位在 worktree 以關卡確認。
- 七個呼叫者所在的單位都沒有進行中的 worktree（`git worktree list`），一兩行的轉型刪除不會衝突，所以授權提出的單位一併改。
- 提出者漏列、審核者補上的一處：`src/table/chtab3.c` 第 36-50 行 `data_fd2_chapter_intro_metadata_table` 的區塊註解「Every consumer reads through byte/char casts」在改動後不再成立（存取函式回傳有型別的記錄指標，只剩 fd2_load_chapter_shop_item_ids 經 `data_fd2_chapter_intro_active_metadata_entry_ptr` 逐 byte 讀商店陣列）。這段是資料物件的註解、不屬於任何函式；它在 src/，改了要建置並走關卡，所以授權提出的單位在同一個 worktree 改成上述說法。
- Ghidra：struct 與全域型別都不變，不必建型別。函式的回傳型別與參數型別由這個單位的 Ghidra 對齊依 src/ 寫入。審核者沒有改 Ghidra。

**通過。**

## 套用的分工

header 單獨改會讓主線建置不過（table.c 的定義仍回傳 `uint8 *`，與原型衝突），連帶的 `.c` 改動屬於 src/，要在 worktree 走關卡。所以審核者在主線只寫這份請求紀錄，沒有改 src/、沒有改 Ghidra。

由單位 fd2_get_chapter_intro_metadata_entry 的改寫者在 worktree 放進改寫的 commit 的：

1. `src/include/table.h` 第 457 行：`const chapter_intro_metadata_entry *fd2_get_chapter_intro_metadata_entry(int /* enum chapter_id */ chapter_id);`（`#pragma aux` 行不變）。
2. `src/table/table.c`：C 版回傳 `&data_fd2_chapter_intro_metadata_table[chapter_id - CH02]`；組語版 `fd2_get_chapter_intro_metadata_entry_body` 的宣告與外層定義用同一個回傳型別；標頭註解「1-based chapter_id」改成以 `enum chapter_id` 的值為參數、第 0 筆屬於 CH02。
3. 七個呼叫點拿掉 `(const chapter_intro_metadata_entry *)` 轉型：`src/field/chtrans.c` 第 410、575 行，`src/gfx/rndmenu.c` 第 169-170 行，`src/save/save.c` 第 571 行，`src/ui_menu/chintro.c` 第 127-129、303-304、451-452 行；`src/field/chtrans.c` 第 730 行「the byte array returned by」改成「the entry returned by」。
4. `src/table/chtab3.c` 第 36-50 行：見「審核結果」補上的一處。
5. `tests/table/table.c` 第 136-150 行：結果與期望值用 `const chapter_intro_metadata_entry *` 比較，期望值分別是表起點與起點加 `4 * 0x1F` byte；兩個測試改名成 test_chapter_intro_ch02、test_chapter_intro_ch06（含第 264-265 行的 RUN_TEST），單元測試照 `unit_scope.py check ... --run` 執行。
6. 改完照常建置並走關卡（fndiff、asm_align、code_compare 等），預期 FD2.EXE 不變；rollcall、`transcribe.py --complete --settled`、`renames.py` 結束碼都要是 0。

不改的：`tools/src_refine/data/`、`tools/data_emit/data/` 下的 json 是先前階段的產出紀錄；`ghidra_snapshot/` 隨 Ghidra。
