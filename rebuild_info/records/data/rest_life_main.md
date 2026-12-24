# rest_life_main
判斷者：agent-design
審核者：agent-review
審核結果：通過

## 設計

本單位的 41 筆必要候選都在 `src/life/main.c` 的三個函式（`main`、`fd2_main_menu_dispatcher`、`fd2_load_save_and_init_engine`）與 rest_anim_aniend 退回的 `fd2_title_attract_and_main_menu` 兩筆裡，分成存檔緩衝區的版面、四組流程結果碼、一個資源編號與一個精靈索引。

1. **存檔緩衝區前段的戰場存檔：新增 struct `save_battle_state`（0x312B byte）與 `save_battle_scalars`（0x12 byte），放 `src/include/save.h`。**
   - 寫入端只有一處：`fd2_field_menu_status_save_load_quit_dispatch` 的存檔命令 0x19FE9-0x1A0DD，依序把 `*data_fd2_chapter_battle_setup_ptr`（0x8A3 byte，0x19FE9-0x19FF5，目的是緩衝區 +0）、名冊緩衝區 `[0x53BF7]`（0xA00 byte，0x19FFD-0x1A00F，目的 +0x8A3）、戰場 runtime_char 陣列 `[0x53A45]`（`[0x53BEB]` × 0x50 byte，0x1A017-0x1A035，目的 +0x12A3）、格事件旗標 `[0x53AD5]`（0x20 byte，0x1A03D-0x1A04C，目的 +0x30A3）複製進去，再以 0x1A054 `LEA EAX,[ESI+0x30c3]` 為基底寫 18 byte 的純量（0x1A05A-0x1A0DD）。
   - 讀回端是 `fd2_load_save_and_init_engine`：0x101C3-0x101CF 從 +0 複製 0x8A3 byte、0x1010F-0x10121 從 +0x8A3 複製 0xA00 byte、0x102F3-0x10311 從 +0x12A3 複製 `[0x53BEB]` × 0x50 byte、0x10319-0x10328 從 +0x30A3 複製 0x20 byte，純量以 0x100A1 `LEA ESI,[EBP+0x30c3]` 為基底讀回（0x10143、0x10296、0x103DC-0x10446）。`fd2_title_attract_and_main_menu` 0x1FDD8 `LEA EDI,[ESI+0x30c3]`、0x1FDFC 讀 +2（章號）決定是否顯示第 3 個選項。
   - 四段的長度剛好接起來：0x8A3 + 0xA00 = 0x12A3，+ 0x60 × 0x50（0x1E00，讀回端 0x102B6 配置的容量）= 0x30A3，+ 0x20 = 0x30C3，+ 0x12 = 0x30D5；其後 0x56 byte 到 slot 區起點 0x312B（`SAVE_SLOT_AREA_OFFSET`）。所以這一段是一個多欄位記錄，依 src_conventions「struct 版面」寫成 struct：`battle_setup`（`chapter_battle_setup`）、`roster`（`runtime_char[ROSTER_CHAR_CAPACITY]`）、`battle_chars`（`runtime_char[BATTLE_CHAR_CAPACITY]`）、`chapter_event_state`（`uint8[CHAPTER_EVENT_STATE_SIZE]`）、`scalars`（`save_battle_scalars`）、`reserved_30d5[0x56]`。名冊與戰場陣列的元素是 runtime_char 記錄（名冊緩衝區與戰場陣列在 src/ 都是 `runtime_char` 版面），依「同質記錄用記錄 struct 陣列」宣告成 `runtime_char` 陣列。
   - 以 byte 樣式搜尋整個程式碼區：`c3 30 00 00` 命中 0x100A3、0x1A056、0x1FDDA，`a3 12 00 00` 命中 0x10306、0x1A030，`a3 30 00 00` 命中 0x1031D、0x1A047（其餘命中在 overlay 空間 `.image`，不是 FD2.LE 的程式碼）。所以這個區段只有上述三個函式以欄位方式存取。
   - 純量區（`save_battle_scalars`）的 15 個欄位依寫入端與讀回端一一對應的全域命名：+0x00 回合數（0x1A05A `[0x53BEF]`／0x103DC）、+0x01 戰場陣列的筆數（0x1A062 `[0x53BEB]`／0x10296，讀回後也決定 0x102F3 複製的筆數與 0x10396 載入肖像的次數）、+0x02 章號（0x1A06B `[0x53C03]`／0x10143）、+0x03～+0x08 視窗原點與游標的世界、畫面座標（0x1A074-0x1A0A7 `[0x53AA9]`～`[0x53ABD]`／0x103E4-0x10415）、+0x09 名冊人數（0x1A0AA `[0x53BFB]`／0x1041A）、+0x0A 金錢（0x1A0B3-0x1A0B9 dword `[0x53BF3]`／0x10423）、+0x0E 遊戲速度（`[0x53AF9]`，0x1A0BC／0x1042B）、+0x0F 地形資訊顯示（`[0x51AAB]`，0x1A0C5／0x10433）、+0x10 背景音樂開關（`[0x51E61]`，0x1A0CE／0x1043B）、+0x11 音效開關（`[0x51E62]`，0x1A0D7／0x10443）。欄位名稱沿用所對應全域的名稱主幹；金錢欄位與 rest_save_save 的 `save_slot_record.party_gold` 同名，寫 `party_gold`。
   - 0x30C3 是 struct 內的子 struct 位移：寫入端與讀回端都先算出 +0x30C3 的基底、再以 [基底+k] 存取（0x1A054、0x100A1、0x1FDD8），三處的 k 正好是 18 byte 純量區內的位移。把純量區設計成子 struct，D: 紀錄（0x30C3）寫成 `offsetof(save_battle_state, scalars)`，M: 紀錄（[ESI+k]）寫成 `offsetof(save_battle_scalars, <欄位>)`，與 asm 的兩段位移一一對應。
   - `reserved_30d5[0x56]`：上面的 byte 樣式搜尋顯示存取這個區段的基底只有 0x30C3、0x12A3、0x30A3、0x8A3 與 slot 區的 0x312B；從 0x30C3 起的存取最大位移是 +0x11（0x1A0DD、0x10443、[EDI+2] 的 0x1FDFC），所以 +0x30D5～+0x312A 沒有欄位存取，只隨整個緩衝區被讀、寫、加解密與加總。
2. **存檔 slot 紀錄：沿用 rest_save_save 設計的平面 struct `save_slot_record`（save.h，0xA28 byte），本單位不另定義。**
   - 分工：已通過審核的 rest_gfx_rndmenu 紀錄（第 42 行與「交出的事項」給 rest_save_save、給 rest_life_main 兩則）裁定 slot 紀錄的內部版面由持有寫入端 `fd2_save_current_state_to_slot` 的 rest_save_save 設計，並要求本單位在 `src/life/main.c` 第 253、259 行沿用（依據 0x304C9、0x304D2-0x304ED）。所以本單位照 rest_save_save「## 套用」第 1 項的版面寫，前置單位是 rest_save_save（見「## 套用」開頭）。
   - asm 核對與那份版面一致：`fd2_main_menu_dispatcher` 0x2602C-0x26048 算出 `EDI + 0x312B + [0x53C57] × 0xA28`（`SAVE_SLOT_AREA_OFFSET`、`SAVE_SLOT_SIZE`），0x2604A-0x26056 從起點複製 0xA00 byte 到名冊緩衝區（`roster`），0x2605E `ADD EBX,0xa00` 後以 [EBX+k] 讀 7 個純量：[EBX+0] 章號（0x26064 `MOVZX` 寫 `[0x53C03]`，`chapter_id`；0xFF 表示空 slot，0x2609D）、[EBX+1] 名冊人數（0x2606C `MOVZX`，`party_member_count`）、[EBX+2] 金錢（0x26075 dword，`party_gold`）、[EBX+6] 地形資訊顯示（0x2607D，`terrain_hud_user_enabled`）、[EBX+7] 遊戲速度（0x26085，`game_speed_flag`）、[EBX+8] 背景音樂開關（0x2608D，`bgm_enabled_flag`）、[EBX+9] 音效開關（0x26095，`sfx_enabled_flag`），與 rest_save_save 表中的 +0xA00～+0xA09 逐欄相同。
   - 0x2605E 的 0xA00 是名冊之後第一個欄位的位移，與 rest_save_save 對 0x300DC、0x3030D 的寫法一致，寫 `offsetof(save_slot_record, chapter_id)`；[EBX+k] 的 M: 紀錄寫成欄位 `save_slot_record.<欄位>`（與 rest_save_save 對 0x300E7-0x30116、0x30313-0x30344 的寫法一致）。src/ 與原版相同，先把 slot 指標本身加上 `offsetof(save_slot_record, chapter_id)`，再以 `SLOT_STATE_OFFSET(<欄位>)`（欄位相對 `chapter_id` 的位移）讀各欄位；寫成 `save_slot_record` 指標存取時編譯器把位移折回 [EBX+0xA00] 等，少了 0x2605E 的 `ADD`。
