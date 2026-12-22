# rest_anim_aniwalk
判斷者：agent-design
審核者：agent-review
審核結果：通過

## 設計

本單位是 src/anim/aniwalk.c 中其他單位沒有列為候選的 27 筆必要紀錄，全部是 `named_const`。七個函式的完整反組譯逐行讀過（`fd2_tick_tile_event_animations` 0x12263、`fd2_walk_step_down` 0x12EAA、`fd2_walk_step_left` 0x1300D、`fd2_walk_step_up` 0x13185、`fd2_walk_step_right` 0x13315、`fd2_walk_path_animation_loop` 0x13488，以及八個面板滑動函式 0x1839B、0x1974C、0x1AF1E、0x1AF99、0x1B019、0x1B0AD、0x1B14B），讀完後分成六類：

1. **行走一步的畫格迴圈上限 7：`WALK_STEP_FRAME_COUNT + 1`。** 四個 `fd2_walk_step_*` 的畫格計數從 1 起（0x12F21、0x1307C、0x1320B、0x1338B `MOV [..],0x1`），有號比較 7（0x12F62 `JGE`、0x1312C `JL`、0x13274 `JGE`、0x133CC `JGE`），迴圈體執行 6 次，每次把畫格號寫進 runtime_char +4（0x12F7C 等）。6 就是 object2_00053a81 已定義、已審核的 `WALK_STEP_FRAME_COUNT`（anim.h `enum walk_step`，0x13049、0x131CC 寫入的捲動計數初值）。src/ 保留 `frame < 7` 的比較形式，寫成 `frame < (int)(WALK_STEP_FRAME_COUNT + 1)`，常數仍摺成 7，比較的方向與號性不變。
2. **行走時視窗捲動的門檻：沿用 `BATTLE_CURSOR_SCROLL_MARGIN`。** 四個 `fd2_walk_step_*` 先以「角色座標 − 視窗原點」（就是角色在視窗中的格位置）與門檻有號比較，再決定是只移動 `data_fd2_battle_cursor_screen_*` 還是捲動視窗：下 `CMP EAX,0x5`／`JLE` 只移動游標（0x12EEE-0x12EF7），左 `CMP EAX,0x2`／`JGE` 只移動游標（0x13053-0x1305C），上 `CMP EAX,0x2`／`JGE`（0x131DE-0x131EB），右 `CMP EAX,0xa`／`JLE`（0x13358-0x13361）。這與 `fd2_cursor_move_*` 的規則完全相同（左、上 `< 2`：0x11C6C、0x11B5B；下 `CMP 5`／`JLE`：0x11BB3；右 `CMP 0xA`／`JLE`：0x11C12），而且行走時游標跟著角色移動（0x12F1B、0x13076、0x13205、0x13385 改的就是游標的畫面座標），所以門檻是同一個常數：左、上寫 `BATTLE_CURSOR_SCROLL_MARGIN`（ui_menu.h，object2_00053a81 定義）。下、右以捲動視窗的條件寫成 `> (int)(BATTLE_VIEW_ROWS - BATTLE_CURSOR_SCROLL_MARGIN - 1)`（5）與 `> (int)(BATTLE_VIEW_COLS - BATTLE_CURSOR_SCROLL_MARGIN - 1)`（0xA），與 cursor.c 的 `fd2_cursor_move_down`／`fd2_cursor_move_right` 寫法相同；條件不成立時以原版的有號 `JLE` 跳過捲動（0x12EF4-0x12EF7、0x1335E-0x13361）。
3. **路徑方向碼：`enum facing`。** `fd2_walk_path_animation_loop` 讀路徑 byte（0x134AF `MOVZX`），0 呼叫 `fd2_walk_step_down`（0x134B3 `TEST`）、1 呼叫 `fd2_walk_step_left`（0x134C2）、2 呼叫 `fd2_walk_step_up`（0x134CF），其餘呼叫 `fd2_walk_step_right`（0x134DC）。四個 callee 寫入 runtime_char +3（面向）的值正好就是這四個碼（0x12EDF 寫 0、0x13040 寫 1、0x131BA 寫 2、0x13349 寫 3），路徑由路徑搜尋寫出，object3_00060000 已把路徑搜尋的方向碼定成 `enum facing`（0x4E437）。所以 1 寫 `FACING_LEFT`、2 寫 `FACING_UP`；0 的比較是 `TEST EAX,EAX`，沒有紀錄，src/ 一併寫成 `FACING_DOWN` 讓四個分支一致（值相同，與 0 比較的 codegen 不變）。
4. **圖塊屬性的寶物種類欄：battle.h 新增 `enum tile_attribute_pickup`。** `fd2_tick_tile_event_animations` 由 `fd2_read_tile_attribute_at_pos` 的輸出區塊 +4 讀出 `tile_attribute.flags`（0x1229E；輸出 +4～+7 就是記錄 +0～+3，已審核的 object2_00053a5d 的結論），`AND AL,0x60`、`CMP AL,0x20`、`JNZ`（0x122A2-0x122A6），只有這種圖塊才查已取得旗標並更新動畫（0x122A8-0x122D0）。位元 5～6 的意義由 `fd2_handle_tile_event_interaction` 讀出：`TEST [..],0x60` 為 0 時不是寶物格、直接返回（0x190E6-0x190EB）；位元 0x20 有設時用寶箱的文字（0x19125-0x19143 的 0x1A5 `GAME_TEXT_CHEST_OPEN_PROMPT`，0x191E8-0x19206、0x19436-0x19453、0x1947D-0x1949A 同樣分流），沒設（只有 0x40）時用挖寶的文字（0x1914A-0x19161 的 0x1AC `GAME_TEXT_TREASURE_DIG_PROMPT`）。所以 0x60 是「這一格有 `chapter_battle_setup.pickups[]` 寶物」的種類欄遮罩，0x20 是寶箱、0x40 是埋藏的寶物；只有寶箱有打開後的圖形，所以動畫函式只看 0x20。依 src_conventions.md「多 bit 子欄位用遮罩常數」，新增：
   - `TILE_ATTR_PICKUP_MASK = 0x60`、`TILE_ATTR_PICKUP_CHEST = 0x20`、`TILE_ATTR_PICKUP_BURIED = 0x40`。值不移位使用（asm 只有遮罩與原位比較，沒有移位），所以不另訂位移常數。0x60（兩個位元都設）是否出現沒有 asm 證據，不定義。
   - 不併進既有的 `enum tile_attribute_flag`：那個 enum 的註解定義為「讓圖塊動畫的位元」，而且改它的成員清單會與同批其他單位（持有 0x60 檢查的 rest_battle_btl_aitg、rest_battle_btl_turn、rest_ui_menu_menufld）的修改互相重疊；另開一個 enum 插在固定錨點前，用「還沒有就插入、已有就核對逐字相同」套用。
