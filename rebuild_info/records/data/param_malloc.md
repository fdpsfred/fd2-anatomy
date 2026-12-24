# param_malloc
判斷者：agent-design
審核者：agent-review
審核結果：通過

## 設計

本單位的 24 筆候選都是 `malloc`（0x36D16）唯一參數的立即數，也就是向堆積配置的緩衝區的 byte 數。每一筆都讀過 asm（`PUSH imm` 緊接 `CALL 0x36d16`，再看回傳的位址怎麼被使用），決定的原則是：大小等於某個已有版面（struct、記錄數 × 記錄大小、畫面幾何）時寫成那個版面的算式；是一種新緩衝區的長度時新增常數；只是用不到的配置就保留字面。

沿用的既有名稱：

| 值 | 寫法 | 依據 |
| --- | --- | --- |
| 0xA00 | `ROSTER_CHAR_CAPACITY * RUNTIME_CHAR_SIZE` | 名冊緩衝區是 0x20 筆 `runtime_char`：main 0x25D54-0x25D61 配置後存進 0x53BF7；`fd2_reorder_party_by_selection` 0x32113-0x32120 與 `fd2_pin_required_char_to_party_slot1` 0x32215-0x32224 各配置一份快照，接著以 0xA00 從 [0x53BF7] 整塊複製（0x32122-0x3212E、0x32226-0x32232），之後以 0x50 為一筆存取（0x3214B、0x3223A-0x3224B） |
| 0x8A3 | `sizeof(chapter_battle_setup)` | `fd2_load_save_and_init_engine` 0x10186-0x10193 配置後存進 0x53A55（`data_fd2_chapter_battle_setup_ptr`，型別 `chapter_battle_setup *`，`ASSERT_SIZE(chapter_battle_setup, 0x8A3)`） |
| 0x300 | `VGA_DAC_ENTRY_COUNT * sizeof(vga_dac_color)` | `fd2_play_ani_file_animation_sequence` 0x2045B-0x20465 配置，0x2047F 推成 `fd2_ani_decoder_set_target_buffer` 的第 3 個參數（調色盤區）；解碼器的四種調色盤 chunk 對它寫 768 byte 的 256 組 RGB（`src/anim/anidec.c` 的 0x36AE7、0x36B01、0x36B0F、0x36B51） |
| 0xEA00 | `BATTLE_VIEW_PITCH * BATTLE_VIEW_HEIGHT` | `fd2_load_chapter_background_layers` 0x107DD-0x107EA 配置後存進 0x53AFF；`fd2_scroll_map_bg_down_by_rows` 以 0x138 為列距（0x24D48、0x24D9D）、0xC0 列（0x24D67-0x24D6E）處理它 |
| 0x2A300 | `COMPOSITE_AREA_PITCH * 270` | `fd2_play_spell_cast_sequence` 0x2A95F-0x2A96C 配置，src/ 以列距 `COMPOSITE_AREA_PITCH` 使用它，畫面窗在第 30 列第 160 欄（+0x4BA0，見 base_composite_area 紀錄） |
| 0x36B00 | `SCREEN_PITCH * 700` | `fd2_play_final_chapter_30_ending` 0x2C449-0x2C458 配置並清零（0x2C45A-0x2C461），500 次迴圈（0x2C4A6 `CMP [ESP+0x14],0x1F4`）每次從第 i 列起以列距 0x140 複製 200 列到畫面（0x2C4C7-0x2C4F1） |
| 0x396C0 | `ATTRACT_SCROLL_SEGMENT_COUNT * ATTRACT_SCROLL_SEGMENT_ROWS * SCREEN_PITCH` | `fd2_title_attract_and_main_menu` 0x1F9FC-0x1FA09 配置並清零，5 段（0x1FA52 `CMP ESI,5`）以列距 0x140（0x1FA39）畫在第 i × 0x93 列（0x1FA3F） |
| 0x20（main） | `CHAPTER_EVENT_STATE_SIZE` | object2_00053a81 定義的格事件旗標緩衝區長度：main 0x25D33-0x25D3D 配置後存進 0x53AD5 |

新增的常數與型別：

1. **`src/include/battle.h` 新增 `enum ai_scan_buffer`**：AI 移動與目標掃描用的三種暫存緩衝區大小。
   - `AI_USE_RANGE_TILE_POS_BUFFER_SIZE = 400`：道具或法術使用範圍內的格座標。`fd2_ai_score_item_use`（0x156CF-0x156DC）與 `fd2_ai_score_offensive_spell`（0x159D8-0x159E5）配置，交給 `fd2_collect_unmarked_tile_positions`（0x15766、0x15A6C 呼叫）。
   - `AI_MOVE_RANGE_TILE_POS_BUFFER_SIZE = 0x800`：移動範圍內的格座標。`fd2_ai_score_physical_attack`（0x14305-0x14312）與 `fd2_ai_walk_to_target_tile`（0x14BF9-0x14C06）配置，交給 `fd2_collect_unmarked_tile_positions`（0x14360、0x14D99 呼叫）。
   - `AI_PATH_BUFFER_SIZE = 0x20`：`fd2_ai_walk_to_target_tile` 0x14BE9-0x14BF0 配置、放在 EDI，0x14C2C 與 0x14C71 推成 `fd2_pathfind_to_destination`（0x4E1A6）的路徑輸出緩衝區；尋路找到目的地時把每一步的方向碼（1 byte）寫進去，src/ 在 `btl_aitg.c` 以 `path[i]`（`uint8 *path`）逐步讀回。
   - 格座標緩衝區的每項是 2 byte：`fd2_collect_unmarked_tile_positions` 0x14B62 寫 x、0x14B67 寫 y、0x14B6A 位址加 2。所以 400 byte 是 200 項、0x800 byte 是 1024 項；註解寫項數是算術。
