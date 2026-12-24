# rest_save_save
判斷者：agent-design
審核者：agent-review
審核結果：通過

## 設計

本單位是 src/save/save.c 七個函式中其他單位沒有列為候選的必要紀錄，加上 object2_00053a81 指派的兩筆（0x306A2、0x30711）與 rest_gfx_rndmenu 退回的兩筆 slot 紀錄存取（0x30495、0x3053E）。逐一讀過的函式：`fd2_save_runtime_char_to_template`（0x11506）、`fd2_save_crypt_buffer`（0x4DBD8）、`fd2_battle_reset_tile_transient_state`（0x4DBFC）、`fd2_save_current_state_to_slot`（0x30012）、`fd2_load_state_from_selected_slot`（0x301F4）、`fd2_save_slot_selector_ui`（0x30550，經 0x2D3F8 的共用尾段返回）、`fd2_render_save_slot_grid`（0x30437，只看 slot 紀錄的讀取）。分成七類：

1. **存檔 slot 紀錄：save.h 新增 struct `save_slot_record`（0xA28 byte）。** 寫入端 0x300AF-0x300C6 以 `slot 編號 × 0xA28 + 0x312B` 算出紀錄起點（EBX），0x300C8-0x300D4 `memmove(EBX, [0x53BF7], 0xA00)` 把整個隊伍名冊（`ROSTER_CHAR_CAPACITY` 筆 `runtime_char`）存進紀錄開頭，0x300DC `ADD EBX,0xa00` 後以 [EBX+k] 寫七個純量欄位；讀取端 0x302F9-0x30305 反向 memmove，0x3030D `ADD EBX,0xa00` 後讀同樣的七個欄位，`fd2_render_save_slot_grid` 0x30495、0x3053E 讀 [ESI+0xA00] 決定空 slot 與章名。各欄位的寬度與意義取自寫入端的來源全域與讀取端的目的全域（讀寫兩端逐欄相同）：

   | 位移 | 欄位 | 型別 | 寫入（來源） | 讀出（目的） |
   | --- | --- | --- | --- | --- |
   | +0x000 | `roster[ROSTER_CHAR_CAPACITY]` | `runtime_char` | 0x300D4 memmove 自 [0x53BF7] | 0x30305 memmove 到 [0x53BF7] |
   | +0xA00 | `chapter_id` | `uint8` | 0x300E2-0x300E7 `data_fd2_chapter_current_chapter_id` 的低 byte | 0x30313 `MOVZX` 後 0x30316 存回該全域；0x302AD、0x30495、0x3053E 讀出與 0xFF 比較 |
   | +0xA01 | `party_member_count` | `uint8` | 0x300E9-0x300EE `data_fd2_shared_menu_party_member_count` 的低 byte | 0x3031B `MOVZX` 後 0x3031F |
   | +0xA02 | `party_gold` | `int32` | 0x300F1-0x300F6 `data_fd2_shared_party_total_gold` 的 dword | 0x30324-0x30327 |
   | +0xA06 | `terrain_hud_user_enabled` | `uint8` | 0x300F9-0x300FE `data_fd2_ui_terrain_hud_user_enabled` | 0x3032C-0x3032F |
   | +0xA07 | `game_speed_flag` | `uint8` | 0x30101-0x30106 `data_fd2_ui_game_speed_flag` | 0x30334-0x30337 |
   | +0xA08 | `bgm_enabled_flag` | `uint8` | 0x30109-0x3010E `data_fd2_audio_bgm_enabled_flag` | 0x3033C-0x3033F |
   | +0xA09 | `sfx_enabled_flag` | `uint8` | 0x30111-0x30116 `data_fd2_audio_sfx_enabled_flag` | 0x30344-0x30347 |
   | +0xA0A | `reserved_a0a[0x1E]` | `uint8` | 不寫 | 不讀 |

   - `chapter_id` 存的是 `enum chapter_id` 的值，空 slot 是 `SAVE_SLOT_EMPTY`（0x302B4、0x3049C `CMP EAX,0xff`；沒有 FD2.SAV 時整個緩衝區以 0xFF 填滿，0x30073-0x3007E）。一個欄位取兩個 enum 的值，所以不加 `/* enum */` 註明，只在註解寫明；Ghidra 端也維持 1 byte 的 `uint8`（Ghidra 的 `chapter_id` enum 是 4 byte，不適用）。
   - `party_gold` 的號性跟它兩端的全域 `data_fd2_shared_party_total_gold`（`int32`）相同；欄位只以 dword 整個搬移，沒有比較。+0xA02 不對齊，`#pragma pack(1)`。
   - `reserved_a0a`：寫入端只寫到 +0xA09（0x30116 之後就去開檔），讀取端只讀到 +0xA09（0x30347），`fd2_render_save_slot_grid` 只讀 +0xA00。第 4 個 slot（編號 3）的最後 4 byte（+0xA24～+0xA27）就是檔案的檢查碼欄位 `SAVE_FILE_CHECKSUM_OFFSET`（0x312B + 3 × 0xA28 + 0xA24 = 0x59C7；0x3013B 寫入），註解寫明。
   - 紀錄起點沿用 HEAD 的 `SAVE_SLOT_AREA_OFFSET`、`SAVE_SLOT_SIZE`（params_gfx_rndmenu 已定義），`ASSERT_SIZE(save_slot_record, SAVE_SLOT_SIZE)`。
   - 平的切法：這七個值從來不以整塊複製或以指標傳出（寫入、讀回都逐欄搬，0x300E2-0x30116、0x30313-0x30347），`fd2_render_save_slot_grid` 直接讀 [ESI+0xA00]（0x30495、0x3053E），沒有「+0xA00 起是一個子記錄」的使用證據，所以寫成平的七個欄位。第三個讀取端 `fd2_main_menu_dispatcher`（rest_life_main）0x2605E `ADD EBX,0xa00` 後 0x26064-0x26095 讀 [EBX+0]～[EBX+9]，與 0x300DC-0x30116、0x3030D-0x30347 逐欄相同；rest_life_main 不另定義這個 struct，沿用本單位的版面（它的設計第 2 項），所以 save.h 只有這一份定義。
   - src/save/save.c 的 `slot_base` 改成 `save_slot_record *`，欄位以 `->` 存取；起點運算式保持原本的項目順序（`pBuf + 游標 × SAVE_SLOT_SIZE + SAVE_SLOT_AREA_OFFSET`），只換字面值。src/gfx/rndmenu.c 的 `slot_base` 是 `uint8 *`（rest_gfx_rndmenu 改寫它的起點），本單位只把該行的 `0xa00` 換成 `offsetof(save_slot_record, chapter_id)`，不與它的修改重疊。

