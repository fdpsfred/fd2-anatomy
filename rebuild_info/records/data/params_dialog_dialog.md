# params_dialog_dialog
判斷者：agent-design
審核者：agent-review
審核結果：通過

## 設計

本單位的 47 筆必要候選是傳給 src/dialog/dialog.c 四個函式的立即數，依參數分成四類，各自處理。

1. **對話框與肖像外框的幾何（`fd2_assemble_dialog_frame_layered` 第 4–6 個參數、`fd2_play_dialog_open_animation` 第 3 個參數）：具名。** callee（0x168B6）的第 4 個參數 `row_offset` 是外框上緣的列號：0x168F5 讀它、0x168F9 `IMUL EAX,ESI` 乘列距、0x168FC 加到基底；第 5、6 個參數 `n_cols`、`n_rows` 是以 16 像素為一格的外框寬與高：0x168CB／0x168D6 各減 2 當上下、左右邊中段的重複次數，0x16925、0x169A0、0x16AE5 `SHL EAX,0x4` 把格數換成 byte 位移，0x16B2E、0x16B35 是內部逐格迴圈的上限。程式中用到兩種外框：
   - **對話框**：寬 0x13 格、高 5 格（0x16832／0x16834 開框動畫的最後一個階段；0x195E1／0x195E3 `fd2_dialog_open_speaker_portrait` 直接在合成緩衝區 [0x53C63] 畫完整外框），上緣在第 2 列（畫面上方，肖像位置 0x728）或第 0x70 列（畫面下方，肖像位置 0x9017）。列號的來源：`fd2_play_dialog_open_animation` 第 3 個參數為 0 時 0x166A1-0x166C3 依 [0x53C67] 是 0x728 或 0x9017 設成 2 或 0x70；非 0 時由呼叫者 `fd2_display_dialog_scene` 傳入——opcode −0x11／−0x12 處理處 0x16174／0x1625E 寫入肖像位置 0x728／0x9017 後，0x16190／0x1627A 在找到說話者時把區域變數 [ESP+0x14] 設成 2／0x70（找不到設 0），0x161CA／0x162AF `PUSH dword ptr [ESP+0x14]` 推成第 3 個參數（0x161D7／0x162BC `CALL 0x165ac`）；opcode −0x13／−0x14 處理處 0x163BB／0x16437 同樣設 2／0x70，0x163DC／0x16458 再直接 `PUSH 0x2`／`PUSH 0x70` 後 JMP 到 0x161CE／0x162B3 的共用呼叫。`fd2_dialog_open_speaker_portrait` 的 0x195E5 `PUSH 0x70` 是同一個下方對話框的列號（其後 0x196B5-0x196BC 的滑入動畫最後一格停在 0 × 0xD + 0x70）。這些值寫成新的 `enum dialog_frame_geometry`：`DIALOG_FRAME_COLS = 0x13`、`DIALOG_FRAME_ROWS = 5`、`DIALOG_FRAME_TOP_ROW = 2`、`DIALOG_FRAME_BOTTOM_ROW = 0x70`。
   - **肖像外框**：5 × 5 格的正方形，上緣在第 7 列。`fd2_play_final_chapter_30_ending` 0x2C7B6-0x2C7C7 在暫存緩衝區畫它、`fd2_render_status_screen_static_layout` 0x17F3A-0x17F4B 在角色狀態畫面畫它（推入的參數完全相同：5、5、7、5、0x140），之後都在外框內貼肖像（0x17F53-0x17F64 以 [0x53C67] 為位移）。寫成新的 `enum portrait_frame_geometry`：`PORTRAIT_FRAME_CELLS = 5`（寬與高同值，正方形外框一個名稱同時用在兩個參數）、`PORTRAIT_FRAME_TOP_ROW = 7`。狀態畫面的三筆（I:00017f3a:0、I:00017f3c:0、I:00017f3e:0）第 1 階段歸為 plain_value、不是任何單位的候選，但與結局的三筆是同一個外框，本單位在「個別決定」認領，讓兩處寫法一致。
   - 兩個 enum 分開：Ghidra 的 enum 中同值的兩個名稱只會顯示一個，`DIALOG_FRAME_ROWS` 與 `PORTRAIT_FRAME_CELLS` 都是 5。
   - 開框動畫前四個階段的中間尺寸（4 × 2、8 × 3、0xC × 4、0x10 × 5，0x1671A-0x167EE）是 plain_value、不是候選，保留字面；外框左上角的 x 5（第 3 個參數）不是本單位的種子，本設計不處理。
