# tests/func_io — 手寫組語 C 版輸入輸出差分的驗收規格

`tools/func_io/` 的驗收輸入：以真實輸入比較手寫組語函式（[規劃票 20](../../.scratch/src-ghidra-refine/issues/20-handwritten-asm-alignment-prototype.md)第 5、7 節試做的函式與存檔加解密）的 C 版、組語版與原版的可觀察結果。C 版是 src/ 加 `-DFD2_PORTABLE_C` 的建置（`c` 邊）；組語版是 `tools/src_ghidra_refine/proto_asmalign_build.py asm` 從目前的 src/ 產生的試做組語版，src/ 已有組語版的函式另以正式建置（`rebuild` 邊）比對。規格寫法見 `tools/func_io/spec.md`，結果的讀法見 `tools/func_io/compare.md`。

這裡也是改動 src/ 後手寫組語函式 C 版的關卡規格（`rebuild_info/verification.md`「改動 src/ 後的驗證關卡」第 5 項）。

| 檔案 | 案例 | 函式 |
| --- | --- | --- |
| `battle_frame_blits.md` | 原版 CH02 顯示移動範圍時一格 `fd2_composite_battle_frame(0)` 的每個不同呼叫，精靈另跑剪影與半透明兩種模式 | `fd2_tile_blit_24x24_passthrough`、`fd2_tile_blit_24x24_remap`、`fd2_rle_blit_sprite` |
| `ani_decode.md` | ANI.DAT 9 段動畫，每段一個案例、逐格解碼 | `fd2_ani_decoder_set_target_buffer`、`fd2_ani_decoder_decode_frame_bytes` 與它分派的區塊處理函式 |
| `save_compute_checksum.md` | 30 份戰場起點存檔與 `fd2_game_files/FD2.SAV` | `fd2_save_compute_checksum` |
| `save_crypt_buffer.md` | 同上 31 份存檔，各解密一次、再加密解出的明文一次 | `fd2_save_crypt_buffer` |
| `apply_palette_remap_run.md` | 施法特效用的 10 張換色表各換戰場畫面的一列，另換一個像素 | `fd2_apply_palette_remap_run` |
| `dialog_pixel_blits.md` | 補拍快照 `tests/timing/snap/battle_march_prompt.md` 中的死亡動畫 12 格、兩張狀態面板、已載入肖像的四格（正向與鏡像各一次），共 22 個 | `fd2_blit_sprite_with_decoded_pixels`、`fd2_dialog_sprite_blit_normal`、`fd2_dialog_sprite_blit_mirrored`，以及它們逐像素呼叫的 `fd2_decode_dialog_pixel_byte` |
| `movement_range_floodfill.md` | CH02 顯示移動範圍快照中的 tile map、圖塊屬性表與移動消耗表，九組起點、消耗列與步數 | `fd2_init_movement_range_floodfill`，以及它展開時呼叫的 `fd2_flood_fill_movement_range_recursive`、`fd2_flood_fill_neighbor_step` |
| `rle_blit_with_palette_remap.md` | BG.DAT 五張、TAI.DAT 五張真實圖像，各配一張 CH02 待命快照中的換色表，畫進清零的緩衝區 | `fd2_rle_blit_with_palette_remap` |
| `rle_blit_sprite.md` | BG.DAT 五張、TAI.DAT 五張真實圖像，各以原色、剪影、疊色三種模式畫進清零的緩衝區，共 30 個 | `fd2_rle_blit_sprite` |
| `tile_blit_24x24_remap.md` | CH08 待命快照中的圖塊表 7 的 4 個圖塊，各配一張換色表，畫進清零的緩衝區 | `fd2_tile_blit_24x24_remap` |
| `advance_rng_state.md` | CH02 顯示移動範圍快照中的種子，一個案例連續呼叫 32 次 | `fd2_advance_rng_state` |
| `attack_anim_pattern.md` | CH01 待命快照，武器的七種道具種類各呼叫一次 | `fd2_get_attack_anim_pattern_for_weapon` |
| `spell_learning_entry.md` | CH01 待命快照，成長表實際出現的 20 個法術學習表索引各呼叫一次 | `fd2_get_spell_learning_entry` |
| `char_growth_entry.md` | CH01 待命快照，五個形態編號（0、5、0x1F、0x20、0x43）各呼叫一次 | `fd2_get_char_growth_entry` |
| `class_promotion.md` | CH01 待命快照，轉職實際會用到的七個目標形態各呼叫一次 | `fd2_get_class_promotion_data_entry` |
| `char_base_entry.md` | CH01 待命快照，角色基礎表的五個 char_id 各呼叫一次 | `fd2_get_char_base_entry` |
| `movement_cost_table_for_job.md` | CH01 待命快照，移動消耗表的五個職業編號各呼叫一次 | `fd2_get_movement_cost_table_for_job` |
| `enemy_data_entry.md` | CH01 待命快照，敵方資料表的全部 68 個索引各呼叫一次 | `fd2_get_enemy_data_entry` |
| `item_effect_entry.md` | CH01 待命快照，道具效果表的全部 215 個道具編號各呼叫一次 | `fd2_get_item_effect_entry` |
| `chapter_intro_metadata_entry.md` | CH01 待命快照，`CH02`、`CH06`、`CH14`、`CH23`、`CH27` 各呼叫一次 | `fd2_get_chapter_intro_metadata_entry` |
| `job_allowed_items_entry.md` | CH01 待命快照，職業可裝備道具表的五個職業編號（0、1、0x0E、0x0F、0x1C）各呼叫一次 | `fd2_get_job_allowed_items_table_entry` |
| `spell_effect_entry.md` | CH01 待命快照，法術效果表的全部 36 個法術編號各呼叫一次 | `fd2_get_spell_effect_entry` |
| `cutscene_event_script.md` | CH01 待命快照，過場事件 0、10、24、84、105 各呼叫一次 | `fd2_get_cutscene_event_script` |
| `blit_glyph_1bpp_with_outline.md` | CH02 待命快照中的字模表，19 個字形與背景色的組合（與計數規格相同），畫進清零的緩衝區 | `fd2_blit_glyph_1bpp_with_outline` |
| `pathfind_to_destination.md` | CH02 顯示移動範圍快照中的 tile map、圖塊屬性表與移動消耗表，十組起點、目的地、消耗列、步數與模式 | `fd2_pathfind_to_destination`，以及它展開時呼叫的 `fd2_pathfind_recursive_with_direction`、`fd2_pathfind_neighbor_step_with_tiebreak`、`fd2_pathfind_record_destination_xy`、`fd2_pathfind_count_unique_directions`、`fd2_pathfind_check_destination_save_path` |
| `battle_reset_tile_transient_state.md` | CH02 顯示移動範圍快照中帶標記的 tile map，清除一次與連續清除兩次 | `fd2_battle_reset_tile_transient_state` |
| `tile_blit_24x24_with_remap_table.md` | CH27 待命快照中圖塊表的 7 張蓋住角色的圖塊圖像，各配一張同一快照中的換色表，畫進清零的緩衝區 | `fd2_tile_blit_24x24_with_remap_table` |
| `tile_blit_24x24_with_dialog_bg_fill.md` | FDICON.B24 中 9 張頭像快取會用到的角色圖示（頭像的第 0～2 張），畫進清零的緩衝區（CH01 待命快照） | `fd2_tile_blit_24x24_with_dialog_bg_fill` |
| `stride_sprite_blit.md` | CH02 待命快照中對話框精靈表的九張圖畫到快照的戰場畫面上，列距 0x1C8 與 0x140，另一個列距的高 16 位元不為 0 的案例，共 10 個 | `fd2_blit_sprite_with_stride_setup`，以及它呼叫的 `fd2_blit_sprite_with_stride_loop` |
| `raw_sprite_blit.md` | CH02 待命快照中介面精靈表的十張圖（與計數規格相同）畫到快照的戰場畫面上，列距 0x1C8 與 0x140 | `fd2_blit_sprite_raw_with_header` |
| `blit_sprite_scaled_with_skip.md` | CH02 待命快照中介面精靈表的八張圖與頭像精靈表一張四角透明的圖，以 15 組放大、縮小、原尺寸與兩軸不同比例的寬高畫到快照的戰場畫面上，列距 0x140 與 0x1C8（原版沒有呼叫者，沒有計數規格） | `fd2_blit_sprite_scaled_with_skip` |
| `screen_block_save.md` | CH02 待命快照的戰場畫面，存下遊戲的三種區塊尺寸，另一個寬高的高 16 位元不為 0、位移進位捨去的案例，共 4 個 | `fd2_save_screen_block_to_buffer`，以及它呼叫的 `fd2_save_block_loop` |
| `tile_blit_24x24_with_tint_offset.md` | FDICON.B24 六張真實精靈，色帶起點與旋轉量取呼叫者會傳的值，畫進清零的緩衝區 | `fd2_tile_blit_24x24_with_tint_offset` |
| `tile_blit_24x24_solid_color.md` | FDICON.B24 的六張真實精靈（與計數規格相同），列距 0x1C8 與 0x140，畫進清零的緩衝區 | `fd2_tile_blit_24x24_solid_color` |
| `tile_blit_24x24_dimmed_grayscale.md` | FDICON.B24 六張真實精靈，列距取兩個呼叫者傳的 0x1C8 與 0x140，畫進清零的緩衝區 | `fd2_tile_blit_24x24_dimmed_grayscale` |
| `tile_blit_24x24_passthrough.md` | FDICON.B24 六張真實精靈與三種列距共 8 個案例，畫在 CH02 待命快照的戰場畫面上 | `fd2_tile_blit_24x24_passthrough` |
| `read_bios_midnight_tick.md` | CH01 顯示移動範圍快照，以 `bda` 依序寫入快照的 tick、低 16 位元 0xFFFF、進位到高 16 位元、歸零前最後一個值，各呼叫一次（快照的值連呼兩次） | `fd2_read_bios_midnight_tick` |
| `clear_keyboard_buffer.md` | CH01 待命快照中 BIOS 資料區的 head、tail，一個案例連續呼叫 2 次 | `fd2_clear_keyboard_buffer` |
| `clear_keyboard_buffer.md` | BIOS 資料區的 head、tail 以 `bda` 給三組真實值（有待讀按鍵、tail 已繞回、空），各連續呼叫 2 次 | `fd2_clear_keyboard_buffer` |
| `screen_block_restore.md` | CH02 待命快照的戰場畫面，以 `fd2_save_screen_block_to_buffer` 存下遊戲的三種區塊尺寸後還原到另一塊快照畫面上，另一個檔頭位移與列距都不同的案例，共 4 個 | `fd2_restore_screen_block_from_buffer`，以及它呼叫的 `fd2_restore_block_loop` |
| `palette_cycle_anim.md` | CH01 待命快照，以 `bda` 與 `set` 把 tick、上一次的 tick、畫格索引寫成 7 組真實值（差 0、1、2 與 5，16 位元進位後差 2 與差 1，午夜歸零），每組一個案例，前進的案例比對 64 次 `OUT` | `fd2_update_palette_cycle_anim` |
| `blit_battle_view_mosaic.md` | CH02 待命快照中的工作區當來源，呼叫者會傳的全部 17 個方塊邊長（1～0x11），畫進清零的緩衝區 | `fd2_blit_battle_view_mosaic` |
| `per_row_offset_blit.md` | CH10 待命快照中的靜態背景複製到同一快照的動畫背景緩衝區上，起始索引 0、1、7、15，共 4 個 | `fd2_blit_buffer_with_per_row_offset` |

