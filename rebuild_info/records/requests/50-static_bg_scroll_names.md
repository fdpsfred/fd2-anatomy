# 50：fd2_scroll_text_screen_up_by_lines 改名 fd2_scroll_static_bg_down_by_rows，全域、enum 與參數一併改名

## 提議寫法

1. 函式（0x24D22）：`void fd2_scroll_static_bg_down_by_rows(uint32 rows);`，參數 lines 改名 rows，型別不變。
2. 全域（0x51A10，`uint8`，初值 1）：`data_fd2_graphics_text_scroll_pending_line_count` 改名 `data_fd2_graphics_static_bg_scroll_row_count`。
3. enum（`src/include/dialog.h`，Ghidra 的 `/fd2/dialog`）：`text_scroll_command` 改名 `static_bg_scroll_command`，成員 `TEXT_SCROLL_RUN_PENDING` 改名 `STATIC_BG_SCROLL_RUN`（值 0），註解改寫。
4. `src/include/rsrc.h` 的 `FDOTHER_CH24_BG` 註解改成 `scrolling forest background of CH24`，常數名不變。
5. 備案：enum 與全域不改時，只改第 1、4 項。

## 理由與 asm 位址（提出者）

- 內容往下移：0x24D86-0x24D94 的 EBX 從 0xBF − N 起，0x24DC4 每圈 DEC，到 0 為止；每圈把第 i 列搬到第 i + N 列（0x24D9D-0x24DBC）。底部 N 列先存下（0x24D59-0x24D7E），最後放到第 0 列（0x24DC9-0x24DDE）。
- 第 0 列是畫面頂端：fd2_composite_battle_tile_map 0x120C6-0x120FE 以 [0x53AFF] 為來源呼叫 fd2_blit_rectangle，來源與目的每列各加自己的列距（0x11ECE-0x11EE7）。
- 捲的不是文字：fd2_load_chapter_background_layers 0x107EF-0x1081B 把 FDOTHER.DAT 第 0x2A 筆解進 [0x53AFF]，是 312 × 192 的森林圖；沒有程式把文字畫進這個緩衝區。
- 0x51A10 只有本函式讀寫，捲動後不清除，每次沿用，不是「pending」。
- 參數以 32 位元與 0 比較（0x24D2E），非 0 時只存低 byte（0x24D35-0x24D39）；單位是像素列。
- 第 1 階段後續事項第 7、383 則。

## 相關的 key

I:00024d2e:1、S:00024d2e:R、S:00024d35:R、I:0001083b:0、I:000120af:0。

## 提出者

單位 fd2_scroll_text_screen_up_by_lines 的改寫者（第 64 張），worktree 分支接在主線 942b10c9b。

## 狀態

通過（第 1～4 項）。審核者：詞彙補充請求審核 agent（Ghidra 對齊佇列）。四個改名在主線以 `rename.py` 轉錄；參數名由提出的單位在 worktree 做。意義被推翻（「文字往上捲、待捲動的行數」改為「CH24 的背景圖往下捲、每次捲動的列數」），要重看的單位見「受影響的函式」。

## 審核結果

審核者獨立讀了 0x24D22、0x24C1E、0x10652、0x11EEE、0x11EB0、0x4E63D 的全部指令與交叉參考：

- 方向：0x24DB9-0x24DBC 的目的是「第 i 列起點 + N × 0x138」，來源是第 i 列，i 由 0xBF − N 遞減到 0，所以每列往較大的列號移。緩衝區由 fd2_rle_blit_sprite 從第 0 列起逐列往下解碼（0x4E6EB `ADD EDI,EDX`），再由 fd2_blit_rectangle 以同樣的列序複製，列號大就是畫面下方。畫面上看到的是往下捲，底部 N 列從頂端繞回。
- 內容：審核者自己以 0x4E68C-0x4E6F4 的四種 run 解出 FDOTHER.DAT 第 0x2A 筆，312 × 192，整張是重複的俯視森林，沒有文字。[0x53AFF] 的交叉參考只有 fd2_load_chapter_background_layers、fd2_composite_battle_tile_map 與本函式；在章節索引 0x17 時寫入緩衝區的只有上述解碼與本函式的 memmove。fd2_chapter_24_end 的兩段對話輸出到 0xA0000（0x24C3F、0x24CA0）。
- 0x51A10：交叉參考只有本函式的一寫（0x24D39）五讀（0x24D41、0x24D59、0x24D86、0x24DAC、0x24DC9）。捲動後沒有清除，載入背景時（0x1083B）以當時的值捲動一次，之後每個 tick（0x120A7-0x120B1）沿用同一個值。
- 值的去向：列數只由 fd2_chapter_24_end 產生（EDI，第一段 2～9、第二段 10～14，0x24C82、0x24CF3），經參數存進 0x51A10，只在本函式中使用，不再流到別處。參數 0 由 0x1083B、0x120AF 產生。
- 呼叫點共四處：0x1083D、0x120B1、0x24C82、0x24CF3。

