# tests/timing/composite_all_chars_overlay.md

判斷者：agent
commit：2fa59b897

## L3-3 1:61c59573b427

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 函式的檔案與位址，是時序敏感的一般 C 函式 | src src/gfx/rndscene.c:221-235 fd2_composite_all_chars_overlay；ghidra 0x127A9-0x127DF fd2_composite_all_chars_overlay；repo rebuild_info/records/functions/fd2_composite_all_chars_overlay.md | 保留 |  |
| 戰場畫面合成、行走、對話與選單、動畫重畫畫面時呼叫 | ghidra 0x11CAC fd2_composite_battle_frame；ghidra 0x12EAA fd2_walk_step_down；ghidra 0x1300D fd2_walk_step_left；ghidra 0x13185 fd2_walk_step_up；ghidra 0x13315 fd2_walk_step_right；ghidra 0x197E5 fd2_animate_dialog_page_advance_collapse；ghidra 0x19953 fd2_dialog_yes_no_prompt_loop；ghidra 0x17898 fd2_wait_input_with_dialog_repaint；ghidra 0x1741C fd2_open_cross_menu_with_slide；ghidra 0x18B84 fd2_wait_input_with_status_panel_repaint；ghidra 0x1B1E7 fd2_open_party_status_overview_screen；ghidra 0x1DB65 fd2_play_death_animation_and_mark_dead；ghidra 0x22470 fd2_animate_warp_portal_open_at | 修改 | 原寫「行走、對話、動畫的逐畫格重繪」；18 個呼叫者中也有選單與狀態畫面，而且有些只重畫一次，不是逐畫格 |
| 對每個沒有死亡的單位呼叫一次畫角色的函式，最後呼叫一次重畫地形的函式 | ghidra 0x127B8-0x127D9 fd2_composite_all_chars_overlay | 保留 | 補上兩個呼叫的位址 |
| 沒有參數；指令只取決於單位數與每個單位是否死亡 | ghidra 0x127A9-0x127DF fd2_composite_all_chars_overlay；ghidra 0x3453E-0x34564 fd2_check_char_is_dead | 保留 |  |

## L5-5 1:cb05511c938a

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 30 章各直接呼叫一次，單位數隨章變化，12～83 個 | repo tests/timing/composite_all_chars_overlay.md；repo tools/timing/spec.md；run 以 x86 模擬器（Unicorn）從 30 章的原版待命快照執行規格的驅動呼叫（替身照規格）：第 1 章 12 個、第 20 章 83 個，30 章共 25 種單位數 | 修改 | 原寫「各章的單位數不同」不對：第 5、23 章都是 42 個，第 7、9、28 章都是 34 個，第 10、18 章都是 53 個，第 16、29 章都是 76 個 |
| 待命快照中只有第 1 章有一個死亡的單位 | run 以 x86 模擬器（Unicorn）從 30 章的原版待命快照執行規格的驅動呼叫（替身照規格）：第 1 章 9 號單位的死亡旗標是 1，其他章沒有 | 修改 | 新增；說明為什麼要另外標記一個單位 |
| 標記 0 號單位之後再呼叫，每一章都走到跳過的路徑 | ghidra 0x32993 fd2_mark_char_as_dead；ghidra 0x127CC, 0x127B8 fd2_composite_all_chars_overlay；run 以 x86 模擬器（Unicorn）從 30 章的原版待命快照執行規格的驅動呼叫（替身照規格）：0 號單位原來都沒有死亡，標記後每章少呼叫一次 `fd2_paint_char_sprite_at_world_pos` | 保留 |  |

## L7-7 1:8a8aca160d69

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 兩個被呼叫的函式設為 `stub`：各有自己的規格、沒有回傳值、不影響路徑 | repo tests/timing/paint_char_sprite_at_world_pos.md；repo tests/timing/redraw_terrain_tiles_under_chars.md；src src/gfx/rndscene.c:265 fd2_paint_char_sprite_at_world_pos；src src/gfx/rndscene.c:379 fd2_redraw_terrain_tiles_under_chars；ghidra 0x127CF-0x127DF fd2_composite_all_chars_overlay | 修改 | 原寫「它們是各自的處理單位」，是工作流程用語；改成連到它們的規格。兩個呼叫之後都沒有讀 `EAX` |
| `fd2_check_char_is_dead` 照常執行，計數包含它 | ghidra 0x127C2-0x127CC fd2_composite_all_chars_overlay；repo tests/timing/composite_all_chars_overlay.md；repo tools/timing/spec.md；repo tools/timing/output.md:10 | 修改 | 結論不變；補上照常執行的理由，刪掉「含每個 `CALL` 前後的推入與收尾」這句不必說的話 |

## L9-14 5:1c0cd7bee9dd

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 單位數是迴圈次數 | ghidra 0x127B9-0x127BF fd2_composite_all_chars_overlay；ghidra 0x53BEB data_fd2_battle_runtime_char_count | 保留 |  |
| 死亡旗標在單位陣列中，指紋寫不出來，用 `drv` 指認 | ghidra 0x34556-0x3455F fd2_check_char_is_dead；src src/battle/battle.c:1290-1295 fd2_check_char_is_dead；src src/life/main.c:467-468；ghidra 0x102C3 fd2_load_save_and_init_engine；repo tools/timing/spec.md | 保留 | 補上讀旗標的位址 |
| 同一章同一個序號的死亡狀態兩邊相同 | repo tools/emu/battlesnap.py:1-25；repo tools/timing/timing.py:1078-1079；run 比較原版與另一份建置的 30 對待命快照：每個單位的前 9 個 byte（含旗標）全部相同 | 保留 | 補上「同一章」：比對是逐張快照做的 |

## L16-16 1:d7131df82c1f

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 沒有等待 BIOS tick 的呼叫，不需要 `marker` | ghidra 0x127A9-0x127DF fd2_composite_all_chars_overlay；ghidra 0x3453E-0x34564 fd2_check_char_is_dead；repo tools/timing/spec.md | 保留 |  |

## L18-26 9:d479d5cb0e18

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| L19-22：30 張待命快照與 3 個驅動呼叫，順序與正文相同 | repo tests/timing/composite_all_chars_overlay.md；repo tools/timing/spec.md；run 以 `parse_spec` 解析：30 張快照、3 個呼叫、2 個 `stub`、1 個 `track` | 保留 |  |
| L23-25：替身與指紋項和正文相同 | repo tests/timing/composite_all_chars_overlay.md；repo tools/timing/spec.md；ghidra 0x127CF, 0x127D9 fd2_composite_all_chars_overlay | 保留 |  |
