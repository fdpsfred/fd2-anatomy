# rest_gfx_rndmenu
判斷者：agent-design
審核者：agent-review
審核結果：通過

## 設計

本單位是 src/gfx/rndmenu.c 九個繪製函式中其他單位沒有列為候選的 33 筆必要紀錄。它們不是一個資料物件，而是選單版面、存檔 slot 與文字頁的常數；能沿用 HEAD 已有名稱的一律沿用，另外新增四個 enum 與 `enum game_text_page` 的兩個成員。兩筆存檔 slot 紀錄的欄位存取退回 rest_save_save。

**1. 選單清單的列距：新增 `enum menu_list_row_geometry` 的 `MENU_LIST_ROW_HEIGHT = 0x1A`（`src/include/ui_menu.h`）。** 六個函式畫清單時都以「列索引 × 0x1A」得到該列相對第一列的像素列位移，再加第一列的畫面列：

- `fd2_render_chapter_intro_dialog_panels` 模式 2 的肖像列：0x2DC2C `IMUL EAX,ESI,0x1a`、0x2DC2F `LEA EDX,[EAX+0x75]`。
- `fd2_render_party_roster_grid`：0x2EB61-0x2EB6A 以 `SAR 1` 算出格索引 / 2（列），0x2EB6C `IMUL EAX,EAX,0x1a`、0x2EB6F `ADD EAX,0x75`。
- `fd2_render_party_roster_with_item_stat_preview`：0x2EC7C `IMUL EAX,EBP,0x1a`、0x2EC7F `ADD EAX,0x75`。
- `fd2_render_promote_members_grid`：0x30BB7 `IMUL EAX,EDI,0x1a`、0x30BBA `ADD EAX,0x75`。
- `fd2_render_promote_candidates_grid`：0x3116A `IMUL EAX,ESI,0x1a`、0x3116D `ADD EAX,0x75`。
- `fd2_render_shop_item_grid`：0x2DF40-0x2DF45 `IDIV EDI`（EDI = 2）取列，0x2DF47 `IMUL EAX,EAX,0x1a`、0x2DF4A `LEA EDI,[EAX+0x77]`。這一筆（I:0002df47:2）第 1 階段歸為 `plain_value`「畫面座標」，不在本單位候選中；它與上面五處是同一個量（兩欄格子的列距），本設計一併認領（「## 個別決定」）。

這些清單都由 `data_fd2_ui_menu_scroll_offset` 捲動，捲動動畫把清單區上移或下移 3 × `MENU_LIST_SCROLL_STEP_ROWS` + `MENU_LIST_SCROLL_LAST_STEP_ROWS` = 3 × 6 + 8 = 26 列（`src/include/anim.h` 已審核通過的 `enum menu_list_scroll_geometry`），正好是一列。所以 0x1A 是選單清單的列距，同一個名稱用在全部六處。第一列的畫面列 0x75／0x77 是座標，第 1 階段歸為 `plain_value`，不在本設計中。

**2. 一頁格數與欄數：沿用 HEAD 的 `enum menu_list_geometry`（ui_menu.h）。**

- `MENU_GRID_VISIBLE_CELLS`（6）：`fd2_render_party_roster_grid` 0x2EABE `CMP EAX,0x6`／0x2EAC1 `JLE`（隊員數大於 6 才截斷）、0x2EAC3 寫 6 當迴圈上限（0x2EB25 `CMP ESI,[ESP+4]`）；`fd2_render_shop_item_grid` 0x2DC73 寫 6（0x2DC6E 的比較已由 params_gfx_rndmenu 認領為同一常數）。同一段緊接的 0x2EAD0／0x2DC80 `scroll + 6` 已是 `MENU_GRID_VISIBLE_CELLS`（object2_00053f42 認領）。
- 最後一頁的 5 格：`fd2_render_party_roster_grid` 0x2EADB 與 `fd2_render_shop_item_grid` 0x2DC89 在「捲動位移 + 6 大於總數」時把格數寫成 5（0x2EACB-0x2EAD9、0x2DC7B-0x2DC87）。捲動以一列 2 格為單位（`MENU_GRID_COLUMNS`），總數是奇數時最後一頁的最後一列只有 1 格，所以 5 是一頁格數少一格，寫成 `MENU_GRID_VISIBLE_CELLS - 1`。商店那一筆（I:0002dc89:1）第 1 階段歸為 `plain_value`，不在本單位候選中；與隊員名單那一筆是同一段程式的同一個量，本設計一併認領（「## 個別決定」）。
- `MENU_GRID_COLUMNS`（2）：`fd2_render_party_roster_grid` 0x2EB49 `MOV EBP,0x2`／0x2EB55 `IDIV EBP` 取餘數選欄（0x2EB57-0x2EB5E 乘 0x84 得欄位移），0x2EB61-0x2EB6A `SAR EDX,0x1f`／`SUB EAX,EDX`／`SAR EAX,0x1` 是有號除以 2 的商（列）；`fd2_render_shop_item_grid` 0x2DF27 `MOV EDI,0x2`，0x2DF33 與 0x2DF45 兩次 `IDIV EDI` 分別取餘數（欄，0x2DF35 ×0x94）與商（列）。除以 2 用移位實作的移位數 1（I:0002eb6a:1）在 src/ 是除數 2 本身，寫成 `MENU_GRID_COLUMNS`。
- `MENU_PORTRAIT_ROW_VISIBLE_CELLS`（3）：`fd2_render_chapter_intro_dialog_panels` 0x2DBE3 `MOV EBP,0x3`（0x2DBDE `CMP EBP,0x3`／`JLE` 之後，迴圈 0x2DC4C `CMP ESI,EBP`）、`fd2_render_party_roster_with_item_stat_preview` 0x2EC14、`fd2_render_promote_members_grid` 0x30A7A、`fd2_render_promote_candidates_grid` 0x3104D：都是同一段比較之後寫入的迴圈上限，比較已由 object2_00053f42 與 params_gfx_rndmenu 認領為同一常數。

**3. 章節對話角落游標與肖像列的畫面位址：`PIXEL_ADDR`。**