2. **`src/include/gfx.h` 新增 `enum scaled_tile_table_layout`**：`fd2_blit_scaled_tile_map_view`（0x1F558）第 4 個參數的圖塊指標表。表的每項 4 byte、每列 0x40 項：callee 0x1F651／0x1F6D6 `SHL EAX,6` 加 x、0x1F65D／0x1F6DB `SHL EAX,2` 後加表的位址取出一項；填表的一方以 `y × 0x40 + x` 寫入 `data_fd2_battle_scene_tile_gfx_ptr + 6 + 圖塊編號 × 0x240`（`fd2_open_tactical_overview_zoom` 0x2011F-0x20127、`fd2_cast_earthquake_spell_with_screen_shake` 0x21649-0x2164E）。成員 `SCALED_TILE_TABLE_COLS = 0x40`、`SCALED_TILE_TABLE_ROWS = 0x40`、`SCALED_TILE_TABLE_SIZE = COLS × ROWS × sizeof(uint32)`（0x4000）。列數 0x40 是由 0x4000 ÷（0x40 × 4）得到的算術；兩處填表都只填地圖的寬 × 高格（0x53AC1、0x53AC5），沒有指令檢查地圖不超過 0x40 × 0x40。
3. **`src/include/gfx.h` 新增 struct `saved_screen_block_header`**：`fd2_save_screen_block_to_buffer`（0x4E96F）在緩衝區開頭依序寫 uint16 寬（0x4E97F `STOSW`）、uint16 高（0x4E98A `STOSW`）、uint32 起點位移（0x4E992 `STOSD`），後面接寬 × 高的像素；`fd2_restore_screen_block_from_buffer`（0x4E92C）以 `LODSW`、`LODSW`、`LODSD` 讀回，位移加到目的表面基底（0x4E947 `ADD EDI,EAX`），再逐列複製寬 byte、共高列（0x4E954-0x4E96C）。8 byte 檔頭因此寫成 `sizeof(saved_screen_block_header)`。
4. **對話框圖層的備份大小 0x682C：`sizeof(saved_screen_block_header) + WIDE_PANEL_WIDTH * DIALOG_BAND_HEIGHT`，本單位在 dialog.h 新增 `enum dialog_band_geometry`（`DIALOG_BAND_HEIGHT = 0x56`）與 `enum dialog_frame_layer_save`（`DIALOG_FRAME_LAYER_SAVE_SIZE`）。** `fd2_play_dialog_open_animation` 0x166CF-0x166E7 迴圈 5 次（0x166E4 `CMP ESI,0x5`）配置 0x682C byte 存進 `data_fd2_dialog_frame_layer_save_buffer_ptrs[i]`（0x166DC `MOV [ESI*4+0x53A18],EAX`），隨後五次呼叫 `fd2_save_screen_block_to_buffer`（0x16712、0x16758、0x1679E、0x167E4、0x1682A），每次推寬 0x136（0x16707、0x1674D、0x16793、0x167D9、0x1681F）、高 0x56（0x16705、0x1674B、0x16791、0x167D7、0x1681D），起點是 列 × 0x140 + 5（0x166EE-0x166FC，列是第 3 個參數，0 時依 0x53C67 改成 2 或 0x70，0x166A1-0x166C3），表面 0xA0000（0x16700）、列距 0x140（0x166E9）。這塊 0x136 × 0x56 的區塊就是對話框列帶：`fd2_animate_dialog_page_advance_collapse` 0x1985D-0x19893 從第 112 列第 5 欄起每列複製 0x136 byte、共 0x56 列（0x1989C `CMP ESI,0x56`），收尾 0x19913-0x1994C 同樣 0x136 × 0x56。
   - **寬度沿用 `WIDE_PANEL_WIDTH`**：0x136 是第 5 欄起、左右各留 5 欄的橫向範圍（5 + 0x136 + 5 = 0x140），與 param_memmove 認領的對話框列帶 5 筆、角色狀態畫面下方面板 1 筆 memmove 長度相同。這個橫向範圍由 gfx.h 的共用定義 `enum wide_panel_geometry`（`WIDE_PANEL_MARGIN = 5`、`WIDE_PANEL_WIDTH = SCREEN_WIDTH - 2 * WIDE_PANEL_MARGIN`）描述，本單位與 param_memmove 都寫出逐字相同的整段（見「套用」第 4 步）。
   - **高度由本單位訂 `DIALOG_BAND_HEIGHT = 0x56`**：0x56 是對話框列帶的列數，不是橫向範圍的屬性（下方面板用同一個寬度，列數卻是 0x66，0x183AC），所以放在 dialog.h 自己的 enum。不沿用 `STATUS_PANEL_HEIGHT`（param_memmove 在 gfx.h 的 `enum status_panel_geometry`）：那是角色狀態畫面第 7 列起上方面板的列數，與第 112 列起的對話框列帶是不同的區塊，asm 沒有指令把兩者連在一起。
   - 起點的 `+ 5`（0x166FC）與五次呼叫的寬、高引數不是本單位的紀錄，交給持有者寫成 `WIDE_PANEL_MARGIN`、`WIDE_PANEL_WIDTH`、`DIALOG_BAND_HEIGHT`（見「交出的事項」）。
   - 0x682C = 8 + 0x136 × 0x56，`DIALOG_FRAME_LAYER_SAVE_SIZE = sizeof(saved_screen_block_header) + WIDE_PANEL_WIDTH * DIALOG_BAND_HEIGHT`。
5. **對話區備份大小 0x1440：沿用共用定義 `CROSS_MENU_AREA_BACKUP_SIZE`。** `fd2_backup_cross_menu_area_to_buffer` 0x175CC-0x175D9 配置 0x1440 存進 0x53A71，從工作區（[0x53A49] + 0x8088，0x175E7-0x175EC）上第 (游標 y − 1) 格列、第 (游標 x − 1) 格欄（0x175DE-0x17610，x 乘 0x18，y 乘 0x2AC0）起，複製 0x48 列（0x1763B `CMP EBX,0x48`）、每列 0x48 byte（0x17616 `PUSH 0x48`），來源每列加 0x1C8（0x17634），目的每列加 0x48（0x17619-0x17629 的 列 × 9 × 8）。配置大小是寬 × 高 = 0x48 × 0x48，寬與高都是 3 × `TILE_SIZE`（游標周圍 3 × 3 格）。寬（每列 byte 數，也是備份緩衝區的列距）與高（迴圈列數）是橫向與縱向兩個獨立的量，所以採用 dialog.h 的共用定義 `enum cross_menu_area_backup_geometry`（`CROSS_MENU_AREA_BACKUP_WIDTH`、`CROSS_MENU_AREA_BACKUP_HEIGHT`、`CROSS_MENU_AREA_BACKUP_SIZE = WIDTH * HEIGHT`），本單位與 param_memmove 都寫出逐字相同的整段（見「套用」第 6 步）；0x175CC 寫成 `malloc(CROSS_MENU_AREA_BACKUP_SIZE)`。
   - dialog.h 因此要 `#include "gfx.h"`（`TILE_SIZE`、`WIDE_PANEL_WIDTH`、`saved_screen_block_header` 都在 gfx.h）；這一行也是共用定義（見「套用」第 5 步）。gfx.h 只 include common.h，不 include dialog.h，不會形成循環 include。
6. **`src/include/rsrc.h` 的 `enum map_sprite_cache_layout` 加成員 `MAP_SPRITE_CACHE_SIZE = 0x32A00`**：`fd2_load_map_sprites_to_cache` 0x110A3-0x110B0 與 `fd2_restore_map_sprite_cache_from_tmp` 0x29136-0x29143 配置的快取長度，後者接著以同一個長度從 FD2.TMP 讀滿（0x29149-0x29151）。0x32A00 不拆成算式：程式中沒有指令把它和槽數 40 或位移表長度 0x780 連在一起。
   - **Ghidra 端把 `/fd2/rsrc/map_sprite_cache_layout` 從 2 byte 加大成 4 byte**（列在「### 手動」）：這個 enum 在 Ghidra 現在是 2 byte（`get_type_size`），放不下 0x32A00，`ghidra_apply.py` 不改既有 enum 的大小。選擇加大而不另建 enum 的依據：0x32A00 在 asm 中是 32 位元的 byte 數（0x110A3、0x29136 都是 `PUSH 0x32a00` 的 imm32，作為 `malloc` 的 `size_t` 參數），同一個 enum 的既有成員也都是加到指標上的 32 位元 byte 位移或個數；src/ 沒有任何儲存以 `/* enum map_sprite_cache_layout */` 註明，`ghidra_snapshot/data_types.txt` 中這個 enum 也只有定義、沒有任何欄位、參數或資料項目以它為型別，所以加大不改任何版面或呼叫慣例。另建 enum 會讓 params_library 的前置條件（「`enum map_sprite_cache_layout` 的成員 `MAP_SPRITE_CACHE_SIZE`」）失效，名稱與所在 header 也照編排者要求不變。