2. **slot 選擇的結果：沿用 rest_ui_menu_chintro 的 `enum menu_select_result`（HEAD 的 ui_menu.h 第 99-107 行已有，Ghidra 已有 4 byte 的 `/fd2/ui_menu/menu_select_result`；套用時確認逐字相同）。** `fd2_save_slot_selector_ui` 的 ESI 在 0x30566 `XOR ESI,ESI` 清 0；非手動模式時 0x30669-0x30696 把 0xE0（數字鍵盤 Enter）與 0x52（Insert）換成 0x1C、0x53（Delete）換成 0x01；確認鍵（0x30707 Enter、0x3070C 空白鍵）時 0x30711 `MOV ESI,0x1`，Esc 時 0x3071D `MOV ESI,0xffffffff`，其他鍵 ESI 不變；0x30722 `TEST ESI,ESI`／0x30724 `JZ 0x3063e` 為 0 時回到讀鍵，否則 0x3072A `JMP 0x2d3f8` 到共用尾段（0x2D3F8 `MOV EAX,ESI`、POP EBP/EDI/ESI/EBX、RET）以 ESI 為回傳值；選中的 slot 留在 `data_fd2_ui_menu_cursor_idx`（0x53C57）。這與 chintro 的三個選取迴圈逐步相同：初值 0（0x2E6C4、0x2E8E5 `XOR ESI,ESI`）、確認 1 與取消 −1（0x2E8B1／0x2E8BD、0x2EA72／0x2EA7E）、`TEST`／`JZ` 回到讀鍵（0x2E8C2、0x2EA83），`fd2_party_roster_class_select_loop` 也是 0x2EA8B `JMP 0x2d3f8` 經同一個尾段返回；chintro 的 `fd2_town_facility_menu_input_loop` 的游標也是 0x53C57；按鍵替換（數字鍵盤 Enter、Insert → Enter，Delete → Esc）也與 chintro enum 註解列的按鍵相同。所以這是同一種選單選取迴圈的同一組三值結果，沿用 `menu_select_result`，不另訂同值名稱（object2_00053a81 的交出事項也建議 chintro、promote 與本函式共用一組）。
   - 0 是迴圈中「還沒按確認或取消」的狀態，chintro 把它列成 `MENU_SELECT_PENDING`，本函式寫成 `result = MENU_SELECT_PENDING;`（0x30566）與 `if (result != MENU_SELECT_PENDING)`（0x30722）（`XOR`／`TEST` 沒有立即數紀錄，不認領）。呼叫者看不到 0，但 enum 是迴圈的結果狀態，0 正是迴圈條件本身，與 chintro 一致列出。
   - 呼叫者都只與 −1 比較：0x300A1／0x301DD（存檔，EBP）、0x30285（讀檔，EBX）、0x30421（讀檔，ESI），寫 `MENU_SELECT_CANCELLED`。讀檔成功後 0x303C9 `MOV ESI,0xffffffff` 把同一個結果變數設成取消值，使 0x30421 離開迴圈；它是同一個量（src/ 的 `slot_result`）被設成「取消」，寫同一個常數。
   - 不沿用 dialog.h 的 `enum dialog_prompt_result`：那是 `fd2_dialog_yes_no_prompt_loop`（是非提示框）的回傳，經 0x13FCC 的另一個尾段，只有 −1 與 1、提示框結束時游標留在 `DIALOG_CHOICE_*`；本函式是選單游標的選取迴圈，與 chintro 的選取迴圈同型。
   - 不另立 `enum save_slot_select_result`：它與 `menu_select_result` 同值同義，只是把同一種迴圈的結果按呼叫的子系統再取一次名，違反「同一個值或名稱別人已定義過時沿用」。已審核通過的 rest_life_main 也用同一組名稱：它以本單位為前置單位，0x26023 `CMP EAX,-0x1` 寫 `MENU_SELECT_CANCELLED`、0x260D9 `CMP ESI,0x1` 寫 `MENU_SELECT_CONFIRMED`、0x260A9／0x260B0 的 0 寫 `MENU_SELECT_PENDING`，回傳註明 `int /* enum menu_select_result */`，兩份紀錄一致。
   - 原型與定義的回傳註明 `int /* enum menu_select_result */`。enum 有負值成員；src/ 的 `slot_result` 是 `uint32`，與 −1 的相等比較轉成 0xFFFFFFFF，指令相同。save.h 只在註解中提到 `menu_select_result`，不需要 include ui_menu.h；save.c 經 fd2.h 同時取得兩個 header（fd2.h 第 17、20 行）。

3. **slot 數：照抄 rest_gfx_rndmenu 的 `enum save_slot_count`。** 0x306A2 `CMP dword ptr [0x53C57],0x3`／0x306A9 `JZ` 時下移鍵無效：游標已在最後一個 slot。`fd2_render_save_slot_grid` 0x304C9 `CMP EBX,0x4` 的 slot 數 4 由 rest_gfx_rndmenu 命名 `SAVE_SLOT_COUNT`（已審核通過），這裡是同一個量減 1，寫 `SAVE_SLOT_COUNT - 1`。只做相等比較，號性不影響指令。本單位逐字照抄它「## 套用」第 2 項的段落（沒有才插入）。

4. **slot 面板滑入：沿用 dialog.h 的 `DIALOG_FRAME_BOTTOM_ROW`、`DIALOG_SLIDE_ROWS_PER_FRAME`、`DIALOG_SLIDE_OUT_FRAME_END`。** 0x30617 `MOV EBX,0x5`、0x3062A `IMUL EAX,EBX,0xd`、0x3062D `ADD EAX,0x70`、0x30631 `CALL 0x1974C`（fd2_slide_panel_down_step，緩衝區 [0x53C5B]、[0x53C63]）、0x30639 `DEC EBX`、0x3063C `JGE`：畫格 5 到 0。滑出 `fd2_close_intro_dialog_with_slide_out`（0x2D31B）以同一個函式、同兩個緩衝區畫畫格 1 到 5（0x2D326 `MOV EBX,0x1`、0x2D339 `IMUL EAX,EBX,0xd`、0x2D33C `ADD EAX,0x70`、0x2D349 `CMP EBX,0x6`），而且 slot 面板就是由它收起（存檔 0x301D8、讀檔 0x30280 都 `CALL 0x2D31B`）。所以滑入是同一段列帶動畫倒著播：停駐列 0x70 寫 `DIALOG_FRAME_BOTTOM_ROW`、每格 0xD 列寫 `DIALOG_SLIDE_ROWS_PER_FRAME`、起始畫格 5 是滑出的最後一格，寫 `DIALOG_SLIDE_OUT_FRAME_END - 1`。0x305E2 的面板標頭位置（`PIXEL_ADDR(0, SCREEN_PITCH, WIDE_PANEL_MARGIN, 0x70)`）不是本單位的紀錄，不改。

5. **戰場格的清除：沿用 battle.h 的 `battle_tile_map`、`battle_tile`、`BATTLE_TILE_NOT_IN_RANGE`、`BATTLE_TILE_EVENT_MASK`、`BATTLE_TILE_ID_MASK`。** `fd2_battle_reset_tile_transient_state` 0x4DC02 EDI = 參數 1，0x4DC07 `MOV AL,[EDI]`、0x4DC09 `MOV AH,[EDI+0x2]` 讀寬、高的低 byte（`battle_tile_map.width`、`height`），0x4DC0C `MUL AH` 得格數；0x4DC10 `ADD EDI,0x4`（params_save_save 已寫成 `offsetof(battle_tile_map, tiles)`）；迴圈 0x4DC15 寫 +3 為 0xFF（0x4DC13 `MOV AL,0xff`）、0x4DC18-0x4DC1E 把 +2 AND 0x1F、0x4DC21-0x4DC27 把 +1 AND 0x3、0x4DC2A `ADD EDI,0x4` 前進一格。
   - +3 是 `battle_tile.range_mark`，0xFF 寫 `BATTLE_TILE_NOT_IN_RANGE`（battle.h 的註解本來就說它由本函式寫入）。
   - +2 是 `battle_tile.flags`，0x1F 保留格事件編號，寫 `BATTLE_TILE_EVENT_MASK`（rest_battle_battle 的定義與交出事項；與 0x12E70 同值同義）。
   - +1 是 `battle_tile.tile_word` 的高 byte，0x03 保留圖塊編號（低 10 bit）的 bit 8～9，寫 `BATTLE_TILE_ID_MASK >> 8`（rest_battle_battle 的交出事項；0x3FF >> 8 = 3）。
   - 格大小 4 寫 `sizeof(battle_tile)`（`ASSERT_SIZE(battle_tile, 4)`）。
   - header 的兩筆讀取寫 `offsetof(battle_tile_map, width)`、`offsetof(battle_tile_map, height)`；可攜 C 版以 `uint8 *` 讀那兩個位移的 byte，與原版只讀低 byte 一致。預設建置是逐條照原版的內嵌組語，組語字串只能寫字面值（`0ffh`、`1fh`、`3`、`add edi,4`），這些名稱寫在函式標頭與可攜 C 版。各格 byte 的索引一併改成 `offsetof(battle_tile, ...)`（值相同的常數，那幾筆 `array_elem` 不在候選中，target 沒有引用名稱，不認領）。

