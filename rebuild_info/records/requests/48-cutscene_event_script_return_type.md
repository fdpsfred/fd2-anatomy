# 48：fd2_get_cutscene_event_script 的原型改成 `const uint8 *fd2_get_cutscene_event_script(int event_id)`

## 提議寫法

1. `src/include/table.h` 第 469 行的原型改成 `const uint8 *fd2_get_cutscene_event_script(int event_id);`。第 470 行的 `#pragma aux fd2_get_cutscene_event_script modify [eax ebx ecx edx];` 不變。
2. 連帶的改動，由提出的單位在 worktree 做：
   - `src/table/table.c` 的兩份實作。C 版寫成 `return data_fd2_chapter_cutscene_event_script_ptr_table_106[event_id];`，不再用 `(uint8 *)` 轉型去掉 const。組語版 `fd2_get_cutscene_event_script_body` 的宣告與外層定義改用同一個回傳型別。
   - `src/field/chtrans.c` 第 52-53 行，fd2_cutscene_event_trigger 的區域變數 `script` 與 `cursor` 改成 `const uint8 *`。
   - `tests/table/table.c` 第 220-221 行的 `first`、`result` 改成 `const uint8 *`。
   - 改完照常建置並走關卡。預期 FD2.EXE 不變。

## 理由與 asm 位址（提出者）

- 本體 0x4E7F8-0x4E808 共 7 條指令：PUSH EBP、MOV EBP,ESP、0x4E7FB MOV EAX,[EBP+8]、0x4E7FE SHL EAX,2、0x4E801 MOV EAX,[EAX+0x627D8]、POP EBP、RET。回傳值是 `data_fd2_chapter_cutscene_event_script_ptr_table_106` 第 event_id 項存的指標，指向 0x62980 起的過場腳本 byte 串。
- 指標表在 src/ 宣告成 `const uint8 *const [106]`（table.h 第 437 行），指向的腳本資料也是 const。資料物件紀錄 `object3_00060000.md` 第 283 行記載原版全程式對指標表只有 0x4E801 一處讀取。現在的原型回傳 `uint8 *`，table.c 必須以轉型去掉 const。
- 唯一的呼叫者 fd2_cutscene_event_trigger 對回傳值只讀不寫。同族的 fd2_get_attack_anim_pattern_for_weapon（請求 43）與 fd2_get_chapter_intro_metadata_entry（請求 46）已以相同理由改成 const 回傳型別。
- 指標寬度不變，加上 const 與拿掉轉型都不產生指令。

## 相關的 key

- 函式 fd2_get_cutscene_event_script @ 0x4E7F8（S:0004e7fb:R、I:0004e7fe:1、M:0004e801:R）
- 全域 `data_fd2_chapter_cutscene_event_script_ptr_table_106` @ 0x627D8；資料物件紀錄 `object3_00060000.md`、`object3_00062980.md`
- 呼叫者 fd2_cutscene_event_trigger @ 0x1366A（`src/field/chtrans.c`）

## 提出者

單位 fd2_get_cutscene_event_script 的改寫者（第 63 張），worktree 分支 rewrite/fd2_get_cutscene_event_script，HEAD 60bf0963e。

## 狀態

通過。審核者：詞彙補充請求審核 agent（Ghidra 對齊佇列）。header 與 src/ 的改動都由提出的單位在它的 worktree 做，不在主線先改（理由見「套用的分工」）。沒有遊戲函式改名（`rename.py` 沒有執行）。沒有意義被推翻：回傳的仍是同一個腳本指標，參數與索引方式不變，只把型別寫成它實際指向的唯讀資料。

## 審核結果

審核者獨立讀了下列 asm：

- fd2_get_cutscene_event_script 的全部 7 條指令（0x4E7F8-0x4E808），與提出者所寫相同：回傳 0x627D8 + 4 × 參數處的 dword。
- get_xrefs_to：0x627D8 只有 0x4E801 一筆（DATA，讀取），全程式沒有對指標表的寫入；0x4E7F8 只有 0x1367F 一筆呼叫（fd2_cutscene_event_trigger）。
- fd2_cutscene_event_trigger 對回傳值的使用（0x1366A 起全函式讀過）：0x13687 `MOV DL,[EAX]` 讀第 0 byte，0x13692 `LEA EBP,[EAX+1]` 把游標放進 EBP；之後 EBP 只出現在 0x1369A `MOV DL,[EBP]`、0x136A1 `MOV DL,[EBP+1]`、0x136A7 `ADD EBP,2`、0x13844 `MOV AL,[EBP]`、0x1384B `MOV AL,[EBP+1]`、0x13857 `ADD EBP,2`，全是讀取與游標前進。函式內的寫入（0x1373F、0x137E6、0x1389A、0x138A2、0x1393C、0x13945、0x13949、0x1394C、0x13985）的位址都由 `[0x53A45]`（runtime_char 陣列）算出，不經過腳本指標；游標也沒有傳給任何被呼叫的函式。所以 `script` 與 `cursor` 宣告成 `const uint8 *` 是正確的表達。
- 回傳值是 byte 串的起點，讀法由 `enum cutscene_script_layout`（`src/include/field.h`）描述，沒有對應的 struct，維持 `uint8` 元素型別。

判斷：

- 指標表與腳本資料都沒有寫入，維持 const，C 版不再以轉型去掉 const。指標寬度不變，型別修飾不產生不同的指令；對機器碼的影響由單位在 worktree 以關卡確認。
- 呼叫者 fd2_cutscene_event_trigger 所在的單位沒有進行中的 worktree（`git worktree list`），兩個區域變數的型別修改不會衝突，所以授權提出的單位一併改。
- Ghidra：struct 與全域型別都不變，不必建型別。函式的回傳型別由這個單位的 Ghidra 對齊依 src/ 寫入。審核者沒有改 Ghidra。

**通過。**

## 套用的分工

header 單獨改會讓主線建置不過（table.c 的定義仍回傳 `uint8 *`，與原型衝突），連帶的 `.c` 改動屬於 src/，要在 worktree 走關卡。所以審核者在主線只寫這份請求紀錄，沒有改 src/、沒有改 Ghidra。

由單位 fd2_get_cutscene_event_script 的改寫者在 worktree 放進改寫的 commit 的：

1. `src/include/table.h` 第 469 行：`const uint8 *fd2_get_cutscene_event_script(int event_id);`（`#pragma aux` 行不變）。
2. `src/table/table.c`：C 版回傳 `data_fd2_chapter_cutscene_event_script_ptr_table_106[event_id]`，不轉型；組語版 `fd2_get_cutscene_event_script_body` 的宣告與外層定義用同一個回傳型別。
3. `src/field/chtrans.c` 第 52-53 行：fd2_cutscene_event_trigger 的 `script`、`cursor` 改成 `const uint8 *`。
4. `tests/table/table.c` 第 220-221 行：`first`、`result` 改成 `const uint8 *`，單元測試照 `unit_scope.py check ... --run` 執行。
5. 改完照常建置並走關卡（fndiff、asm_align、code_compare 等），預期 FD2.EXE 不變；rollcall、`transcribe.py --complete --settled`、`renames.py` 結束碼都要是 0。

不改的：`tools/src_refine/data/`、`tools/data_emit/data/` 下的 json 是先前階段的產出紀錄；`ghidra_snapshot/` 隨 Ghidra。
