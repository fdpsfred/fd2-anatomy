# rest_ui_menu_menufld
判斷者：agent-design
審核者：agent-review
審核結果：通過

## 設計

本單位的 59 筆必要候選都在 `src/ui_menu/menufld.c` 的三個函式：`fd2_handle_tile_event_interaction`（0x190AC，寶物格）、`fd2_field_menu_status_save_load_quit_dispatch`（0x19DF7，場上選單的狀態／存檔／讀檔／離開）、`fd2_open_tactical_overview_zoom`（0x2000A，戰場總覽）。大多數值沿用既有或同批已審核單位的名稱，本單位只為戰場總覽新增三個 enum。

1. **寶物格（沿用 HEAD 的名稱）。**
   - 0x190E6 `TEST byte ptr [ESP+0x10],0x60`／`JZ 0x1951B`：讀回的圖塊屬性 byte（`tile_info.attr`，0x190DD）的寶物種類欄，兩個位元都是 0 時不是寶物格，直接返回。寫 battle.h `enum tile_attribute_pickup` 的 `TILE_ATTR_PICKUP_MASK`（rest_anim_aniwalk 定義，HEAD 已有）。
   - 0x19125、0x191E8、0x19436、0x1947D `TEST byte ptr [ESP+0x10],0x20`：位元為 1 時顯示寶箱的文字（0x1A5、0x1A6、0x1AB、0x1AA），為 0 時顯示埋藏寶物的文字（0x1AC、0x1AD、0x1AF、0x1AE）。寫 `TILE_ATTR_PICKUP_CHEST`。
   - 0x191CB-0x191D0 從 `chapter_battle_setup.pickups[格事件編號]`（`[0x53A55]` + 編號 × 3 + 0x53／+0x54）讀出 `drop_record` 的種類與參數；0x191D5 `TEST EAX,EAX`／`JNZ` 為 0 時是道具，0x19429 `CMP EAX,0x1`／`JNZ 0x194FC` 為 1 時是金錢，其他種類以參數為索引呼叫事件處理表（0x19511 `CALL [EAX*4+0x51B91]`）。1 寫 common.h `enum drop_kind` 的 `DROP_GOLD`；0 的比較（沒有立即數紀錄）同時寫 `DROP_ITEM`，常數值是 0，指令不變。
   - 0x191DD `LEA EAX,[EBX+0xB5]`、0x19376 `ADD EAX,0xB5`：道具編號加 0xB5 成為道具名稱的文字頁，寫進 `data_fd2_dialog_last_action_text_id_param`（0x191E3）與 `data_fd2_dialog_drop_swap_text_id_param`（0x1937B）。寫 dialog.h 的 `GAME_TEXT_ITEM_NAME_BASE`（consts_fdtxt_page 定義，同義）。
   - 0x1918A `CMP EBX,0x1`、0x192E4 `CMP dword ptr [ESP+0xC],0x1`：`fd2_dialog_yes_no_prompt_loop`（0x19953）的回傳值；該函式在確認鍵時 0x19DA3 `MOV EAX,0x1`、取消鍵時 0x19DC1 `MOV EAX,0xffffffff`，經共用尾段 0x13FCC 回傳。寫 dialog.h `enum dialog_prompt_result` 的 `DIALOG_PROMPT_CONFIRMED`。同一個 `if` 中的 `data_fd2_ui_menu_cursor_idx == 0`（0x19193、0x192EF `CMP dword ptr [0x53C57],0x0`，選的是左邊的「是」，沒有立即數紀錄）一併寫 ui_menu.h 的 `DIALOG_CHOICE_YES`，與同檔存檔命令已有的寫法一致。
   - 0x19241 `CMP EAX,-0x1`（`fd2_add_item_to_inventory` 的「背包已滿」回傳值）不是本單位的候選：HEAD 的 menufld.c 第 103 行已寫成 `INVENTORY_ADD_FULL`，本單位不動這一行。
2. **場上選單的存檔命令：沿用 rest_life_main 的 `save_battle_state`／`save_battle_scalars` 與 rest_save_save 的 `save_slot_record`（前置單位）。**
   - 0x19F7A-0x19F84 配置 `SAVE_FILE_SIZE` 的緩衝區（EBX、ESI），0x19F95 以 "rb" 開 FD2.SAV；開不了時（0x19FA1 `JZ 0x19FCD`）0x19FCD-0x19FE2 在 +0x3B2B、+0x4553、+0x4F7B、+0x59A3 各寫一個 0xFF。這四個位移正是 `SAVE_SLOT_AREA_OFFSET + n × SAVE_SLOT_SIZE + 0xA00`（n = 0～3），slot 紀錄 +0xA00 是 `save_slot_record.chapter_id`（rest_save_save 的版面：0x300DC `ADD EBX,0xa00`、0x300E7 寫章號；0x302AD、0x30495 讀它判斷空 slot），0xFF 是 `SAVE_SLOT_EMPTY`。緩衝區其餘部分沒有初始化，只有四個 slot 的章號被標成空的。src/ 寫成 `save_buf[SAVE_SLOT_AREA_OFFSET + n * SAVE_SLOT_SIZE + offsetof(save_slot_record, chapter_id)]`（rest_life_main「## 交出的事項」給本單位的寫法），整個索引是整數常數運算式，值與 HEAD 的字面值相同。
   - 0x19FE9-0x1A0DD 把戰場狀態複製進緩衝區前段：+0（`chapter_battle_setup`，0x19FE9 `PUSH 0x8A3`）、+0x8A3（名冊，0x1A008 `LEA EAX,[ESI+0x8a3]`）、+0x12A3（戰場 runtime_char 陣列，0x1A02E）、+0x30A3（格事件旗標，0x1A045），再以 0x1A054 `LEA EAX,[ESI+0x30c3]` 為基底寫 18 byte 的純量（0x1A060-0x1A0DD 的 [EAX+k]）。這就是 rest_life_main 設計的 `save_battle_state`（欄位 `battle_setup`、`roster`、`battle_chars`、`tile_event_flags`、`scalars`）與 `save_battle_scalars`（+0x00 `turn_counter` 到 +0x11 `sfx_enabled_flag`），寫入端與它讀回端 `fd2_load_save_and_init_engine` 的 0x100A1、0x103DC-0x10446 逐欄相同：[EAX+0] ← `[0x53BEF]` 回合數、[EAX+1] ← `[0x53BEB]` 戰場陣列筆數、[EAX+2] ← `[0x53C03]` 章號、[EAX+3]～[EAX+8] ← `[0x53AA9]`、`[0x53AAD]`、`[0x53AB1]`、`[0x53AB5]`、`[0x53AB9]`、`[0x53ABD]`、[EAX+9] ← `[0x53BFB]` 名冊人數、[EAX+0xA] ← dword `[0x53BF3]` 金錢、[EAX+0xE]～[EAX+0x11] ← `[0x53AF9]`、`[0x51AAB]`、`[0x51E61]`、`[0x51E62]`。D: 紀錄（LEA 的位移）寫 `offsetof(save_battle_state, <欄位>)`，M: 紀錄寫 `offsetof(save_battle_scalars, <欄位>)`，與 rest_life_main 對讀回端的寫法一致。
   - 第三個 memmove 的長度（0x1A017-0x1A024 以移位與加法把 `[0x53BEB]` 乘 0x50）是一筆 runtime_char 的大小，`* 0x50` 寫 `RUNTIME_CHAR_SIZE`（沒有立即數紀錄，與 rest_life_main 對讀回端第 425 行的寫法一致）。