7. **`src/include/rsrc.h` 新增 `enum map_sprite_file_layout`**：`fd2_load_map_sprites_to_cache` 先 fseek 到 6（0x11033-0x1103B），配置 0x1A40（0x11043-0x11050），以同樣長度 fread（0x11056-0x1105E），再以 `portrait_id × 0xC + i` 取 13 項 4 byte 位移（0x1106A-0x1107A）。0x1A40 是 FDICON.B24 精靈位移表的長度：0x690 項 × 4 byte。成員 `MAP_SPRITE_FILE_SPRITE_COUNT = 0x690`（1680 個精靈，每個肖像 `MAP_SPRITE_CACHE_SLOT_FRAME_COUNT` 個）、`MAP_SPRITE_FILE_OFFSET_TABLE_SIZE = MAP_SPRITE_FILE_SPRITE_COUNT * sizeof(int32)`。
8. **0x53A18 `data_fd2_dialog_frame_layer_save_buffer_ptrs` 的元素型別改成 `saved_screen_block_header *`**（陣列 `saved_screen_block_header *[DIALOG_FRAME_LAYER_COUNT]`，即 `[5]`）。五格裝的都是第 3 項版面的區塊：0x166CF-0x166DC 以 0x682C（= 8 + 0x136 × 0x56）配置後存進第 i 格，0x1670C、0x16752、0x16798、0x167DE、0x16824 把五格依序推成 `fd2_save_screen_block_to_buffer`（0x4E96F）的第 1 個參數，由它寫入檔頭與像素；滑入動畫期間第 0 格暫放 `fd2_blit_indexed_sprite_with_alloc`（0x15E9E）的回傳值（0x16662-0x1666A），那個函式以 寬 × 高 + 8（0x15ECA-0x15ED0）配置、同樣交給 0x4E96F 寫入（0x15EED），回傳的就是那塊緩衝區（0x15ED9 `MOV ESI,EAX`、0x15F07 `MOV EAX,ESI`）；每一格最後都推給 0x15E71（0x16688、`fd2_close_dialog_panels_then_slide_out_to_cursor` 的 0x16B69、0x16B93 經 0x16B80-0x16B83 的 handle + 格號 × 4），它把同一個指標交給 `fd2_restore_screen_block_from_buffer`（0x4E92C，0x15E88）以 `LODSW`、`LODSW`、`LODSD` 讀檔頭，再交給 free（0x15E94）。沒有任何指令以檔頭以外的版面存取這五格。陣列在 src/ 的寫入處在 C 中不需轉型：`malloc(...)` 回傳 `void *`，`fd2_blit_indexed_sprite_with_alloc(...)` 回傳 `saved_screen_block_header *`（0x15ED9 `MOV ESI,EAX` 存下 0x15ED4 malloc 的回傳值、0x15EED 交給 0x4E96F 寫入檔頭，0x15F07 `MOV EAX,ESI` 回傳）；讀出處都已寫成 `(uint32)` 轉型；陣列位址的回傳寫成 `(uint32)data_fd2_dialog_frame_layer_save_buffer_ptrs`。指標的寬度不變（仍是 4 byte），所以這些運算式產生的指令不變；FD2.EXE 預期不變，由 `apply.py gate` 判定。這個全域的「全域型別」列在 object2_000539a0 的紀錄（同一個全域在全部紀錄中只寫一次），本單位依它「交出的事項」第 6 項改那一列（見「套用」第 17 步）。
9. **0x8（`fd2_load_dat_resource`）寫 `2 * sizeof(uint32)`**：0x11205-0x1120C 配置 8 byte，fseek 到 `index × 4 + 6`（0x11213-0x1121F）後讀 8 byte（0x11227-0x1122D），0x11235 讀 [EBX]、0x11237 讀 [EBX+4] 相減得資源長度。也就是 DAT 檔位移表的連續兩項（本項起點與下一項起點），每項 4 byte；src/ 把這 8 byte 讀進參數 `buf`（原版同樣用 EBX：0x1120C 存配置結果、0x11258 再存資源緩衝區），以 `((int32 *)buf)[0]`、`((int32 *)buf)[1]` 讀出兩項。

保留字面的一筆：`fd2_ai_score_physical_attack` 0x142F7 的 `malloc(0x20)`。回傳值存進框架 −0x58（0x14301），整個函式唯一的讀取是 0x145AB 推給 free（`classify/fd2_ai_score_physical_attack.tsv` 的 S:00014301:W、S:000145ab:R）。這塊緩衝區從未使用，它的 0x20 與路徑緩衝區相同只是數值巧合或殘留——沒有 asm 證據說它是路徑緩衝區，所以不套 `AI_PATH_BUFFER_SIZE`，保留 0x20。

裁決的幾處：

- **0x20 一組拆成三筆個別決定**：三筆分別是未使用的配置、AI 路徑方向緩衝區、格事件旗標緩衝區，意義不同，不共用一個名稱。
- **0x190 與 0x800 的兩個名稱以範圍種類區分**：0x190 的兩處都在掃描「使用範圍」（`fd2_ai_score_offensive_spell` 以法術的 `cast_range` 做 flood fill，`fd2_ai_score_item_use` 以道具的範圍呼叫 `fd2_compute_aoe_targets` 標記格子），0x800 的兩處都在掃描移動範圍（以移動力做 flood fill 並標記占用格）。兩個大小差 5 倍以上，callee 都不檢查容量；「移動範圍可能比使用範圍大得多所以配置較大」是推論。
- **0x2A300、0x36B00 的列數保留字面**：270、700 是各函式自己的工作區列數，只在一處出現，不另立名稱。0x396C0 的 5 × 0x93 由 rest_anim_aniend 具名成 anim.h `enum attract_scroll` 的 `ATTRACT_SCROLL_SEGMENT_COUNT`、`ATTRACT_SCROLL_SEGMENT_ROWS`（同一個函式的迴圈上限 0x1FA52 與每段列數 0x1FA3F 也用它們）。700 = 500（捲動次數，0x2C4A6）+ 200（`SCREEN_HEIGHT`，0x2C4C7）是算術；270 = 30（畫面窗的起始列）+ 200 + 40 是推論，只有算術依據（base_composite_area 已記錄）。
- **AI 路徑緩衝區的容量**：`fd2_pathfind_to_destination` 寫入的方向碼數等於找到的步數，函式不檢查 0x20；`fd2_ai_walk_to_target_tile` 第二次尋路以步數上限 0x1C（0x14C72）呼叫。「步數不會超過 0x20」是推論。

## 型別、長度、邊界與依據

- 新常數都是整數常數，依 `src_conventions.md` 寫成 enum 常數；沒有任何儲存宣告成這些 enum，所以沒有 `/* enum ... */` 註記，也不影響任何版面。
- Ghidra 中 enum 的大小：本單位新建的 enum 由腳本取放得下的最小大小；唯一加成員的既有 enum `map_sprite_cache_layout` 在 Ghidra 是 2 byte，放不下 0x32A00，依 0x110A3、0x29136 的 imm32 用法加大成 4 byte（見「設計」第 6 項與「### 手動」）。
- 全部寫法都是編譯期常數，Watcom 9.5a 摺成與原本相同的立即數，`PUSH imm` 不變：0x20 × 0x50 = 0xA00、0x100 × 3 = 0x300、0x138 × 0xC0 = 0xEA00、0x280 × 270 = 0x2A300、0x140 × 700 = 0x36B00、5 × 0x93 × 0x140 = 0x396C0、0x40 × 0x40 × 4 = 0x4000、8 + (0x140 − 2 × 5) × 0x56 = 0x682C、(3 × 0x18) × (3 × 0x18) = 0x1440、0x690 × 4 = 0x1A40、2 × 4 = 8、`sizeof(chapter_battle_setup)` = 0x8A3。含 `sizeof` 的算式是無號 `size_t`，`malloc` 的參數本來就是 `size_t`，沒有比較，不涉及號性。
- enum 初始值中使用 `sizeof` 與其他 enum 常數，與 rsrc.h 既有的 `MAP_SPRITE_CACHE_OFFSET_TABLE_SIZE` 同一種寫法。
- `saved_screen_block_header` 的版面：+0 uint16 width、+2 uint16 height、+4 uint32 offset，共 8 byte（0x4E97F、0x4E98A、0x4E992；0x4E933、0x4E93B、0x4E946）。width 與 height 在 callee 都以 16 位元使用（0x4E979、0x4E984 存 AX，0x4E956、0x4E95D 讀 DX／CX 16 位元），所以宣告成 uint16。offset 是加到表面基底的 byte 位移（0x4E947），無號。
- 本單位範圍內沒有自己的全域，所以沒有「全域型別」一節。設計第 8 項改型別的 0x53A18 屬於 object2_000539a0，它的「全域型別」列留在那份紀錄、由「套用」第 17 步改成 `saved_screen_block_header *[5]`；陣列大小 0x14 byte 不變（5 個 4 byte 指標，0x166DC 的 `[ESI*4 + 0x53A18]`），Ghidra 端的型別由「### 手動」第 2 項改。

## 後續事項

followups.tsv 沒有分派給本單位的事項。已 commit 或已寫成的其他設計紀錄中，交給本單位的事項逐項核對如下：

