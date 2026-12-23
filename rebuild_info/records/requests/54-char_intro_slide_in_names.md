# 54：fd2_play_char_intro_zoom_anim 改名 fd2_play_char_intro_slide_in_anim，參數一併改名

## 提議寫法

1. 函式（0x29164，`src/anim/anicine.c`，原型在 `src/include/anim.h`）改名 `fd2_play_char_intro_slide_in_anim`，參數型別與順序不變。
2. 參數：char_unit_id → char_idx；mode_flag → skip_other_unit；char_sprite → char_sheet；char_sprite2 → other_sheet；workspace 不變；bg_sprite → backdrop；name_banner_sprite → foreground。
3. 備案：函式名不改時，只改參數名。

## 理由與 asm 位址（提出者）

- 沒有縮放：兩個迴圈的計數都從 8 遞減到 0（0x29197、0x2920C-0x2920F；0x292A6、0x292E8-0x292EB），每畫格只有「計數 × 10」的水平位移（0x291A5-0x291A8 相加；0x2931F-0x29324 相減）與「計數 × 6」的減亮量（0x291F9、0x292D5），沒有倍率參數。
- 第 3、4 個參數是精靈表：都是 fd2_blit_indexed_sprite 的第 1 個參數，另外推入精靈索引 0（0x291C9-0x291CF、0x29245-0x2924B、0x29327-0x2932D、0x29348-0x2934E）。第 4 個是另一方單位的待機表。
- 第 2 個參數只與 0 比較（0x29232、0x2927E、0x29335），非 0 時不畫另一方單位；team 0 的分支另外不把第 7 個參數畫進背景緩衝區（0x2927E-0x2929E）。
- 第 6 個參數是列距 0x140 的 320 × 200 緩衝區（0x29220、0x29300 的來源，0x2925F、0x2928C 的目的地）。
- 第 7 個參數是 TAI.DAT 的圖層，不是名牌：畫在 (0xA4, 0x9D)（0x291AB-0x291B9、0x29263-0x29271、0x29290-0x2929E）。
- 第 1 階段後續事項第 173、174 則。

## 相關的 key

S:00029176:R、S:00029232:R、S:0002927e:R、S:00029335:R、S:000291cb:R、S:00029329:R、S:00029247:R、S:0002934a:R、S:00029220:R、S:0002925f:R、S:0002928c:R、S:00029300:R、S:000291b5:R、S:0002926d:R、S:0002929a:R、I:000291a5:2、I:0002931f:2、I:000291f9:2、I:000292d5:2。

## 提出者

單位 fd2_play_char_intro_zoom_anim 的改寫者（第 64 張），worktree HEAD 33261f070b060d507f1805064e2de68fdd0c7da9。

## 狀態

通過（第 1 項照案；第 2 項把第 7 個參數改成 `platform`，其餘照案）。審核者：詞彙補充請求審核 agent（Ghidra 對齊佇列）。函式改名在主線以 `rename.py` 轉錄；參數名由提出的單位在 worktree 做。意義被推翻（「縮放登場」改為「水平滑入」，「名牌／施法背景」改為「地形底座」），要重看的單位見「受影響的函式」。

## 審核結果

審核者獨立讀了 0x29164-0x29356、0x2935B-0x2939C 的全部指令：

- 參數位置：四次 PUSH 後第 1 個參數在 [ESP+0x14]。逐處扣掉已推入的 dword，0x291CB／0x29329 是第 3 個，0x29247／0x2934A 是第 4 個，EDI（0x29172）是第 5 個，0x29220／0x2925F／0x2928C／0x29300 是第 6 個，0x291B5／0x2926D／0x2929A 是第 7 個，與提出者相符。
- 動作：team 非 0（0x2918A-0x29191）時精靈畫在工作區起點 + 計數 × 10，推到畫面的是起點起的 320 欄，所以由右往左滑到定位；team 0 時畫在工作區 + 0x140 − 計數 × 10，推到畫面的是 +0x140 起的 320 欄，由左往右滑。減亮量由 48 降到 0，由暗轉亮。沒有縮放。
- 第 7 個參數是什麼：審核者以 0x4E63D 的四種 run 解出 TAI.DAT 全部 56 筆，40 筆可繪製的都是約 155 × 42 的橢圓地形平台（草地、木板、石磚、雪地、岩漿格網等），其餘 16 筆是 10 × 3 的空白圖。team 非 0 的分支每畫格先畫它（0x291B9）、再以同一個位移畫單位（0x291CF），平台跟著單位一起滑入；team 0 的分支把它畫進背景緩衝區（0x2929E），之後兩個單位都畫在上面。它是畫面右側單位腳下的地形底座。
- 呼叫者共 6 個：0x27ADA、0x2816D、0x288F3、0x28E76、0x2AB12、0x2C675。第 7 個參數都來自 TAI.DAT 的載入。旗標固定為 1 的有三個：0x2816D 與 0x2C675 的第 4 個參數傳 0，0x288F3 傳與第 3 個參數相同的表（0x288E5、0x288E9）；三者都不會讀到它。

判斷：

- `fd2_play_char_intro_slide_in_anim`、char_idx、skip_other_unit、char_sheet、other_sheet、backdrop：通過。skip_other_unit 在 team 0 時另外略過底座，依提議寫在函式標頭。
- `foreground` 不採用，改用 `platform`：它畫在單位的下面而不是前面，圖的內容也是底座；「前景」會讓讀者以為它蓋住單位。

**通過。**

## 套用的分工

審核者在主線做的（同一個 commit）：

