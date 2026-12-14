# 26：fd2_show_chapter_dialog_with_portrait_set_1 改名 fd2_spawn_group_1_and_show_dialog_page_1

## 提議寫法

把遊戲函式 `fd2_show_chapter_dialog_with_portrait_set_1`（0x34BE7）改名為 `fd2_spawn_group_1_and_show_dialog_page_1`。主線的 git grep 確認新名稱還沒有在任何地方出現。如果審核者偏好別的寫法，例如 `fd2_spawn_group_1_and_show_chapter_dialog_1`，由審核者決定；重點是去掉與 asm 矛盾的「portrait_set」。

- 改名以 rename.py 轉錄到 src/（src/field/chevt1.c、src/include/field.h）、tests/wgd/blocks/ch13_end_turn.txt、rebuild_info/records/（functions/、classify/ 的檔名與內文；data/param_fd2_load_chapter_portraits_and_dump_tmp.md、data/param_fd2_display_dialog_scene_4.md；review/ 中 26、2a、show_chapter_intro_text_dialog_mode_3 的紀錄），並同步改 Ghidra。
- 知識庫 chapters/chapter_13.md、program_info/field.md、rebuild_info/equivalence/watcom_abi.md 也提到這個名稱，由審核者決定是否一併更新。
- 單位內的註解改寫（把 portrait set 改成 spawn group，以及第 281、282 則後續事項）在改名之後由本單位處理，不在請求範圍內。

## 理由與 asm 位址（提出者）

- 本體 0x34BE7 `CALL __CHK`，接著 0x34BEC `PUSH 0x1`、0x34BEE `CALL 0x10B4E`（fd2_load_chapter_portraits_and_dump_tmp）、0x34BF3 `ADD ESP,4`。
- callee 在 0x10BE4 `MOVZX EAX,byte ptr [EAX+0x15]` 讀出場紀錄的 `char_spawn_record.spawn_group`，0x10BE8 `CMP EAX,EDI`、0x10BEA `JNZ` 只在相等時建立戰場角色。所以推入的 1 是「出場群組 1」，與頭像組無關。資料物件紀錄 param_fd2_load_chapter_portraits_and_dump_tmp.md（已審核通過）的「重大翻案」已經這樣判定，「交出的事項」也點名這個函式名稱是同樣的誤稱，改名交給第 36 張決定。
- 之後 0x34BF6-0x34C0F 推入 9 個參數：PUSH 1（眨眼旗標）、0x13、0x4A、0x4C、0xCD、0x140、0xA0000、1（頁編號），最後是 PUSH [0x53A79]（data_fd2_current_chapter_text_ptr）。0x34C15 `CALL 0x15F84`（fd2_display_dialog_scene）、0x34C1A `ADD ESP,0x24`、0x34C1D `RET`。第 2 個參數 1 是頁編號，callee 在 0x15FB9 用它索引文字開頭的 int16 位移表，所以顯示的是章節文字第 1 頁。
- 新名稱照實寫出兩個動作：出場群組 1 進場，然後顯示第 1 頁對話。
- 這個本體由 0x34BE2（fd2_chapter_event_handler_20__ch10_dialog，PUSH 0x28 後落入）與 0x34D6D（fd2_chapter_event_handler_05__ch13_thunk 的 JMP）進入。get_xrefs_to 0x34BE7 只有 0x34D6D。

## 相關的 key

- `rebuild_info/records/classify/fd2_show_chapter_dialog_with_portrait_set_1.tsv` 的 I:00034bec:0（出場群組 1），以及 I:00034bf6:0、I:00034bf8:0、I:00034bfa:0、I:00034bfc:0、I:00034bfe:0、I:00034c03:0、I:00034c08:0、I:00034c0d:0。
- `rebuild_info/records/data/param_fd2_load_chapter_portraits_and_dump_tmp.md` 的「重大翻案」與「交出的事項」。

## 提出者

單位 fd2_chapter_event_handler_20__ch10_dialog 的改寫者（第 36 張，順序 351/496）。

## 狀態

通過，採用提議的名稱 `fd2_spawn_group_1_and_show_dialog_page_1`。審核者：詞彙補充請求審核 agent（Ghidra 對齊佇列）。

## 審核結果

審核者獨立讀了 0x34BE2-0x34C1D 的全部指令、0x10B4E-0x10C15（`fd2_load_chapter_portraits_and_dump_tmp` 的參數與比較迴圈）、0x15F84-0x15FBF（`fd2_display_dialog_scene` 的開頭），以及 0x34BE7 的引用。

| 位址 | 內容 |
| --- | --- |
| 0x34BE2 | `PUSH 0x28`：handler_20 的 5 byte，之後直接落入 0x34BE7 |
| 0x34BE7 | `CALL 0x36CD7`（`__CHK`），消耗進入者推入的 0x28 |
| 0x34BEC-0x34BF3 | `PUSH 0x1`、`CALL 0x10B4E`、`ADD ESP,4` |
| 0x34BF6-0x34C0F | 由右到左推入 1、0x13、0x4A、0x4C、0xCD、0x140、0xA0000、1，最後 `PUSH dword ptr [0x53A79]` |
| 0x34C15-0x34C1D | `CALL 0x15F84`、`ADD ESP,0x24`、`RET` |