1. base_composite_area「交出的事項」（0x2A95F `PUSH 0x2a300`）：核對 0x2A95F-0x2A96C 與 `src/anim/anispell.c` 的使用處，寫成 `COMPOSITE_AREA_PITCH * 270`，列數 270 的由來維持推論（見「設計」）。
2. object2_00053a4d「交出的事項」（讀檔路徑的 0x8A3，0x10178-0x10193）：本單位的 I:00010186:0 寫成 `sizeof(chapter_battle_setup)`（0x10186-0x10193）；同一項提到的 memmove 0x8A3 與 0x10F7F 的 4 不是本單位的候選，屬於 param_memmove 等單位。
3. object2_00053a6d「交出的事項」（0x175CC `malloc(0x1440)`）：核對 0x175CC-0x175D9、0x17616-0x1763E，成立；區塊是寬 0x48、高 0x48，0x175CC 寫成共用定義的 `CROSS_MENU_AREA_BACKUP_SIZE`（dialog.h `enum cross_menu_area_backup_geometry`，設計第 5 項）。0x48 的兩筆 memmove 長度（0x17616、0x17687）不是本單位的候選，由 param_memmove 認領為 `CROSS_MENU_AREA_BACKUP_WIDTH`；列數 0x1763B、0x176AC 與列距由 param_memmove 交給 rest_dialog_dialog。
4. object2_00053a81「交出的事項」（`src/life/main.c` 的 `malloc(0x20)`）：核對 0x25D33-0x25D3D，寫成 `CHAPTER_EVENT_STATE_SIZE`。
5. rest_gfx_palette「交出的事項」（I:0002045b:0，0x2045B）：核對 0x2045B-0x2048A，改寫成 `VGA_DAC_ENTRY_COUNT * sizeof(vga_dac_color)`（建議的 `* 3` 改用 `sizeof(vga_dac_color)`，值相同，`ASSERT_SIZE(vga_dac_color, 3)`）。
6. param_memmove「交出的事項」給 param_malloc 的一項（rebuild_info/records/data/param_memmove.md，I:00032113:0、I:00032215:0）：`fd2_reorder_party_by_selection`、`fd2_pin_required_char_to_party_slot1` 的 `malloc(0xA00)` 寫 `ROSTER_CHAR_CAPACITY * RUNTIME_CHAR_SIZE`。核對 0x32113-0x3212E、0x32215-0x32232，成立，與本單位的決定相同。
7. param_memmove 與本單位的名稱分工（param_memmove.md「設計」第 5、10 項、「型別、長度、邊界與依據」、「後續事項」第 5 則、「交出的事項」、「套用」前置條件與第 1、3 步；分工由編排者定案）：gfx.h 的 `enum wide_panel_geometry`（`WIDE_PANEL_MARGIN`、`WIDE_PANEL_WIDTH`）、dialog.h 的 `#include "gfx.h"`、dialog.h 的 `enum cross_menu_area_backup_geometry`（`CROSS_MENU_AREA_BACKUP_WIDTH`、`CROSS_MENU_AREA_BACKUP_HEIGHT`、`CROSS_MENU_AREA_BACKUP_SIZE`）是兩個單位共用的定義，兩份紀錄寫出逐字相同的整段，各自「還沒有就插入、已有就確認逐字相同後跳過、不同就回報 blocked」，兩邊都不以對方為前置條件。已核對 param_memmove.md「套用」（第 81～138 行）的現行文字：前置條件為「無」，它的第 1、3、4 步就是這三段獨立的共用定義，整段文字與錨點（`/* palette_op of fd2_rle_blit_sprite` 之前、`#include "common.h"` 的下一行、`/* ---- globals ---- */` 之前）與本紀錄「套用」第 4、5、6 步逐字相同，它自己的 enum 另寫在第 2、5 步；本單位自己定義 `DIALOG_BAND_HEIGHT` 與 `DIALOG_FRAME_LAYER_SAVE_SIZE`。核對 0x166E9-0x16712（起點 列 × 0x140 + 5、寬 0x136、高 0x56）、0x1985D-0x1989C 與 0x19913-0x1994C（同一列帶每列 0x136、0x56 列）、0x183AC（下方面板 0x66 列，同一個寬度）、0x175CC-0x1763E（0x1440 = 寬 0x48 × 高 0x48），成立。本單位據此訂設計第 4、5 項與套用第 4～7 步；`saved_screen_block_header` 只有本單位定義與使用，不是共用定義。
8. object2_000539a0「交出的事項」第 6 項（rebuild_info/records/data/object2_000539a0.md，位址 00053a18，引用本單位的 I:000166cf:0）：成立，採用把元素型別改成 struct 指標的做法。讀過 0x166CF-0x166DC（配置後存進第 i 格）、0x1670C-0x16712（第 0 格推成 0x4E96F 的輸出緩衝區，其餘四格在 0x16752、0x16798、0x167DE、0x16824）、0x16662-0x1668E（第 0 格存 0x15E9E 的回傳值，再推給 0x15E71）、0x16B5F-0x16B95（五格經 handle + 格號 × 4 逐一推給 0x15E71），以及 0x15E9E-0x15F07（以 寬 × 高 + 8 配置並交給 0x4E96F 寫入，回傳該緩衝區）、0x15E71-0x15E94（交給 0x4E92C 讀回後 free）。五格指向的都是 `saved_screen_block_header` 開頭的區塊（0x4E97F／0x4E98A／0x4E992 寫入，0x4E933／0x4E93B／0x4E946 讀回）。結論：`data_fd2_dialog_frame_layer_save_buffer_ptrs` 宣告成 `saved_screen_block_header *[DIALOG_FRAME_LAYER_COUNT]`（設計第 8 項）；src/ 的宣告與註解見「套用」第 15、16 步，object2_000539a0 的「全域型別」列見第 17 步，Ghidra 的資料型別與 plate 見「### 手動」第 2 項。`fd2_blit_indexed_sprite_with_alloc` 的回傳值存進第 0 格（src/dialog/dialog.c `data_fd2_dialog_frame_layer_save_buffer_ptrs[0] = fd2_blit_indexed_sprite_with_alloc(...)`）型別相同：該函式回傳 `saved_screen_block_header *`（0x15ED9、0x15EED、0x15F07），C 不需轉型、指標寬度相同，0x16662-0x1666A 的 `CALL`／`MOV [0x53A18],EAX` 不變。

## 重大翻案

無

## 交出的事項

