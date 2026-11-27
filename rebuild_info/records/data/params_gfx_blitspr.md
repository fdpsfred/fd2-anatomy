# params_gfx_blitspr
判斷者：agent-design
審核者：agent-review
審核結果：通過

## 設計

本單位是 `src/gfx/blitspr.c` 中候選不到 40 筆的函式的參數常數。必要候選 18 筆分成三類，本單位不新增任何型別或常數：

1. **對話框列帶的寬 0x136 與高 0x56（10 筆，認領）。** `fd2_play_dialog_open_animation` 五次呼叫 `fd2_save_screen_block_to_buffer`（0x16712、0x16758、0x1679E、0x167E4、0x1682A），每次推高 0x56（0x16705、0x1674B、0x16791、0x167D7、0x1681D）與寬 0x136（0x16707、0x1674D、0x16793、0x167D9、0x1681F），起點是 列 × 0x140 + 5（0x166F2-0x166FC），表面 0xA0000（0x16700、0x16746 等）、列距 0x140（0x16740 等）。存下的是第 5 欄起寬 0x136、高 0x56 的對話框列帶，與同一函式 0x166CF 為每個緩衝區配置的 0x682C = 8 + 0x136 × 0x56 相符。
   - 寬 0x136 沿用 gfx.h 已有的 `WIDE_PANEL_WIDTH`（`enum wide_panel_geometry`，`SCREEN_WIDTH - 2 * WIDE_PANEL_MARGIN`）：0x136 是第 5 欄起、左右各留 5 欄的橫向範圍（5 + 0x136 + 5 = 0x140），起點的 `+ 5`（0x166FC）就是 `WIDE_PANEL_MARGIN`。這是已審核通過的 param_malloc 與 param_memmove 為這個值定下的名稱。
   - 高 0x56 沿用已審核通過的 param_malloc 在 dialog.h 定義的 `DIALOG_BAND_HEIGHT`（`enum dialog_band_geometry`）：0x56 是對話框列帶的列數，同一塊區塊由 `fd2_animate_dialog_page_advance_collapse` 每列複製 0x136 byte、共 0x56 列（0x1989C `CMP ESI,0x56`）。
   - 第 1 階段說明把這兩個值寫成「0x13 格 × 16 + 6」與「5 格 × 16 + 6」：數值相同（最後一次 `fd2_assemble_dialog_frame_layered` 推 0x13、5，0x16832-0x16834），但被存下的區塊是螢幕上固定的列帶，寬由畫面寬減兩側邊界決定，與其他寬 0x136 的面板共用（param_memmove 設計第 5 項），所以採用上面兩個名稱，不另訂以格數組成的常數。
2. **UI 精靈表的精靈索引 0x51、0x30、0x5B（7 筆，退回 consts_ui_sprite_index）。** 都是 `fd2_alloc_and_blit_indexed_sprite_chunk`（0x15F0E）的第 6 個參數，精靈表是第 1 個參數：0x51 的三筆（0x1F299、0x1F37B、0x1F46B）與 0x5B 的兩筆（0x1052E、0x1A6AD）的精靈表都是 `[0x53A81]` `data_fd2_ui_anim_sprite_sheet_ptr`（0x1F2A8、0x1F38A、0x1F45B 之後的同一序列、0x10546、0x1A6C5）；0x30 的兩筆（0x1E64D、0x1E6CA）是 `[0x53AD1]` `data_fd2_resource_portrait_sheet_ptr`（第 1 階段說明 0x1E66C、0x1E6EA）。object2_00053a81 已把同類索引交給 consts_ui_sprite_index，由它為每張精靈表統一命名；本單位的 7 筆同樣退回該單位。
3. **`fd2_blit_buffer_with_per_row_offset` 來源的 4 byte 標頭長度（1 筆，退回 rest_gfx_blitspr）。** 0x4EB96-0x4EB99 `MOV ESI,[EBP+8]`、`ADD ESI,0x4` 跳過來源緩衝區開頭 4 byte 得到第 0 列像素；本函式不讀標頭（0x4EBB1-0x4EBBB 每列只用 ESI 加表中位移）。來源是 `data_fd2_graphics_static_bg_buffer_ptr`，在動態背景章節是直接載入的 FDOTHER.DAT 資源（`src/rsrc/rsrc.c` 第 176 行，`FDOTHER_CH10_BG` 0x0F、`FDOTHER_CH29_BG` 0x37）。`fd2_game_files/FDOTHER.DAT` 的這兩筆資源開頭都是 `40 01 c8 00`，長度 0xFA04 = 4 + 0x140 × 0xC8，所以標頭是 uint16 寬、uint16 高，與 `fd2_blit_sprite_raw_with_header` 等繪製函式讀的精靈標頭（+0 寬、+2 高）同一種格式。這個標頭的欄位讀取（M:0004e9c8:R、M:0004e9cd:R 等）與另一處同樣的「+ 4 跳過標頭」（I:0002d63f:1）都是 rest_gfx_blitspr 的候選，標頭 struct 與它的大小應由該單位一併命名，所以退回。

