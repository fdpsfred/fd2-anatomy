# 57：fd2_animate_warp_in_expand 改名 fd2_animate_warp_light_fade_out，fd2_animate_warp_out_collapse 改名 fd2_animate_warp_light_rise

## 提議寫法

1. 函式（0x22656，`src/spell/spellcin.c`，原型在 `src/include/spell.h`）改名 `fd2_animate_warp_light_fade_out`，參數型別與順序不變。定義的參數名改成與呼叫者相同的 anim_tile_x、anim_tile_y、snapshot、circle_x、circle_y、portal_sprite、palette_remap（已在提出者的 worktree）。
2. 同一組的另一步（0x22547）改名 `fd2_animate_warp_light_rise`；`enum warp_out_collapse_anim` 改名 `warp_light_rise_anim`，`WARP_OUT_COLLAPSE_LAST_FRAME` 改名 `WARP_LIGHT_RISE_LAST_FRAME`，值 5 不變。
3. 備案：只做第 1 項。

## 理由與 asm 位址（提出者）

- 0x22656 沒有展開：10 個畫格傳給 fd2_render_filled_circle_band_anim 的引數除了第 6 個都相同（圓心欄 0x2269D、圓心列 0x2269C、半徑 0xB 0x2269A、起始列 0 0x22698、結束列 0xC0 0x22693）；迴圈在 0x2266C、0x226DF-0x226E3。
- 每格只換換色表：0x22670-0x2267C 取 [0x53A6D] 位移表的第 0～9 項，0x22692 推入；套用後的平均亮度逐格趨近恆等對應，所以是光逐漸淡出。
- 不是「傳入目的地」專用：呼叫者 fd2_animate_warp_teleport_char 不分離開或到達，每次都在改寫座標之後呼叫它（0x2244E）。
- 0x22547 沒有收縮：圓心與半徑固定（0x225EF-0x225F2），起始列是 (cy / 5) × 畫格計數（0x225DD-0x225EB），計數由 5 遞減到 0，帶狀區往上伸長；換色表由第 5 項到第 0 項（0x225B5-0x225C1），逐格變亮。
- 第 1 階段後續事項第 122 則。

## 相關的 key

M:00022678:R、I:00022693:0、I:00022698:0、I:0002269a:0、S:0002269d:R、S:00022668:R、I:000226e0:1（fd2_animate_warp_light_fade_out）；I:000225ab:1、I:000225dd:1（fd2_animate_warp_light_rise）。

## 提出者

單位 fd2_animate_warp_in_expand 的改寫者（第 64 張），worktree HEAD bc0956d37c9fb12c900f3cc58b7c66c060c100b5。

## 狀態

通過（第 1、2 項照案；第 3 項備案不需要）。審核者：詞彙補充請求審核 agent（Ghidra 對齊佇列）。四個名稱在主線以 `rename.py` 轉錄；參數名與函式標頭由各單位在 worktree 做。意義被推翻（「崩解／收縮」改為「光柱升起」，「展開」改為「光柱淡出」），要重看的單位見「受影響的函式」。

## 審核結果

審核者獨立讀了 0x22253-0x2246B、0x22547-0x22651、0x22656-0x226E9 的全部指令，畫圓函式 0x22046 的行為依第 56 則審核過的結果：

- 0x22656：迴圈中只有 EBX（畫格計數）與由它算出的 ESI（換色表位址）會變；圓心、半徑、起始列、結束列十格相同，被改色的範圍不變。與提出者相符。
- 亮度：審核者另以 FDOTHER.DAT 資源 3 與資源 0 的色盤重算（對 256 個色盤索引以 0.299／0.587／0.114 加權平均，權重與提出者不同，所以絕對值略有差異）。恆等對應是 28.50，表 0～9 依序是 39.59、38.85、37.70、36.74、34.92、34.08、33.03、31.83、30.88、29.78，嚴格遞減並趨近恆等。0x22656 由表 0 到表 9 是淡出，0x22547 由表 5 到表 0 是變亮。
- 0x22547：半徑固定 0xB，起始列在第一格是 (cy / 5) × 5（cy 往上不超過 4 列），最後一格是 0。起始列同時限制圓的上緣，所以畫面是光由圓心列往上長到視窗頂端。沒有任何隨畫格變小的量。
- 「rise」與「fade out」所在的時機：0x22348 呼叫前者，之後 0x22359、0x2235F 改寫座標，0x22388 以前者的回傳值（換色表 0）重畫，0x2240E 逐列更新該格，最後 0x2244E 呼叫後者。同一個順序用在離開（fd2_cast_spell_17_teleport 的 0x221FD、fd2_chapter_27_end 的 0x2541F）與到達（0x2223F、0x25535、0x33FA6），所以 warp-out／warp-in 的說法也不成立。
- 另一個單位 fd2_animate_warp_out_collapse 的改寫（bb814e49c）獨立得到同樣的結論，兩個名稱用同一個主詞 light，前後一致。

