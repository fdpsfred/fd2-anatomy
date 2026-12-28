# tests/func_io/_index.md

判斷者：agent
commit：6ed2eb56c

## L3-3 1:d8af55a5345c

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 規格是 `func_io.py run` 的輸入，比較可攜 C 版與原版的可觀察結果 | repo tools/func_io/func_io.py；repo tools/timing/timing.py；repo tests/asm_align/functions.tsv | 修改 | 原寫輸入是「規劃票 20 第 5、7 節試做的函式與存檔加解密」，並連到規劃票；現在涵蓋的是 src/ 有兩份實作的手寫組語函式，票的編號也不留在正文 |
| `c` 邊是加 `-DFD2_PORTABLE_C` 的建置，`rebuild` 邊是正式建置、手寫組語函式是組語版 | repo tools/timing/timing.py；repo tests/asm_align/functions.tsv | 修改 | 原寫組語版由試做腳本 `proto_asmalign_build.py asm` 產生，src/ 已有組語版的才用正式建置；規格涵蓋的函式在 src/ 全部已有組語版，試做建置只剩 `test_func_io.py` 使用 |
| 什麼時候要跑、語法與結果的讀法在哪一份 | repo rebuild_info/verification.md；repo tools/func_io/spec.md；repo tools/func_io/compare.md | 修改 | 純文字路徑改成 Markdown 連結；原來兩段合成一段，拿掉會變動的項次 |

## L5-5 1:3fcc692e6db4

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 輸入與路徑寫在各規格；章與狀態以 `func_io.py snap` 拍，補拍的以 `state_snap.py take` 拍 | repo tools/func_io/spec.md；repo tools/state_snap/state_snap.py；repo tools/func_io/func_io.py | 修改 | 新增：表格改成「起始快照」欄後需要的說明 |

## L7-50 44:83c3d4c53e72