2. **`fd2_show_portrait_dialog_with_input` 第 1 個參數：DATO.DAT 肖像編號，寫成 `enum char_id` 的成員。** callee 0x2C3AB 把第 1 個參數原樣推給 `fd2_dialog_open_speaker_portrait`（0x2C3AF），後者 0x19576 存進 EBX，0x1966A-0x19676 以它當 `fd2_load_dat_resource` 的索引讀 DATO.DAT（檔名 0x51A70）。`fd2_display_dialog_scene` 讀 DATO.DAT 時用的索引是說話者的 `runtime_char.form_id`（0x161AD、0x16292 `MOVZX EBP,byte ptr [EDI+0x7]` 後推入），所以 DATO.DAT 的索引就是 consts_char_id 定義的角色編號空間，肖像編號寫成 `enum char_id` 的常數。`fd2_play_game_ending_cinematic` 傳的值：0x4 `CHAR_ARES`、0x15 `CHAR_JONAH`、0x18 `CHAR_SYLPHA`、0x1A `CHAR_SAINT_KOLAS`、0x69 `UNIT_THUNDER_DRAGON`，以及四個轉職形態 0x20、0x24、0x25、0x2D。轉職形態依 consts_char_id 的命名規則 `CHAR_<角色識別字>_<職業識別字>`：形態 = 基本形態 + 0x20，職業取 0x615FE 起每個形態 2 byte 的表的第 1 byte（read_memory 0x615FE：形態 0x20 → 9、0x24 → 0xB、0x25 → 0xB、0x2D → 0xC）：
   - 0x20 = 索爾（0）+ 0x20，職業 9 劍聖 → `CHAR_SOL_SWORD_MASTER`
   - 0x24 = 亞雷斯（4）+ 0x20，職業 0xB 聖騎士 → `CHAR_ARES_HOLY_KNIGHT`
   - 0x25 = 洛娜（5）+ 0x20，職業 0xB 聖騎士 → `CHAR_LORNA_HOLY_KNIGHT`
   - 0x2D = 貝克威（0xD）+ 0x20，職業 0xC 狙擊手 → `CHAR_BECKWITH_SNIPER`

   這四個加進 src/include/common.h 的 `enum char_id`（「promoted forms 0x20-0x43: only the ones the code names by literal」那一段）。
3. **`fd2_show_portrait_dialog_with_input` 第 2 個參數：章節文字的頁編號，保留字面。** callee 0x2C3D3 把它推成 `fd2_display_dialog_scene` 的第 2 個參數，0x2C3D7 推入的文字基底是 [0x53A79]（`data_fd2_current_chapter_text_ptr`）。依已審核通過的 param_fd2_display_dialog_scene_1：各章 entry 的頁是那一章劇情的第 n 段對話，沒有能代表它的短名稱，保留字面。
4. **`fd2_scroll_text_screen_up_by_lines` 的參數 0：具名。** callee 0x24D2E `CMP dword ptr [ESP+0xc],0x0`、0x24D33 `JZ`：非 0 時 0x24D35-0x24D39 只把低 byte 存進 `data_fd2_graphics_text_scroll_pending_line_count`（0x51A10）就返回，0 時 0x24D41 起以該全域的值把背景緩衝區循環移動。所以 0 不是行數，是「以已設定的行數執行一次捲動」的指令。`fd2_composite_battle_tile_map` 0x120AF（每個 BIOS tick 改變時）與 `fd2_load_chapter_background_layers` 0x1083B 以 0 呼叫，`fd2_chapter_24_end` 0x24C82、0x24CF3 以變數（行數）呼叫。寫成新的 `enum text_scroll_command`：`TEXT_SCROLL_RUN_PENDING = 0`，用在兩處呼叫與 callee 的比較（0x1083B 與 0x24D2E 不是任何單位的必要候選，與 0x120AF 同義，本單位在「個別決定」認領）。

## 型別、長度、邊界與依據

- 所有新常數都是 enum 常數（int），沒有任何儲存註明這些 enum，不影響版面。Watcom 對 enum 常數與原本的字面值產生相同的立即數：0x16832 `PUSH 0x5`、0x16834 `PUSH 0x13`、0x195E5 `PUSH 0x70`、0x2C7BA `PUSH 0x7`、0x166AD `MOV dword ptr [ESP+0x18],0x2`、0x2BE55 `PUSH 0x25` 等都不變。
- `fd2_assemble_dialog_frame_layered` 的 `row_offset`、`n_cols`、`n_rows` 在 src/ 是 `int`（callee 0x16AA3、0x16AF8、0x16B2E、0x16B35 以有號 JL／JGE 比較），`fd2_play_dialog_open_animation` 的 `dst_origin` 與 `fd2_display_dialog_scene` 的區域變數 `box_row` 是 `uint32`；int 的 enum 常數賦值給兩種型別都不改變指令。`fd2_display_dialog_scene` 0x16190 寫成 `fd2_find_char_by_id_or_template(portrait) != CHAR_IDX_NONE` 時 `box_row = DIALOG_FRAME_TOP_ROW`、否則 `box_row = 0`（0x1618B `CMP EAX,-0x1`／0x1618E `JZ`，0x16190 存 2、0x1619A 存 0）。
- 肖像編號以 `PUSH imm8`（0x2BE4F 等）推成 dword，callee 只原樣轉推，`enum char_id` 的常數值都在 0x00–0x87，不涉及號性。`fd2_show_portrait_dialog_with_input` 的參數維持 `uint32`，依 consts_char_id 的規則不加 `/* enum char_id */`（Ghidra 的 `char_id` 是 1 byte，與 4 byte 參數對不上）。
- `TEXT_SCROLL_RUN_PENDING` 用於 `lines != TEXT_SCROLL_RUN_PENDING`：`lines` 是 uint32，比較值 0，0x24D2E 的 CMP 與 0x24D33 的 JZ 不受號性影響。
- 邊界：callee 不檢查外框尺寸、列號與肖像編號的範圍；不定義上下界常數。
- 本單位沒有 src/ 全域、沒有 Ghidra 資料項目，「## 全域型別」一節省略。