3. **主選單選項：新增 `enum title_menu_choice`（anim.h）。** `fd2_title_attract_and_main_menu` 回傳選取的項目索引（它的選單迴圈回傳 `active_idx_var`），`fd2_main_menu_dispatcher` 0x25ECD `TEST EAX,EAX`／`JNZ` 分出 0（新遊戲，0x25ED1-0x25F3A），0x25F3F `CMP EAX,0x1`／`JNZ 0x26124` 分出 1（存檔 slot 選擇讀檔，0x25F48-0x26123），其他值（只有 2，選項數最多 3，0x1FE07）走 0x26124-0x2614C 呼叫 `fd2_load_save_and_init_engine` 讀回戰場存檔。成員 `TITLE_MENU_NEW_GAME = 0`、`TITLE_MENU_LOAD_SLOT = 1`、`TITLE_MENU_LOAD_BATTLE_SAVE = 2`，並在 `fd2_title_attract_and_main_menu` 的回傳值註明 `/* enum title_menu_choice */`。
4. **存檔 slot 選擇的結果：沿用 rest_ui_menu_chintro 定義的 `enum menu_select_result`（ui_menu.h：`MENU_SELECT_CANCELLED = -1`、`MENU_SELECT_PENDING = 0`、`MENU_SELECT_CONFIRMED = 1`）。** `fd2_save_slot_selector_ui`（0x30550，屬於 rest_save_save）在確定鍵時回傳 1（0x30711）、Esc 時回傳 −1（0x3071D），結果為 0 時繼續迴圈，經共用尾段 0x2D3F8 回傳；rest_save_save 依此改用 `menu_select_result`，並在原型與 save.c 第 495 行註明 `int /* enum menu_select_result */`（它的「## 套用」第 3、8 項），撤回了 `save_slot_select_result`。本單位跟著沿用：0x26023 `CMP EAX,-0x1`／`JZ 0x260AB` 是取消，寫 `MENU_SELECT_CANCELLED`；0x260D9 `CMP ESI,0x1`／`JNZ` 是確定，寫 `MENU_SELECT_CONFIRMED`；空 slot 時 0x260A9 `XOR ESI,ESI` 把結果設成 0，0x260B0 `TEST ESI,ESI`／0x260B2 `JZ 0x26016` 為 0 時回到選擇介面，這個 0 正是該 enum 的「還沒選定、繼續迴圈」，第 270 行 `slot_result = 0;` 與第 273 行 `while (slot_result == 0)` 寫 `MENU_SELECT_PENDING`。enum 的定義與回傳註明都不由本單位插入（rest_ui_menu_chintro 定義、rest_save_save 照抄並註明），前置單位見「## 套用」開頭。
5. **主選單分派的結果：新增 `enum main_menu_result`（life.h）。** `main` 0x25DBD 呼叫 `fd2_main_menu_dispatcher`，結果放在 EDI（0x25DC4）：0 時跑遊戲迴圈（0x25DC8 `JNZ` 不跳）；0x25E88 `CMP EAX,-0x1`／0x25E8D `XOR EDI,EAX` 把 −1 變成 0，回到 0x25DB1 重播主選單；其他非 0 值 0x25E8F `TEST EDI,EDI` 後不跳回，往下 0x25E97 呼叫 `AIL_shutdown` 結束程式。遊戲迴圈內 0x25E59、0x25E81 把 EDI 設成 1，也是結束程式。成員 `MAIN_MENU_BACK = -1`、`MAIN_MENU_PLAY = 0`、`MAIN_MENU_QUIT = 1`。分派函式回傳的 −1 來自 slot 選擇的取消（0x26021 `MOV ESI,EAX`、0x260D9 不等於 1 時跳 0x26119、0x2611E 回傳 ESI），1 來自 `fd2_chapter_transition_menu` 的非 0 結果（0x260E5-0x260EA，0x2611E 回傳），所以回傳值註明 `/* enum main_menu_result */`，註解寫明這兩個來源。
6. **遊戲迴圈的結果：新增 `enum play_loop_result`（life.h）。** 內層迴圈的結果碼在 ESI：0x25DD3 是 `fd2_game_main_loop` 的回傳值；戰敗後 0x25DFB `MOV ESI,0x1`；勝利後 0x25E2F 是 `fd2_chapter_transition_menu` 的回傳值。0x25E74 `TEST ESI,ESI`／`JZ 0x25DCE` 為 0 時繼續；非 0 時 0x25E7C `CMP ESI,-0x1`／`JNZ` 為 −1 才把 EDI 設成 1 結束程式（0x25E81），否則回到主選單。−1 只會來自 `fd2_game_main_loop`：場上選單確認離開戰場時 `fd2_field_menu_status_save_load_quit_dispatch` 0x1A301 `MOV EAX,0xffffffff`、0x1A306 跳到共用尾段 0x16FDD 回傳，那個 −1 是場上選單結果（rest_ui_menu_menu 的 `FIELD_COMMAND_LEAVE_BATTLEFIELD`），不是 `play_loop_result`；`fd2_game_main_loop` 0x118CA `TEST EAX,EAX`／`JZ` 重開選單、0x118CE `CMP EAX,0x1` 時 0x118D3 把 1 變成 0，其他值（−1）經 0x118D5 `MOV EAX,EBX` 原樣回傳，傳到 `main` 才成為 `PLAY_LOOP_QUIT`（src/ui_menu/menu.c 的 `return cmd_result`）。成員 `PLAY_LOOP_QUIT = -1`、`PLAY_LOOP_CONTINUE = 0`、`PLAY_LOOP_TO_TITLE = 1`。`main` 的區域變數存這個結果；`fd2_game_main_loop` 的回傳值也是這個 enum，原型是 `int /* enum play_loop_result */ fd2_game_main_loop(void)`（0x118D5 `MOV EAX,EBX` 以整個 EAX 回傳，`main` 0x25DD3 收下），由 rest_ui_menu_menu 註明（見「交出的事項」）。
7. **資源編號與精靈索引。**
   - 0x10143-0x10153：`EAX = 章號 × 3 + 2`（0x1014C-0x10151 以移位與減法乘 3），0x10156 推入當 `fd2_load_dat_resource` 第 3 個參數、0x1015D 檔名 0x51A59（FDFIELD.DAT），結果寫 0x53A59（`data_fd2_chapter_char_spawn_pos_table`）。2 是 `FDFIELD_SPAWN_POS_TABLE`、3 是 `FDFIELD_RESOURCES_PER_CHAPTER`（rsrc.h 已有，param_fd2_load_dat_resource 已審核）。同函式 0x101FB-0x10214 的 `章號 × 3`（FDFIELD 地圖，結果寫 0x53A51）與 0x10233-0x10263 的 `tile_set_id × 2`、`× 2 + 1`（FDSHAP.DAT，0x51A65）一併換成 `FDFIELD_RESOURCES_PER_CHAPTER`、`FDSHAP_RESOURCES_PER_TILE_SET`、`FDSHAP_TILE_ATTRIBUTES`（那些乘法與加 1 是移位、`ADD EBX,EBX`、`INC EBX`，沒有立即數紀錄）。地圖那一處的 `+ FDFIELD_TILE_MAP`、圖塊那一處的 `+ FDSHAP_TILE_SHEET` 是加 0，不寫出來，避免多一個可能影響 codegen 的運算。
   - 0x104BE `LEA EAX,[EBX+0x53]`：讀檔後的開場動畫第 EBX 格（0～8）畫 UI 精靈表（`[0x53A81]`，0x104D0）的第 0x53+EBX 張（`fd2_alloc_and_blit_indexed_sprite_chunk` 第 6 個參數）。UI 精靈表的精靈索引由 consts_ui_sprite_index 統一設計（單位說明：「UI 精靈表……的精靈索引」），本單位退回。同一段 0x1052E `PUSH 0x5b`（放大動畫的精靈索引）不是本單位的候選，一併在交出事項中提到。
   - `fd2_load_save_and_init_engine` 複製戰場陣列的長度寫成 `data_fd2_battle_runtime_char_count * RUNTIME_CHAR_SIZE`：0x50 是一筆 runtime_char 的大小（0x102F3-0x10300 以移位與加法乘 0x50），與同函式的 `ROSTER_CHAR_CAPACITY * RUNTIME_CHAR_SIZE` 一致；沒有立即數紀錄。

## 型別、長度、邊界與依據

