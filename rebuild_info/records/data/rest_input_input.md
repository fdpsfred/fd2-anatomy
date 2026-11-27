# rest_input_input
判斷者：agent-design
審核者：agent-review
審核結果：通過

## 設計

本單位是 src/input/input.c 中其他單位沒有列為候選的必要紀錄，加上 object2_00053a81 退回的 INT 16h 按鍵掃描碼（那些紀錄有一部分在 src/field/chtrans.c、src/save/save.c、src/dialog/dialog.c、src/anim/aniend.c）。逐一讀過的函式：`fd2_check_keyboard_buffer_nonempty`（0x10620）、`fd2_clear_keyboard_buffer`（0x4E031）、`fd2_wait_for_input_with_idle`（0x11AA8）、`fd2_wait_for_input_v2`（0x12DAC）、`fd2_wait_for_input_dialog_with_blink`（0x16C57）、`fd2_wait_input_with_dialog_repaint`（0x17898）、`fd2_wait_input_with_status_panel_repaint`（0x18B84）、`fd2_wait_input_with_chapter_dialog_blink`（0x2D85F）、`fd2_wait_input_with_recruitment_repaint`（0x32004）、`fd2_wait_for_action_target_input`（0x115B6），以及掃描碼比較所在的 `fd2_chapter_transition_menu`（0x2CE2D-0x2CF0B）、`fd2_save_slot_selector_ui`（0x30669-0x3071D）、`fd2_text_dialog_typewriter_loop`（0x19D7C-0x19DE2）、`fd2_title_attract_and_main_menu`（0x1FE63-0x1FECD）。分成九類：

1. **INT 16h 掃描碼：input.h 新增 `enum bios_scancode`（編排者定案由本單位定義）。** 每個讀鍵處都是 `MOV byte ptr [0x53A8E],0x10`、`int386(0x16, 0x53A8D, 0x53A8D)` 後以 `MOVZX` 讀回 AH（`data_fd2_input_key_input_mode`）再比較（例如 0x11AF7-0x11B3F、0x16DD0-0x16E18、0x2D9A7-0x2D9EF）。INT 16h AH=10h 把按鍵的掃描碼放在 AH；數字鍵盤的 Enter（與 /）在 AH 回 0xE0（BIOS 規格）。各函式都把 AH 0xE0 與 0x52 改寫成 0x1C、把 0x53 改寫成 0x01 後回傳（0x11B19-0x11B38、0x12E08-0x12E27、0x16DF2-0x16E11、0x179A4-0x179C3、0x2D9C9-0x2D9E8、0x32090-0x320BB），呼叫者再比較回傳值（0x117B0 Esc 取消、0x11629／0x1162E 空白鍵與 Enter 確認、0x1176B／0x11770 Z 與數字鍵盤 5 切換目標、0x1178D／0x117C3／0x117CF／0x117DB 四個方向鍵）。所以 0xE0 是數字鍵盤 Enter、0x52 是 Insert（數字鍵盤 0）、0x53 是 Delete（數字鍵盤 .），這兩組被當成 Enter 與 Esc；0x22 是 G 鍵（0x2CE4D，輪替樂曲），不是 F8（F8 是 0x42）。成員取這些值，另外收入後續單位要用的 F1 0x3B、F2 0x3C、Home 0x47、PgUp 0x49（rest_ui_menu_menu 的候選：`fd2_game_main_loop` 0x117F3 `CALL 0x11AA8` 的回傳在 0x119BE、0x119C3、0x119D2、0x119D7 與這些值比較），讓其他單位直接沿用、不必再加成員。成員名 `SCANCODE_<鍵名>`。
2. **`fd2_wait_for_action_target_input` 的回傳：input.h 新增 `enum target_select_result`。** 0x1170F `MOV EAX,0x1`（確認，經 0x1951B 共用尾段返回）與 0x117B9 `MOV EAX,0xffffffff`（Esc 取消）是僅有的兩個回傳值；呼叫者以是否等於 −1 判斷（rest_spell_spellsel、rest_ui_menu_menu、rest_ui_menu_status 的候選）。成員 `TARGET_RESULT_CANCELLED = -1`、`TARGET_RESULT_CONFIRMED = 1`；前綴不用 `TARGET_SELECT_`，以免與參數的 `enum target_select_mode` 混淆。src/ 兩處 `return 1;` 都編到 0x1170F（0x1174A `JZ 0x1170F`），一起換。
3. **移動消耗 0x14：table.h 新增 `enum movement_cost` 的 `MOVEMENT_COST_IMPASSABLE`。** 0x116DC `CALL fd2_get_movement_cost_table_for_job` 取得該職業的列，0x116FD-0x11702 讀出游標格地形類別的消耗，0x11706 `CMP EAX,0x14`／`JZ` 拒絕這一格當傳送目的地。`data_fd2_battle_movement_cost_table`（src/table/btltab3.c 的定義註解）把 20 記為實際上不能進入的地形。在路徑搜尋中它只是很大的消耗（推論：一般角色的移動力都小於 20，所以等於不能進入；未逐一核對每個角色的移動力），名稱與註解只寫傳送判斷這個 asm 確認的用法與「不能進入的地形」這個表內的意義。
4. **BIOS 資料區鍵盤緩衝區：沿用 common.h 的 `BIOS_KBD_HEAD`、`BIOS_KBD_TAIL`。** 0x1062F `MOV EAX,0x41a`／0x10634 `MOVSX EAX,word ptr [EAX]` 讀 head、0x1063A `MOV EAX,0x41c`／0x1063F 讀 tail，0x10642 `CMP`／0x10645 `JZ` 只做相等比較；0x4E032 `MOV ESI,0x41a`、0x4E037 讀 head、0x4E03A `MOV word ptr [ESI+0x2],AX` 寫 tail。型別維持 `volatile uint16`（見「## 後續事項」第 6 則）。
5. **畫面位址與位移：寫成 `PIXEL_ADDR` 與 `SCREEN_PITCH` 的運算式。**
   - 0x16CB9 `MOV [ESP],0xa0b4f`／0x16CC2 `MOV [ESP],0xa951f`：肖像對話的文字區起點，`PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 15, 9)` 與 `PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 95, 119)`（0xB4F = 9 × 0x140 + 15，0x951F = 119 × 0x140 + 95），與 param_fd2_display_dialog_scene_2 的寫法一致。
   - 0x16C74 `MOV [ESP+4],0x47a0`、0x16C85 `MOV [ESP+4],0x4770`（`data_fd2_battle_tile_map_ptr` 為 0 時，0x16C7C-0x16C83）：游標在文字區內的位移，第 57 列第 96 欄與第 48 欄，寫成 `57 * SCREEN_PITCH + 96`、`57 * SCREEN_PITCH + 48`（0x47A0 = 57 × 0x140 + 96）。
   - 0x16CE5、0x16D48 `ADD EAX,0x640`：游標動畫畫在上述位置下方 5 列（0x16CD8、0x16D3B 推入的列距是 0x140），寫成 `5 * SCREEN_PITCH`；按鍵後 0x16DB2-0x16DC8 以精靈 0xD 蓋回時不加這個位移。
   - 0x2D8A3 `MOV EBP,0xad430`：章節對話角落精靈的基準位址（0x2D8DD-0x2D8E3 加上角落位移後推給 `fd2_blit_sprite_with_stride_setup`），`PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 240, 169)`（0xD430 = 169 × 0x140 + 240）。
6. **游標顯示模式 1：沿用 `CURSOR_OVERLAY_CURSOR_ONLY`（object2_000514ca 交給本單位）。** 0x115DC 讀 `data_fd2_battle_cursor_overlay_mode`，0x115E5 `CMP EAX,0x1`／`JLE` 不減，大於它才 0x115EA 減 1 得掃描距離。有號比較，常數寫成 `(int)CURSOR_OVERLAY_CURSOR_ONLY`。這筆是 `plain_value`、不在候選中，因本設計改了它的寫法而在「## 個別決定」認領。
7. **保留字面的數值。**
   - 動畫步進的 tick 門檻 2（0x16D15 `CMP EAX,0x2`／`JL`、0x2D913 `CMP ESI,0x2`／`JGE`）與 3（0x178CE，有號的大於），游標動畫的分頻 3（0x16D22 `CMP EDI,0x3`）：各函式自己的動畫節奏，只出現在一個比較中；都是有號比較，換成沒有負值成員的 enum 常數還要轉型，沒有好處。
   - 角落數 4（0x2D8ED `CMP ESI,0x4`／`JGE`）：區域陣列 `corner_offs[4]` 與 `data_fd2_ui_chapter_intro_dialog_corner_offset_table_b[4]` 的元素數，header 也以字面 4 宣告這張表，保留 `4`。
   - 迷你狀態面板左右的分界欄 7（0x18B96 `CMP dword ptr [0x53AB9],0x7`／0x18B9D `JGE` 選左側 0x8ED，否則右側 0x984）：只用在這一個比較的版面數值，有號比較，保留 `7`。