- 0x10B5B `MOV EDI,[ESP+0x10]`（保存 3 個暫存器之後的第 1 個參數）；迴圈 0x10BCC-0x10BF6 以 0x10BD4 `IMUL EAX,EBX,0x1A`、0x10BDF `ADD EAX,0x83` 走訪出場紀錄，0x10BE4 `MOVZX EAX,byte ptr [EAX+0x15]` 讀 `spawn_group`，0x10BE8 `CMP EAX,EDI`／0x10BEA `JNZ`，相等時 0x10BEE 呼叫 0x10C50 建立那個角色。推入的 1 是出場群組，函式內沒有任何與頭像組有關的選擇。
- 0x15F84 保存 4 個暫存器並 `SUB ESP,0x24`，0x15F95 `MOV ESI,[ESP+0x38]` 是第 1 個參數（文字指標），0x15FB5 `MOV EAX,[ESP+0x3C]` 是第 2 個參數，0x15FB9 `MOVSX EAX,word ptr [ESI+EAX*2]`、0x15FBD `ADD ESI,EAX` 以它查文字開頭的位移表。0x34C0D 推入的 1 就是第 2 個參數，所以顯示的是第 1 頁。
- get_xrefs_to 0x34BE7 只有 0x34D6D（handler_05 的 JMP，Ghidra 標為 UNCONDITIONAL_CALL）；0x34BE2 的落入沒有引用紀錄。

判斷：

- 現名的「portrait_set_1」與 0x10BE4-0x10BEA 矛盾，資料物件紀錄 `param_fd2_load_chapter_portraits_and_dump_tmp` 的「重大翻案」已經判定這個值是出場群組。改名通過。
- 採用 `fd2_spawn_group_1_and_show_dialog_page_1`：兩個動作依序寫出，「spawn group」與 `fd2_load_chapter_portraits_and_dump_tmp` 的參數名 `spawn_group`（`src/include/rsrc.h`）、`char_spawn_record.spawn_group` 一致；「dialog page」是 src/ 註解一向用來稱呼 `fd2_display_dialog_scene` 第 2 個參數的說法（例如 `fd2_animate_dialog_page_advance_collapse`）。備選 `fd2_spawn_group_1_and_show_chapter_dialog_1` 的「dialog_1」看不出 1 是頁編號，不採用。名稱不提「chapter」：文字指標是全域 `data_fd2_current_chapter_text_ptr`，函式本身不選擇章節。
- 原型不變（沒有參數、沒有回傳值、`__cdecl`）。

套用：

- 名稱以 `tools/rewrite_run/rename.py` 轉錄到 src/、tests/、紀錄（本函式的 classify/、functions/ 檔名一併改；呼叫者與共用尾段使用者的紀錄、data/ 的說明文字）、區塊涵蓋名單（tests/wgd/blocks）、改名紀錄，以及 Ghidra 的函式名（0x34BE7）。
- rename.py 不處理而由審核者改的：
  - `tools/compiler_id/data/no_probe.tsv`：判斷者紀錄，`noprobe.py rollcall` 以原版的函式名點名，改成新名。
  - `rebuild_info/records/data/param_fd2_load_chapter_portraits_and_dump_tmp.md`「交出的事項」：函式名已改（請求第 26 則），把「函式改名由第 36 張決定」改成已完成。
  - 知識庫：`chapters/chapter_13.md` 的事件表（同時把「race=1」改成出場群組 1）、`program_info/field.md`、`rebuild_info/equivalence/watcom_abi.md` 改成新名。
  - `tools/worklist/test_worklist.py` 的註解與 `tools/worklist/_index.md` 的例子改成新名。
- 不改的：`tools/code_emit/data/`、`tools/src_refine/data/` 下的 json 與 md、`.scratch/src-ghidra-refine-run/` 下的清單是先前階段的產出紀錄，與第 4、12、13、23 則相同不改；`ghidra_snapshot/` 由匯出更新（plate 中的舊名留給單位的 Ghidra 對齊）。
- 函式自己的標頭註解、呼叫端與共用尾段使用者標頭中「portrait set」的說法，以及 Ghidra plate，由單位 fd2_chapter_event_handler_20__ch10_dialog（單位名稱不跟著改）在改寫與 Ghidra 對齊時處理。
- 關卡：建置零警告（含組語逐條比對）；`hash_check.py`（byte-identical）與 `eqcheck.py`（PASS[STRICT]）顯示 FD2.EXE 與 baseline 逐 byte 相同，baseline 不必更新；`rollcall.py --overlap --transcribed`、`data_rollcall.py --complete`、`noprobe.py rollcall` 都是 failures 0，`transcribe.py --complete --settled` 與 `renames.py` 在 commit 後執行；Ghidra 沒有 error bookmark，0x34BE7 的原型不變（`void __cdecl(void)`），快照只有 functions.txt 一列的函式名不同。

## 意義被推翻而受影響的函式

- `fd2_show_chapter_intro_text_dialog_mode_3`（已改寫、已合併）：標頭 `src/field/chevt1.c` 的進入路徑說明寫 handler_16「after reloading portrait set 1」。0x10BE4-0x10BEA 證明那是出場群組 1 進場，不是頭像組。這個單位沒有 `fd2_load_chapter_portraits_and_dump_tmp` 的呼叫點，資料物件紀錄的「交出的事項」也沒有點名這一行，它的工作包不會帶到這個翻案，所以記進問題帳本要它重看。
- 已合併的 `fd2_chapter_event_handler_26__ch15_dialog`、`fd2_chapter_event_handler_2a__ch18_dialog` 只以函式名提到本函式，由改名轉錄跟上；26 的標頭已經寫成出場群組，不必重看。