3. **場上選單子選單的結果：沿用 rest_ui_menu_menu 的 `enum field_command_result`（前置單位）。**
   - 本函式的回傳不經自己的尾段：0x19EF3 `XOR EAX,EAX`／`JMP 0x16FDD`（子選單按 Esc）、0x19F08 與 0x1A198 `JMP 0x16FD8`（0x16FD8 `MOV EAX,0x1`：狀態畫面、存讀檔完成、回答「否」）、0x1A301 `MOV EAX,0xffffffff`／0x1A306 `JMP 0x16FDD`（確認離開戰場），都落到 `fd2_field_command_menu_loop` 的共用尾段 0x16FDD-0x16FE3。該函式在 0x16FED 呼叫本函式後 0x16FF2 `JMP 0x16FDD`，把結果原樣傳回 `fd2_game_main_loop`（0x118CA 為 0 時重開選單、0x118CE 為 1 時改成 0）。所以三個值是 rest_ui_menu_menu 定義的 `FIELD_COMMAND_REOPEN`（0）、`FIELD_COMMAND_CLOSED`（1）、`FIELD_COMMAND_LEAVE_BATTLEFIELD`（−1），原型與定義的回傳註明 `int /* enum field_command_result */`。
   - 回答「否」離開戰場時 0x1A2A8 `JNZ 0x1716F` 跳進 `fd2_field_command_menu_loop` 的取消訊息區塊，那裡最後 0x171AB `JMP 0x16FD8` 回傳 1（rest_ui_menu_menu 的紀錄），src/ 第 409 行的 `return 1;` 也寫 `FIELD_COMMAND_CLOSED`；讀檔確認後 0x1A256 `JMP 0x1A193` 接到 0x1A198 的 1，第 379 行同。
   - 0x19F64、0x1A1F4、0x1A2A5 `CMP EBX,0x1`：`fd2_dialog_yes_no_prompt_loop` 的回傳值，寫 `DIALOG_PROMPT_CONFIRMED`（同第 1 項）。
   - 0x19EEE `CMP EBX,-0x1`：callee `fd2_settings_menu_input_step`（0x177FC）的取消結果碼。0x19EC6 `CALL 0x177FC` 後 0x19ECB `MOV EBX,EAX` 保存結果，0x19ED0 `TEST EAX,EAX`／0x19ED2 `JZ 0x19EBE` 結果為 0 時重新呼叫（輪詢），0x19EEE 與 −1 比較、0x19EF1 `JNZ` 不等時往下判斷選到的槽，相等時 0x19EF3 回 `FIELD_COMMAND_REOPEN`。callee 在 0x17818 `CMP EAX,0x1`（Esc）時 0x1781D `MOV EAX,0xffffffff`，0x1782E Space／Enter 回 1，其他鍵 0x17849、0x17862、0x1787B、0x17894 `XOR EAX,EAX` 回 0。這三個值正是 rest_ui_menu_chintro 定義、HEAD 的 ui_menu.h 第 104-106 行已有的 `enum menu_select_result`（rest_ui_menu_menucfg 也只是沿用它），所以本單位直接認領：第 290 行的 −1 寫 `MENU_SELECT_CANCELLED`，第 286 行輪詢的 `== 0`（TEST，沒有立即數紀錄）一併寫 `MENU_SELECT_PENDING`。這兩個名稱 HEAD 已有，不需要前置單位。
4. **戰場總覽：ui_menu.h 新增 `enum tactical_overview_layout`、`enum tactical_overview_color`、`enum tactical_overview_timing`。**
   - 縮放比例：0x2001B `MOV EBP,0x4` 與 0x2002A `MOV dword ptr [ESP+0x20],0x280`；地圖高度（`[0x53AC5]`）有號大於 0x28 時（0x20055 `CMP dword ptr [0x53AC5],0x28`／`JLE`）改成 0x2005E `MOV EBP,0x3` 與 0x20063 `0x380`。EBP 乘單位與游標的格座標得到方塊的畫面位置（0x20261、0x2026D、0x20293、0x202A1），也以第 4 個參數傳給 `fd2_fill_screen_rect_with_byte`（0x2024F、0x20285 `PUSH EBP`），所以它是總覽中每格圖塊佔的畫面像素數。[ESP+0x20] 在 0x2014E-0x20161（與 0x2030D-0x20320）乘畫格序號、除以 7、加 0x80 後當 `fd2_blit_scaled_tile_map_view` 的縮放步長（第 3 個參數），最後一格（序號 7）的步長是 0x280 + 0x80 = 0x300 = 6 × `SCALED_BLIT_FP_PIXEL`：每個輸出像素前進 6 個來源像素，24 像素（`TILE_SIZE`）的圖塊縮成 4 像素，正好等於 EBP；0x380 + 0x80 = 0x400 = 8 × 0x80，縮成 3 像素。所以兩個增量是「`TILE_SIZE` / 每格像素數 − 1」個 `SCALED_BLIT_FP_PIXEL`，寫成由像素數算出的常數：`TACTICAL_OVERVIEW_TILE_PIXELS = 4`、`TACTICAL_OVERVIEW_TALL_MAP_TILE_PIXELS = 3`、`TACTICAL_OVERVIEW_SHORT_MAP_MAX_ROWS = 0x28`（0x28 × 4 = 160 列，仍在 200 列的畫面內）、`TACTICAL_OVERVIEW_ZOOM_STEP_RANGE = (TILE_SIZE / TACTICAL_OVERVIEW_TILE_PIXELS - 1) * SCALED_BLIT_FP_PIXEL`（0x280）、`TACTICAL_OVERVIEW_TALL_MAP_ZOOM_STEP_RANGE`（0x380）。
   - 步長的基底 0x80（0x20161、0x20320 `ADD EAX,0x80`）是 1:1 的步長，寫 gfx.h 的 `SCALED_BLIT_FP_PIXEL`（rest_gfx_blittile 定義）。
   - 畫面置中：0x20264、0x20296 `ADD EDX/EAX,0x64` 與 0x20270、0x202A4 `ADD EAX,0xa0` 加到「格座標 × 每格像素數」上，再減掉半個地圖的寬高（0x201F3-0x2021B），使地圖中心落在畫面中心。寫 `SCREEN_HEIGHT / 2`、`SCREEN_WIDTH / 2`（與 rest_field_chtrans、src/gfx/blittile.c 的畫面中心寫法一致）。
   - 顏色循環：相位 [ESP+0x38] 初值 7（0x20032），每次重畫加上方向 [ESP+0x24]（初值 −1，0x2003A），小於 0 或有號大於 7（0x202BC、0x202C3 `CMP dword ptr [ESP+0x38],0x7`／`JLE`）時反向再走一步（0x202CA-0x202D2），所以相位在 0～7 之間來回。單位方塊的顏色是隊伍色基底（`data_fd2_ui_tactical_overview_team_colors_table`，值 0x20、0x50、0x48，0x20250-0x20258）加相位，游標方塊是 0x18 加相位（0x20286-0x2028A），都是調色盤索引。寫 `TACTICAL_OVERVIEW_COLOR_PHASE_MAX = 7`、`TACTICAL_OVERVIEW_CURSOR_COLOR_BASE = 0x18`。
   - 重畫間隔：0x201D9-0x201EC 以 BIOS tick 減上次重畫的 tick，`CMP EAX,0x2`／`JGE` 差值有號 ≥ 2 時重畫，否則差值 ≥ 0 時繼續等鍵（為負表示 tick 回繞，也重畫）。寫 `TACTICAL_OVERVIEW_REPAINT_TICKS = 2`，比較保留 HEAD 的 `> 1` 的形式，寫成 `> (int)TACTICAL_OVERVIEW_REPAINT_TICKS - 1`。9.5a 把 HEAD 的 `> 1` 編成 0x201E5 `CMP EAX,0x2`／0x201E8 `JGE`；套用者實測 `>= (int)TACTICAL_OVERVIEW_REPAINT_TICKS` 會改變這兩條指令（gate changed），`> (int)TACTICAL_OVERVIEW_REPAINT_TICKS - 1` 則是 identical，所以直接採用後者。
   - 0x2024A `CMP EDX,0xa`：0x20246 `MOVZX EDX,byte ptr [EAX+0x1F]` 讀 `runtime_char.race_id`，等於 0x0A 時不畫（`JZ 0x201F2`）。0x0A 是 common.h `enum race_id` 的 `RACE_DRAGON`（consts_race_id 的交出事項；同一條件的 0x20241 `CMP EDX,0x79` 已是 `UNIT_SWAMP_MONSTER`）。
   - 圖塊指標表：0x20103-0x2011B 以 `tile_info.tile_id` × 0x240（0x20110-0x20115 的移位與加法）加 `[0x53A5D]` + 6，寫進指標表第 `iy × 0x40 + ix` 項（0x2011D-0x2012B）。`fd2_convert_battle_tiles_to_24px` 產生的 24 像素圖塊庫前面是 6 byte 的 `tile_sheet_header`，之後每格 `TILE_SIZE * TILE_SIZE` byte（object2_00053a5d 的交出事項；src/spell/spellcin.c 第 96 行已是這個寫法），D:00020118:1 的 6 寫 `sizeof(tile_sheet_header)`，0x240 寫 `TILE_SIZE * TILE_SIZE`；列寬 0x40（0x2011F `SHL EAX,0x6`）寫 gfx.h 的 `SCALED_TILE_TABLE_COLS`（param_malloc 的交出事項）。後兩者沒有立即數紀錄，只改寫法。