6. **死亡旗標：`CHARFLAG_DEAD`。** `fd2_save_runtime_char_to_template` 0x1158E `AND byte ptr [EBX+0x5],0x1`、0x11592 `MOVZX`、0x11596 `CMP EAX,0x1`／0x11599 `JZ` 跳過 HP 回滿：`runtime_char.flags` 只留死亡位元再與它比較，兩筆都寫 `CHARFLAG_DEAD`（runtime_char 紀錄已指明）。0x11555 `MOVZX EAX,byte ptr [EDI+0x8]` 讀 runtime 陣列該筆的 `runtime_char.char_id`（與 0x11559 讀名冊的同一欄位比較，runtime_char 已認領後者）；src/ 的 `rt_char[8]` 是 `uint8 *` 的索引，與 runtime_char 對同一函式其他欄位的處理一樣留給逐函式改寫，本設計不改那一行。

7. **存檔加密的三個參數保留字面。** 0x4DBE5 `MOV DX,0xa5`、0x4DBEA `ADD DX,0x9014`、0x4DBEF `ROL DX,0x3`：金鑰流「狀態 = (狀態 + 0x9014) 左旋 3 位」從 0xA5 起。預設建置的函式本體是 `#pragma aux` 內嵌組語（save.c 第 191-194 行），組語字串裡不能用 enum 常數；portable C 版若改用名稱，兩份寫法就不一致。函式標頭已逐一說明這三個值，加數 0x9014 與旋轉數 3 也與 `fd2_advance_rng_state`（0x4E895-0x4E8A8）同一條遞推式，object3_00060000 已決定那邊保留字面並建議這裡一致。三筆都保留字面（`0xa5`、`0x9014`、`3`）。

## 型別、長度、邊界與依據

- 本單位的 ghidra.tsv 沒有項目，「## Ghidra 標籤」表沒有列；本單位沒有自己的全域（用到的全域都已由其他紀錄決定型別），「## 全域型別」一節省略。
- `save_slot_record`：0xA28 byte（`SAVE_SLOT_SIZE`），`#pragma pack(1)`。`roster` 是 `ROSTER_CHAR_CAPACITY`（0x20）× `RUNTIME_CHAR_SIZE`（0x50）= 0xA00 byte（0x300C8、0x302F9 `PUSH 0xa00`）；`reserved_a0a` 0xA28 − 0xA0A = 0x1E byte。位移依 asm：0xA00（0x300DC、0x3030D、0x302AD、0x30495）、+1（0x300EE、0x3031B）、+2（0x300F6、0x30324）、+6～+9（0x300FE-0x30116、0x3032C-0x30344）。Ghidra 由腳本在 `/fd2/save` 新建，`roster` 是 `/fd2/common/runtime_char` 的陣列。Ghidra 中沒有同名型別（`search_data_types save` 只有 `save_file_layout`、`save_slot_layout`、`save_slot_state`）。
- 讀寫的指令寬度：`chapter_id` 寫入 `MOV byte ptr [EBX],AL`（0x300E7），讀出 `MOVZX`（0x30313）存成 int32 全域，`uint8` 欄位到 int32 的提升是零延伸，與 `MOVZX` 相同；`party_member_count` 同（0x300EE、0x3031B）；`party_gold` dword（0x300F6、0x30324）；其餘四個 byte 欄位以 `MOV AL` 搬移（0x300FE-0x30116、0x3032C-0x30347）。
- `enum menu_select_result`：有負值成員；HEAD 的 src/include/ui_menu.h 第 99-107 行已有這一段（與本單位「## 套用」第 3 項逐字相同），Ghidra 也已有 `/fd2/ui_menu/menu_select_result`（Size 4，`search_data_types menu_select_result`），與回傳註明的 4 byte 寬度相同（EAX，storage 不變）。`slot_result`（`uint32`）與它的比較只有 `!=`（0x300A1、0x301DD、0x30285、0x30421 `CMP reg,-0x1` 後 JZ／JNZ），指令不變；`slot_result = MENU_SELECT_CANCELLED` 存 0xFFFFFFFF，與 0x303C9 相同。函式內 `result`（`int`）的 `= MENU_SELECT_PENDING`／`= MENU_SELECT_CONFIRMED`／`= MENU_SELECT_CANCELLED` 與 `!= MENU_SELECT_PENDING` 都與原字面同值。
- `SAVE_SLOT_COUNT - 1`：常數 3，與 `int32` 游標做 `!=`（0x306A2 `CMP`／0x306A9 `JZ`），號性不影響指令。
- `DIALOG_SLIDE_OUT_FRAME_END - 1` 指定給 `int32 frame`，值 5；迴圈條件 `frame >= 0` 是有號比較（0x3063C `JGE`）。`frame * DIALOG_SLIDE_ROWS_PER_FRAME + DIALOG_FRAME_BOTTOM_ROW` 的結果轉成 `uint32` 推入；fd2_close_intro_dialog_with_slide_out（src/dialog/dialog.c）以同樣的寫法編出 0x2D339 的 `IMUL`。
- `BATTLE_TILE_EVENT_MASK`（0x1F）、`BATTLE_TILE_ID_MASK >> 8`（3）與 `uint8` 做 `&` 後轉回 `uint8`，值與原字面相同；`BATTLE_TILE_NOT_IN_RANGE` 0xFF 存進 `uint8`。`sizeof(battle_tile)` 是 4。
- `CHARFLAG_DEAD`：fd2_save_runtime_char_to_template 的 `roster_entry->flags &= CHARFLAG_DEAD`（0x1158E `AND byte ptr [EBX+0x5],0x1`）與 `roster_entry->flags != CHARFLAG_DEAD`（0x11592 `MOVZX`、0x11596 `CMP EAX,0x1`）都是值 1 的位元運算與相等比較。
- 預期 FD2.EXE 逐 byte 不變：所有替換都是值相同的常數、位移與同位移的欄位存取。

## 後續事項

followups.tsv 沒有第 1 階段留給本票的線索。已 commit 或同批的紀錄交給本單位的事項：