commit：b8245aa7a

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| `battle_frame_blits.md`：CH02顯示移動範圍，涵蓋的函式 | repo tests/func_io/battle_frame_blits.md；repo tests/asm_align/functions.tsv | 修改 | 原本這一欄寫案例內容，已寫在規格自己的正文；索引只留執行前要拍的快照與涵蓋的函式 |
| `ani_decode.md`：CH02顯示移動範圍，涵蓋的函式 | repo tests/func_io/ani_decode.md；repo tests/asm_align/functions.tsv；data ANI.DAT[0]；data ANI.DAT[8]；ghidra 0x5276A data_fd2_animation_ani_decoder_frame_dispatch_table；run 自寫腳本依分派表逐格走完 ANI.DAT 的 9 段動畫，289 格只用到 10 種區塊中的 6 種，每格都正好讀完 | 修改 | 原本這一欄寫案例內容，已寫在規格自己的正文；索引只留執行前要拍的快照與涵蓋的函式；原寫「它分派的區塊處理函式」，實際只有 6 個會被執行到 |
| `save_compute_checksum.md`：CH02顯示移動範圍，涵蓋的函式 | repo tests/func_io/save_compute_checksum.md；repo tests/asm_align/functions.tsv | 修改 | 原本這一欄寫案例內容，已寫在規格自己的正文；索引只留執行前要拍的快照與涵蓋的函式 |
| `save_crypt_buffer.md`：CH02顯示移動範圍，涵蓋的函式 | repo tests/func_io/save_crypt_buffer.md；repo tests/asm_align/functions.tsv | 修改 | 原本這一欄寫案例內容，已寫在規格自己的正文；索引只留執行前要拍的快照與涵蓋的函式 |
| `apply_palette_remap_run.md`：CH02顯示移動範圍，涵蓋的函式 | repo tests/func_io/apply_palette_remap_run.md；repo tests/asm_align/functions.tsv | 修改 | 原本這一欄寫案例內容，已寫在規格自己的正文；索引只留執行前要拍的快照與涵蓋的函式 |
| `dialog_pixel_blits.md`：補拍 tests/timing/snap/battle_march_prompt.md，涵蓋的函式 | repo tests/func_io/dialog_pixel_blits.md；repo tests/asm_align/functions.tsv；repo tests/timing/snap/battle_march_prompt.md | 修改 | 原本這一欄寫案例內容，已寫在規格自己的正文；索引只留執行前要拍的快照與涵蓋的函式 |
| `movement_range_floodfill.md`：CH02顯示移動範圍，涵蓋的函式 | repo tests/func_io/movement_range_floodfill.md；repo tests/asm_align/functions.tsv | 修改 | 原本這一欄寫案例內容，已寫在規格自己的正文；索引只留執行前要拍的快照與涵蓋的函式 |
| `rle_blit_with_palette_remap.md`：CH02待命，涵蓋的函式 | repo tests/func_io/rle_blit_with_palette_remap.md；repo tests/asm_align/functions.tsv | 修改 | 原本這一欄寫案例內容，已寫在規格自己的正文；索引只留執行前要拍的快照與涵蓋的函式 |
| `rle_blit_sprite.md`：CH02待命，涵蓋的函式 | repo tests/func_io/rle_blit_sprite.md；repo tests/asm_align/functions.tsv | 修改 | 原本這一欄寫案例內容，已寫在規格自己的正文；索引只留執行前要拍的快照與涵蓋的函式 |
| `tile_blit_24x24_remap.md`：CH26待命，涵蓋的函式 | repo tests/func_io/tile_blit_24x24_remap.md；repo tests/asm_align/functions.tsv | 修改 | 原本這一欄寫案例內容，已寫在規格自己的正文；索引只留執行前要拍的快照與涵蓋的函式。快照由 CH08 換成 CH26 |
| `advance_rng_state.md`：CH02顯示移動範圍，涵蓋的函式 | repo tests/func_io/advance_rng_state.md；repo tests/asm_align/functions.tsv | 修改 | 原本這一欄寫案例內容，已寫在規格自己的正文；索引只留執行前要拍的快照與涵蓋的函式 |
| `attack_anim_pattern.md`：CH01待命，涵蓋的函式 | repo tests/func_io/attack_anim_pattern.md；repo tests/asm_align/functions.tsv | 修改 | 原本這一欄寫案例內容，已寫在規格自己的正文；索引只留執行前要拍的快照與涵蓋的函式 |
| `spell_learning_entry.md`：CH01待命，涵蓋的函式 | repo tests/func_io/spell_learning_entry.md；repo tests/asm_align/functions.tsv | 修改 | 原本這一欄寫案例內容，已寫在規格自己的正文；索引只留執行前要拍的快照與涵蓋的函式 |
| `char_growth_entry.md`：CH01待命，涵蓋的函式 | repo tests/func_io/char_growth_entry.md；repo tests/asm_align/functions.tsv | 修改 | 原本這一欄寫案例內容，已寫在規格自己的正文；索引只留執行前要拍的快照與涵蓋的函式 |
| `class_promotion.md`：CH01待命，涵蓋的函式 | repo tests/func_io/class_promotion.md；repo tests/asm_align/functions.tsv | 修改 | 原本這一欄寫案例內容，已寫在規格自己的正文；索引只留執行前要拍的快照與涵蓋的函式 |
| `char_base_entry.md`：CH01待命，涵蓋的函式 | repo tests/func_io/char_base_entry.md；repo tests/asm_align/functions.tsv | 修改 | 原本這一欄寫案例內容，已寫在規格自己的正文；索引只留執行前要拍的快照與涵蓋的函式 |
| `movement_cost_table_for_job.md`：CH01待命，涵蓋的函式 | repo tests/func_io/movement_cost_table_for_job.md；repo tests/asm_align/functions.tsv | 修改 | 原本這一欄寫案例內容，已寫在規格自己的正文；索引只留執行前要拍的快照與涵蓋的函式 |
| `enemy_data_entry.md`：CH01待命，涵蓋的函式 | repo tests/func_io/enemy_data_entry.md；repo tests/asm_align/functions.tsv | 修改 | 原本這一欄寫案例內容，已寫在規格自己的正文；索引只留執行前要拍的快照與涵蓋的函式 |
| `item_effect_entry.md`：CH01待命，涵蓋的函式 | repo tests/func_io/item_effect_entry.md；repo tests/asm_align/functions.tsv | 修改 | 原本這一欄寫案例內容，已寫在規格自己的正文；索引只留執行前要拍的快照與涵蓋的函式 |
| `chapter_town_metadata_entry.md`：CH01待命，涵蓋的函式 | repo tests/func_io/chapter_town_metadata_entry.md；repo tests/asm_align/functions.tsv | 修改 | 原本這一欄寫案例內容，已寫在規格自己的正文；索引只留執行前要拍的快照與涵蓋的函式 |
| `job_allowed_items_entry.md`：CH01待命，涵蓋的函式 | repo tests/func_io/job_allowed_items_entry.md；repo tests/asm_align/functions.tsv | 修改 | 原本這一欄寫案例內容，已寫在規格自己的正文；索引只留執行前要拍的快照與涵蓋的函式 |
| `spell_effect_entry.md`：CH01待命，涵蓋的函式 | repo tests/func_io/spell_effect_entry.md；repo tests/asm_align/functions.tsv | 修改 | 原本這一欄寫案例內容，已寫在規格自己的正文；索引只留執行前要拍的快照與涵蓋的函式 |
| `cutscene_event_script.md`：CH01待命，涵蓋的函式 | repo tests/func_io/cutscene_event_script.md；repo tests/asm_align/functions.tsv | 修改 | 原本這一欄寫案例內容，已寫在規格自己的正文；索引只留執行前要拍的快照與涵蓋的函式 |
| `blit_glyph_1bpp_with_outline.md`：CH02待命，涵蓋的函式 | repo tests/func_io/blit_glyph_1bpp_with_outline.md；repo tests/asm_align/functions.tsv | 修改 | 原本這一欄寫案例內容，已寫在規格自己的正文；索引只留執行前要拍的快照與涵蓋的函式 |
| `pathfind_to_destination.md`：CH02顯示移動範圍，涵蓋的函式 | repo tests/func_io/pathfind_to_destination.md；repo tests/asm_align/functions.tsv | 修改 | 原本這一欄寫案例內容，已寫在規格自己的正文；索引只留執行前要拍的快照與涵蓋的函式 |
| `battle_reset_tile_transient_state.md`：CH02顯示移動範圍，涵蓋的函式 | repo tests/func_io/battle_reset_tile_transient_state.md；repo tests/asm_align/functions.tsv | 修改 | 原本這一欄寫案例內容，已寫在規格自己的正文；索引只留執行前要拍的快照與涵蓋的函式 |
| `tile_blit_24x24_with_remap_table.md`：CH27待命，涵蓋的函式 | repo tests/func_io/tile_blit_24x24_with_remap_table.md；repo tests/asm_align/functions.tsv | 修改 | 原本這一欄寫案例內容，已寫在規格自己的正文；索引只留執行前要拍的快照與涵蓋的函式 |
| `tile_blit_24x24_with_dialog_bg_fill.md`：CH01待命，涵蓋的函式 | repo tests/func_io/tile_blit_24x24_with_dialog_bg_fill.md；repo tests/asm_align/functions.tsv | 修改 | 原本這一欄寫案例內容，已寫在規格自己的正文；索引只留執行前要拍的快照與涵蓋的函式 |
| `stride_sprite_blit.md`：CH02待命，涵蓋的函式 | repo tests/func_io/stride_sprite_blit.md；repo tests/asm_align/functions.tsv | 修改 | 原本這一欄寫案例內容，已寫在規格自己的正文；索引只留執行前要拍的快照與涵蓋的函式 |
| `raw_sprite_blit.md`：CH02待命，涵蓋的函式 | repo tests/func_io/raw_sprite_blit.md；repo tests/asm_align/functions.tsv | 修改 | 原本這一欄寫案例內容，已寫在規格自己的正文；索引只留執行前要拍的快照與涵蓋的函式 |
| `blit_sprite_scaled_with_skip.md`：CH02待命，涵蓋的函式 | repo tests/func_io/blit_sprite_scaled_with_skip.md；repo tests/asm_align/functions.tsv；ghidra 0x4EAE6 fd2_blit_sprite_scaled_with_skip | 修改 | 原本這一欄寫案例內容，已寫在規格自己的正文；索引只留執行前要拍的快照與涵蓋的函式 |
| `screen_block_save.md`：CH02待命，涵蓋的函式 | repo tests/func_io/screen_block_save.md；repo tests/asm_align/functions.tsv | 修改 | 原本這一欄寫案例內容，已寫在規格自己的正文；索引只留執行前要拍的快照與涵蓋的函式 |
| `tile_blit_24x24_with_tint_offset.md`：CH02待命，涵蓋的函式 | repo tests/func_io/tile_blit_24x24_with_tint_offset.md；repo tests/asm_align/functions.tsv | 修改 | 原本這一欄寫案例內容，已寫在規格自己的正文；索引只留執行前要拍的快照與涵蓋的函式 |
| `tile_blit_24x24_solid_color.md`：CH02待命，涵蓋的函式 | repo tests/func_io/tile_blit_24x24_solid_color.md；repo tests/asm_align/functions.tsv | 修改 | 原本這一欄寫案例內容，已寫在規格自己的正文；索引只留執行前要拍的快照與涵蓋的函式 |
| `tile_blit_24x24_dimmed_grayscale.md`：CH02待命，涵蓋的函式 | repo tests/func_io/tile_blit_24x24_dimmed_grayscale.md；repo tests/asm_align/functions.tsv | 修改 | 原本這一欄寫案例內容，已寫在規格自己的正文；索引只留執行前要拍的快照與涵蓋的函式 |
| `tile_blit_24x24_passthrough.md`：CH26待命，涵蓋的函式 | repo tests/func_io/tile_blit_24x24_passthrough.md；repo tests/asm_align/functions.tsv | 修改 | 原本這一欄寫案例內容，已寫在規格自己的正文；索引只留執行前要拍的快照與涵蓋的函式。快照由 CH02 換成 CH26 |
| `read_bios_midnight_tick.md`：CH01顯示移動範圍，涵蓋的函式 | repo tests/func_io/read_bios_midnight_tick.md；repo tests/asm_align/functions.tsv | 修改 | 原本這一欄寫案例內容，已寫在規格自己的正文；索引只留執行前要拍的快照與涵蓋的函式 |
| `clear_keyboard_buffer.md`：CH01待命，涵蓋的函式 | repo tests/func_io/clear_keyboard_buffer.md；repo tests/asm_align/functions.tsv | 修改 | 原本這一欄寫案例內容，已寫在規格自己的正文；索引只留執行前要拍的快照與涵蓋的函式；原本有兩列，過時的那一列已刪 |
| `screen_block_restore.md`：CH02待命，涵蓋的函式 | repo tests/func_io/screen_block_restore.md；repo tests/asm_align/functions.tsv | 修改 | 原本這一欄寫案例內容，已寫在規格自己的正文；索引只留執行前要拍的快照與涵蓋的函式 |
| `palette_cycle_anim.md`：CH01待命，涵蓋的函式 | repo tests/func_io/palette_cycle_anim.md；repo tests/asm_align/functions.tsv | 修改 | 原本這一欄寫案例內容，已寫在規格自己的正文；索引只留執行前要拍的快照與涵蓋的函式 |
| `blit_battle_view_mosaic.md`：CH02待命，涵蓋的函式 | repo tests/func_io/blit_battle_view_mosaic.md；repo tests/asm_align/functions.tsv | 修改 | 原本這一欄寫案例內容，已寫在規格自己的正文；索引只留執行前要拍的快照與涵蓋的函式 |
| `per_row_offset_blit.md`：CH10待命，涵蓋的函式 | repo tests/func_io/per_row_offset_blit.md；repo tests/asm_align/functions.tsv | 修改 | 原本這一欄寫案例內容，已寫在規格自己的正文；索引只留執行前要拍的快照與涵蓋的函式 |