5. **面板的列數。**
   - `fd2_slide_panel_down_step` 的 0x56（0x1975D `MOV ESI,0x56`，0x19779 `LEA EAX,[EDI+ESI]` 與 0xC8 比、0x197C9 列迴圈上限）是對話框列帶的高度：每列寬 0x136（0x1978E）、來源第 0x70 列第 5 欄（0x197A2），正是 param_malloc 在 dialog.h 定義的 `DIALOG_BAND_HEIGHT` 那一塊（param_memmove 交給本單位的寫法）。寫 `DIALOG_BAND_HEIGHT`。
   - `fd2_slide_panel_up_partial_step` 的 0x66（0x183AC，0x183B1 與 0xC8 比、0x18401 列迴圈上限）是角色狀態畫面下方面板的高度：`fd2_render_status_screen_slide_frame` 在畫格 0 傳列 0x5E（0x18499-0x184A2），來源第 0x5E 列第 5 欄（0x183DA）、每列 `WIDE_PANEL_WIDTH`（0x183C6）。gfx.h 的 `enum status_panel_geometry` 註解只描述上方兩個面板，所以另開 `enum status_panel_lower_geometry { STATUS_PANEL_LOWER_HEIGHT = 0x66 }`（名稱採 param_memmove 的建議），不改既有 enum。
   - 隊伍狀態總覽的四個面板（anim.h `enum party_overview_panel_geometry` 已有三個寬度）的列數：主面板 0x75（0x1AF8F、0x1B00F `CMP ESI,0x75`／`JL`，第 0x25 列起）、上方面板 0x11（0x1B02F `MOV EBP,0x11`，0x1B0A4 列迴圈上限）、下方寬條 0x10（0x1B0C3 `MOV EBP,0x10`，0x1B142 上限）、下方窄條 0xF（0x1B161 `MOV EBP,0xF`，0x1B1DE 上限）。每個值都是該面板固定的列數（面板被畫面邊緣截掉時才另算：0x1B060、0x1B102、0x1B19E），與寬度同屬面板的幾何，加進同一個 enum：`PARTY_OVERVIEW_MAIN_PANEL_HEIGHT`、`PARTY_OVERVIEW_TOP_PANEL_HEIGHT`、`PARTY_OVERVIEW_BOTTOM_WIDE_STRIP_HEIGHT`、`PARTY_OVERVIEW_BOTTOM_STRIP_HEIGHT`。src/ 中下方兩條的列數各出現兩次（`row_count = 0x10;` 與 `dst_y + 0x10 > (int)SCREEN_HEIGHT`；0xF 同理），後者由編譯器與停住的列併成 0x1B0F4 的 0xAB、0x1B190 的 0xBB，兩處都換成常數。
6. **面板停住的座標與每格位移：保留字面。** 6 筆 `LEA` 位移（D:0001afca:1、D:0001b118:1 的欄 0x4B，D:0001b0ee:1 的列 0x9B，D:0001b18a:1 的列 0xAC，D:0001b1b4:1 的欄 0x81，D:0001b07d:1 的欄 0x6D）是面板停住的畫面座標；I:0001af4c:2 的 ×0x32 與 I:0001b051:2 的 ×6 是每格位移的比例。已審核的 params_anim_aniwalk 對同一批函式中同值的立即數（0x1AFB7、0x1AF35、0x1B0D6、0x1B174、0x1B06E 與 0x1AFC7 的 0x32）都保留字面，理由是畫面座標與公式比例不需要名稱、各自只在一個函式中；本單位一致處理，保留字面。