- 給 param_memmove（或持有者）：`fd2_reorder_party_by_selection` 0x32122、`fd2_pin_required_char_to_party_slot1` 0x32226 的 memmove 長度 0xA00 是整份名冊，可寫成 `ROSTER_CHAR_CAPACITY * RUNTIME_CHAR_SIZE`。
- 給 param_memset（或持有者）：`fd2_play_final_chapter_30_ending` 0x2C45A 的 memset 長度 0x36B00、`fd2_title_attract_and_main_menu` 0x1FA0B 的 memset 長度 0x396C0，與同函式的 malloc 是同一塊緩衝區，可寫成與本紀錄相同的 `SCREEN_PITCH * 700`、`5 * 0x93 * SCREEN_PITCH`。
- 給 rest_rsrc_rsrc 與 rest_life_main（或持有者）：肖像快取長度 0x32A00 的其他三筆 I:00010c2e:0（`fd2_place_spawn_group_and_dump_tmp`）、I:000103be:0（`fd2_load_save_and_init_engine`）、I:00029149:0（`fd2_restore_map_sprite_cache_from_tmp` 0x29149 的 fread 長度）可寫成 `MAP_SPRITE_CACHE_SIZE`；`fd2_load_map_sprites_to_cache` 0x11056 的 fread 長度 0x1A40（I:00011056:0）可寫成 `MAP_SPRITE_FILE_OFFSET_TABLE_SIZE`，0x11035 的 fseek 位移 6（I:00011035:0）是 FDICON.B24 的檔頭長度；`fd2_load_dat_resource` 0x11228 的 fread 長度 8 可寫成 `2 * sizeof(uint32)`。
- 給 rest_dialog_dialog、params_gfx_blitspr（或持有者）：`fd2_play_dialog_open_animation` 五次 `fd2_save_screen_block_to_buffer` 的寬 0x136（0x16707、0x1674D、0x16793、0x167D9、0x1681F）寫 `WIDE_PANEL_WIDTH`，高 0x56（0x16705、0x1674B、0x16791、0x167D7、0x1681D）寫本單位的 `DIALOG_BAND_HEIGHT`（dialog.h `enum dialog_band_geometry`），起點 `列 × 0x140 + 5` 的 `+ 5`（0x166FC，第 5 欄）寫 `WIDE_PANEL_MARGIN`；這與 param_memmove 交給 rest_dialog_dialog 的對話框列帶列數 0x56（0x1989C、0x19949、0x19A8F、0x19C95）寫 `DIALOG_BAND_HEIGHT`、列帶起點的第 5 欄（0x1992A）寫 `WIDE_PANEL_MARGIN` 是同一套名稱。
- 給 rest_gfx_blitspr（或持有者）：`src/gfx/blitspr.c` 兩處 `malloc(width * height + 8)`（`fd2_blit_indexed_sprite_with_alloc` 等）的 8 是 `saved_screen_block_header` 的大小，可寫成 `sizeof(saved_screen_block_header)`（依據 0x4E96F-0x4E992）。同一個版面也決定這幾個函式的參數與回傳：`fd2_blit_indexed_sprite_with_alloc`（0x15E9E）回傳的是以 0x4E96F 寫好檔頭的緩衝區（0x15ED9、0x15EED、0x15F07），`fd2_cleanup_dialog_sprite_buffer`（0x15E71）的第 1 個參數把它原樣交給 0x4E92C 與 free（0x15E84、0x15E90），兩者都宣告成 `saved_screen_block_header *`；`fd2_save_screen_block_to_buffer` 的 `out_buf`（0x4E96F）與 `fd2_restore_screen_block_from_buffer` 的 `saved_block`（0x4E92C）也指向它，可改成 `saved_screen_block_header *`；改簽章不在本單位的套用範圍內。
- 給 rest_gfx_blittile、rest_ui_menu_menufld、rest_spell_spellcin（或持有者）：圖塊指標表的列寬 0x40（`fd2_blit_scaled_tile_map_view` 0x1F651、0x1F6D6，`fd2_open_tactical_overview_zoom` 0x2011F，`fd2_cast_earthquake_spell_with_screen_shake` 0x21649 的 `SHL EAX,6`，以及 src/ 中 `y * 0x40 + x` 的寫法）可寫成 `SCALED_TILE_TABLE_COLS`。
- 給 rest_anim_aniend（或持有者）：`fd2_title_attract_and_main_menu` 的捲動面板段數 5（0x1FA52）與每段列數 0x93（0x1FA3F）若訂名稱，本紀錄 `5 * 0x93 * SCREEN_PITCH` 的兩個字面一併換成那些名稱。

## 套用

src/ 的修改是新增常數、一個 struct 與一行 include，把 malloc 的字面參數換成值相同的常數算式，並把 0x53A18 陣列的元素型別從 `void *` 改成同寬的 struct 指標，不改任何運算；FD2.EXE 預期逐 byte 不變，以 `apply.py gate` 判定（應為 identical）。任何一項使 FD2.EXE 改變時，還原那一項並回報，不自行改寫。函式標頭註解與函式中的其他註解一律不動。行號以本紀錄寫成時的 src/ 為準，已移動時以引號中的原文定位。

**前置條件**：第 11 步用到的 `CHAPTER_EVENT_STATE_SIZE` 由 object2_00053a81 的套用加入 `src/include/field.h`。套用本紀錄時若 field.h 還沒有這個名稱，表示 object2_00053a81 尚未套用，先停下回報，不自行加入。本紀錄與 param_memmove 互不為前置條件：兩者共用的三段定義（第 4、5、6 步）各自寫成「還沒有就插入；已有就確認逐字相同後跳過，不同就停下回報 blocked」，誰先套用都可以。

1. `src/include/battle.h`：在 `enum target_candidate_buffer { ... };` 之後（空一行）加入：

```c
/* Scratch buffers of the AI movement and targeting scans, each malloc'd and
 * freed by the scanning function. The tile position buffers receive the
 * (x, y) byte pairs that fd2_collect_unmarked_tile_positions stores, one per
 * tile left marked by the range fill; the path buffer receives the direction
 * code of each step that fd2_pathfind_to_destination finds. Neither callee
 * checks the size. */
enum ai_scan_buffer {
    AI_USE_RANGE_TILE_POS_BUFFER_SIZE  = 400,   /* bytes: tiles within an item's or a spell's use range, 200 entries */
    AI_MOVE_RANGE_TILE_POS_BUFFER_SIZE = 0x800, /* bytes: tiles within movement range, 1024 entries */
    AI_PATH_BUFFER_SIZE                = 0x20   /* bytes, one direction code per step */
};
```

2. `src/include/gfx.h`：在 `enum font_glyph_geometry { ... };` 之後、`#pragma pack(1)` 之前（前後各空一行）加入：

```c
/* Tile pointer table passed to fd2_blit_scaled_tile_map_view as
 * tile_data_table: entry y * SCALED_TILE_TABLE_COLS + x points to the
 * unpacked image of map tile (x, y) in the battle scene tile sheet
 * (data_fd2_battle_scene_tile_gfx_ptr). The callers malloc
 * SCALED_TILE_TABLE_SIZE bytes and fill only the entries of the map's tiles. */
enum scaled_tile_table_layout {
    SCALED_TILE_TABLE_COLS = 0x40,  /* entries per row */
    SCALED_TILE_TABLE_ROWS = 0x40,
    SCALED_TILE_TABLE_SIZE = SCALED_TILE_TABLE_COLS * SCALED_TILE_TABLE_ROWS * sizeof(uint32)  /* 0x4000 bytes */
};
```

3. `src/include/gfx.h`：在 `ASSERT_SIZE(tile_sheet_header, 6);` 之後（空一行）、`#pragma pack()` 之前加入：

```c
/* Header of a block saved by fd2_save_screen_block_to_buffer and put back by
 * fd2_restore_screen_block_from_buffer. width * height pixel bytes follow,
 * row by row. */
typedef struct {
    uint16 width;    /* +0  pixels per row */
    uint16 height;   /* +2  rows */
    uint32 offset;   /* +4  byte offset of the block's top left pixel in its surface */
} saved_screen_block_header;

ASSERT_OFFSET(saved_screen_block_header, width,  0);
ASSERT_OFFSET(saved_screen_block_header, height, 2);
ASSERT_OFFSET(saved_screen_block_header, offset, 4);
ASSERT_SIZE(saved_screen_block_header, 8);
```

4. （共用定義，與 param_memmove 相同）`src/include/gfx.h`：檔中還沒有 `enum wide_panel_geometry` 時，把下面這一段插在 `/* palette_op of fd2_rle_blit_sprite and fd2_blit_indexed_sprite.` 那段註解之前（段後空一行）；已有時確認逐字相同後跳過，不同就停下回報 blocked。

```c
/* Horizontal extent of the screen-wide panels: WIDE_PANEL_WIDTH bytes per
 * row from column WIDE_PANEL_MARGIN, leaving WIDE_PANEL_MARGIN columns on
 * each side (columns 5..314). Shared by the dialog band and the lower panel
 * of the character status screen. */
enum wide_panel_geometry {
    WIDE_PANEL_MARGIN = 5,                                   /* first column */
    WIDE_PANEL_WIDTH  = SCREEN_WIDTH - 2 * WIDE_PANEL_MARGIN /* 0x136 = 310 bytes per row */
};
```

5. （共用定義，與 param_memmove 相同）`src/include/dialog.h`：檔中還沒有 `#include "gfx.h"` 時，在第 4 行 `#include "common.h"` 的下一行加入 `#include "gfx.h"`；已有就跳過。dialog.h 的新宣告用到 gfx.h 的 `TILE_SIZE`、`WIDE_PANEL_WIDTH` 與第 3 步的 `saved_screen_block_header`。
6. （共用定義，與 param_memmove 相同）`src/include/dialog.h`：檔中還沒有 `enum cross_menu_area_backup_geometry` 時，把下面這一段插在 `/* ---- globals ---- */` 之前（段後空一行）；已有時確認逐字相同後跳過，不同就停下回報 blocked。