- 0x2DA76 `MOV EDX,0xad430`、0x2DA7B `ADD EDX,[EAX]`（加上角落位移表的一項）推給 `fd2_blit_sprite_with_stride_setup`：0xAD430 = 0xA0000 + 169 × 0x140 + 240，寫成 `PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 240, 169)`，與已審核通過的 rest_input_input 對同一個基準位址（0x2D8A3）的寫法相同。
- 0x2DC3C `ADD EAX,0xa000e`：EAX 是（第 i 列的畫面列）× 0x140（0x2DC32-0x2DC39），加上 0xA000E = 0xA0000 + 第 14 欄，推給 `fd2_tile_blit_24x24_with_dialog_bg_fill` 當目的位址。列的部分在運算式中另外算，常數寫成 `PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 14, 0)`（全部是常數，摺成同一個立即數）。

**4. 招募畫面的格子：沿用 HEAD 的 `enum recruit_grid_geometry`（ui_menu.h）與 `enum portrait_sprite_cache_layout`（rsrc.h）。**

- `fd2_render_recruitment_select_screen` 的迴圈 0x31F8C `MOV EBX,0xa`、0x31F98 與 0x31FB1 兩次 `IDIV EBX` 取格位的商（列）與餘數（欄）：`RECRUIT_GRID_COLUMNS`；0x31F9A `IMUL EAX,EAX,0x1e`：`RECRUIT_GRID_ROW_HEIGHT`；0x31FB3 與游標那一段的 0x31F5B `IMUL EDX,EDX,0x1c`：`RECRUIT_GRID_COLUMN_WIDTH`。三者與 params_gfx_rndmenu 認領的 0x31F30、0x31F40 是同一組格子幾何。
- 0x31FBB `IMUL EAX,ESI,0xc`、0x31FBE `ADD EAX,EDI`、0x31FC0 `ADD EAX,0xc`，0x31FC9 以 `[EBX+EAX*4]` 讀肖像快取的位移表：位移表每個 slot 有 12 項（`PORTRAIT_CACHE_SLOT_FRAME_COUNT`），格位 i 用 slot i+1，加上的 0xC 是跳過 slot 0 的一個 slot 的項數，寫成 `PORTRAIT_CACHE_SLOT_FRAME_COUNT`。游標格位同樣加 1 才當角色索引（0x31F19-0x31F1F `INC EAX` 後推給 `fd2_render_full_char_stat_panel`）。

**5. 存檔 slot 格子：新增 `enum save_slot_count`（`src/include/save.h`），沿用 `SAVE_SLOT_EMPTY`。**

- `fd2_render_save_slot_grid` 0x30445 `XOR EBX,EBX`、0x304C8 `INC EBX`、0x304C9 `CMP EBX,0x4`／0x304CC `JGE` 返回：slot 數 4，命名 `SAVE_SLOT_COUNT = 4`。它與 `SAVE_SLOT_AREA_OFFSET + 4 × SAVE_SLOT_SIZE = SAVE_FILE_SIZE`（save.h）的 4 是同一個量；save.h 的 `SAVE_FILE_SIZE` 怎麼改寫由 rest_save_save 決定（見「## 交出的事項」）。
- 0x3049C `CMP EAX,0xff`／0x304A1 `JNZ`：slot 紀錄 +0xA00 的章節 byte 等於 0xFF 時只畫「無儲存記錄」，就是 save.h 已有的 `SAVE_SLOT_EMPTY`。
- 0x30495、0x3053E `MOVZX EAX,byte ptr [ESI+0xa00]`：ESI 是 slot 紀錄的起點（0x304D2-0x304ED）。slot 紀錄的內部版面（+0 起 0xA00 byte 的隊員名單、+0xA00 起的章節等欄位）由 `fd2_save_current_state_to_slot` 寫入（src/save/save.c 第 315-319 行），應由持有寫入端的 rest_save_save 一次設計；本單位退回這兩筆（`→ rest_save_save`）。

**6. 全域文字資源的頁：`enum game_text_page`（`src/include/dialog.h`）新增兩個基底，沿用 `GAME_TEXT_ITEM_NAME_BASE`。**

- 0x30515 `ADD EAX,0x202`：EAX 是 0x30495 讀出的章節 ID（0x3049C 的 `CMP` 不改 EAX），結果推給 `fd2_display_dialog_scene` 當頁編號（0x3051A-0x30521）。章節標題頁是章節 ID + 0x202（assets/text/global_text.md：0x203 是「第二章」，到 0x21F 是第三十章）。命名 `GAME_TEXT_CHAPTER_TITLE_BASE = 0x202`。頁 0x202 本身是 `GAME_TEXT_NO_SAVE_RECORD`（0x304B5），已審核通過的 param_fd2_display_dialog_scene_1 要求同一個值另取 `_BASE` 常數，照做。
- 0x3053E 重讀章節 ID、0x30545 `ADD EAX,0x226`，經 0x3054B 跳到共用尾段 0x304BA 推入文字資源、0x304C0 呼叫 `fd2_display_dialog_scene`：章節副標頁是章節 ID + 0x226（0x226「孤島」到 0x243「傳說的終章」）。命名 `GAME_TEXT_CHAPTER_SUBTITLE_BASE = 0x226`。
- `fd2_render_shop_item_grid` 0x2DD1B `ADD EAX,0xb5`：EAX 是本格的道具編號（0x2DD17 讀框架 −0x18，0x2DF16 寫入），結果是頁編號（0x2DD20-0x2DD27）：`GAME_TEXT_ITEM_NAME_BASE`。

**7. 戰鬥預覽畫面：新增 `enum battle_preview_layout`（`src/include/gfx.h`），沿用 `CURSOR_SPRITE_BRACKETS`。** `fd2_render_battle_scene_with_portrait_grid_layout`（沒有直接呼叫者）把每個圖塊都交給 `fd2_blit_24x24_tile_to_battle_grid_position`，第 2 個參數是第 1 個參數指向的圖集中的圖塊索引：

