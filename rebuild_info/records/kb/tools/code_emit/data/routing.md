# tools/code_emit/data/routing.md

判斷者：agent
commit：f5dbb7afd

## L3-9 5:757bd55684ba

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| routing.json 是寫出 src/ 時的對照，只當歷史紀錄，不隨 src/ 更新 | commit 4e1c71c51；commit 15c78bfcd；repo tools/code_emit/data/routing.json | 修改 | 原寫它是唯一的真相來源、由寫出流程直接維護。流程的腳本已經刪除，逐筆與 src/ 比對後有幾十筆是舊名 |
| 現況在 src/ 搜尋函式名、看 src_map.md 與各檔的註解 | repo rebuild_info/src_map.md；src src/battle/btl_aitg.c:1-20 | 修改 | 原來在本文件逐檔列出內容與函式數，許多名稱已不存在；資料夾與檔案的清單以 src_map.md 為正本，內容以 src/ 為準 |

## L13-23 10:b2271459502c

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 鍵是 8 位小寫十六進位位址 | repo tools/code_emit/data/routing.json；run `python -c` 讀出全部的鍵，長度都是 8、都是小寫 | 保留 | |
| name、target、phase、done、reviewed 的意義；done 與 reviewed 全部是 true | repo tools/code_emit/data/routing.json；commit 4e1c71c51；run `python -c` 統計全部項目，phase 是 1 到 7 | 修改 | 原來只提到 done 與 reviewed，沒有說明 phase |
| asm 欄位沒有逐筆更新，不能當核對的證據 | commit 4e1c71c51；run `python -c` 比較最初版本與現況，流程結束時多數項目仍是 false，而 reviewed 全部是 true | 修改 | 原來沒有說明這個欄位；當時的 mkroute.py 稱它是已檢視組合語言的狀態，標 true 的也有許多編譯器產生的函式 |
| skip、skip_reason 只有部分不寫出的項目有 | repo tools/code_emit/data/routing.json；run `python -c` 列出 target 是特別值的 9 筆，其中 0x114FB 與 0x17EE8 沒有 skip | 修改 | 原寫每一筆都標 skip |
| review_note 是退回重新檢查的理由，後來都已檢查完 | repo tools/code_emit/data/routing.json；run `python -c` 列出有 review_note 的 9 筆，reviewed 都是 true | 修改 | 原來沒有說明 |

## L25-29 4:455a35b6954b

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 查一個位址的指令 | run 文件上的指令，印出 fd2_wait_for_action_target_input 與 input/input.c | 修改 | 原指令沒有指定編碼，在中文 Windows 上會以 cp950 讀檔；原來有兩段相同用途的範例，留一段 |

## L33-40 7:0c2b2b0a8596

commit：0fe6adac5

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 除改名外，差異只有這幾種 | run 自寫腳本以位址把 routing.json 每一筆對到 Ghidra 現在的名稱，再對到 src/ 定義它的檔案，src/ 的函式全部對得到，其餘項目都在表中 | 修改 | 原寫是完整而現行的對照 |
| 8 筆共用結尾不在 src/ | repo tools/code_emit/data/routing.json；repo rebuild_info/equivalence/watcom_abi.md:179-192 | 修改 | 原來統計表把同一種目標寫成兩列（6 筆與 8 筆），noop.c 又寫成 0 筆與 1 筆 |
| 0x21190、0x22BB7、0x35318、0x35C15 也是共用結尾，src/ 沒有它們 | ghidra 0x21190 fd2_composite_then_animate_floating_damage；ghidra 0x22BB7 fd2_composite_battle_frame_zero；ghidra 0x35318 fd2_wrap_cinematic_place_spawn_group_with_white_flash；ghidra 0x35C15 fd2_set_battle_anim_phase_to_1；run 在 src/ 搜尋四個名稱的定義，沒有結果 | 修改 | 原寫其中 0x35318 在 field/chevt2.c、0x35C15 在 battle/btl_init.c、另兩個在 gfx/rndscene.c |
| 5 筆 `<vendor:crt>` 是程式庫的函式 | ghidra 0x36DE3 __null_int23_exit；ghidra 0x3D26E crt_fpe_default_handler；ghidra 0x4CBCE crt_fpu_state_noop；ghidra 0x4D340 __matherr；ghidra 0x4D8EA matherr；repo tools/code_emit/data/routing.json；repo rebuild_info/crt/symbol_inventory.md | 修改 | 原來只有 0x4CBCE；其餘四個已從 `src/crt/crt.c` 刪除 |
| fd2_blit_indexed_sprite 在 anicine.c 與搬移的理由 | src src/anim/anicine.c:679-715 fd2_blit_indexed_sprite；ghidra 0x2935B fd2_blit_indexed_sprite；commit eea681082 | 修改 | 原寫在 gfx/blitspr.c |

## L42-42 1:5c563af617b2

