# tests/func_io — 手寫組語 C 版輸入輸出差分的驗收規格

`tools/func_io/` 的驗收輸入：以真實輸入比較手寫組語函式（[規劃票 20](../../.scratch/src-ghidra-refine/issues/20-handwritten-asm-alignment-prototype.md)第 5、7 節試做的函式與存檔加解密）的 C 版、組語版與原版的可觀察結果。C 版是 src/ 加 `-DFD2_PORTABLE_C` 的建置（`c` 邊）；組語版是 `tools/src_ghidra_refine/proto_asmalign_build.py asm` 從目前的 src/ 產生的試做組語版，src/ 已有組語版的函式另以正式建置（`rebuild` 邊）比對。規格寫法與結果見 `tools/func_io/_index.md`。

這裡也是改動 src/ 後手寫組語函式 C 版的關卡規格（`rebuild_info/verification.md`「改動 src/ 後的驗證關卡」第 5 項）。

| 檔案 | 案例 | 函式 |
| --- | --- | --- |
| `battle_frame_blits.md` | 原版 CH02 顯示移動範圍時一格 `fd2_composite_battle_frame(0)` 的每個不同呼叫，精靈另跑剪影與半透明兩種模式 | `fd2_tile_blit_24x24_passthrough`、`fd2_tile_blit_24x24_remap`、`fd2_rle_blit_sprite` |
| `ani_decode.md` | ANI.DAT 9 段動畫，每段一個案例、逐格解碼 | `fd2_ani_decoder_decode_frame_bytes` 與它分派的區塊處理函式 |
| `save_compute_checksum.md` | 30 份戰場起點存檔與 `fd2_game_files/FD2.SAV` | `fd2_save_compute_checksum` |
| `save_crypt_buffer.md` | 同上 31 份存檔，各解密一次、再加密解出的明文一次 | `fd2_save_crypt_buffer` |
| `apply_palette_remap_run.md` | 施法特效用的 10 張換色表各換戰場畫面的一列 | `fd2_apply_palette_remap_run` |
| `dialog_pixel_blits.md` | 補拍快照 `tests/timing/snap/battle_march_prompt.md` 中的死亡動畫 12 格、兩張狀態面板、已載入肖像的四格（正向與鏡像各一次），共 22 個 | `fd2_blit_sprite_with_decoded_pixels`、`fd2_dialog_sprite_blit_normal`、`fd2_dialog_sprite_blit_mirrored`，以及它們逐像素呼叫的 `fd2_decode_dialog_pixel_byte` |
| `movement_range_floodfill.md` | CH02 顯示移動範圍快照中的 tile map、圖塊屬性表與移動消耗表，九組起點、消耗列與步數 | `fd2_init_movement_range_floodfill`，以及它展開時呼叫的 `fd2_flood_fill_movement_range_recursive`、`fd2_flood_fill_neighbor_step` |

執行：

```
python tools/func_io/func_io.py snap --sides orig,c --chapters 2
python tools/func_io/func_io.py run tests/func_io/battle_frame_blits.md --sides orig,c
```