- 0x34071-0x3407B 把 `sprintf("%02d")` 得到的兩個 ASCII 數字各減 0x30，0x34080 與 0x3409F `ADD EAX,0x40` 後推入（0x34083、0x340A2）：數字 d 的圖塊是 0x40 + d。命名 `BATTLE_PREVIEW_DIGIT_TILE_BASE = 0x40`。
- 0x340AC 計數歸零，0x340D7 `MOVZX EAX,byte ptr [ESP+4]`、0x340DC `CMP EAX,0x6`／0x340DF `JL`：上排畫 6 個我方圖塊，每個是第 4 個參數陣列的一個 byte（0x340C5）。命名 `BATTLE_PREVIEW_PLAYER_TILE_COUNT = 6`。這個函式沒有呼叫者，陣列由誰填、是否正好 6 個元素無法從呼叫端確認；名稱只說「畫的我方圖塊數」，這是 asm 可以確定的。
- 0x3412A `PUSH 0x0`、0x3412C 推入 `data_fd2_cursor_highlight_sprite_sheet_ptr`（[0x53A4D]）：游標精靈表的第 0 張，四角括號，寫成 `CURSOR_SPRITE_BRACKETS`（已審核通過的 param_fd2_blit_24x24_at_window_relative_pos 交給本單位的事項）。這筆（I:0003412a:0）第 1 階段歸為 `plain_value`，本設計認領（「## 個別決定」）。

## 型別、長度、邊界與依據

- 新增的 enum 只用於常數，沒有新的儲存位置，也沒有參數或欄位以 `/* enum X */` 註明，Ghidra 端只由 ghidra_apply.py 依 header 建立或補上 enum。
- 比較與除法的號性：0x2EAC1、0x2DC71 是有號 `JLE`，0x304CC 是有號 `JGE`，0x340DF 是有號 `JL`，0x2EB55、0x2DF33、0x2DF45、0x31F98、0x31FB1 是有號 `IDIV`，0x2EB61-0x2EB6A 是有號除以 2 的移位序列。src/ 中與有號運算元比較或相除的常數一律寫成 `(int)常數`，運算元是 int 的乘數也寫成 `(int)常數`；這些 `(int)` 不影響指令（`src_conventions.md`「enum 常數在三種用法要寫成 `(int)常數`」）。`fd2_render_chapter_intro_dialog_panels` 的肖像列以 `int` 的索引直接乘常數（0x2DC2C），不加；運算元是 `uint32` 的乘法（名單預覽、教會兩個格子的列索引）也不加。0x3049C 只做相等比較（`JNZ`），不加。
- 邊界：`MENU_GRID_VISIBLE_CELLS - 1` = 5、`PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 240, 169)` = 0xAD430、`PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 14, 0)` = 0xA000E，都是編譯期常數，產生的立即數不變。章節 ID 0～29（CH01～CH30）：0x202 + 29 = 0x21F、0x226 + 29 = 0x243，都在 assets/text/global_text.md 所列的兩段頁範圍內。`SAVE_SLOT_AREA_OFFSET + SAVE_SLOT_COUNT × SAVE_SLOT_SIZE` = 0x312B + 4 × 0xA28 = 0x59CB = `SAVE_FILE_SIZE`。
- 本單位沒有全域（唯一定義在 rndmenu.c 的 `data_fd2_chapter_intro_dialog_subframe_anim_counter` 已由 object2_00053f42 決定型別），「## 全域型別」一節省略。

## 後續事項

followups.tsv 沒有任何一則。已 commit 的設計紀錄中交給本單位或提到本單位候選的各項：

1. object2_00053f42「## 交出的事項」（0x2DBE3）：`icon_count = 3` 沿用 `MENU_PORTRAIT_ROW_VISIBLE_CELLS`。讀過 0x2DBD8-0x2DC4E，同意，I:0002dbe3:1 照此認領。
2. object2_00053f42「## 交出的事項」（0x2DC6E、0x2DC73、0x2EABE、0x2EAC3、0x2DC89、0x2EADB）：6 沿用 `MENU_GRID_VISIBLE_CELLS`，有號比較在 `fd2_render_shop_item_grid` 寫成 `> (int)MENU_GRID_VISIBLE_CELLS`，在 `fd2_render_party_roster_grid`（0x2EAC1 `JLE`）與 int32 的人數比較，直接寫常數；5 由本單位決定。讀過 0x2DC66-0x2DC89 與 0x2EAB5-0x2EAE3，6 照此認領；5 寫成 `MENU_GRID_VISIBLE_CELLS - 1`（理由見「## 設計」2），商店那一筆 I:0002dc89:1 一併認領。
3. object2_00053a81「## 決定」（I:0002eabe:1，0x2EABE 退回本單位）：讀過 0x2EAB5-0x2EAC3，是名單格子一頁 6 格，認領為 `MENU_GRID_VISIBLE_CELLS`。
4. params_gfx_rndmenu「## 交出的事項」（0x2EC14、0x30A7A、0x3104D、0x2DBE3、0x2DC73、0x31F5B、0x31F8C、0x31F9A、M:00030495:R）：前七項讀過 asm 同意，照它給的名稱認領（「## 設計」2、4）。M:00030495:R 的 slot 紀錄 +0xA00 不屬於 `SAVE_SLOT_AREA_OFFSET`／`SAVE_SLOT_SIZE`（那兩個是 slot 紀錄的起點與大小，0x304D2-0x304ED），是 slot 紀錄內部的欄位，退回 rest_save_save。
5. params_gfx_rndmenu「## 交出的事項」（給 rest_save_save、rest_life_main 的一項中提到本單位）：slot 數 4（0x304C9）由本單位命名為 `SAVE_SLOT_COUNT`；`SAVE_FILE_SIZE` 是否改寫成 `SAVE_SLOT_AREA_OFFSET + SAVE_SLOT_COUNT * SAVE_SLOT_SIZE` 交給 rest_save_save（「## 交出的事項」）。
6. param_fd2_blit_24x24_at_window_relative_pos「## 交出的事項」（0x3412A、0x3412C、0x31F27-0x31F2D）：0x3412A 的 0 是游標精靈表 [0x53A4D] 的第 0 張，同意寫成 `CURSOR_SPRITE_BRACKETS`，I:0003412a:0 由本單位認領。0x31F27-0x31F2D（M:00031f2d:R，`+ 6` 讀位移表第 0 項）是位址運算的改寫，屬於逐函式改寫，交給第 36 張。
7. param_fd2_display_dialog_scene_1「## 交出的事項」（0x30515、0x30545）：章節標題頁與副標頁另取 `_BASE` 常數，不改用 `GAME_TEXT_NO_SAVE_RECORD`。照做：`GAME_TEXT_CHAPTER_TITLE_BASE`、`GAME_TEXT_CHAPTER_SUBTITLE_BASE`。
8. consts_fdtxt_page「## 交出的事項」（其他名稱表的基底，章號標題 chapter_id + 0x202、場景副標 chapter_id + 0x226）：讀過 0x30495-0x30521、0x3053E-0x3054B，照 `GAME_TEXT_ITEM_NAME_BASE` 的命名方式加進 `enum game_text_page`。同節提到的 I:0003112b:1 已由 consts_fdtxt_page 認領，不在本單位候選中，無事可做。
9. consts_item_use_effect（I:0002ddca:1、I:0002ddfb:1）與 item_effect（I:0002dc98:1 等五筆）：都已由該單位認領，不在本單位候選中，無事可做。