1. object2_00053a81.md「## 交出的事項」與決定表（I:000306a2:1、I:00030711:1 指派給本單位；結果碼 1、−1、0 應以同一組 enum 表示，0x2D3F8 共用尾段）：成立。0x306A2 是最後一個 slot 的索引，寫 `SAVE_SLOT_COUNT - 1`（設計第 3 類）；0x30711／0x3071D／0x30566 的 1、−1、0 是與 chintro 選取迴圈同型的結果，沿用 `enum menu_select_result` 的 `MENU_SELECT_CONFIRMED`、`MENU_SELECT_CANCELLED`、`MENU_SELECT_PENDING`（設計第 2 類）。依據：000306a2, 000306a9, 00030566, 00030711, 0003071d, 00030722, 0003072a, 0002d3f8, 0002ea8b。
2. rest_dialog_dialog.md「## 交出的事項」（選單結果碼若與 1、−1 同義可沿用 `enum dialog_prompt_result`）：不沿用。那是是非提示框的結果（另一個尾段 0x13FCC，沒有迴圈中的 0），本函式是選單選取迴圈，與 chintro 的選取迴圈同型，沿用 `menu_select_result`（設計第 2 類）。依據：00030711, 0003071d, 00030722, 0002d3f8, 00019da3, 00019dc1。
3. rest_battle_battle.md「## 交出的事項」（0x4DC1B 的 0x1F 沿用 `BATTLE_TILE_EVENT_MASK`、0x4DC24 的 0x03 是 `BATTLE_TILE_ID_MASK` 的高 byte）：成立。0x4DC18-0x4DC1E 對格 +2（flags）AND 0x1F，0x4DC21-0x4DC27 對格 +1（tile_word 的高 byte）AND 0x3，寫 `BATTLE_TILE_EVENT_MASK` 與 `BATTLE_TILE_ID_MASK >> 8`（設計第 5 類）。依據：0004dc18, 0004dc1b, 0004dc1e, 0004dc21, 0004dc24, 0004dc27。
4. params_save_save.md（0x4DC2A 的格大小 4 由本單位處理）：成立，寫 `sizeof(battle_tile)`；0x4DC10 的 `offsetof(battle_tile_map, tiles)` 已在 HEAD。依據：0004dc10, 0004dc2a, 0004dc2d。
5. object3_00060000.md「## 交出的事項」（0x4DBEA 的 0x9014 建議與 `fd2_advance_rng_state` 一樣保留字面）：同意，三個加密參數都保留字面（設計第 7 類）。依據：0004dbe5, 0004dbea, 0004dbef。
6. runtime_char.md 第 163 行（I:0001158e:1 寫 `CHARFLAG_DEAD`）：成立，I:00011596:1 同義一併寫（設計第 6 類）。依據：0001158e, 00011592, 00011596, 00011599。
7. param_memset.md「## 交出的事項」（0x302B4 的 0xFF 寫 `SAVE_SLOT_EMPTY`；0x1FDFC-0x1FE00 存檔 +0x30C5 的 0xFF 交持有者）：前半成立，I:000302b4:1 與 src/save/save.c 第 413 行寫 `SAVE_SLOT_EMPTY`。+0x30C5 不在 0x312B 起的 slot 區內，不是 `save_slot_record` 的欄位；那一筆在 `fd2_title_attract_and_main_menu`（src/anim/aniend.c），HEAD 第 270-271 行已寫成 `SAVE_SLOT_EMPTY` 並註明是另一個狀態區塊的章節 byte，與本單位無關。依據：000302ad, 000302b4, 000302b9。
8. params_gfx_rndmenu.md「## 交出的事項」（0x312B、0xA28 沿用 `SAVE_SLOT_AREA_OFFSET`、`SAVE_SLOT_SIZE`；`SAVE_FILE_SIZE` 可改寫成算式）與 base_save_file.md「## 交出的事項」兩項：D:000300c0:1、D:000302a5:1 寫 `SAVE_SLOT_AREA_OFFSET`，save.c 第 315、412 行的 0xa28 寫 `SAVE_SLOT_SIZE`（0x300AF-0x300BE、0x3028E-0x302A3 的移位與加法是 slot 編號 × 0xA28）。`SAVE_FILE_SIZE = 0x59CB` 不改寫：HEAD 的 `enum save_file_layout` 在 save.h 第 13-16 行，排在第 28-31 行的 slot 版面 enum `save_slot_layout` 之前，改寫成以 slot 常數表示的算式就要搬動 HEAD 的段落；而且第 4 個 slot 的最後 4 byte 就是檢查碼（0x3013B），檔案大小等於 slot 區結尾這件事已寫進 `save_slot_record.reserved_a0a` 的註解，不必再以算式表達。檢查碼與第 4 個 slot 尾端重疊的事實（base_save_file 第 62 行）寫進 struct 註解。依據：000300af-000300c6, 0003028e-000302ab, 0003013b, 00030116。
9. rest_gfx_rndmenu.md「## 交出的事項」（已審核通過；退回 M:00030495:R、M:0003053e:R；slot 選擇的游標上限可寫 `SAVE_SLOT_COUNT - 1`；`SAVE_FILE_SIZE` 的改寫）：前兩項成立。0x304D2-0x304ED ESI = 緩衝區 + 0x312B + slot × 0xA28，0x30495、0x3053E `MOVZX EAX,byte ptr [ESI+0xa00]` 是 `save_slot_record.chapter_id`，在「## 個別決定」認領，src/gfx/rndmenu.c 第 680 行只換 `0xa00`；0x306A2 寫 `SAVE_SLOT_COUNT - 1`，照抄它的 enum 段落。第三項見第 8 則。依據：000304d2-000304ed, 00030495, 0003049c, 0003053e, 000306a2。
10. object2_00052539.md「## 交出的事項」（`fd2_load_state_from_selected_slot` 標頭第 4 步的「劇情章」說法應改正）：已交給第 36 張，函式標頭不在本階段修改，本單位不處理。
11. rest_life_main.md（已審核通過）提到本單位的三處：
    - 設計第 2 項與「## 交出的事項」第 1 則（slot 紀錄沿用本單位的平切法 `save_slot_record`，本單位是前置單位）：成立。它不另定義 `save_slot_record`，0x2605E 寫 `offsetof(save_slot_record, chapter_id)`，0x26064-0x26095 的七筆讀取寫 `save_slot_record.<欄位>`（金錢 `party_gold`），與本單位對 0x300DC-0x30116、0x3030D-0x30347 的寫法一致；asm 核對 0x2605E `ADD EBX,0xa00` 後 0x26064 `MOVZX [EBX]`→0x53C03、0x2606C `MOVZX [EBX+1]`→0x53BFB、0x26075 dword [EBX+2]、0x2607D-0x26095 byte [EBX+6]～[EBX+9]，逐欄相同。它的 `save_battle_scalars` 是戰場存檔（+0x30C3）的另一個 struct，與 slot 紀錄無關。兩份版面已一致，不需編排者定案。依據：0002602c-00026095, 000300dc-00030116, 0003030d-00030347。
    - 設計第 4 項與決定表 `ret:fd2_save_slot_selector_ui` 兩列（0x26023 寫 `MENU_SELECT_CANCELLED`、0x260D9 寫 `MENU_SELECT_CONFIRMED`，0x260A9／0x260B0 的 0 寫 `MENU_SELECT_PENDING`，`MAIN_MENU_BACK` 的註解引用 `MENU_SELECT_CANCELLED`，`menu_select_result` 由本單位與 rest_ui_menu_chintro 提供）：成立，與本單位的設計第 2 類一致。asm 核對：0x26021 `MOV ESI,EAX` 存 0x30550 的回傳，0x26023 `CMP EAX,-0x1`／`JZ 0x260ab` 是取消，0x260D9 `CMP ESI,0x1`／`JNZ 0x26119` 是確認；回傳值來自 0x30711 `MOV ESI,0x1`、0x3071D `MOV ESI,0xffffffff` 經 0x2D3F8 `MOV EAX,ESI`。兩份紀錄一致，不需編排者定案。依據：00026021, 00026023, 00026026, 000260d9, 000260dc, 00030711, 0003071d, 0002d3f8。
    - 「## 後續事項」第 9 則（本單位交給它的 0x2602C-0x26095 用 `SAVE_SLOT_SIZE`、`SAVE_SLOT_AREA_OFFSET` 與 `save_slot_record` 欄位）：成立，與本單位的寫法一致。依據：0002602c-00026042, 0002605e-00026095。
