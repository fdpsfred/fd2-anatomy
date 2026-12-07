# 98: 改用 WPP386（四之二）：22 個不是陣列的 `const` 全域在 flat 模型下進了程式碼段

Status: resolved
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

- [x] 22 筆逐一有依 asm 的判斷紀錄
- [x] 22 筆在 map 中都位於 DGROUP，程式碼物件中沒有遊戲模組的公開資料符號
- [x] `tools/code_compare/test_code_compare.py` 整份通過
- [x] 建置（含組語逐條比對）、單元測試、冒煙測試（`ch01_end_turn`、`ch01_macro_1`、`ch01_new_game`）通過，baseline 更新
- [x] `rebuild_info/src_conventions.md` 寫明 WPP386 flat 下 `const` 全域的擺放規則與 src/ 的寫法

## Comments

- 使用者的決定（2026-12-08）：照原版改回資料物件，包含判斷結果是「沒有 `const` 的全域」的項目拿掉 `const`；本票排在[第 90 張](90-wpp386-wgd-block-coverage.md)之前。第 89 張「第 89～94 張之間不做其他改到 code 或 data 的工作」因此多一個例外，就是本票。
- 完成。22 筆逐筆的判斷（依據與小型實驗寫在各資料物件紀錄）：

  | 原版位址 | 判斷 | src/ 的寫法 | 紀錄 |
  |---|---|---|---|
  | 0x50144、0x501F0、0x501F8、0x50200、0x50208、0x50210、0x50218、0x5022B、0x50233 | 運算式中的浮點字面值：x87 指令以 `double ptr [位址]` 讀，資料夾在函式的字串字面值之間（`CONST`） | 各一個浮點 `#define`（`AI_ENEMY_SPELL_SCORE_MULTIPLIER`、`CIRCLE_ANIM_DIVISOR`、`RADIAN_PER_DEGREE`、`SCATTER_Y_OFFSET`、`CIRCLE_BAND_RADIUS_SCALE`、`SPELL_AP_BOOST_FACTOR`、`SPELL_DP_BOOST_FACTOR`、`SUMMON_RADIAL_Y_AMPLITUDE_SCALE`、`SUMMON_RADIAL_Y_OFFSET`） | `object2_00050004.md` |
  | 0x5254F、0x52553、0x52557、0x5255B | 區域陣列 `uint8[4]` 的初值：`MOV EAX,[位址]`／`MOV [ESP+n],EAX`（0x27FDA-0x27FFA） | `fd2_execute_summon_spell_cast` 的 `palette_r`、`palette_g`、`palette_b`、`sfx_bank_index` | `object2_00052539.md` |
  | 0x52742、0x52745、0x52748、0x5274B | 區域陣列（一筆 `drop_record`）的初值：`MOV ESI,位址`／`MOVSW`／`MOVSB` | 四個事件函式的 `drop_record drop_entry[1]` | `object2_00052539.md` |
  | 0x52326 | 一個元素的區域陣列的初值：`MOV AL,[位址]`／`MOV [ESP+0x20],AL`（0x250FA-0x250FF） | `fd2_chapter_27_end` 的 `uint8 status_flicker_char_idx[1]` | `object2_000521b3.md` |
  | 0x51AAD（108 byte） | 三張相鄰的 36 byte 表，各以自己的基底位址加法術編號讀；asm 分不出三個陣列或一個結構，依擺放（`const` 結構會進程式碼段）與同一位作者的寫法（召喚目標色是分開的 R、G、B 陣列）寫成陣列 | 三個 `const uint8[SPELL_COUNT]`：`data_fd2_animation_spell_palette_flash_r_table`、`_g_table`（0x51AD1）、`_b_table`（0x51AF5）；struct `spell_palette_flash_table` 刪除 | `object2_000514ca.md` |
  | 0x51A87、0x51A8B、0x51A93 | 沒有 `const` 的純量全域：以 `[位址]` 直接讀、沒有索引；0x51A93 另有與 −1 的比較和走不到的分支留在程式碼中（0x12106-0x1210D、0x1215A-0x1215F） | 拿掉 `const`（「唯讀一律 `const`」的例外，三個） | `object2_000514ca.md` |