## 重大翻案

無

## 交出的事項

- 給 rest_save_save：退回 M:00030495:R、M:0003053e:R（`fd2_render_save_slot_grid` 0x30495、0x3053E 讀 slot 紀錄 +0xA00 的章節 byte）。slot 紀錄的內部版面（+0 起 0xA00 byte 隊員名單、+0xA00 起的章節等欄位，src/save/save.c 第 315-319、412-418 行與 src/life/main.c 第 253-259 行的 `[0xa00]`）由持有寫入端 `fd2_save_current_state_to_slot` 的單位一次設計，再認領這兩筆。另外本單位在 save.h 新增 `enum save_slot_count`（`SAVE_SLOT_COUNT = 4`，0x304C9）：slot 選擇介面的游標上限（src/save/save.c 第 544 行 `!= 3`）若是同一個量可寫成 `SAVE_SLOT_COUNT - 1`（號性與比較方式由該單位讀 asm 決定），`SAVE_FILE_SIZE = 0x59CB` 可改寫成 `SAVE_SLOT_AREA_OFFSET + SAVE_SLOT_COUNT * SAVE_SLOT_SIZE`（base_save_file 已核對等式）；沿用時寫逐字相同的 enum 段落（見「## 套用」2）。
- 給 rest_life_main：src/life/main.c 第 253、259 行的 `0xA28`、`[0xA00]` 與 slot 數（若有）沿用 `SAVE_SLOT_SIZE`、`SAVE_SLOT_COUNT` 與 rest_save_save 設計的 slot 紀錄版面；`SAVE_SLOT_COUNT` 沿用時寫逐字相同的 enum 段落（見「## 套用」2）。依據 0x304C9、0x304D2-0x304ED。
- 給編排者（共用定義）：本單位新增 `enum menu_list_row_geometry`（ui_menu.h，`MENU_LIST_ROW_HEIGHT = 0x1A`）與 `enum save_slot_count`（save.h）。同批未 commit 的 rest_ui_menu_shop、rest_ui_menu_chintro、rest_ui_menu_promote、rest_save_save 等單位若對選單清單的列距 26（例如 src/ui_menu/ 中游標框的列位置）或 slot 數 4 另取名稱，請定案為同一個名稱並以逐字相同的段落沿用。依據 0x2DC2C、0x2EB6C、0x2EC7C、0x30BB7、0x3116A、0x2DF47、0x304C9。
- 給第 36 張（逐函式改寫）：
  - `fd2_render_recruitment_select_screen` 0x31F27-0x31F2D（M:00031f2d:R）讀游標精靈表位移表第 0 項，src/gfx/rndmenu.c 第 1001-1002 行寫成 `+ 6` 的位址運算，可改寫成以 `CURSOR_SPRITE_BRACKETS` 索引位移表（param_fd2_blit_24x24_at_window_relative_pos 的交出事項）。
  - `fd2_render_battle_scene_with_portrait_grid_layout` 的兩個迴圈計數是框架上的 byte（0x340AC `MOV byte ptr [ESP+4],0x0`、0x340D3 `INC byte ptr [ESP+4]`、0x340D7 `MOVZX`；0x340E1-0x3410B 同樣），src/ 宣告成 `int32 i`；改寫時依 asm 決定計數的型別。
  - rndmenu.c 各函式標頭中的 0x1A、0x202、0x226、0xA000E、0xAD430、0x40 等字面值說法可改用本設計的常數名；標頭是 plate 的正本，本設計不動它。

## 套用

不依賴其他未 commit 的單位：沿用的 `MENU_GRID_COLUMNS`、`MENU_GRID_VISIBLE_CELLS`、`MENU_PORTRAIT_ROW_VISIBLE_CELLS`、`RECRUIT_GRID_*`、`PORTRAIT_CACHE_SLOT_FRAME_COUNT`、`SAVE_SLOT_EMPTY`、`GAME_TEXT_ITEM_NAME_BASE`、`CURSOR_SPRITE_BRACKETS`、`PIXEL_ADDR`、`SCREEN_BASE`、`SCREEN_PITCH` 都已在 HEAD 的 header。FD2.EXE 應不變（只把字面值換成同值的常數，有號的比較與除法加 `(int)`）。行號都是 HEAD 的。

1. **src/include/ui_menu.h**：下面整段若檔中還沒有，就插在 HEAD 已有的一行 `/* ---- globals ---- */` 之前（前後各留一個空行）；已有就確認逐字相同後跳過，不同就停下回報 blocked：

```c
/* Row pitch of the scrolling menu lists: each row of a two-column grid,
 * of the member portrait row and of the one-column roster lists is drawn
 * MENU_LIST_ROW_HEIGHT pixels below the previous one. A list scroll moves
 * the list area by the same number of rows. */
enum menu_list_row_geometry {
    MENU_LIST_ROW_HEIGHT = 0x1A  /* 26 pixels from one list row to the next */
};
```

2. **src/include/save.h**：下面整段若檔中還沒有，就插在 HEAD 已有的一行 `/* ---- src/save/save.c ---- */` 之前（前後各留一個空行）；已有就確認逐字相同後跳過，不同就停下回報 blocked：

```c
/* Number of save slots in the save buffer (enum save_slot_layout). */
enum save_slot_count {
    SAVE_SLOT_COUNT = 4
};
```

