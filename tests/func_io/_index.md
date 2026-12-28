# tests/func_io — 手寫組語 C 版輸入輸出差分的驗收規格

`tools/func_io/func_io.py run` 的輸入：手寫組語函式的可攜 C 版（src/ 加 `-DFD2_PORTABLE_C` 的建置，`c` 邊）與原版吃相同的真實輸入，比較可觀察的結果。它們是改動 src/ 後手寫組語函式 C 版的關卡規格，什麼時候要跑見 [`rebuild_info/verification.md`](../../rebuild_info/verification.md)「改動 src/ 後的驗證關卡」。同一份規格也能用正式建置（`rebuild` 邊）比較組語版。規格的語法見 [`tools/func_io/spec.md`](../../tools/func_io/spec.md)，結果的讀法見 [`tools/func_io/compare.md`](../../tools/func_io/compare.md)。

每份規格的輸入、緩衝區與案例涵蓋的路徑寫在它自己的正文。「起始快照」是執行規格之前要拍好的快照：章與狀態以 `func_io.py snap` 拍，「補拍」的另以 `tools/state_snap/state_snap.py take` 拍。

| 檔案 | 起始快照 | 涵蓋的函式 |
| --- | --- | --- |
| `battle_frame_blits.md` | CH02顯示移動範圍 | `fd2_tile_blit_24x24_passthrough`、`fd2_tile_blit_24x24_remap`、`fd2_rle_blit_sprite` |
| `ani_decode.md` | CH02顯示移動範圍 | `fd2_ani_decoder_set_target_buffer`、`fd2_ani_decoder_decode_frame_bytes` 與會被執行到的 6 個區塊處理函式 |
| `save_compute_checksum.md` | CH02顯示移動範圍 | `fd2_save_compute_checksum` |
| `save_crypt_buffer.md` | CH02顯示移動範圍 | `fd2_save_crypt_buffer` |
| `apply_palette_remap_run.md` | CH02顯示移動範圍 | `fd2_apply_palette_remap_run` |
| `dialog_pixel_blits.md` | 補拍 `tests/timing/snap/battle_march_prompt.md` | `fd2_blit_sprite_with_decoded_pixels`、`fd2_dialog_sprite_blit_normal`、`fd2_dialog_sprite_blit_mirrored`、`fd2_decode_dialog_pixel_byte` |
| `movement_range_floodfill.md` | CH02顯示移動範圍 | `fd2_init_movement_range_floodfill`、`fd2_flood_fill_movement_range_recursive`、`fd2_flood_fill_neighbor_step` |
| `rle_blit_with_palette_remap.md` | CH02待命 | `fd2_rle_blit_with_palette_remap` |
| `rle_blit_sprite.md` | CH02待命 | `fd2_rle_blit_sprite` |
| `tile_blit_24x24_remap.md` | CH26待命 | `fd2_tile_blit_24x24_remap` |
| `advance_rng_state.md` | CH02顯示移動範圍 | `fd2_advance_rng_state` |
| `attack_anim_pattern.md` | CH01待命 | `fd2_get_attack_anim_pattern_for_weapon` |
| `spell_learning_entry.md` | CH01待命 | `fd2_get_spell_learning_entry` |
| `char_growth_entry.md` | CH01待命 | `fd2_get_char_growth_entry` |
| `class_promotion.md` | CH01待命 | `fd2_get_class_promotion_data_entry` |
| `char_base_entry.md` | CH01待命 | `fd2_get_char_base_entry` |
| `movement_cost_table_for_job.md` | CH01待命 | `fd2_get_movement_cost_table_for_job` |
| `enemy_data_entry.md` | CH01待命 | `fd2_get_enemy_data_entry` |
| `item_effect_entry.md` | CH01待命 | `fd2_get_item_effect_entry` |
| `chapter_town_metadata_entry.md` | CH01待命 | `fd2_get_chapter_town_metadata_entry` |
| `job_allowed_items_entry.md` | CH01待命 | `fd2_get_job_allowed_items_table_entry` |
| `spell_effect_entry.md` | CH01待命 | `fd2_get_spell_effect_entry` |
| `cutscene_event_script.md` | CH01待命 | `fd2_get_cutscene_event_script` |
| `blit_glyph_1bpp_with_outline.md` | CH02待命 | `fd2_blit_glyph_1bpp_with_outline` |
| `pathfind_to_destination.md` | CH02顯示移動範圍 | `fd2_pathfind_to_destination`、`fd2_pathfind_recursive_with_direction`、`fd2_pathfind_neighbor_step_with_tiebreak`、`fd2_pathfind_record_destination_xy`、`fd2_pathfind_count_unique_directions`、`fd2_pathfind_check_destination_save_path` |
| `battle_reset_tile_transient_state.md` | CH02顯示移動範圍 | `fd2_battle_reset_tile_transient_state` |
| `tile_blit_24x24_with_remap_table.md` | CH27待命 | `fd2_tile_blit_24x24_with_remap_table` |
| `tile_blit_24x24_with_dialog_bg_fill.md` | CH01待命 | `fd2_tile_blit_24x24_with_dialog_bg_fill` |
| `stride_sprite_blit.md` | CH02待命 | `fd2_blit_sprite_with_stride_setup`、`fd2_blit_sprite_with_stride_loop` |
| `raw_sprite_blit.md` | CH02待命 | `fd2_blit_sprite_raw_with_header` |
| `blit_sprite_scaled_with_skip.md` | CH02待命 | `fd2_blit_sprite_scaled_with_skip` |
| `screen_block_save.md` | CH02待命 | `fd2_save_screen_block_to_buffer`、`fd2_save_block_loop` |
| `tile_blit_24x24_with_tint_offset.md` | CH02待命 | `fd2_tile_blit_24x24_with_tint_offset` |
| `tile_blit_24x24_solid_color.md` | CH02待命 | `fd2_tile_blit_24x24_solid_color` |
| `tile_blit_24x24_dimmed_grayscale.md` | CH02待命 | `fd2_tile_blit_24x24_dimmed_grayscale` |
| `tile_blit_24x24_passthrough.md` | CH26待命 | `fd2_tile_blit_24x24_passthrough` |
| `read_bios_midnight_tick.md` | CH01顯示移動範圍 | `fd2_read_bios_midnight_tick` |
| `clear_keyboard_buffer.md` | CH01待命 | `fd2_clear_keyboard_buffer` |
| `screen_block_restore.md` | CH02待命 | `fd2_restore_screen_block_from_buffer`、`fd2_restore_block_loop` |
| `palette_cycle_anim.md` | CH01待命 | `fd2_update_palette_cycle_anim` |
| `blit_battle_view_mosaic.md` | CH02待命 | `fd2_blit_battle_view_mosaic` |
| `per_row_offset_blit.md` | CH10待命 | `fd2_blit_buffer_with_per_row_offset` |