- 實作中另外查明、票面沒有寫到的事：
  - WPP386 不只把不是陣列的 `const` 物件放進程式碼段，還會在定義它的模組裡把 `const` 純量的值折進指令。換編譯器（第 89 張）之後，`fd2_composite_battle_tile_map` 與 −1 的比較和走不到的分支整個消失，`fd2_chapter_27_end` 的 `MOV AL,[0x52326]` 變成立即數，兩處都與原版不同；這次改寫後回到原版的指令。規則與實測寫進 `rebuild_info/src_conventions.md`「唯讀資料的 `const` 與擺放」與 `original_compiler.md`「記憶體模型」，由 `micro/model.c` 新增的 5 個函式（`m_init_byte4`、`m_init_byte3`、`m_init_byte1`、`m_kfold`、`m_gfold`）與 `test_memory_model_micro` 固定。
  - 與原版的指令距離：`fd2_chapter_event_handler_27__ch15_eye_gem_drop`、`fd2_chapter_event_handler_29__ch17_eye_gem_drop` 現在是 0（堆疊探測值回到 0x34、`MOVSW`／`MOVSB`）；0x33、0x37 剩下的差別是與 0x27 共用收尾的寫法，屬於逐函式改寫。
  - 建置檢查（要做的事第 4 項）：`tools/fd2_build/wlink_map.py` 的 `code_object_data_problems`，正式建置與 replay 建置在連結後執行；名單是空的（程式碼物件中由 src/ 編譯的模組只能有函式）。它在改動前的 map 上報出的正好是這 22 個。
  - `tools/data_rollcall/` 檢查 11 的 `uint32` 封閉清單含四張召喚表，它們已不是全域：檢查改成「標籤有 `對應` 列也算已決定」，附測試。
  - Ghidra：三張閃光色表改名、各自的標籤與 `byte[36]`，struct 刪除；四張召喚表改成 `byte[4]`；22 個位址的 plate 改寫成現況、過時的 PRE 註解刪除；`fd2_scatter_sprite_around_origin_with_random_offset` 的 plate 跟著 src/ 標頭改一處。沒有 error bookmark，快照已匯出。
- 驗收的實跑結果：
  - 正式建置與 replay 建置：0 警告、0 未定義、沒有 C++ 名稱的公開符號、程式碼物件中遊戲的資料符號 0 個，組語逐條比對關卡 7 個函式通過。`FD2.EXE` 340665 byte，sha256 `d8e66c11…`。22 筆在 map 中都在段 2（DGROUP）。
  - 與改動前的建置比（`code_compare compare base`）：30 個函式的機器碼不同，其中 24 個只有 fixup 目標不同（字面值或表的位置），6 個指令不同（四個掉落物事件函式、`fd2_chapter_27_end`、`fd2_composite_battle_tile_map`）；改動前被當成函式的 22 個符號消失；LE 標頭欄位沒有不同。
  - 單元測試 30 個全過（`gate_pass` true）。冒煙測試（正式建置，原版取共用快取）：`ch01_end_turn` 7/7、`ch01_macro_1` 41 個檢查點中判定的 38 個、`ch01_new_game` 3/3 都與原版一致。這三個案例不會進入召喚、第 27 章結尾與四個掉落物事件函式；這些函式的執行期驗證由第 90～94 張的整套驗證負責。
  - `tools/rollcall/rollcall.py --overlap --transcribed`、`tools/data_rollcall/data_rollcall.py --complete`、`tools/data_design/transcribe.py --complete` 都是 failures 0；`tools/fd2_build/test_wlink_map.py`、`test_build_fd2.py`、`tools/compiler_id/test_compiler_id.py -k test_memory_model_micro` 通過。
- commit（b28c35f4）之後的結果與修正：
  - `tools/code_compare/test_code_compare.py` 整份 31 個通過（獨立的 process）。`Head.test_coverage_game_functions_only_fill` 在 b28c35f4 的主線建置上就通過了；整份第一次跑時另有 3 個失敗，成因都是第 89 張換編譯器，不是這張票的改動，已從根本修正：
    - `StaticModules` 兩個測試：WPP386 在目的檔記的是原始檔的完整路徑，map 的 Module 行變成 `C:nimnicine.c`，`code_compare.module_key` 得到的 key 多了磁碟代號（WCC386 編譯的 `ail/dllload.c` 沒有）。`module_key` 改成去掉磁碟代號，兩種寫法得到同一個 key。同一個 key 也被 `tools/fd2_play/golden_cov.py` 拿來找 src/ 的檔案，修正後 `test_golden_cov.py` 19 個通過。
    - `History`：歷史 commit 的 src/ 是 C++ 編譯器不接受的 C，以現在的建置設定編不出來。測試改成照當時的方式以 WCC386 加 `-ms` 建置這些 commit（`history_compiler`），9 筆全部相同與其餘 4 筆的預期結果都成立。
  - code review（規範與票面各一份）之後的修正：`battle.h`、`gfx.h` 的浮點巨集移到 globals 段之前；四筆掉落紀錄的初值改用 `enum item_id` 的常數（`FD2.EXE` 逐 byte 不變）；資料物件紀錄改掉「改寫前／先前」的敘述與引用錯的章節名稱；逐筆歸類紀錄、`chapters/chapter_27.md`、`resource_info/fdother.md`、`tests/testglob.c` 的敘述反映區域陣列的寫法；`tools/rsrc_unresolved/verify_dead.py` 改讀召喚函式的區域陣列。
  - 另外修掉一個既有的失敗：`tools/data_design/test_data_design.py` 的 `test_plan_files`（第 84 張移除 `util/dpmi.c` 時刪了 `rest_util_dpmi`、`params_util_dpmi` 兩份紀錄，`plan.py` 仍把這兩個已 commit 的單位當成漏列）。`plan.py` 改成不計紀錄已刪除的單位，測試通過。
  - `tools/data_rollcall/test_data_rollcall.py -k GlobalTypes` 3 個通過。
  - 建置檢查的已知限度：以 C 寫法出現在 map 的符號只能依名稱判斷，名稱是 `fd2_*` 或 `crt_equivalent_*` 的資料不會被報出（命名規則不允許這種名稱）；結構上的檢查由 `test_coverage_game_functions_only_fill` 負責。