3. **src/include/gfx.h**：下面整段若檔中還沒有，就插在 HEAD 已有的一行 `/* ---- globals ---- */` 之前（前後各留一個空行）；已有就確認逐字相同後跳過，不同就停下回報 blocked：

```c
/* Battle preview screen (fd2_render_battle_scene_with_portrait_grid_layout):
 * tiles of the atlas passed as its first argument. */
enum battle_preview_layout {
    BATTLE_PREVIEW_DIGIT_TILE_BASE   = 0x40, /* tile of decimal digit d = base + d (the chapter number) */
    BATTLE_PREVIEW_PLAYER_TILE_COUNT = 6     /* player tiles drawn in the upper row */
};
```

4. **src/include/dialog.h**（`enum game_text_page`）：
   - 在 HEAD 已有的一行 `    GAME_TEXT_NO_SAVE_RECORD            = 0x202,  /* "<no saved record>": label of an empty save slot */` 之後插入一行（檔中已有逐字相同的這一行就跳過）：
     `    GAME_TEXT_CHAPTER_TITLE_BASE        = 0x202,  /* chapter title page = chapter_id + base (0x203 "chapter 2" .. 0x21F); page 0x202 itself is GAME_TEXT_NO_SAVE_RECORD */`
   - 在 HEAD 已有的一行 `    GAME_TEXT_SAVE_SLOT_NUMBER          = 0x225,  /* "<number>)": save slot number label */` 之後插入一行（檔中已有逐字相同的這一行就跳過）：
     `    GAME_TEXT_CHAPTER_SUBTITLE_BASE     = 0x226,  /* chapter subtitle page = chapter_id + base (0x226-0x243) */`

5. **src/gfx/rndmenu.c**：
   - 第 103 行（fd2_render_chapter_intro_dialog_panels）`            *(int32 *)(cursor_idx * 4 + corner_offs_ptr) + 0xAD430,` 改成 `            *(int32 *)(cursor_idx * 4 + corner_offs_ptr) + PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 240, 169),`。
   - 第 152 行 `            icon_count = 3;` 改成 `            icon_count = MENU_PORTRAIT_ROW_VISIBLE_CELLS;`。
   - 第 165 行 `                (icon_iter * 0x1A + 0x75) * 0x140 + 0xA000E,` 改成 `                (icon_iter * MENU_LIST_ROW_HEIGHT + 0x75) * 0x140 + PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 14, 0),`。
   - 第 275 行（fd2_render_shop_item_grid）`        && (draw_count = 6,` 改成 `        && (draw_count = MENU_GRID_VISIBLE_CELLS,`。
   - 第 277 行 `        draw_count = 5;` 改成 `        draw_count = MENU_GRID_VISIBLE_CELLS - 1;`。
   - 第 283 行 `        col_x = ((int32)iter % 2) * 0x94 + 10;` 改成 `        col_x = ((int32)iter % (int)MENU_GRID_COLUMNS) * 0x94 + 10;`。
   - 第 284 行 `        row_off = ((int32)iter / 2) * 0x1a;` 改成 `        row_off = ((int32)iter / (int)MENU_GRID_COLUMNS) * (int)MENU_LIST_ROW_HEIGHT;`。
   - 第 304 行 `            (uint32)data_fd2_all_game_text_ptr, item_id + 0xb5,` 改成 `            (uint32)data_fd2_all_game_text_ptr, item_id + GAME_TEXT_ITEM_NAME_BASE,`。
   - 第 408 行（fd2_render_party_roster_grid）`    if (((int32)data_fd2_shared_menu_party_member_count > 6)` 改成 `    if (((int32)data_fd2_shared_menu_party_member_count > (int)MENU_GRID_VISIBLE_CELLS)`。
   - 第 409 行 `        && (draw_count = 6,` 改成 `        && (draw_count = MENU_GRID_VISIBLE_CELLS,`。
   - 第 412 行 `        draw_count = 5;` 改成 `        draw_count = MENU_GRID_VISIBLE_CELLS - 1;`。
   - 第 418 行 `        col_off = ((int32)iter % 2) * 0x84;` 改成 `        col_off = ((int32)iter % (int)MENU_GRID_COLUMNS) * 0x84;`。
   - 第 419 行 `        row_off = ((int32)iter / 2) * 0x1a;` 改成 `        row_off = ((int32)iter / (int)MENU_GRID_COLUMNS) * (int)MENU_LIST_ROW_HEIGHT;`。
   - 第 518 行（fd2_render_party_roster_with_item_stat_preview）`        draw_count = 3;` 改成 `        draw_count = MENU_PORTRAIT_ROW_VISIBLE_CELLS;`。
   - 第 533 行 `        row_y = iter * 0x1a + 0x75;` 改成 `        row_y = iter * MENU_LIST_ROW_HEIGHT + 0x75;`。
   - 第 664 行（fd2_render_save_slot_grid）`    for (slot_iter = 0; (int32)slot_iter < 4; slot_iter++) {` 改成 `    for (slot_iter = 0; (int32)slot_iter < (int)SAVE_SLOT_COUNT; slot_iter++) {`。
   - 第 681 行 `        if (chapter_id == 0xff) {` 改成 `        if (chapter_id == SAVE_SLOT_EMPTY) {`。
   - 第 686 行 `                (uint32)data_fd2_all_game_text_ptr, chapter_id + 0x202,` 改成 `                (uint32)data_fd2_all_game_text_ptr, chapter_id + GAME_TEXT_CHAPTER_TITLE_BASE,`。
   - 第 689 行 `            tail_page = chapter_id + 0x226;` 改成 `            tail_page = chapter_id + GAME_TEXT_CHAPTER_SUBTITLE_BASE;`。
   - 第 680 行 `slot_base[0xa00]` 不改（退回 rest_save_save）。
   - 第 764 行（fd2_render_promote_members_grid）`        draw_count = 3;` 改成 `        draw_count = MENU_PORTRAIT_ROW_VISIBLE_CELLS;`。
   - 第 773 行 `        row_off = iter * 0x1a;` 改成 `        row_off = iter * MENU_LIST_ROW_HEIGHT;`。
   - 第 878 行（fd2_render_promote_candidates_grid）`        draw_count = 3;` 改成 `        draw_count = MENU_PORTRAIT_ROW_VISIBLE_CELLS;`。
   - 第 885 行 `        row_off = iter * 0x1a;` 改成 `        row_off = iter * MENU_LIST_ROW_HEIGHT;`。
   - 第 1003 行（fd2_render_recruitment_select_screen）`    cursor_off = ((int)cursor_idx % (int)RECRUIT_GRID_COLUMNS) * 0x1c + 0x17` 改成 `    cursor_off = ((int)cursor_idx % (int)RECRUIT_GRID_COLUMNS) * (int)RECRUIT_GRID_COLUMN_WIDTH + 0x17`。
   - 第 1009 行 `        char_off = (iter % 10) * 0x1c + 0x17` 改成 `        char_off = (iter % (int)RECRUIT_GRID_COLUMNS) * (int)RECRUIT_GRID_COLUMN_WIDTH + 0x17`。
   - 第 1010 行 `                 + ((iter / 10) * 0x1e + 100) * 0x140;` 改成 `                 + ((iter / (int)RECRUIT_GRID_COLUMNS) * (int)RECRUIT_GRID_ROW_HEIGHT + 100) * 0x140;`。
   - 第 1013 行 `                                + (iter * 0xc + palette_idx) * 4 + 0xc * 4);` 改成 `                                + (iter * 0xc + palette_idx) * 4 + (int)PORTRAIT_CACHE_SLOT_FRAME_COUNT * 4);`。
   - 第 1076 行（fd2_render_battle_scene_with_portrait_grid_layout）`        tile_atlas_base, (uint8)digits[0] + 0x40, (uint32)dst, SCREEN_PITCH, 0x96, 0x4b);` 改成 `        tile_atlas_base, (uint8)digits[0] + BATTLE_PREVIEW_DIGIT_TILE_BASE, (uint32)dst, SCREEN_PITCH, 0x96, 0x4b);`。
   - 第 1078 行 `        tile_atlas_base, (uint8)digits[1] + 0x40, (uint32)dst, SCREEN_PITCH, 0xa2, 0x4b);` 改成 `        tile_atlas_base, (uint8)digits[1] + BATTLE_PREVIEW_DIGIT_TILE_BASE, (uint32)dst, SCREEN_PITCH, 0xa2, 0x4b);`。
   - 第 1080 行 `    for (i = 0; i < 6; i++) {` 改成 `    for (i = 0; i < (int)BATTLE_PREVIEW_PLAYER_TILE_COUNT; i++) {`。
   - 第 1093 行 `        data_fd2_cursor_highlight_sprite_sheet_ptr, 0, (uint32)dst, SCREEN_PITCH,` 改成 `        data_fd2_cursor_highlight_sprite_sheet_ptr, CURSOR_SPRITE_BRACKETS, (uint32)dst, SCREEN_PITCH,`。
   - 函式標頭註解都不改。