## 後續事項

followups.tsv 沒有任何一則。已 commit 的設計紀錄的「## 交出的事項」與紀錄對應中點名本單位的只有一項：

1. base_work_area_geometry（I:0002bf33:0，0x2BF33）：退回本單位，說明「DATO.DAT 肖像編號 0x18」。核對 0x2BF31-0x2BF35：`PUSH 0x13`、`PUSH 0x18`、`CALL 0x2c39b`，0x18 是第 1 個參數（肖像編號），在本單位寫成 `CHAR_SYLPHA`（見「決定」表肖像編號 0x18 一列）。

## 重大翻案

- src/anim/aniend.c 的 `fd2_play_game_ending_cinematic` 把存肖像編號的區域變數叫 `dialog_id`、存對話頁號的叫 `portrait_id`，兩個名稱正好相反：呼叫 `fd2_show_portrait_dialog_with_input(dialog_id, portrait_id)` 的第 1 個參數是肖像編號、第 2 個是頁號（0x2BE4D `PUSH 0x11` 頁、0x2BE4F `PUSH 0x4` 肖像、0x2C3AB-0x2C3AF、0x2C3D3-0x2C3DD）。本設計在套用時把兩個變數換成正確的名稱。
- src/dialog/dialog.c 的 `fd2_display_dialog_scene` 中設成 0、2、0x70 的區域變數不是肖像翻轉旗標，而是對話框外框的上緣列號（src/ 叫 `box_row`）：0x161CA／0x162AF 推成 `fd2_play_dialog_open_animation` 的第 3 個參數，callee 0x166EE-0x166FC 以它乘 0x140 當外框起點（0 表示不做移動動畫、由肖像位置決定列號，0x166A1-0x166C3）。

## 交出的事項

- 給第 36 張（逐函式改寫）：`fd2_display_dialog_scene` 的區域變數 `portrait_flip`（src/dialog/dialog.c 第 70 行宣告，第 84、180、217、250、283 行賦值，以及傳給 `fd2_play_dialog_open_animation`、`fd2_close_dialog_panels_then_slide_out_to_cursor` 的引數）改成外框列號的名稱（例如 `frame_row`），依據 0x16190、0x1627A、0x161CA-0x161D7、0x162AF-0x162BC、0x166EE-0x166FC。`fd2_close_dialog_panels_then_slide_out_to_cursor` 第 2 個參數 `slot_offset` 收到的是同一個值，名稱一併核對。
- 給 rest_rsrc_rsrc：`fd2_dialog_open_speaker_portrait` 0x196B8 `ADD EAX,0x70`（I:000196b8:1，滑入動畫 `fd2_slide_panel_down_step` 的列號 = 格 × 0xD + 0x70，最後一格停在下方對話框的列 0x70）可以寫成 `DIALOG_FRAME_BOTTOM_ROW`（本單位在 dialog.h 新增，使用前需本單位已套用）。
- 給 rest_dialog_dialog：`fd2_close_intro_dialog_with_slide_out` 0x2D33C 的 0x70（I:0002d33c:1，滑動面板停駐列）同上，可以寫成 `DIALOG_FRAME_BOTTOM_ROW`。

## 套用

本設計只新增 enum 與成員、把字面值換成常數、改兩個區域變數名；FD2.EXE 應逐 byte 不變。前置單位：無。行號以本紀錄寫成時的 src/ 為準，已移動時以函式名加原文定位。

1. `src/include/dialog.h`：檔中還沒有 `enum dialog_frame_geometry` 時，把下面這一段插在 `/* Line advance of fd2_display_dialog_scene (its line_height argument): the` 這一行之前（段後空一行）；已有就確認逐字相同後跳過，不同就停下回報 blocked。

```c
/* Dialog box drawn by fd2_assemble_dialog_frame_layered: its size in
 * 16-pixel cells (n_cols, n_rows) and the screen row of its top edge
 * (row_offset; the dst_origin of fd2_play_dialog_open_animation). */
enum dialog_frame_geometry {
    DIALOG_FRAME_COLS       = 0x13,  /* 19 cells wide */
    DIALOG_FRAME_ROWS       = 5,     /* 5 cells tall */
    DIALOG_FRAME_TOP_ROW    = 2,     /* box at the top of the screen, portrait at DIALOG_PORTRAIT_POS_TOP */
    DIALOG_FRAME_BOTTOM_ROW = 0x70   /* row 112: box at the bottom of the screen, portrait at DIALOG_PORTRAIT_POS_BOTTOM */
};

/* Square frame around a portrait (status screen, ending character cards),
 * drawn by fd2_assemble_dialog_frame_layered. */
enum portrait_frame_geometry {
    PORTRAIT_FRAME_CELLS   = 5,  /* 5 x 5 cells (n_cols and n_rows) */
    PORTRAIT_FRAME_TOP_ROW = 7   /* screen row of the top edge */
};

/* lines argument of fd2_scroll_text_screen_up_by_lines: a nonzero value only
 * sets the pending line count; this value scrolls the background by it. */
enum text_scroll_command {
    TEXT_SCROLL_RUN_PENDING = 0
};
```