12. rest_ui_menu_chintro.md（已審核通過）「## 交出的事項」第 118 行（0x30711 若是同樣的 0 繼續／1 確認／−1 取消選取迴圈，照抄 `enum menu_select_result`）：成立。0x30566 `XOR ESI,ESI`、0x30711 `MOV ESI,0x1`、0x3071D `MOV ESI,0xffffffff`、0x30722 `TEST ESI,ESI`／0x30724 `JZ 0x3063e` 回到讀鍵、0x3072A `JMP 0x2d3f8`，與 chintro 的 0x2E8E5／0x2EA72／0x2EA7E／0x2EA83／0x2EA8B 逐步相同，且共用 0x2D3F8 尾段（`MOV EAX,ESI` 後 RET）。照抄它「## 套用」第 1 項的段落到 ui_menu.h（本單位「## 套用」第 2 項），0 一併寫 `MENU_SELECT_PENDING`。依據：00030566, 00030711, 0003071d, 00030722, 00030724, 0003072a, 0002d3f8, 0002ea8b。
13. object2_00053a4d.md「## 交出的事項」第 131 行（給持有格旗標與 tile word 遮罩紀錄的單位：`battle_tile.flags` 的 0x1F（0x4DC1B）、`tile_word` 高 byte 的 0x3（0x4DC24）適合訂成遮罩常數）：成立，這兩筆就是本單位的 I:0004dc1b:1、I:0004dc24:1。0x4DC18 `MOV AH,[EDI+0x2]`、0x4DC1B `AND AH,0x1f`、0x4DC1E 存回格 +2（flags），0x4DC21 `MOV AH,[EDI+0x1]`、0x4DC24 `AND AH,0x3`、0x4DC27 存回格 +1（tile_word 高 byte）；已依設計第 5 類寫成 `BATTLE_TILE_EVENT_MASK` 與 `BATTLE_TILE_ID_MASK >> 8`。同一則列的 0x12E70、0x12E6A 與 0x40、0x80、0x60 不在本單位的函式中，不屬本單位。依據：0004dc18, 0004dc1b, 0004dc1e, 0004dc21, 0004dc24, 0004dc27。

## 重大翻案

無

## 交出的事項

- 給編排者：`enum menu_select_result`（rest_ui_menu_chintro 定義、已審核通過）的註解只列三個 chintro 函式為例，`fd2_save_slot_selector_ui`（0x30566 `XOR ESI,ESI`、0x30711 `MOV ESI,0x1`、0x3071D `MOV ESI,0xffffffff`、0x30722 `TEST`／0x30724 `JZ`、0x3072A `JMP 0x2d3f8`）與 rest_ui_menu_promote 的 0x31367、0x30DA5（object2_00053a81 指派）也是同型的選取迴圈。本單位逐字照抄該段，不自行改註解；要不要補列這些函式由編排者決定。依據：00030566, 00030711, 0003071d, 00030722, 0003072a, 0002d3f8, 0002ea8b。
- 共用名稱的協議紀錄（不需處理）：`fd2_save_slot_selector_ui` 的結果碼本單位與已審核通過的 rest_life_main 一致沿用 `menu_select_result`（0x26023 `MENU_SELECT_CANCELLED`、0x260D9 `MENU_SELECT_CONFIRMED`），rest_life_main 以本單位為前置單位，slot 紀錄的欄位寫法（0x2605E-0x26095）也一致；`enum save_slot_count` 逐字照抄已審核通過的 rest_gfx_rndmenu「## 套用」第 2 項。依據：00026023, 000260d9, 0002605e-00026095, 000304c9, 000306a2。
- 給第 36 張（逐函式改寫）：`fd2_save_runtime_char_to_template` 的 `rt_char`、`tmpl` 是 `uint8 *`，`rt_char[8]`、`tmpl[5]`、`tmpl + 0x40` 等可改成 `runtime_char *` 的欄位存取（0x11555 `char_id`、0x1158E `flags`、0x1159B-0x115A7 `hp_max`／`hp_current`／`mp_max`／`mp_current`）；src/save/save.c 第 222-226 行 `fd2_battle_reset_tile_transient_state` 標頭的 `rec[1] &= 0x03` 等說法可改用欄位名。依據：00011555, 0001158e, 0001159b, 000115a7, 0004dc15-0004dc27。

## 套用

**前置單位**：無。用到的既有名稱 `SAVE_SLOT_AREA_OFFSET`、`SAVE_SLOT_SIZE`、`SAVE_SLOT_EMPTY`（save.h）、`ROSTER_CHAR_CAPACITY`、`RUNTIME_CHAR_SIZE`、`runtime_char`、`CHARFLAG_DEAD`（common.h）、`battle_tile_map`、`battle_tile`、`BATTLE_TILE_NOT_IN_RANGE`、`BATTLE_TILE_EVENT_MASK`、`BATTLE_TILE_ID_MASK`（battle.h）、`DIALOG_FRAME_BOTTOM_ROW`、`DIALOG_SLIDE_ROWS_PER_FRAME`、`DIALOG_SLIDE_OUT_FRAME_END`（dialog.h）都已在 HEAD。`enum save_slot_count` 與 rest_gfx_rndmenu 共用、`enum menu_select_result` 與 rest_ui_menu_chintro 共用，都依「沒有才插入」套用，不是前置條件。`save_slot_record` 只有本單位定義；已審核通過的 rest_life_main 沿用它與 `menu_select_result`（0x26023、0x260D9），並以本單位為前置單位，兩份紀錄的寫法一致。本單位的套用不依賴 rest_life_main。

src/ 修改只是新增型別與常數、把字面值換成值相同的常數或同位移的欄位，FD2.EXE 預期逐 byte 不變，以 `apply.py gate` 判定（應為 identical）；任何一項使 FD2.EXE 改變時，還原那一項並回報 blocked。行號是 HEAD 的行號，以引號中的原文定位；同一行的其他文字若已被別的單位改寫，只替換本項指名的那段文字。

1. `src/include/save.h`：檔中還沒有 `save_slot_record` 時，在 `/* ---- src/save/save.c ---- */` 這一行之前插入下面這一段（段後空一行；與其他單位插在同一錨點前的段落各自獨立，先後不影響結果）；已有就確認逐字相同後跳過，不同就停下回報 blocked：

```c
/* One save slot of the save buffer, at SAVE_SLOT_AREA_OFFSET +
 * n * SAVE_SLOT_SIZE: the whole party roster followed by the scalar game
 * state that fd2_save_current_state_to_slot stores and
 * fd2_load_state_from_selected_slot restores. */
#pragma pack(1)

typedef struct {
    runtime_char roster[ROSTER_CHAR_CAPACITY]; /* +0x000 copy of the party roster buffer (data_fd2_shared_menu_party_roster_buffer_ptr) */
    uint8  chapter_id;                /* +0xA00 data_fd2_chapter_current_chapter_id (an enum chapter_id value), or SAVE_SLOT_EMPTY */
    uint8  party_member_count;        /* +0xA01 data_fd2_shared_menu_party_member_count */
    int32  party_gold;                /* +0xA02 data_fd2_shared_party_total_gold */
    uint8  terrain_hud_user_enabled;  /* +0xA06 data_fd2_ui_terrain_hud_user_enabled */
    uint8  game_speed_flag;           /* +0xA07 data_fd2_ui_game_speed_flag */
    uint8  bgm_enabled_flag;          /* +0xA08 data_fd2_audio_bgm_enabled_flag */
    uint8  sfx_enabled_flag;          /* +0xA09 data_fd2_audio_sfx_enabled_flag */
    uint8  reserved_a0a[0x1E];        /* +0xA0A never written or read; in the last slot its final 4 bytes are the file checksum (SAVE_FILE_CHECKSUM_OFFSET) */
} save_slot_record;

ASSERT_OFFSET(save_slot_record, roster,                   0x000);
ASSERT_OFFSET(save_slot_record, chapter_id,               0xA00);
ASSERT_OFFSET(save_slot_record, party_member_count,       0xA01);
ASSERT_OFFSET(save_slot_record, party_gold,               0xA02);
ASSERT_OFFSET(save_slot_record, terrain_hud_user_enabled, 0xA06);
ASSERT_OFFSET(save_slot_record, game_speed_flag,          0xA07);
ASSERT_OFFSET(save_slot_record, bgm_enabled_flag,         0xA08);
ASSERT_OFFSET(save_slot_record, sfx_enabled_flag,         0xA09);
ASSERT_OFFSET(save_slot_record, reserved_a0a,             0xA0A);
ASSERT_SIZE(save_slot_record, SAVE_SLOT_SIZE);

#pragma pack()

```