## 型別、長度、邊界與依據

- 與有號運算元做大小比較的三處，src/ 的常數都寫成 `(int)常數`，這個 `(int)` 不影響指令（`src_conventions.md`「enum 常數在三種用法要寫成 `(int)常數`」）：0x20055 是有號 `JLE`（地圖高度 `(int)data_fd2_battle_map_height_tiles` 對 `(int)TACTICAL_OVERVIEW_SHORT_MAP_MAX_ROWS`），0x202C3 是有號 `JLE`（`int anim_phase` 對 `(int)TACTICAL_OVERVIEW_COLOR_PHASE_MAX`），0x201E8 是有號 `JGE`（差值對 `(int)TACTICAL_OVERVIEW_REPAINT_TICKS - 1`，以 `>` 比較，與 HEAD 的 `> 1` 同形）。其餘使用處是指派、加法與乘法：`zoom_level`、`scroll_origin` 是 `uint32`（MOV 立即數，0x2001B、0x2002A、0x2005E、0x20063），`anim_phase = TACTICAL_OVERVIEW_COLOR_PHASE_MAX` 是 MOV（0x20032），`anim_phase + TACTICAL_OVERVIEW_CURSOR_COLOR_BASE` 的結果已轉成 `uint32` 傳出（0x2028A），`(int)scroll_origin * frame / 7 + SCALED_BLIT_FP_PIXEL` 在除法之後才加、結果轉 `uint32`（0x20161），畫面中心的加法兩邊都已是 `uint32`（`pos_x * zoom_level`，0x2026D-0x20270），指令都不變。
- `TACTICAL_OVERVIEW_ZOOM_STEP_RANGE` = (0x18 / 4 − 1) × 0x80 = 0x280，`TACTICAL_OVERVIEW_TALL_MAP_ZOOM_STEP_RANGE` = (0x18 / 3 − 1) × 0x80 = 0x380，與 0x2002A、0x20063 的立即數相同；兩者的運算式只含 enum 常數與整數，ghidra_apply 算得出值。它們用到 gfx.h 的 `TILE_SIZE`、`SCALED_BLIT_FP_PIXEL`，所以 ui_menu.h 要 include gfx.h（gfx.h 只 include common.h，沒有循環）。
- `DIALOG_PROMPT_CONFIRMED`（`enum dialog_prompt_result` 有 −1 成員）與 `int prompt_result`（`fd2_handle_tile_event_interaction`，0x1918A、0x192E4）及 `int typewriter_result`（0x19F64、0x1A1F4、0x1A2A5）做相等比較，與字面值 1 相同。`MENU_SELECT_CANCELLED`、`MENU_SELECT_PENDING`（`enum menu_select_result` 有 −1 成員）與 `int input_result` 做相等比較（0x19EEE `CMP EBX,-0x1`／`JNZ`、0x19ED0 `TEST EAX,EAX`／`JZ`），與字面值 −1、0 相同。`FIELD_COMMAND_*` 也有 −1 成員，`return` 的值與字面值相同（0x19EF3、0x16FD8、0x1A301）。
- `DROP_GOLD`、`DROP_ITEM` 與零延伸讀進的 `int pickup_kind` 做相等比較（0x191D0、0x191D5、0x19429），`TILE_ATTR_PICKUP_*` 是 `uint32 attr_flags` 的 `&` 遮罩（0x190E6、0x19125），`GAME_TEXT_ITEM_NAME_BASE` 是加法（0x191DD、0x19376），`RACE_DRAGON` 與零延伸的 `race_id` 做相等比較（0x20246-0x2024A），都與字面值同值、不涉及號性。
- 存檔緩衝區：`save_buf` 維持 `uint8 *`，各處轉成 `save_battle_state *` 存取欄位。`((save_battle_state *)save_buf)->scalars.<欄位>` 的位址是 `save_buf + 0x30C3 + k`，與 HEAD 的 `save_buf[0x30C3 + k]` 同一個「基底加常數」運算（0x1A054 先算基底、[EAX+k] 寫入）；`((save_battle_state *)save_buf)->roster` 等陣列欄位轉成指標後當 memmove 的目的，位址與 `save_buf + 0x8A3` 等相同（0x1A008、0x1A02E、0x1A045）。純量欄位的寬度：14 個 byte 寫入（0x1A060-0x1A0B0、0x1A0C2-0x1A0DD）對 `uint8` 欄位，金錢 dword 寫入（0x1A0B9）對 `int32 party_gold`；右邊的 `(uint8)` 轉型照舊。空 slot 標記的索引 `SAVE_SLOT_AREA_OFFSET + n * SAVE_SLOT_SIZE + offsetof(save_slot_record, chapter_id)` 是 0x3B2B、0x4553、0x4F7B、0x59A3 的整數常數運算式，寫入的是 byte（0x19FCD-0x19FE2）。
- 本單位沒有自己的全域（`data_fd2_dialog_drop_swap_text_id_param` 雖然定義在 menufld.c，型別已由 object2_00053a81 決定為 `uint32`），也沒有 Ghidra 標籤項目，所以沒有「全域型別」一節。
- Ghidra：三個新 enum 沒有註明在任何儲存上，由 ghidra_apply 在 `/fd2/ui_menu` 以放得下值的最小大小建立（Ghidra 中目前沒有 `tactical` 相關的型別，`search_data_types tactical` 無結果）。`fd2_field_menu_status_save_load_quit_dispatch` 的回傳註明 `int /* enum field_command_result */`，該 enum 由前置單位 rest_ui_menu_menu 依它的 `int` 回傳註明以 4 byte 建立，與 `int` 同大小，回傳仍在 EAX，ghidra_apply 直接套用。

## 後續事項

followups.tsv 沒有內容。carry 與已 commit、同批紀錄中交給本單位或提到本單位位址的各項：