2. `src/include/common.h` 的 `enum char_id`，在 `    /* promoted forms 0x20-0x43: only the ones the code names by literal */` 這一段加四個成員，依值排序（逐行插入，不整段替換；別的單位先加進來的成員保留）。每一行若檔中已有同值的成員，確認名稱與註解逐字相同後跳過，不同就停下回報 blocked：
   - 在 `    CHAR_TINO_SWORD_MASTER       = 0x22, /* 鐵諾 promoted to 劍聖 */` 之前加 `    CHAR_SOL_SWORD_MASTER        = 0x20, /* 索爾 promoted to 劍聖 */`（別的單位已在 `CHAR_WARD` 與 `CHAR_TINO_SWORD_MASTER` 之間加了 0x21 時，插在它之前）。
   - 在 `    CHAR_TINO_SWORD_MASTER       = 0x22, /* 鐵諾 promoted to 劍聖 */` 之後、`    CHAR_YUNI_SUMMONER           = 0x34, /* 悠妮 promoted to 召喚師 */` 之前依值加：
     - `    CHAR_ARES_HOLY_KNIGHT        = 0x24, /* 亞雷斯 promoted to 聖騎士 */`
     - `    CHAR_LORNA_HOLY_KNIGHT       = 0x25, /* 洛娜 promoted to 聖騎士 */`
     - `    CHAR_BECKWITH_SNIPER         = 0x2D, /* 貝克威 promoted to 狙擊手 */`
3. `src/dialog/dialog.c`：
   - `fd2_display_dialog_scene` 第 180 行 `portrait_flip = (found == -1) ? 0 : 2;` → `portrait_flip = (found == -1) ? 0 : DIALOG_FRAME_TOP_ROW;`（0x16190）。
   - 第 217 行 `portrait_flip = (found == -1) ? 0 : 0x70;` → `portrait_flip = (found == -1) ? 0 : DIALOG_FRAME_BOTTOM_ROW;`（0x1627A）。
   - 第 250 行 `portrait_flip   = 2;` → `portrait_flip   = DIALOG_FRAME_TOP_ROW;`（0x163BB、0x163DC）。
   - 第 283 行 `portrait_flip = 0x70;` → `portrait_flip = DIALOG_FRAME_BOTTOM_ROW;`（0x16437、0x16458）。
   - `fd2_play_dialog_open_animation` 第 392 行 `dst_origin = 2;` → `dst_origin = DIALOG_FRAME_TOP_ROW;`（0x166AD）；第 394 行 `dst_origin = 0x70;` → `dst_origin = DIALOG_FRAME_BOTTOM_ROW;`（0x166C3）。
   - 第 459 行 `fd2_assemble_dialog_frame_layered(SCREEN_BASE, SCREEN_PITCH, 5, dst_origin, 0x13, 5);` → `fd2_assemble_dialog_frame_layered(SCREEN_BASE, SCREEN_PITCH, 5, dst_origin, DIALOG_FRAME_COLS, DIALOG_FRAME_ROWS);`（0x16832、0x16834）。第 435～453 行的四個中間階段不改。
   - `fd2_scroll_text_screen_up_by_lines` 第 1144 行 `    if (lines != 0) {` → `    if (lines != TEXT_SCROLL_RUN_PENDING) {`（0x24D2E）。