```c
/* Backup of the work area around the cursor (fd2_backup_cross_menu_area_to_buffer,
 * fd2_restore_cross_menu_area_from_buffer): the 3 x 3 battle tiles centred on the
 * cursor tile. The backup buffer is CROSS_MENU_AREA_BACKUP_SIZE bytes, rows
 * CROSS_MENU_AREA_BACKUP_WIDTH bytes apart. */
enum cross_menu_area_backup_geometry {
    CROSS_MENU_AREA_BACKUP_WIDTH  = 3 * TILE_SIZE,  /* 0x48 = 72 bytes per row */
    CROSS_MENU_AREA_BACKUP_HEIGHT = 3 * TILE_SIZE,  /* 0x48 = 72 rows */
    CROSS_MENU_AREA_BACKUP_SIZE   = CROSS_MENU_AREA_BACKUP_WIDTH * CROSS_MENU_AREA_BACKUP_HEIGHT  /* 0x1440 bytes */
};
```

7. `src/include/dialog.h`（本單位自己的定義）：在 `enum dialog_frame_layer { ... };` 之後、`/* Talking-portrait mouth animation (fd2_portrait_blink_animation_step). */` 之前（前後各空一行）加入：

```c
/* Dialog band: the WIDE_PANEL_WIDTH x DIALOG_BAND_HEIGHT screen block from
 * column WIDE_PANEL_MARGIN that holds a dialog box (from row 112 at the
 * bottom of the screen, or from row 2 at the top). */
enum dialog_band_geometry {
    DIALOG_BAND_HEIGHT = 0x56  /* 86 rows */
};

/* Size of each of the DIALOG_FRAME_LAYER_COUNT buffers that
 * fd2_play_dialog_open_animation mallocs and fills with
 * fd2_save_screen_block_to_buffer: a saved_screen_block_header followed by
 * the pixels of the dialog band. */
enum dialog_frame_layer_save {
    DIALOG_FRAME_LAYER_SAVE_SIZE = sizeof(saved_screen_block_header)
                                   + WIDE_PANEL_WIDTH * DIALOG_BAND_HEIGHT  /* 0x682C bytes */
};
```

8. `src/include/rsrc.h` 的 `enum map_sprite_cache_layout`：`MAP_SPRITE_CACHE_OFFSET_TABLE_SIZE = ... /* 0x780: also where the sprite data starts */` 那一行的成員值後面加逗號（註解保留在原位），下一行加入 `    MAP_SPRITE_CACHE_SIZE              = 0x32A00  /* bytes malloc'd for the cache; FD2.TMP holds a copy of the whole buffer */`。
9. `src/include/rsrc.h`：在 `enum map_sprite_cache_layout { ... };` 之後（空一行）加入：

```c
/* FDICON.B24: a 6-byte header, then one 4-byte file offset per sprite,
 * MAP_SPRITE_CACHE_SLOT_FRAME_COUNT consecutive sprites per portrait.
 * fd2_load_map_sprites_to_cache reads the whole offset table. */
enum map_sprite_file_layout {
    MAP_SPRITE_FILE_SPRITE_COUNT      = 0x690,  /* 1680 sprites */
    MAP_SPRITE_FILE_OFFSET_TABLE_SIZE = MAP_SPRITE_FILE_SPRITE_COUNT * sizeof(int32)  /* 0x1A40 bytes */
};
```

10. 字面換成常數（每項只改引號中的 malloc 參數，其餘不動）：
   - `src/battle/btl_aisc.c` 第 266 行與第 367 行：`malloc(400)` → `malloc(AI_USE_RANGE_TILE_POS_BUFFER_SIZE)`（`fd2_ai_score_offensive_spell` 0x159D8、`fd2_ai_score_item_use` 0x156CF）。
   - `src/battle/btl_aisc.c` 第 518 行：`malloc(0x800)` → `malloc(AI_MOVE_RANGE_TILE_POS_BUFFER_SIZE)`（0x14305）。第 517 行的 `malloc(0x20)` 不改。
   - `src/battle/btl_aitg.c` 第 438 行：`malloc(0x20)` → `malloc(AI_PATH_BUFFER_SIZE)`（0x14BE9）；第 439 行：`malloc(0x800)` → `malloc(AI_MOVE_RANGE_TILE_POS_BUFFER_SIZE)`（0x14BF9）。
   - `src/ui_menu/menufld.c` 第 493 行：`malloc(0x4000)` → `malloc(SCALED_TILE_TABLE_SIZE)`（0x200DF）。
   - `src/spell/spellcin.c` 第 90 行：`malloc(0x4000)` → `malloc(SCALED_TILE_TABLE_SIZE)`（0x2160B）。
   - `src/dialog/dialog.c` 第 426 行：`malloc(0x682c)` → `malloc(DIALOG_FRAME_LAYER_SAVE_SIZE)`（0x166CF）。
   - `src/dialog/dialog.c` 第 701 行：`malloc(0x1440)` → `malloc(CROSS_MENU_AREA_BACKUP_SIZE)`（0x175CC）。
   - `src/rsrc/rsrc.c` 第 52 行：`malloc(8)` → `malloc(2 * sizeof(uint32))`（0x11205）。
   - `src/rsrc/rsrc.c` 第 156 行：`malloc(0xea00)` → `malloc(BATTLE_VIEW_PITCH * BATTLE_VIEW_HEIGHT)`（0x107DD）。
   - `src/rsrc/rsrc.c` 第 212 行：`malloc(0x1a40)` → `malloc(MAP_SPRITE_FILE_OFFSET_TABLE_SIZE)`（0x11043）；第 213 行的 fread 長度不改。
   - `src/rsrc/rsrc.c` 第 223 行與第 625 行：`malloc(0x32a00)` → `malloc(MAP_SPRITE_CACHE_SIZE)`（0x110A3、0x29136）；第 626 行的 fread 長度與第 471 行的 fwrite 長度不改。
   - `src/life/main.c` 第 108 行：`malloc(0xA00)` → `malloc(ROSTER_CHAR_CAPACITY * RUNTIME_CHAR_SIZE)`（0x25D54）。
   - `src/life/main.c` 第 368 行：`malloc(0x8A3)` → `malloc(sizeof(chapter_battle_setup))`（0x10186）。
   - `src/util/misc.c` 第 293 行與第 380 行：`malloc(0xA00)` → `malloc(ROSTER_CHAR_CAPACITY * RUNTIME_CHAR_SIZE)`（0x32113、0x32215；先以函式名確認兩行分別在 `fd2_reorder_party_by_selection` 與 `fd2_pin_required_char_to_party_slot1`）。
   - `src/anim/anispell.c` 第 64 行：`malloc(0x300)` → `malloc(VGA_DAC_ENTRY_COUNT * sizeof(vga_dac_color))`（0x2045B）。
   - `src/anim/anispell.c` 第 593 行：`malloc(0x2a300)` → `malloc(COMPOSITE_AREA_PITCH * 270)`（0x2A95F）。
   - `src/anim/aniend.c` 第 785 行：`malloc(0x36B00)` → `malloc(SCREEN_PITCH * 700)`（0x2C449）；第 786 行的 memset 長度不改。
   - `src/anim/aniend.c` 第 119 行：`malloc(0x396C0)` → `malloc(5 * 0x93 * SCREEN_PITCH)`（0x1F9FC）；第 120 行的 memset 長度不改。
