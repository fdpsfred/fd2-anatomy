# 45：fd2_get_class_promotion_data_entry 的原型改成 `const class_promotion_data_entry *fd2_get_class_promotion_data_entry(int form_id)`

## 提議寫法

1. `src/include/table.h` 第 461 行：原型改成 `const class_promotion_data_entry *fd2_get_class_promotion_data_entry(int form_id);`，第 462 行的 `#pragma aux ... modify [eax ebx ecx edx]` 不變。`class_promotion_data_entry` 定義在同一個 header 的第 302-309 行，在原型之前，不必調整順序。
2. 連帶的改動，由提出的單位在 worktree 做：
   - `src/table/table.c` 的兩份實作，回傳型別與參數名稱跟著改。C 版寫成 `return &data_fd2_battle_class_promotion_data_table[form_id - PROMOTED_FORM_BASE];`，不再用 `(uint8 *)` 轉型去掉 const。組語版 `fd2_get_class_promotion_data_entry_body` 的宣告和外層定義用同一個回傳型別。
   - 三個呼叫者拿掉轉型：`src/gfx/rndmenu.c` 第 879 行（fd2_render_promote_candidates_grid）的 `(class_promotion_data_entry *)`，其區域變數 `promotion` 改宣告成 `const class_promotion_data_entry *`；`src/ui_menu/promote.c` 第 348 行（fd2_execute_class_promotion_with_dialog）的 `(const class_promotion_data_entry *)`；promote.c 第 560 行（fd2_run_class_promotion_menu_main）的 `*fd2_get_class_promotion_data_entry(target_form)` 改成 `fd2_get_class_promotion_data_entry(target_form)->job_id`。
   - `tests/table/table.c` 的 test_class_promotion 與 test_class_promotion_offset：結果和期望值改成同一個型別再比較。期望值仍照原版的位移寫，第 0x25 個形態是表起點加 `5 * 2` byte。
   - `src/table/btltab3.c` 第 358-377 行表的區塊註解：`target_class_id`、`0x34 (Lord)`、`returns &table[(class_id - 0x20)*2]`、「element type is uint8」等說法與 asm 不符，改成形態的說法與常數名。
   - `rebuild_info/records/data/enemy_data.md` 第 28 行（「## 設計」）說 table.c 仍以 `class_id` 稱呼轉職目標，要改成現在成立的說法。

## 理由與 asm 位址（提出者）

- 0x4E48D-0x4E4A1 依序是 `PUSH EBP`、`MOV EBP,ESP`、0x4E490 `MOV EAX,[EBP+8]`、0x4E493 `SUB EAX,0x20`、0x4E496 `SHL EAX,1`、0x4E498 `LEA EDX,[0x615FE]`、0x4E49E `ADD EAX,EDX`、`POP EBP`、`RET`。回傳值是 `data_fd2_battle_class_promotion_data_table`（`const class_promotion_data_entry[36]`，2 byte 一筆）中第（參數 − `PROMOTED_FORM_BASE`）筆的位址。
- 三個呼叫者都只把回傳值當成一筆 `class_promotion_data_entry` 讀：0x31571 讀 +0（`job_id`，寫進 `runtime_char.job_id`）、0x31128 讀 +0（`job_id` 加上職業名稱的文字頁）、0x31708 讀 +1（`mv_bonus`）。現在的 src/ 回傳 `uint8 *`，兩個呼叫者因此要轉型，而 table.c 用 `(uint8 *)` 去掉了表的 const。
- 參數是轉職後的形態（`runtime_char.form_id` 的值）。`consts_promotion.md`「後續事項」511 已定名 `class_id` → `form_id`，交給逐函式改寫。
- 表在全程式只有 0x4E498 這一處取址，沒有寫入，維持 const。指標寬度不變，轉型與成員存取都不產生指令，預期 FD2.EXE 不變。

## 相關的 key

- 函式 fd2_get_class_promotion_data_entry @ 0x4E48D（S:0004e490:R、I:0004e493:1、I:0004e496:1）
- 全域 `data_fd2_battle_class_promotion_data_table` @ 0x615FE；struct `class_promotion_data_entry`（`src/include/table.h`）
- 呼叫點：0x31107（fd2_render_promote_candidates_grid，M:00031128:R）、0x31569（fd2_run_class_promotion_menu_main，M:00031571:R）、0x31700（fd2_execute_class_promotion_with_dialog，M:00031708:R）
- `rebuild_info/records/data/consts_promotion.md`「後續事項」511 與「交出的事項」第 36 張；`object3_00060000.md`；`enemy_data.md`

## 提出者

單位 fd2_get_class_promotion_data_entry 的改寫者（第 63 張），worktree 分支 rewrite/fd2_get_class_promotion_data_entry，HEAD e75d2877。

## 狀態

通過。審核者：詞彙補充請求審核 agent（Ghidra 對齊佇列）。header 與 src/ 的改動都由提出的單位在它的 worktree 做，不在主線先改（理由見「套用的分工」）。沒有遊戲函式改名（`rename.py` 沒有執行）。參數名稱 `class_id` 的意義被推翻（它是轉職後的形態，不是職業），受影響的函式見最後一節。