8. **肖像眨眼的倒數：沿用 rest_dialog_dialog 的 `PORTRAIT_EYE_OPEN_RANDOM_STEPS`、`PORTRAIT_EYE_OPEN_BASE_STEPS`（dialog.h 的 `enum portrait_eye_blink_timing`）。** `fd2_wait_for_input_dialog_with_blink`：進入時 0x16C99 `CALL 0x4e893`（fd2_advance_rng_state）、0x16CA0 `MOV EBP,0x1e`、0x16CA8 `IDIV EBP`、0x16CAA `LEA EBP,[EDX+0x2]` 得倒數；每一步 0x16D84-0x16D89 取舊值遞減，舊值為 0 時 0x16D8B-0x16D8D `CALL 0x16559`（fd2_paint_portrait_to_dialog_area(3)） 畫閉眼幀並設旗標（0x16D95）；下一步看到旗標就 0x16D5F-0x16D61 `CALL 0x16559`（fd2_paint_portrait_to_dialog_area(0)） 畫睜眼幀，0x16D69-0x16D7A 以同樣的 `% 0x1E + 2` 重抽並清旗標。`fd2_wait_input_with_chapter_dialog_blink` 的重抽是同一套：0x2D953-0x2D955 `CALL 0x16559`（fd2_paint_portrait_to_dialog_area(0)）、0x2D95D-0x2D96E `% 0x1E + 2`、0x2D978-0x2D97D 遞減、0x2D97F-0x2D981 `CALL 0x16559`（fd2_paint_portrait_to_dialog_area(3)）。這和 rest_dialog_dialog 為 `fd2_text_dialog_typewriter_loop`（0x1997C-0x1998D）訂的眨眼倒數是同一件事，值也相同，所以這六筆（0x16CA0／0x16CAA、0x16D70／0x16D7A、0x2D964／0x2D96E）沿用那兩個名稱，不另訂。上一輪保留字面的理由（共用無號 enum 會把有號除法變成無號）不成立：除數寫成 `(int)PORTRAIT_EYE_OPEN_RANDOM_STEPS`，與 rest_dialog_dialog 在 dialog.c 的寫法相同。這個 enum 是 rest_dialog_dialog 整段插入 dialog.h 的一部分（該紀錄「## 套用」第 3 步），無法單獨照抄成「沒有才插入」的一段，所以 rest_dialog_dialog 是本單位的前置單位（「## 套用」開頭）。章節對話第一次的倒數（0x2D88F `CALL 0x4e893`、0x2D894 `MOV EDX,EAX`、0x2D896 `MOV ESI,0x32`、0x2D89B `SAR EDX,0x1f`、0x2D89E `IDIV ESI`、0x2D8A0 `LEA EDI,[EDX+0x8]`）存進的 EDI 就是 0x2D978-0x2D97D 遞減的同一個倒數，範圍 0x32、基數 8；rest_dialog_dialog 已在同一個 enum 加了 `CHAPTER_EYE_FIRST_OPEN_RANDOM_STEPS = 0x32`、`CHAPTER_EYE_FIRST_OPEN_BASE_STEPS = 8`（該紀錄設計第 9 項），本單位沿用：除數寫成 `(int)CHAPTER_EYE_FIRST_OPEN_RANDOM_STEPS`（0x2D89E 是有號 IDIV），基數寫 `CHAPTER_EYE_FIRST_OPEN_BASE_STEPS`。
9. **範圍標記「不在範圍內」：照抄 rest_battle_btl_aitg 的 `enum battle_tile_range_mark`（battle.h），本單位認領 I:0001173f:1。** `fd2_wait_for_action_target_input` 在 0x11722-0x1173A 以 `(cursor_world_y × map_width + cursor_world_x) × 4 + 7` 讀 `data_fd2_battle_tile_map_ptr`（0x11734 [0x53A51]）的 byte，即 `battle_tile.range_mark`（tile map + 4 + 格序 × 4 + 3），0x1173F `CMP EBX,0xff`／0x11745 `JZ 0x117a9` 遇到「不在範圍內」就不收這一格。rest_battle_btl_aitg 已把這個值拆成不受 `enum battle_tile_flag` 衝突影響的獨立一段（它的「## 套用」第 3 步），並在交出的事項說明這筆不在它的候選中；本單位照抄那一段（逐字相同，沒有才插入），第 639 行的 `0xff` 寫 `BATTLE_TILE_NOT_IN_RANGE`。

退回：
- 游標動畫的精靈索引 0x12（I:00016c6d:1）、結束值 0x14（I:00016d2a:1）與選單畫面圖集的角落精靈基底 3（D:0002d8f2:1，0x2D8F2 `LEA EDX,[ESI+ESI*1+0x3]`，0x2D8CE-0x2D8D3 以 [0x54147] 查表）退回 `consts_ui_sprite_index`，同 param_fd2_blit_sheet_sprite_at_offset 的處理。

## 型別、長度、邊界與依據

- 本單位的 ghidra.tsv 沒有項目，「## Ghidra 標籤」表沒有列（0x41A、0x41C 的四筆引用已由 _unowned_below_image 處置為保留引用）。
- 不新增 struct、陣列或全域；本單位沒有 src/ 全域（0x41A／0x41C 是 BIOS 資料區的硬體位址，由 common.h 的巨集存取），「## 全域型別」一節省略。
- `enum bios_scancode`：新 enum，最大值 0xE0。沒有任何參數、回傳或欄位以 `/* enum bios_scancode */` 註明它（各讀鍵函式的回傳是 `int`，AH 是 `union REGS` 的 `.h.ah`，不能註明），Ghidra 端新建時取放得下的最小大小 1 byte，與 AH 一致。使用處都是 byte 的寫入（`MOV byte ptr [0x53A8E],0x1c`）或 `MOVZX` 後的等值比較（`JZ`／`JNZ`），號性不影響指令；`int scancode == 常數` 變成無號比較，但等值比較的指令相同。
- `enum target_select_result`：新 enum，有負值成員，常數是有號 int。`fd2_wait_for_action_target_input` 的回傳註明 `int /* enum target_select_result */`，Ghidra 端新建時取註明的 4 byte；回傳仍在 EAX，storage 不變。原型改變後腳本也會套參數 `mode` 的 `/* enum target_select_mode */`：Ghidra 中 `/fd2/input/target_select_mode` 現在是 4 byte，與 `int` 相同，不需手動。
- `enum movement_cost`：新 enum，值 0x14，沒有註明處，Ghidra 新建 1 byte。0x11702 `MOVZX` byte 後等值比較。
- `PIXEL_ADDR(...)`、`57 * SCREEN_PITCH + 96` 等：編譯期常數，值與原字面相同（見設計第 5 類的算式），加到 `uint32` 上，型別不變。
- `(int)CURSOR_OVERLAY_CURSOR_ONLY`：0x115E8 `JLE` 有號，轉型保持有號比較。
- `(int)PORTRAIT_EYE_OPEN_RANDOM_STEPS`、`PORTRAIT_EYE_OPEN_BASE_STEPS`、`(int)CHAPTER_EYE_FIRST_OPEN_RANDOM_STEPS`、`CHAPTER_EYE_FIRST_OPEN_BASE_STEPS`：原版是有號 `IDIV`（0x16CA8、0x16D78、0x2D96C、0x2D89E）。src/input/input.c 這四處的被除數 `rng_val` 是 `uint32`（`fd2_advance_rng_state` 在 battle.h 宣告回傳 `uint32`），`uint32 % int` 依常用算術轉換仍是無號除法，與 HEAD 的 `% 30`、`% 0x1E`、`% 0x32` 相同，所以轉型不改變重建版的程式碼；轉型是為了與 dialog.c 的寫法一致，並在被除數改成有號時保持有號除法。基數加到 `int` 再存回 `int blink_countdown`，與原本的 `+ 2`、`+ 8` 位元相同。0x32 與 8 都放得下 rest_dialog_dialog 為這個 enum 定的大小（該紀錄「## 型別、長度、邊界與依據」）。
- `BATTLE_TILE_NOT_IN_RANGE`：無號 enum，最大值 0xFF；0x1173A `MOVZX` byte 後 0x1173F 等值比較（`JZ`），號性不影響指令。`!= BATTLE_TILE_NOT_IN_RANGE` 與 `!= 0xff` 的常數值相同。
- 預期 FD2.EXE 逐 byte 不變：所有替換都是值相同的常數。

## 後續事項

followups.tsv 沒有第 1 階段留給本票的線索。已 commit 的紀錄交給本單位的事項：