## 規格的寫法

改成兩份實作的每個處理單位在這裡有一份規格（一組函式一份，檔名與 `tests/timing/` 中同一個單位的規格相同），並在上表加一列。格式見 `tools/func_io/spec.md`「規格」。輸入與計數規格同一來源：遊戲的真實資料，每一條路徑都要涵蓋（`tests/timing/_index.md`「手寫組語函式的規格」）。

- **案例**：畫格中被呼叫很多次的函式用 `log`、`from` 取原版一格的每個不同呼叫，真實資料只走到一部分模式時以 `vary` 補上其餘模式；其他函式以 `case` 寫出緩衝區與呼叫。
- **每個指標參數的處理**由判斷者依 asm 決定並寫在正文：只讀的來源複製（`copy:長度`、`buf N snap`、`buf N file`），長度是上限，不夠時案例會因為讀到沒有提供的 byte 而失敗；函式會讀回的目的區是輸入（`zero`，或從快照複製原有的畫面）；只寫的目的區用 `zero`。
- **BIOS 資料區的輸入**：函式以絕對位址讀 BIOS 資料區（`0x400`～`0x4FF`，例如 tick 的 `0x46C`、鍵盤緩衝區指標的 `0x41A`）時，快照中的值隨拍攝時刻而定、兩邊不同，由案例以 `bda 位址 byte...` 寫入；值取遊戲執行中會出現的真實值，正文寫明取自哪裡（例如原版快照中該位址的值）與涵蓋哪些情形（例如 16 位元的進位、最高位元為 1）。函式寫進這個區域的結果由工具以位址與值比對，不必另外宣告。
- **由計時器推進的遊戲全域**：函式的路徑取決於兩邊快照不會相同的遊戲全域時（例如色盤循環的畫格索引與上一次的 tick），由案例以 `set 名稱[+位移] byte...` 寫成同一組值，每一條路徑一個案例；值取遊戲執行中會出現的真實值，正文依 asm 寫明每個值讓函式走哪一條路徑。只用在兩邊快照本來就不會相同的狀態；兩邊應該相同的遊戲資料不寫，留給工具的 live-in 檢查。
- **寫 I/O 埠的函式**：`OUT` 送出的埠、寬度與值由工具依序比對，不必另外宣告；正文寫明每條路徑預期送出幾次。函式有 `IN` 時無法以這個工具驗收（案例會停下）。
- **`returns`**：每個被呼叫的函式一行。沒有回傳值的函式寫 `void`（C 版結束時留在 EAX 的值與原版不同）；回傳值不到 32 位元時寫 `16` 或 `8`；回傳指標的函式（例如回傳表中某一筆位址的查表函式）寫 `pointer`：各邊的表位址不同，工具改比「名稱加位移」的記號。
- **`same`**：回傳的指標或表中的指標指向的資料，在原版與 src/ 的名稱不同時（原版逐段有標籤、src/ 是一個陣列或檔案層級的 static），兩邊的記號對不起來：以 `same 記號 長度 原版名稱[+位移] 重建版名稱[+位移]` 宣告整段是同一份資料，長度取 src/ 宣告的大小，正文寫明兩邊各是什麼；工具會逐 byte 核對。
- **`global`、`pointer`**：函式寫入的遊戲全域由工具依名稱比對；要另外讀出比對的全域以 `global` 列出，內容是指標的表以 `pointer` 宣告。
- **經暫存器傳遞的成員**：C 版與原版的介面不同，不能以同一組輸入單獨呼叫，由經堆疊收參數的呼叫者的案例涵蓋；正文寫明它的結果落在哪些被比對的輸出（緩衝區內容、遊戲全域）。
- 原版改寫而不保存的暫存器已由原型的 `modify` 宣告處理，不必在規格中另外寫。

樣板（實際的規格中，三個反引號寫在行首）：

    # <主題>

    <函式>（`src/<檔>`）<做什麼>。<輸入取自哪張快照或哪些檔案，都是遊戲的真實資料>

    <每個緩衝區是什麼、長度怎麼定；每個案例涵蓋哪一條路徑>

    <經暫存器傳遞的成員由哪些案例涵蓋；每個函式的回傳值怎麼比>

    ```funcio
    snapshot range 2
    returns <函式> void
    case <名稱>
    buf 0 snap <長度> <運算式>
    buf 1 zero
    call <函式> buf1 buf0 <數值>
    ```

實例：`from` 與 `vary` 的 `battle_frame_blits.md`；輸入來自檔案的 `save_compute_checksum.md`；從補拍快照出發的 `dialog_pixel_blits.md`；涵蓋經暫存器傳遞的成員與遊戲全域的 `movement_range_floodfill.md`。

執行：

```
python tools/func_io/func_io.py snap --sides orig,c --chapters 2
python tools/func_io/func_io.py run tests/func_io/battle_frame_blits.md --sides orig,c
```