- `save_battle_scalars` 的 14 個 byte 欄位全部宣告成 `uint8`：讀回端 13 個以 `MOVZX` 零延伸（0x10143、0x10296、0x103DC-0x1041E）或 byte `MOV`（0x1042B-0x10443，目的全域是 uint8）讀取。畫面座標的全域是 `int32`（`data_fd2_battle_cursor_screen_x/y`），但存檔中的 byte 讀回時是零延伸（0x10408、0x10411），欄位仍是 `uint8`。金錢以 dword 寫入與讀回（0x1A0B9、0x10423），只有複製、沒有比較或運算，號性沒有 asm 依據可裁決，宣告成與 `data_fd2_shared_party_total_gold` 相同的 `int32`。
- `save_slot_record`（rest_save_save 定義）的讀取寬度在本函式也一致：章號、人數以 `MOVZX` 讀（0x26064、0x2606C），其餘四個 byte 以 byte `MOV` 讀（0x2607D-0x26095），對應的 `uint8` 欄位；金錢 dword（0x26075），對應 `int32 party_gold`。`((save_slot_record *)src)->chapter_id` 提升到 `uint32` 是零延伸，與 `MOVZX` 相同。
- 位移與大小（全部由上面的 asm 位址取得，不從 src/ 抄）：`save_battle_state` 欄位 +0x0000、+0x08A3、+0x12A3、+0x30A3、+0x30C3、+0x30D5，大小 0x312B；`save_battle_scalars` +0x00～+0x09 各 1 byte、+0x0A 4 byte、+0x0E～+0x11 各 1 byte，大小 0x12。金錢欄位落在奇數位移（+0x0A、+0x30CD），兩個 struct 以 `#pragma pack(1)` 包住；原版也是以 dword 直接存取奇數位址（0x10423）。`save_battle_scalars.chapter_id` 的值是 `enum chapter_id` 或 `SAVE_SLOT_EMPTY`，與 rest_save_save 的 `save_slot_record.chapter_id` 一樣只在註解說明、不加 `/* enum */` 註明（`enum chapter_id` 在 Ghidra 是 4 byte，欄位是 1 byte）。`sizeof(chapter_battle_setup)` = 0x8A3（field.h 已有 `ASSERT_SIZE`），`runtime_char` = 0x50（common.h），`CHAPTER_EVENT_STATE_SIZE` = 0x20（field.h）。
- save.h 因此要 include `field.h`（`chapter_battle_setup`、`CHAPTER_EVENT_STATE_SIZE`）；`runtime_char`、`ROSTER_CHAR_CAPACITY`、`BATTLE_CHAR_CAPACITY` 在 common.h。field.h 只 include common.h 與 table.h，沒有循環。
- 新 enum 的值與號性：`title_menu_choice`（0～2，非負）、沿用的 `menu_select_result`（−1～1）、`main_menu_result`（−1～1）、`play_loop_result`（−1～1）。所有使用處都是相等比較、指派或回傳（0x25ECD、0x25F3F、0x26023、0x260A9、0x260B0、0x260D9、0x25DFB、0x25E59、0x25E7C、0x25E81、0x25E88），沒有有號大小比較，不需要 `(int)` 轉型。與 uint32 區域變數比較時（`menu_result == MAIN_MENU_BACK`），−1 依一般算術轉換成 0xFFFFFFFF，與原本的 `0xFFFFFFFF` 字面值相同。
- Ghidra 的 enum 大小：`title_menu_choice`、`main_menu_result` 都註明在 `int` 回傳值上，Ghidra 中是 4 byte 的 enum（由 ghidra_apply 建立）。
- Ghidra 中被註明的函式簽章：`fd2_main_menu_dispatcher`（0x25EBB）是 `main_menu_result __cdecl fd2_main_menu_dispatcher(void)`，`fd2_title_attract_and_main_menu`（0x1F894）是 `title_menu_choice __cdecl fd2_title_attract_and_main_menu(void)`，回傳都是 4 byte 的 enum，與 src/ 的 `int /* enum main_menu_result */`、`int /* enum title_menu_choice */` 寬度相同。asm 證明 0x1F894 以 EAX 回傳 32 位元的值：選單迴圈的選取索引放在 EBP（0x1F8B5 `XOR EBP,EBP` 起始、0x1FE88／0x1FE8C／0x1FEA8／0x1FEAC 移動游標），結束時 0x1FF72 `MOV EAX,EBP` 後 0x1FF74 `JMP 0x13994`（共用尾段）回傳；唯一的呼叫者 `fd2_main_menu_dispatcher` 在 0x25EC8 呼叫後 0x25ECD `TEST EAX,EAX` 與 0x25F3F `CMP EAX,0x1` 以整個 EAX 比較。這兩個函式都沒有參數，沒有其他要改的 storage。
- `menu_select_result` 與 `save_slot_record` 由前置單位 rest_save_save（與 rest_ui_menu_chintro）依它們的 header 與回傳註明建立，本單位不註明它在任何儲存上。`play_loop_result` 註明在 `fd2_game_main_loop` 的 `int` 回傳值上（0x118D5 `MOV EAX,EBX` 以 EAX 回傳 32 位元的值），Ghidra 中是 4 byte。
- codegen：讀回端先取純量區的基底，`fd2_load_save_and_init_engine` 寫成 `scalars = &save->scalars`（0x100A1 `LEA ESI,[EBP+0x30c3]`），再以 `scalars->chapter_id` 等欄位讀（0x10143 `MOVZX EAX,byte ptr [ESI+0x2]`），與 asm 的兩段位移一一對應；enum 常數與原本的字面值同值。
- 本單位沒有 src/ 全域，也沒有 Ghidra 資料項目，所以沒有「全域型別」一節。

## 後續事項

followups.tsv 沒有內容。已 commit 與同批紀錄中交給本單位或提到本單位位址的各項：

1. `rebuild_info/records/data/rest_anim_aniend.md`「交出的事項」（D:0001fdd8:1、M:0001fdfc:R，0x1FDD8、0x1FDFC；0x1A054-0x1A0DD；0x100A1；0x103DC-0x10446）：成立。存檔 +0x30C3 起的 18 byte 狀態區設計成 `save_battle_scalars`（`save_battle_state.scalars`），兩筆認領為 `offsetof(save_battle_state, scalars)` 與 `offsetof(save_battle_scalars, chapter_id)`；`src/anim/aniend.c` 第 271 行只換 `save_buf[0x30C5]` 這一段，`!= SAVE_SLOT_EMPTY` 在 HEAD 已由 rest_anim_aniend 套用。
2. `rebuild_info/records/data/param_memset.md`「交出的事項」（0x2609D `CMP dword ptr [0x53C03],0xff`）：成立。0x26064 從 slot +0xA00 讀出章號寫進 0x53C03 後，0x2609D 與 0xFF 比較，等於時 0x260A9 把 ESI 清 0、0x260B2 跳回 0x26016 重選；0xFF 是沒有存檔時整塊填入的值（0x25FF9-0x26004），寫 `SAVE_SLOT_EMPTY`（I:0002609d:1）。同一則說 0x1FDFC 是否同一個標記，rest_anim_aniend 已裁決。
3. `rebuild_info/records/data/params_gfx_rndmenu.md`「交出的事項」（D:00026042:1，0x26042；0xA28）：成立。0x26042 `LEA EAX,[EDI+0x312b]` 是 `SAVE_SLOT_AREA_OFFSET`，0x2602C-0x26040 的移位與加法算出 slot 編號 × 0xA28（`SAVE_SLOT_SIZE`）。`src/life/main.c` 第 253、254 行換成這兩個名稱（0xA28 沒有立即數紀錄）。`SAVE_FILE_SIZE` 的改寫不是本單位的事。
4. `rebuild_info/records/data/rest_gfx_rndmenu.md`（已審核通過）「交出的事項」給本單位的一項（0x304C9、0x304D2-0x304ED）：成立。`0xA28` 寫 `SAVE_SLOT_SIZE`；`[0xA00]` 起的讀取沿用 rest_save_save 設計的平面 `save_slot_record`（0x2605E 寫 `offsetof(save_slot_record, chapter_id)`，0x26064-0x26095 寫各欄位，設計第 2 項），前置單位是 rest_save_save；`src/life/main.c` 沒有 slot 數 4 的使用處（0x25F48-0x26123 只以游標選定的一個 slot 計算），不需要 `SAVE_SLOT_COUNT`。
5. `rebuild_info/records/data/param_fd2_load_dat_resource.md`「交出的事項」（I:00010153:1，0x10153；0x101FB-0x10214；0x10233-0x10256）：成立。0x10153 的 2 寫 `FDFIELD_SPAWN_POS_TABLE`；乘 3 與 FDSHAP 的 ×2、×2+1 換成 `FDFIELD_RESOURCES_PER_CHAPTER`、`FDSHAP_RESOURCES_PER_TILE_SET`、`FDSHAP_TILE_ATTRIBUTES`（設計第 7 項）。
6. `rebuild_info/records/data/param_malloc.md`「交出的事項」（I:000103be:0，0x103BE 的 0x32A00）與 `params_library.md`「後續事項」第 1 則：已由 params_library 認領為 `MAP_SPRITE_CACHE_SIZE`，HEAD 的 `src/life/main.c` 第 444 行已是這個寫法，本單位不用再做。
7. `rebuild_info/records/data/object2_00053a4d.md`「交出的事項」（0x10178-0x10193 一帶的 0x8A3）：已由 param_malloc、param_memmove 認領為 `sizeof(chapter_battle_setup)`，HEAD 的第 369、379 行已是這個寫法。0x10114 的 +0x8A3 位移（本單位 D:00010114:1）是名冊在存檔中的位移，不是長度，寫 `offsetof(save_battle_state, roster)`。
8. `rebuild_info/records/data/base_save_file.md` 提到本單位的檢查碼讀取（M:000100b5:R，0x100B5）：已由 base_save_file 認領為 `SAVE_FILE_CHECKSUM_OFFSET`，不是本單位的事。
9. `rebuild_info/records/data/rest_save_save.md`「交出的事項」給本單位的一則（第 251、279 行與第 259 行起；0x26023、0x260D9、0x2605E-0x26095、0x300DC-0x30116）：成立。0x26023 `CMP EAX,-0x1` 與 0x260D9 `CMP ESI,0x1` 比較的是 `fd2_save_slot_selector_ui` 的結果，那個函式 0x30711 設 1、0x3071D 設 −1、共用尾段 0x2D3F8 回傳，與 chintro 的選取迴圈同型，所以第 251 行寫 `MENU_SELECT_CANCELLED`、第 279 行寫 `MENU_SELECT_CONFIRMED`，並依 0x260A9／0x260B0 把第 270、273 行的 0 寫 `MENU_SELECT_PENDING`（設計第 4 項）；本單位上一版沿用的 `save_slot_select_result` 撤回。第 253-254 行寫 `SAVE_SLOT_SIZE`、`SAVE_SLOT_AREA_OFFSET`（0x2602C-0x26042），第 259 行起寫平面 `save_slot_record` 的欄位（0x2605E-0x26095，與它「## 套用」第 1 項的版面逐欄相同）。這些定義由 rest_save_save（`save_slot_record`、照抄的 `menu_select_result`）與 rest_ui_menu_chintro（`menu_select_result`）新增，寫成「## 套用」開頭的前置單位。
10. `rebuild_info/records/data/rest_ui_menu_menu.md`「交出的事項」給 rest_life_main 與 rest_ui_menu_menufld 的一則（0x1A301 的名稱；0x16FED、0x16FDD、0x19EF3、0x19F08、0x1A198、0x118CA、0x118CE、0x118D5）：成立，本單位撤回 0x1A301 寫 `PLAY_LOOP_QUIT` 的說法。asm：`fd2_field_command_menu_loop` 0x16FED `CALL 0x19DF7` 後 0x16FF2 `JMP 0x16FDD`，所以 `fd2_field_menu_status_save_load_quit_dispatch` 的回傳原樣成為選單迴圈的回傳；該函式 0x19EF3 `XOR EAX,EAX` 後 `JMP 0x16FDD` 回傳 0，0x19F08、0x1A198 `JMP 0x16FD8`（`MOV EAX,0x1`）回傳 1，0x1A301 `MOV EAX,0xffffffff` 後 0x1A306 `JMP 0x16FDD` 回傳 −1。`fd2_game_main_loop` 0x118CA `TEST EAX,EAX`／0x118CC `JZ 0x118C1` 為 0 時重開選單，0x118CE `CMP EAX,0x1`／0x118D3 `XOR EBX,EAX` 把 1 變成 0，0x118D5 `MOV EAX,EBX` 回傳 EBX（其他值原樣）。所以在 0x1A301 這一層 0、1 分別是「重開選單」「關閉選單回到戰場」，與 `play_loop_result` 的 0「留在遊戲迴圈」、1「回到主選單」不同義，−1 是場上選單結果 `FIELD_COMMAND_LEAVE_BATTLEFIELD`，到 `main`（0x25DD3、0x25E7C）才是 `PLAY_LOOP_QUIT`。本單位的 `PLAY_LOOP_QUIT` 決定依據改為 0x25DD3、0x25E74-0x25E81 與 0x118D5，不再引用 0x1A301；給 rest_ui_menu_menufld 的交出事項改正（見「## 交出的事項」）。
11. `ghidra_apply.py` problem [6]（0x1F894 的回傳型別）：成立。asm 確認回傳值是 32 位元的 EAX（0x1FF72 `MOV EAX,EBP`；呼叫者 0x25ECD `TEST EAX,EAX`、0x25F3F `CMP EAX,0x1`），Ghidra 中 0x1F894 的回傳是 4 byte 的 `title_menu_choice`、0x25EBB 的回傳是 4 byte 的 `main_menu_result`（見「型別、長度、邊界與依據」）。