1. object2_00053a81.md「## 交出的事項」（掃描碼共用定義，0x11B12／0x11B19、0x30669／0x30670、0x19D7C／0x19D83、0x2CE2D／0x2CE34、0x1FE63）：成立，編排者定案由本單位定義；本單位在 input.h 新增 `enum bios_scancode`（設計第 1 類），只換本單位候選中的字面值。0x2CE4D 的 0x22 是 G 鍵，src/field/chtrans.c 第 248 行標頭的「F8」改成「G」（套用第 10 項）。依據：00011b12, 00011b19, 00030669, 00030670, 00019d7c, 00019d83, 0002ce2d, 0002ce34, 0002ce4d, 0001fe63。
2. object2_00053a81.md「## 決定」退回的 I:00018b96:1（0x7）：成立，屬於本單位；保留字面 `7`（設計第 7 類）。依據：00018b96, 00018b9d。
3. object2_00053a4d.md「## 交出的事項」（I:00016c74:1、I:00016c85:1）：成立，寫成 `57 * SCREEN_PITCH + 96`、`57 * SCREEN_PITCH + 48`（設計第 5 類）。區域變數 `blink_period`／`pos_offset` 名稱互換的問題該紀錄已交給第 36 張，本單位不改名。依據：00016c74, 00016c7c, 00016c85。
4. param_fd2_display_dialog_scene_2.md「## 交出的事項」（src/input/input.c 第 359 行的 0xA951F）：成立，寫成 `PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 95, 119)`；同一函式的 0xA0B4F 一併寫成 `PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 15, 9)`。依據：00016cad, 00016cb9, 00016cc2。
5. object2_000514ca.md「## 交出的事項」（0x115E5 的 1）：成立，0x115DC-0x115EA 讀 `data_fd2_battle_cursor_overlay_mode`、大於 1 才減 1；寫成 `(int)CURSOR_OVERLAY_CURSOR_ONLY`（設計第 6 類），I:000115e5:1 在「## 個別決定」認領。區域變數 `anim_phase_ref` 的改名依該項留給逐函式改寫。依據：000115dc, 000115e5, 000115e8, 000115ea。
6. _unowned_below_image.md 第 54 則（`BIOS_KBD_HEAD`／`BIOS_KBD_TAIL` 的號性）：確認維持 `volatile uint16`。0x10634、0x1063F 的 `MOVSX` 結果只在 0x10642 `CMP`／0x10645 `JZ` 做相等比較，有號或無號延伸結果相同；0x4E037／0x4E03A 以 16 bit 原樣複製，沒有號性。依據：00010634, 0001063f, 00010642, 00010645, 0004e037, 0004e03a。
7. rest_battle_btl_aitg.md「## 交出的事項」（未 commit、未審核；第 52 行把 I:0001173f:1 的歸屬交給編排者，建議由本單位照抄它「## 套用」第 3 步的整段後自行認領）：成立，本單位認領。0x1173A-0x11745 讀 `range_mark` 與 0xFF 比較；那一段 `enum battle_tile_range_mark` 已與 `enum battle_tile_flag` 的衝突分開，照抄不依賴任何定案。本單位照抄整段（「## 套用」第 5 步，沒有才插入、已有就核對逐字相同），第 639 行寫 `BATTLE_TILE_NOT_IN_RANGE`（設計第 9 類）。依據：00011722, 00011734, 0001173a, 0001173f, 00011745。
8. param_fd2_blit_sheet_sprite_at_offset.md「## 交出的事項」（游標動畫 0x12～0x13，0x16C6D 初值與 0x16D2A 結束值一併命名）：同意，I:00016c6d:1、I:00016d2a:1 退回 `consts_ui_sprite_index`。依據：00016c6d, 00016d2a, 00016d2f, 00016d34。
9. rest_dialog_dialog.md「## 交出的事項」（未 commit、未審核；fd2_wait_for_input_dialog_with_blink 的眨眼倒數，0x16CA0、0x16CAA、0x16D70、0x16D7A）：成立。0x16C99-0x16CAA 與 0x16D69-0x16D7A 都是 亂數 `IDIV 0x1E` 後 `+ 2`，0x16D8B 閉眼、0x16D61 睜眼，與 fd2_text_dialog_typewriter_loop 的眨眼倒數同義，寫成 `(int)PORTRAIT_EYE_OPEN_RANDOM_STEPS` 與 `PORTRAIT_EYE_OPEN_BASE_STEPS`，rest_dialog_dialog 列為前置單位（設計第 8 類）。該項說「另一處抽亂數的位置由該單位核對」：fd2_wait_input_with_chapter_dialog_blink 的重抽（0x2D95D-0x2D96E，`% 0x1E + 2`，前後是 0x2D955 睜眼與 0x2D981 閉眼）是同一種眨眼，一併沿用；同函式第一次的倒數（0x2D88F-0x2D8A0，`% 0x32 + 8`）是同一個倒數的初值，rest_dialog_dialog 已為它在該 enum 加成員，處理見第 10 則。0xA0B4F／0xA951F 已依 param_fd2_display_dialog_scene_2 寫成同樣的 `PIXEL_ADDR`（第 4 則）。依據：00016c99, 00016ca0, 00016ca8, 00016caa, 00016d61, 00016d70, 00016d78, 00016d7a, 00016d8d, 0002d955, 0002d964, 0002d96c, 0002d96e, 0002d981, 0002d896, 0002d8a0。
10. rest_dialog_dialog.md「## 後續事項」第 14 則與「## 交出的事項」給本單位的一項（未 commit、未審核；fd2_wait_input_with_chapter_dialog_blink 第一次的倒數，0x2D896、0x2D8A0，請把 src/input/input.c 第 162 行改寫成 `blink_countdown = (int)(rng_val % (int)CHAPTER_EYE_FIRST_OPEN_RANDOM_STEPS) + CHAPTER_EYE_FIRST_OPEN_BASE_STEPS;`）：成立。核對 byte：0x2D88F `E8 FF0F0200`（CALL 0x4E893，fd2_advance_rng_state）、0x2D894 `89 C2`（MOV EDX,EAX）、0x2D896 `BE 32000000`（MOV ESI,0x32）、0x2D89B `C1 FA 1F`（SAR EDX,0x1f）、0x2D89E `F7 FE`（IDIV ESI，有號）、0x2D8A0 `8D 7A 08`（LEA EDI,[EDX+0x8]）；EDI 是 0x2D978-0x2D97D 遞減、到 0 時 0x2D97F-0x2D981 畫閉眼幀的同一個倒數。I:0002d896:1 寫 `(int)CHAPTER_EYE_FIRST_OPEN_RANDOM_STEPS`、D:0002d8a0:1 寫 `CHAPTER_EYE_FIRST_OPEN_BASE_STEPS`（設計第 8 類），套用第 6 項照該項改寫第 162 行。這兩個成員在 rest_dialog_dialog 整段插入的 enum 中，已列為前置單位，不增加依賴。依據：0002d88f, 0002d896, 0002d89b, 0002d89e, 0002d8a0, 0002d978, 0002d97d。

## 重大翻案

- src/input/input.c 的註解把 0x52、0x53 說成字母 'R'、'S'，`fd2_wait_input_with_dialog_repaint` 的標頭更說成 Down、Right；其實它們是 INT 16h 回傳的 Insert 與 Delete 掃描碼（AH），遊戲把 Insert 和數字鍵盤 Enter（0xE0）當 Enter、把 Delete 當 Esc（0x11B20、0x11B33、0x179AB、0x179BE）。
- src/field/chtrans.c `fd2_chapter_transition_menu` 標頭說 F8 輪替樂曲，其實按的是 G 鍵（掃描碼 0x22；F8 是 0x42）（0x2CE4D）。

## 交出的事項

