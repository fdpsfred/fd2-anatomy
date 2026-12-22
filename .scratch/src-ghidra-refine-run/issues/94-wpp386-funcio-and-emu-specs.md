# 94: 改用 WPP386（九）：輸入輸出差分與函式級模擬差分的規格全部重跑

Status: resolved
Blocked by: 89

## What to build

[第 80 張](80-build-with-wpp386.md) Comments「規劃」 第 5 項第 3 步。

1. `tests/func_io/` 的每一份規格：加 `-DFD2_PORTABLE_C` 的 C 版建置也改以 WPP386 編譯，`func_io.py snap --sides orig,c` 後 `run`。
2. `rebuild_info/records/emulation/` 的每一份規格：`emu.py snap` 重拍重建版快照後 `run`。

不一致時依「發現差異時」處理；續做方式同第 93 張。

## Acceptance criteria

- [x] 每一份 `func_io` 規格與每一份模擬差分規格結束碼 0
- [x] 過程中的修正都過了自己的關卡，baseline 隨之更新（沒有不一致，src/ 沒有改動，baseline 不變）

## Comments

- 完成。全部規格以 f5bde37f 的 src/（WPP386 建置）重拍快照後重跑，每個指令都在獨立的 process 執行，結束碼全部是 0，沒有不一致，所以 src/ 與 baseline 都沒有改動。
- 快照：`func_io.py snap --sides orig,c,rebuild --chapters 2`、`state_snap.py take tests/timing/snap/battle_march_prompt.md --sides orig,c,rebuild`、`emu.py snap --chapters 2,20,26` 都通過狀態檢查（原版取自共用快取）。
- 輸入輸出差分（`tests/func_io/` 6 份），每份分別以 `--sides orig,c` 與 `--sides orig,rebuild` 執行：

  | 規格 | 案例 | C 版對原版 | 正式建置對原版 | C 版步數是原版的幾倍 |
  | --- | --- | --- | --- | --- |
  | `battle_frame_blits` | 96 | 全部相同 | 全部相同 | 1.67～3.96 |
  | `ani_decode` | 9（289 格） | 全部相同 | 全部相同 | 2.12～3.76 |
  | `save_compute_checksum` | 31 | 全部相同 | 全部相同，步數等於原版 | 2.00 |
  | `save_crypt_buffer` | 31 | 全部相同 | 全部相同，步數等於原版 | 2.17 |
  | `apply_palette_remap_run` | 10 | 全部相同 | 全部相同，步數等於原版 | 1.50 |
  | `dialog_pixel_blits` | 22 | 全部相同 | 全部相同，步數等於原版 | 4.03～5.62 |

  `battle_frame_blits` 與 `ani_decode` 追蹤的函式在 src/ 還只有可攜 C 版，正式建置那一邊跑的就是 C 版（步數與 `c` 邊相同）。
- 票面以外加跑：試做組語版（`proto_asmalign_build.py asm`，WPP386 下建置成功）對原版，用戰場快照的五份規格全部相同；手寫組語呼叫的步數都等於原版，`ani_decode` 每個案例多 9 步（一般 C 函式 `fd2_ani_decoder_set_target_buffer` 的一次呼叫），與 `tools/func_io/_index.md` 的記載相同。
- 模擬差分（`rebuild_info/records/emulation/` 3 份）：

  | 函式 | 章 | 執行數 | 結果 |
  | --- | --- | --- | --- |
  | `fd2_ai_score_item_use` | 2、26 | 各 63 | 行為不一致 0、輸入不一致 0；`data_fd2_battle_pathfind_step_stack` 依例外紀錄排除 |
  | `fd2_compute_equipped_stats_with_item_preview` | 2、20 | 各 4515 | 行為不一致 0、輸入不一致 0 |
  | `fd2_score_spell_candidate` | 2、20 | 各 792 | 行為不一致 0、輸入不一致 0 |

  `fd2_score_spell_candidate` 的報告列出「只有一邊讀、另一邊沒有這個名稱」2184 byte：原版讀 `data_fd2_battle_ai_enemy_spell_score_multiplier_15`（0x50144 的 `double` 1.5），重建版同一個值是浮點字面值（[第 98 張](98-wpp386-const-objects-in-code-segment.md)的寫法），在 map 中沒有名稱，所以歸在「其他」、只計數。這是 `tools/emu/compare.md`「盲點」記載的情形；乘出來的分數由回傳值比對，792 次都相同。這個函式的原版輸出這次是重新產生並存入共用快取的（`original=produced`），其餘兩個取自快取。
- 知識庫：`tools/func_io/_index.md` 的 C 版步數倍率改成 WPP386 建置下的數字（1.5～4.0、4.0～5.6），並補上 `dialog_pixel_blits` 正式建置那一邊的結果。