## 重大翻案

- `fd2_main_menu_dispatcher` 的「其他選項」不是重新載入引擎的 fallback，而是主選單的第 3 個選項（索引 2），讀回場上選單「存檔」命令寫的戰場存檔（0x25F3F-0x25F42 `JNZ 0x26124`、0x26130 呼叫 `fd2_load_save_and_init_engine`），而且只有存檔中戰場存檔的章號不是 0xFF 時才會出現（0x1FDD8、0x1FDFC-0x1FE07）。
- 讀檔分支回傳的 −1 不是 `fd2_chapter_transition_menu` 的「退出」，而是來自存檔 slot 選擇按了取消（0x26023、0x260D9-0x26119），`fd2_chapter_transition_menu` 回傳的是 0 或非 0，非 0 會讓 `main` 結束程式（0x260E5-0x2611E、0x25E88-0x25E97）。

## 交出的事項

- 給編排者（分工已依通過審核的裁決沿用，記錄備查）：slot 紀錄的版面依已審核通過的 rest_gfx_rndmenu 紀錄的分工，由 rest_save_save 設計；本單位不另定義，沿用它「## 套用」第 1 項的平面 `save_slot_record`，slot 選擇的結果沿用 rest_ui_menu_chintro 定義、rest_save_save 照抄的 `enum menu_select_result`（`MENU_SELECT_CANCELLED`／`PENDING`／`CONFIRMED`），前置單位寫為 rest_save_save（`menu_select_result` 由它照抄 chintro 的定義帶入，本單位「## 套用」開頭）。本單位在 0x2605E-0x26095 讀到的七個欄位與它的版面逐欄相同；0x26023、0x260A9-0x260B2、0x260D9 的 −1、0、1 與 0x30711、0x3071D、0x2D3F8 的結果同義。編排者若對 rest_save_save「## 交出的事項」第 1、2 則改判（子 struct 切法或 `save_slot_select_result`），本單位第 251、259-268、270、273、279 行的寫法要跟著改。依據：0002602c-00026095, 000300dc-00030116, 00026023, 000260a9-000260b2, 000260d9, 00030711, 0003071d, 0002d3f8。
- 給 rest_ui_menu_menufld（第十批）：`fd2_field_menu_status_save_load_quit_dispatch` 寫戰場存檔的 0x19FE9-0x1A0DD（目的位移 +0x8A3、+0x12A3、+0x30A3、+0x30C3 與 18 byte 純量）沿用 `save_battle_state`、`save_battle_scalars`（src/ui_menu/menufld.c 第 327-346 行一帶）；沒有存檔時寫四個空 slot 標記的 0x19FCD-0x19FE2（0x3B2B、0x4553、0x4F7B、0x59A3）是 `SAVE_SLOT_AREA_OFFSET + n * SAVE_SLOT_SIZE + offsetof(save_slot_record, chapter_id)`。0x1A301 的回傳值 −1 不是 `play_loop_result`：同一函式的 0（0x19EF3）與 1（0x19F08、0x1A198）是 `fd2_game_main_loop` 0x118CA、0x118CE 檢查的場上選單結果，所以 −1 依 rest_ui_menu_menu 的 `enum field_command_result` 寫 `FIELD_COMMAND_LEAVE_BATTLEFIELD`，經 0x118D5 原樣傳到 `main` 才是 `PLAY_LOOP_QUIT`（本單位上一版寫 `PLAY_LOOP_QUIT`，撤回）。依據：00019fcd-0001a0dd, 00016fed-00016ff2, 00019ef3, 00019f08, 0001a198, 0001a301, 000118ca-000118d5。
- 給 rest_ui_menu_menu：`fd2_game_main_loop` 的回傳值（0 繼續、−1 結束遊戲，`main` 0x25DD3、0x25E74-0x25E81 的用法）沿用 life.h 的 `enum play_loop_result`，回傳值註明 `/* enum play_loop_result */`（`int /* enum play_loop_result */ fd2_game_main_loop(void)`）；回傳是 32 位元的 EAX（0x118D5 `MOV EAX,EBX`），這個 enum 在 Ghidra 是 4 byte。依據：00025dd3, 00025e74-00025e81, 000118d5。
- 給 rest_field_chtrans：`fd2_chapter_transition_menu` 的回傳值 0／非 0：`main` 0x25E2F-0x25E59 非 0 時設 `MAIN_MENU_QUIT` 結束程式，`fd2_main_menu_dispatcher` 0x260E5-0x2611E 原樣回傳給 `main`（等於 `MAIN_MENU_QUIT` 的效果）。它的回傳值若要具名，與 life.h 的 `enum main_menu_result`／`play_loop_result` 對照。依據：00025e2a-00025e59, 000260e5-0002611e。
- 給 consts_ui_sprite_index：本單位退回 D:000104be:1（0x104BE，讀檔開場動畫的 UI 精靈表起始索引 0x53，九格 0x53～0x5B）；同函式 0x1052E `PUSH 0x5b`（放大動畫畫的同一張精靈 0x5B）若在該單位的範圍內一併處理。依據：000104a1-000104d6, 0001052e-0001054c。
- 給第 36 張（逐函式改寫，`src/life/main.c` 第 177-193 行 `fd2_main_menu_dispatcher` 的標頭與 Ghidra 0x25EBB 的 plate）：把「else -> fallback (engine reload)」改成主選單第 3 個選項讀回戰場存檔，回傳值改寫成 `enum main_menu_result` 的三個值與它們的來源（見「重大翻案」）。依據：00025f3f-00025f42, 00026124-0002614c, 00026021-0002611e。
- 給知識庫翻新：`resource_info/save_format.md` 的兩張版面表可加註 `save_battle_state`／`save_battle_scalars`、`save_slot_record` 與欄位名；其中 +0x30C4 寫的全域名 `data_fd2_battle_party_member_count` 在 src/ 是 `data_fd2_battle_runtime_char_count`（0x53BEB）。依據：0001a062, 00010296。

## 套用

**前置單位**：rest_save_save（`enum menu_select_result` 的定義者是 rest_ui_menu_chintro，但 rest_save_save 會逐字照抄插入，所以只等 rest_save_save）。本單位第 6 項用到 rest_save_save 新增的 struct `save_slot_record`（save.h，它「## 套用」第 1 項），以及 rest_ui_menu_chintro 定義（rest_save_save「## 套用」第 3 項逐字照抄）的 `enum menu_select_result`（ui_menu.h 的 `MENU_SELECT_CANCELLED`、`MENU_SELECT_PENDING`、`MENU_SELECT_CONFIRMED`）；本單位不插入這兩個定義，也不改 `fd2_save_slot_selector_ui` 原型與 save.c 第 495 行的回傳註明（屬於 rest_save_save）。rest_save_save commit 前回報 blocked；它 commit 後 ui_menu.h 已有 `menu_select_result`（不論 rest_ui_menu_chintro 是否已套用）。其他用到的既有名稱 `SAVE_SLOT_AREA_OFFSET`、`SAVE_SLOT_SIZE`、`SAVE_SLOT_EMPTY`（save.h）、`chapter_battle_setup`、`CHAPTER_EVENT_STATE_SIZE`（field.h）、`runtime_char`、`ROSTER_CHAR_CAPACITY`、`BATTLE_CHAR_CAPACITY`、`RUNTIME_CHAR_SIZE`（common.h）、`FDFIELD_RESOURCES_PER_CHAPTER`、`FDFIELD_SPAWN_POS_TABLE`、`FDSHAP_RESOURCES_PER_TILE_SET`、`FDSHAP_TILE_ATTRIBUTES`（rsrc.h）都已在 HEAD。