1. （編排者轉交）rest_dialog_dialog（7d880b94）「## 交出的事項」：`fd2_dialog_yes_no_prompt_loop` 回傳值與 1 的比較寫 `DIALOG_PROMPT_CONFIRMED`。成立。asm：0x19953 在確認鍵（0x19D83-0x19D97 的 0xE0、0x52、0x1C、0x39）時 0x19DA3 `MOV EAX,0x1`、取消鍵（0x1、0x53）時 0x19DC1 `MOV EAX,0xffffffff`，經 0x13FCC 回傳。本單位的五處比較都是與 1 比較：0x1918A、0x192E4（src/ 第 72、117 行）、0x19F64、0x1A1F4、0x1A2A5（第 309、370、392 行），寫 `DIALOG_PROMPT_CONFIRMED`；本檔沒有與 −1 的比較。該紀錄列的第 69、115、306、367、389 行是呼叫行，比較在下一兩行。
2. rest_life_main.md（已審核通過）「## 交出的事項」給本單位一則（0x19FCD-0x1A0DD、0x16FED-0x16FF2、0x19EF3、0x19F08、0x1A198、0x1A301、0x118CA-0x118D5）：成立。存檔命令的四段複製與 18 byte 純量沿用 `save_battle_state`、`save_battle_scalars`（設計第 2 項），四個空 slot 標記寫 `SAVE_SLOT_AREA_OFFSET + n * SAVE_SLOT_SIZE + offsetof(save_slot_record, chapter_id)`；0x1A301 的 −1 寫 `FIELD_COMMAND_LEAVE_BATTLEFIELD`，不是 `play_loop_result`（設計第 3 項）。
3. rest_ui_menu_menu.md（已審核通過）「## 交出的事項」給本單位兩則（0x16FD8、0x16FDD、0x19EF3、0x19F08、0x1A198、0x1A301、0x118CA、0x118CE）：成立。三個回傳值依序是 `FIELD_COMMAND_REOPEN`、`FIELD_COMMAND_CLOSED`、`FIELD_COMMAND_LEAVE_BATTLEFIELD`，原型註明 `int /* enum field_command_result */`（設計第 3 項）。另核對 0x1A2A8 `JNZ 0x1716F` 與 0x1A256 `JMP 0x1A193` 兩條路徑也回傳 1。
4. base_save_file.md「## 交出的事項」給本單位（第 63 行，0x19FCD-0x19FE2）：成立。四個位移是 slot 0～3 的章號 byte（`SAVE_SLOT_AREA_OFFSET + n × SAVE_SLOT_SIZE + 0xA00`），寫法見第 2 則。同一節第 62 行說檢查碼落在第 4 個 slot 的最後 4 byte：本函式 0x1A102 `MOV dword ptr [ESI+0x59c7],EAX` 在純量寫入之後才寫檢查碼，與那份紀錄一致，HEAD 第 353 行已是 `SAVE_FILE_CHECKSUM_OFFSET`，本單位不用再改。
5. consts_race_id.md「## 交出的事項」（I:0002024a:1）：成立。0x20246 讀 `runtime_char.race_id`（+0x1F），0x2024A 與 0x0A 比較，寫 `RACE_DRAGON`。
6. consts_fdtxt_page.md「## 交出的事項」（menufld.c 第 93、131 行的 `+ 0xB5`；推論同義）：成立。0x191DD `LEA EAX,[EBX+0xb5]` 的 EBX 是撿取參數（道具編號，0x191CB），0x19376 `ADD EAX,0xb5` 的 EAX 是換下的道具編號（0x19320），結果都寫進文字頁參數，寫 `GAME_TEXT_ITEM_NAME_BASE`（HEAD 的行號是第 94、134 行）。
7. object2_00053a5d.md「## 交出的事項」（`* 0x240 + 6`，0x139C2、0x13A2A）：成立。0x20118 `LEA EDX,[ECX+0x6]` 跳過圖塊庫檔頭，0x20110-0x20115 的 × 0x240 是一格圖塊的大小，寫 `sizeof(tile_sheet_header)` 與 `TILE_SIZE * TILE_SIZE`（設計第 4 項最後一點）。
8. param_malloc.md「## 交出的事項」（指標表列寬 0x40，0x2011F）：成立。0x2011D-0x20124 `ESI << 6 + EBX` 是 `iy * 0x40 + ix`，寫 `SCALED_TILE_TABLE_COLS`。同一則的 `malloc(0x4000)` 在 HEAD 已是 `SCALED_TILE_TABLE_SIZE`。
9. rest_anim_aniwalk.md「## 交出的事項」（0x190E6、0x19125、0x191E8、0x19436、0x1947D）與 rest_battle_btl_aitg.md、rest_battle_btl_turn.md 提到本單位的共用定義：成立。`enum tile_attribute_pickup` 已在 HEAD 的 battle.h（第 83-87 行），本單位直接沿用 `TILE_ATTR_PICKUP_MASK`、`TILE_ATTR_PICKUP_CHEST`，不必再插入整段。
10. base_composite_area.md「## 交出的事項」（I:0002002a:1，0x280 與 0x20063 的 0x380 是一對）：成立。兩者一起設計成 `TACTICAL_OVERVIEW_ZOOM_STEP_RANGE`、`TACTICAL_OVERVIEW_TALL_MAP_ZOOM_STEP_RANGE`（設計第 4 項）。
11. base_work_area_geometry.md「## 交出的事項」（0x2028A 的 0x18 是調色盤索引）：成立，寫 `TACTICAL_OVERVIEW_CURSOR_COLOR_BASE`。
12. object2_00053a81.md 的決定退回本單位的 0x28、3、4（I:00020055:1、I:0002005e:1、I:0002001b:1）：成立，寫 `TACTICAL_OVERVIEW_SHORT_MAP_MAX_ROWS`、`TACTICAL_OVERVIEW_TALL_MAP_TILE_PIXELS`、`TACTICAL_OVERVIEW_TILE_PIXELS`。
13. object2_00053a4d.md「## 交出的事項」（menufld.c 的 `memmove(..., 0x8A3)` 是 `sizeof(chapter_battle_setup)`）：HEAD 第 326 行已是這個寫法，不用再做；第 327 行的 `save_buf + 0x8A3` 是目的位移，寫 `((save_battle_state *)save_buf)->roster`（第 2 則）。
14. rest_battle_battle.md「## 交出的事項」給第 36 張的 `tile_info` 改寫（含 menufld.c）：是逐函式改寫的事，不在本單位做；本單位對 `attr_buf`／`attr_scratch` 的讀法不改。
15. rest_ui_menu_menucfg.md（同批）「## 交出的事項」第 1 則（I:00019eee:1，menufld.c 第 290 行的 `-1` 與第 286 行的 `== 0` 沿用 `MENU_SELECT_CANCELLED`、`MENU_SELECT_PENDING`，位址由本單位核對）：成立，本單位認領。核對：0x19EC6 `CALL 0x177FC`、0x19ECB `MOV EBX,EAX`、0x19ED0 `TEST EAX,EAX`／0x19ED2 `JZ 0x19EBE`（結果為 0 時繼續輪詢）、0x19EEE `CMP EBX,-0x1`／0x19EF1 `JNZ 0x19EFA`（−1 是取消）；callee 0x1781D 回 −1（Esc）、0x1782E 回 1（Space、Enter）、其他鍵回 0，與 HEAD ui_menu.h 的 `enum menu_select_result` 三個成員同值同義。上一輪本紀錄以「這組結果碼由 rest_ui_menu_menucfg 定義」退回，與事實不符（該 enum 由 rest_ui_menu_chintro 定義、HEAD 已有），已改成本單位認領，並撤回原本交給 rest_ui_menu_menucfg 的事項。

## 重大翻案

- `src/ui_menu/menufld.c` `fd2_open_tactical_overview_zoom` 把 0x280／0x380 叫作 `scroll_origin`（「捲動原點」），標頭也這樣描述；實際上它是縮放動畫的步長增量：乘畫格序號、除以 7、加 0x80 後當縮放步長，最後一格讓 24 像素的圖塊縮成每格 4（或 3）像素，與捲動無關（0x2002A、0x20063、0x2014E-0x20161）。

## 交出的事項

- 給第 36 張（逐函式改寫）：`fd2_open_tactical_overview_zoom` 的區域變數 `scroll_origin` 與標頭第 431、440 行的說法改成縮放步長增量（見「重大翻案」），標頭第 445 行的「archetype 0x0A」改成 `RACE_DRAGON`；`fd2_handle_tile_event_interaction` 標頭第 21、23 行的 0x60、0x20 改用 `TILE_ATTR_PICKUP_MASK`、`TILE_ATTR_PICKUP_CHEST` 的說法；`fd2_field_menu_status_save_load_quit_dispatch` 標頭第 237-238 行的回傳值改用 `enum field_command_result` 的名稱。依據：0002002a, 00020063, 0002014e-00020161, 00020246-0002024a, 000190e6, 00019125, 00019ef3, 00016fd8, 0001a301。

## 套用

**前置單位**：rest_ui_menu_menu、rest_life_main、rest_save_save。本單位用到 rest_ui_menu_menu 在 ui_menu.h 新增的 `enum field_command_result`（`FIELD_COMMAND_LEAVE_BATTLEFIELD`、`FIELD_COMMAND_REOPEN`、`FIELD_COMMAND_CLOSED`），rest_life_main 在 save.h 新增的 struct `save_battle_state`、`save_battle_scalars`，rest_save_save 在 save.h 新增的 struct `save_slot_record`。三者是一條鏈（rest_ui_menu_menu 等 rest_life_main，rest_life_main 等 rest_save_save），rest_ui_menu_menu commit 之前回報 blocked。本單位不插入這些定義。其他用到的既有名稱 `TILE_ATTR_PICKUP_MASK`、`TILE_ATTR_PICKUP_CHEST`（battle.h）、`DROP_ITEM`、`DROP_GOLD`、`RACE_DRAGON`、`RUNTIME_CHAR_SIZE`（common.h）、`GAME_TEXT_ITEM_NAME_BASE`、`DIALOG_PROMPT_CONFIRMED`（dialog.h）、`DIALOG_CHOICE_YES`、`MENU_SELECT_CANCELLED`、`MENU_SELECT_PENDING`（ui_menu.h）、`SAVE_SLOT_AREA_OFFSET`、`SAVE_SLOT_SIZE`、`SAVE_SLOT_EMPTY`（save.h）、`TILE_SIZE`、`SCALED_BLIT_FP_PIXEL`、`SCALED_TILE_TABLE_COLS`、`SCREEN_WIDTH`、`SCREEN_HEIGHT`、`tile_sheet_header`（gfx.h）都已在 HEAD。

src/ 修改只新增常數、把字面值換成名稱、加 enum 註明，FD2.EXE 應逐 byte 不變（gate 預期 identical）。行號以 HEAD 為準，每一項都以寫出的原文定位；原文找不到就停下回報 blocked；同一行的其他文字若已被別的單位改寫，只替換本項指名的那段文字。

