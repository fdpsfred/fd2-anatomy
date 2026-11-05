# tests/func_io — 手寫組語 C 版輸入輸出差分的驗收規格

`tools/func_io/` 的驗收輸入：重現[規劃票 20](../../.scratch/src-ghidra-refine/issues/20-handwritten-asm-alignment-prototype.md)第 5、7 節的試做，以真實輸入比較手寫組語函式的 C 版、組語版與原版的可觀察結果。C 版與組語版由 `tools/src_ghidra_refine/proto_asmalign_build.py c`／`asm` 從目前的 src/ 產生（C 版就是 src/ 的 C 實作，加上 ADR 0001 的改寫集合宣告）。規格寫法與結果見 `tools/func_io/_index.md`。

這裡也是改動 src/ 後手寫組語函式 C 版的關卡規格（`rebuild_info/verification.md`「改動 src/ 後的驗證關卡」第 5 項）。

| 檔案 | 案例 | 函式 |
| --- | --- | --- |
| `battle_frame_blits.md` | 原版 CH02 顯示移動範圍時一格 `fd2_composite_battle_frame(0)` 的每個不同呼叫，精靈另跑剪影與半透明兩種模式 | `fd2_tile_blit_24x24_passthrough`、`fd2_tile_blit_24x24_remap`、`fd2_rle_blit_sprite` |
| `ani_decode.md` | ANI.DAT 9 段動畫，每段一個案例、逐格解碼 | `fd2_ani_decoder_decode_frame_bytes` 與它分派的區塊處理函式 |
| `save_compute_checksum.md` | 30 份戰場起點存檔與 `fd2_game_files/FD2.SAV` | `fd2_save_compute_checksum` |
| `apply_palette_remap_run.md` | 施法特效用的 10 張換色表各換戰場畫面的一列 | `fd2_apply_palette_remap_run` |

執行：

```
python tools/func_io/func_io.py snap --sides orig,c,asm --chapters 2
python tools/func_io/func_io.py run tests/func_io/battle_frame_blits.md --sides orig,c,asm
```