11. （依前置條件）`src/life/main.c` 第 106 行：`malloc(0x20)` → `malloc(CHAPTER_EVENT_STATE_SIZE)`（0x25D33；同一行的轉型若已被 object2_00053a81 改成 `(uint8 *)`，保留它）。
12. 不改的地方：註解中的 `malloc(...)` 文字（例如 `src/life/main.c` 第 567、730 行、`src/dialog/dialog.c` 第 1289、1307 行）；`src/dialog/dialog.c` 第 433～457 行 `fd2_save_screen_block_to_buffer` 引數中的 `0x136, 0x56` 與起點的 `+ 5`（交給持有者）；其他單位持有的 memmove、memset、fread、fwrite 長度（見「交出的事項」）。
13. 修改的 .c 都只 include `fd2.h`，由它帶入 battle.h、dialog.h、gfx.h、rsrc.h、common.h、field.h。
14. tests/ 不需修改：本設計只新增名稱，沒有改名。套用前以 `grep -rn "saved_screen_block_header\|ai_scan_buffer\|scaled_tile_table_layout\|dialog_band_geometry\|DIALOG_BAND_HEIGHT\|dialog_frame_layer_save\|DIALOG_FRAME_LAYER_SAVE_SIZE\|map_sprite_file_layout\|PORTRAIT_FILE_\|MAP_SPRITE_CACHE_SIZE\|AI_.*_BUFFER_SIZE\|SCALED_TILE_TABLE_" src tests` 確認本單位自己的新名稱沒有撞名（應無結果）；共用定義的名稱（`WIDE_PANEL_*`、`DIALOG_AREA_BACKUP_*`）若已由 param_memmove 加入，只會出現在第 4、6 步所比對的那兩段與它的使用處。
15. `src/include/dialog.h`（設計第 8 項，需要第 3 步的 struct 與第 5 步的 `#include "gfx.h"`）：把 `extern void  *data_fd2_dialog_frame_layer_save_buffer_ptrs[DIALOG_FRAME_LAYER_COUNT];   /* 0x53A18 */` 這一行改成 `extern saved_screen_block_header *data_fd2_dialog_frame_layer_save_buffer_ptrs[DIALOG_FRAME_LAYER_COUNT];   /* 0x53A18 */`。
16. `src/dialog/dialog.c`（設計第 8 項）：
   - 定義 `void *data_fd2_dialog_frame_layer_save_buffer_ptrs[DIALOG_FRAME_LAYER_COUNT];` 改成 `saved_screen_block_header *data_fd2_dialog_frame_layer_save_buffer_ptrs[DIALOG_FRAME_LAYER_COUNT];`。
   - 它上方的區塊註解中 ` * 5-entry array of save-buffer pointers (void *[5], 20 bytes total),` 這一行改成 ` * 5-entry array of save-buffer pointers (saved_screen_block_header *[5], 20 bytes total),`；註解的其他行不動。
   - 函式中的使用處不改：`data_fd2_dialog_frame_layer_save_buffer_ptrs[0] = fd2_blit_indexed_sprite_with_alloc(...)` 與 `data_fd2_dialog_frame_layer_save_buffer_ptrs[i] = malloc(...)` 不需轉型（前者回傳 `saved_screen_block_header *`，0x15F07；後者是 `void *` 的隱式轉換），其餘都已有 `(uint32)` 轉型。編譯若對這兩處出現警告或錯誤，停下回報，不自行加轉型。
17. `rebuild_info/records/data/object2_000539a0.md` 的「## 全域型別」表（依該紀錄「交出的事項」第 6 項）：`| 00053a18 | data_fd2_dialog_frame_layer_save_buffer_ptrs | void *[5] | 000166cf-000166e7, 0001670c, 00016752, 00016853 |` 這一列的型別格 `void *[5]` 改成 `saved_screen_block_header *[5]`，其他格與該紀錄的其他內容不動。

Ghidra 的 enum `ai_scan_buffer`（`/fd2/battle`）、`scaled_tile_table_layout`、`wide_panel_geometry` 與 struct `saved_screen_block_header`（`/fd2/gfx`）、`dialog_band_geometry`、`dialog_frame_layer_save`、`cross_menu_area_backup_geometry`（`/fd2/dialog`）、`map_sprite_file_layout`（`/fd2/rsrc`）由 `ghidra_apply.py` 依 header 建立（共用的兩個 enum 由先套用的單位建立，後套用的確認相同；新建的 enum 取放得下的最小大小）；`map_sprite_cache_layout` 的新成員放不進它現有的 2 byte，由「### 手動」第 1 項加大 enum 後加入；0x53A18 的資料型別由「### 手動」第 2 項改；本單位沒有自己的全域、沒有標籤項目。

### 手動

- Ghidra enum `/fd2/rsrc/map_sprite_cache_layout`：以 MCP 把這個 enum 的大小從 2 byte 改成 4 byte（既有成員 `MAP_SPRITE_CACHE_SLOT_FRAME_COUNT = 12`、`MAP_SPRITE_CACHE_SLOT_CAPACITY = 40`、`MAP_SPRITE_CACHE_OFFSET_TABLE_SIZE = 0x780` 的名稱、值與註解不變），並加入成員 `MAP_SPRITE_CACHE_SIZE = 0x32A00`（成員註解 `bytes malloc'd for the cache; FD2.TMP holds a copy of the whole buffer`，與「套用」第 8 步的 header 註解相同）。這就是 `ghidra_apply.py` 回報做不到、以 `--hand-done` 略過的那一項；做完後以 `get_enum_values` 確認大小為 4 byte、四個成員值正確。這個 enum 沒有被任何欄位、參數或資料項目當作型別（`ghidra_snapshot/data_types.txt` 只有它的定義），加大不影響任何版面；依據 0x110A3、0x29136 的 `PUSH 0x32a00`（imm32）。
- Ghidra 0x53A18 `data_fd2_dialog_frame_layer_save_buffer_ptrs`（設計第 8 項；這個全域在 object2_000539a0 的「全域型別」表，本單位的表沒有它，所以 `ghidra_apply.py` 不會改它）：在 `ghidra_apply.py --hand-done` 真正套用、已建立 `/fd2/gfx/saved_screen_block_header` 之後，以 MCP 把 0x53A18 的資料型別從 `void *[5]` 改成 5 個指向 `/fd2/gfx/saved_screen_block_header` 的 4 byte 指標的陣列（`saved_screen_block_header *[5]`，0x14 byte，與現在同大小、不動 0x53A2C 起的資料項目），標籤 `data_fd2_dialog_frame_layer_save_buffer_ptrs` 不變；再把該位址 plate 第一行中的 `(void *[5], 20 bytes)` 換成 `(saved_screen_block_header *[5], 20 bytes)`，plate 的其他文字不動（data 位址的 plate 以 Java API 寫 PLATE_COMMENT）。做完後以 `list_data_items` 或 `inspect_memory_content` 確認 0x53A18 的型別與長度。依據：000166dc、0004e97f-0004e992、0004e933-0004e946。

## Ghidra 標籤

| 位址 | 標籤 | 處置 | src/ 寫法 | 依據 |
| --- | --- | --- | --- | --- |

## 決定