- 給 rest_ui_menu_menu、rest_spell_spellsel、rest_ui_menu_status、rest_ui_menu_chintro、rest_ui_menu_menucfg、rest_ui_menu_promote、rest_ui_menu_shop（編排者定案的沿用）：掃描碼用 input.h 的 `enum bios_scancode`（整段見「## 套用」第 1 項）：`SCANCODE_ESC` 0x01、`SCANCODE_ENTER` 0x1C、`SCANCODE_G` 0x22、`SCANCODE_Z` 0x2C、`SCANCODE_SPACE` 0x39、`SCANCODE_F1` 0x3B、`SCANCODE_F2` 0x3C、`SCANCODE_HOME` 0x47、`SCANCODE_UP` 0x48、`SCANCODE_PAGE_UP` 0x49、`SCANCODE_LEFT` 0x4B、`SCANCODE_KEYPAD_5` 0x4C、`SCANCODE_RIGHT` 0x4D、`SCANCODE_DOWN` 0x50、`SCANCODE_INSERT` 0x52、`SCANCODE_DELETE` 0x53、`SCANCODE_KEYPAD_ENTER` 0xE0。enum 沒有負值成員，與有號運算元做大小比較時要轉型（等值比較不必）。這些單位在本單位 commit 後才能用這些名稱（例如 rest_ui_menu_menu 的 0x119BE、0x119C3、0x119D2、0x119D7）。
- 給 rest_spell_spellsel、rest_ui_menu_menu、rest_ui_menu_status：`fd2_wait_for_action_target_input` 回傳的 −1 用 input.h 的 `TARGET_RESULT_CANCELLED`（`enum target_select_result`，有負值成員，常數是有號 int）；本單位的定義依據 0x1170F、0x117B9。
- 給 rest_dialog_dialog（未 commit、未審核）：本單位沿用 `PORTRAIT_EYE_OPEN_RANDOM_STEPS`、`PORTRAIT_EYE_OPEN_BASE_STEPS` 的位置除了 fd2_wait_for_input_dialog_with_blink（0x16CA0、0x16CAA、0x16D70、0x16D7A），還有 fd2_wait_input_with_chapter_dialog_blink 每次眨眼後的重抽（0x2D964、0x2D96E，前後是 0x2D955 睜眼、0x2D981 閉眼）；該單位 dialog.h 那一段的 enum 註解與 `PORTRAIT_EYE_OPEN_BASE_STEPS` 的成員註解只列 fd2_wait_for_input_dialog_with_blink 與 fd2_text_dialog_typewriter_loop，可在該單位的整段中補上這個函式（本單位不改那一段的文字；該單位現行紀錄已補上）。依據：0002d955, 0002d964, 0002d96e, 0002d981。
- 給第 36 張（逐函式改寫）：原版三處眨眼倒數都是有號除法（0x16CA5 `SAR EDX,0x1f`／0x16CA8 `IDIV`、0x16D75／0x16D78、0x2D969／0x2D96C，章節對話第一次的 0x2D89B／0x2D89E 也是），src/input/input.c 第 162、196、354、392 行的被除數 `rng_val` 卻是 `uint32`，C 語意是無號除法。推論（未讀 fd2_advance_rng_state 的值域、未讀重建版的指令）：亂數小於 0x80000000 時兩者結果相同；要與原版的指令一致，可把 `rng_val` 改成 `int` 或寫成 `(int)fd2_advance_rng_state() % ...`（dialog.c 第 947 行的寫法）。本單位只換常數，不改被除數的型別。
- 給 consts_ui_sprite_index：I:00016c6d:1（0x16C6D `MOV ESI,0x12`，UI 精靈表 [0x53A81] 游標動畫第一格）、I:00016d2a:1（0x16D2A `CMP ESI,0x14`，循環的結束值）、D:0002d8f2:1（0x2D8F2 `LEA EDX,[ESI+ESI*1+0x3]`，選單畫面圖集 [0x54147] 的角落精靈基底 3，選中的角落再加 1，0x2D8FE）退回；src/input/input.c 第 344、378、379 行（0x12、0x14）與第 169 行（`i * 2 + 3`）由該單位改寫。
- 給編排者：`chapter_intro_metadata_entry.hotkey_scancode`（object3_00060000，0x2CEE3 讀出後與 AH 比較）的值是 `enum bios_scancode`，欄位可加 `/* enum bios_scancode */`（1 byte，與本 enum 在 Ghidra 的大小相同）；該單位已 commit，由編排者決定是否安排重看。
- 給第 36 張（逐函式改寫）：Ghidra 中 `fd2_chapter_transition_menu`（0x2CAD7）的 plate 把 0x22 寫成 F8、把 0xE0／0x52 寫成 PgUp／numpad-0、把 0x4D、0x4B 寫成 ←、→（0x4D 是 →、0x4B 是 ←），與 src/ 標頭對齊時一併改正。依據：0002ce34, 0002ce3c, 0002ce4d, 0002ce7a, 0002ceac。

## 套用

**前置單位**：rest_dialog_dialog（第 6 項的眨眼倒數沿用它在 `src/include/dialog.h` 新增的 `enum portrait_eye_blink_timing` 的 `PORTRAIT_EYE_OPEN_RANDOM_STEPS`、`PORTRAIT_EYE_OPEN_BASE_STEPS`、`CHAPTER_EYE_FIRST_OPEN_RANDOM_STEPS`、`CHAPTER_EYE_FIRST_OPEN_BASE_STEPS`；那一段是它整段插入的一部分，本單位無法單獨照抄）。該單位 commit 前回報 blocked。第 12 項的 `enum battle_tile_range_mark` 與 rest_battle_btl_aitg 等單位共用，依「沒有才插入」的規則套用，不是前置條件。其他用到的既有名稱 `BIOS_KBD_HEAD`、`BIOS_KBD_TAIL`（common.h）、`PIXEL_ADDR`、`SCREEN_BASE`、`SCREEN_PITCH`（gfx.h）、`CURSOR_OVERLAY_CURSOR_ONLY`（battle.h）都已在 HEAD 的 header 中；新增的 `enum bios_scancode`、`enum target_select_result`、`enum movement_cost` 只有本單位定義。

src/ 修改只是新增 enum、改一個原型的註明與把字面值換成值相同的常數，FD2.EXE 預期逐 byte 不變，以 `apply.py gate` 判定（應為 identical）；任何一項使 FD2.EXE 改變時，還原那一項並回報 blocked。行號是 HEAD 的行號，以引號中的原文定位；同一行的其他文字若已被別的單位改寫，只替換本項指名的那個值。

1. `src/include/input.h`：在 `/* Mode argument of fd2_wait_for_action_target_input: when the confirm key` 這一行之前插入下面這一段（段後空一行）：

```c
/* Keyboard scan codes as INT 16h AH=10h (BIOS_KBD_READ_EXTENDED_KEY) leaves
 * them in AH, i.e. in data_fd2_input_key_input_mode. The key-reading wait
 * routines of src/input/input.c fold SCANCODE_KEYPAD_ENTER and
 * SCANCODE_INSERT into SCANCODE_ENTER and SCANCODE_DELETE into SCANCODE_ESC
 * before they return this byte. */
enum bios_scancode {
    SCANCODE_ESC          = 0x01,
    SCANCODE_ENTER        = 0x1C,
    SCANCODE_G            = 0x22,
    SCANCODE_Z            = 0x2C,
    SCANCODE_SPACE        = 0x39,
    SCANCODE_F1           = 0x3B,
    SCANCODE_F2           = 0x3C,
    SCANCODE_HOME         = 0x47, /* also keypad 7 */
    SCANCODE_UP           = 0x48, /* also keypad 8 */
    SCANCODE_PAGE_UP      = 0x49, /* also keypad 9 */
    SCANCODE_LEFT         = 0x4B, /* also keypad 4 */
    SCANCODE_KEYPAD_5     = 0x4C,
    SCANCODE_RIGHT        = 0x4D, /* also keypad 6 */
    SCANCODE_DOWN         = 0x50, /* also keypad 2 */
    SCANCODE_INSERT       = 0x52, /* also keypad 0 */
    SCANCODE_DELETE       = 0x53, /* also keypad . */
    SCANCODE_KEYPAD_ENTER = 0xE0  /* AH of keypad Enter (and keypad /) */
};

```

2. `src/include/input.h`：在 `/* ---- globals ---- */` 這一行之前插入下面這一段（段後空一行）：

```c
/* Return value of fd2_wait_for_action_target_input. */
enum target_select_result {
    TARGET_RESULT_CANCELLED = -1, /* Esc (or Delete) */
    TARGET_RESULT_CONFIRMED = 1   /* the confirm key accepted the cursor tile */
};

```

3. `src/include/input.h` 原型 `int fd2_wait_for_action_target_input(int /* enum target_select_mode */ mode, uint32 n_options, uint8 *pTarget_array);` → `int /* enum target_select_result */ fd2_wait_for_action_target_input(int /* enum target_select_mode */ mode, uint32 n_options, uint8 *pTarget_array);`。
4. `src/include/table.h`：在 `/* ---- globals ---- */` 這一行之前插入下面這一段（段後空一行）：

```c
/* Entry of data_fd2_battle_movement_cost_table for terrain the job cannot
 * enter; fd2_wait_for_action_target_input refuses such a tile as a teleport
 * destination (TARGET_SELECT_TELEPORT_DEST). */
enum movement_cost {
    MOVEMENT_COST_IMPASSABLE = 0x14
};

```