## 型別、長度、邊界與依據

- 不新增 struct、陣列或全域。新增兩個 enum、擴充一個 enum，都是運算式中的立即數，沒有儲存。
- `enum tile_attribute_pickup`（battle.h）：最大值 0x60，Ghidra 端 1 byte 放得下；只用在 `&` 與 `==`，號性不影響指令（0x122A2-0x122A6 是 byte 的 `AND`／`CMP`／`JNZ`）。
- `enum status_panel_lower_geometry`（gfx.h）：0x66，1 byte。用在 0x183B1-0x183B9 的有號比較（`JL`），src/ 那一行原本就整個轉型 `(int)(y_offset + 0x66) >= (int)SCREEN_HEIGHT`，換成常數後仍是 int 比較。`DIALOG_BAND_HEIGHT` 同理（0x19779-0x19781 `JL`）。
- `enum party_overview_panel_geometry`（anim.h）：Ghidra 現在是 1 byte（`get_enum_values` 查得 Size: 1 bytes），新增的 0x75、0x11、0x10、0xF 都放得下，不必改大小。列迴圈的比較都是有號 `JL`（0x1AF92、0x1B012、0x1B0A6、0x1B144、0x1B1E0），src/ 中與 `int` 比較的常數寫成 `(int)常數`，這個 `(int)` 不影響指令（src_conventions.md「enum 常數在三種用法要寫成 `(int)常數`」）；指定給 `int row_count` 的地方不需要轉型。0x1B0FA、0x1B196 的有號 `JLE` 對應 `dst_y + (int)… > (int)SCREEN_HEIGHT`。
- 行走：`WALK_STEP_FRAME_COUNT + 1` 摺成 7；有號 `JGE`／`JL`（0x12F66、0x13131、0x13278、0x133D0），`frame` 是 `int`，常數加 `(int)` 轉型。視窗門檻的比較都是有號（0x12EF7 `JLE`、0x1305C `JGE`、0x131EB `JGE`、0x13361 `JLE`），左邊已經是 `(int)(…)`，右邊的常數加 `(int)` 轉型。
- 方向碼：`step_dir` 是 `uint32`，等值比較（0x134C5、0x134D2 `JNZ`），號性不影響。

## 後續事項

followups.tsv 沒有第 1 階段留給本票的線索。其他紀錄交給本單位的事項：

1. `rebuild_info/records/data/param_memmove.md`「交出的事項」給 params_anim_aniwalk、rest_anim_aniwalk 那一則：`fd2_slide_panel_down_step` 的列數 0x56（0x1975D）寫 `DIALOG_BAND_HEIGHT`：成立，採用（0x1978E、0x197A2 確認是同一塊列帶）；`fd2_slide_panel_up_partial_step` 的列數 0x66（0x183AC）是角色狀態畫面下方面板的高度：成立，名稱採用 `STATUS_PANEL_LOWER_HEIGHT`，但放在新的 `enum status_panel_lower_geometry`，不加進 `enum status_panel_geometry`（那個 enum 的註解只描述上方面板，見設計第 5 項；0x18499-0x184A2、0x183DA）。其餘各項（0xF5、起始欄 5、來源位移）已由 params_anim_aniwalk 處理。
2. `rebuild_info/records/data/params_anim_aniwalk.md`「交出的事項」給 rest_anim_aniwalk 那一則：位置常數 D:0001afca:1、D:0001b118:1、D:0001b0ee:1、D:0001b18a:1、D:0001b1b4:1、D:0001b07d:1 與每格位移 I:0001af4c:2 依建議一致處理，保留字面（設計第 6 項；0x1AFCA、0x1B118、0x1B0EE、0x1B18A、0x1B1B4、0x1B07D、0x1AF4C）。面板高度 0x10、0xF 也是 0x1B0F4、0x1B190 合併常數的加數：成立（0x1B0EE-0x1B0FA、0x1B18A-0x1B196），本單位把 src/ 的兩處都換成常數，合併常數的紀錄對應屬於 params_anim_aniwalk，見「交出的事項」。
3. `rebuild_info/records/data/base_screen_dimensions.md`「交出的事項」中 rest_anim_aniwalk 那一則：D:0001b102:1、D:0001b19e:1 已由 base_screen_dimensions 認領為 `SCREEN_HEIGHT`，不在本單位現在的候選中，本單位不處理（0x1B102、0x1B19E）。
4. `rebuild_info/records/data/object2_00053a5d.md`「交出的事項」給持有 `fd2_tick_tile_event_animations` 紀錄的單位那一則（`tile_attribute.flags` 的 0x60／0x20）：成立，本單位新增 `enum tile_attribute_pickup` 處理 0x122A2、0x122A4（設計第 4 項）；該則提到的 0x08、0x10、0x80 不在本單位的函式中，不處理。

## 重大翻案