| 位置 | 值 | 筆數 | src/ 寫法 | 依據 | 說明 |
| --- | --- | --- | --- | --- | --- |
| param:malloc#0 | 0xa00 | 3 | ROSTER_CHAR_CAPACITY * RUNTIME_CHAR_SIZE | 00025d54, 00025d61, 00032113, 00032122, 0003214b, 00032215, 00032226, 0003223a | 名冊緩衝區或它的快照：0x20 筆 runtime_char |
| param:malloc#0 | 0x190 | 2 | AI_USE_RANGE_TILE_POS_BUFFER_SIZE | 000156cf, 00015766, 000159d8, 00015a6c, 00014b62-00014b6a | 使用範圍內的格座標緩衝區，交給 fd2_collect_unmarked_tile_positions，每項 2 byte |
| param:malloc#0 | 0x800 | 2 | AI_MOVE_RANGE_TILE_POS_BUFFER_SIZE | 00014305, 00014360, 00014bf9, 00014d99, 00014b62-00014b6a | 移動範圍內的格座標緩衝區，交給 fd2_collect_unmarked_tile_positions，每項 2 byte |
| param:malloc#0 | 0x4000 | 2 | SCALED_TILE_TABLE_SIZE | 000200df, 0002011f-00020127, 0002160b, 00021649-0002164e, 0001f651, 0001f65d | fd2_blit_scaled_tile_map_view 的圖塊指標表，每列 0x40 項、每項 4 byte |
| param:malloc#0 | 0x32a00 | 2 | MAP_SPRITE_CACHE_SIZE | 000110a3, 000110b0, 00029136, 00029143, 00029149 | 肖像快取緩衝區的長度 |
| param:malloc#0 | 0x8 | 1 | 2 * sizeof(uint32) | 00011205, 00011228, 00011235, 00011237 | DAT 檔位移表的連續兩項 |
| param:malloc#0 | 0x300 | 1 | VGA_DAC_ENTRY_COUNT * sizeof(vga_dac_color) | 0002045b, 0002047f | ANI 解碼器的 256 色調色盤區 |
| param:malloc#0 | 0x8a3 | 1 | sizeof(chapter_battle_setup) | 00010186, 00010193 | 章節戰場設定區塊 |
| param:malloc#0 | 0x1440 | 1 | CROSS_MENU_AREA_BACKUP_SIZE | 000175cc, 000175d9, 00017616, 00017619-00017629, 0001763b | 游標周圍 3 × 3 格的工作區像素備份：CROSS_MENU_AREA_BACKUP_WIDTH × CROSS_MENU_AREA_BACKUP_HEIGHT（0x48 × 0x48） |
| param:malloc#0 | 0x1a40 | 1 | MAP_SPRITE_FILE_OFFSET_TABLE_SIZE | 00011043, 00011056, 0001106a-0001106f | FDICON.B24 的精靈位移表，0x690 項 × 4 byte |
| param:malloc#0 | 0x682c | 1 | DIALOG_FRAME_LAYER_SAVE_SIZE | 000166cf, 000166dc, 00016705, 00016707, 0001985d-0001989f, 0004e97f-0004e992 | 對話框圖層的畫面區塊備份：8 byte 檔頭 + WIDE_PANEL_WIDTH × DIALOG_BAND_HEIGHT（0x136 × 0x56） |
| param:malloc#0 | 0xea00 | 1 | BATTLE_VIEW_PITCH * BATTLE_VIEW_HEIGHT | 000107dd, 000107ea, 00024d48, 00024d67-00024d6e | 0x138 寬、0xC0 列的捲動背景緩衝區 |
| param:malloc#0 | 0x2a300 | 1 | COMPOSITE_AREA_PITCH * 270 | 0002a95f, 0002a96c | 施法演出的合成工作區，列距 0x280、270 列 |
| param:malloc#0 | 0x36b00 | 1 | SCREEN_PITCH * 700 | 0002c449, 0002c4a6, 0002c4c7-0002c4f1 | 結局捲動文字工作區，列距 0x140、700 列 |
| param:malloc#0 | 0x396c0 | 1 | ATTRACT_SCROLL_SEGMENT_COUNT * ATTRACT_SCROLL_SEGMENT_ROWS * SCREEN_PITCH | 0001f9fc, 0001fa39, 0001fa3f, 0001fa52 | 標題捲動面板，5 段各 0x93 列、列距 0x140 |

## 個別決定

| key | src/ 寫法 | 說明 |
| --- | --- | --- |
| I:000142f7:0 | 0x20 | 從未使用的配置（只在 0x145AB 釋放），保留字面 |
| I:00014be9:0 | AI_PATH_BUFFER_SIZE | fd2_pathfind_to_destination 的路徑方向碼輸出緩衝區（0x14C2C、0x14C71） |
| I:00025d33:0 | CHAPTER_EVENT_STATE_SIZE | 格事件旗標緩衝區，存進 0x53AD5（0x25D3D） |

## 紀錄對應

| key | src/ 寫法 | 說明 |
| --- | --- | --- |
| I:00010186:0 | sizeof(chapter_battle_setup) | 章節戰場設定區塊 |
| I:000107dd:0 | BATTLE_VIEW_PITCH * BATTLE_VIEW_HEIGHT | 0x138 寬、0xC0 列的捲動背景緩衝區 |
| I:00011043:0 | MAP_SPRITE_FILE_OFFSET_TABLE_SIZE | FDICON.B24 的精靈位移表，0x690 項 × 4 byte |
| I:000110a3:0 | MAP_SPRITE_CACHE_SIZE | 肖像快取緩衝區的長度 |
| I:00011205:0 | 2 * sizeof(uint32) | DAT 檔位移表的連續兩項 |
| I:000142f7:0 | 0x20 | 從未使用的配置（只在 0x145AB 釋放），保留字面 |
| I:00014305:0 | AI_MOVE_RANGE_TILE_POS_BUFFER_SIZE | 移動範圍內的格座標緩衝區，交給 fd2_collect_unmarked_tile_positions，每項 2 byte |
| I:00014be9:0 | AI_PATH_BUFFER_SIZE | fd2_pathfind_to_destination 的路徑方向碼輸出緩衝區（0x14C2C、0x14C71） |
| I:00014bf9:0 | AI_MOVE_RANGE_TILE_POS_BUFFER_SIZE | 移動範圍內的格座標緩衝區，交給 fd2_collect_unmarked_tile_positions，每項 2 byte |
| I:000156cf:0 | AI_USE_RANGE_TILE_POS_BUFFER_SIZE | 使用範圍內的格座標緩衝區，交給 fd2_collect_unmarked_tile_positions，每項 2 byte |
| I:000159d8:0 | AI_USE_RANGE_TILE_POS_BUFFER_SIZE | 使用範圍內的格座標緩衝區，交給 fd2_collect_unmarked_tile_positions，每項 2 byte |
| I:000166cf:0 | DIALOG_FRAME_LAYER_SAVE_SIZE | 對話框圖層的畫面區塊備份：8 byte 檔頭 + WIDE_PANEL_WIDTH × DIALOG_BAND_HEIGHT（0x136 × 0x56） |
| I:000175cc:0 | CROSS_MENU_AREA_BACKUP_SIZE | 游標周圍 3 × 3 格的工作區像素備份：CROSS_MENU_AREA_BACKUP_WIDTH × CROSS_MENU_AREA_BACKUP_HEIGHT（0x48 × 0x48） |
| I:0001f9fc:0 | ATTRACT_SCROLL_SEGMENT_COUNT * ATTRACT_SCROLL_SEGMENT_ROWS * SCREEN_PITCH | 標題捲動面板，5 段各 0x93 列、列距 0x140 |
| I:000200df:0 | SCALED_TILE_TABLE_SIZE | fd2_blit_scaled_tile_map_view 的圖塊指標表，每列 0x40 項、每項 4 byte |
| I:0002045b:0 | VGA_DAC_ENTRY_COUNT * sizeof(vga_dac_color) | ANI 解碼器的 256 色調色盤區 |
| I:0002160b:0 | SCALED_TILE_TABLE_SIZE | fd2_blit_scaled_tile_map_view 的圖塊指標表，每列 0x40 項、每項 4 byte |
| I:00025d33:0 | CHAPTER_EVENT_STATE_SIZE | 格事件旗標緩衝區，存進 0x53AD5（0x25D3D） |
| I:00025d54:0 | ROSTER_CHAR_CAPACITY * RUNTIME_CHAR_SIZE | 名冊緩衝區或它的快照：0x20 筆 runtime_char |
| I:00029136:0 | MAP_SPRITE_CACHE_SIZE | 肖像快取緩衝區的長度 |
| I:0002a95f:0 | COMPOSITE_AREA_PITCH * 270 | 施法演出的合成工作區，列距 0x280、270 列 |
| I:0002c449:0 | SCREEN_PITCH * 700 | 結局捲動文字工作區，列距 0x140、700 列 |
| I:00032113:0 | ROSTER_CHAR_CAPACITY * RUNTIME_CHAR_SIZE | 名冊緩衝區或它的快照：0x20 筆 runtime_char |
| I:00032215:0 | ROSTER_CHAR_CAPACITY * RUNTIME_CHAR_SIZE | 名冊緩衝區或它的快照：0x20 筆 runtime_char |