2. （與 rest_gfx_rndmenu 共用的定義，逐字照抄它「## 套用」第 2 項）`src/include/save.h`：檔中還沒有 `enum save_slot_count` 時，在 `/* ---- src/save/save.c ---- */` 這一行之前插入下面這一段（前後各留一個空行）；已有就確認逐字相同後跳過，不同就停下回報 blocked：

```c
/* Number of save slots in the save buffer (enum save_slot_layout). */
enum save_slot_count {
    SAVE_SLOT_COUNT = 4
};
```

3. （與 rest_ui_menu_chintro 共用的定義，逐字照抄它「## 套用」第 1 項）`src/include/ui_menu.h`：檔中還沒有 `enum menu_select_result` 時，在 HEAD 中已有的 `/* ---- globals ---- */` 這一行之前插入下面這一段（段後空一行）；已有就確認逐字相同後跳過，不同就停下回報 blocked：

```c
/* Result of the menu selection loops (fd2_town_facility_menu_input_loop,
 * fd2_party_roster_single_select_loop, fd2_party_roster_class_select_loop):
 * the loop runs while the result is MENU_SELECT_PENDING and returns the
 * confirm or cancel key that ended it. */
enum menu_select_result {
    MENU_SELECT_CANCELLED = -1, /* Esc (or Delete) */
    MENU_SELECT_PENDING   = 0,  /* no confirm or cancel key yet: keep looping */
    MENU_SELECT_CONFIRMED = 1   /* Enter or Space (or keypad Enter, Insert) */
};
```

   `src/include/save.h` 原型 `int fd2_save_slot_selector_ui(uint32 buf, uint32 mode);` → `int /* enum menu_select_result */ fd2_save_slot_selector_ui(uint32 buf, uint32 mode);`。
4. `src/save/save.c` `fd2_save_runtime_char_to_template`：第 53 行 `                tmpl[5] = (uint8)(tmpl[5] & 1);` → `                tmpl[5] = (uint8)(tmpl[5] & CHARFLAG_DEAD);`；第 54 行 `                if (tmpl[5] != 1) {` → `                if (tmpl[5] != CHARFLAG_DEAD) {`。第 45 行不改。
5. `src/save/save.c` `fd2_battle_reset_tile_transient_state`：
   - 第 248 行 `    tile_count = (uint16)((uint16)pTile[0] * (uint16)pTile[2]);` → `    tile_count = (uint16)((uint16)pTile[offsetof(battle_tile_map, width)] * (uint16)pTile[offsetof(battle_tile_map, height)]);`。
   - 第 251 行 `        pTile[3] = 0xff;` → `        pTile[offsetof(battle_tile, range_mark)] = BATTLE_TILE_NOT_IN_RANGE;`。
   - 第 252 行 `        pTile[2] = (uint8)(pTile[2] & 0x1f);` → `        pTile[offsetof(battle_tile, flags)] = (uint8)(pTile[offsetof(battle_tile, flags)] & BATTLE_TILE_EVENT_MASK);`。
   - 第 253 行 `        pTile[1] = (uint8)(pTile[1] & 0x03);` → `        pTile[offsetof(battle_tile, tile_word) + 1] = (uint8)(pTile[offsetof(battle_tile, tile_word) + 1] & (BATTLE_TILE_ID_MASK >> 8));`。
   - 第 255 行 `        pTile = pTile + 4;`（迴圈內、縮排 8 格的那一行）→ `        pTile = pTile + sizeof(battle_tile);`。第 249 行不改。
   - 函式標頭（第 211-241 行）不改。
6. `src/save/save.c` `fd2_save_current_state_to_slot`：
   - 第 297 行 `    uint8 *slot_base;`（本函式內的第一個）→ `    save_slot_record *slot_base;`。
   - 第 314 行 `        if (slot_result != 0xffffffff) {` → `        if (slot_result != MENU_SELECT_CANCELLED) {`。
   - 第 315 行 `            slot_base = pBuf + data_fd2_ui_menu_cursor_idx * 0xa28 + 0x312b;` → `            slot_base = (save_slot_record *)(pBuf + data_fd2_ui_menu_cursor_idx * SAVE_SLOT_SIZE + SAVE_SLOT_AREA_OFFSET);`。
   - 第 316 行 `            memmove((void *)slot_base,` → `            memmove((void *)slot_base->roster,`。
   - 第 319-325 行依序換成：`            slot_base->chapter_id = (uint8)data_fd2_chapter_current_chapter_id;`、`            slot_base->party_member_count = (uint8)data_fd2_shared_menu_party_member_count;`、`            slot_base->party_gold = data_fd2_shared_party_total_gold;`、`            slot_base->terrain_hud_user_enabled = data_fd2_ui_terrain_hud_user_enabled;`、`            slot_base->game_speed_flag = data_fd2_ui_game_speed_flag;`、`            slot_base->bgm_enabled_flag = data_fd2_audio_bgm_enabled_flag;`、`            slot_base->sfx_enabled_flag = data_fd2_audio_sfx_enabled_flag;`（原文依序是 `slot_base[0xa00] = ...`、`slot_base[0xa01] = ...`、`*(uint32 *)(slot_base + 0xa02) = ...`、`slot_base[0xa06] = ...`、`slot_base[0xa07] = ...`、`slot_base[0xa08] = ...`、`slot_base[0xa09] = ...`，右邊不變）。
   - 第 348 行 `    } while (slot_result != 0xffffffff);`（本函式內的那一個）→ `    } while (slot_result != MENU_SELECT_CANCELLED);`。
7. `src/save/save.c` `fd2_load_state_from_selected_slot`：
   - 第 393 行 `    uint8 *slot_base;`（本函式內的那一個）→ `    save_slot_record *slot_base;`。
   - 第 411 行 `        if (slot_result != 0xffffffff) {` → `        if (slot_result != MENU_SELECT_CANCELLED) {`。
   - 第 412 行 `            slot_base = pBuf + data_fd2_ui_menu_cursor_idx * 0xa28 + 0x312b;` → `            slot_base = (save_slot_record *)(pBuf + data_fd2_ui_menu_cursor_idx * SAVE_SLOT_SIZE + SAVE_SLOT_AREA_OFFSET);`。
   - 第 413 行 `            if (slot_base[0xa00] != 0xff) {` → `            if (slot_base->chapter_id != SAVE_SLOT_EMPTY) {`。
   - 第 415 行 `                        [slot_base[0xa00]] == 0) {` → `                        [slot_base->chapter_id] == 0) {`。
   - 第 417 行 `                            (void *)slot_base, ROSTER_CHAR_CAPACITY * RUNTIME_CHAR_SIZE);` → `                            (void *)slot_base->roster, ROSTER_CHAR_CAPACITY * RUNTIME_CHAR_SIZE);`。
   - 第 418 行 `slot_base[0xa00];` → `slot_base->chapter_id;`；第 419 行 `slot_base[0xa01];` → `slot_base->party_member_count;`。
   - 第 420-421 行 `                    data_fd2_shared_party_total_gold =` 與 `                        *(uint32 *)(slot_base + 0xa02);` → 第 421 行換成 `                        slot_base->party_gold;`（第 420 行不變）。
   - 第 422 行 `slot_base[0xa06];` → `slot_base->terrain_hud_user_enabled;`；第 423 行 `slot_base[0xa07];` → `slot_base->game_speed_flag;`；第 424 行 `slot_base[0xa08];` → `slot_base->bgm_enabled_flag;`；第 425 行 `slot_base[0xa09];` → `slot_base->sfx_enabled_flag;`。
   - 第 445 行 `                    slot_result = 0xffffffff;` → `                    slot_result = MENU_SELECT_CANCELLED;`。
   - 第 462 行 `    } while (slot_result != 0xffffffff);`（本函式內的那一個）→ `    } while (slot_result != MENU_SELECT_CANCELLED);`。
