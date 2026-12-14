# 28：fd2_chapter_event_handler_3d__ch26_wode_recruit 改名 fd2_chapter_event_handler_3d__ch26_ward_recruit

## 提議寫法

- 函式 `fd2_chapter_event_handler_3d__ch26_wode_recruit`（0x356B7）改成 `fd2_chapter_event_handler_3d__ch26_ward_recruit`，原型不變：`void fd2_chapter_event_handler_3d__ch26_ward_recruit(int stepping_char_id);`（宣告在 src/include/field.h，定義在 src/field/chevt2.c，分派表項在 src/table/btltab.c）。
- 以 `tools/rewrite_run/rename.py` 轉錄到 src/、紀錄（functions/、classify/ 的檔名與 data/ 的說明文字）、`classify/fd2_chapter_26_end.tsv`，並同步改 Ghidra 的函式名；知識庫 `chapters/chapter_26.md`、`program_info/field.md` 是否一併更新由審核者決定。

## 理由與 asm 位址（提出者）

- 0x357EE `PUSH 0x1F`、0x357F0 `CALL 0x112A5`（`fd2_init_runtime_char_from_base_growth`）：加入隊伍的是角色 0x1F。
- `assets/proper_nouns.md` 角色表 0x1F 是「渥德 / `WARD`」，「既有寫法」欄正是列出這個函式的 wode（`src: wode (fd2_ch26 handler)`），判定為西方原名；src 已有 `CHAR_WARD`（common.h）與 `FDOTHER_WARD_JOIN_ANIM`（rsrc.h）。識別字中的專有名詞照 `assets/proper_nouns.md`，函式名應寫成 ward。
- 資料物件紀錄 `param_fd2_load_dat_resource.md` 的「交出的事項」已點名這個函式名的 wode 應為 ward（0x35790）。
- 名稱中的 3d、ch26 已核對：唯一引用是分派表項 0x51C85（0x51B91 + 0x3D×4）；FDFIELD.DAT 第 26 章（chapter_id 25，FDFIELD entry 76）的 step_events[2] 是 consequence 0x3D、event_type 1。
- recruit 與 asm 相符：0x3574D-0x35752 呼叫 `fd2_remove_inventory_slot_at` 交出道具 0xD0（0x356F4 `PUSH 0xD0` 給 `fd2_find_inventory_slot_with_item`），0x357EE-0x357F0 加入角色 0x1F。

## 相關的 key

- `classify/fd2_chapter_event_handler_3d__ch26_wode_recruit.tsv` 的 I:000357ee:0（`CHAR_WARD`）、I:00035790:0（`FDOTHER_WARD_JOIN_ANIM`）、I:000356f4:0（`ITEM_CONTROL_CORE`）。
- `data/param_fd2_load_dat_resource.md` 的「交出的事項」最後一則。

## 提出者

單位 fd2_chapter_event_handler_3d__ch26_wode_recruit 的改寫者（第 36 張）。單位內的可讀性改寫、標頭與註解，以及後續事項第 417 則（chend2.c 中 `fd2_chapter_26_end` 的註解），在改名之後由該單位處理，不在請求範圍內。

## 狀態

通過，採用提議的名稱 `fd2_chapter_event_handler_3d__ch26_ward_recruit`。審核者：詞彙補充請求審核 agent（Ghidra 對齊佇列）。

## 審核結果

審核者獨立讀了 0x356B7-0x35821 的全部指令，以及 0x356B7 的引用。

