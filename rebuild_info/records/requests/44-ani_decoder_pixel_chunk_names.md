# 44：ANI 解碼器的三個整區塊處理函式改名為 pixels_*

## 提議寫法

三個函式改名，原型都不變（`void (void)`，宣告在 `src/include/anim.h`，定義在 `src/anim/anidec.c`，位址也在 `src/table/anitab.c` 的分派表 `data_fd2_animation_ani_decoder_frame_dispatch_table` 中）：

- `fd2_ani_decoder_chunk_row_fill_byte`（0x36B8A，表的第 4 項 0x5277A）改成 `fd2_ani_decoder_chunk_pixels_fill_byte`
- `fd2_ani_decoder_chunk_row_copy_literal`（0x36BB2，第 5 項 0x5277E）改成 `fd2_ani_decoder_chunk_pixels_copy_literal`
- `fd2_ani_decoder_chunk_row_decode_rle`（0x36BCE，第 6 項 0x52782）改成 `fd2_ani_decoder_chunk_pixels_decode_rle`

備案：把 pixels 換成 full（例如 `fd2_ani_decoder_chunk_full_fill_byte`），與 sparse_* 成對；或維持原名。

## 理由與 asm 位址（提出者）

- 三個函式處理的都是整個像素輸出區，不是一列：
  - row_fill_byte 在 0x36B96 以 `MOVZX EBX,word ptr [0x52760]` 讀 `data_fd2_animation_ani_decoder_target_size`，0x36B9D-0x36BAF 以 `SHR ECX,2`／`REP STOSD` 再加 `AND BL,3`／`REP STOSB`，從 `data_fd2_animation_ani_decoder_dst_buf`（0x36B9F）起填滿 target_size byte。
  - row_copy_literal 在 0x36BB2-0x36BCB 以同樣的長度，用 `REP MOVSD` 加 `REP MOVSB` 複製 target_size byte。
  - row_decode_rle 在 0x36BD9 以 `MOV DX,[0x52760]` 為結束值，0x36BE0 `CMP BX,DX`／0x36BE3 `JZ` 一直 RLE 解碼到寫滿 target_size byte。
- 唯一的呼叫點傳入 0xFA00（0x20485 推入 `fd2_ani_decoder_set_target_buffer` 的第 1 個參數，0x2048A 呼叫），也就是整個 320x200 畫面。
- 同一組的命名結構是 palette_*（寫整個 0x300 byte 色盤區）與 sparse_*（以位移寫像素區的一部分），寫整個像素區的三個函式叫 pixels_* 與內容相符，也與 palette_* 對稱。
- 第 1 階段後續事項第 96 則與 `rebuild_info/records/data/object2_00052539.md`「交出的事項」第 (2) 點都要求修正這三個函式名。

## 相關的 key

- 函式 0x36B8A、0x36BB2、0x36BCE。
- classify/ 中這三個函式的紀錄，例如 I:00036b90:1、I:00036ba5:1、I:00036baa:1、I:00036bc1:1、I:00036bc6:1、I:00036bec:1、I:00036bef:1、I:00036bf8:1、I:00036c02:1、I:00036c07:1。
- M:00036ba8:W、M:00036bc4:R（由 object2_00052539 認領）。
- `tests/timing/ani_decode.md` 的 track 與 tailmerge 兩行、`tests/asm_align/` 的列、review/ 三份紀錄。

## 提出者

單位 fd2_ani_decoder_chunk_palette_fill_byte 的改寫者（第 63 張），worktree 分支 rewrite/fd2_ani_decoder_chunk_palette_fill_byte。三個函式都是這個單位（`ani_decode` 一組）的成員，它們的標頭、函式內的註解與 review 紀錄由該單位在改名之後處理。

## 狀態

通過，採用提議的名稱 `pixels_*`。審核者：詞彙補充請求審核 agent（Ghidra 對齊佇列）。

## 審核結果

審核者獨立讀了下列 asm：

| 位址 | 內容 |
| --- | --- |
| 0x36B8A-0x36B93 | `LODSB` 讀填入值，展開成 4 byte 的 EAX |
| 0x36B96-0x36BAF | EBX = word [0x52760]；EDI = [0x52762]；`REP STOSD` 填 size/4 個 dword、`REP STOSB` 填餘下 size&3 byte；0x36BB1 `RET` |
| 0x36BB2-0x36BCD | EBX = word [0x52760]；EDI = [0x52762]；`REP MOVSD`／`REP MOVSB` 從串流（ESI）複製 size byte；`RET` |
| 0x36BCE-0x36C12 | EDI = [0x52762]、BX = 0、DX = word [0x52760]；迴圈頭 0x36BE0 `CMP BX,DX`／`JZ 0x36C12`：命令 byte 的高兩位都是 1 時 `AND AL,0x3F` 為長度、下一個 byte 以 `REP STOSW`／`REP STOSB` 填入並 `ADD BX,CX`，否則 `STOSB` 一個 byte、`INC BX`；寫滿 size byte 才結束 |

