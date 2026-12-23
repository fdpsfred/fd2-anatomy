# 56：fd2_render_filled_circle_band_anim 的參數名稱與型別

## 提議寫法

1. `src/include/gfx.h` 的原型改成 `void fd2_render_filled_circle_band_anim(int cx, int cy, int r, int start_row, int end_row, uint8 *palette_remap_src);`（原為 `uint32 col_center, uint32 bottom_row, uint32 radius_factor, int top_row, int row_loop_end, int palette_remap_src`），與同檔的 `fd2_render_circle_anim_row` 一致。
2. `CIRCLE_BAND_RADIUS_SCALE` 的註解「Radius factor to half-width scale of the fully filled middle band」改成「Half width of the band above the circle's centre, as a multiple of the radius」，位址說明與值 1.6 不變。
3. 連帶改動由單位在 worktree 做：`src/gfx/rndscene.c` 的定義、標頭與本體，`src/spell/spellcin.c` 六個呼叫的引數轉型，`tests/testglob.c` 的替身。
4. 備案：第 6 個參數維持 int，只改前五個。

## 理由與 asm 位址（提出者）

- 第 1 個參數是圓心欄 cx：0x22054 讀進 EBP，0x2206E、0x22092 當兩次 `fd2_render_circle_anim_row` 的第 1 個參數；0x220B2-0x220B4 算 cx − 半寬，0x220CA-0x220DB 算右側裁切。
- 第 2 個參數是圓心列 cy：0x2206A、0x2208E 當兩次的第 2 個參數，0x22084 當第二次的起始列，0x220FB 是帶狀區的結束列（不含）。
- 第 3 個參數是半徑 r：0x22066、0x2208A 當兩次的第 3 個參數；0x2209F-0x220AE 另外算出半寬 trunc(r × 1.6)，寫回同一個堆疊槽。
- 第 4 個參數是起始列（0x22060、0x2209B、0x220F1），第 5 個參數是結束列、不含（0x2205C、0x22080）。
- 號性：0x2209F `FILD dword`，0x220B8-0x220BA、0x220CC-0x220D2、0x220FB-0x220FF 都是有號比較，牽涉 cx、r、cy。
- 第 6 個參數是以 byte 值為索引的色彩重對應表位址：0x22058、0x2207C 傳成 `fd2_render_circle_anim_row` 的第 7 個參數，0x22107 傳成 `fd2_apply_palette_remap_run` 的第 1 個參數；沒有算術或比較。
- 試做：整份建置後本函式 64 條指令與原版逐條相同，五個呼叫者的機器碼不變。
- 第 1 階段後續事項第 108、109 則。

## 相關的 key

S:00022054:R、S:00022058:R、S:0002205c:R、S:00022060:R、S:00022066:R、S:0002206a:R、S:0002207c:R、S:00022080:R、S:00022084:R、S:0002208a:R、S:0002208e:R、S:0002209b:R、S:0002209f:R、S:000220ae:W、S:000220f1:R、S:000220fb:R、S:00022107:R。

## 提出者

單位 fd2_render_filled_circle_band_anim 的改寫者（第 64 張），worktree HEAD 4f5f9efd2。

## 狀態

通過（第 1 至 3 項；第 4 項備案不需要）。審核者：詞彙補充請求審核 agent（Ghidra 對齊佇列）。沒有函式改名。

## 審核結果

審核者獨立讀了 0x22046-0x2211A、0x219AD-0x21A99、0x4DB9C-0x4DBB8 的全部指令：

- 參數位置：四次 PUSH 後第 1 個參數在 [ESP+0x14]。逐處扣掉已推入的 dword：第一次呼叫（0x22058-0x2206E）由右至左推入第 6、5、4 個參數、0x10、第 3、2、1 個參數；第二次（0x2207C-0x22092）只有第 5 個引數不同，是第 2 個參數（0x22084，ESP 為入口 −0x18，[ESP+0x20] 即入口 +8）。與提出者相符。
- 被呼叫者把第 1、2、3 個參數當圓心欄、圓心列、半徑用：處理的列嚴格在 cy − r 與 cy + r 之間（0x21A23-0x21A35），半寬由 r × r − dy × dy 開根號得出（0x21A46-0x21A83），左端是 cx − 半寬（0x21A87-0x21A89）；第 5、6 個參數是列游標的起點與有號上限（0x219C6、0x21A19-0x21A1D）。
- 帶狀區的列是 start_row 到 cy − 1（ESI 由 0x2209B 起，0x220FB-0x220FF 到 cy 為止），寬度固定，左右各 trunc(r × 1.6) 再裁切到視窗。它在圓心以上，不是圓的「中段」；1.6 直接乘在半徑上，所以 `CIRCLE_BAND_RADIUS_SCALE` 的新註解正確，舊註解的「radius factor」「middle」不對。
- 六個呼叫處（0x21F4C、0x21FE0、0x22388、0x225F6、0x226A1、0x246C7）的呼叫者傳入的都是圓心像素座標、半徑、起始列、0xC0 與換色表位址。
- 號性與指標型別成立；`uint8 *` 與 `fd2_render_circle_anim_row` 的同名參數相同。`fd2_apply_palette_remap_run` 的第 1 個參數在 gfx.h 是 uint32，所以帶狀區迴圈的呼叫仍需 `(uint32)palette_remap_src`，這個原型不在本則改。
- 提出者的指令比對是 worktree 的結果，審核者沒有重做，由單位的關卡把關。