## 型別、長度、邊界與依據

- `WIDE_PANEL_WIDTH` = 0x136、`DIALOG_BAND_HEIGHT` = 0x56，都是 enum 常數，當 `fd2_save_screen_block_to_buffer` 的參數傳遞，沒有比較，不涉及號性；Watcom 9.5a 摺成與原本相同的 `PUSH imm`（0x16705-0x1681F）。
- 依據：0x166CF-0x1682A（`fd2_play_dialog_open_animation` 的配置與五次呼叫）、0x1985D-0x1989C（同一列帶每列 0x136、0x56 列）、0x15F0E 的五個呼叫點前後各 8～12 條指令（0x10529-0x1054C、0x1A6A8-0x1A6CB、0x1E62E-0x1E672、0x1E6AC-0x1E6F0、0x1F27C-0x1F2AE、0x1F35E-0x1F390、0x1F449-0x1F48F）、`fd2_blit_buffer_with_per_row_offset` 全部指令（0x4EB90-0x4EBD8）。

## 後續事項

followups.tsv 沒有第 1 階段留給本票的線索。其他紀錄交給本單位的事項：

1. `rebuild_info/records/data/param_malloc.md`「交出的事項」給 rest_dialog_dialog、params_gfx_blitspr 那一則（0x16705-0x1681F、0x166FC）：五次 `fd2_save_screen_block_to_buffer` 的寬 0x136 寫 `WIDE_PANEL_WIDTH`、高 0x56 寫 `DIALOG_BAND_HEIGHT`，起點的 `+ 5` 寫 `WIDE_PANEL_MARGIN`。結論：寬與高成立，本單位認領 10 筆（設計第 1 項，依據 0x16705、0x16707、0x1674B、0x1674D、0x16791、0x16793、0x167D7、0x167D9、0x1681D、0x1681F）。起點的 `+ 5`（0x166FC `LEA ESI,[EAX+0x5]`）不是本單位的候選，留給該則指名的 rest_dialog_dialog。
2. `rebuild_info/records/data/object2_00053a81.md`「## 決定」param:fd2_alloc_and_blit_indexed_sprite_chunk#5 的 0x51、0x30 兩列與「交出的事項」給 consts_ui_sprite_index 那一則（0x1F299、0x1E64D、0x1E6CA）：已退回 consts_ui_sprite_index。結論：成立，本單位同樣退回這 5 筆，並把同一張精靈表 `data_fd2_ui_anim_sprite_sheet_ptr` 的索引 0x5B（0x1052E、0x1A6AD）一併退回該單位（設計第 2 項）。

## 重大翻案

無

## 交出的事項