4. `src/rsrc/rsrc.c` `fd2_dialog_open_speaker_portrait` 第 523 行 `        (uint32)data_fd2_ui_slide_composed_target_buf_ptr, SCREEN_PITCH, 5, 0x70, 0x13, 5);` → `        (uint32)data_fd2_ui_slide_composed_target_buf_ptr, SCREEN_PITCH, 5, DIALOG_FRAME_BOTTOM_ROW, DIALOG_FRAME_COLS, DIALOG_FRAME_ROWS);`（0x195E1、0x195E3、0x195E5）。同檔 `fd2_load_chapter_background_layers` 第 166 行 `        fd2_scroll_text_screen_up_by_lines(0);` → `        fd2_scroll_text_screen_up_by_lines(TEXT_SCROLL_RUN_PENDING);`（0x1083B）。函式標頭註解（第 486 行的 `0x70,` 等）不改。
5. `src/gfx/rndscene.c` `fd2_composite_battle_tile_map` 第 1504 行 `            fd2_scroll_text_screen_up_by_lines(0);` → `            fd2_scroll_text_screen_up_by_lines(TEXT_SCROLL_RUN_PENDING);`（0x120AF）。第 1408 行的註解不改。
6. `src/gfx/rndstat.c` `fd2_render_status_screen_static_layout` 第 146 行 `    fd2_assemble_dialog_frame_layered(overlay_buffer, SCREEN_PITCH, 5, 7, 5, 5);` → `    fd2_assemble_dialog_frame_layered(overlay_buffer, SCREEN_PITCH, 5, PORTRAIT_FRAME_TOP_ROW, PORTRAIT_FRAME_CELLS, PORTRAIT_FRAME_CELLS);`（0x17F3A、0x17F3C、0x17F3E）。
7. `src/anim/aniend.c`：
   - `fd2_play_final_chapter_30_ending` 第 876 行 `        fd2_assemble_dialog_frame_layered((uint32)scratch, SCREEN_PITCH, 5, 7, 5, 5);` → `        fd2_assemble_dialog_frame_layered((uint32)scratch, SCREEN_PITCH, 5, PORTRAIT_FRAME_TOP_ROW, PORTRAIT_FRAME_CELLS, PORTRAIT_FRAME_CELLS);`（0x2C7B6、0x2C7B8、0x2C7BA）。
   - `fd2_play_game_ending_cinematic` 兩個區域變數改名（同時改，先把 `portrait_id` 改成 `page_idx`，再把 `dialog_id` 改成 `portrait_id`；只改第 486～626 行這個函式內的出現處，第 753 行起 `fd2_play_final_chapter_30_ending` 自己的 `portrait_id` 不動）。改完後第 502、503 行是 `    uint32 portrait_id;`、`    uint32 page_idx;`（宣告順序不變），三處呼叫是 `fd2_show_portrait_dialog_with_input(portrait_id, page_idx);`。
   - 同函式的字面值（行號是改名前的行號，左邊是改名後的原文）：
     - 第 549 行 `page_idx = 0x11;` 不改；第 550 行 `portrait_id   = 4;` → `portrait_id   = CHAR_ARES;`（0x2BE4F）。原本對齊用的空白保留。
     - 第 552 行 `fd2_show_portrait_dialog_with_input(0x25, 2);` → `fd2_show_portrait_dialog_with_input(CHAR_LORNA_HOLY_KNIGHT, 2);`（0x2BE55）。
     - 第 553 行 `(0x15, 3)` → `(CHAR_JONAH, 3)`（0x2BE61）。
     - 第 554 行 `(0x1A, 4)` → `(CHAR_SAINT_KOLAS, 4)`（0x2BE6D）。
     - 第 555 行 `(0x69, 5)` → `(UNIT_THUNDER_DRAGON, 5)`（0x2BE79）。
     - 第 556 行 `page_idx = 6;` 不改；第 557 行 `portrait_id   = 0x20;` → `portrait_id   = CHAR_SOL_SWORD_MASTER;`（0x2BE85）。
     - 第 580 行 `(0x15, 0x12)` → `(CHAR_JONAH, 0x12)`（0x2BF27）；第 581 行 `(0x18, 0x13)` → `(CHAR_SYLPHA, 0x13)`（0x2BF33）。
     - 第 583 行 `portrait_id   = 0x1A;` → `portrait_id   = CHAR_SAINT_KOLAS;`（0x2BF3F）；第 586 行 `portrait_id   = 0x2D;` → `portrait_id   = CHAR_BECKWITH_SNIPER;`（0x2BF45）。第 582、585 行的頁號不改。
     - 第 617 行 `(0x20, 0x15)` → `(CHAR_SOL_SWORD_MASTER, 0x15)`（0x2C08B）；第 618 行 `(0x24, 0x16)` → `(CHAR_ARES_HOLY_KNIGHT, 0x16)`（0x2C097）。
     - 第 620 行 `portrait_id   = 0x20;` → `portrait_id   = CHAR_SOL_SWORD_MASTER;`（0x2C0A3）。
     - 第 622 行 `(0x20, 8)` → `(CHAR_SOL_SWORD_MASTER, 8)`（0x2C0A9）。
     - 第 624 行 `portrait_id   = 0x24;` → `portrait_id   = CHAR_ARES_HOLY_KNIGHT;`（0x2C0B5）。第 619、623 行的頁號不改。
8. 修改的 .c 都只 include `fd2.h`，由它帶入 common.h、gfx.h、dialog.h。套用前以 `grep -rn "dialog_frame_geometry\|portrait_frame_geometry\|text_scroll_command\|DIALOG_FRAME_COLS\|DIALOG_FRAME_ROWS\|DIALOG_FRAME_TOP_ROW\|DIALOG_FRAME_BOTTOM_ROW\|PORTRAIT_FRAME_\|TEXT_SCROLL_RUN_PENDING\|CHAR_SOL_SWORD_MASTER\|CHAR_ARES_HOLY_KNIGHT\|CHAR_LORNA_HOLY_KNIGHT\|CHAR_BECKWITH_SNIPER\|page_idx" src/anim/aniend.c src/include tests` 確認沒有撞名（`page_idx` 只會出現在 dialog.h 的 `fd2_display_dialog_scene` 原型，與 aniend.c 的區域變數不衝突）。tests/ 不需修改：沒有改任何函式或全域的名稱。

Ghidra 的 enum `dialog_frame_geometry`、`portrait_frame_geometry`、`text_scroll_command`（`/fd2/dialog`）與 `char_id` 的四個新成員（`/fd2/common`）由 `ghidra_apply.py` 依 header 建立。

### 手動

無

## Ghidra 標籤

| 位址 | 標籤 | 處置 | src/ 寫法 | 依據 |
| --- | --- | --- | --- | --- |

## 決定