## L54-54 1:4e5d85f630d6

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 每個處理單位一份規格，與計數規格同名 | repo tests/func_io/；repo tests/timing/ | 修改 | 原寫檔名一律與計數規格相同；`battle_frame_blits.md`、`blit_sprite_scaled_with_skip.md` 在 `tests/timing/` 沒有同名的規格 |
| 輸入是遊戲的真實資料、每條路徑都要涵蓋 | repo tests/timing/_index.md | 保留 |  |
| 沒有規格的三個函式原版執行不到 | repo tests/asm_align/functions.tsv；ghidra 0x4E915 fd2_noop_ret_pad；ghidra 0x4DB84 fd2_get_password_answer_entry；ghidra 0x4E445 fd2_blit_palette_remap_with_sprite_mask；ghidra 0x21D0D fd2_animate_radial_scatter_rising_sprites；ghidra 0x21BD0 fd2_animate_radial_scatter_rising_sprites | 修改 | 原寫每個單位都有規格；以名單逐一對照，這三個沒有，補上原因 |

## L56-56 1:fa269ab4c1af

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| `log`、`from`、`vary`、`case` 的用途 | repo tools/func_io/func_io.py；repo tests/func_io/battle_frame_blits.md | 保留 |  |

## L57-61 5:be104dedd891