- get_xrefs_to 0x52760：寫入只有 0x36C84（`fd2_ani_decoder_set_target_buffer`），讀取只有 0x36B96、0x36BB2、0x36BD9 三處，正是這三個函式。三者的輸出長度都是這個全域的整個值，起點都是 0x52762 的基底（位移 0），沒有列寬、列數或逐列前進的運算。
- get_xrefs_to 0x36C7D 只有 0x2048A（`fd2_play_ani_file_animation_sequence`）；0x20480 `PUSH 0xA0000`、0x20485 `PUSH 0xFA00`：輸出區是整個 VGA 畫面，長度 64000 = 320 × 200。
- 對照同組：0x36AE7（palette_fill_byte）以 `MOV ECX,0xC0`／`REP STOSD` 填滿 0x52766 起的整個 0x300 byte 色盤區；0x36C13（sparse_set_byte）以 `LODSW` 讀筆數、每筆 `LODSW` 讀位移後在 [0x52762] + 位移寫 1 byte。名稱中段在 palette 是「寫入的區域」，在 sparse 是「寫法」；這三個函式的特點正是寫入整個像素區，pixels 說的是區域、與 palette 對稱，又與 sparse（部分位置）形成對比，比 full 更直接說出寫入的是哪一塊。row 與 asm 不符。

判斷：三個名稱中的 row 與 asm 不符，改成 pixels。改名通過，原型不變（`void __watcall(void)`）。

套用：

- 以 `tools/rewrite_run/rename.py` 轉錄三個名稱到 src/（anidec.c、anim.h、anitab.c）、tests/（`tests/timing/ani_decode.md`、`tests/play/functions/`、`tests/wgd/blocks/`）、紀錄（三個函式的 classify/、functions/ 檔名與內容；`data/object2_00052539.md`、`params_anim_anidec.md`、`rest_anim_anidec.md`、`base_work_area_geometry.md`；`register_state/functions.tsv`）、改名紀錄（`.scratch/src-ghidra-refine-run/phase3_renames.tsv`），以及 Ghidra 0x36B8A、0x36BB2、0x36BCE 的函式名。主線上這三個函式還沒有 review/ 紀錄，`tests/asm_align/` 也沒有它們的列；提出者 worktree 中的這些檔隨改名紀錄由該單位跟上。
- rename.py 不處理而由審核者改的（以名稱寫死這三個函式、會對目前的 src/ 建置執行的工具與說明，連同簡稱 `row_fill_byte` 等一併改）：`tools/asm_align/test_asm_align.py` 與 `testdata/flow_exceptions_asm.tsv`、`flow_exceptions_merge.tsv`；`tools/compiler_id/data/no_probe.tsv`；`tools/src_ghidra_refine/proto_asmalign_build.py`、`proto_asmalign_insncmp_cs.py`、`proto_asmalign_tailmerge_probe.py`、`_index.md`；`tools/timing/_index.md`；`tests/func_io/ani_decode.md`、`tests/timing/ani_decode.md` 中的簡稱。
- 知識庫：`program_info/anim.md` 第 133 行「palette／row／sparse 各類 chunk opcode」改成「palette／pixels（整個像素輸出區）／sparse」（依據同上）。
- 不改的：`tools/code_emit/data/`、`tools/src_refine/data/` 下的 json 與 md 是先前階段的產出紀錄；`.scratch/` 下的清單與草稿；`ghidra_snapshot/` 由匯出更新。
- 關卡：建置零警告（含組語逐條比對 PASS）；`hash_check.py` 顯示 FD2.EXE 與 baseline 的 sha256 相同、`eqcheck.py` 三項 STRICT／RELOC 都成立，baseline 不必更新；`rollcall.py --overlap --transcribed` failures 0；`compiler_id/noprobe.py rollcall` 與 `asmdecl.py --rollcall` failures 0；`tools/asm_align/test_asm_align.py` 中用到這三個名稱的測試（InjectedErrors、OriginalSideTailMerge 等）全部通過，只有 StaticSymbols 的 3 項失敗，與本次無關：在未改動的主線單跑也失敗（`fd2_rle_blit_sprite` 的 static 前提與目前 src/ 不符），已回報問題帳本；`data_rollcall.py --complete` 只有一筆與本次無關、改名前就存在的失敗（I:00015331:1，`fd2_execute_ai_offensive_spell`），已回報問題帳本。Ghidra 沒有 error bookmark，三個函式的原型不變，快照只有 `functions.txt` 三列的函式名不同。

## 意義被推翻而受影響的函式

名稱中的 row 被 asm 推翻，但沿用舊說法的地方都屬於提出的單位本身（`ani_decode` 一組，正在改寫）：

- `src/anim/anidec.c` 三個函式的標頭「in row buffer」「to row buffer」，與 sparse_* 三個函式（0x36C13、0x36C2C、0x36C56）標頭的「in row buffer」——都是 fd2_ani_decoder_chunk_palette_fill_byte 單位的成員。
- `src/include/anim.h` 第 25 行只以函式名提到，已由改名轉錄跟上。
- `fd2_ani_decoder_set_target_buffer`（另一個單位）標頭的「per-chunk output byte length」「target_width」「Called once per frame」是 0x52760 全域的舊說法，已由 `object2_00052539.md`「交出的事項」第 (1) 點交給逐函式改寫，不是這次的翻案造成。

已用 row buffer、row stride、target_width、一列等寫法搜尋 src/ 全部標頭與註解、rebuild_info/records/ 與知識庫，沒有其他函式沿用「這三個函式只處理一列」的說法，所以沒有要重看的單位。