**通過。**

## 套用的分工

原型不能單獨在主線改：src/ 的定義與呼叫仍是舊型別，建置會失敗。第 2 項的註解與原型同屬一次改動，也交給單位。主線沒有改 src/ 與 Ghidra。

審核者在主線做的：`rebuild_info/records/data/params_gfx_rndscene.md` 第 2 項「上下兩段圓弧」「中段帶寬是 trunc(r × 1.6)」的說法依 asm 改正（第一次呼叫的範圍是起始列到結束列，第二次從圓心列起；trunc(r × 1.6) 是圓心以上帶狀區的半寬）。

授權單位 fd2_render_filled_circle_band_anim 的改寫者在 worktree 接上主線後一併做的：

1. `src/include/gfx.h`：第 804 行的原型、第 628-631 行的註解，依提議寫法。
2. `src/gfx/rndscene.c`：定義、標頭與本體。標頭的 top arc／bottom arc／middle band 依上面的審核結果改寫（後續事項第 110 則）。
3. `src/spell/spellcin.c`：六個呼叫只改引數的轉型。第 490、503 行 `(uint32)radius` 改 `radius`、`(int)remap` 改 `(uint8 *)remap`；第 611-612 行 `(uint8 *)palette_remap`；第 755-756、814-815 行 `(uint8 *)sprite_addr`；第 915-916 行 `(int)sprite_addr` 改 `(uint8 *)sprite_addr`。呼叫者自己的名稱與型別不動。
4. `tests/testglob.c` 第 154-159 行的替身改成同一個原型；要編譯確認。

由這個單位合併後的 Ghidra 對齊做的：

- 0x50208 的資料註解（plate）中「Radius factor to half-width scale of the filled middle band」改成「Half width of the band above the circle's centre, as a multiple of the radius」。
- 0x22046 的簽章與 plate 依 src/ 更新；plate 仍寫舊的參數名與「top and bottom arcs」「radius factor for the band half-width」。

## 意義被推翻而受影響的函式

`bottom_row`（實為圓心列）與 `radius_factor`（實為半徑）的舊說法只出現在提出者自己的標頭與本體、`gfx.h` 的一處註解、`params_gfx_rndscene.md` 的一處，以及上述兩段 Ghidra 註解。其他函式沒有要重看的，所以沒有記進問題帳本。讀過的範圍：

- 以 Grep 搜尋 src/、tests/、紀錄與知識庫中 radius factor、bottom_row、col_center、row_loop_end、top arc、bottom arc、middle band 與中文的對應說法。
- 依 asm 追圓心、半徑與換色表的去向，逐一讀紀錄與 src/ 的說法：`fd2_render_circle_anim_row`、`fd2_apply_palette_remap_run`、`fd2_play_variant_b_slide_pre_effect`、`fd2_animate_warp_teleport_char`、`fd2_animate_warp_out_collapse`、`fd2_animate_warp_in_expand`、`fd2_cast_screen_wide_spell_with_fade`，以及傳入半徑的 `fd2_cast_spell_0d_variant_b`、`fd2_cast_spell_0e_variant_b`、`fd2_cast_spell_0f_variant_b`、`fd2_cast_spell_10_variant_b`、`fd2_chapter_22_end`、`fd2_chapter_23_init`、`fd2_chapter_27_init`、`fd2_chapter_27_end`、`fd2_chapter_28_init`、`fd2_chapter_30_end`。它們的紀錄都已寫成圓心、半徑與換色表。
- `src/spell/spellcin.c` 把換色表叫 sprite、把起始列上移叫 shrinking radius 的說法，與這次改掉的名稱無關，已在第 1 階段後續事項第 122、124、125 則，由各自的單位處理。