8. `src/save/save.c` `fd2_save_slot_selector_ui`：
   - 第 495 行 `int fd2_save_slot_selector_ui(uint32 sav_decrypted_buf, uint32 manual_mode)` → `int /* enum menu_select_result */ fd2_save_slot_selector_ui(uint32 sav_decrypted_buf, uint32 manual_mode)`。
   - 第 518 行 `    for (intro_iter = 5; intro_iter >= 0; intro_iter--) {` → `    for (intro_iter = DIALOG_SLIDE_OUT_FRAME_END - 1; intro_iter >= 0; intro_iter--) {`。
   - 第 519 行 `        fd2_slide_panel_down_step((uint32)(intro_iter * 0xd + 0x70),` → `        fd2_slide_panel_down_step((uint32)(intro_iter * DIALOG_SLIDE_ROWS_PER_FRAME + DIALOG_FRAME_BOTTOM_ROW),`。
   - 第 544 行 `data_fd2_ui_menu_cursor_idx != 3` → `data_fd2_ui_menu_cursor_idx != SAVE_SLOT_COUNT - 1`（同行其他文字不變）。
   - 第 557 行 `            result = 1;` → `            result = MENU_SELECT_CONFIRMED;`；第 559 行 `            result = -1;` → `            result = MENU_SELECT_CANCELLED;`。
   - 第 501 行 `    result = 0;` → `    result = MENU_SELECT_PENDING;`；第 562 行 `        if (result != 0) {` → `        if (result != MENU_SELECT_PENDING) {`。第 550 行（`data_fd2_ui_menu_cursor_idx != 0` 是游標下界，不是結果）與第 510 行不改。
9. `src/gfx/rndmenu.c` `fd2_render_save_slot_grid`：第 680 行 `        chapter_id = (uint32)slot_base[0xa00];` 中的 `slot_base[0xa00]` → `slot_base[offsetof(save_slot_record, chapter_id)]`（只換這一段；`slot_base` 仍是 `uint8 *`）。該檔以 `#include "fd2.h"` 取得 save.h，不加 include。
10. tests/：沒有識別字改名，不需修改。tests/testglob.c 第 882 行的 `fd2_save_slot_selector_ui` 替身回傳 `int`，原型只加註解，型別不變。

### 手動

- 無。`save_slot_record`、`save_slot_count`（若 Ghidra 中還沒有）由 `ghidra_apply.py` 依 header 在 `/fd2/save` 建立，`menu_select_result` 已在 Ghidra 的 `/fd2/ui_menu`（4 byte，與回傳註明的寬度相同）；`fd2_save_slot_selector_ui` 的回傳改成 `menu_select_result`，仍在 EAX，storage 不變。`chapter_id` 欄位不註明 enum，維持 1 byte 整數。

## Ghidra 標籤

| 位址 | 標籤 | 處置 | src/ 寫法 | 依據 |
| --- | --- | --- | --- | --- |

## 決定

| 位置 | 值 | 筆數 | src/ 寫法 | 依據 | 說明 |
| --- | --- | --- | --- | --- | --- |
| ret:fd2_save_slot_selector_ui | 0xffffffff | 3 | MENU_SELECT_CANCELLED | 000300a1, 000301dd, 00030285, 0003071d | slot 選擇的取消結果 −1 |
| expr:INT_ADD | 0xa00 | 2 | offsetof(save_slot_record, chapter_id) | 000300dc, 000300e7, 0003030d, 00030313 | slot 紀錄的名冊之後第一個純量欄位，以它為基底存取其餘欄位 |
| local:fd2_load_state_from_selected_slot:slot_result\|ret:fd2_save_slot_selector_ui | 0xffffffff | 2 | MENU_SELECT_CANCELLED | 000303c9, 00030421, 00030424 | 讀檔成功後把結果設成取消以結束迴圈，與迴圈條件的比較 |
| m:b:expr:INT_ADD+0x5 | 0x1 | 2 | CHARFLAG_DEAD | 0001158e, 00011592, 00011596, 00011599 | runtime_char.flags 只留死亡位元並與它比較 |
| expr:INT_OR | 0xa5 | 1 | 0xa5 | 0004dbe5 | 存檔金鑰流的初始狀態；內嵌組語本體寫字面，保留字面 |
| expr:INT_OR | 0x9014 | 1 | 0x9014 | 0004dbea | 金鑰流每步的加數，與 fd2_advance_rng_state 一致保留字面 |
| local:fd2_battle_reset_tile_transient_state:uVar1 | 0x3 | 1 | BATTLE_TILE_ID_MASK >> 8 | 0004dc21, 0004dc24, 0004dc27 | tile_word 高 byte 中圖塊編號的 bit 8～9 |
| local:fd2_save_slot_selector_ui:intro_iter | 0x5 | 1 | DIALOG_SLIDE_OUT_FRAME_END - 1 | 00030617, 0003063c, 0002d349 | 滑入從滑出的最後一格倒著播 |
| local:fd2_save_slot_selector_ui:intro_iter | 0xd | 1 | DIALOG_SLIDE_ROWS_PER_FRAME | 0003062a, 0002d339 | 列帶每格移動的列數，與滑出相同 |
| local:fd2_save_slot_selector_ui:intro_iter | 0x70 | 1 | DIALOG_FRAME_BOTTOM_ROW | 0003062d, 0002d33c | 列帶停駐的頂列 |
| local:fd2_save_slot_selector_ui:result | 0x1 | 1 | MENU_SELECT_CONFIRMED | 00030711, 00030722, 0003072a | 確認鍵，選定的 slot 留在游標 |
| local:fd2_save_slot_selector_ui:result | 0xffffffff | 1 | MENU_SELECT_CANCELLED | 0003071d, 00030722, 0003072a | Esc 取消 |
| m:b:expr:INT_ADD+0xa00 | 0xff | 1 | SAVE_SLOT_EMPTY | 000302ad, 000302b4, 000302b9 | 空 slot 的章節 byte |
| m:b:param:fd2_battle_reset_tile_transient_state#0\|ptr:b:param:fd2_battle_reset_tile_transient_state#0\|ptr:b:param:fd2_battle_reset_tile_transient_state#0\|ptr:b:?+0x0[]+0x0[]+0x0[] | 0x1f | 1 | BATTLE_TILE_EVENT_MASK | 0004dc18, 0004dc1b, 0004dc1e | battle_tile.flags 保留格事件編號 |
| m:b:param:fd2_battle_reset_tile_transient_state#0\|ptr:b:param:fd2_battle_reset_tile_transient_state#0\|ptr:b:param:fd2_battle_reset_tile_transient_state#0\|ptr:b:param:fd2_battle_reset_tile_transient_state#0\|ptr:b:?[]+0x0[]+0x0[]+0x0[]+0x0[] | 0xff | 1 | BATTLE_TILE_NOT_IN_RANGE | 0004dc13, 0004dc15 | battle_tile.range_mark 清成不在範圍內 |
| m:g:data_fd2_ui_menu_cursor_idx | 0x3 | 1 | SAVE_SLOT_COUNT - 1 | 000306a2, 000306a9 | 最後一個 slot 的索引 |

## 個別決定

