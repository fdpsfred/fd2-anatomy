# 98: 改用 WPP386（四之二）：22 個不是陣列的 `const` 全域在 flat 模型下進了程式碼段

Status: ready-for-agent
Blocked by: 89

## What to build

[第 89 張](89-wpp386-switch-compiler.md)換編譯器後發現：WPP386 在 flat 模型下把「不是陣列的 `const` 物件」（純量、`double`、結構）放進程式碼段 `_TEXT`，`const` 陣列才放 `_DATA`（`-ms` 時前者在 `CONST2`）。[第 80 張](80-build-with-wpp386.md)規劃的 T11 寫「程式碼段沒有資料」，依據是「每個目的檔的 `_TEXT` 都以公開符號開頭」，而那些公開符號有的就是資料；小型測試 `micro/model.c` 當時只有 `const` 陣列。現在的事實已寫進 `rebuild_info/original_compiler.md`「記憶體模型」的表，並由 `micro/model.c` 的 `k_int`、`k_s8`、`k_dbl` 與 `test_memory_model_micro` 固定。

結果是 src/ 的 22 個 `const` 全域現在位於 `FD2.EXE` 的程式碼物件，而它們在原版全部位於資料物件（object 2）：

| 原版位址 | 名稱 | src/ 的型別 | 定義所在 |
|---|---|---|---|
| 0x50144 | `data_fd2_battle_ai_enemy_spell_score_multiplier_15` | `double` | `src/table/btltab.c` |
| 0x501F0 | `data_fd2_graphics_circle_anim_div_10` | `double` | `src/table/gfxtab.c` |
| 0x501F8 | `data_fd2_graphics_radian_per_degree_const` | `double` | `src/table/gfxtab.c` |
| 0x50200 | `data_fd2_graphics_scatter_y_offset_neg8` | `double` | `src/table/gfxtab.c` |
| 0x50208 | `data_fd2_graphics_circle_band_radius_scale_16` | `double` | `src/table/gfxtab.c` |
| 0x50210 | `data_fd2_battle_spell_ap_boost_factor_015` | `double` | `src/table/btltab.c` |
| 0x50218 | `data_fd2_battle_spell_dp_boost_factor_015` | `double` | `src/table/btltab.c` |
| 0x5022B | `data_fd2_animation_summon_radial_y_amplitude_scale` | `double` | `src/table/anitab.c` |
| 0x50233 | `data_fd2_animation_summon_radial_y_offset_30` | `double` | `src/table/anitab.c` |
| 0x51A87 | `data_fd2_battle_view_window_width_tiles` | `uint32` | `src/table/btltab.c` |
| 0x51A8B | `data_fd2_battle_view_window_height_tiles` | `uint32` | `src/table/btltab.c` |
| 0x51A93 | `data_fd2_graphics_forced_tile_anim_frame` | `uint32` | `src/gfx/rndscene.c` |
| 0x51AAD | `data_fd2_animation_spell_palette_flash_table` | `spell_palette_flash_table` | `src/table/anitab.c` |
| 0x52326 | `data_fd2_chapter_ch27_end_scene_bad_path_status_flicker_char_idx` | `uint8` | `src/field/chend2.c` |
| 0x5254F | `data_fd2_battle_summon_spell_palette_r_table` | `uint32` | `src/table/btltab2.c` |
| 0x52553 | `data_fd2_battle_summon_spell_palette_g_table` | `uint32` | `src/table/btltab2.c` |
| 0x52557 | `data_fd2_battle_summon_spell_palette_b_table` | `uint32` | `src/table/btltab2.c` |
| 0x5255B | `data_fd2_battle_summon_spell_sfx_bank_index_table` | `uint32` | `src/table/btltab2.c` |
| 0x52742 | `data_fd2_chapter_event_handler_27_drop_entry_inline` | `drop_record` | `src/field/chevt1.c` |
| 0x52745 | `data_fd2_chapter_event_handler_29_drop_entry_inline` | `drop_record` | `src/field/chevt1.c` |
| 0x52748 | `data_fd2_chapter_event_handler_33_drop_entry_inline` | `drop_record` | `src/field/chevt2.c` |
| 0x5274B | `data_fd2_chapter_event_handler_37_drop_entry_inline` | `drop_record` | `src/field/chevt2.c` |