- 給 rest_gfx_blitspr：`fd2_blit_buffer_with_per_row_offset` 0x4EB99 的 `ADD ESI,0x4`（I:0004eb99:1）跳過的 4 byte 是 FDOTHER.DAT 背景資源 0x0F、0x37 的 uint16 寬、uint16 高標頭（檔中兩筆都是 `40 01 c8 00`，資源長度 0xFA04 = 4 + 0x140 × 0xC8），與 `fd2_blit_sprite_raw_with_header`（0x4E9C8、0x4E9CD）等讀的精靈標頭同格式；這筆應與 I:0002d63f:1 一起寫成該單位為這個標頭定的大小（例如標頭 struct 的 `sizeof`）。
- 給 consts_ui_sprite_index：`data_fd2_ui_anim_sprite_sheet_ptr` 的精靈索引 0x5B（I:0001052e:0、I:0001a6ad:0，0x1052E、0x1A6AD，經 0x15F0E 的第 6 個參數），以及 0x51（0x1F299、0x1F37B、0x1F46B）、`data_fd2_resource_portrait_sheet_ptr` 的 0x30（0x1E64D、0x1E6CA）。

## 套用

**前置單位**：param_malloc。第 2 步用到的 `DIALOG_BAND_HEIGHT` 由 param_malloc 的套用（它的「套用」第 7 步，`src/include/dialog.h` 的 `enum dialog_band_geometry`）加入。套用本紀錄時若 `src/include/dialog.h` 還沒有 `DIALOG_BAND_HEIGHT`，表示 param_malloc 尚未套用，停下回報 blocked，不自行加入。`WIDE_PANEL_WIDTH` 已在 `src/include/gfx.h` 的 `enum wide_panel_geometry`。

1. src/include/ 不需修改：本單位不新增型別或常數。
2. `src/dialog/dialog.c` 的 `fd2_play_dialog_open_animation`：五次 `fd2_save_screen_block_to_buffer(...)` 呼叫的第二行（本紀錄寫成時是第 434、440、446、452、458 行）`        0x136, 0x56, SCREEN_BASE, width, SCREEN_PITCH);` 各改成 `        WIDE_PANEL_WIDTH, DIALOG_BAND_HEIGHT, SCREEN_BASE, width, SCREEN_PITCH);`（0x16705/0x16707、0x1674B/0x1674D、0x16791/0x16793、0x167D7/0x167D9、0x1681D/0x1681F）。只換這兩個字面值；同一函式的 `width = dst_origin * 0x140 + 5;`（第 430 行）與 `malloc(0x682c)`（第 427 行）不是本單位的，不動。
3. dialog.c 只 include `fd2.h`，由它帶入 gfx.h 與 dialog.h，不需改 include。
4. tests/ 不需修改：本設計沒有改名。
5. FD2.EXE 預期逐 byte 不變（enum 常數摺成相同的 `PUSH imm`），以 `apply.py gate` 判定（應為 identical）。

### 手動

無：本單位沒有腳本做不了的 Ghidra 修改。

## Ghidra 標籤

| 位址 | 標籤 | 處置 | src/ 寫法 | 依據 |
| --- | --- | --- | --- | --- |

## 決定

| 位置 | 值 | 筆數 | src/ 寫法 | 依據 | 說明 |
| --- | --- | --- | --- | --- | --- |
| param:fd2_save_screen_block_to_buffer#1 | 0x136 | 5 | WIDE_PANEL_WIDTH | 000166fc, 00016707, 0001674d, 00016793, 000167d9, 0001681f, 0001985d | 對話框列帶的每列像素數：第 5 欄起、左右各留 5 欄 |
| param:fd2_save_screen_block_to_buffer#2 | 0x56 | 5 | DIALOG_BAND_HEIGHT | 00016705, 0001674b, 00016791, 000167d7, 0001681d, 0001989c | 對話框列帶的列數（param_malloc 定義） |
| param:fd2_alloc_and_blit_indexed_sprite_chunk#5 | 0x51 | 3 | - | 0001f299, 0001f2a8, 0001f37b, 0001f38a, 0001f46b | → consts_ui_sprite_index：`data_fd2_ui_anim_sprite_sheet_ptr` 精靈表的精靈索引，由該單位為每張精靈表統一命名 |
| param:fd2_alloc_and_blit_indexed_sprite_chunk#5 | 0x30 | 2 | - | 0001e64d, 0001e6ca | → consts_ui_sprite_index：`data_fd2_resource_portrait_sheet_ptr` 精靈表的精靈索引，由該單位為每張精靈表統一命名 |
| param:fd2_alloc_and_blit_indexed_sprite_chunk#5 | 0x5b | 2 | - | 0001052e, 00010546, 0001a6ad, 0001a6c5 | → consts_ui_sprite_index：`data_fd2_ui_anim_sprite_sheet_ptr` 精靈表的精靈索引，由該單位為每張精靈表統一命名 |
| param:fd2_blit_buffer_with_per_row_offset#0 | 0x4 | 1 | - | 0004eb96, 0004eb99, 0004ebb1 | → rest_gfx_blitspr：跳過來源開頭 uint16 寬、uint16 高的 4 byte 精靈標頭，與該單位的標頭欄位讀取及 I:0002d63f:1 同一個標頭，由該單位命名 |