6. tests/：本設計只新增名稱、不改任何既有名稱；以 `grep -rn` 確認 tests/ 沒有引用 src/gfx/rndmenu.c 中被換掉的字面運算式，不必改。

### 手動

無

## Ghidra 標籤

| 位址 | 標籤 | 處置 | src/ 寫法 | 依據 |
| --- | --- | --- | --- | --- |

## 決定

| 位置 | 值 | 筆數 | src/ 寫法 | 依據 | 說明 |
| --- | --- | --- | --- | --- | --- |
| expr:INT_SREM | 0x1c | 2 | RECRUIT_GRID_COLUMN_WIDTH | 00031f59, 00031f5b, 00031fb1, 00031fb3 | 招募格子的欄距 28 像素；寫成 (int)RECRUIT_GRID_COLUMN_WIDTH |
| local:fd2_render_battle_scene_with_portrait_grid_layout:UNNAMED | 0x40 | 2 | BATTLE_PREVIEW_DIGIT_TILE_BASE | 00034071-0003407b, 00034080, 0003409f | 戰鬥預覽圖集中數字 d 的圖塊是 0x40 + d |
| expr:INT_ADD | 0xc | 1 | PORTRAIT_CACHE_SLOT_FRAME_COUNT | 00031fbb, 00031fbe, 00031fc0, 00031fc9 | 跳過肖像快取 slot 0 的一個 slot 的項數；寫成 (int)PORTRAIT_CACHE_SLOT_FRAME_COUNT |
| local:fd2_render_battle_scene_with_portrait_grid_layout:var_14 | 0x6 | 1 | BATTLE_PREVIEW_PLAYER_TILE_COUNT | 000340d7, 000340dc, 000340df | 上排畫的我方圖塊數；有號 JL 寫成 (int)BATTLE_PREVIEW_PLAYER_TILE_COUNT |
| local:fd2_render_chapter_intro_dialog_panels:icon_iter | 0x3 | 1 | MENU_PORTRAIT_ROW_VISIBLE_CELLS | 0002dbde, 0002dbe1, 0002dbe3, 0002dc4c | 肖像列一頁 3 格的迴圈上限 |
| local:fd2_render_chapter_intro_dialog_panels:icon_iter | 0x1a | 1 | MENU_LIST_ROW_HEIGHT | 0002dc2c, 0002dc2f | 選單清單列距 26 像素 |
| local:fd2_render_chapter_intro_dialog_panels:icon_iter | 0xa000e | 1 | PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 14, 0) | 0002dc32-0002dc3c, 0002dc43 | 畫面第 14 欄的列起點，列位移另外算 |
| local:fd2_render_party_roster_grid:iter | 0x1 | 1 | MENU_GRID_COLUMNS | 0002eb61-0002eb6a | 有號除以欄數 2 的移位實作；src/ 寫成 int32 的格索引 / MENU_GRID_COLUMNS |
| local:fd2_render_party_roster_grid:iter | 0x2 | 1 | MENU_GRID_COLUMNS | 0002eb49, 0002eb55, 0002eb57 | 格索引 % 欄數 2 選欄；src/ 寫成 int32 的格索引 % MENU_GRID_COLUMNS |
| local:fd2_render_party_roster_grid:iter | 0x5 | 1 | MENU_GRID_VISIBLE_CELLS - 1 | 0002eacb-0002ead9, 0002eadb | 最後一頁的最後一列只有 1 格時畫 5 格 |
| local:fd2_render_party_roster_grid:iter | 0x6 | 1 | MENU_GRID_VISIBLE_CELLS | 0002eabe, 0002eac1, 0002eac3, 0002eb25 | 名單格子一頁 6 格的迴圈上限 |
| local:fd2_render_party_roster_grid:iter | 0x1a | 1 | MENU_LIST_ROW_HEIGHT | 0002eb6c, 0002eb6f | 選單清單列距 26 像素 |
| local:fd2_render_party_roster_with_item_stat_preview:iter | 0x3 | 1 | MENU_PORTRAIT_ROW_VISIBLE_CELLS | 0002ec0f, 0002ec12, 0002ec14, 0002ec21 | 模式 2 肖像清單一頁 3 列的迴圈上限 |
| local:fd2_render_party_roster_with_item_stat_preview:iter | 0x1a | 1 | MENU_LIST_ROW_HEIGHT | 0002ec7c, 0002ec7f | 選單清單列距 26 像素 |
| local:fd2_render_promote_candidates_grid:iter | 0x3 | 1 | MENU_PORTRAIT_ROW_VISIBLE_CELLS | 00031048, 0003104b, 0003104d, 00031140 | 模式 2 肖像清單一頁 3 列的迴圈上限 |
| local:fd2_render_promote_candidates_grid:iter | 0x1a | 1 | MENU_LIST_ROW_HEIGHT | 0003116a, 0003116d | 選單清單列距 26 像素 |
| local:fd2_render_promote_members_grid:iter | 0x3 | 1 | MENU_PORTRAIT_ROW_VISIBLE_CELLS | 00030a75, 00030a78, 00030a7a, 00030b7d | 模式 2 肖像清單一頁 3 列的迴圈上限 |
| local:fd2_render_promote_members_grid:iter | 0x1a | 1 | MENU_LIST_ROW_HEIGHT | 00030bb7, 00030bba | 選單清單列距 26 像素 |
| local:fd2_render_recruitment_select_screen:iVar2 | 0xa | 1 | RECRUIT_GRID_COLUMNS | 00031f8c, 00031f98, 00031fb1 | 招募格子每列 10 格；有號 IDIV 寫成 (int)RECRUIT_GRID_COLUMNS |
| local:fd2_render_recruitment_select_screen:iVar2 | 0x1e | 1 | RECRUIT_GRID_ROW_HEIGHT | 00031f9a, 00031f9d | 招募格子列高 30 像素；寫成 (int)RECRUIT_GRID_ROW_HEIGHT |
| local:fd2_render_save_slot_grid:slot_iter | 0x4 | 1 | SAVE_SLOT_COUNT | 00030445, 000304c8, 000304c9, 000304cc | 存檔 slot 數；有號 JGE 寫成 (int)SAVE_SLOT_COUNT |
| local:fd2_render_shop_item_grid:iter | 0x2 | 1 | MENU_GRID_COLUMNS | 0002df27, 0002df33, 0002df35, 0002df45, 0002df47 | 道具格欄數 2，餘數選欄、商選列；寫成 (int)MENU_GRID_COLUMNS |
| local:fd2_render_shop_item_grid:iter | 0x6 | 1 | MENU_GRID_VISIBLE_CELLS | 0002dc6e, 0002dc71, 0002dc73, 0002df02 | 道具格一頁 6 格的迴圈上限 |
| m:b:expr:INT_ADD+0xa00 | 0xff | 1 | SAVE_SLOT_EMPTY | 00030495, 0003049c, 000304a1 | 空 slot 的章節 byte |
| m:b:expr:INT_ADD+0xa00 | 0x202 | 1 | GAME_TEXT_CHAPTER_TITLE_BASE | 00030495, 00030515, 0003051a, 00030521 | 章節標題頁 = 章節 ID + 0x202 |
| m:b:expr:INT_ADD+0xa00 | 0x226 | 1 | GAME_TEXT_CHAPTER_SUBTITLE_BASE | 0003053e, 00030545, 0003054a, 000304ba, 000304c0 | 章節副標頁 = 章節 ID + 0x226 |
| m:b:expr:INT_ADD+? | 0xb5 | 1 | GAME_TEXT_ITEM_NAME_BASE | 0002dd17, 0002dd1b, 0002dd20, 0002dd27 | 道具名稱頁 = 道具編號 + 0xB5 |
| m:b:m:g:data_fd2_ui_menu_cursor_idx+? | 0xad430 | 1 | PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 240, 169) | 0002da6a-0002da7e | 章節對話角落游標精靈的基準位址，同 rest_input_input 0x2D8A3 |
| m:g:data_fd2_shared_menu_party_member_count | 0x6 | 1 | MENU_GRID_VISIBLE_CELLS | 0002eab5, 0002eabe, 0002eac1 | 名單格子一頁 6 格；與 int32 的有號比較，直接寫常數 |