1. `src/include/ui_menu.h`：
   - 共用定義（rest_ui_menu_menucfg 也加同一行，逐字相同）：檔中還沒有 `#include "gfx.h"` 這一行時，才插在第 4 行 `#include "common.h"` 的下一行，內容逐字是 `#include "gfx.h"`（不帶註解，與 HEAD 的 dialog.h、anim.h 同寫法）；已有就跳過。
   - 下面這一段（只有本單位定義）若檔中還沒有 `tactical_overview_layout`，就插在 HEAD 已有的一行 `/* ---- globals ---- */` 之前（前後各留一個空行；與其他單位插在同一錨點前的段落各自獨立，先後不影響結果）；已有就確認逐字相同後跳過，不同就停下回報 blocked：

```c
/* Tactical overview (fd2_open_tactical_overview_zoom): the map zooms out
 * until every battle tile covers TACTICAL_OVERVIEW_TILE_PIXELS screen pixels
 * (TACTICAL_OVERVIEW_TALL_MAP_TILE_PIXELS on maps taller than
 * TACTICAL_OVERVIEW_SHORT_MAP_MAX_ROWS), centred on the screen. Frame k of the
 * zoom (1..7) blits with the scale step k * ZOOM_STEP_RANGE / 7 +
 * SCALED_BLIT_FP_PIXEL, so the last frame steps TILE_SIZE / pixels source
 * pixels per screen pixel. */
enum tactical_overview_layout {
    TACTICAL_OVERVIEW_TILE_PIXELS          = 4,    /* screen pixels per map tile; also the size of the unit and cursor squares */
    TACTICAL_OVERVIEW_TALL_MAP_TILE_PIXELS = 3,    /* the same on maps taller than TACTICAL_OVERVIEW_SHORT_MAP_MAX_ROWS */
    TACTICAL_OVERVIEW_SHORT_MAP_MAX_ROWS   = 0x28, /* 40 rows: the tallest map drawn at TACTICAL_OVERVIEW_TILE_PIXELS (160 of the 200 screen rows) */
    TACTICAL_OVERVIEW_ZOOM_STEP_RANGE      = (TILE_SIZE / TACTICAL_OVERVIEW_TILE_PIXELS - 1) * SCALED_BLIT_FP_PIXEL,         /* 0x280 */
    TACTICAL_OVERVIEW_TALL_MAP_ZOOM_STEP_RANGE = (TILE_SIZE / TACTICAL_OVERVIEW_TALL_MAP_TILE_PIXELS - 1) * SCALED_BLIT_FP_PIXEL /* 0x380 */
};

/* Colours of the tactical overview squares: palette index = base + phase,
 * where the phase bounces between 0 and TACTICAL_OVERVIEW_COLOR_PHASE_MAX,
 * one step per repaint. Unit squares take their base from
 * data_fd2_ui_tactical_overview_team_colors_table. */
enum tactical_overview_color {
    TACTICAL_OVERVIEW_COLOR_PHASE_MAX   = 7,    /* first and highest phase */
    TACTICAL_OVERVIEW_CURSOR_COLOR_BASE = 0x18  /* base of the cursor square */
};

/* The tactical overview repaints its squares once the BIOS tick is at least
 * TACTICAL_OVERVIEW_REPAINT_TICKS past the last repaint, or has gone back. */
enum tactical_overview_timing {
    TACTICAL_OVERVIEW_REPAINT_TICKS = 2
};
```

   - 第 258 行 `int fd2_field_menu_status_save_load_quit_dispatch(void);` → `int /* enum field_command_result */ fd2_field_menu_status_save_load_quit_dispatch(void);`。
2. `src/ui_menu/menufld.c`，`fd2_handle_tile_event_interaction`（每一項只換寫出的那一段）：
   - 第 52 行 `    if ((tile_attr_byte & 0x60) == 0)` → `    if ((tile_attr_byte & TILE_ATTR_PICKUP_MASK) == 0)`（0x190E6）。
   - 第 62、95、179、185 行的 `(tile_attr & 0x20)`（本檔中這段文字正好 4 處，全部替換）→ `(tile_attr & TILE_ATTR_PICKUP_CHEST)`（0x19125、0x191E8、0x19436、0x1947D）。
   - 第 72 行 `    if ((typewriter_result != 1) || (data_fd2_ui_menu_cursor_idx != 0)) {` → `    if ((typewriter_result != DIALOG_PROMPT_CONFIRMED) || (data_fd2_ui_menu_cursor_idx != DIALOG_CHOICE_YES)) {`（0x1918A、0x19193）。
   - 第 92 行 `    if (event_type == 0) {` → `    if (event_type == DROP_ITEM) {`（0x191D5）。
   - 第 94 行 `        data_fd2_dialog_last_action_text_id_param = event_value + 0xb5;` → `        data_fd2_dialog_last_action_text_id_param = event_value + GAME_TEXT_ITEM_NAME_BASE;`（0x191DD）。
   - 第 117 行 `            if ((typewriter_result == 1) && (data_fd2_ui_menu_cursor_idx == 0)) {` → `            if ((typewriter_result == DIALOG_PROMPT_CONFIRMED) && (data_fd2_ui_menu_cursor_idx == DIALOG_CHOICE_YES)) {`（0x192E4、0x192EF）。
   - 第 134 行 `                        (uint32)swapped_out_id + 0xb5;` → `                        (uint32)swapped_out_id + GAME_TEXT_ITEM_NAME_BASE;`（0x19376）。
   - 第 169 行 `    if (event_type != 1) {` → `    if (event_type != DROP_GOLD) {`（0x19429）。
   - 第 103 行 `add_result == INVENTORY_ADD_FULL` 不動（HEAD 已具名，不是本單位的候選）。