行為沒有改變（唯讀資料，flat 模型下從程式碼段讀取與從資料段讀取相同；第 89 張的冒煙測試與區塊涵蓋率建置都通過），差別在版面：重建版把原版在資料物件的 22 筆資料放在程式碼物件。

原版是 WPP386 的 flat 輸出而這些資料在資料物件，所以原版的原始碼沒有把它們寫成「不是陣列的 `const` 全域」。每一筆在原版是什麼寫法要逐筆依 asm 判斷（以下是推論，尚未逐筆驗證）：位於 0x50144～0x50233 的 `double` 可能是運算式中的浮點字面常數；`*_palette_*_table`、`*_sfx_bank_index_table` 以 `uint32` 宣告的 4 byte 可能是 4 個元素的位元組陣列；`*_drop_entry_inline` 可能是區域陣列的初值；`view_window_*_tiles` 等純量可能是沒有 `const` 的全域。

要做的事：

1. 逐筆依原版 asm 決定 src/ 的寫法（陣列、浮點字面常數或 `#define`、區域陣列的初值、不加 `const` 的全域…），讓它回到資料物件；每筆的決定寫進對應的資料物件紀錄，Ghidra 同步。這是語意判斷，不整批套用同一種改法。
2. 判斷結果是「原版是沒有 `const` 的全域」的項目照原版拿掉 `const`（使用者的決定，見 Comments）；這是「遊戲端沒有任何寫入的資料一律 `const`」的例外，理由逐筆寫進資料物件紀錄，規定本身的例外條件寫進 `rebuild_info/src_conventions.md`。
3. 22 筆都要回到資料物件，所以不改 `tools/code_compare/`。只有在某一筆依 asm 判斷後無法回到資料物件時才需要下面的工具修改，那時先回報使用者：`tools/code_compare/` 目前把程式碼物件中的每個公開符號當成函式入口（這 22 個被列為「function only in new」、內容被當成指令解碼），要讓它把公開的資料符號當成資料區段；`tools/wgd/cases.py select --changes` 對這種「函式」的處理一併確認。目前已知的後果：`tools/code_compare/test_code_compare.py` 的 `Head.test_coverage_game_functions_only_fill` 在 7754e710 的主線建置上失敗（`data_fd2_graphics_forced_tile_anim_frame+1` 的 byte 沒有被涵蓋、也不在程式庫模組），本票完成時它要通過。
4. 建置後檢查「程式碼物件中的公開資料符號只有名單上的」，避免以後新增的 `const` 純量再進程式碼段而沒有人發現。

`FD2.EXE` 會因此改變，所以排在[第 90 張](90-wpp386-wgd-block-coverage.md)的整套執行期驗證之前。

## Acceptance criteria

- [ ] 22 筆逐一有依 asm 的判斷紀錄
- [ ] 22 筆在 map 中都位於 DGROUP，程式碼物件中沒有遊戲模組的公開資料符號
- [ ] `tools/code_compare/test_code_compare.py` 整份通過
- [ ] 建置（含組語逐條比對）、單元測試、冒煙測試（`ch01_end_turn`、`ch01_macro_1`、`ch01_new_game`）通過，baseline 更新
- [ ] `rebuild_info/src_conventions.md` 寫明 WPP386 flat 下 `const` 全域的擺放規則與 src/ 的寫法

## Comments

- 使用者的決定（2026-12-08）：照原版改回資料物件，包含判斷結果是「沒有 `const` 的全域」的項目拿掉 `const`；本票排在[第 90 張](90-wpp386-wgd-block-coverage.md)之前。第 89 張「第 89～94 張之間不做其他改到 code 或 data 的工作」因此多一個例外，就是本票。