## 個別決定

| key | src/ 寫法 | 說明 |
| --- | --- | --- |
| M:00030495:R | - | → rest_save_save slot 紀錄 +0xA00 的章節 byte；slot 紀錄的內部版面由寫入端 fd2_save_current_state_to_slot 的單位一次設計 |
| M:0003053e:R | - | → rest_save_save slot 紀錄 +0xA00 的章節 byte（同 0x30495 的同一欄位重讀）；slot 紀錄的內部版面由寫入端的單位設計 |
| I:0002dc89:1 | MENU_GRID_VISIBLE_CELLS - 1 | 不在本單位候選中；道具格最後一頁畫 5 格，與 0x2EADB 同義（0x2DC7B-0x2DC89） |
| I:0002df47:2 | MENU_LIST_ROW_HEIGHT | 不在本單位候選中；道具格列距 26 像素（0x2DF47-0x2DF4A），寫成 (int)MENU_LIST_ROW_HEIGHT |
| I:0003412a:0 | CURSOR_SPRITE_BRACKETS | 不在本單位候選中；游標精靈表 [0x53A4D] 第 0 張四角括號（0x3412A-0x34132），param_fd2_blit_24x24_at_window_relative_pos 的交出事項 |

## 紀錄對應

| key | src/ 寫法 | 說明 |
| --- | --- | --- |
| I:0002da76:1 | PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 240, 169) | 章節對話角落游標精靈的基準位址，同 rest_input_input 0x2D8A3 |
| I:0002dbe3:1 | MENU_PORTRAIT_ROW_VISIBLE_CELLS | 肖像列一頁 3 格的迴圈上限 |
| I:0002dc2c:2 | MENU_LIST_ROW_HEIGHT | 選單清單列距 26 像素 |
| I:0002dc3c:1 | PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 14, 0) | 畫面第 14 欄的列起點，列位移另外算 |
| I:0002dc73:1 | MENU_GRID_VISIBLE_CELLS | 道具格一頁 6 格的迴圈上限 |
| I:0002dc89:1 | MENU_GRID_VISIBLE_CELLS - 1 | 不在本單位候選中；道具格最後一頁畫 5 格，與 0x2EADB 同義（0x2DC7B-0x2DC89） |
| I:0002dd1b:1 | GAME_TEXT_ITEM_NAME_BASE | 道具名稱頁 = 道具編號 + 0xB5 |
| I:0002df27:1 | MENU_GRID_COLUMNS | 道具格欄數 2，餘數選欄、商選列；寫成 (int)MENU_GRID_COLUMNS |
| I:0002df47:2 | MENU_LIST_ROW_HEIGHT | 不在本單位候選中；道具格列距 26 像素（0x2DF47-0x2DF4A），寫成 (int)MENU_LIST_ROW_HEIGHT |
| I:0002eabe:1 | MENU_GRID_VISIBLE_CELLS | 名單格子一頁 6 格；與 int32 的有號比較，直接寫常數 |
| I:0002eac3:1 | MENU_GRID_VISIBLE_CELLS | 名單格子一頁 6 格的迴圈上限 |
| I:0002eadb:1 | MENU_GRID_VISIBLE_CELLS - 1 | 最後一頁的最後一列只有 1 格時畫 5 格 |
| I:0002eb49:1 | MENU_GRID_COLUMNS | 格索引 % 欄數 2 選欄；src/ 寫成 int32 的格索引 % MENU_GRID_COLUMNS |
| I:0002eb6a:1 | MENU_GRID_COLUMNS | 有號除以欄數 2 的移位實作；src/ 寫成 int32 的格索引 / MENU_GRID_COLUMNS |
| I:0002eb6c:2 | MENU_LIST_ROW_HEIGHT | 選單清單列距 26 像素 |
| I:0002ec14:1 | MENU_PORTRAIT_ROW_VISIBLE_CELLS | 模式 2 肖像清單一頁 3 列的迴圈上限 |
| I:0002ec7c:2 | MENU_LIST_ROW_HEIGHT | 選單清單列距 26 像素 |
| M:00030495:R | - | → rest_save_save slot 紀錄 +0xA00 的章節 byte；slot 紀錄的內部版面由寫入端 fd2_save_current_state_to_slot 的單位一次設計 |
| I:0003049c:1 | SAVE_SLOT_EMPTY | 空 slot 的章節 byte |
| I:000304c9:1 | SAVE_SLOT_COUNT | 存檔 slot 數；有號 JGE 寫成 (int)SAVE_SLOT_COUNT |
| I:00030515:1 | GAME_TEXT_CHAPTER_TITLE_BASE | 章節標題頁 = 章節 ID + 0x202 |
| M:0003053e:R | - | → rest_save_save slot 紀錄 +0xA00 的章節 byte（同 0x30495 的同一欄位重讀）；slot 紀錄的內部版面由寫入端的單位設計 |
| I:00030545:1 | GAME_TEXT_CHAPTER_SUBTITLE_BASE | 章節副標頁 = 章節 ID + 0x226 |
| I:00030a7a:1 | MENU_PORTRAIT_ROW_VISIBLE_CELLS | 模式 2 肖像清單一頁 3 列的迴圈上限 |
| I:00030bb7:2 | MENU_LIST_ROW_HEIGHT | 選單清單列距 26 像素 |
| I:0003104d:1 | MENU_PORTRAIT_ROW_VISIBLE_CELLS | 模式 2 肖像清單一頁 3 列的迴圈上限 |
| I:0003116a:2 | MENU_LIST_ROW_HEIGHT | 選單清單列距 26 像素 |
| I:00031f5b:2 | RECRUIT_GRID_COLUMN_WIDTH | 招募格子的欄距 28 像素；寫成 (int)RECRUIT_GRID_COLUMN_WIDTH |
| I:00031f8c:1 | RECRUIT_GRID_COLUMNS | 招募格子每列 10 格；有號 IDIV 寫成 (int)RECRUIT_GRID_COLUMNS |
| I:00031f9a:2 | RECRUIT_GRID_ROW_HEIGHT | 招募格子列高 30 像素；寫成 (int)RECRUIT_GRID_ROW_HEIGHT |
| I:00031fb3:2 | RECRUIT_GRID_COLUMN_WIDTH | 招募格子的欄距 28 像素；寫成 (int)RECRUIT_GRID_COLUMN_WIDTH |
| I:00031fc0:1 | PORTRAIT_CACHE_SLOT_FRAME_COUNT | 跳過肖像快取 slot 0 的一個 slot 的項數；寫成 (int)PORTRAIT_CACHE_SLOT_FRAME_COUNT |
| I:00034080:1 | BATTLE_PREVIEW_DIGIT_TILE_BASE | 戰鬥預覽圖集中數字 d 的圖塊是 0x40 + d |
| I:0003409f:1 | BATTLE_PREVIEW_DIGIT_TILE_BASE | 戰鬥預覽圖集中數字 d 的圖塊是 0x40 + d |
| I:000340dc:1 | BATTLE_PREVIEW_PLAYER_TILE_COUNT | 上排畫的我方圖塊數；有號 JL 寫成 (int)BATTLE_PREVIEW_PLAYER_TILE_COUNT |
| I:0003412a:0 | CURSOR_SPRITE_BRACKETS | 不在本單位候選中；游標精靈表 [0x53A4D] 第 0 張四角括號（0x3412A-0x34132），param_fd2_blit_24x24_at_window_relative_pos 的交出事項 |