- 0x60／0x20 不是「事件格的種類」而是寶物格的種類：0x20 是寶箱、0x40 是埋藏的寶物（兩者對話框文字不同），只有寶箱打開後要換圖，所以 `fd2_tick_tile_event_animations` 只處理 0x20（0x122A2-0x122A6、0x19125-0x19161）。被推翻的說法在 `src/include/battle.h` `tile_attribute.flags` 欄位的註解（HEAD 第 53～54 行「bits 0x60 give the event tile class」），套用第 17 步改成指向 `enum tile_attribute_pickup` 的寶物種類；0x190E6 `TEST byte ptr [ESP+0x10],0x60` 與 0x122A2 `AND AL,0x60`／0x122A4 `CMP AL,0x20` 是同一個欄位的讀法。
- `src/anim/aniwalk.c` `fd2_slide_panel_step_top_small` 的函式標頭原本說上方面板「up to 0x24 rows high」，實際只有 0x11（17）列：0x1B02F `MOV EBP,0x11` 是列迴圈上限（0x1B0A4），0x24 是面板停住時的下緣列（0x13 + 0x11）。

## 交出的事項

- 給第 36 張（逐函式改寫），`src/anim/aniwalk.c` `fd2_slide_panel_step_top_small` 的函式標頭：「up to 0x24 rows high」改成 0x11 列（停住時佔第 0x13～0x23 列），依據 0x1B02F、0x1B034、0x1B0A4。`fd2_tick_tile_event_animations` 的函式標頭「for each event tile ((attr & 0x60) == 0x20)」改成寶箱格（`TILE_ATTR_PICKUP_CHEST`）的說法，依據 0x122A2-0x122A6、0x19125-0x19161。本單位不動函式標頭，因為標頭要與 Ghidra plate 一起改。
- 給 rest_battle_btl_aitg、rest_battle_btl_turn、rest_ui_menu_menufld（與編排者，共用定義）：`src/battle/btl_aitg.c` `fd2_find_tile_with_attribute_match` 第 74 行的 `(attr_flags & 0x60) == 0x20`、`src/battle/btl_turn.c` `fd2_check_tile_event_post_action` 第 256 行的 `(tile_buf[4] & 0x60) == 0`、`src/ui_menu/menufld.c` `fd2_handle_tile_event_interaction` 第 52 行的 `& 0x60` 與第 63 行的 `& 0x20`（0x190E6、0x19125、0x191E8、0x19436、0x1947D）是同一個 `tile_attribute.flags` 寶物種類欄，建議寫本單位 battle.h 新增的 `TILE_ATTR_PICKUP_MASK`、`TILE_ATTR_PICKUP_CHEST`，並在各自紀錄中逐字照抄「## 套用」第 1 步的整段定義與錨點（還沒有就插入、已有就核對逐字相同）。這幾個單位若在本紀錄審核前已寫了不同的名稱或分工，由編排者定案。
- 給編排者（params_anim_aniwalk 的紀錄對應）：本單位把 `fd2_slide_panel_step_bottom_main` 第 551 行的 `0x10`、`fd2_slide_panel_step_bottom_small` 第 599 行的 `0xF` 換成 `PARTY_OVERVIEW_BOTTOM_WIDE_STRIP_HEIGHT`、`PARTY_OVERVIEW_BOTTOM_STRIP_HEIGHT`；已 commit 的 params_anim_aniwalk 把合併常數 I:0001b0f4:1、I:0001b190:1（0x1B0F4、0x1B190）的 src/ 寫法記為 `0x9B + 0x10`、`0xAC + 0xF`，套用後可改成 `0x9B + PARTY_OVERVIEW_BOTTOM_WIDE_STRIP_HEIGHT`、`0xAC + PARTY_OVERVIEW_BOTTOM_STRIP_HEIGHT`（值不變，是否重看由編排者決定）。

## 套用

**前置單位**：無。用到的既有名稱 `WALK_STEP_FRAME_COUNT`、`BATTLE_CURSOR_SCROLL_MARGIN`、`BATTLE_VIEW_ROWS`、`BATTLE_VIEW_COLS`、`FACING_*`、`DIALOG_BAND_HEIGHT`、`PARTY_OVERVIEW_*_WIDTH` 都已在 HEAD 的 header 中。第 1 步的 `enum tile_attribute_pickup` 可能由同批的其他單位（rest_battle_btl_aitg、rest_battle_btl_turn、rest_ui_menu_menufld）以逐字相同的整段先插入：檔中還沒有這一段就照步驟插入；已有就確認逐字相同後跳過；已有但文字不同就停下回報 blocked，不自行改寫。

src/ 修改只換常數寫法與新增 enum，FD2.EXE 預期逐 byte 不變，以 `apply.py gate` 判定（應為 identical）；任何一項使 FD2.EXE 改變時，還原那一項並回報，不自行改寫。行號是 HEAD 的行號，以引號中的原文定位。

1. （可能與其他單位共用的定義）`src/include/battle.h`：檔中還沒有 `enum tile_attribute_pickup` 時，在 `/* Battle tile map: FDFIELD.DAT resource chapter * 3, pointed to by` 這一行之前插入下面這一段（段後空一行）；已有就確認逐字相同後跳過，不同就停下回報 blocked：