1. `rename.py` 一次：src/、tests/、紀錄（本函式的 classify／functions 紀錄改檔名）、改名紀錄與 Ghidra 的函式名；五個呼叫點的續行縮排對齊新名。
2. `src/table/strtab.c` 中 0x52393 的註解與 Ghidra 同一位址的 pre 註解改成地形底座；`src/include/anim.h` 的 `FIGANI_SHEET_IDLE` 註解「zoom-in layer」改成「intro slide-in」，`consts_figani_resource.md` 的引文同步。
3. `param_fd2_load_dat_resource.md` 第 182 行；`tests/func_io/`、`tests/timing/` 中 rle_blit_sprite、rle_blit_with_palette_remap 四份規格的「名牌」改成「地形底座」。
4. 知識庫：`resource_info/tai.md`、`resource_info/codecs.md`、`resource_info/fdshap.md`、`program_info/anim.md`。
5. `rename.py` 列出的 `left`：`program_info/anim.md` 第 17、60 行改成新名並改正說法。不改的是 `tools/code_emit/data/emit_issues.json`、`tools/code_emit/data/routing.json`、`tools/src_refine/data/src_info.json`、`tools/src_refine/data/src_info_by_name.json`，都是先前階段的產出紀錄。
6. 關卡：建置通過；`hash_check.py` 的 sha256 等於 baseline，`eqcheck.py` 為 STRICT 相同，baseline 不必更新；`rollcall.py --overlap --transcribed`、`transcribe.py --complete --settled`、`renames.py`、`data_rollcall.py --complete` 沒有失敗；沒有 error bookmark。

由單位 fd2_play_char_intro_zoom_anim 的改寫者在 worktree 放進改寫的 commit 的（先接上主線；預期不影響行為）：

1. `src/include/anim.h` 的原型與 `src/anim/anicine.c` 的定義：`void fd2_play_char_intro_slide_in_anim(uint32 char_idx, uint32 skip_other_unit, uint32 char_sheet, uint32 other_sheet, uint32 workspace, uint32 backdrop, uint32 platform);`，以及本體。
2. 函式標頭：zoom、TOP-HALF／BOTTOM-HALF（實際是合成工作區的左半邊／右半邊）、static character layer、name banner 的說法。
3. `tests/testglob.c` 第 1938 行起替身的參數名。

由各單位在自己的重看中做、不必再提請求的：`fd2_execute_combat_hit_cinematic` 與 `fd2_animate_bg_zoom_transition_out` 的參數 name_banner_sprite 改成 platform（原型在 `src/include/anim.h`），`fd2_play_figani_animation_loop` 的參數 bg_layer_b 改成 platform。

由這個單位合併後的 Ghidra 對齊做的：0x29164 的參數名與 plate（plate 的簽章仍寫舊函式名與 weapon_sprite）。其他函式的 plate 隨各自單位的對齊改寫。

## 受影響的函式

- fd2_play_figani_char_intro_animation：`src/anim/anicine.c` 第 193、202、209 行「name banner」「zoom the pose in」；載入的是 `TAI_EMPTY`，不畫任何像素。
- fd2_play_full_combat_cinematic：`src/anim/anicine.c` 第 355 行「zoom in」；第 332、336、340、364 行的 foreground overlay 與區域變數 foreground、foreground_idx 是地形底座。
- fd2_execute_combat_hit_cinematic：`src/anim/anicine.c` 第 793、800、903、1042 行的參數 name_banner_sprite；`emulation/` 紀錄第 17 行「名牌圖」。
- fd2_play_figani_animation_loop：`src/anim/anicine.c` 第 1086 行「second cast background」與參數 bg_layer_b；`functions/` 紀錄第 13 行與 `classify/` 的「第二張施法背景」。
- fd2_animate_bg_zoom_transition_out：`src/anim/anispell.c` 第 173、193、196、216、232、236 行的 name banner；`tests/testglob.c` 第 1424-1455 行替身的 name_banner。
- fd2_play_class_promotion_cinematic：`src/anim/anispell.c` 第 263、323 行「zoom-in slide」與區域變數 zoom_iter；它自己的迴圈同樣只有計數 × 10 的位移與計數 × 6 的減亮。
- fd2_play_final_chapter_30_ending：`src/anim/aniend.c` 第 710、726、824 行的 zoom 與 name banner、區域變數 banner_sprite；`functions/` 紀錄第 12 行「縮放動畫」、第 21 行「選上下半」；`review/` 中的 banner_sprite。
- fd2_execute_special_attack_skill：`src/spell/spellcin.c` 第 962、974 行的 foreground overlay 與 mode flag、第 1121 行註解、區域變數 caster_fg；`classify/` 的 S:00027ae2:R「第二張施法背景」。
- fd2_execute_summon_spell_cast：`src/spell/spellcin.c` 第 1271 行「Caster intro zoom」；`classify/` 的 S:00028062:W、S:00028069:W、S:0002815b:R、S:00028175:R、S:00028463:R「TAI.DAT 施法背景圖像」。
- fd2_rle_blit_sprite：`src/gfx/blitspr.c` 第 429 行「backgrounds and banners」。
- fd2_rle_blit_with_palette_remap：`src/gfx/blitspr.c` 第 1069 行「the TAI.DAT banner」。

讀過而不必重看的：fd2_play_spell_cast_sequence（變數 tai_resource 與紀錄都是中性寫法）、fd2_animate_bg_zoom_transition_in（不接收這個值）、fd2_load_dat_resource、fd2_blit_indexed_sprite。