**通過。**

## 套用的分工

審核者在主線做的（同一個 commit）：

1. `rename.py` 四次：src/、tests/、紀錄（兩個函式的 classify／functions 紀錄改檔名）、`tests/wgd/blocks` 名單、改名紀錄與 Ghidra（兩個函式名、enum 名與成員名）。
2. `src/include/spell.h` 的 `enum warp_circle_geometry` 註解：「its two steps」「drawn around the warping character」改成兩個光的步驟、光底部的圓（圓心是游標所在的畫面格，0x222EA-0x22302）；`params_gfx_rndscene.md` 的引文同步。
3. 舊說法：`params_gfx_rndscene.md` 第 2 項「收縮」「展開」、`params_spell_spellcin.md` 第 3 項標題「收縮動畫」、`tests/testglob.c` 替身說明的「open/collapse/expand frames」。
4. 知識庫：`program_info/spell.md` 的傳送動畫一項（含 `rename.py` 列為 `left` 的兩行）、`resource_info/codecs.md`「傳送門開啟／崩解」。
5. `rename.py` 列出的其他 `left` 不改：`tools/code_emit/data/routing.json`、`tools/src_refine/data/src_info.json`、`tools/src_refine/data/src_info_by_name.json`，都是先前階段的產出紀錄。
6. 關卡：建置通過；`hash_check.py` 的 sha256 等於 baseline，`eqcheck.py` 為 STRICT 相同，baseline 不必更新；`rollcall.py --overlap --transcribed`、`transcribe.py --complete --settled`、`renames.py`、`data_rollcall.py --complete` 沒有失敗；沒有 error bookmark；`ghidra_align.py` 的報告沒有這個 enum 的列。

由單位 fd2_animate_warp_in_expand 的改寫者在 worktree 做的（先接上主線；預期不影響行為）：

1. 第 1 項的參數名、本體與函式標頭，續行縮排對齊新名。
2. 自己的紀錄與 `tests/timing/` 規格改用新名；`functions/` 紀錄第 1、2 個參數的「目的格」改成「動畫所在格」（離開時它是原位置，0x221E6-0x221FD）。
3. 接上主線時 `program_info/spell.md` 與 `params_gfx_rndscene.md` 的同一段若衝突，以主線為準。

由單位 fd2_animate_warp_out_collapse 的改寫者在 worktree 做的：接上主線、它的標頭與紀錄改用新名；`src/include/spell.h` 的 `enum warp_light_rise_anim` 註解改用它定義的參數名；`program_info/spell.md` 的同一段以主線為準。

由這個單位合併後的 Ghidra 對齊做的：0x22656 的參數名與 plate。0x22547、0x22253、0x22470 的 plate 隨各自單位的對齊改寫。

## 受影響的函式

- fd2_animate_warp_teleport_char：`src/spell/spellcin.c` 標頭「the unit collapses into a shrinking circle」「the circle expands again」「before the collapse」；`review/` 紀錄 00022355-0002235f 一列「收縮動畫之後」。
- fd2_animate_warp_portal_open_at：`src/spell/spellcin.c` 標頭「before the unit collapses into the portal」；`functions/` 紀錄第 1、2 個參數的「目的格」。
- fd2_animate_warp_light_rise（單位 fd2_animate_warp_out_collapse）：主線的標頭仍寫 collapse、shrinking filled circle、warp-IN initial sprite state；它的 worktree 已改寫，還沒合併。

讀過而不必重看的：

- 換色表、圓心與快照的去向：fd2_render_filled_circle_band_anim、fd2_render_circle_anim_row、fd2_apply_palette_remap_run、fd2_blit_sprite_with_decoded_pixels、fd2_blit_rectangle、fd2_wait_n_bios_ticks 的說法沒有沿用收縮或展開；fd2_render_filled_circle_band_anim 的標頭已寫成光柱。
- 呼叫鏈：fd2_cast_spell_17_teleport、fd2_cinematic_warp_char_to_tile、fd2_chapter_27_end、fd2_chapter_29_end、fd2_chapter_30_init、fd2_chapter_event_handler_52__ch30_major_cinematic 的標頭與紀錄只說傳送、離開與到達。
- fd2_roll_stat_gain_and_show_message：只提到共用結尾。