3. `src/ui_menu/menufld.c`，`fd2_field_menu_status_save_load_quit_dispatch`：
   - 第 242 行 `int fd2_field_menu_status_save_load_quit_dispatch(void)` → `int /* enum field_command_result */ fd2_field_menu_status_save_load_quit_dispatch(void)`。
   - 第 286 行（緊接在 `        input_result = fd2_settings_menu_input_step(menu_options, menu_state);` 之後）`    } while (input_result == 0);` → `    } while (input_result == MENU_SELECT_PENDING);`（0x19ED0-0x19ED2）。
   - 第 290 行 `    if (input_result == -1) {` → `    if (input_result == MENU_SELECT_CANCELLED) {`（0x19EEE）。
   - 第 291 行（`if (input_result == -1) {` 之下）`        return 0;` → `        return FIELD_COMMAND_REOPEN;`（0x19EF3）。
   - 第 296 行（`fd2_open_party_status_overview_screen();` 之下）`        return 1;` → `        return FIELD_COMMAND_CLOSED;`（0x19F08）。
   - 第 309 行的 `typewriter_result != 1` → `typewriter_result != DIALOG_PROMPT_CONFIRMED`（0x19F64）。
   - 第 315～318 行（每行只換 `save_buf[...]` 的索引）：
     - `save_buf[0x3B2B]` → `save_buf[SAVE_SLOT_AREA_OFFSET + offsetof(save_slot_record, chapter_id)]`（0x19FCD）
     - `save_buf[0x4553]` → `save_buf[SAVE_SLOT_AREA_OFFSET + 1 * SAVE_SLOT_SIZE + offsetof(save_slot_record, chapter_id)]`（0x19FD4）
     - `save_buf[0x4F7B]` → `save_buf[SAVE_SLOT_AREA_OFFSET + 2 * SAVE_SLOT_SIZE + offsetof(save_slot_record, chapter_id)]`（0x19FDB）
     - `save_buf[0x59A3]` → `save_buf[SAVE_SLOT_AREA_OFFSET + 3 * SAVE_SLOT_SIZE + offsetof(save_slot_record, chapter_id)]`（0x19FE2）
     - 四行的 `= 0xFF;` → `= SAVE_SLOT_EMPTY;`（第 315 行行尾的註解 `/* empty-slot markers */` 保留）。
   - 第 327 行 `            memmove(save_buf + 0x8A3,` → `            memmove(((save_battle_state *)save_buf)->roster,`（0x1A008）。
   - 第 329 行 `            memmove(save_buf + 0x12A3,` → `            memmove(((save_battle_state *)save_buf)->battle_chars,`（0x1A02E）。
   - 第 331 行 `                data_fd2_battle_runtime_char_count * 0x50);` → `                data_fd2_battle_runtime_char_count * RUNTIME_CHAR_SIZE);`。
   - 第 332 行 `            memmove(save_buf + 0x30A3,` → `            memmove(((save_battle_state *)save_buf)->tile_event_flags,`（0x1A045）。
   - 第 335～349 行，每行只換 `=` 左邊（右邊與縮排不動）：
     - 335 `save_buf[0x30C3]` → `((save_battle_state *)save_buf)->scalars.turn_counter`（0x1A054、0x1A060）
     - 336 `save_buf[0x30C4]` → `((save_battle_state *)save_buf)->scalars.runtime_char_count`（0x1A068）
     - 337 `save_buf[0x30C5]` → `((save_battle_state *)save_buf)->scalars.chapter_id`（0x1A071）
     - 338 `save_buf[0x30C6]` → `((save_battle_state *)save_buf)->scalars.view_window_origin_x`（0x1A07A）
     - 339 `save_buf[0x30C7]` → `((save_battle_state *)save_buf)->scalars.view_window_origin_y`（0x1A083）
     - 340 `save_buf[0x30C8]` → `((save_battle_state *)save_buf)->scalars.cursor_world_x`（0x1A08C）
     - 341 `save_buf[0x30C9]` → `((save_battle_state *)save_buf)->scalars.cursor_world_y`（0x1A095）
     - 342 `save_buf[0x30CA]` → `((save_battle_state *)save_buf)->scalars.cursor_screen_x`（0x1A09E）
     - 343 `save_buf[0x30CB]` → `((save_battle_state *)save_buf)->scalars.cursor_screen_y`（0x1A0A7）
     - 344 `save_buf[0x30CC]` → `((save_battle_state *)save_buf)->scalars.party_member_count`（0x1A0B0）
     - 345 `*(uint32 *)(save_buf + 0x30CD)` → `((save_battle_state *)save_buf)->scalars.party_gold`（0x1A0B9）
     - 346 `save_buf[0x30D1]` → `((save_battle_state *)save_buf)->scalars.game_speed_flag`（0x1A0C2）
     - 347 `save_buf[0x30D2]` → `((save_battle_state *)save_buf)->scalars.terrain_hud_user_enabled`（0x1A0CB）
     - 348 `save_buf[0x30D3]` → `((save_battle_state *)save_buf)->scalars.bgm_enabled_flag`（0x1A0D4）
     - 349 `save_buf[0x30D4]` → `((save_battle_state *)save_buf)->scalars.sfx_enabled_flag`（0x1A0DD）
   - 第 370、392 行的 `typewriter_result == 1` → `typewriter_result == DIALOG_PROMPT_CONFIRMED`（0x1A1F4、0x1A2A5）。
   - 第 379 行（`fd2_clear_keyboard_buffer();` 之下）`            return 1;` → `            return FIELD_COMMAND_CLOSED;`（0x1A256、0x1A198）。
   - 第 399 行 `            return -1;` → `            return FIELD_COMMAND_LEAVE_BATTLEFIELD;`（0x1A301）。
   - 第 409 行（QUIT-NO 區塊的最後一行）`        return 1;` → `        return FIELD_COMMAND_CLOSED;`（0x1A2A8、0x1716F）。
   - 第 417 行（函式最後一行）`    return 1;` → `    return FIELD_COMMAND_CLOSED;`（0x1A198）。
   - 註解（第 201～240 行的標頭、第 401～403 行）不動（交給第 36 張）。
4. `src/ui_menu/menufld.c`，`fd2_open_tactical_overview_zoom`：
   - 第 483 行 `    zoom_level = 4;` → `    zoom_level = TACTICAL_OVERVIEW_TILE_PIXELS;`（0x2001B）。
   - 第 487 行 `    scroll_origin = 0x280;` → `    scroll_origin = TACTICAL_OVERVIEW_ZOOM_STEP_RANGE;`（0x2002A）。
   - 第 488 行 `    anim_phase = 7;` → `    anim_phase = TACTICAL_OVERVIEW_COLOR_PHASE_MAX;`（0x20032）。
   - 第 493 行 `    if ((int)data_fd2_battle_map_height_tiles > 0x28) {` → `    if ((int)data_fd2_battle_map_height_tiles > (int)TACTICAL_OVERVIEW_SHORT_MAP_MAX_ROWS) {`（0x20055）。
   - 第 494 行 `        zoom_level = 3;` → `        zoom_level = TACTICAL_OVERVIEW_TALL_MAP_TILE_PIXELS;`（0x2005E）。
   - 第 495 行 `        scroll_origin = 0x380;` → `        scroll_origin = TACTICAL_OVERVIEW_TALL_MAP_ZOOM_STEP_RANGE;`（0x20063）。
   - 第 510 行 `            tile_data_table[iy * 0x40 + ix] =` → `            tile_data_table[iy * SCALED_TILE_TABLE_COLS + ix] =`（0x2011D-0x20124）。
   - 第 512 行 `                (uint32)(*(uint16 *)attr_buf) * 0x240 + 6;` → `                (uint32)(*(uint16 *)attr_buf) * (TILE_SIZE * TILE_SIZE) + sizeof(tile_sheet_header);`（0x20110-0x20118）。
   - 第 524、575 行的 `/ 7 + 0x80),`（本檔中正好 2 處，全部替換）→ `/ 7 + SCALED_BLIT_FP_PIXEL),`（0x20161、0x20320）。
   - 第 534 行的 `- last_tick > 1)` → `- last_tick > (int)TACTICAL_OVERVIEW_REPAINT_TICKS - 1)`（0x201E5-0x201E8；套用者實測 identical）。
   - 第 541 行的 `rt->race_id != 0x0a` → `rt->race_id != RACE_DRAGON`（0x2024A）。
   - 第 543、550 行的 `zoom_level + 0xa0)` → `zoom_level + SCREEN_WIDTH / 2)`（0x20270、0x202A4）。
   - 第 544、551 行的 `zoom_level + 100)` → `zoom_level + SCREEN_HEIGHT / 2)`（0x20264、0x20296）。
   - 第 552 行的 `(uint32)(anim_phase + 0x18),` → `(uint32)(anim_phase + TACTICAL_OVERVIEW_CURSOR_COLOR_BASE),`（0x2028A）。
   - 第 555 行的 `anim_phase > 7)` → `anim_phase > (int)TACTICAL_OVERVIEW_COLOR_PHASE_MAX)`（0x202C3）。
   - 區域變數名稱與標頭註解不動（交給第 36 張）。
5. 替代寫法（只在第 1～4 項套用後 `apply.py gate` 不是 identical 時，依差異所在的函式選用；其餘照第 1～4 項）：
   - a. 差異在 0x2011D-0x2012B（指標表的索引）：第 510 行改回 `iy * 0x40 + ix`，並在該行行尾加註解 `/* 0x40 = SCALED_TILE_TABLE_COLS */`。
   - b. 差異在 0x1A054-0x1A0DD 或三個 memmove：照 rest_life_main「## 套用」第 8 項的做法，把每個 `((save_battle_state *)save_buf)->scalars.<欄位>` 換成 `save_buf[offsetof(save_battle_state, scalars) + offsetof(save_battle_scalars, <欄位>)]`（金錢換成 `*(int32 *)(save_buf + offsetof(save_battle_state, scalars) + offsetof(save_battle_scalars, party_gold))`），`((save_battle_state *)save_buf)-><陣列>` 換成 `save_buf + offsetof(save_battle_state, <陣列>)`。
   替代寫法後仍不是 identical 就回報 changed。
6. tests/：本設計只新增名稱、沒有改名。套用前以 `grep -rnw "tactical_overview_layout\|tactical_overview_color\|tactical_overview_timing\|TACTICAL_OVERVIEW_TILE_PIXELS\|TACTICAL_OVERVIEW_TALL_MAP_TILE_PIXELS\|TACTICAL_OVERVIEW_SHORT_MAP_MAX_ROWS\|TACTICAL_OVERVIEW_ZOOM_STEP_RANGE\|TACTICAL_OVERVIEW_TALL_MAP_ZOOM_STEP_RANGE\|TACTICAL_OVERVIEW_COLOR_PHASE_MAX\|TACTICAL_OVERVIEW_CURSOR_COLOR_BASE\|TACTICAL_OVERVIEW_REPAINT_TICKS" src tests` 確認沒有撞名（應無結果）。
7. menufld.c 只 include `fd2.h`（第 10 行），由它帶入 ui_menu.h、save.h、battle.h、dialog.h、gfx.h、common.h；`offsetof` 來自 `<stddef.h>`，與 HEAD 其他檔案相同由 common.h 帶入（src/save/save.c、src/gfx/rndmenu.c 已在用），不需新增 include。