src/ 修改只新增型別與常數、把字面值換成名稱、加 enum 註明，FD2.EXE 應逐 byte 不變。行號以 HEAD 為準，每一項都以寫出的原文定位；原文找不到（或不只一處）就停下回報 blocked；同一行的其他文字若已被別的單位改寫，只替換本項指名的那段文字。

1. `src/include/save.h`：
   - 在第 4 行 `#include "common.h"` 之後插入一行 `#include "field.h"   /* chapter_battle_setup, CHAPTER_EVENT_STATE_SIZE */`（檔中已有逐字相同的這一行就跳過）。
   - 下面這一段（只有本單位定義）若檔中還沒有 `save_battle_state`，就插在 HEAD 已有的一行 `/* ---- src/save/save.c ---- */` 之前（前後各留一個空行）；已有就確認逐字相同後跳過，不同就停下回報 blocked。與 rest_save_save 插在同一錨點前的段落各自獨立，先後不影響結果。

```c
#pragma pack(1)

/* Scalars of the battle save (save_battle_state.scalars), one byte per
 * global unless noted. */
typedef struct {
    uint8 turn_counter;              /* +0x00  data_fd2_battle_turn_counter */
    uint8 runtime_char_count;        /* +0x01  data_fd2_battle_runtime_char_count: records saved in battle_chars */
    uint8 chapter_id;                /* +0x02  data_fd2_chapter_current_chapter_id; SAVE_SLOT_EMPTY while the battle save was never written */
    uint8 view_window_origin_x;      /* +0x03  data_fd2_battle_view_window_origin_x */
    uint8 view_window_origin_y;      /* +0x04  data_fd2_battle_view_window_origin_y */
    uint8 cursor_world_x;            /* +0x05  data_fd2_battle_cursor_world_x */
    uint8 cursor_world_y;            /* +0x06  data_fd2_battle_cursor_world_y */
    uint8 cursor_screen_x;           /* +0x07  data_fd2_battle_cursor_screen_x, read back zero-extended */
    uint8 cursor_screen_y;           /* +0x08  data_fd2_battle_cursor_screen_y, read back zero-extended */
    uint8 party_member_count;        /* +0x09  data_fd2_shared_menu_party_member_count */
    int32 party_gold;                /* +0x0A  data_fd2_shared_party_total_gold */
    uint8 game_speed_flag;           /* +0x0E  data_fd2_ui_game_speed_flag */
    uint8 terrain_hud_user_enabled;  /* +0x0F  data_fd2_ui_terrain_hud_user_enabled */
    uint8 bgm_enabled_flag;          /* +0x10  data_fd2_audio_bgm_enabled_flag */
    uint8 sfx_enabled_flag;          /* +0x11  data_fd2_audio_sfx_enabled_flag */
} save_battle_scalars;
ASSERT_OFFSET(save_battle_scalars, turn_counter,             0x00);
ASSERT_OFFSET(save_battle_scalars, runtime_char_count,       0x01);
ASSERT_OFFSET(save_battle_scalars, chapter_id,               0x02);
ASSERT_OFFSET(save_battle_scalars, view_window_origin_x,     0x03);
ASSERT_OFFSET(save_battle_scalars, view_window_origin_y,     0x04);
ASSERT_OFFSET(save_battle_scalars, cursor_world_x,           0x05);
ASSERT_OFFSET(save_battle_scalars, cursor_world_y,           0x06);
ASSERT_OFFSET(save_battle_scalars, cursor_screen_x,          0x07);
ASSERT_OFFSET(save_battle_scalars, cursor_screen_y,          0x08);
ASSERT_OFFSET(save_battle_scalars, party_member_count,       0x09);
ASSERT_OFFSET(save_battle_scalars, party_gold,               0x0A);
ASSERT_OFFSET(save_battle_scalars, game_speed_flag,          0x0E);
ASSERT_OFFSET(save_battle_scalars, terrain_hud_user_enabled, 0x0F);
ASSERT_OFFSET(save_battle_scalars, bgm_enabled_flag,         0x10);
ASSERT_OFFSET(save_battle_scalars, sfx_enabled_flag,         0x11);
ASSERT_SIZE(save_battle_scalars, 0x12);

/* Battle save: the first SAVE_SLOT_AREA_OFFSET bytes of the save buffer.
 * The save command of the field menu (fd2_field_menu_status_save_load_quit_dispatch)
 * writes it; fd2_load_save_and_init_engine reads it back for the
 * TITLE_MENU_LOAD_BATTLE_SAVE choice, which fd2_title_attract_and_main_menu
 * offers only when scalars.chapter_id is not SAVE_SLOT_EMPTY. */
typedef struct {
    chapter_battle_setup battle_setup;               /* +0x0000  *data_fd2_chapter_battle_setup_ptr */
    runtime_char roster[ROSTER_CHAR_CAPACITY];       /* +0x08A3  party roster buffer (data_fd2_shared_menu_party_roster_buffer_ptr) */
    runtime_char battle_chars[BATTLE_CHAR_CAPACITY]; /* +0x12A3  battle array; scalars.runtime_char_count records are saved */
    uint8 chapter_event_state[CHAPTER_EVENT_STATE_SIZE];   /* +0x30A3  data_fd2_chapter_event_state_ptr */
    save_battle_scalars scalars;                     /* +0x30C3 */
    uint8 reserved_30d5[0x56];                       /* +0x30D5  no field access, up to the first slot record */
} save_battle_state;
ASSERT_OFFSET(save_battle_state, battle_setup,     0x0000);
ASSERT_OFFSET(save_battle_state, roster,           0x08A3);
ASSERT_OFFSET(save_battle_state, battle_chars,     0x12A3);
ASSERT_OFFSET(save_battle_state, chapter_event_state, 0x30A3);
ASSERT_OFFSET(save_battle_state, scalars,          0x30C3);
ASSERT_OFFSET(save_battle_state, reserved_30d5,    0x30D5);
ASSERT_SIZE(save_battle_state, 0x312B);

#pragma pack()
```

2. `src/include/anim.h`：
   - 下面整段若檔中還沒有，就插在 HEAD 已有的一行 `/* ---- globals ---- */` 之前（前後各留一個空行）；已有就確認逐字相同後跳過，不同就停下回報 blocked：

```c
/* Item chosen in the title main menu (fd2_title_attract_and_main_menu),
 * dispatched by fd2_main_menu_dispatcher. */
enum title_menu_choice {
    TITLE_MENU_NEW_GAME         = 0, /* chapter 1 from the start */
    TITLE_MENU_LOAD_SLOT        = 1, /* load a save slot record (fd2_save_slot_selector_ui) */
    TITLE_MENU_LOAD_BATTLE_SAVE = 2  /* load the battle save (fd2_load_save_and_init_engine); offered only when its chapter_id is not SAVE_SLOT_EMPTY */
};
```

   - 第 584 行 `int fd2_title_attract_and_main_menu(void);` 換成 `int /* enum title_menu_choice */ fd2_title_attract_and_main_menu(void);`。
3. `src/anim/aniend.c`：
   - 第 52 行 `int fd2_title_attract_and_main_menu(void)` 換成 `int /* enum title_menu_choice */ fd2_title_attract_and_main_menu(void)`。
   - 第 271 行 `            if (save_buf[0x30C5] != SAVE_SLOT_EMPTY) {`：只把其中的 `save_buf[0x30C5]` 換成 `((save_battle_state *)save_buf)->scalars.chapter_id`。第 270 行的註解不動。
4. `src/include/life.h`：
   - 下面整段若檔中還沒有，就插在第 8 行 `/* ---- globals ---- */` 之前（前後各留一個空行）；已有就確認逐字相同後跳過，不同就停下回報 blocked：

```c
/* Result of fd2_main_menu_dispatcher, kept by main in menu_result. Any other
 * nonzero value also quits: fd2_main_menu_dispatcher passes on the nonzero
 * result of fd2_chapter_transition_menu. */
enum main_menu_result {
    MAIN_MENU_BACK = -1, /* show the title menu again: the save slot pick was cancelled (MENU_SELECT_CANCELLED) */
    MAIN_MENU_PLAY = 0,  /* run the play loop; main shows the title menu again while menu_result stays MAIN_MENU_PLAY */
    MAIN_MENU_QUIT = 1   /* leave the program; also set by main when the play loop ends the game */
};

/* Result of one pass of main's play loop: fd2_game_main_loop, or main itself
 * after the game-over sequence, or fd2_chapter_transition_menu after a won
 * battle (nonzero there also sets MAIN_MENU_QUIT). */
enum play_loop_result {
    PLAY_LOOP_QUIT     = -1, /* fd2_game_main_loop: leaving the battlefield was confirmed in the field menu */
    PLAY_LOOP_CONTINUE = 0,  /* stay in the play loop */
    PLAY_LOOP_TO_TITLE = 1   /* main after fd2_play_game_over_sequence: back to the title menu */
};
```

   - `int fd2_main_menu_dispatcher(void);` 換成 `int /* enum main_menu_result */ fd2_main_menu_dispatcher(void);`。