## 個別決定

| key | src/ 寫法 | 說明 |
| --- | --- | --- |

## 紀錄對應

| key | src/ 寫法 | 說明 |
| --- | --- | --- |
| I:0001052e:0 | - | → consts_ui_sprite_index：`data_fd2_ui_anim_sprite_sheet_ptr` 精靈表的精靈索引，由該單位為每張精靈表統一命名 |
| I:00016705:0 | DIALOG_BAND_HEIGHT | 對話框列帶的列數（param_malloc 定義） |
| I:00016707:0 | WIDE_PANEL_WIDTH | 對話框列帶的每列像素數：第 5 欄起、左右各留 5 欄 |
| I:0001674b:0 | DIALOG_BAND_HEIGHT | 對話框列帶的列數（param_malloc 定義） |
| I:0001674d:0 | WIDE_PANEL_WIDTH | 對話框列帶的每列像素數：第 5 欄起、左右各留 5 欄 |
| I:00016791:0 | DIALOG_BAND_HEIGHT | 對話框列帶的列數（param_malloc 定義） |
| I:00016793:0 | WIDE_PANEL_WIDTH | 對話框列帶的每列像素數：第 5 欄起、左右各留 5 欄 |
| I:000167d7:0 | DIALOG_BAND_HEIGHT | 對話框列帶的列數（param_malloc 定義） |
| I:000167d9:0 | WIDE_PANEL_WIDTH | 對話框列帶的每列像素數：第 5 欄起、左右各留 5 欄 |
| I:0001681d:0 | DIALOG_BAND_HEIGHT | 對話框列帶的列數（param_malloc 定義） |
| I:0001681f:0 | WIDE_PANEL_WIDTH | 對話框列帶的每列像素數：第 5 欄起、左右各留 5 欄 |
| I:0001a6ad:0 | - | → consts_ui_sprite_index：`data_fd2_ui_anim_sprite_sheet_ptr` 精靈表的精靈索引，由該單位為每張精靈表統一命名 |
| I:0001e64d:0 | - | → consts_ui_sprite_index：`data_fd2_resource_portrait_sheet_ptr` 精靈表的精靈索引，由該單位為每張精靈表統一命名 |
| I:0001e6ca:0 | - | → consts_ui_sprite_index：`data_fd2_resource_portrait_sheet_ptr` 精靈表的精靈索引，由該單位為每張精靈表統一命名 |
| I:0001f299:0 | - | → consts_ui_sprite_index：`data_fd2_ui_anim_sprite_sheet_ptr` 精靈表的精靈索引，由該單位為每張精靈表統一命名 |
| I:0001f37b:0 | - | → consts_ui_sprite_index：`data_fd2_ui_anim_sprite_sheet_ptr` 精靈表的精靈索引，由該單位為每張精靈表統一命名 |
| I:0001f46b:0 | - | → consts_ui_sprite_index：`data_fd2_ui_anim_sprite_sheet_ptr` 精靈表的精靈索引，由該單位為每張精靈表統一命名 |
| I:0004eb99:1 | - | → rest_gfx_blitspr：跳過來源開頭 uint16 寬、uint16 高的 4 byte 精靈標頭，與該單位的標頭欄位讀取及 I:0002d63f:1 同一個標頭，由該單位命名 |