```c
/* Pickup class of a tile: bits 5-6 of tile_attribute.flags. A tile with
 * either bit set holds a chapter_battle_setup.pickups[] entry, indexed by
 * its tile event number; the class picks the prompt of
 * fd2_handle_tile_event_interaction, and only chests are redrawn open once
 * taken (fd2_tick_tile_event_animations). */
enum tile_attribute_pickup {
    TILE_ATTR_PICKUP_MASK   = 0x60,
    TILE_ATTR_PICKUP_CHEST  = 0x20,  /* chest: GAME_TEXT_CHEST_OPEN_PROMPT */
    TILE_ATTR_PICKUP_BURIED = 0x40   /* buried treasure: GAME_TEXT_TREASURE_DIG_PROMPT */
};

```

2. `src/include/gfx.h`：檔中還沒有 `enum status_panel_lower_geometry` 時，在 `/* Rolling money digits (fd2_blit_money_digit_sprite). The digit images form` 這一行之前插入下面這一段（段後空一行）；已有就確認逐字相同後跳過，不同就停下回報 blocked：

```c
/* Lower panel of the character status screen: STATUS_PANEL_LOWER_HEIGHT
 * rows of WIDE_PANEL_WIDTH bytes from column WIDE_PANEL_MARGIN, at row 0x5E
 * when in place (fd2_slide_panel_up_partial_step). */
enum status_panel_lower_geometry {
    STATUS_PANEL_LOWER_HEIGHT = 0x66  /* 102 rows */
};

```

3. `src/include/anim.h`：把 HEAD 中 `enum party_overview_panel_geometry` 的整段（從 `/* Panels of the party status overview screen, slid in and out by the` 那一行到該 enum 結尾的 `};`，共 8 行）：

```c
/* Panels of the party status overview screen, slid in and out by the
 * fd2_slide_panel_step_* functions. The wide panel width is shared by the
 * main panel and the bottom wide strip, both at column 0x4B. */
enum party_overview_panel_geometry {
    PARTY_OVERVIEW_WIDE_PANEL_WIDTH   = 0xAA,  /* 170 bytes per row: columns 0x4B..0xF4 */
    PARTY_OVERVIEW_TOP_PANEL_WIDTH    = 0x66,  /* 102 bytes per row: columns 0x6D..0xD2 */
    PARTY_OVERVIEW_BOTTOM_STRIP_WIDTH = 0x3F   /* 63 bytes per row: columns 0x81..0xBF */
};
```

   換成下面這一段（檔中這一段與上面的原文不同時停下回報 blocked）：

```c
/* Panels of the party status overview screen, slid in and out by the
 * fd2_slide_panel_step_* functions: width in bytes per row and height in
 * rows. The wide panel width is shared by the main panel and the bottom
 * wide strip, both at column 0x4B. */
enum party_overview_panel_geometry {
    PARTY_OVERVIEW_WIDE_PANEL_WIDTH         = 0xAA,  /* 170 bytes per row: columns 0x4B..0xF4 */
    PARTY_OVERVIEW_TOP_PANEL_WIDTH          = 0x66,  /* 102 bytes per row: columns 0x6D..0xD2 */
    PARTY_OVERVIEW_BOTTOM_STRIP_WIDTH       = 0x3F,  /* 63 bytes per row: columns 0x81..0xBF */
    PARTY_OVERVIEW_MAIN_PANEL_HEIGHT        = 0x75,  /* 117 rows from row 0x25 */
    PARTY_OVERVIEW_TOP_PANEL_HEIGHT         = 0x11,  /* 17 rows, from row 0x13 when in place */
    PARTY_OVERVIEW_BOTTOM_WIDE_STRIP_HEIGHT = 0x10,  /* 16 rows, from row 0x9B when in place */
    PARTY_OVERVIEW_BOTTOM_STRIP_HEIGHT      = 0x0F   /* 15 rows, from row 0xAC when in place */
};
```