三個新 enum（`/fd2/ui_menu`）與 0x19DF7 的回傳型別由 `ghidra_apply.py` 依 header 建立與套用；`field_command_result`、`save_battle_state`、`save_battle_scalars`、`save_slot_record` 屬於前置單位。本單位沒有全域、沒有標籤項目。

### 手動

- 無

## Ghidra 標籤

| 位址 | 標籤 | 處置 | src/ 寫法 | 依據 |
| --- | --- | --- | --- | --- |

## 決定

| 位置 | 值 | 筆數 | src/ 寫法 | 依據 | 說明 |
| --- | --- | --- | --- | --- | --- |
| ret:fd2_dialog_yes_no_prompt_loop | 0x1 | 5 | DIALOG_PROMPT_CONFIRMED | 00019da3, 00019dc1, 0001918a, 000192e4, 00019f64, 0001a1f4, 0001a2a5 | 是否問句的確認鍵結果 |
| local:fd2_handle_tile_event_interaction:tile_attr_byte_at_4 | 0x20 | 4 | TILE_ATTR_PICKUP_CHEST | 000190dd, 00019125, 000191e8, 00019436, 0001947d | 寶物格是寶箱（為 0 時是埋藏的寶物） |
| m:b:ret:malloc+0x0[] | 0xff | 4 | SAVE_SLOT_EMPTY | 00019fa1, 00019fcd-00019fe2 | 沒有存檔時把四個 slot 的章號標成空 |
| expr:INT_MULT | 0x64 | 2 | SCREEN_HEIGHT / 2 | 00020261-00020267, 00020293-00020299 | 畫面中心的 y |
| expr:INT_MULT | 0x80 | 2 | SCALED_BLIT_FP_PIXEL | 0002014e-00020166, 0002030d-00020325 | 縮放步長的 1:1 基底 |
| expr:INT_MULT | 0xa0 | 2 | SCREEN_WIDTH / 2 | 0002026d-00020275, 000202a1-000202a9 | 畫面中心的 x |
| expr:INT_ADD | 0x7 | 1 | TACTICAL_OVERVIEW_COLOR_PHASE_MAX | 000202bc-000202d2 | 顏色相位的上界（有號比較，寫 (int) 轉型） |
| expr:INT_ADD\|local:fd2_open_tactical_overview_zoom:anim_phase\|local:fd2_open_tactical_overview_zoom:anim_phase | 0x18 | 1 | TACTICAL_OVERVIEW_CURSOR_COLOR_BASE | 00020286-0002028d | 游標方塊的調色盤基底色 |
| expr:INT_SUB | 0x2 | 1 | TACTICAL_OVERVIEW_REPAINT_TICKS | 000201d9-000201ec | 重畫間隔的 BIOS tick 數（有號比較，寫成 > (int)TACTICAL_OVERVIEW_REPAINT_TICKS - 1） |
| local:fd2_handle_tile_event_interaction:tile_attr_byte_at_4 | 0x60 | 1 | TILE_ATTR_PICKUP_MASK | 000190e6, 000190eb | 寶物種類欄的遮罩 |
| local:fd2_open_tactical_overview_zoom:anim_phase | 0x7 | 1 | TACTICAL_OVERVIEW_COLOR_PHASE_MAX | 00020032, 000202c3 | 顏色相位的初值等於上界 |
| local:fd2_open_tactical_overview_zoom:iVar6 | 0x280 | 1 | TACTICAL_OVERVIEW_ZOOM_STEP_RANGE | 0002002a, 0002014e-00020161 | 縮放步長增量，最後一格縮成每格 4 像素 |
| local:fd2_open_tactical_overview_zoom:iVar6 | 0x380 | 1 | TACTICAL_OVERVIEW_TALL_MAP_ZOOM_STEP_RANGE | 00020055-00020063, 0002014e-00020161 | 高地圖的縮放步長增量，最後一格縮成每格 3 像素 |
| m:b:ptr:f:runtime_char[]+0x1f | 0xa | 1 | RACE_DRAGON | 00020246, 0002024a | race_id 為龍的單位不畫 |
| m:f:drop_record.kind | 0x1 | 1 | DROP_GOLD | 000191d0, 00019429, 0001942c | 撿取種類：金錢 |
| m:g:data_fd2_battle_map_height_tiles | 0x28 | 1 | TACTICAL_OVERVIEW_SHORT_MAP_MAX_ROWS | 00020055, 0002005c | 以每格 4 像素顯示的最高地圖（有號比較，寫 (int) 轉型） |
| m:g:data_fd2_battle_map_width_tiles | 0x3 | 1 | TACTICAL_OVERVIEW_TALL_MAP_TILE_PIXELS | 0002005e, 000201f3-000201f9 | 高地圖每格的像素數 |
| m:g:data_fd2_battle_map_width_tiles | 0x4 | 1 | TACTICAL_OVERVIEW_TILE_PIXELS | 0002001b, 000201f3-000201f9, 0002024f | 每格的像素數，也是方塊大小 |
| ret:fd2_field_menu_status_save_load_quit_dispatch | 0xffffffff | 1 | FIELD_COMMAND_LEAVE_BATTLEFIELD | 0001a301, 0001a306, 00016ff2, 000118ce-000118d5 | 確認離開戰場，經場上選單迴圈原樣傳出 |
| ret:fd2_get_inventory_slot_item_id | 0xb5 | 1 | GAME_TEXT_ITEM_NAME_BASE | 00019320, 00019372-0001937b | 換下的道具的名稱文字頁 |
| ret:fd2_settings_menu_input_step | 0xffffffff | 1 | MENU_SELECT_CANCELLED | 0001781d, 0001782e, 00019ecb-00019ed2, 00019eee, 00019ef1 | 設定選單輸入步驟的取消結果（Esc），沿用 HEAD 的 enum menu_select_result |

## 個別決定

| key | src/ 寫法 | 說明 |
| --- | --- | --- |
| D:000191dd:1 | GAME_TEXT_ITEM_NAME_BASE | 撿到的道具的名稱文字頁 |
| D:00020118:1 | sizeof(tile_sheet_header) | 跳過 24 像素圖塊庫的檔頭 |
| D:0001a008:1 | offsetof(save_battle_state, roster) | 名冊在戰場存檔中的位置 |
| D:0001a02e:1 | offsetof(save_battle_state, battle_chars) | 戰場角色陣列在戰場存檔中的位置 |
| D:0001a045:1 | offsetof(save_battle_state, tile_event_flags) | 格事件旗標在戰場存檔中的位置 |
| D:0001a054:1 | offsetof(save_battle_state, scalars) | 純量區的基底 |
| M:00019fcd:W | SAVE_SLOT_AREA_OFFSET + offsetof(save_slot_record, chapter_id) | slot 0 的章號 |
| M:00019fd4:W | SAVE_SLOT_AREA_OFFSET + 1 * SAVE_SLOT_SIZE + offsetof(save_slot_record, chapter_id) | slot 1 的章號 |
| M:00019fdb:W | SAVE_SLOT_AREA_OFFSET + 2 * SAVE_SLOT_SIZE + offsetof(save_slot_record, chapter_id) | slot 2 的章號 |
| M:00019fe2:W | SAVE_SLOT_AREA_OFFSET + 3 * SAVE_SLOT_SIZE + offsetof(save_slot_record, chapter_id) | slot 3 的章號 |
| M:0001a060:W | offsetof(save_battle_scalars, turn_counter) | 存入回合數 |
| M:0001a068:W | offsetof(save_battle_scalars, runtime_char_count) | 存入戰場陣列筆數 |
| M:0001a071:W | offsetof(save_battle_scalars, chapter_id) | 存入章號 |
| M:0001a07a:W | offsetof(save_battle_scalars, view_window_origin_x) | 存入視窗原點 x |
| M:0001a083:W | offsetof(save_battle_scalars, view_window_origin_y) | 存入視窗原點 y |
| M:0001a08c:W | offsetof(save_battle_scalars, cursor_world_x) | 存入游標世界 x |
| M:0001a095:W | offsetof(save_battle_scalars, cursor_world_y) | 存入游標世界 y |
| M:0001a09e:W | offsetof(save_battle_scalars, cursor_screen_x) | 存入游標畫面 x |
| M:0001a0a7:W | offsetof(save_battle_scalars, cursor_screen_y) | 存入游標畫面 y |
| M:0001a0b0:W | offsetof(save_battle_scalars, party_member_count) | 存入名冊人數 |
| M:0001a0b9:W | offsetof(save_battle_scalars, party_gold) | 存入隊伍金錢 |
| M:0001a0c2:W | offsetof(save_battle_scalars, game_speed_flag) | 存入遊戲速度 |
| M:0001a0cb:W | offsetof(save_battle_scalars, terrain_hud_user_enabled) | 存入地形資訊顯示 |
| M:0001a0d4:W | offsetof(save_battle_scalars, bgm_enabled_flag) | 存入背景音樂開關 |
| M:0001a0dd:W | offsetof(save_battle_scalars, sfx_enabled_flag) | 存入音效開關 |