5. `src/input/input.c` 讀鍵後的改寫（六個函式，每處只換指名的值）：
   - `fd2_wait_input_with_recruitment_repaint`：第 124 行 `== 0xE0` → `== SCANCODE_KEYPAD_ENTER`；第 125 行 `== 0x52` → `== SCANCODE_INSERT`；第 127 行 `= 0x1C;` → `= SCANCODE_ENTER;`；第 129 行 `== 0x53` → `== SCANCODE_DELETE`；第 130 行 `= 0x01;` → `= SCANCODE_ESC;`。第 126 行的 `' '` 不改（那是 AL 的 ASCII）。
   - `fd2_wait_input_with_chapter_dialog_blink`：第 214、215、216、218、219 行同上（`0xE0`、`0x52`、`0x1C`、`0x53`、`0x01` 依序換成 `SCANCODE_KEYPAD_ENTER`、`SCANCODE_INSERT`、`SCANCODE_ENTER`、`SCANCODE_DELETE`、`SCANCODE_ESC`）。
   - `fd2_wait_input_with_dialog_repaint`：第 314、315、316、318、319 行同上。
   - `fd2_wait_for_input_dialog_with_blink`：第 415、416、417、419、420 行同上。
   - `fd2_wait_for_input_v2`：第 495 行 `== 0xe0` → `== SCANCODE_KEYPAD_ENTER`；第 496 行 `== 0x52` → `== SCANCODE_INSERT`；第 497 行 `= 0x1c;` → `= SCANCODE_ENTER;`；第 499 行 `== 0x53` → `== SCANCODE_DELETE`；第 500 行 `= 0x01;` → `= SCANCODE_ESC;`。
   - `fd2_wait_for_input_with_idle`：第 529、530、531、533、534 行同 `fd2_wait_for_input_v2`。
6. `src/input/input.c` 其他：
   - 第 174 行 `                corner_offs[i] + 0xAD430,` → `                corner_offs[i] + PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 240, 169),`。
   - 第 347 行 `    blink_period = 0x47A0;` → `    blink_period = 57 * SCREEN_PITCH + 96;`；第 349 行 `        blink_period = 0x4770;` → `        blink_period = 57 * SCREEN_PITCH + 48;`。
   - 第 357 行 `        pos_offset = 0xA0B4F;` → `        pos_offset = PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 15, 9);`；第 359 行 `        pos_offset = 0xA951F;` → `        pos_offset = PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 95, 119);`。
   - 第 364 行 `            pos_offset + blink_period + 0x640, SCREEN_PITCH,` → `            pos_offset + blink_period + 5 * SCREEN_PITCH, SCREEN_PITCH,`；第 382 行 `                        pos_offset + blink_period + 0x640,` → `                        pos_offset + blink_period + 5 * SCREEN_PITCH,`。
   - 第 551 行 `int fd2_wait_for_action_target_input(int /* enum target_select_mode */ mode, uint32 n_options,` → `int /* enum target_select_result */ fd2_wait_for_action_target_input(int /* enum target_select_mode */ mode, uint32 n_options,`。
   - 第 573 行 `    if ((int)anim_phase_ref > 1) {` → `    if ((int)anim_phase_ref > (int)CURSOR_OVERLAY_CURSOR_ONLY) {`。
   - 第 589 行 `        if (scancode == 0x01) {` → `        if (scancode == SCANCODE_ESC) {`；第 590 行 `            return -1;` → `            return TARGET_RESULT_CANCELLED;`。
   - 第 592 行 `        if (scancode == 0x39 || scancode == 0x1c) {` → `        if (scancode == SCANCODE_SPACE || scancode == SCANCODE_ENTER) {`。
   - 第 629 行 `                if (move_cost[tile_buf[5]] == 0x14) {` → `                if (move_cost[tile_buf[5]] == MOVEMENT_COST_IMPASSABLE) {`。
   - 第 632 行與第 650 行（兩行原文都是 `                return 1;`）→ `                return TARGET_RESULT_CONFIRMED;`。
   - 第 639 行 `                       + 7) != 0xff) {` → `                       + 7) != BATTLE_TILE_NOT_IN_RANGE) {`（第 12 項的定義）。
   - 第 654 行 `        if ((scancode == 0x2c || scancode == 0x4c)` → `        if ((scancode == SCANCODE_Z || scancode == SCANCODE_KEYPAD_5)`。
   - 第 663 行 `        if (scancode == 0x48) {` → `        if (scancode == SCANCODE_UP) {`；第 665 行 `        } else if (scancode == 0x50) {` → `        } else if (scancode == SCANCODE_DOWN) {`；第 667 行 `        } else if (scancode == 0x4b) {` → `        } else if (scancode == SCANCODE_LEFT) {`；第 669 行 `        } else if (scancode == 0x4d) {` → `        } else if (scancode == SCANCODE_RIGHT) {`。
   - 第 196 行 `                blink_countdown = (int)(rng_val % 0x1E) + 2;` → `                blink_countdown = (int)(rng_val % (int)PORTRAIT_EYE_OPEN_RANDOM_STEPS) + PORTRAIT_EYE_OPEN_BASE_STEPS;`。
   - 第 354 行 `    blink_countdown = (int)(rng_val % 30) + 2;` → `    blink_countdown = (int)(rng_val % (int)PORTRAIT_EYE_OPEN_RANDOM_STEPS) + PORTRAIT_EYE_OPEN_BASE_STEPS;`；第 392 行 `                blink_countdown = (int)(rng_val % 30) + 2;` → `                blink_countdown = (int)(rng_val % (int)PORTRAIT_EYE_OPEN_RANDOM_STEPS) + PORTRAIT_EYE_OPEN_BASE_STEPS;`（兩行縮排不同，各以原文定位）。
   - 第 162 行 `    blink_countdown = (int)(rng_val % 0x32) + 8;` → `    blink_countdown = (int)(rng_val % (int)CHAPTER_EYE_FIRST_OPEN_RANDOM_STEPS) + CHAPTER_EYE_FIRST_OPEN_BASE_STEPS;`。
   - 第 344、378、379 行的 0x12／0x14 與第 169 行的 `+ 3`、第 185、288、371 行的 tick 門檻、第 168 行的 `4`、第 236 行的 `7` 不改。
7. `src/input/input.c` 註解：
   - 第 272 行 ` * On key, reads via INT 16h and remaps extended keys (E0/Down->Enter,` → ` * On key, reads via INT 16h and remaps keys (keypad Enter/Insert->Enter,`；第 273 行 ` * Right/0x53->Esc); returns the resulting scancode.` → ` * Delete->Esc); returns the resulting scancode.`。
   - 第 743 行 ` * scancodes (0xE0 / 'R' 0x52 -> 0x1C Enter; 'S' 0x53 -> 0x01 Esc). */` 換成兩行：` * scancodes (SCANCODE_KEYPAD_ENTER / SCANCODE_INSERT -> SCANCODE_ENTER;` 與 ` * SCANCODE_DELETE -> SCANCODE_ESC). */`。
8. `src/dialog/dialog.c` `fd2_text_dialog_typewriter_loop`：第 1093 行 `== 0xE0` → `== SCANCODE_KEYPAD_ENTER`；第 1094 行 `== 0x52` → `== SCANCODE_INSERT`；第 1095 行 `== 0x1C` → `== SCANCODE_ENTER`；第 1096 行 `== 0x39)` → `== SCANCODE_SPACE)`；第 1099 行 `== 0x01` → `== SCANCODE_ESC`；第 1100 行 `== 0x53)` → `== SCANCODE_DELETE)`；第 1104 行 `== 0x4B)` → `== SCANCODE_LEFT)`；第 1106 行 `== 0x4D)` → `== SCANCODE_RIGHT)`。
9. `src/anim/aniend.c` `fd2_title_attract_and_main_menu`：第 291 行 `== 0x48)` → `== SCANCODE_UP)`；第 298 行 `== 0x50)` → `== SCANCODE_DOWN)`；第 307 行 `== 0xE0` → `== SCANCODE_KEYPAD_ENTER`；第 308 行 `== 0x52)` → `== SCANCODE_INSERT)`。第 287 行的 `0x10`、第 305、306 行的 `'\r'`、`' '` 不改。
10. `src/field/chtrans.c` `fd2_chapter_transition_menu`：第 374 行 `== 0xe0` → `== SCANCODE_KEYPAD_ENTER`；第 375 行 `== 0x52)` → `== SCANCODE_INSERT)`；第 376 行 `= 0x1c;` → `= SCANCODE_ENTER;`；第 377 行 `== 0x22)` → `== SCANCODE_G)`；第 383 行 `== 0x4d)` → `== SCANCODE_RIGHT)`；第 390 行 `== 0x4b)` → `== SCANCODE_LEFT)`；第 403 行 `== 0x1c` → `== SCANCODE_ENTER`。標頭第 248 行 ` *                     5-option cursor, F8 cycles a debug BGM, a metadata` → ` *                     5-option cursor, G cycles a debug BGM, a metadata`。
11. `src/save/save.c` `fd2_save_slot_selector_ui`：第 532 行 `== 0xe0` → `== SCANCODE_KEYPAD_ENTER`；第 533 行 `== 0x52)` → `== SCANCODE_INSERT)`；第 534 行 `= 0x1c;` → `= SCANCODE_ENTER;`；第 536 行 `== 0x53)` → `== SCANCODE_DELETE)`；第 537 行 `= 1;` → `= SCANCODE_ESC;`；第 544 行 `scancode == 0x50` → `scancode == SCANCODE_DOWN`；第 550 行 `scancode == 0x48` → `scancode == SCANCODE_UP`；第 556 行 `scancode == 0x1c || scancode == 0x39` → `scancode == SCANCODE_ENTER || scancode == SCANCODE_SPACE`；第 558 行 `scancode == 1)` → `scancode == SCANCODE_ESC)`。第 544、550 行的 `3`、`0` 不改。
12. （與 rest_battle_btl_aitg、rest_util_pathfnd、rest_gfx_blittile 等單位共用的定義，逐字照抄 rest_battle_btl_aitg「## 套用」第 3 步）`src/include/battle.h`：檔中還沒有 `enum battle_tile_range_mark` 時，在 `/* Values of data_fd2_battle_tile_map_ptr that are not a tile map. */` 這一行之前插入下面這一段（段後空一行）；已有就確認逐字相同後跳過，不同就停下回報 blocked。這一步與其他單位插在同一錨點前的段落各自獨立檢查，先後依插入順序而定，不影響結果：