| 位址 | 內容 |
| --- | --- |
| 0x356B7-0x356C2 | `__CHK(0x30)`，保存 EBX、ESI |
| 0x356C3-0x356CD | 讀 [0x53AD5] 指向的旗標陣列第 0xC 項，不是 0 就直接結束（0x3581F） |
| 0x356D3-0x356F1 | 第 1 個參數 ×0x50 索引角色表，取 +0x7 的頭像編號，呼叫 0x1956B（`fd2_dialog_open_speaker_portrait`） |
| 0x356F4-0x35708 | `fd2_find_inventory_slot_with_item(參數, 0xD0)`，結果不是 −1 跳到 0x3574D |
| 0x3570A-0x3574C | 找不到道具：顯示第 2 頁、關閉對話框後結束 |
| 0x3574D-0x35752 | `fd2_remove_inventory_slot_at(參數, 欄位)`：交出道具 0xD0 |
| 0x3575A-0x3578B | 顯示第 3 頁，關閉對話框 |
| 0x35790-0x357D3 | `fd2_load_dat_resource` 載入 FDOTHER.DAT 0x2D，0x3B 張逐張畫出後釋放 |
| 0x357D6-0x357DB | 旗標陣列第 0xC 項寫成 1 |
| 0x357E4-0x357F0 | 出場群組 1 進場（0x10B4E），`fd2_init_runtime_char_from_base_growth(0x1F)` |
| 0x357F8-0x3581C | 顯示第 4 頁 |

- get_xrefs_to 0x356B7 只有 0x51C85（DATA），即分派表 0x51B91 的第 0x3D 項；名稱中的 3d 與 recruit 都成立。章號 ch26 不在這次改名範圍內，名稱沿用。
- 加入的角色是 0x1F。`assets/proper_nouns.md` 中 0x1F 渥德的識別字是 `WARD`，src/ 的 `CHAR_WARD`（common.h）、`FDOTHER_WARD_JOIN_ANIM`（rsrc.h）都已照它寫；函式名的 wode 是那張表「既有寫法」欄列出的待修正寫法。

判斷：函式名中的人名依專有名詞對照表改成 ward，其餘部分不變。改名通過，原型不變（`void __cdecl(int)`）。

套用：

- 名稱以 `tools/rewrite_run/rename.py` 轉錄到 src/（chevt2.c、field.h、btltab.c）、紀錄（本函式的 classify/、functions/ 檔名一併改；`classify/fd2_chapter_26_end.tsv` 與 data/ 的七份說明文字）、改名紀錄，以及 Ghidra 的函式名（0x356B7）。
- rename.py 不處理而由審核者改的：
  - `tools/compiler_id/data/nearer_wcc.tsv`：判斷者紀錄，`explain.py --nearer a --rollcall` 以目前的函式名點名，改成新名。
  - `rebuild_info/records/data/param_fd2_load_dat_resource.md`「交出的事項」最後一則改成已由本則完成。
  - `assets/proper_nouns.md`：0x1F 的「既有寫法」欄已沒有待修正的寫法，改 `tools/proper_noun_inventory/data/proper_nouns.tsv` 清空該欄後以該工具重新產生（機械點名通過，只有這一列不同）。
  - 知識庫：`chapters/chapter_26.md`、`program_info/field.md` 改成新名。
- 不改的：`tools/code_emit/data/`、`tools/src_refine/data/` 下的 json、`.scratch/src-ghidra-refine-run/` 下的清單是先前階段的產出紀錄，與第 4、12、13、23、26 則相同不改；請求第 23 則提到舊名的那一行是當時的紀錄，不改。`ghidra_snapshot/` 由匯出更新（plate 中的說法留給單位的 Ghidra 對齊）。
- 關卡：建置零警告（含組語逐條比對）；`hash_check.py`（byte-identical）與 `eqcheck.py`（PASS[STRICT]）顯示 FD2.EXE 與 baseline 逐 byte 相同，baseline 不必更新；`tools/proper_noun_occurrences` 的測試與 `nearer_wcc.tsv` 的格式測試通過；`rollcall.py --overlap --transcribed`、`data_rollcall.py --complete` 都是 failures 0；Ghidra 沒有 error bookmark，0x356B7 的原型不變，快照只有 functions.txt 一列的函式名不同。

## 意義被推翻而受影響的函式

無。只是人名的拼法跟上專有名詞對照表，行為的理解沒有改變；`fd2_chapter_26_end` 等其他單位的紀錄只以函式名提到本函式，由改名轉錄跟上。