5. `src/life/main.c`，`main`（每一項只換寫出的那一段，同一行的其他文字不動）：
   - 第 133 行 `        if (menu_result == 0) {` → `        if (menu_result == MAIN_MENU_PLAY) {`。
   - 第 141 行 `                    game_loop_result = 1;` → `                    game_loop_result = PLAY_LOOP_TO_TITLE;`（0x25DFB）。
   - 第 155 行 `                        menu_result = 1;` → `                        menu_result = MAIN_MENU_QUIT;`（0x25E59）。
   - 第 162 行 `            } while (game_loop_result == 0);` → `            } while (game_loop_result == PLAY_LOOP_CONTINUE);`。
   - 第 163 行 `            if (game_loop_result == 0xFFFFFFFF) {` → `            if (game_loop_result == PLAY_LOOP_QUIT) {`（0x25E7C）。
   - 第 164 行 `                menu_result = 1;` → `                menu_result = MAIN_MENU_QUIT;`（0x25E81）。
   - 第 166 行 `        } else if (menu_result == 0xFFFFFFFF) {` → `        } else if (menu_result == MAIN_MENU_BACK) {`（0x25E88）。
   - 第 167 行 `            menu_result = 0;` → `            menu_result = MAIN_MENU_PLAY;`。
   - 第 169 行 `    } while (menu_result == 0);` → `    } while (menu_result == MAIN_MENU_PLAY);`。
   - 第 148 行 `if (exit_inner_loop == 0)` 不動（`fd2_chapter_transition_menu` 的結果，屬於 rest_field_chtrans）。
6. `src/life/main.c`，`fd2_main_menu_dispatcher`：
   - 第 194 行 `int fd2_main_menu_dispatcher(void)` → `int /* enum main_menu_result */ fd2_main_menu_dispatcher(void)`。
   - 第 204 行 `    if (menu_choice == 0) {` → `    if (menu_choice == TITLE_MENU_NEW_GAME) {`。
   - 第 220 行 `        return 0;` → `        return MAIN_MENU_PLAY;`。
   - 第 223 行 `    if (menu_choice == 1) {` → `    if (menu_choice == TITLE_MENU_LOAD_SLOT) {`（0x25F3F）。
   - 第 251 行 `            if (slot_result != -1) {` → `            if (slot_result != MENU_SELECT_CANCELLED) {`（0x26023）。
   - 第 253 行 `                    + data_fd2_ui_menu_cursor_idx * 0xA28` → `                    + data_fd2_ui_menu_cursor_idx * SAVE_SLOT_SIZE`。
   - 第 254 行 `                    + 0x312B;` → `                    + SAVE_SLOT_AREA_OFFSET;`（0x26042）。
   - 第 259 行 `                    (uint32)src[0xA00];` → `                    (uint32)((save_slot_record *)src)->chapter_id;`（0x2605E、0x26064）。
   - 第 261 行 `                    (uint32)src[0xA01];` → `                    (uint32)((save_slot_record *)src)->party_member_count;`（0x2606C）。
   - 第 263 行 `                    *(uint32 *)(src + 0xA02);` → `                    ((save_slot_record *)src)->party_gold;`（0x26075）。
   - 第 265 行 `                    src[0xA06];` → `                    ((save_slot_record *)src)->terrain_hud_user_enabled;`（0x2607D）。
   - 第 266 行 `                data_fd2_ui_game_speed_flag = src[0xA07];` → `                data_fd2_ui_game_speed_flag = ((save_slot_record *)src)->game_speed_flag;`（0x26085）。
   - 第 267 行 `                data_fd2_audio_bgm_enabled_flag = src[0xA08];` → `                data_fd2_audio_bgm_enabled_flag = ((save_slot_record *)src)->bgm_enabled_flag;`（0x2608D）。
   - 第 268 行 `                data_fd2_audio_sfx_enabled_flag = src[0xA09];` → `                data_fd2_audio_sfx_enabled_flag = ((save_slot_record *)src)->sfx_enabled_flag;`（0x26095）。
   - 第 269 行 `                if (data_fd2_chapter_current_chapter_id == 0xFF)` → `                if (data_fd2_chapter_current_chapter_id == SAVE_SLOT_EMPTY)`（0x2609D）。
   - 第 270 行 `                    slot_result = 0;` → `                    slot_result = MENU_SELECT_PENDING;`（0x260A9）。
   - 第 273 行 `        } while (slot_result == 0);` → `        } while (slot_result == MENU_SELECT_PENDING);`（0x260B0-0x260B2）。
   - 第 279 行 `        if (slot_result == 1) {` → `        if (slot_result == MENU_SELECT_CONFIRMED) {`（0x260D9）。
   - 第 302 行 `    return 0;` → `    return MAIN_MENU_PLAY;`。
   - 第 282 行 `if (slot_result == 0)` 不動（`fd2_chapter_transition_menu` 的結果，屬於 rest_field_chtrans）。標頭註解不動（交給第 36 張）。
7. `src/life/main.c`，`fd2_load_save_and_init_engine`：
   - 第 355 行 `            pBuf + 0x8A3, ROSTER_CHAR_CAPACITY * RUNTIME_CHAR_SIZE);` → `            ((save_battle_state *)pBuf)->roster, ROSTER_CHAR_CAPACITY * RUNTIME_CHAR_SIZE);`（0x10114）。
   - 第 360 行 `    data_fd2_chapter_current_chapter_id = (uint32)pBuf[0x30C5];` → `    data_fd2_chapter_current_chapter_id = (uint32)((save_battle_state *)pBuf)->scalars.chapter_id;`（0x100A1、0x10143）。
   - 第 365 行 `            data_fd2_chapter_current_chapter_id * 3 + 2);` → `            data_fd2_chapter_current_chapter_id * FDFIELD_RESOURCES_PER_CHAPTER + FDFIELD_SPAWN_POS_TABLE);`（0x10153）。
   - 第 390 行 `            data_fd2_chapter_current_chapter_id * 3);` → `            data_fd2_chapter_current_chapter_id * FDFIELD_RESOURCES_PER_CHAPTER);`。
   - 第 399 行 `            (uint32)data_fd2_battle_scene_tile_gfx_ptr, (uint32)scene_id * 2);` → `            (uint32)data_fd2_battle_scene_tile_gfx_ptr, (uint32)scene_id * FDSHAP_RESOURCES_PER_TILE_SET);`。
   - 第 404 行 `            (uint32)scene_id * 2 + 1);` → `            (uint32)scene_id * FDSHAP_RESOURCES_PER_TILE_SET + FDSHAP_TILE_ATTRIBUTES);`。
   - 第 409 行 `    data_fd2_battle_runtime_char_count = (uint32)pBuf[0x30C4];` → `    data_fd2_battle_runtime_char_count = (uint32)((save_battle_state *)pBuf)->scalars.runtime_char_count;`（0x10296）。
   - 第 424 行 `    memmove(data_fd2_battle_runtime_char_array_ptr, pBuf + 0x12A3,` → `    memmove(data_fd2_battle_runtime_char_array_ptr, ((save_battle_state *)pBuf)->battle_chars,`（0x10304）。
   - 第 425 行 `            data_fd2_battle_runtime_char_count * 0x50);` → `            data_fd2_battle_runtime_char_count * RUNTIME_CHAR_SIZE);`。
   - 第 427 行 `            pBuf + 0x30A3, CHAPTER_EVENT_STATE_SIZE);` → `            ((save_battle_state *)pBuf)->chapter_event_state, CHAPTER_EVENT_STATE_SIZE);`（0x1031B）。
   - 第 447～459 行，每行只換 `=` 右邊（左邊的全域與縮排不動）：
     - 447 `(uint32)pBuf[0x30C3]` → `(uint32)((save_battle_state *)pBuf)->scalars.turn_counter`（0x103DC）
     - 448 `(uint32)pBuf[0x30C6]` → `(uint32)((save_battle_state *)pBuf)->scalars.view_window_origin_x`（0x103E4）
     - 449 `(uint32)pBuf[0x30C7]` → `(uint32)((save_battle_state *)pBuf)->scalars.view_window_origin_y`（0x103ED）
     - 450 `(uint32)pBuf[0x30C8]` → `(uint32)((save_battle_state *)pBuf)->scalars.cursor_world_x`（0x103F6）
     - 451 `(uint32)pBuf[0x30C9]` → `(uint32)((save_battle_state *)pBuf)->scalars.cursor_world_y`（0x103FF）
     - 452 `(uint32)pBuf[0x30CA]` → `(uint32)((save_battle_state *)pBuf)->scalars.cursor_screen_x`（0x10408）
     - 453 `(uint32)pBuf[0x30CB]` → `(uint32)((save_battle_state *)pBuf)->scalars.cursor_screen_y`（0x10411）
     - 454 `(uint32)pBuf[0x30CC]` → `(uint32)((save_battle_state *)pBuf)->scalars.party_member_count`（0x1041A）
     - 455 `*(uint32 *)(pBuf + 0x30CD)` → `((save_battle_state *)pBuf)->scalars.party_gold`（0x10423）
     - 456 `pBuf[0x30D1]` → `((save_battle_state *)pBuf)->scalars.game_speed_flag`（0x1042B）
     - 457 `pBuf[0x30D2]` → `((save_battle_state *)pBuf)->scalars.terrain_hud_user_enabled`（0x10433）
     - 458 `pBuf[0x30D3]` → `((save_battle_state *)pBuf)->scalars.bgm_enabled_flag`（0x1043B）
     - 459 `pBuf[0x30D4]` → `((save_battle_state *)pBuf)->scalars.sfx_enabled_flag`（0x10443）
   - 第 478 行的 `(uint32)(i + 0x53)` 不動（退回 consts_ui_sprite_index）。註解（第 312、473-474、570、688 行等）不動。