## 規格的寫法

改成兩份實作的每個處理單位在這裡有一份規格（一組函式一份，`tests/timing/` 中有同一個單位的規格時檔名相同），並在上表加一列。輸入與計數規格同一來源：遊戲的真實資料，每一條路徑都要涵蓋（[`tests/timing/_index.md`](../timing/_index.md#手寫組語函式的規格)「手寫組語函式的規格」）。原版執行不到的函式可以沒有規格，下列三個就沒有：`fd2_noop_ret_pad`、`fd2_get_password_answer_entry` 沒有任何引用，`fd2_blit_palette_remap_with_sprite_mask` 唯一的呼叫者 `fd2_animate_radial_scatter_rising_sprites`（呼叫點 0x21D0D）沒有任何引用。

- **案例**：畫格中被呼叫很多次的函式用 `log`、`from` 取原版一格的每個不同呼叫，真實資料只走到一部分模式時以 `vary` 補上其餘模式；其他函式以 `case` 寫出緩衝區與呼叫。
- **每個指標參數的處理**由判斷者依 asm 決定並寫在正文：
  - 只讀的來源用複製的（`copy:長度`、`buf N snap`、`buf N file`，DAT 資源檔中的一筆用 `dat`）。`copy` 與 `snap` 的長度是上限，不夠時案例會因為讀到沒有提供的 byte 而失敗。
  - 函式會讀回的目的區是輸入，用 `zero`，或從快照複製原有的畫面。
  - 只寫的目的區用 `zero`；函式會略過一部分像素、而清零的底看不出有沒有寫時（例如寫進去的值本身可能是 0），改從快照複製真實的畫面。
  - 內容由同一案例的前一個呼叫、`dat` 或 `ani` 寫入的緩衝區用 `empty`。
- **BIOS 資料區的輸入**：函式以絕對位址讀 BIOS 資料區（`0x400`～`0x4FF`，例如 tick 的 `0x46C`、鍵盤緩衝區指標的 `0x41A`）時，快照中的值隨拍攝時刻而定、兩邊不同，由案例以 `bda 位址 byte...` 寫入；值取遊戲執行中會出現的真實值，正文寫明取自哪裡（例如原版快照中該位址的值）與涵蓋哪些情形（例如 16 位元的進位、最高位元為 1）。函式寫進這個區域的結果由工具以位址與值比對，不必另外宣告。
- **由計時器推進的遊戲全域**：函式的路徑取決於兩邊快照不會相同的遊戲全域時（例如色盤循環的畫格索引與上一次的 tick），由案例以 `set 名稱[+位移] byte...` 寫成同一組值，每一條路徑一個案例；值取遊戲執行中會出現的真實值，正文依 asm 寫明每個值讓函式走哪一條路徑。兩邊應該相同的遊戲資料不寫，留給工具的輸入檢查。
- **前一個呼叫已寫好的遊戲全域**：同一案例中前後兩個呼叫會把同一個全域寫成相同的值時，後一個漏寫也看不出來；在兩個呼叫之間以 `set` 改成別的值，正文寫明取自遊戲的哪個時候（例如 `screen_block_restore.md`）。
- **寫 I/O 埠的函式**：`OUT` 送出的埠、寬度與值由工具依序比對，不必另外宣告；正文寫明每條路徑預期送出幾次。函式會執行到 `IN` 或 `INT` 時無法以這個工具驗收（案例會停在那裡並失敗）。
- **`returns`**：每個被呼叫的函式一行。沒有回傳值的函式寫 `void`（C 版結束時留在 EAX 的值可能與原版不同）；回傳值不到 32 位元時寫 `16` 或 `8`；回傳指標的函式（例如回傳表中某一筆位址的查表函式）寫 `pointer`：各邊的表位址不同，工具改比「名稱加位移」的記號。
- **`same`**：回傳的指標或表中的指標指向的資料，在原版與 src/ 的名稱不同時（原版逐段有標籤、src/ 是一個陣列或檔案層級的 static），兩邊的記號對不起來：以 `same 記號 長度 原版名稱[+位移] 重建版名稱[+位移]` 宣告整段是同一份資料，長度取 src/ 宣告的大小，正文寫明兩邊各是什麼；工具會逐 byte 核對。
- **`global`、`pointer`**：函式寫入的遊戲全域由工具依名稱比對；要另外讀出比對的全域以 `global` 列出，內容是指標的表以 `pointer` 宣告。
- **經暫存器傳遞的成員**：C 版與原版的介面不同，不能以同一組輸入單獨呼叫，由經堆疊收參數的呼叫者的案例涵蓋；正文寫明它的結果落在哪些被比對的輸出（緩衝區內容、遊戲全域）。
- 原型以 `#pragma aux … modify` 列出的暫存器，工具對 C 編譯的函式不比對，不必在規格中另外寫。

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

實例：`from` 與 `vary` 的 `battle_frame_blits.md`；輸入來自檔案的 `save_compute_checksum.md`；從補拍快照出發的 `dialog_pixel_blits.md`；涵蓋經暫存器傳遞的成員與遊戲全域的 `movement_range_floodfill.md`；以 `bda`、`set` 寫入狀態的 `palette_cycle_anim.md`；宣告 `same` 的 `cutscene_event_script.md`。

執行的例子（`--chapters` 給規格用到的章；從補拍快照出發的規格另外要先執行 `python tools/state_snap/state_snap.py take <補拍規格> --sides orig,c`）：

```
python tools/func_io/func_io.py snap --sides orig,c --chapters 2
python tools/func_io/func_io.py run tests/func_io/battle_frame_blits.md --sides orig,c
```
