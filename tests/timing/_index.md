# tests/timing — 逐次呼叫計數的驗收規格

`tools/timing/` 的驗收輸入：重現[規劃票 20](../../.scratch/src-ghidra-refine/issues/20-handwritten-asm-alignment-prototype.md)的試做，比較試做的 16 個手寫組語函式在組語版（`tools/src_ghidra_refine/proto_asmalign_build.py asm` 從目前的 src/ 產生）與原版上相同輸入的每次呼叫計數；其中 4 個 ANI 區塊處理函式遊戲中不會執行，沒有真實輸入（見 `ani_decode.md`）。規格寫法與結果見 `tools/timing/_index.md`。

這裡也是改動 src/ 後時序關卡用的規格（`rebuild_info/verification.md`「改動 src/ 後的驗證關卡」第 5 項）；時序敏感的一般 C 函式的規格也寫在這裡，新增的規格加進下表。

| 檔案 | 驅動 | 追蹤的函式 |
| --- | --- | --- |
| `composite_battle_frame.md` | 30 章兩種計時快照各呼叫一次 `fd2_composite_battle_frame(0)` | `fd2_tile_blit_24x24_passthrough`、`fd2_tile_blit_24x24_remap`、`fd2_rle_blit_sprite` |
| `ani_decode.md` | ANI.DAT 9 段動畫共 289 格逐格解碼 | `fd2_ani_decoder_decode_frame_bytes` 與會被執行到的 6 個區塊處理函式 |
| `save_compute_checksum.md` | 30 份真實存檔各算一次校驗 | `fd2_save_compute_checksum` |
| `apply_palette_remap_run.md` | 30 章待命快照，施法特效用的 10 張換色表各換一列 | `fd2_apply_palette_remap_run` |

執行：

```
python tools/timing/timing.py snap --sides orig,asm
python tools/timing/timing.py count tests/timing/composite_battle_frame.md --sides orig,asm
```