commit：0fe6adac5

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 共用結尾的清單、結構與進入者 | repo rebuild_info/equivalence/watcom_abi.md | 改成連結 | 原來逐一重述六個片段的指令與進入者，而且漏了順序落入的進入者（例如 0x11011 寫成只有一個進入者） |

## L46-57 11:199f45ad8e50

commit：f8e8814ff

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| fd2_apply_use_effect_dispatch 的位置與作用 | src src/spell/spelleff.c:39-45 fd2_apply_use_effect_dispatch；ghidra 0x20C6F-0x21081 fd2_apply_use_effect_dispatch | 修改 | 原寫所有情形都交給法術函式；效果代碼 0x0B、0x14、0x18 在本函式內逐一套用傷害或治療 |
| fd2_render_mini_char_status_panel_by_team 的位置與作用 | src src/battle/battle.c:634-651 fd2_render_mini_char_status_panel_by_team；src src/gfx/rndstat.c:619 fd2_render_mini_char_status_panel；ghidra 0x2A289-0x2A2E7 fd2_render_mini_char_status_panel_by_team | 修改 | 原寫是受擊閃爍的貼圖；它呼叫 0x18C6D 畫小型狀態面板，沒有閃爍 |
| fd2_compute_equipped_stats_with_item_preview 的位置、作用與唯一的呼叫者 | src src/ui_menu/status.c:28-35 fd2_compute_equipped_stats_with_item_preview；ghidra 0x2EFB7-0x2F0AB fd2_compute_equipped_stats_with_item_preview；ghidra 0x2EC42 fd2_render_party_roster_with_item_stat_preview | 保留 | |
| fd2_battle_reset_tile_transient_state 的位置與作用 | src src/save/save.c:281-287 fd2_battle_reset_tile_transient_state；ghidra 0x4DBFC-0x4DC33 fd2_battle_reset_tile_transient_state；ghidra 0x4DBD8 fd2_save_crypt_buffer | 修改 | 原寫它屬於存檔資料的處理流程；它清除戰場格子的標記，呼叫者大多是戰鬥與選單 |
| 淡入與淡出改寫調色盤，在 palette.c | src src/gfx/palette.c:527-561 fd2_play_palette_fade_in；ghidra 0x1F525-0x1F557 fd2_play_palette_fade_in；ghidra 0x1F882-0x1F88F fd2_play_palette_fade_to_black | 保留 | |
| fd2_mark_tile_unit_adjacent 的位置、作用與唯一的呼叫者 | src src/battle/btl_aitg.c:344-381 fd2_mark_tile_unit_adjacent；ghidra 0x146A7-0x146D0 fd2_mark_tile_unit_adjacent；ghidra 0x14642 fd2_mark_unit_and_adjacent_tiles | 修改 | 名稱改成現在的名稱；原來夾有先前誤判的經過 |
| 兩個對話函式是章節事件函式共用的尾段 | src src/field/chevt1.c:1085-1089 fd2_show_dialog_page_3；src src/field/chevt1.c:1439-1444 fd2_spawn_group_1_and_show_dialog_page_1；ghidra 0x3483F fd2_chapter_event_handler_16__ch6_reinforcement；ghidra 0x34BE2 fd2_chapter_event_handler_20__ch10_ally_spawn；ghidra 0x34D6D fd2_chapter_event_handler_05__ch13_reinforcement | 修改 | 名稱改成現在的名稱 |
| fd2_cinematic_place_spawn_group_with_white_flash 的位置、作用與呼叫者 | src src/field/chevt2.c:267-284 fd2_cinematic_place_spawn_group_with_white_flash；ghidra 0x35822-0x35893 fd2_cinematic_place_spawn_group_with_white_flash；ghidra 0x33D95 fd2_chapter_28_init；ghidra 0x33E16 fd2_chapter_29_init | 修改 | 原寫呼叫者全部是章節事件函式；第 28、29 章的開場函式也呼叫它 |

## 刪除

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 修正 routing 的四個步驟（改 target、執行 next_batch.py、搬移程式、更新計數） | commit 15c78bfcd | 刪除 | 寫出流程已結束，next_batch.py 已刪除 |
| 逐檔的內容分類與函式數、依名稱樣式決定目標的規則、逐檔統計表 | run 自寫腳本比對 routing.json 與 src/，多處名稱與筆數不符 | 刪除 | 是規劃用的資料，數字彼此矛盾；現況看 src/，每一筆的對照在 routing.json |
| 大的系統切成每檔約 1000 行以內 | run `wc -l` 量 src/ 的 .c 檔，超過 1000 行的有二十多個 | 刪除 | 現在的檔案不符合這個上限，也沒有工具檢查它 |
| fd2_game_main_loop、fd2_load_save_and_init_engine、fd2_slide_panel_*、fd2_delay_400ms、fd2_read_tile_attribute_at_pos、DLLLOAD.C 模組的歸檔理由 | repo rebuild_info/src_map.md；repo tools/code_emit/data/routing.json | 刪除 | 位置與名稱相符，不需要另外說明；DLLLOAD.C 模組的說明在 src_map.md |