commit：d3e8ac960

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 只讀的來源複製，DAT 資源的一筆用 `dat`；`copy`、`snap` 的長度不夠時案例失敗 | repo tools/func_io/func_io.py；repo tools/func_io/FuncIo.java；repo tests/func_io/rle_blit_sprite.md | 修改 | 補上工具新增的 `dat`；長度是上限只適用於寫了長度的 `copy` 與 `snap` |
| 讀回的目的區是輸入，用 `zero` 或快照 | repo tools/func_io/func_io.py；repo tests/func_io/tile_blit_24x24_remap.md；repo tests/func_io/movement_range_floodfill.md | 保留 |  |
| 只寫的目的區何時用 `zero`、何時用快照 | repo tests/func_io/tile_blit_24x24_passthrough.md；repo tests/func_io/stride_sprite_blit.md；repo tests/func_io/screen_block_restore.md | 修改 | 原寫只寫的目的區一律用 `zero`；寫入值可能是 0 時清零的底分不出有沒有寫，現有規格都改用快照的畫面 |
| 由前一個呼叫、`dat` 或 `ani` 寫入的緩衝區用 `empty` | repo tools/func_io/func_io.py；repo tests/func_io/screen_block_restore.md；repo tests/func_io/rle_blit_sprite.md；repo tests/func_io/ani_decode.md | 修改 | 新增：原文沒有寫到 `empty` |