| key | src/ 寫法 | 說明 |
| --- | --- | --- |
| I:0004dc2a:1 | sizeof(battle_tile) | 格游標前進一格 |
| I:0004dbef:1 | 3 | 金鑰流每步左旋的位數，與加數、初始狀態一起保留字面 |
| M:0004dc07:R | offsetof(battle_tile_map, width) | 讀地圖寬度的低 byte 算格數 |
| M:0004dc09:R | offsetof(battle_tile_map, height) | 讀地圖高度的低 byte 算格數 |
| D:000300c0:1 | SAVE_SLOT_AREA_OFFSET | 存檔緩衝區中 slot 區的起點 |
| D:000302a5:1 | SAVE_SLOT_AREA_OFFSET | 存檔緩衝區中 slot 區的起點 |
| M:000300e7:W | save_slot_record.chapter_id | 存入目前章節 |
| M:000300ee:W | save_slot_record.party_member_count | 存入隊伍成員數 |
| M:000300f6:W | save_slot_record.party_gold | 存入隊伍金錢 |
| M:000300fe:W | save_slot_record.terrain_hud_user_enabled | 存入地形資訊開關 |
| M:00030106:W | save_slot_record.game_speed_flag | 存入遊戲速度 |
| M:0003010e:W | save_slot_record.bgm_enabled_flag | 存入背景音樂開關 |
| M:00030116:W | save_slot_record.sfx_enabled_flag | 存入音效開關 |
| M:000302ad:R | save_slot_record.chapter_id | 判斷空 slot 與能否讀取 |
| M:00030313:R | save_slot_record.chapter_id | 讀回目前章節 |
| M:0003031b:R | save_slot_record.party_member_count | 讀回隊伍成員數 |
| M:00030324:R | save_slot_record.party_gold | 讀回隊伍金錢 |
| M:0003032c:R | save_slot_record.terrain_hud_user_enabled | 讀回地形資訊開關 |
| M:00030334:R | save_slot_record.game_speed_flag | 讀回遊戲速度 |
| M:0003033c:R | save_slot_record.bgm_enabled_flag | 讀回背景音樂開關 |
| M:00030344:R | save_slot_record.sfx_enabled_flag | 讀回音效開關 |
| M:00030495:R | save_slot_record.chapter_id | fd2_render_save_slot_grid 判斷空 slot；rest_gfx_rndmenu 退回 |
| M:0003053e:R | save_slot_record.chapter_id | fd2_render_save_slot_grid 取章名；rest_gfx_rndmenu 退回 |
| M:00011555:R | runtime_char.char_id | runtime 陣列該筆的角色 ID，與名冊比較 |

## 紀錄對應

| key | src/ 寫法 | 說明 |
| --- | --- | --- |
| M:00011555:R | runtime_char.char_id | runtime 陣列該筆的角色 ID，與名冊比較 |
| I:0001158e:1 | CHARFLAG_DEAD | runtime_char.flags 只留死亡位元並與它比較 |
| I:00011596:1 | CHARFLAG_DEAD | runtime_char.flags 只留死亡位元並與它比較 |
| I:000300a1:1 | MENU_SELECT_CANCELLED | slot 選擇的取消結果 −1 |
| D:000300c0:1 | SAVE_SLOT_AREA_OFFSET | 存檔緩衝區中 slot 區的起點 |
| I:000300dc:1 | offsetof(save_slot_record, chapter_id) | slot 紀錄的名冊之後第一個純量欄位，以它為基底存取其餘欄位 |
| M:000300e7:W | save_slot_record.chapter_id | 存入目前章節 |
| M:000300ee:W | save_slot_record.party_member_count | 存入隊伍成員數 |
| M:000300f6:W | save_slot_record.party_gold | 存入隊伍金錢 |
| M:000300fe:W | save_slot_record.terrain_hud_user_enabled | 存入地形資訊開關 |
| M:00030106:W | save_slot_record.game_speed_flag | 存入遊戲速度 |
| M:0003010e:W | save_slot_record.bgm_enabled_flag | 存入背景音樂開關 |
| M:00030116:W | save_slot_record.sfx_enabled_flag | 存入音效開關 |
| I:000301dd:1 | MENU_SELECT_CANCELLED | slot 選擇的取消結果 −1 |
| I:00030285:1 | MENU_SELECT_CANCELLED | slot 選擇的取消結果 −1 |
| D:000302a5:1 | SAVE_SLOT_AREA_OFFSET | 存檔緩衝區中 slot 區的起點 |
| M:000302ad:R | save_slot_record.chapter_id | 判斷空 slot 與能否讀取 |
| I:000302b4:1 | SAVE_SLOT_EMPTY | 空 slot 的章節 byte |
| I:0003030d:1 | offsetof(save_slot_record, chapter_id) | slot 紀錄的名冊之後第一個純量欄位，以它為基底存取其餘欄位 |
| M:00030313:R | save_slot_record.chapter_id | 讀回目前章節 |
| M:0003031b:R | save_slot_record.party_member_count | 讀回隊伍成員數 |
| M:00030324:R | save_slot_record.party_gold | 讀回隊伍金錢 |
| M:0003032c:R | save_slot_record.terrain_hud_user_enabled | 讀回地形資訊開關 |
| M:00030334:R | save_slot_record.game_speed_flag | 讀回遊戲速度 |
| M:0003033c:R | save_slot_record.bgm_enabled_flag | 讀回背景音樂開關 |
| M:00030344:R | save_slot_record.sfx_enabled_flag | 讀回音效開關 |
| I:000303c9:1 | MENU_SELECT_CANCELLED | 讀檔成功後把結果設成取消以結束迴圈，與迴圈條件的比較 |
| I:00030421:1 | MENU_SELECT_CANCELLED | 讀檔成功後把結果設成取消以結束迴圈，與迴圈條件的比較 |
| M:00030495:R | save_slot_record.chapter_id | fd2_render_save_slot_grid 判斷空 slot；rest_gfx_rndmenu 退回 |
| M:0003053e:R | save_slot_record.chapter_id | fd2_render_save_slot_grid 取章名；rest_gfx_rndmenu 退回 |
| I:00030617:1 | DIALOG_SLIDE_OUT_FRAME_END - 1 | 滑入從滑出的最後一格倒著播 |
| I:0003062a:2 | DIALOG_SLIDE_ROWS_PER_FRAME | 列帶每格移動的列數，與滑出相同 |
| I:0003062d:1 | DIALOG_FRAME_BOTTOM_ROW | 列帶停駐的頂列 |
| I:000306a2:1 | SAVE_SLOT_COUNT - 1 | 最後一個 slot 的索引 |
| I:00030711:1 | MENU_SELECT_CONFIRMED | 確認鍵，選定的 slot 留在游標 |
| I:0003071d:1 | MENU_SELECT_CANCELLED | Esc 取消 |
| I:0004dbe5:1 | 0xa5 | 存檔金鑰流的初始狀態；內嵌組語本體寫字面，保留字面 |
| I:0004dbea:1 | 0x9014 | 金鑰流每步的加數，與 fd2_advance_rng_state 一致保留字面 |
| I:0004dbef:1 | 3 | 金鑰流每步左旋的位數，與加數、初始狀態一起保留字面 |
| M:0004dc07:R | offsetof(battle_tile_map, width) | 讀地圖寬度的低 byte 算格數 |
| M:0004dc09:R | offsetof(battle_tile_map, height) | 讀地圖高度的低 byte 算格數 |
| I:0004dc13:1 | BATTLE_TILE_NOT_IN_RANGE | battle_tile.range_mark 清成不在範圍內 |
| I:0004dc1b:1 | BATTLE_TILE_EVENT_MASK | battle_tile.flags 保留格事件編號 |
| I:0004dc24:1 | BATTLE_TILE_ID_MASK >> 8 | tile_word 高 byte 中圖塊編號的 bit 8～9 |
| I:0004dc2a:1 | sizeof(battle_tile) | 格游標前進一格 |