| 位置 | 值 | 筆數 | src/ 寫法 | 依據 | 說明 |
| --- | --- | --- | --- | --- | --- |
| param:fd2_play_dialog_open_animation#2 | 0x2 | 4 | DIALOG_FRAME_TOP_ROW | 00016190, 000161ca-000161d7, 000163bb, 000163dc, 000166ad, 000166ee-000166fc | 上方對話框外框的上緣列號 |
| param:fd2_play_dialog_open_animation#2 | 0x70 | 4 | DIALOG_FRAME_BOTTOM_ROW | 0001627a, 000162af-000162bc, 00016437, 00016458, 000166c3, 000166ee-000166fc | 下方對話框外框的上緣列號 |
| param:fd2_show_portrait_dialog_with_input#0 | 0x20 | 4 | CHAR_SOL_SWORD_MASTER | 0002be85, 0002c08b, 0002c0a3, 0002c0a9, 0002c3ab, 0001966a-00019676, 000615fe | DATO.DAT 肖像編號 = 形態 0x20：索爾轉職劍聖 |
| param:fd2_assemble_dialog_frame_layered#5 | 0x5 | 3 | DIALOG_FRAME_ROWS | 00016832, 000195e1, 000168d6, 00016b35 | 對話框外框高 5 格 |
| param:fd2_assemble_dialog_frame_layered#4 | 0x13 | 2 | DIALOG_FRAME_COLS | 00016834, 000195e3, 000168cb, 00016925, 00016b2e | 對話框外框寬 0x13 格 |
| param:fd2_show_portrait_dialog_with_input#0 | 0x15 | 2 | CHAR_JONAH | 0002be61, 0002bf27, 0002c3ab, 0001966a-00019676 | DATO.DAT 肖像編號 = 角色編號 0x15 約拿 |
| param:fd2_show_portrait_dialog_with_input#0 | 0x1a | 2 | CHAR_SAINT_KOLAS | 0002be6d, 0002bf3f, 0002c3ab, 0001966a-00019676 | DATO.DAT 肖像編號 = 角色編號 0x1A 聖寇拉斯 |
| param:fd2_show_portrait_dialog_with_input#0 | 0x24 | 2 | CHAR_ARES_HOLY_KNIGHT | 0002c097, 0002c0b5, 0002c3ab, 0001966a-00019676, 000615fe | DATO.DAT 肖像編號 = 形態 0x24：亞雷斯轉職聖騎士 |
| param:fd2_assemble_dialog_frame_layered#3 | 0x7 | 1 | PORTRAIT_FRAME_TOP_ROW | 0002c7ba, 000168f5-000168fc | 肖像外框的上緣列號 |
| param:fd2_assemble_dialog_frame_layered#3 | 0x70 | 1 | DIALOG_FRAME_BOTTOM_ROW | 000195e5, 000168f5-000168fc | 下方對話框外框的上緣列號 |
| param:fd2_assemble_dialog_frame_layered#4 | 0x5 | 1 | PORTRAIT_FRAME_CELLS | 0002c7b8, 000168cb, 00016b2e | 肖像外框寬 5 格 |
| param:fd2_scroll_text_screen_up_by_lines#0 | 0x0 | 1 | TEXT_SCROLL_RUN_PENDING | 000120af, 00024d2e-00024d41 | 0 不是行數：以已設定的行數執行一次捲動 |
| param:fd2_show_portrait_dialog_with_input#0 | 0x4 | 1 | CHAR_ARES | 0002be4f, 0002c3ab, 0001966a-00019676 | DATO.DAT 肖像編號 = 角色編號 4 亞雷斯 |
| param:fd2_show_portrait_dialog_with_input#0 | 0x18 | 1 | CHAR_SYLPHA | 0002bf33, 0002c3ab, 0001966a-00019676 | DATO.DAT 肖像編號 = 角色編號 0x18 希爾法 |
| param:fd2_show_portrait_dialog_with_input#0 | 0x25 | 1 | CHAR_LORNA_HOLY_KNIGHT | 0002be55, 0002c3ab, 0001966a-00019676, 000615fe | DATO.DAT 肖像編號 = 形態 0x25：洛娜轉職聖騎士 |
| param:fd2_show_portrait_dialog_with_input#0 | 0x2d | 1 | CHAR_BECKWITH_SNIPER | 0002bf45, 0002c3ab, 0001966a-00019676, 000615fe | DATO.DAT 肖像編號 = 形態 0x2D：貝克威轉職狙擊手 |
| param:fd2_show_portrait_dialog_with_input#0 | 0x69 | 1 | UNIT_THUNDER_DRAGON | 0002be79, 0002c3ab, 0001966a-00019676 | DATO.DAT 肖像編號 = 單位編號 0x69 雷龍 |
| param:fd2_show_portrait_dialog_with_input#1 | 0x2 | 1 | 2 | 0002be53, 0002c3d3-0002c3dd | 章節文字的頁編號，保留字面 |
| param:fd2_show_portrait_dialog_with_input#1 | 0x3 | 1 | 3 | 0002be5f, 0002c3d3-0002c3dd | 章節文字的頁編號，保留字面 |
| param:fd2_show_portrait_dialog_with_input#1 | 0x4 | 1 | 4 | 0002be6b, 0002c3d3-0002c3dd | 章節文字的頁編號，保留字面 |
| param:fd2_show_portrait_dialog_with_input#1 | 0x5 | 1 | 5 | 0002be77, 0002c3d3-0002c3dd | 章節文字的頁編號，保留字面 |
| param:fd2_show_portrait_dialog_with_input#1 | 0x6 | 1 | 6 | 0002be83, 0002c3d3-0002c3dd | 章節文字的頁編號，保留字面 |
| param:fd2_show_portrait_dialog_with_input#1 | 0x7 | 1 | 7 | 0002bf43, 0002c3d3-0002c3dd | 章節文字的頁編號，保留字面 |
| param:fd2_show_portrait_dialog_with_input#1 | 0x8 | 1 | 8 | 0002c0a7, 0002c3d3-0002c3dd | 章節文字的頁編號，保留字面 |
| param:fd2_show_portrait_dialog_with_input#1 | 0x9 | 1 | 9 | 0002c0b3, 0002c3d3-0002c3dd | 章節文字的頁編號，保留字面 |
| param:fd2_show_portrait_dialog_with_input#1 | 0x11 | 1 | 0x11 | 0002be4d, 0002c3d3-0002c3dd | 章節文字的頁編號，保留字面 |
| param:fd2_show_portrait_dialog_with_input#1 | 0x12 | 1 | 0x12 | 0002bf25, 0002c3d3-0002c3dd | 章節文字的頁編號，保留字面 |
| param:fd2_show_portrait_dialog_with_input#1 | 0x13 | 1 | 0x13 | 0002bf31, 0002c3d3-0002c3dd | 章節文字的頁編號，保留字面 |
| param:fd2_show_portrait_dialog_with_input#1 | 0x14 | 1 | 0x14 | 0002bf3d, 0002c3d3-0002c3dd | 章節文字的頁編號，保留字面 |
| param:fd2_show_portrait_dialog_with_input#1 | 0x15 | 1 | 0x15 | 0002c089, 0002c3d3-0002c3dd | 章節文字的頁編號，保留字面 |
| param:fd2_show_portrait_dialog_with_input#1 | 0x16 | 1 | 0x16 | 0002c095, 0002c3d3-0002c3dd | 章節文字的頁編號，保留字面 |
| param:fd2_show_portrait_dialog_with_input#1 | 0x17 | 1 | 0x17 | 0002c0a1, 0002c3d3-0002c3dd | 章節文字的頁編號，保留字面 |