## L62-62 1:41b58cd2561f

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| BIOS 資料區 `0x400`～`0x4FF` 以 `bda` 寫入，位址例子 | repo tools/timing/timing.py；repo tools/func_io/func_io.py；ghidra 0x4DFC3 fd2_read_bios_midnight_tick；ghidra 0x4E032 fd2_clear_keyboard_buffer | 保留 |  |
| 寫進這個區域的結果以位址與值比對 | repo tools/func_io/func_io.py；repo tests/func_io/clear_keyboard_buffer.md | 保留 |  |

## L63-63 1:4e62cf3e164a

commit：b8245aa7a

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 由計時器推進的全域以 `set` 寫成同一組值，其餘留給輸入檢查 | repo tools/func_io/func_io.py；ghidra 0x4DFD3-0x4DFEF fd2_update_palette_cycle_anim；repo tests/func_io/palette_cycle_anim.md | 修改 | 「live-in 檢查」改成 `compare.md` 用的名稱「輸入檢查」 |

## L64-64 1:63afaae232ad

commit：b8245aa7a

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 前一個呼叫已寫好的遊戲全域，在兩個呼叫之間以 `set` 改成別的值 | repo tests/func_io/screen_block_restore.md；repo tools/func_io/func_io.py:370-371；ghidra 0x4E979, 0x4E984 fd2_save_screen_block_to_buffer；ghidra 0x4E935, 0x4E93D fd2_restore_screen_block_from_buffer | 修改 | 新增：原本規定 `set` 只能用在由計時器推進的全域；這種案例不改值就驗不到後一個呼叫的寫入 |

