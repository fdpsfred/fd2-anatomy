# 23：fd2_close_status_screen_with_slide_out 改名 fd2_close_battle_dialog_with_slide_out

## 提議寫法

- 函式 `fd2_close_status_screen_with_slide_out`（0x196CB）改成 `fd2_close_battle_dialog_with_slide_out`，原型不變：`void fd2_close_battle_dialog_with_slide_out(void);`（宣告在 src/include/ui_menu.h，定義在 src/ui_menu/status.c）。備選名稱：`fd2_dialog_close_speaker_portrait`（與開啟端 `fd2_dialog_open_speaker_portrait` 成對）。

## 理由與 asm 位址（提出者）

- 開啟端是 `fd2_dialog_open_speaker_portrait`（0x1956B）：0x1957A-0x195AB 以 malloc(0xFA00) 配置 0x53C5B、0x53C5F、0x53C63 三個工作區，0x196A2-0x196C7 以 EBX*0xD+0x70（畫格 5 到 0）呼叫 `fd2_slide_panel_down_step`（0x1974C）把下方肖像對話框滑入。
- 0x196CB 用同一組 EBX*0xD+0x70（0x196E9、0x196EC，畫格 1 到 5）呼叫同一個 0x1974C 把它滑出，接著把 0x53C5F 以 memmove 寫回 0xA0000（0x1970E），依序 free 0x53C5B、0x53C5F、0x53C63（0x1971C、0x1972A、0x19738），最後呼叫 `fd2_composite_battle_frame(0)`（0x19742）。
- 0x196CB 的呼叫者共 10 個函式、24 個 call site，另有 0x35D03 的尾跳；這 10 個函式全都是 0x1956B 的呼叫者。
- 狀態畫面的開啟函式 `fd2_open_status_screen_with_slide_in`（0x17E0B）用另一套滑動（0x18409）。它的三個呼叫者 0x17AFC、0x1B948、0x1C010 都沒有呼叫 0x196CB。所以這個函式關閉的是戰場上的下方肖像對話框，不是狀態畫面。
- 新名與 `fd2_close_intro_dialog_with_slide_out`（0x2D31B，城鎮與章節開頭畫面關閉同一個對話框）對稱；用 battle 是因為它最後重繪戰場畫面。

## 相關的 key

- 函式名 fd2_close_status_screen_with_slide_out @ 0x196CB；宣告 src/include/ui_menu.h，定義 src/ui_menu/status.c；呼叫處在 src/battle/btl_turn.c、src/field/chevt2.c、src/life/main.c、src/ui_menu/menu.c、src/ui_menu/menufld.c；src/dialog/dialog.c 與 src/rsrc/rsrc.c 的註解。
- rebuild_info/records 的 functions/、classify/、review/、data/rest_ui_menu_status.md、rest_dialog_dialog.md、rest_ui_menu_menu.md；tests/wgd/blocks、tools/src_refine/data、tools/code_emit/data；Ghidra 0x196CB。

## 提出者

第 36 張的改寫者，單位 fd2_close_status_screen_with_slide_out（重看第 43 則）。

## 狀態

通過。審核者：詞彙補充請求審核 agent（Ghidra 對齊佇列）。

## 審核結果

審核者獨立讀了 0x196CB-0x1974B、0x1956B-0x196CA、0x2D31B-0x2D391 的全部指令，以及 0x196CB、0x1956B、0x17E0B 的引用。

| 位址 | 內容 |
| --- | --- |
| 0x196CB-0x196D6 | `__CHK(0x14)`，保存 EBX，EBX = 1 |
| 0x196DD-0x196FC | EBX 從 1 到 5：推入 [0x53C63]、[0x53C5B]、EBX*0xD+0x70，呼叫 0x1974C（`fd2_slide_panel_down_step`） |
| 0x196FE-0x1970E | memmove(0xA0000, [0x53C5F], 0xFA00)：把開啟前存下的整個畫面寫回 VGA |
| 0x19716-0x19738 | 依序 free [0x53C5B]、[0x53C5F]、[0x53C63] |
| 0x19740-0x19742 | 呼叫 0x11CAC `fd2_composite_battle_frame(0)` |