4. `src/anim/aniwalk.c` `fd2_tick_tile_event_animations`：第 39 行 `            if ((tile_attr_flags & 0x60) == 0x20 &&` → `            if ((tile_attr_flags & TILE_ATTR_PICKUP_MASK) == TILE_ATTR_PICKUP_CHEST &&`。
5. `src/anim/aniwalk.c` `fd2_walk_step_down`：第 77 行 `    if ((int)(saved_pos_y - data_fd2_battle_view_window_origin_y) <= 5 ||` → `    if ((int)(saved_pos_y - data_fd2_battle_view_window_origin_y) <= (int)(BATTLE_VIEW_ROWS - BATTLE_CURSOR_SCROLL_MARGIN - 1) ||`；第 87 行 `    for (frame = 1; frame < 7; frame++) {` → `    for (frame = 1; frame < (int)(WALK_STEP_FRAME_COUNT + 1); frame++) {`。
6. `src/anim/aniwalk.c` `fd2_walk_step_left`：第 147 行 `    if ((int)(saved_pos_x - data_fd2_battle_view_window_origin_x) < 2 &&` → `    if ((int)(saved_pos_x - data_fd2_battle_view_window_origin_x) < (int)BATTLE_CURSOR_SCROLL_MARGIN &&`；第 155 行 `    for (frame = 1; frame < 7; frame++) {` → `    for (frame = 1; frame < (int)(WALK_STEP_FRAME_COUNT + 1); frame++) {`。
7. `src/anim/aniwalk.c` `fd2_walk_step_up`：第 220 行 `    if ((int)(saved_pos_y - data_fd2_battle_view_window_origin_y) < 2 &&` → `    if ((int)(saved_pos_y - data_fd2_battle_view_window_origin_y) < (int)BATTLE_CURSOR_SCROLL_MARGIN &&`；第 228 行 `    for (frame = 1; frame < 7; frame++) {` → `    for (frame = 1; frame < (int)(WALK_STEP_FRAME_COUNT + 1); frame++) {`。
8. `src/anim/aniwalk.c` `fd2_walk_step_right`：第 298 行 `    if ((int)(saved_pos_x - data_fd2_battle_view_window_origin_x) <= 0xA` → `    if ((int)(saved_pos_x - data_fd2_battle_view_window_origin_x) <= (int)(BATTLE_VIEW_COLS - BATTLE_CURSOR_SCROLL_MARGIN - 1)`；第 308 行 `    for (frame = 1; frame < 7; frame++) {` → `    for (frame = 1; frame < (int)(WALK_STEP_FRAME_COUNT + 1); frame++) {`。
9. `src/anim/aniwalk.c` `fd2_walk_path_animation_loop`：第 357 行 `        if (step_dir == 0) {` → `        if (step_dir == FACING_DOWN) {`；第 359 行 `        } else if (step_dir == 1) {` → `        } else if (step_dir == FACING_LEFT) {`；第 361 行 `        } else if (step_dir == 2) {` → `        } else if (step_dir == FACING_UP) {`。
10. `src/anim/aniwalk.c` `fd2_slide_panel_step_left_main` 第 412 行與 `fd2_slide_panel_step_right_main` 第 462 行：`    for (row = 0; row < 0x75; row++) {` → `    for (row = 0; row < (int)PARTY_OVERVIEW_MAIN_PANEL_HEIGHT; row++) {`（兩處）。
11. `src/anim/aniwalk.c` `fd2_slide_panel_step_top_small`：第 491 行 `    row_count = 0x11;` → `    row_count = PARTY_OVERVIEW_TOP_PANEL_HEIGHT;`。
12. `src/anim/aniwalk.c` `fd2_slide_panel_step_bottom_main`：第 542 行 `    row_count = 0x10;` → `    row_count = PARTY_OVERVIEW_BOTTOM_WIDE_STRIP_HEIGHT;`；第 551 行 `        if (dst_y + 0x10 > (int)SCREEN_HEIGHT) {` → `        if (dst_y + (int)PARTY_OVERVIEW_BOTTOM_WIDE_STRIP_HEIGHT > (int)SCREEN_HEIGHT) {`。
13. `src/anim/aniwalk.c` `fd2_slide_panel_step_bottom_small`：第 590 行 `    row_count = 0xF;` → `    row_count = PARTY_OVERVIEW_BOTTOM_STRIP_HEIGHT;`；第 599 行 `        if (dst_y + 0xF > (int)SCREEN_HEIGHT) {` → `        if (dst_y + (int)PARTY_OVERVIEW_BOTTOM_STRIP_HEIGHT > (int)SCREEN_HEIGHT) {`。
14. `src/anim/aniwalk.c` `fd2_slide_panel_up_partial_step`：第 628 行 `    row_count = 0x66;` → `    row_count = STATUS_PANEL_LOWER_HEIGHT;`；第 629 行 `    if ((int)(y_offset + 0x66) >= (int)SCREEN_HEIGHT) {` → `    if ((int)(y_offset + STATUS_PANEL_LOWER_HEIGHT) >= (int)SCREEN_HEIGHT) {`。
15. `src/anim/aniwalk.c` `fd2_slide_panel_down_step`：第 669 行 `    row_count = 0x56;` → `    row_count = DIALOG_BAND_HEIGHT;`；第 670 行 `    if ((int)(y_offset + 0x56) >= (int)SCREEN_HEIGHT) {` → `    if ((int)(y_offset + DIALOG_BAND_HEIGHT) >= (int)SCREEN_HEIGHT) {`。
16. 不改的地方（第 17 步的 struct 欄位註解除外）：函式標頭與註解中的字面值（見「交出的事項」給第 36 張）；面板停住的座標 0x4B、0x9B、0xAC、0x81、0x6D、0x13 與每格位移 0x32、6、9、4（設計第 6 項，以及 params_anim_aniwalk 保留字面的各項）。tests/ 沒有用到這些字面值，不需要改。aniwalk.c 只 include `fd2.h`，由它帶入 battle.h、gfx.h、anim.h、dialog.h、ui_menu.h、common.h，不需改 include。
17. `src/include/battle.h` `tile_attribute` 的 `flags` 欄位註解：只換 0x60 那一句的後半（同一段註解的 0x10、0x80 兩句可能由其他單位改寫，不動它們）。以 HEAD 的文字為準，第 54 行 `     * give the event tile class. */` → `     * give the pickup class (enum tile_attribute_pickup). */`（第 53 行結尾的 `bits 0x60` 不動）。檔中找不到 `     * give the event tile class. */` 這一行時：已是換後的文字就跳過，其他文字就停下回報 blocked。Ghidra 的 `tile_attribute` 沒有這句欄位註解（`ghidra_snapshot/` 中沒有「event tile class」），只改 header。