## L65-65 1:0478f7db5f66

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| `OUT` 依序比對；`IN`、`INT` 讓案例停下並失敗 | repo tools/func_io/FuncIo.java；repo tools/func_io/func_io.py | 修改 | 原文只寫 `IN`；`INT` 同樣會停 |

## L66-66 1:ce21ae4f4b12

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| `void`、`16`、`8`、`pointer` 的用法 | repo tools/func_io/func_io.py；repo tools/emu/emu.py | 修改 | 「與原版不同」改成「可能與原版不同」 |

## L67-67 1:673544bd08d6

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| `same` 的寫法、用途與逐 byte 核對 | repo tools/func_io/func_io.py；src src/table/chtab3.c:101 cutscene_event_script_data；repo tests/func_io/cutscene_event_script.md | 保留 |  |

## L68-68 1:be0b4c25b324

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 寫入的全域依名稱比對，另外讀出的以 `global`、指標表以 `pointer` | repo tools/func_io/func_io.py | 保留 |  |

## L69-69 1:d181cf350740

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 經暫存器傳遞的成員由呼叫者的案例涵蓋 | repo tests/func_io/dialog_pixel_blits.md；repo src/include/gfx.h；repo tests/func_io/movement_range_floodfill.md | 保留 |  |

## L70-70 1:6d304b49cc28

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| `modify` 列出的暫存器對 C 編譯的函式不比對 | repo tools/func_io/func_io.py；repo tools/func_io/compare.md | 修改 | 原寫由 `modify` 宣告處理，沒說只對 C 編譯的函式成立；組語版全部比對 |

## L72-91 14:34e02c47340b

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 樣板是可解析的規格 | run 把樣板的角括號填入函式名與數值後以 `func_io.parse_spec` 解析，成功；repo tools/func_io/func_io.py | 保留 |  |
| 六個實例各示範的寫法 | repo tests/func_io/battle_frame_blits.md；repo tests/func_io/save_compute_checksum.md；repo tests/func_io/dialog_pixel_blits.md；repo tests/func_io/movement_range_floodfill.md；repo tests/func_io/palette_cycle_anim.md；repo tests/func_io/cutscene_event_script.md | 修改 | 補上 `bda`／`set` 與 `same` 的實例 |

## L93-93 1:cea15f287363

commit：d3e8ac960

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| `--chapters` 給規格用到的章 | repo tools/func_io/func_io.py；run `python tools/func_io/func_io.py snap --sides orig,c --chapters 2`，exit 0，拍出 orig 與 c 的 CH02 待命與顯示移動範圍 | 保留 |  |
| 從補拍快照出發的規格要先以 `state_snap.py take` 拍 orig、c 兩邊 | repo tools/state_snap/state_snap.py；run `python tools/state_snap/state_snap.py take tests/timing/snap/battle_march_prompt.md --sides orig,c`，exit 0；run `python tools/func_io/func_io.py run tests/func_io/dialog_pixel_blits.md --sides orig,c`，exit 0，22 個案例全部相同 | 修改 | 新增：原文的指令只涵蓋戰場快照 |

## L95-98 4:998a759d5a09

commit：d3e8ac960

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 拍 orig、c 兩邊的 CH02 快照 | run `python tools/func_io/func_io.py snap --sides orig,c --chapters 2`，exit 0，兩邊的待命與顯示移動範圍都拍出 | 保留 |  |
| 以 orig、c 兩邊執行一份規格 | run `python tools/func_io/func_io.py run tests/func_io/battle_frame_blits.md --sides orig,c`，exit 0，96 個案例全部相同 | 保留 |  |

## 刪除

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| `clear_keyboard_buffer.md` 用 CH01 待命快照中 BIOS 資料區的 head、tail，一個案例連續呼叫 2 次 | repo tests/func_io/clear_keyboard_buffer.md | 刪除 | 同一個檔列了兩次；規格現在以 `bda` 給三組值、三個案例，這一列過時 |