## 審核結果

審核者獨立讀了下列 asm 與資料：

- fd2_get_class_promotion_data_entry 的全部 9 條指令（0x4E48D-0x4E4A1），與提出者所寫相同：回傳 0x615FE + 2 ×（參數 − 0x20），是一筆 2 byte 記錄的位址，不是讀出的值。
- get_xrefs_to：0x615FE 只有 0x4E498 一筆（DATA，取址）；0x4E48D 有 0x31107、0x31569、0x31700 三筆呼叫。全程式沒有對這張表的寫入。
- 三個呼叫點：
  - 0x310F8-0x31107：[0x5412F]（`data_fd2_ui_menu_scroll_offset`）+ ESI + 第 5 個參數，`MOVZX EAX,byte ptr [EAX]` 讀候選目標形態陣列的一個 byte 推入；0x3110C `ADD ESP,4`；0x31128 `MOVZX EAX,byte ptr [EAX]` 讀 +0、0x3112B `ADD EAX,0x96` 當職業名稱的文字頁。
  - 0x31565 `PUSH dword ptr [ESP+0x40]`、0x31569 CALL、0x31571 `MOV AL,[EAX]`、0x31573 `MOV [ESI+0x20],AL`（+0 寫進 `runtime_char.job_id`）；0x31576-0x3157A 把同一個 [ESP+0x40] 的低 byte 寫進 `[ESI+0x7]`（`runtime_char.form_id`）。所以參數是轉職後的形態，職業另由表的 +0 取得。
  - 0x316FB `MOVZX EAX,byte ptr [ESI+0x7]`（`form_id`）推入、0x31700 CALL、0x31708 `MOVZX EAX,byte ptr [EAX+1]` 讀 +1，非 0 時 0x31710 寫進 [0x53AE1] 當移動力增加的對話參數。
  三處都只讀回傳位址的 +0 或 +1，與 `class_promotion_data_entry`（`job_id` +0、`mv_bonus` +1，2 byte）完全相符，讀不到別筆記錄。
- read_memory 0x615FE 起 72 byte：第 20 筆（偏移 40，形態 0x34）是 `15 02`，職業 0x15 是 `JOB_SUMMONER`（召喚師）、移動力 +2，不是「Lord」；btltab3.c 註解中「0x34 (Lord)」與以 `target_class_id`、`class_id` 稱呼索引的說法都與 asm 不符。表的元素是 2 byte 的記錄（`MOV AL,[EAX]` 與 `MOVZX ...,[EAX+1]` 是讀記錄的兩個欄位），「element type is uint8」的說法也已與宣告 `const class_promotion_data_entry[36]` 不符。

判斷：

- 回傳值是指向一筆 `class_promotion_data_entry` 的指標，宣告成 `const class_promotion_data_entry *` 是型別的正確表達；表沒有寫入，維持 const，C 版不再以轉型去掉 const。
- 參數名稱 `form_id` 與 `consts_promotion.md`「後續事項」511 及 `PROMOTED_FORM_BASE` 的定義（`src/include/common.h` 的 `enum promotion_rule`）一致。
- 指標寬度不變，轉型與 `->job_id` 存取 +0 都不產生不同的指令；改動對機器碼的影響由單位在 worktree 以關卡確認。
- 三個呼叫者的單位都沒有進行中的 worktree（`git worktree list`），一兩行的轉型刪除不會衝突，所以授權提出的單位一併改。
- 提出者漏列、審核者補上的一處：`src/table/uitab.c` 第 87-91 行 `data_fd2_ui_per_basic_portrait_class_change_key_item_id_table` 的區塊註解寫「switches the target class from default portrait_id+0x20 to the alt portrait_id+0x32」「reads table[bPortrait_id] as the item to consume when the chosen class_id > 0x31」，是同一個舊說法（把轉職目標叫職業、把 `form_id` 叫頭像）。這段是資料物件的註解、不屬於任何函式；它在 src/，改了要建置並走關卡，所以授權提出的單位在同一個 worktree 一併改成形態的說法（索引是 `form_id`，0x317DE `MOVZX EBX,[ESI+0x7]`；目標形態是 `form_id + PROMOTED_FORM_BASE`／`form_id + PROMOTED_FORM_KEY_ITEM_BASE`；0x3151A-0x3151F 的條件是目標形態 `>= PROMOTED_FORM_KEY_ITEM_BASE`）。
- Ghidra：struct 沒有變，不必建型別；全域型別不變。函式的回傳型別與參數名稱由這個單位的 Ghidra 對齊依 src/ 寫入。審核者沒有改 Ghidra。

**通過。**

## 套用的分工

header 單獨改會讓主線建置不過（table.c 的定義仍回傳 `uint8 *`，與原型衝突），連帶的 `.c` 改動屬於 src/，要在 worktree 走關卡。所以審核者在主線只寫這份請求紀錄，並改正不屬於任何函式、不在 src/ 的 `tests/wgd/_index.md` 一處（見最後一節）；沒有改 src/、沒有改 Ghidra。

由單位 fd2_get_class_promotion_data_entry 的改寫者在 worktree 放進改寫的 commit 的：