- 開啟端 0x1956B：0x1957A-0x195AB 三次 malloc(0xFA00) 存進 0x53C5B、0x53C5F、0x53C63；0x195B0-0x195C0 把 0xA0000 複製到 [0x53C5F]（與 0x1970E 的寫回相對）；0x1969A 把肖像畫進 [0x53C63]；0x196A2-0x196C7 EBX 從 5 遞減到 0，以同樣三個引數呼叫 0x1974C。兩端共用三個工作區、同一個滑動步驟、相反的畫格順序，0x196CB 正是 0x1956B 的關閉端。
- 0x2D31B 與 0x196CB 的指令逐條相同，只差最後沒有呼叫 `fd2_composite_battle_frame`。這是同一個對話框在非戰場畫面的關閉端，已命名為 `fd2_close_intro_dialog_with_slide_out`。
- get_xrefs_to 0x196CB 共 25 筆，分屬 `fd2_field_command_menu_loop`、`fd2_handle_tile_event_interaction`、`fd2_field_menu_status_save_load_quit_dispatch`、`fd2_load_save_and_init_engine`、`fd2_tick_status_effects_and_show_messages`、`fd2_process_battle_drop_entries`、`fd2_process_xp_and_level_up_for_char`、`fd2_chapter_event_handler_3a__ch26_pickup`、`fd2_chapter_event_handler_3d__ch26_wode_recruit`、`fd2_chapter_event_handler_4b__ch29_yuni_endgame_trigger` 這 10 個函式（0x35D03 是其中 4b 的那一筆）；10 個都在 0x1956B 的呼叫者名單中，而且都在戰場流程內。
- 0x17E0B 的呼叫者只有 `fd2_open_char_status_screen`、`fd2_inventory_selection_modal_dispatch`、`fd2_equip_unequip_inventory_menu`，沒有一個在 0x196CB 的引用中；本函式也不碰狀態畫面的任何資料。現名的「status_screen」沒有依據。

結論：

- 本函式滑出並關閉戰場上的下方肖像對話框，再重繪戰場畫面。採用 `fd2_close_battle_dialog_with_slide_out`：與已有的 `fd2_close_intro_dialog_with_slide_out` 對稱，battle 正好標出兩者唯一的差別（最後重繪戰場）。備選 `fd2_dialog_close_speaker_portrait` 與開啟端成對，但開啟端由戰場與非戰場共用、關閉端分成兩個，用它就要再區分兩個關閉端，不採用。
- 原型不變（沒有參數、沒有回傳值、`__cdecl`）。

套用：

- 名稱以 `tools/rewrite_run/rename.py` 轉錄到 src/、tests/、紀錄（本函式的 functions/、review/ 檔名一併改；呼叫者的紀錄與 data/ 的說明文字）、區塊涵蓋名單（tests/wgd/blocks）、改名紀錄，以及 Ghidra 的函式名（0x196CB）。
- 函式自己的標頭註解、呼叫端註解與 Ghidra plate 由單位 fd2_close_status_screen_with_slide_out（單位名稱不跟著改）在改寫與 Ghidra 對齊時處理。
- 關卡：建置零警告（含組語逐條比對）；`hash_check.py`（byte-identical）與 `eqcheck.py`（PASS[STRICT]）顯示 FD2.EXE 與 baseline 逐 byte 相同，baseline 不必更新；`rollcall.py --overlap --transcribed`、`data_rollcall.py --complete` 都是 failures 0，`transcribe.py --complete --settled` 與 `renames.py` 在 commit 後執行通過；Ghidra 沒有 error bookmark，快照只有 functions.txt 一列的函式名不同。

## 意義被推翻而受影響的函式

無。src/ 的程式本體一直照 asm 寫成滑出、寫回、釋放、重繪戰場，行為的理解沒有改變，只是名稱跟上；已改寫的呼叫者不必重看。