8. 替代寫法（只在第 1～7 項套用後 `apply.py gate` 不是 identical 時用）：把第 3、6、7 項中每個 `((save_battle_state *)pBuf)->scalars.<欄位>` 換成 `pBuf[offsetof(save_battle_state, scalars) + offsetof(save_battle_scalars, <欄位>)]`（金錢那一行換成 `*(int32 *)(pBuf + offsetof(save_battle_state, scalars) + offsetof(save_battle_scalars, party_gold))`）、`((save_battle_state *)pBuf)-><陣列>` 換成 `pBuf + offsetof(save_battle_state, <陣列>)`、`((save_battle_state *)save_buf)->scalars.chapter_id` 換成 `save_buf[offsetof(save_battle_state, scalars) + offsetof(save_battle_scalars, chapter_id)]`、`((save_slot_record *)src)-><欄位>` 換成 `src[offsetof(save_slot_record, <欄位>)]`（金錢換成 `*(int32 *)(src + offsetof(save_slot_record, party_gold))`），其餘不變。這些位移是整數常數運算式，值與 HEAD 的字面值相同。替代寫法後仍不是 identical 就回報 changed。
9. tests/：本設計只新增名稱、沒有改名。套用前以 `grep -rnw "save_battle_state\|save_battle_scalars\|title_menu_choice\|TITLE_MENU_NEW_GAME\|TITLE_MENU_LOAD_SLOT\|TITLE_MENU_LOAD_BATTLE_SAVE\|main_menu_result\|MAIN_MENU_BACK\|MAIN_MENU_PLAY\|MAIN_MENU_QUIT\|play_loop_result\|PLAY_LOOP_QUIT\|PLAY_LOOP_CONTINUE\|PLAY_LOOP_TO_TITLE" src tests` 確認沒有撞名（應無結果；若同批另一個單位已插入逐字相同的段落，命中只能是那一段與它的使用處）。
10. 所有 .c 都只 include `fd2.h`，由它帶入 save.h、anim.h、life.h、ui_menu.h、rsrc.h、common.h，不需新增 include（save.h 自己 include field.h，見第 1 項）。

Ghidra 的兩個 struct `save_battle_scalars`、`save_battle_state`（`/fd2/save`）、三個 enum（`title_menu_choice` 在 `/fd2/anim`，`main_menu_result`、`play_loop_result` 在 `/fd2/life`）與 0x25EBB 的回傳型別由 `ghidra_apply.py` 依 header 建立與套用；0x1F894 的回傳型別在 Ghidra 現在是 void，要先依「### 手動」第 1 項改成 4 byte，ghidra_apply 才能把它套成 `title_menu_choice`；`save_slot_record`、`menu_select_result`（`/fd2/ui_menu`）與 0x30550 的回傳型別屬於前置單位 rest_save_save（`menu_select_result` 由 rest_ui_menu_chintro 定義）。本單位沒有全域、沒有標籤項目。

### 手動

- `fd2_title_attract_and_main_menu`（0x1F894）：以 MCP `set_function_prototype` 把簽章從 `void __cdecl fd2_title_attract_and_main_menu(void)` 改成 `int __cdecl fd2_title_attract_and_main_menu(void)`（回傳 4 byte、放在 EAX；呼叫慣例與沒有參數都不變），改完以 `get_function_by_address` 確認簽章。依據：0x1FF72 `MOV EAX,EBP` 回傳選取索引，呼叫者 0x25ECD `TEST EAX,EAX`、0x25F3F `CMP EAX,0x1` 以整個 EAX 比較。這一項要在 `ghidra_apply.py` 套用回傳型別之前完成：若已先執行 `ghidra_apply.py` 而因這個函式的回傳型別回報 exit 2（它已自己回滾），做完這一項後不加 `--hand-done` 重跑 `ghidra_apply.py`，由它建立 4 byte 的 `title_menu_choice`（`/fd2/anim`）並把 0x1F894 的回傳從 `int` 套成這個 enum。放棄套用時把這個函式的簽章改回 `void`。

## Ghidra 標籤

| 位址 | 標籤 | 處置 | src/ 寫法 | 依據 |
| --- | --- | --- | --- | --- |

## 決定

| 位置 | 值 | 筆數 | src/ 寫法 | 依據 | 說明 |
| --- | --- | --- | --- | --- | --- |
| local:fd2_main_menu_dispatcher:menu_choice | 0x1 | 1 | TITLE_MENU_LOAD_SLOT | 00025ec8, 00025ecd, 00025f3f-00025f42, 00026124 | 主選單選項 1：存檔 slot 選擇讀檔；0 是新遊戲、其他（2）讀回戰場存檔 |
| local:main:exit_outer_loop | 0x1 | 1 | MAIN_MENU_QUIT | 00025e2a-00025e33, 00025e59, 00025e8f-00025e97 | fd2_chapter_transition_menu 回傳非 0 時設定，結束程式 |
| local:main:exit_outer_loop\|ret:fd2_main_menu_dispatcher | 0x1 | 1 | MAIN_MENU_QUIT | 00025e7c-00025e81, 00025e8f-00025e97 | 遊戲迴圈結果為 PLAY_LOOP_QUIT 時設定，結束程式 |
| m:b:ret:malloc+0x0[] | 0x2 | 1 | FDFIELD_SPAWN_POS_TABLE | 00010143-00010156, 0001015d, 0001016a | FDFIELD.DAT 每章資源組的出場位置表，章號 × FDFIELD_RESOURCES_PER_CHAPTER + 2 |
| m:b:ret:malloc+0x0[][] | 0xff | 1 | SAVE_SLOT_EMPTY | 00025ff9-00026004, 00026064-00026067, 0002609d-000260b2 | 讀出的 slot 章號是空 slot 標記時重選 |
| ptr:b:ret:malloc+0x0[] | 0xa00 | 1 | offsetof(save_slot_record, chapter_id) | 0002604a-00026056, 0002605e-00026095, 000300dc, 0003030d | slot 紀錄的名冊之後第一個純量欄位，以它為基底存取其餘欄位（與 rest_save_save 的 0x300DC、0x3030D 同寫法） |
| ret:fd2_chapter_transition_menu\|ret:fd2_game_main_loop | 0x1 | 1 | PLAY_LOOP_TO_TITLE | 00025dde-00025dfb, 00025e74-00025e7f, 00025e8f-00025e91 | 戰敗畫面之後離開遊戲迴圈、回到主選單 |
| ret:fd2_chapter_transition_menu\|ret:fd2_game_main_loop | 0xffffffff | 1 | PLAY_LOOP_QUIT | 00025dd3, 00025e74-00025e81, 000118d5 | fd2_game_main_loop 經 0x118D5 原樣傳回的離開戰場（在場上選單那一層是 FIELD_COMMAND_LEAVE_BATTLEFIELD） |
| ret:fd2_main_menu_dispatcher | 0xffffffff | 1 | MAIN_MENU_BACK | 00025dbd-00025dc8, 00025e88-00025e91, 00026021-0002611e | slot 選擇取消，重播主選單 |
| ret:fd2_save_slot_selector_ui | 0x1 | 1 | MENU_SELECT_CONFIRMED | 00026021, 000260d9-000260dc, 00030711, 0002d3f8 | slot 選擇以確定鍵離開（沿用 rest_ui_menu_chintro 的 enum menu_select_result，與 rest_save_save 一致） |
| ret:fd2_save_slot_selector_ui | 0xffffffff | 1 | MENU_SELECT_CANCELLED | 00026021-00026026, 0003071d, 0002d3f8 | slot 選擇以取消鍵離開，跳過讀取（沿用 enum menu_select_result） |

## 個別決定