```c
/* Value of battle_tile.range_mark outside the marked range, written by
 * fd2_battle_reset_tile_transient_state to every tile. */
enum battle_tile_range_mark {
    BATTLE_TILE_NOT_IN_RANGE = 0xFF
};

```

13. tests/：沒有識別字改名，不需修改。

### 手動

- 無。本單位新增的三個 enum 由 `ghidra_apply.py` 在 `/fd2/input`、`/fd2/table` 新建（`bios_scancode`、`movement_cost` 1 byte，`target_select_result` 依回傳的註明 4 byte）；`battle_tile_range_mark`（`/fd2/battle`）與 `portrait_eye_blink_timing`（`/fd2/dialog`）若 Ghidra 中還沒有，同樣由腳本依 header 建立，本單位沒有以它們註明的儲存位置；`fd2_wait_for_action_target_input` 的回傳改成 `target_select_result`、參數 `mode` 維持 4 byte 的 `target_select_mode`，storage 不變。

## Ghidra 標籤

| 位址 | 標籤 | 處置 | src/ 寫法 | 依據 |
| --- | --- | --- | --- | --- |

## 決定

| 位置 | 值 | 筆數 | src/ 寫法 | 依據 | 說明 |
| --- | --- | --- | --- | --- | --- |
| m:g:data_fd2_input_int16_regs+1 | 0x1c | 10 | SCANCODE_ENTER | 00011b25, 00012e14, 00016dfe, 000179b0, 00019d8f, 0002ce41, 0002cf08, 0002d9d5, 0003067c, 000320a8 | INT 16h AH 的 Enter 掃描碼 |
| m:g:data_fd2_input_int16_regs+1 | 0x52 | 10 | SCANCODE_INSERT | 00011b20, 00012e0f, 00016df9, 000179ab, 00019d8a, 0001feca, 0002ce3c, 0002d9d0, 00030677, 00032097 | Insert（數字鍵盤 0），被當成 Enter |
| m:g:data_fd2_input_int16_regs+1 | 0xe0 | 10 | SCANCODE_KEYPAD_ENTER | 00011b19, 00012e08, 00016df2, 000179a4, 00019d83, 0001fec3, 0002ce34, 0002d9c9, 00030670, 00032090 | 數字鍵盤 Enter 的 AH |
| m:g:data_fd2_input_int16_regs+1 | 0x1 | 8 | SCANCODE_ESC | 00011b38, 00012e27, 00016e11, 000179c3, 00019dad, 0002d9e8, 0003068f, 000320bb | Esc（Delete 改寫成它） |
| m:g:data_fd2_input_int16_regs+1 | 0x53 | 8 | SCANCODE_DELETE | 00011b33, 00012e22, 00016e0c, 000179be, 00019db2, 0002d9e3, 0003068a, 000320b6 | Delete（數字鍵盤 .），被當成 Esc |
| expr:INT_ADD | 0x640 | 2 | 5 * SCREEN_PITCH | 00016cd8, 00016ce5, 00016d3b, 00016d48 | 游標動畫畫在下方 5 列 |
| expr:INT_SUB | 0x2 | 2 | 2 | 00016d15, 0002d913 | 動畫步進的 tick 門檻，有號比較，保留字面 |
| m:g:data_fd2_input_int16_regs+1 | 0x4b | 2 | SCANCODE_LEFT | 00019dcb, 0002ceac | ← |
| m:g:data_fd2_input_int16_regs+1 | 0x4d | 2 | SCANCODE_RIGHT | 00019ddf, 0002ce7a | → |
| expr:INT_SUB | 0x3 | 1 | 3 | 000178ce | 閃爍振盪器的 tick 門檻，有號比較，保留字面 |
| local:fd2_wait_for_input_dialog_with_blink:arrow_anim_div | 0x3 | 1 | 3 | 00016d21, 00016d22 | 游標動畫的分頻，保留字面 |
| local:fd2_wait_for_input_dialog_with_blink:arrow_sprite_idx | 0x12 | 1 | - | 00016c6d, 00016d34 | → consts_ui_sprite_index：UI 精靈表 [0x53A81] 的游標動畫第一格；同一張表的索引由該單位統一命名 |
| local:fd2_wait_for_input_dialog_with_blink:arrow_sprite_idx | 0x14 | 1 | - | 00016d29, 00016d2a, 00016d2f | → consts_ui_sprite_index：UI 精靈表游標動畫循環的結束值（0x12～0x13 之後）；與第一格一起由該單位命名 |
| local:fd2_wait_for_input_dialog_with_blink:blink_period | 0xa0b4f | 1 | PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 15, 9) | 00016cad, 00016cb9 | 肖像在上方時的文字區起點 |
| local:fd2_wait_for_input_dialog_with_blink:blink_period | 0xa951f | 1 | PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 95, 119) | 00016cad, 00016cc2 | 肖像在下方時的文字區起點 |
| local:fd2_wait_for_input_dialog_with_blink:blink_state | 0x1e | 1 | (int)PORTRAIT_EYE_OPEN_RANDOM_STEPS | 00016d61, 00016d69, 00016d70, 00016d78, 00016d7a, 00016d8d | 睜眼後重抽眨眼倒數的亂數範圍（rest_dialog_dialog 的名稱，有號除數） |
| local:fd2_wait_for_input_dialog_with_blink:pos_offset | 0x4770 | 1 | 57 * SCREEN_PITCH + 48 | 00016c7c, 00016c85 | 不在戰場時游標在文字區內的位移 |
| local:fd2_wait_for_input_dialog_with_blink:pos_offset | 0x47a0 | 1 | 57 * SCREEN_PITCH + 96 | 00016c74 | 戰場中游標在文字區內的位移 |
| local:fd2_wait_input_with_chapter_dialog_blink:blinking_flag | 0x1e | 1 | (int)PORTRAIT_EYE_OPEN_RANDOM_STEPS | 0002d955, 0002d95d, 0002d964, 0002d96c, 0002d96e, 0002d981 | 章節對話睜眼後重抽眨眼倒數的亂數範圍，同一種眨眼 |
| local:fd2_wait_input_with_chapter_dialog_blink:iter_or_tick | 0x4 | 1 | 4 | 0002d8ed, 0002d8f0 | 角落數，等於 corner_offs[4] 的元素數，保留字面 |
| m:b:ret:fd2_get_movement_cost_table_for_job+? | 0x14 | 1 | MOVEMENT_COST_IMPASSABLE | 000116dc, 00011702, 00011706, 00011709 | 不能進入的地形的移動消耗，不收為傳送目的地 |
| m:f:battle_tile.range_mark | 0xff | 1 | BATTLE_TILE_NOT_IN_RANGE | 0001173a, 0001173f, 00011745 | range_mark 的「不在範圍內」，照抄 rest_battle_btl_aitg 的 enum battle_tile_range_mark |
| m:g:DAT_0000046c | 0x1e | 1 | (int)PORTRAIT_EYE_OPEN_RANDOM_STEPS | 00016c99, 00016ca0, 00016ca8, 00016caa | 眨眼倒數初值的亂數範圍（rest_dialog_dialog 的名稱，有號除數） |
| m:g:DAT_0000046c | 0x32 | 1 | (int)CHAPTER_EYE_FIRST_OPEN_RANDOM_STEPS | 0002d88f, 0002d896, 0002d89b, 0002d89e, 0002d8a0 | 章節對話第一次眨眼倒數的亂數範圍（rest_dialog_dialog 的名稱，有號除數） |
| m:g:data_fd2_battle_cursor_screen_x | 0x7 | 1 | 7 | 00018b96, 00018b9d | 迷你狀態面板左右擺放的分界欄，有號比較，保留字面 |
| m:g:data_fd2_input_int16_regs+1 | 0x22 | 1 | SCANCODE_G | 0002ce4d | G 鍵（輪替樂曲），不是 F8 |
| m:g:data_fd2_input_int16_regs+1 | 0x39 | 1 | SCANCODE_SPACE | 00019d94 | 空白鍵 |
| m:g:data_fd2_input_int16_regs+1 | 0x48 | 1 | SCANCODE_UP | 0001fe63, 0001fe6f | ↑ |
| m:g:data_fd2_input_int16_regs+1 | 0x50 | 1 | SCANCODE_DOWN | 0001fe8f | ↓ |
| m:g:data_fd2_input_int16_regs+1\|ret:fd2_wait_for_input_dialog_with_blink | 0x1 | 1 | SCANCODE_ESC | 00030696, 00030718 | Esc |
| m:g:data_fd2_input_int16_regs+1\|ret:fd2_wait_for_input_dialog_with_blink | 0x1c | 1 | SCANCODE_ENTER | 00030707 | Enter |
| m:g:data_fd2_input_int16_regs+1\|ret:fd2_wait_for_input_dialog_with_blink | 0x39 | 1 | SCANCODE_SPACE | 0003070c | 空白鍵 |
| m:g:data_fd2_input_int16_regs+1\|ret:fd2_wait_for_input_dialog_with_blink | 0x48 | 1 | SCANCODE_UP | 000306d9 | ↑ |
| m:g:data_fd2_input_int16_regs+1\|ret:fd2_wait_for_input_dialog_with_blink | 0x50 | 1 | SCANCODE_DOWN | 0003069d | ↓ |
| m:stack[] | 0xad430 | 1 | PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 240, 169) | 0002d8a3, 0002d8dd-0002d8e3 | 章節對話角落精靈的基準位址 |
| ret:fd2_wait_for_action_target_input | 0x1 | 1 | TARGET_RESULT_CONFIRMED | 0001170f, 0001174a | 確認 |
| ret:fd2_wait_for_action_target_input | 0xffffffff | 1 | TARGET_RESULT_CANCELLED | 000117b0, 000117b9 | Esc 取消 |
| ret:fd2_wait_for_input_v2 | 0x1 | 1 | SCANCODE_ESC | 000117a9, 000117b0 | Esc |
| ret:fd2_wait_for_input_v2 | 0x1c | 1 | SCANCODE_ENTER | 0001162e | Enter |
| ret:fd2_wait_for_input_v2 | 0x2c | 1 | SCANCODE_Z | 0001176b | Z |
| ret:fd2_wait_for_input_v2 | 0x39 | 1 | SCANCODE_SPACE | 00011629 | 空白鍵 |
| ret:fd2_wait_for_input_v2 | 0x48 | 1 | SCANCODE_UP | 0001178d | ↑ |
| ret:fd2_wait_for_input_v2 | 0x4b | 1 | SCANCODE_LEFT | 000117cf | ← |
| ret:fd2_wait_for_input_v2 | 0x4c | 1 | SCANCODE_KEYPAD_5 | 00011770 | 數字鍵盤 5 |
| ret:fd2_wait_for_input_v2 | 0x4d | 1 | SCANCODE_RIGHT | 000117db | → |
| ret:fd2_wait_for_input_v2 | 0x50 | 1 | SCANCODE_DOWN | 000117c3 | ↓ |
| word ptr [EAX] | 0x41a | 1 | BIOS_KBD_HEAD | 0001062f, 00010634 | BIOS 鍵盤緩衝區 head 的位址 |
| word ptr [EAX] | 0x41c | 1 | BIOS_KBD_TAIL | 0001063a, 0001063f | BIOS 鍵盤緩衝區 tail 的位址 |
| word ptr [ESI] | 0x41a | 1 | BIOS_KBD_HEAD | 0004e032, 0004e037 | head 的位址（tail 在 +2） |