### 手動

- 無。新增的兩個 enum 與擴充的成員由 `ghidra_apply.py` 依 header 建立（category `/fd2/battle`、`/fd2/gfx`、`/fd2/anim`）；`party_overview_panel_geometry` 在 Ghidra 是 1 byte，新增成員放得下；本單位沒有以 `/* enum X */` 註明任何欄位、參數或全域。

## Ghidra 標籤

| 位址 | 標籤 | 處置 | src/ 寫法 | 依據 |
| --- | --- | --- | --- | --- |

## 決定

| 位置 | 值 | 筆數 | src/ 寫法 | 依據 | 說明 |
| --- | --- | --- | --- | --- | --- |
| expr:INT_SUB | 0x2 | 2 | BATTLE_CURSOR_SCROLL_MARGIN | 00013053-0001305c, 000131de-000131eb, 00011c6c, 00011b5b | 行走時視窗左、上緣的捲動門檻，與游標移動相同 |
| expr:INT_SUB | 0x5 | 1 | BATTLE_VIEW_ROWS - BATTLE_CURSOR_SCROLL_MARGIN - 1 | 00012eee-00012ef7, 00011bb3 | 行走時視窗下緣的捲動門檻（`<=` 形式），與游標移動相同 |
| expr:INT_SUB | 0xa | 1 | BATTLE_VIEW_COLS - BATTLE_CURSOR_SCROLL_MARGIN - 1 | 00013358-00013361, 00011c12 | 行走時視窗右緣的捲動門檻（`<=` 形式），與游標移動相同 |
| local:fd2_slide_panel_down_step:row | 0x56 | 1 | DIALOG_BAND_HEIGHT | 0001975d, 00019779, 0001978e, 000197a2, 000197c9 | 對話框列帶的列數 |
| local:fd2_slide_panel_step_bottom_main:y_offset_or_row | 0x10 | 1 | PARTY_OVERVIEW_BOTTOM_WIDE_STRIP_HEIGHT | 0001b0c3, 0001b142, 0001b144 | 隊伍狀態總覽下方寬條的列數 |
| local:fd2_slide_panel_step_bottom_small:y_offset_or_row | 0xf | 1 | PARTY_OVERVIEW_BOTTOM_STRIP_HEIGHT | 0001b161, 0001b1de, 0001b1e0 | 隊伍狀態總覽下方窄條的列數 |
| local:fd2_slide_panel_step_left_main:iVar2 | 0x75 | 1 | PARTY_OVERVIEW_MAIN_PANEL_HEIGHT | 0001af8f, 0001af92 | 隊伍狀態總覽主面板的列數 |
| local:fd2_slide_panel_step_right_main:x_offset_or_row | 0x75 | 1 | PARTY_OVERVIEW_MAIN_PANEL_HEIGHT | 0001b00f, 0001b012 | 隊伍狀態總覽主面板的列數 |
| local:fd2_slide_panel_step_top_small:y_offset_or_row | 0x11 | 1 | PARTY_OVERVIEW_TOP_PANEL_HEIGHT | 0001b02f, 0001b0a4, 0001b0a6 | 隊伍狀態總覽上方面板的列數 |
| local:fd2_slide_panel_up_partial_step:row | 0x66 | 1 | STATUS_PANEL_LOWER_HEIGHT | 000183ac, 000183b1, 00018401, 000183da, 0001849e | 角色狀態畫面下方面板的列數 |
| local:fd2_tick_tile_event_animations:tile_attr_flags | 0x20 | 1 | TILE_ATTR_PICKUP_CHEST | 000122a4, 000122a6, 00019125 | tile_attribute.flags 寶物種類欄的寶箱值 |
| local:fd2_tick_tile_event_animations:tile_attr_flags | 0x60 | 1 | TILE_ATTR_PICKUP_MASK | 0001229e, 000122a2, 000190e6 | tile_attribute.flags 寶物種類欄的遮罩 |
| local:fd2_walk_step_down:frame_iter | 0x7 | 1 | WALK_STEP_FRAME_COUNT + 1 | 00012f21, 00012f62, 00012f66 | 畫格 1～6 的迴圈上限 |
| local:fd2_walk_step_left:frame_iter | 0x7 | 1 | WALK_STEP_FRAME_COUNT + 1 | 0001307c, 0001312c, 00013131 | 畫格 1～6 的迴圈上限 |
| local:fd2_walk_step_right:frame_iter | 0x7 | 1 | WALK_STEP_FRAME_COUNT + 1 | 0001338b, 000133cc, 000133d0 | 畫格 1～6 的迴圈上限 |
| local:fd2_walk_step_up:frame_iter | 0x7 | 1 | WALK_STEP_FRAME_COUNT + 1 | 0001320b, 00013274, 00013278 | 畫格 1～6 的迴圈上限 |
| m:b:local:fd2_walk_path_animation_loop:step_iter+? | 0x1 | 1 | FACING_LEFT | 000134c2, 000134c8, 00013040 | 路徑方向碼：向左走一步 |
| m:b:local:fd2_walk_path_animation_loop:step_iter+? | 0x2 | 1 | FACING_UP | 000134cf, 000134d5, 000131ba | 路徑方向碼：向上走一步 |