判斷：

- 函式名、全域名、enum 與成員名：通過。舊名的 text、up、pending 都與 asm 矛盾；static_bg 與緩衝區的名稱 `data_fd2_graphics_static_bg_buffer_ptr` 一致。
- 參數名 rows：通過，由單位在 worktree 與本體一起改。
- `FDOTHER_CH24_BG` 的註解：通過。
- enum 的註解開頭寫成「Argument of ...」而不寫參數名，主線的參數還叫 lines 時也成立。

**通過。**

## 套用的分工

審核者在主線做的（同一個 commit）：

1. `rename.py` 四次，依序是函式、全域、enum、enum 成員：改了 src/、`tests/testglob.c`、`tests/timing/composite_battle_tile_map.md`、`tests/wgd/blocks/ch24_*.txt`、紀錄（本函式的 classify／functions 紀錄改檔名）、改名紀錄與 Ghidra 的函式、標籤、enum 與成員。
2. `src/include/dialog.h` 的 enum 註解、`src/include/rsrc.h` 的 `FDOTHER_CH24_BG` 註解；`src/rsrc/rsrc.c` 中 0x53AFF、0x53B03 兩個全域的註解。
3. Ghidra：0x51A10、0x53AFF、0x53B03 的 plate 與 0x539F8 的 pre 註解改成同樣的說法。
4. 資料物件紀錄：`params_dialog_dialog.md`（行數改成列數、enum 註解）、`base_work_area_geometry.md`、`param_fd2_load_dat_resource.md` 第 45 行、`rest_rsrc_rsrc.md` 第 39 行。
5. 知識庫：`chapters/_index.md`、`chapters/chapter_24.md`、`program_info/dialog.md`、`program_info/gfx.md`、`program_info/rsrc.md`、`resource_info/fdother.md`。`chapter_24.md` 的「全暗」一併改正：最後一次傳入的減亮量是 59（0x24CC1、0x24CE5），清成全黑的是 0x24D0B 的 memset。
6. `rename.py` 列出的 `left` 中，不改的：`tools/code_emit/data/routing.json`、`tools/data_emit/data/data_routing.json`、`tools/src_refine/data/src_info.json`、`tools/src_refine/data/src_info_by_name.json`，都是先前階段的產出紀錄。`param_fd2_load_dat_resource.md` 第 238 行引述轉錄當時的原始碼行，也不改。
7. 關卡：建置通過；`hash_check.py` 的 sha256 等於 baseline，`eqcheck.py` 為 STRICT 相同，baseline 不必更新；`rollcall.py --overlap --transcribed`、`noprobe.py rollcall`、`asmdecl.py --rollcall`、`renames.py` 沒有失敗；`ghidra_align.py` 沒有這個 enum 與這三個全域的列；沒有 error bookmark。

由單位 fd2_scroll_text_screen_up_by_lines 的改寫者在 worktree 放進改寫的 commit 的（先接上主線；預期不影響行為）：

1. `src/include/dialog.h` 的原型與 `src/dialog/dialog.c` 的定義：參數 lines 改名 rows。
2. `src/dialog/dialog.c`：函式標頭（scroll-up、「content visually moves up」、pending line count、cylinder scroll、Mode A／B 的 lines）與 0x51A10 的註解改成往下捲、列數、沿用到下次設定。標頭的「3 callers」是三個函式、四個呼叫點。
3. `tests/testglob.c`：本函式的兩段註解，與沒有任何檔案使用的 `g_scroll_text_calls`、`g_scroll_text_last_arg`（刪除，並改正說它們被 rsrc／dialog 測試使用的那句）；改完跑單元測試。
4. 本函式的 classify／functions 紀錄中「行數」「待捲動行數」改成列數；`params_dialog_dialog.md` 第 30、95 行的 `lines` 隨參數名改成 `rows`。
5. 參數的低 byte 截斷（0x24D35）照舊保留。

## 受影響的函式

- fd2_composite_battle_tile_map：`src/gfx/rndscene.c` 第 1474 行「Background that scrolls up」應為往下；`classify/` 的 I:000120af:0「待捲動行數」應為每次捲動的列數。
- fd2_load_chapter_background_layers：`src/rsrc/rsrc.c` 第 96-99 行「the text scroll of the chapter is armed」，0x1083B 傳 0 是當場把背景往下捲一次，不是預備，也不是文字；`classify/` 的 I:000107d4:1、I:000107dd:0、I:000107ef:0、I:0001080b:0「文字捲動背景」與 I:0001083b:0「待捲行數」。
- fd2_chapter_24_end：`src/field/chend2.c` 第 571-576 行「Text-scroll cinematic」「scrolls text lines 2..9／10..14」，實際是把背景每次捲動的列數設成 2～9、10～14，「full fade-out」見第 1 階段後續事項第 383 則；區域變數 line；`classify/` 的 I:00024c5a:1、I:00024c7c:1、I:00024ced:1「待捲動列數」。