## 個別決定

| key | src/ 寫法 | 說明 |
| --- | --- | --- |
| M:00010634:R | BIOS_KBD_HEAD | 0x41A 的 word 讀取，只做相等比較 |
| M:0001063f:R | BIOS_KBD_TAIL | 0x41C 的 word 讀取 |
| M:0004e037:R | BIOS_KBD_HEAD | 經 ESI = 0x41A 讀 head |
| M:0004e03a:W | BIOS_KBD_TAIL | [ESI+2] = 0x41C，寫入 head 值清空緩衝區 |
| D:00016caa:1 | PORTRAIT_EYE_OPEN_BASE_STEPS | LEA EBP,[EDX+0x2]：眨眼倒數初值的基數 |
| D:00016d7a:1 | PORTRAIT_EYE_OPEN_BASE_STEPS | LEA EBP,[EDX+0x2]：睜眼後重抽倒數的基數 |
| D:0002d8a0:1 | CHAPTER_EYE_FIRST_OPEN_BASE_STEPS | LEA EDI,[EDX+0x8]：章節對話第一次眨眼倒數的基數（rest_dialog_dialog 的名稱） |
| D:0002d96e:1 | PORTRAIT_EYE_OPEN_BASE_STEPS | LEA EDI,[EDX+0x2]：章節對話睜眼後重抽倒數的基數 |
| D:0002d8f2:1 | - | → consts_ui_sprite_index：選單畫面圖集 [0x54147] 的角落精靈基底 3（每角兩格，選中加 1，0x2D8FE）；同一張圖集的索引由該單位統一命名 |
| I:000115e5:1 | (int)CURSOR_OVERLAY_CURSOR_ONLY | 游標顯示模式大於「只有游標」才減 1 得掃描距離；有號比較（JLE），常數要轉型 |

## 紀錄對應