## 紀錄對應

| key | src/ 寫法 | 說明 |
| --- | --- | --- |
| I:000190e6:1 | TILE_ATTR_PICKUP_MASK | 寶物種類欄的遮罩 |
| I:00019125:1 | TILE_ATTR_PICKUP_CHEST | 寶物格是寶箱（為 0 時是埋藏的寶物） |
| I:0001918a:1 | DIALOG_PROMPT_CONFIRMED | 是否問句的確認鍵結果 |
| D:000191dd:1 | GAME_TEXT_ITEM_NAME_BASE | 撿到的道具的名稱文字頁 |
| I:000191e8:1 | TILE_ATTR_PICKUP_CHEST | 寶物格是寶箱（為 0 時是埋藏的寶物） |
| I:000192e4:1 | DIALOG_PROMPT_CONFIRMED | 是否問句的確認鍵結果 |
| I:00019376:1 | GAME_TEXT_ITEM_NAME_BASE | 換下的道具的名稱文字頁 |
| I:00019429:1 | DROP_GOLD | 撿取種類：金錢 |
| I:00019436:1 | TILE_ATTR_PICKUP_CHEST | 寶物格是寶箱（為 0 時是埋藏的寶物） |
| I:0001947d:1 | TILE_ATTR_PICKUP_CHEST | 寶物格是寶箱（為 0 時是埋藏的寶物） |
| I:00019eee:1 | MENU_SELECT_CANCELLED | 設定選單輸入步驟的取消結果（Esc），沿用 HEAD 的 enum menu_select_result |
| I:00019f64:1 | DIALOG_PROMPT_CONFIRMED | 是否問句的確認鍵結果 |
| I:00019fcd:1 | SAVE_SLOT_EMPTY | 沒有存檔時把四個 slot 的章號標成空 |
| M:00019fcd:W | SAVE_SLOT_AREA_OFFSET + offsetof(save_slot_record, chapter_id) | slot 0 的章號 |
| I:00019fd4:1 | SAVE_SLOT_EMPTY | 沒有存檔時把四個 slot 的章號標成空 |
| M:00019fd4:W | SAVE_SLOT_AREA_OFFSET + 1 * SAVE_SLOT_SIZE + offsetof(save_slot_record, chapter_id) | slot 1 的章號 |
| I:00019fdb:1 | SAVE_SLOT_EMPTY | 沒有存檔時把四個 slot 的章號標成空 |
| M:00019fdb:W | SAVE_SLOT_AREA_OFFSET + 2 * SAVE_SLOT_SIZE + offsetof(save_slot_record, chapter_id) | slot 2 的章號 |
| I:00019fe2:1 | SAVE_SLOT_EMPTY | 沒有存檔時把四個 slot 的章號標成空 |
| M:00019fe2:W | SAVE_SLOT_AREA_OFFSET + 3 * SAVE_SLOT_SIZE + offsetof(save_slot_record, chapter_id) | slot 3 的章號 |
| D:0001a008:1 | offsetof(save_battle_state, roster) | 名冊在戰場存檔中的位置 |
| D:0001a02e:1 | offsetof(save_battle_state, battle_chars) | 戰場角色陣列在戰場存檔中的位置 |
| D:0001a045:1 | offsetof(save_battle_state, tile_event_flags) | 格事件旗標在戰場存檔中的位置 |
| D:0001a054:1 | offsetof(save_battle_state, scalars) | 純量區的基底 |
| M:0001a060:W | offsetof(save_battle_scalars, turn_counter) | 存入回合數 |
| M:0001a068:W | offsetof(save_battle_scalars, runtime_char_count) | 存入戰場陣列筆數 |
| M:0001a071:W | offsetof(save_battle_scalars, chapter_id) | 存入章號 |
| M:0001a07a:W | offsetof(save_battle_scalars, view_window_origin_x) | 存入視窗原點 x |
| M:0001a083:W | offsetof(save_battle_scalars, view_window_origin_y) | 存入視窗原點 y |
| M:0001a08c:W | offsetof(save_battle_scalars, cursor_world_x) | 存入游標世界 x |
| M:0001a095:W | offsetof(save_battle_scalars, cursor_world_y) | 存入游標世界 y |
| M:0001a09e:W | offsetof(save_battle_scalars, cursor_screen_x) | 存入游標畫面 x |
| M:0001a0a7:W | offsetof(save_battle_scalars, cursor_screen_y) | 存入游標畫面 y |
| M:0001a0b0:W | offsetof(save_battle_scalars, party_member_count) | 存入名冊人數 |
| M:0001a0b9:W | offsetof(save_battle_scalars, party_gold) | 存入隊伍金錢 |
| M:0001a0c2:W | offsetof(save_battle_scalars, game_speed_flag) | 存入遊戲速度 |
| M:0001a0cb:W | offsetof(save_battle_scalars, terrain_hud_user_enabled) | 存入地形資訊顯示 |
| M:0001a0d4:W | offsetof(save_battle_scalars, bgm_enabled_flag) | 存入背景音樂開關 |
| M:0001a0dd:W | offsetof(save_battle_scalars, sfx_enabled_flag) | 存入音效開關 |
| I:0001a1f4:1 | DIALOG_PROMPT_CONFIRMED | 是否問句的確認鍵結果 |
| I:0001a2a5:1 | DIALOG_PROMPT_CONFIRMED | 是否問句的確認鍵結果 |
| I:0001a301:1 | FIELD_COMMAND_LEAVE_BATTLEFIELD | 確認離開戰場，經場上選單迴圈原樣傳出 |
| I:0002001b:1 | TACTICAL_OVERVIEW_TILE_PIXELS | 每格的像素數，也是方塊大小 |
| I:0002002a:1 | TACTICAL_OVERVIEW_ZOOM_STEP_RANGE | 縮放步長增量，最後一格縮成每格 4 像素 |
| I:00020032:1 | TACTICAL_OVERVIEW_COLOR_PHASE_MAX | 顏色相位的初值等於上界 |
| I:00020055:1 | TACTICAL_OVERVIEW_SHORT_MAP_MAX_ROWS | 以每格 4 像素顯示的最高地圖（有號比較，寫 (int) 轉型） |
| I:0002005e:1 | TACTICAL_OVERVIEW_TALL_MAP_TILE_PIXELS | 高地圖每格的像素數 |
| I:00020063:1 | TACTICAL_OVERVIEW_TALL_MAP_ZOOM_STEP_RANGE | 高地圖的縮放步長增量，最後一格縮成每格 3 像素 |
| D:00020118:1 | sizeof(tile_sheet_header) | 跳過 24 像素圖塊庫的檔頭 |
| I:00020161:1 | SCALED_BLIT_FP_PIXEL | 縮放步長的 1:1 基底 |
| I:000201e5:1 | TACTICAL_OVERVIEW_REPAINT_TICKS | 重畫間隔的 BIOS tick 數（有號比較，寫成 > (int)TACTICAL_OVERVIEW_REPAINT_TICKS - 1） |
| I:0002024a:1 | RACE_DRAGON | race_id 為龍的單位不畫 |
| I:00020264:1 | SCREEN_HEIGHT / 2 | 畫面中心的 y |
| I:00020270:1 | SCREEN_WIDTH / 2 | 畫面中心的 x |
| I:0002028a:1 | TACTICAL_OVERVIEW_CURSOR_COLOR_BASE | 游標方塊的調色盤基底色 |
| I:00020296:1 | SCREEN_HEIGHT / 2 | 畫面中心的 y |
| I:000202a4:1 | SCREEN_WIDTH / 2 | 畫面中心的 x |
| I:000202c3:1 | TACTICAL_OVERVIEW_COLOR_PHASE_MAX | 顏色相位的上界（有號比較，寫 (int) 轉型） |
| I:00020320:1 | SCALED_BLIT_FP_PIXEL | 縮放步長的 1:1 基底 |