## 個別決定

| key | src/ 寫法 | 說明 |
| --- | --- | --- |
| D:0001afca:1 | 0x4B | 主面板停住的欄（畫面座標），保留字面，與 params_anim_aniwalk 一致 |
| D:0001b07d:1 | 0x6D | 上方面板的左緣欄（畫面座標），保留字面 |
| D:0001b0ee:1 | 0x9B | 下方寬條停住的列（畫面座標），保留字面 |
| D:0001b118:1 | 0x4B | 下方寬條的左緣欄（畫面座標），保留字面 |
| D:0001b18a:1 | 0xAC | 下方窄條停住的列（畫面座標），保留字面 |
| D:0001b1b4:1 | 0x81 | 下方窄條的左緣欄（畫面座標），保留字面 |
| I:0001af4c:2 | 0x32 | 主面板每畫格位移 0x32 欄，公式中的比例，保留字面 |
| I:0001b051:2 | 6 | 上方面板每畫格位移 6 列，公式中的比例，保留字面 |

## 紀錄對應

| key | src/ 寫法 | 說明 |
| --- | --- | --- |
| I:000122a2:1 | TILE_ATTR_PICKUP_MASK | tile_attribute.flags 寶物種類欄的遮罩 |
| I:000122a4:1 | TILE_ATTR_PICKUP_CHEST | tile_attribute.flags 寶物種類欄的寶箱值 |
| I:00012ef4:1 | BATTLE_VIEW_ROWS - BATTLE_CURSOR_SCROLL_MARGIN - 1 | 行走時視窗下緣的捲動門檻（`<=` 形式），與游標移動相同 |
| I:00012f62:1 | WALK_STEP_FRAME_COUNT + 1 | 畫格 1～6 的迴圈上限 |
| I:00013059:1 | BATTLE_CURSOR_SCROLL_MARGIN | 行走時視窗左、上緣的捲動門檻，與游標移動相同 |
| I:0001312c:1 | WALK_STEP_FRAME_COUNT + 1 | 畫格 1～6 的迴圈上限 |
| I:000131e8:1 | BATTLE_CURSOR_SCROLL_MARGIN | 行走時視窗左、上緣的捲動門檻，與游標移動相同 |
| I:00013274:1 | WALK_STEP_FRAME_COUNT + 1 | 畫格 1～6 的迴圈上限 |
| I:0001335e:1 | BATTLE_VIEW_COLS - BATTLE_CURSOR_SCROLL_MARGIN - 1 | 行走時視窗右緣的捲動門檻（`<=` 形式），與游標移動相同 |
| I:000133cc:1 | WALK_STEP_FRAME_COUNT + 1 | 畫格 1～6 的迴圈上限 |
| I:000134c2:1 | FACING_LEFT | 路徑方向碼：向左走一步 |
| I:000134cf:1 | FACING_UP | 路徑方向碼：向上走一步 |
| I:000183ac:1 | STATUS_PANEL_LOWER_HEIGHT | 角色狀態畫面下方面板的列數 |
| I:0001975d:1 | DIALOG_BAND_HEIGHT | 對話框列帶的列數 |
| I:0001af4c:2 | 0x32 | 主面板每畫格位移 0x32 欄，公式中的比例，保留字面 |
| I:0001af8f:1 | PARTY_OVERVIEW_MAIN_PANEL_HEIGHT | 隊伍狀態總覽主面板的列數 |
| D:0001afca:1 | 0x4B | 主面板停住的欄（畫面座標），保留字面，與 params_anim_aniwalk 一致 |
| I:0001b00f:1 | PARTY_OVERVIEW_MAIN_PANEL_HEIGHT | 隊伍狀態總覽主面板的列數 |
| I:0001b02f:1 | PARTY_OVERVIEW_TOP_PANEL_HEIGHT | 隊伍狀態總覽上方面板的列數 |
| I:0001b051:2 | 6 | 上方面板每畫格位移 6 列，公式中的比例，保留字面 |
| D:0001b07d:1 | 0x6D | 上方面板的左緣欄（畫面座標），保留字面 |
| I:0001b0c3:1 | PARTY_OVERVIEW_BOTTOM_WIDE_STRIP_HEIGHT | 隊伍狀態總覽下方寬條的列數 |
| D:0001b0ee:1 | 0x9B | 下方寬條停住的列（畫面座標），保留字面 |
| D:0001b118:1 | 0x4B | 下方寬條的左緣欄（畫面座標），保留字面 |
| I:0001b161:1 | PARTY_OVERVIEW_BOTTOM_STRIP_HEIGHT | 隊伍狀態總覽下方窄條的列數 |
| D:0001b18a:1 | 0xAC | 下方窄條停住的列（畫面座標），保留字面 |
| D:0001b1b4:1 | 0x81 | 下方窄條的左緣欄（畫面座標），保留字面 |
