# 95: 改用 WPP386（十）：已合併的第 3 階段單位重新驗證

Status: resolved
Blocked by: 90, 91, 92, 93, 94

## What to build

[第 80 張](80-build-with-wpp386.md) Comments「規劃」 第 5 項第 4 步與 T16。已合併的單位是在 WCC386 下對照原版改寫的，換編譯器後有的離原版變遠。

1. 以 `tools/rewrite_run/problems.py` 記一筆問題（建置編譯器由 WCC386 改為 WPP386），修正的 commit 是第 89 張的 commit。
2. 以 `problems.py affected` 列出已合併的單位，逐一量它在 WPP386 建置下與原版的距離與機器碼是否改變（不沿用 T16 的數字，重量）：機器碼不變的記 `verified`；改變的 `revisit`。
3. 被要求重看的單位依 WPP386 的輸出重看，要改就照 `verification.md` 的完整路徑走。這張票不經 workflow 派工時，在主線依「不經合併佇列的改動」處理；單位多到一個 session 做不完時，在 Comments 記下進度後續做。
4. 靜態 review 紀錄以 `python tools/rollcall/rollcall.py --overlap --transcribed` 點名。

## Acceptance criteria

- [x] 每個已合併的單位都有 `verified` 或重看後的結果，`python tools/rewrite_run/problems.py check` 結束碼 0
- [x] 點名末行 `failures 0`

## Comments

- 完成。問題帳本第 12 則（建置編譯器由 WCC386 改為 WPP386，修正的 commit 是第 89 張的 `7754e710`）。15 個已合併的單位全部要求重看後逐一量測：機器碼以 `code_compare` 比較換編譯器前的最後一個 commit 與主線建置，與原版的距離以 `tools/compiler_id/` 的 `compile.py build`、`survey.py` 在兩個 commit 各量一次。

  | 單位 | 機器碼 | 距離（WCC386 → WPP386 → 重看後） | 結果 |
  | --- | --- | --- | --- |
  | `fd2_blit_rectangle` | 不變 | 0 → 0 | `verified` |
  | `fd2_blit_sprite_with_decoded_pixels`（4 個成員） | 不變 | 0 → 0 | `verified` |
  | `fd2_decode_dialog_pixel_byte`（現為上一列單位的成員） | 不變 | 0 → 0 | `verified` |
  | `fd2_calc_magic_damage` | 不變 | 59 → 59 | `verified` |
  | `fd2_ail_set_alloc_fnptr`（現為 `dllload.c` 的 `MEM_use_malloc`） | 不變 | 0 | `verified` |
  | `fd2_dpmi_lock_region`（現為 `dllload.c` 的 `VMM_lock_range`、`VMM_unlock_range`） | 不變 | 0 | `verified` |
  | `fd2_check_char_status_immunity`（成員 `fd2_check_char_is_flying`） | 改變 | 17 → 0 | 與原版逐條相同，不改 |
  | `fd2_mark_char_as_dead` | 改變 | 6 → 0 | 與原版逐條相同，不改 |
  | `fd2_blit_animated_tile_at_pos` | 改變 | 20 → 12 → 0 | 改寫 |
  | `fd2_blit_money_digit_sprite` | 改變 | 7 → 16 → 0 | 改寫 |
  | `fd2_score_spell_candidate` | 改變 | 171 → 111 → 39 | 改寫 |
  | `fd2_scatter_sprite_around_origin_with_random_offset` | 改變 | 49 → 36 → 24 | 改寫 |
  | `fd2_ai_score_item_use` | 改變 | 85 → 66 → 54 | 改寫 |
  | `fd2_compute_equipped_stats_with_item_preview` | 改變 | 50 → 65 → 58 | 改寫 |
  | `fd2_read_tile_attribute_at_pos` | 改變 | 54 → 54 → 54 | 改寫（指令形式對上原版，距離不變） |

- 7 個改寫在主線依「不經合併佇列的改動」一次處理，行為不變。關卡：建置 0 警告、組語逐條比對通過；機器碼比對正好這 7 個函式不同、資料相同；靜態 review 紀錄更新後點名 `failures 0`；整局差分 `ch04_town_menu` 20/20、`ch26_end_turn` 5/5 一致（改變的區塊沒被執行到的 `fd2_ai_score_item_use`、`fd2_blit_animated_tile_at_pos`、`fd2_score_spell_candidate` 與沒有呼叫者的 `fd2_scatter_…` 原本就在「只做靜態 review」清單）；三份模擬差分規格通過；時序規格 `blit_animated_tile_at_pos.md` 10430 種指紋、新增的 `blit_money_digit_sprite.md` 5 種指紋全部相等；golden 4 個場景通過，單元測試不在範圍內。baseline 已更新，主線建置已存進共用快取。`fd2_scatter_…` 的標頭改了，已同步到 Ghidra 並匯出快照。
- 工具的限制：`problems.py` 只有經合併佇列再合併、或 `verified` 兩種方式能讓待重看的單位回到完成。這 7 個單位是在主線直接改的，所以改完後以 `verified` 記錄，依據寫明改了什麼與改寫的 commit 標題；`verified` 的 commit 訊息固定寫「不需要改動」，指的是改寫之後。
- `fd2_blit_money_digit_sprite` 是時序敏感的一般 C 函式，先前走快速通道所以沒有時序規格；這次機器碼改變，依關卡補寫規格。
- 重看得到的寫法對應整理在 `rebuild_info/original_compiler.md`「原版的指令對應的寫法」（有號取餘數、`(float)` 乘 double 字面值避免對齊框架、結構成員位移最後加、分成兩個敘述、位元組遮罩後才擴展、`if`／`else` 的排列），供第 3 階段的改寫者使用；[第 97 張](97-wpp386-quirks-and-phase3-prompts.md)改寫提示時指向它。重建版還有 `fd2_recalculate_combat_stats`、`fd2_render_circle_anim_row` 兩個函式帶著原版沒有的對齊堆疊框架，由它們自己的第 3 階段單位（[第 36 張](36-phase3-rewrite-all-functions.md)）處理，已記在兩張票的 Comments。