| key | src/ 寫法 | 說明 |
| --- | --- | --- |
| D:000100a1:1 | offsetof(save_battle_state, scalars) | 戰場存檔純量子 struct 的位移，ESI 是它的基底（0x100A1） |
| D:00010114:1 | offsetof(save_battle_state, roster) | 名冊在戰場存檔中的位移，memmove 來源（0x10114-0x10121） |
| D:00010304:1 | offsetof(save_battle_state, battle_chars) | 戰場 runtime_char 陣列在戰場存檔中的位移（0x102F3-0x10311） |
| D:0001031b:1 | offsetof(save_battle_state, chapter_event_state) | 格事件旗標在戰場存檔中的位移（0x10319-0x10328） |
| M:00010143:R | offsetof(save_battle_scalars, chapter_id) | 章號，零延伸寫 0x53C03（0x10143-0x10147） |
| M:00010296:R | offsetof(save_battle_scalars, runtime_char_count) | 戰場陣列的筆數，寫 0x53BEB（0x10296-0x1029A） |
| M:000103dc:R | offsetof(save_battle_scalars, turn_counter) | 回合數，寫 0x53BEF（0x103DC-0x103DF） |
| M:000103e4:R | offsetof(save_battle_scalars, view_window_origin_x) | 視窗原點 x，寫 0x53AA9 |
| M:000103ed:R | offsetof(save_battle_scalars, view_window_origin_y) | 視窗原點 y，寫 0x53AAD |
| M:000103f6:R | offsetof(save_battle_scalars, cursor_world_x) | 游標世界 x，寫 0x53AB1 |
| M:000103ff:R | offsetof(save_battle_scalars, cursor_world_y) | 游標世界 y，寫 0x53AB5 |
| M:00010408:R | offsetof(save_battle_scalars, cursor_screen_x) | 游標畫面 x，零延伸寫 0x53AB9 |
| M:00010411:R | offsetof(save_battle_scalars, cursor_screen_y) | 游標畫面 y，零延伸寫 0x53ABD |
| M:0001041a:R | offsetof(save_battle_scalars, party_member_count) | 名冊人數，寫 0x53BFB |
| M:00010423:R | offsetof(save_battle_scalars, party_gold) | 金錢，dword 寫 0x53BF3 |
| M:0001042b:R | offsetof(save_battle_scalars, game_speed_flag) | 遊戲速度，寫 0x53AF9 |
| M:00010433:R | offsetof(save_battle_scalars, terrain_hud_user_enabled) | 地形資訊顯示，寫 0x51AAB |
| M:0001043b:R | offsetof(save_battle_scalars, bgm_enabled_flag) | 背景音樂開關，寫 0x51E61 |
| M:00010443:R | offsetof(save_battle_scalars, sfx_enabled_flag) | 音效開關，寫 0x51E62 |
| D:000104be:1 | - | → consts_ui_sprite_index UI 精靈表的精靈索引（讀檔開場動畫起始張 0x53）由該單位統一設計 |
| D:0001fdd8:1 | offsetof(save_battle_state, scalars) | 標題選單判斷第 3 個選項時，EDI 是戰場存檔純量的基底（0x1FDD8） |
| M:0001fdfc:R | offsetof(save_battle_scalars, chapter_id) | 戰場存檔的章號，與 SAVE_SLOT_EMPTY 比較（0x1FDFC-0x1FE05） |
| D:00026042:1 | SAVE_SLOT_AREA_OFFSET | 第一個 slot 紀錄在存檔緩衝區的位移（0x2602C-0x26048） |
| M:00026064:R | save_slot_record.chapter_id | [EBX+0]（EBX = slot 起點 + 0xA00），slot 的章號，零延伸寫 0x53C03 |
| M:0002606c:R | save_slot_record.party_member_count | [EBX+1]，slot 的名冊人數，寫 0x53BFB |
| M:00026075:R | save_slot_record.party_gold | [EBX+2]，slot 的金錢，dword 寫 0x53BF3 |
| M:0002607d:R | save_slot_record.terrain_hud_user_enabled | [EBX+6]，slot 的地形資訊顯示，寫 0x51AAB |
| M:00026085:R | save_slot_record.game_speed_flag | [EBX+7]，slot 的遊戲速度，寫 0x53AF9 |
| M:0002608d:R | save_slot_record.bgm_enabled_flag | [EBX+8]，slot 的背景音樂開關，寫 0x51E61 |
| M:00026095:R | save_slot_record.sfx_enabled_flag | [EBX+9]，slot 的音效開關，寫 0x51E62 |

## 紀錄對應

| key | src/ 寫法 | 說明 |
| --- | --- | --- |
| D:000100a1:1 | offsetof(save_battle_state, scalars) | 戰場存檔純量子 struct 的位移，ESI 是它的基底（0x100A1） |
| D:00010114:1 | offsetof(save_battle_state, roster) | 名冊在戰場存檔中的位移，memmove 來源（0x10114-0x10121） |
| M:00010143:R | offsetof(save_battle_scalars, chapter_id) | 章號，零延伸寫 0x53C03（0x10143-0x10147） |
| I:00010153:1 | FDFIELD_SPAWN_POS_TABLE | FDFIELD.DAT 每章資源組的出場位置表，章號 × FDFIELD_RESOURCES_PER_CHAPTER + 2 |
| M:00010296:R | offsetof(save_battle_scalars, runtime_char_count) | 戰場陣列的筆數，寫 0x53BEB（0x10296-0x1029A） |
| D:00010304:1 | offsetof(save_battle_state, battle_chars) | 戰場 runtime_char 陣列在戰場存檔中的位移（0x102F3-0x10311） |
| D:0001031b:1 | offsetof(save_battle_state, chapter_event_state) | 格事件旗標在戰場存檔中的位移（0x10319-0x10328） |
| M:000103dc:R | offsetof(save_battle_scalars, turn_counter) | 回合數，寫 0x53BEF（0x103DC-0x103DF） |
| M:000103e4:R | offsetof(save_battle_scalars, view_window_origin_x) | 視窗原點 x，寫 0x53AA9 |
| M:000103ed:R | offsetof(save_battle_scalars, view_window_origin_y) | 視窗原點 y，寫 0x53AAD |
| M:000103f6:R | offsetof(save_battle_scalars, cursor_world_x) | 游標世界 x，寫 0x53AB1 |
| M:000103ff:R | offsetof(save_battle_scalars, cursor_world_y) | 游標世界 y，寫 0x53AB5 |
| M:00010408:R | offsetof(save_battle_scalars, cursor_screen_x) | 游標畫面 x，零延伸寫 0x53AB9 |
| M:00010411:R | offsetof(save_battle_scalars, cursor_screen_y) | 游標畫面 y，零延伸寫 0x53ABD |
| M:0001041a:R | offsetof(save_battle_scalars, party_member_count) | 名冊人數，寫 0x53BFB |
| M:00010423:R | offsetof(save_battle_scalars, party_gold) | 金錢，dword 寫 0x53BF3 |
| M:0001042b:R | offsetof(save_battle_scalars, game_speed_flag) | 遊戲速度，寫 0x53AF9 |
| M:00010433:R | offsetof(save_battle_scalars, terrain_hud_user_enabled) | 地形資訊顯示，寫 0x51AAB |
| M:0001043b:R | offsetof(save_battle_scalars, bgm_enabled_flag) | 背景音樂開關，寫 0x51E61 |
| M:00010443:R | offsetof(save_battle_scalars, sfx_enabled_flag) | 音效開關，寫 0x51E62 |
| D:000104be:1 | - | → consts_ui_sprite_index UI 精靈表的精靈索引（讀檔開場動畫起始張 0x53）由該單位統一設計 |
| D:0001fdd8:1 | offsetof(save_battle_state, scalars) | 標題選單判斷第 3 個選項時，EDI 是戰場存檔純量的基底（0x1FDD8） |
| M:0001fdfc:R | offsetof(save_battle_scalars, chapter_id) | 戰場存檔的章號，與 SAVE_SLOT_EMPTY 比較（0x1FDFC-0x1FE05） |
| I:00025dfb:1 | PLAY_LOOP_TO_TITLE | 戰敗畫面之後離開遊戲迴圈、回到主選單 |
| I:00025e59:1 | MAIN_MENU_QUIT | fd2_chapter_transition_menu 回傳非 0 時設定，結束程式 |
| I:00025e7c:1 | PLAY_LOOP_QUIT | fd2_game_main_loop 經 0x118D5 原樣傳回的離開戰場（在場上選單那一層是 FIELD_COMMAND_LEAVE_BATTLEFIELD） |
| I:00025e81:1 | MAIN_MENU_QUIT | 遊戲迴圈結果為 PLAY_LOOP_QUIT 時設定，結束程式 |
| I:00025e88:1 | MAIN_MENU_BACK | slot 選擇取消，重播主選單 |
| I:00025f3f:1 | TITLE_MENU_LOAD_SLOT | 主選單選項 1：存檔 slot 選擇讀檔；0 是新遊戲、其他（2）讀回戰場存檔 |
| I:00026023:1 | MENU_SELECT_CANCELLED | slot 選擇以取消鍵離開，跳過讀取（沿用 enum menu_select_result） |
| D:00026042:1 | SAVE_SLOT_AREA_OFFSET | 第一個 slot 紀錄在存檔緩衝區的位移（0x2602C-0x26048） |
| I:0002605e:1 | offsetof(save_slot_record, chapter_id) | slot 紀錄的名冊之後第一個純量欄位，以它為基底存取其餘欄位（與 rest_save_save 的 0x300DC、0x3030D 同寫法） |
| M:00026064:R | save_slot_record.chapter_id | [EBX+0]（EBX = slot 起點 + 0xA00），slot 的章號，零延伸寫 0x53C03 |
| M:0002606c:R | save_slot_record.party_member_count | [EBX+1]，slot 的名冊人數，寫 0x53BFB |
| M:00026075:R | save_slot_record.party_gold | [EBX+2]，slot 的金錢，dword 寫 0x53BF3 |
| M:0002607d:R | save_slot_record.terrain_hud_user_enabled | [EBX+6]，slot 的地形資訊顯示，寫 0x51AAB |
| M:00026085:R | save_slot_record.game_speed_flag | [EBX+7]，slot 的遊戲速度，寫 0x53AF9 |
| M:0002608d:R | save_slot_record.bgm_enabled_flag | [EBX+8]，slot 的背景音樂開關，寫 0x51E61 |
| M:00026095:R | save_slot_record.sfx_enabled_flag | [EBX+9]，slot 的音效開關，寫 0x51E62 |
| I:0002609d:1 | SAVE_SLOT_EMPTY | 讀出的 slot 章號是空 slot 標記時重選 |
| I:000260d9:1 | MENU_SELECT_CONFIRMED | slot 選擇以確定鍵離開（沿用 rest_ui_menu_chintro 的 enum menu_select_result，與 rest_save_save 一致） |
