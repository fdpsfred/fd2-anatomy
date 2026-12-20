# 47：fd2_scroll_buffer_block_with_wrap 改名 fd2_blit_battle_view_mosaic，參數 wrap_param 改名 block_size，src_buf 改成 const void *

## 提議寫法

- `src/include/gfx.h` 第 698-699 行改成：
  `void fd2_blit_battle_view_mosaic(uint32 block_size, void *dst_buf, const void *src_buf);`
  `#pragma aux fd2_blit_battle_view_mosaic modify [eax ebx ecx edx];`（modify 不變）。定義在 `src/gfx/blitspr.c`。
- 名稱以 `tools/rewrite_run/rename.py` 轉錄到 src/（blitspr.c、anicombt.c 兩個呼叫點、gfx.h、`tests/testglob.c` 第 1270 行的註解）、紀錄、區塊涵蓋名單、golden 函式名單與 Ghidra（0x4E809）。
- 連帶的改動由這個單位在 worktree 做：blitspr.c 的參數名、標頭註解，以及組語版和可攜 C 版這兩份實作。
- 備案：如果審核者認為名稱不必改，至少把參數名改成 block_size。

## 理由與 asm 位址（提出者）

- 0x4E80D-0x4E813：EBX = 第 1 個參數，EDI = 第 2 個參數（目的地），ESI = 第 3 個參數（來源）。0x4E816、0x4E81C 讓兩者都加上 0x504（第 4 列第 4 行）。
- 0x4E822-0x4E82B：`XOR EBP,EBP`、`MOV AX,0x140`、`MUL BX`、`MOV BP,AX`，列的前進量是 (uint16)(0x140 * (uint16)n)。
- 0x4E830 `MOV AH,0xC0`：共 192 列。0x4E835 `MOV CX,0x138`：每列 312 個像素。
- 內層 0x4E83B-0x4E846：`MOV AL,[ESI]`、`STOSB`，`DEC DL` 歸 0 時才 `MOV DL,BL`、`ADD ESI,EBX`：同一個來源像素連寫 n 個目的地像素之後，來源才前進 n byte。
- 外層 0x4E849-0x4E856：目的地 +8 湊成 0x140 的列距；`DEC DH` 歸 0 時才 `MOV DH,BL`、`ADD ESI,EBP`：同一來源列重複 n 列之後，來源才前進 n 列。
- 結論：結果是 n × n 方塊的馬賽克，每塊取左上角像素；全程沒有取模、沒有環繞，「scroll」「wrap」沒有 asm 依據。
- 函式對來源只讀不寫（只有 0x4E83B 讀 [ESI]），src_buf 可以加 const，不產生指令差異。
- 呼叫者 0x1F264-0x1F26C（fd2_animate_phase_banner_slide_in）與 0x1F346-0x1F34E（fd2_animate_phase_banner_slide_out）推入 EBP（方塊邊長）、ESI（目的地）、[0x53A49]（來源）。
- 第 1 階段後續事項第 490、513、517 則要求改正這個名稱和參數名。

## 相關的 key

- 函式 fd2_scroll_buffer_block_with_wrap（改名後 fd2_blit_battle_view_mosaic）@ 0x4E809：S:0004e80d:R、S:0004e810:R、S:0004e813:R、M:0004e83b:R、M:0004e83d:W。
- 資料物件紀錄 `base_screen_dimensions.md`、`base_work_area_geometry.md`。

## 提出者

單位 fd2_scroll_buffer_block_with_wrap 的改寫者（第 63 張），worktree 分支 rewrite/fd2_scroll_buffer_block_with_wrap，HEAD b0fb19ed7。

## 狀態

通過。審核者：詞彙補充請求審核 agent（Ghidra 對齊佇列）。改名在主線以 `rename.py` 轉錄；參數名與 `const` 由提出的單位在 worktree 做（理由見「套用的分工」）。意義被推翻（「捲動、雙向環繞」改為「馬賽克」），沿用舊說法的地方都屬於提出的單位本身，或由審核者在這次改正，沒有別的單位要重看。

## 審核結果

審核者獨立讀了下列 asm：

- 0x4E809 的全部 36 條指令（0x4E809-0x4E85A），與提出者所寫相同。內層每寫一個像素 `DEC DL`，DL 歸 0 才 `ADD ESI,EBX` 並把 DL 重設成 BL；外層每列 `DEC DH`，DH 歸 0 才 `ADD ESI,EBP`（EBP 的低 16 bit 是 0x140 × BX）並重設 DH。每列開頭以 0x4E834 `PUSH ESI`／0x4E848 `POP ESI` 回到同一個來源列起點。所以每個來源像素在水平與垂直方向各重複 n 次，來源每次前進 n 欄或 n 列；沒有任何取模、比較或回到起點的操作，不是環繞讀取，也沒有捲動。
- 來源只在 0x4E83B `MOV AL,[ESI]` 讀，全函式沒有經 ESI 的寫入；寫入只有 0x4E83D `STOSB` 到 EDI。`const void *src_buf` 正確。
- 處理範圍是 +0x504（`BATTLE_VIEW_SCREEN_OFFSET`）起 0xC0 列 × 0x138 欄，正是 `src/include/gfx.h` 的戰場視窗（`BATTLE_VIEW_HEIGHT`、`BATTLE_VIEW_WIDTH`），新名稱中的 battle_view 有依據；寫入目的緩衝區，與 `fd2_blit_*` 系列一致。
- get_xrefs_to 0x4E809 只有 0x1F26C（fd2_animate_phase_banner_slide_in）與 0x1F34E（fd2_animate_phase_banner_slide_out）兩筆呼叫。
- 值的去向：第 1 個參數只由這兩個呼叫者的 EBP 產生（slide_in 0x1F1DA 起 1、每圈 INC；slide_out 0x1F318 起 0x11、0x1F3CE 每圈 DEC），只流進本函式的 BX／BL，不再流到別處。兩個呼叫者的標頭與函式內註解（`src/anim/anicombt.c` 的 block_size／mosaic_size）、`classify/`、`functions/`、`review/` 紀錄都已寫成馬賽克方塊邊長；本函式自己的 `classify/`、`functions/` 紀錄與 `register_state/functions.tsv` 也已寫成馬賽克，與 asm 相符。