1. `src/include/table.h` 第 461 行：`const class_promotion_data_entry *fd2_get_class_promotion_data_entry(int form_id);`（`#pragma aux` 行不變）。
2. `src/table/table.c`：C 版回傳 `&data_fd2_battle_class_promotion_data_table[form_id - PROMOTED_FORM_BASE]`、參數名 `form_id`；組語版 `fd2_get_class_promotion_data_entry_body` 的宣告與外層定義用同一個回傳型別；標頭註解的「class_id >= 0x20」「(class_id - 0x20) << 1」改成形態的說法。
3. `src/gfx/rndmenu.c`：第 823 行 `promotion` 改宣告成 `const class_promotion_data_entry *`，第 879 行拿掉轉型。
4. `src/ui_menu/promote.c`：第 348 行拿掉轉型；第 560 行改成 `fd2_get_class_promotion_data_entry(target_form)->job_id`。
5. `tests/table/table.c` 的 test_class_promotion 與 test_class_promotion_offset：結果與期望值用 `const class_promotion_data_entry *` 比較，期望值分別是 `&data_fd2_battle_class_promotion_data_table[0]` 與起點加 `5 * 2` byte（第 0x25 個形態），單元測試照 `unit_scope.py check ... --run` 執行。
6. `src/table/btltab3.c` 第 358-377 行的區塊註解：改成以轉職後的形態（`form_id`，範圍 `PROMOTED_FORM_BASE`～0x43）為索引、存取函式回傳 `&table[form_id - PROMOTED_FORM_BASE]`、元素是 `class_promotion_data_entry`；「0x34 (Lord)」改成形態 0x34 是固定路徑的目標形態（第 20 筆職業 0x15 `JOB_SUMMONER`）；「class 0x42/0x43」改成形態。
7. `src/table/uitab.c` 第 87-91 行：見「審核結果」補上的一處。
8. `rebuild_info/records/data/enemy_data.md` 第 28 行：刪掉「table.c 仍以 `class_id` 稱呼轉職目標」的說法，只留 `class_id` → `job_id` 的理由（與 `runtime_char.job_id` 同一個編號空間）；如要提轉職表，寫成「轉職目標是形態 `form_id`」。
9. 改完照常建置並走關卡（fndiff、asm_align、code_compare 等），預期 FD2.EXE 不變；rollcall、`transcribe.py --complete --settled`、`renames.py` 結束碼都要是 0。

不改的：`rebuild_info/records/data/consts_promotion.md` 的「後續事項」「交出的事項」「套用」是當時的交辦紀錄；`tools/src_refine/data/`、`tools/data_emit/data/` 下的 json 是先前階段的產出紀錄；`ghidra_snapshot/` 隨 Ghidra。

## 意義被推翻而受影響的函式

`class_id`（與 `target_class_id`、「target class」、「類別編號」、把 +0x07 叫頭像）稱呼轉職目標的說法被 asm 推翻：它是轉職後的形態 `form_id`（0x31576-0x3157A 寫進 +0x07；職業另由 0x31565-0x31573 查表取得）。審核者以 Grep 搜尋 src/、`rebuild_info/records/` 與知識庫中這些寫法，逐一讀過：

- 提出的單位在 worktree 改：`src/include/table.h` 第 461 行、`src/table/table.c` 第 103-112 行、`src/table/btltab3.c` 第 358-377 行、`src/table/uitab.c` 第 87-91 行、`rebuild_info/records/data/enemy_data.md` 第 28 行。
- 屬於別的函式、交給該單位（放進 redo，記進問題帳本）：
  - fd2_render_promote_candidates_grid：`rebuild_info/records/functions/fd2_render_promote_candidates_grid.md` 第 10 行「轉職目標類別編號 byte 陣列」，應是轉職目標形態的 byte 陣列（0x310F8-0x31107）。
  - fd2_play_class_promotion_cinematic：`src/anim/anispell.c` 第 255-262、287、316 行的 `target_class_id`、「target class id」「class_id」，`src/include/anim.h` 第 577 行原型的參數名，以及 `rebuild_info/records/functions/fd2_play_class_promotion_cinematic.md` 第 7 行「目標頭像 ID」：都應是目標形態 `target_form`（呼叫者 0x3154C-0x31551 推入的是 0x3157A 寫進 +0x07 的同一個 [ESP+0x40]）。
- 審核者在這次的 commit 改正：`tests/wgd/_index.md` 第 137-138 行把 `runtime_char` +0x07 叫「頭像」（轉職候選條件 0x317DE `MOVZX EBX,[ESI+0x7]`、0x317EB `CMP EBX,0x12`、0x317F0 `CMP EBX,0x7`；轉職後 0、9、4 變成 0x20、0x3B、0x24 是 `form_id` 加上 `PROMOTED_FORM_BASE`／`PROMOTED_FORM_KEY_ITEM_BASE`），改成形態 `form_id`。
- 知識庫（留給第 4 階段，已以 `problems.py report --scope kb` 記下）：`program_info/table.md` 第 56 行、`program_info/town_menu.md` 第 180 行、`assets/tables/class_promotion.md` 第 21 行。