| key | src/ 寫法 | 說明 |
| --- | --- | --- |
| I:0001062f:1 | BIOS_KBD_HEAD | BIOS 鍵盤緩衝區 head 的位址 |
| M:00010634:R | BIOS_KBD_HEAD | 0x41A 的 word 讀取，只做相等比較 |
| I:0001063a:1 | BIOS_KBD_TAIL | BIOS 鍵盤緩衝區 tail 的位址 |
| M:0001063f:R | BIOS_KBD_TAIL | 0x41C 的 word 讀取 |
| I:000115e5:1 | (int)CURSOR_OVERLAY_CURSOR_ONLY | 游標顯示模式大於「只有游標」才減 1 得掃描距離；有號比較（JLE），常數要轉型 |
| I:00011629:1 | SCANCODE_SPACE | 空白鍵 |
| I:0001162e:1 | SCANCODE_ENTER | Enter |
| I:00011706:1 | MOVEMENT_COST_IMPASSABLE | 不能進入的地形的移動消耗，不收為傳送目的地 |
| I:0001170f:1 | TARGET_RESULT_CONFIRMED | 確認 |
| I:0001173f:1 | BATTLE_TILE_NOT_IN_RANGE | range_mark 的「不在範圍內」，照抄 rest_battle_btl_aitg 的 enum battle_tile_range_mark |
| I:0001176b:1 | SCANCODE_Z | Z |
| I:00011770:1 | SCANCODE_KEYPAD_5 | 數字鍵盤 5 |
| I:0001178d:1 | SCANCODE_UP | ↑ |
| I:000117b0:1 | SCANCODE_ESC | Esc |
| I:000117b9:1 | TARGET_RESULT_CANCELLED | Esc 取消 |
| I:000117c3:1 | SCANCODE_DOWN | ↓ |
| I:000117cf:1 | SCANCODE_LEFT | ← |
| I:000117db:1 | SCANCODE_RIGHT | → |
| I:00011b19:1 | SCANCODE_KEYPAD_ENTER | 數字鍵盤 Enter 的 AH |
| I:00011b20:1 | SCANCODE_INSERT | Insert（數字鍵盤 0），被當成 Enter |
| I:00011b25:1 | SCANCODE_ENTER | INT 16h AH 的 Enter 掃描碼 |
| I:00011b33:1 | SCANCODE_DELETE | Delete（數字鍵盤 .），被當成 Esc |
| I:00011b38:1 | SCANCODE_ESC | Esc（Delete 改寫成它） |
| I:00012e08:1 | SCANCODE_KEYPAD_ENTER | 數字鍵盤 Enter 的 AH |
| I:00012e0f:1 | SCANCODE_INSERT | Insert（數字鍵盤 0），被當成 Enter |
| I:00012e14:1 | SCANCODE_ENTER | INT 16h AH 的 Enter 掃描碼 |
| I:00012e22:1 | SCANCODE_DELETE | Delete（數字鍵盤 .），被當成 Esc |
| I:00012e27:1 | SCANCODE_ESC | Esc（Delete 改寫成它） |
| I:00016c6d:1 | - | → consts_ui_sprite_index：UI 精靈表 [0x53A81] 的游標動畫第一格；同一張表的索引由該單位統一命名 |
| I:00016c74:1 | 57 * SCREEN_PITCH + 96 | 戰場中游標在文字區內的位移 |
| I:00016c85:1 | 57 * SCREEN_PITCH + 48 | 不在戰場時游標在文字區內的位移 |
| I:00016ca0:1 | (int)PORTRAIT_EYE_OPEN_RANDOM_STEPS | 眨眼倒數初值的亂數範圍（rest_dialog_dialog 的名稱，有號除數） |
| D:00016caa:1 | PORTRAIT_EYE_OPEN_BASE_STEPS | LEA EBP,[EDX+0x2]：眨眼倒數初值的基數 |
| I:00016cb9:1 | PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 15, 9) | 肖像在上方時的文字區起點 |
| I:00016cc2:1 | PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 95, 119) | 肖像在下方時的文字區起點 |
| I:00016ce5:1 | 5 * SCREEN_PITCH | 游標動畫畫在下方 5 列 |
| I:00016d15:1 | 2 | 動畫步進的 tick 門檻，有號比較，保留字面 |
| I:00016d22:1 | 3 | 游標動畫的分頻，保留字面 |
| I:00016d2a:1 | - | → consts_ui_sprite_index：UI 精靈表游標動畫循環的結束值（0x12～0x13 之後）；與第一格一起由該單位命名 |
| I:00016d48:1 | 5 * SCREEN_PITCH | 游標動畫畫在下方 5 列 |
| I:00016d70:1 | (int)PORTRAIT_EYE_OPEN_RANDOM_STEPS | 睜眼後重抽眨眼倒數的亂數範圍（rest_dialog_dialog 的名稱，有號除數） |
| D:00016d7a:1 | PORTRAIT_EYE_OPEN_BASE_STEPS | LEA EBP,[EDX+0x2]：睜眼後重抽倒數的基數 |
| I:00016df2:1 | SCANCODE_KEYPAD_ENTER | 數字鍵盤 Enter 的 AH |
| I:00016df9:1 | SCANCODE_INSERT | Insert（數字鍵盤 0），被當成 Enter |
| I:00016dfe:1 | SCANCODE_ENTER | INT 16h AH 的 Enter 掃描碼 |
| I:00016e0c:1 | SCANCODE_DELETE | Delete（數字鍵盤 .），被當成 Esc |
| I:00016e11:1 | SCANCODE_ESC | Esc（Delete 改寫成它） |
| I:000178ce:1 | 3 | 閃爍振盪器的 tick 門檻，有號比較，保留字面 |
| I:000179a4:1 | SCANCODE_KEYPAD_ENTER | 數字鍵盤 Enter 的 AH |
| I:000179ab:1 | SCANCODE_INSERT | Insert（數字鍵盤 0），被當成 Enter |
| I:000179b0:1 | SCANCODE_ENTER | INT 16h AH 的 Enter 掃描碼 |
| I:000179be:1 | SCANCODE_DELETE | Delete（數字鍵盤 .），被當成 Esc |
| I:000179c3:1 | SCANCODE_ESC | Esc（Delete 改寫成它） |
| I:00018b96:1 | 7 | 迷你狀態面板左右擺放的分界欄，有號比較，保留字面 |
| I:00019d83:1 | SCANCODE_KEYPAD_ENTER | 數字鍵盤 Enter 的 AH |
| I:00019d8a:1 | SCANCODE_INSERT | Insert（數字鍵盤 0），被當成 Enter |
| I:00019d8f:1 | SCANCODE_ENTER | INT 16h AH 的 Enter 掃描碼 |
| I:00019d94:1 | SCANCODE_SPACE | 空白鍵 |
| I:00019dad:1 | SCANCODE_ESC | Esc（Delete 改寫成它） |
| I:00019db2:1 | SCANCODE_DELETE | Delete（數字鍵盤 .），被當成 Esc |
| I:00019dcb:1 | SCANCODE_LEFT | ← |
| I:00019ddf:1 | SCANCODE_RIGHT | → |
| I:0001fe6f:1 | SCANCODE_UP | ↑ |
| I:0001fe8f:1 | SCANCODE_DOWN | ↓ |
| I:0001fec3:1 | SCANCODE_KEYPAD_ENTER | 數字鍵盤 Enter 的 AH |
| I:0001feca:1 | SCANCODE_INSERT | Insert（數字鍵盤 0），被當成 Enter |
| I:0002ce34:1 | SCANCODE_KEYPAD_ENTER | 數字鍵盤 Enter 的 AH |
| I:0002ce3c:1 | SCANCODE_INSERT | Insert（數字鍵盤 0），被當成 Enter |
| I:0002ce41:1 | SCANCODE_ENTER | INT 16h AH 的 Enter 掃描碼 |
| I:0002ce4d:1 | SCANCODE_G | G 鍵（輪替樂曲），不是 F8 |
| I:0002ce7a:1 | SCANCODE_RIGHT | → |
| I:0002ceac:1 | SCANCODE_LEFT | ← |
| I:0002cf08:1 | SCANCODE_ENTER | INT 16h AH 的 Enter 掃描碼 |
| I:0002d896:1 | (int)CHAPTER_EYE_FIRST_OPEN_RANDOM_STEPS | 章節對話第一次眨眼倒數的亂數範圍（rest_dialog_dialog 的名稱，有號除數） |
| D:0002d8a0:1 | CHAPTER_EYE_FIRST_OPEN_BASE_STEPS | LEA EDI,[EDX+0x8]：章節對話第一次眨眼倒數的基數（rest_dialog_dialog 的名稱） |
| I:0002d8a3:1 | PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 240, 169) | 章節對話角落精靈的基準位址 |
| I:0002d8ed:1 | 4 | 角落數，等於 corner_offs[4] 的元素數，保留字面 |
| D:0002d8f2:1 | - | → consts_ui_sprite_index：選單畫面圖集 [0x54147] 的角落精靈基底 3（每角兩格，選中加 1，0x2D8FE）；同一張圖集的索引由該單位統一命名 |
| I:0002d913:1 | 2 | 動畫步進的 tick 門檻，有號比較，保留字面 |
| I:0002d964:1 | (int)PORTRAIT_EYE_OPEN_RANDOM_STEPS | 章節對話睜眼後重抽眨眼倒數的亂數範圍，同一種眨眼 |
| D:0002d96e:1 | PORTRAIT_EYE_OPEN_BASE_STEPS | LEA EDI,[EDX+0x2]：章節對話睜眼後重抽倒數的基數 |
| I:0002d9c9:1 | SCANCODE_KEYPAD_ENTER | 數字鍵盤 Enter 的 AH |
| I:0002d9d0:1 | SCANCODE_INSERT | Insert（數字鍵盤 0），被當成 Enter |
| I:0002d9d5:1 | SCANCODE_ENTER | INT 16h AH 的 Enter 掃描碼 |
| I:0002d9e3:1 | SCANCODE_DELETE | Delete（數字鍵盤 .），被當成 Esc |
| I:0002d9e8:1 | SCANCODE_ESC | Esc（Delete 改寫成它） |
| I:00030670:1 | SCANCODE_KEYPAD_ENTER | 數字鍵盤 Enter 的 AH |
| I:00030677:1 | SCANCODE_INSERT | Insert（數字鍵盤 0），被當成 Enter |
| I:0003067c:1 | SCANCODE_ENTER | INT 16h AH 的 Enter 掃描碼 |
| I:0003068a:1 | SCANCODE_DELETE | Delete（數字鍵盤 .），被當成 Esc |
| I:0003068f:1 | SCANCODE_ESC | Esc（Delete 改寫成它） |
| I:0003069d:1 | SCANCODE_DOWN | ↓ |
| I:000306d9:1 | SCANCODE_UP | ↑ |
| I:00030707:1 | SCANCODE_ENTER | Enter |
| I:0003070c:1 | SCANCODE_SPACE | 空白鍵 |
| I:00030718:1 | SCANCODE_ESC | Esc |
| I:00032090:1 | SCANCODE_KEYPAD_ENTER | 數字鍵盤 Enter 的 AH |
| I:00032097:1 | SCANCODE_INSERT | Insert（數字鍵盤 0），被當成 Enter |
| I:000320a8:1 | SCANCODE_ENTER | INT 16h AH 的 Enter 掃描碼 |
| I:000320b6:1 | SCANCODE_DELETE | Delete（數字鍵盤 .），被當成 Esc |
| I:000320bb:1 | SCANCODE_ESC | Esc（Delete 改寫成它） |
| I:0004e032:1 | BIOS_KBD_HEAD | head 的位址（tail 在 +2） |
| M:0004e037:R | BIOS_KBD_HEAD | 經 ESI = 0x41A 讀 head |
| M:0004e03a:W | BIOS_KBD_TAIL | [ESI+2] = 0x41C，寫入 head 值清空緩衝區 |