沿用舊說法的地方（以 Grep 搜 `wrap`、`scroll`、`回繞`、`circular`、`text-slide`，並逐一讀過上述函式的紀錄）：

- `src/gfx/blitspr.c` 第 655-693 行的標頭註解與第 696-731 行的參數、區域變數名（wrap_param、row_wrap_advance、wrap_remain、col_wrap_iter）：屬於本單位，由提出的單位在 worktree 改。
- `src/include/gfx.h` 第 698 行的參數名：同上。
- `tests/testglob.c` 第 1263-1269 行：註解「Vertical-scroll block copy」「last wrap_param」「scroll_offset」，以及沒有任何檔案使用的 `g_scroll_buffer_calls`、`g_scroll_buffer_last_wrap`。是本函式的測試替身殘留，歸本單位，由提出的單位在 worktree 一併改（改成正確說法，或連同未使用的兩個全域刪除）並跑單元測試。
- `rebuild_info/records/data/base_screen_dimensions.md` 第 33 行「來源列起點每次回繞要前進的 byte 數」：資料物件紀錄，不屬於任何函式，審核者在這次改成「每處理完 n 列時來源列起點要前進的 byte 數（馬賽克的一列方塊）」。同一份紀錄第 137 行引述的是轉錄當時的原始碼行（`row_wrap_advance = ... wrap_param`），是改動清單的引文，不改。
- 知識庫（chapters/、resource_info/、program_info/、assets/）沒有提到這個函式或位址 0x4E809。

判斷：

- 名稱改成 fd2_blit_battle_view_mosaic：通過。舊名的 scroll 與 wrap 都與 asm 矛盾。
- 參數 wrap_param 改名 block_size、src_buf 改成 `const void *`：通過，不產生指令差異（由單位的關卡確認）。

**通過。**

## 套用的分工

審核者在主線做的（同一個 commit）：

1. `python tools/rewrite_run/rename.py fd2_scroll_buffer_block_with_wrap fd2_blit_battle_view_mosaic`：改了 `src/anim/anicombt.c`、`src/gfx/blitspr.c`、`src/include/gfx.h`、`tests/testglob.c`、紀錄（兩個呼叫者的 classify／functions／review、`base_screen_dimensions.md`、`base_work_area_geometry.md`、`register_state/functions.tsv`、本函式的 classify／functions 紀錄改檔名）、`tests/wgd/blocks/` 名單（`tests/play/functions/` 沒有這個名稱）、改名紀錄，以及 Ghidra 0x4E809 的函式名。
2. `rename.py` 列出的 `left`，逐列處理：
   - 改成新名（會對目前的 src/ 執行的點名資料）：`tools/compiler_id/data/asm_decl.tsv` 第 39 行（`asmdecl.py --rollcall` 核對 `src/include` 的原型）、`tools/compiler_id/data/no_probe.tsv` 第 80 行（`noprobe.py rollcall` 核對 Ghidra 的函式名）。
   - 不改：`tools/code_emit/data/routing.json` 第 5146 行、`tools/src_refine/data/src_info.json` 第 21353、21354、21362、28422 行、`tools/src_refine/data/src_info_by_name.json` 第 460 行，都是先前階段的產出紀錄，記的是當時的名稱。
3. `base_screen_dimensions.md` 第 33 行的說法改正（見「審核結果」）。
4. 關卡：建置零警告（含組語逐條比對 PASS）；`hash_check.py` 印出 `PASS byte-identical-to-baseline`、`eqcheck.py` `PASS[STRICT]`，baseline 不必更新；`rollcall.py --overlap --transcribed`、`noprobe.py rollcall`、`asmdecl.py --rollcall`、`transcribe.py --complete --settled`、`renames.py`、`data_rollcall.py --complete` 都是 failures 0。Ghidra 沒有 error bookmark，存檔後匯出快照，`functions.txt` 只有 0x4E809 一列的函式名不同。

由單位 fd2_scroll_buffer_block_with_wrap 的改寫者在 worktree 放進改寫的 commit 的（`#pragma aux` 行不變；改完照常建置並走關卡，預期 FD2.EXE 不變）：

1. `src/include/gfx.h` 第 698 行：`void fd2_blit_battle_view_mosaic(uint32 block_size, void *dst_buf, const void *src_buf);`。
2. `src/gfx/blitspr.c`：定義的參數改成 `uint32 block_size, void *dst_buf, const void *src_buf`，組語版與可攜 C 版兩份實作都改；區域變數的 wrap 名稱改成方塊的說法；標頭註解改寫成 n × n 馬賽克（每塊取左上角像素、來源每 n 欄／n 列才前進、沒有環繞），刪掉 scroll、wrap、circular 與「vertical text-slide effect」的說法（呼叫者是旗幟後面畫面的馬賽克與淡出、淡入）。
3. `tests/testglob.c` 第 1263-1269 行：見「審核結果」，改完跑單元測試。
4. Ghidra 0x4E809 的參數名與型別由這個單位的 Ghidra 對齊依 src/ 寫入；審核者沒有改參數。