## 個別決定

| key | src/ 寫法 | 說明 |
| --- | --- | --- |
| I:0002c7b6:0 | PORTRAIT_FRAME_CELLS | 肖像外框高 5 格（0x2C7B6-0x2C7C7）；與同組的對話框高不同義 |
| I:00017f3a:0 | PORTRAIT_FRAME_CELLS | 非候選，認領：狀態畫面的肖像外框高 5 格（0x17F3A、0x17F4B） |
| I:00017f3c:0 | PORTRAIT_FRAME_CELLS | 非候選，認領：狀態畫面的肖像外框寬 5 格（0x17F3C、0x17F4B） |
| I:00017f3e:0 | PORTRAIT_FRAME_TOP_ROW | 非候選，認領：狀態畫面的肖像外框上緣列號 7（0x17F3E、0x17F4B） |
| I:0001083b:0 | TEXT_SCROLL_RUN_PENDING | 非候選，認領：以已設定的行數執行一次捲動（0x1083B、0x1083D、0x24D2E-0x24D41） |
| I:00024d2e:1 | TEXT_SCROLL_RUN_PENDING | 非候選，認領：callee 的模式判斷比較值（0x24D2E、0x24D33） |

## 紀錄對應

| key | src/ 寫法 | 說明 |
| --- | --- | --- |
| I:0001083b:0 | TEXT_SCROLL_RUN_PENDING | 非候選，認領：以已設定的行數執行一次捲動（0x1083B、0x1083D、0x24D2E-0x24D41） |
| I:000120af:0 | TEXT_SCROLL_RUN_PENDING | 0 不是行數：以已設定的行數執行一次捲動 |
| I:00016190:1 | DIALOG_FRAME_TOP_ROW | 上方對話框外框的上緣列號 |
| I:0001627a:1 | DIALOG_FRAME_BOTTOM_ROW | 下方對話框外框的上緣列號 |
| I:000163bb:1 | DIALOG_FRAME_TOP_ROW | 上方對話框外框的上緣列號 |
| I:000163dc:0 | DIALOG_FRAME_TOP_ROW | 上方對話框外框的上緣列號 |
| I:00016437:1 | DIALOG_FRAME_BOTTOM_ROW | 下方對話框外框的上緣列號 |
| I:00016458:0 | DIALOG_FRAME_BOTTOM_ROW | 下方對話框外框的上緣列號 |
| I:000166ad:1 | DIALOG_FRAME_TOP_ROW | 上方對話框外框的上緣列號 |
| I:000166c3:1 | DIALOG_FRAME_BOTTOM_ROW | 下方對話框外框的上緣列號 |
| I:00016832:0 | DIALOG_FRAME_ROWS | 對話框外框高 5 格 |
| I:00016834:0 | DIALOG_FRAME_COLS | 對話框外框寬 0x13 格 |
| I:00017f3a:0 | PORTRAIT_FRAME_CELLS | 非候選，認領：狀態畫面的肖像外框高 5 格（0x17F3A、0x17F4B） |
| I:00017f3c:0 | PORTRAIT_FRAME_CELLS | 非候選，認領：狀態畫面的肖像外框寬 5 格（0x17F3C、0x17F4B） |
| I:00017f3e:0 | PORTRAIT_FRAME_TOP_ROW | 非候選，認領：狀態畫面的肖像外框上緣列號 7（0x17F3E、0x17F4B） |
| I:000195e1:0 | DIALOG_FRAME_ROWS | 對話框外框高 5 格 |
| I:000195e3:0 | DIALOG_FRAME_COLS | 對話框外框寬 0x13 格 |
| I:000195e5:0 | DIALOG_FRAME_BOTTOM_ROW | 下方對話框外框的上緣列號 |
| I:00024d2e:1 | TEXT_SCROLL_RUN_PENDING | 非候選，認領：callee 的模式判斷比較值（0x24D2E、0x24D33） |
| I:0002be4d:0 | 0x11 | 章節文字的頁編號，保留字面 |
| I:0002be4f:0 | CHAR_ARES | DATO.DAT 肖像編號 = 角色編號 4 亞雷斯 |
| I:0002be53:0 | 2 | 章節文字的頁編號，保留字面 |
| I:0002be55:0 | CHAR_LORNA_HOLY_KNIGHT | DATO.DAT 肖像編號 = 形態 0x25：洛娜轉職聖騎士 |
| I:0002be5f:0 | 3 | 章節文字的頁編號，保留字面 |
| I:0002be61:0 | CHAR_JONAH | DATO.DAT 肖像編號 = 角色編號 0x15 約拿 |
| I:0002be6b:0 | 4 | 章節文字的頁編號，保留字面 |
| I:0002be6d:0 | CHAR_SAINT_KOLAS | DATO.DAT 肖像編號 = 角色編號 0x1A 聖寇拉斯 |
| I:0002be77:0 | 5 | 章節文字的頁編號，保留字面 |
| I:0002be79:0 | UNIT_THUNDER_DRAGON | DATO.DAT 肖像編號 = 單位編號 0x69 雷龍 |
| I:0002be83:0 | 6 | 章節文字的頁編號，保留字面 |
| I:0002be85:0 | CHAR_SOL_SWORD_MASTER | DATO.DAT 肖像編號 = 形態 0x20：索爾轉職劍聖 |
| I:0002bf25:0 | 0x12 | 章節文字的頁編號，保留字面 |
| I:0002bf27:0 | CHAR_JONAH | DATO.DAT 肖像編號 = 角色編號 0x15 約拿 |
| I:0002bf31:0 | 0x13 | 章節文字的頁編號，保留字面 |
| I:0002bf33:0 | CHAR_SYLPHA | DATO.DAT 肖像編號 = 角色編號 0x18 希爾法 |
| I:0002bf3d:0 | 0x14 | 章節文字的頁編號，保留字面 |
| I:0002bf3f:0 | CHAR_SAINT_KOLAS | DATO.DAT 肖像編號 = 角色編號 0x1A 聖寇拉斯 |
| I:0002bf43:0 | 7 | 章節文字的頁編號，保留字面 |
| I:0002bf45:0 | CHAR_BECKWITH_SNIPER | DATO.DAT 肖像編號 = 形態 0x2D：貝克威轉職狙擊手 |
| I:0002c089:0 | 0x15 | 章節文字的頁編號，保留字面 |
| I:0002c08b:0 | CHAR_SOL_SWORD_MASTER | DATO.DAT 肖像編號 = 形態 0x20：索爾轉職劍聖 |
| I:0002c095:0 | 0x16 | 章節文字的頁編號，保留字面 |
| I:0002c097:0 | CHAR_ARES_HOLY_KNIGHT | DATO.DAT 肖像編號 = 形態 0x24：亞雷斯轉職聖騎士 |
| I:0002c0a1:0 | 0x17 | 章節文字的頁編號，保留字面 |
| I:0002c0a3:0 | CHAR_SOL_SWORD_MASTER | DATO.DAT 肖像編號 = 形態 0x20：索爾轉職劍聖 |
| I:0002c0a7:0 | 8 | 章節文字的頁編號，保留字面 |
| I:0002c0a9:0 | CHAR_SOL_SWORD_MASTER | DATO.DAT 肖像編號 = 形態 0x20：索爾轉職劍聖 |
| I:0002c0b3:0 | 9 | 章節文字的頁編號，保留字面 |
| I:0002c0b5:0 | CHAR_ARES_HOLY_KNIGHT | DATO.DAT 肖像編號 = 形態 0x24：亞雷斯轉職聖騎士 |
| I:0002c7b6:0 | PORTRAIT_FRAME_CELLS | 肖像外框高 5 格（0x2C7B6-0x2C7C7）；與同組的對話框高不同義 |
| I:0002c7b8:0 | PORTRAIT_FRAME_CELLS | 肖像外框寬 5 格 |
| I:0002c7ba:0 | PORTRAIT_FRAME_TOP_ROW | 肖像外框的上緣列號 |
