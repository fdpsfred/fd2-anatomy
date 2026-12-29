# open_issues.md

判斷者：agent
commit：0ebf56284

## L3-6 3:182957db610f

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 目前沒有未解的問題 | repo open_issues.md；repo rebuild_info/link/le_layout.md；repo rebuild_info/crt/fid_match.md；repo rebuild_info/crt/symbol_inventory.md；repo chapters/chapter_23.md；repo tests/_index.md | 修改 | 原列 10 筆，逐筆查證都已解決或已過時，見「刪除」 |
| 只列無法解決而且使用者確認過的問題，其餘寫成議題 | repo CLAUDE.md:14；repo docs/agents/issue-tracker.md | 修改 | 原寫「仍未確定、待驗證、待做的項目」，與 CLAUDE.md 的規定不同 |

## L8-13 5:ecd36ada5e6d

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 有些函式沒有整局差分案例走到，例如各章結尾與結局 | run 統計 `tests/wgd/blocks/` 的 143 份名單，30 個 `fd2_chapter_NN_end`、`fd2_play_final_chapter_30_ending` 與 `fd2_play_game_ending_cinematic` 都沒有案例進入；repo rebuild_info/records/review/static_only.tsv | 修改 | 新增；取代原來的「測試內容擴充」 |
| 以靜態 review 驗證，計算類、手寫組語、時序敏感的函式另有測試 | repo rebuild_info/verification.md；repo rebuild_info/records/emulation/_index.md；repo tests/func_io/_index.md；repo tests/timing/_index.md | 修改 | 新增 |
| 使用者已接受，不補案例 | repo .scratch/src-ghidra-refine-run/issues/37-phase3-close-full-cases.md | 修改 | 新增；第 37 張的 Comments 記錄使用者已過目並接受清單 |
| 原版的 bug 照樣保留 | repo CLAUDE.md；repo program_info/known_bugs.md | 修改 | 新增 |

## 刪除

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 測試內容擴充 P3-E（AI 類別、法術傷害、命中、狀態效果） | repo rebuild_info/records/emulation/_index.md；repo tests/wgd/_index.md；run 統計 `tests/wgd/blocks/`，AI 評分、傷害計算與命中的函式都有案例進入 | 刪除 | 這些計算已有以原版為正解的函式級模擬差分與整局差分，不再以 playthrough 場景擴充 |
| 測試內容擴充 P4（招募、兌換、結局、商店、設定） | run 統計 `tests/wgd/blocks/`：商店 23 個案例、設定選單 28 個、轉職 12 個、出戰編成 15 個；repo rebuild_info/records/review/static_only.tsv | 刪除 | 商店、設定與轉職由整局差分涵蓋；章末加入隊伍與結局沒有案例走到，在使用者已接受的清單上 |
| 測試內容擴充 P5（演出的 golden 與 diff_original.py） | repo tools/wgd/_index.md；repo tools/timing/_index.md | 刪除 | 原版差分由 `tools/wgd/` 完成，演出的時序由計數規格與原版比較，不需要另一支工具 |
| #32 有 19 個繪圖函式還沒寫進 src | src src/anim/anicine.c:701 fd2_blit_indexed_sprite；src src/gfx/blitspr.c:867 fd2_rle_blit_sprite；run 逐一查 `routing.json` 指定到 `gfx/blitspr.c` 的函式，全部在 `src/` 有定義（0x4E809 現名 `fd2_blit_battle_view_mosaic`），`tests/testglob.c` 沒有替身函式；repo tests/func_io/_index.md | 刪除 | 早已寫出，並以整局差分、計數或輸入輸出差分與原版比較 |
| #33 有 2 個尋路函式還沒寫進 src | src src/util/pathfnd.c:224 fd2_init_movement_range_floodfill；src src/util/pathfnd.c:723 fd2_pathfind_to_destination；run 統計 `tests/wgd/blocks/`，分別有 91、88 個案例進入；repo tests/func_io/_index.md | 刪除 | 同上，兩個函式都有輸入輸出差分的規格 |
| #35 DOS extender 的偵測路徑與三路對映 | repo rebuild_info/link/le_layout.md；ghidra 0x3C9FA-0x3CAB3 _cstart_；ext WATCOM 9.5a 的 SRC/STARTUP/386/CSTART3S.ASM 第 268～416 行 | 刪除 | 對映表與「走 DOS/4G」的實測值都已寫在 le_layout.md，與 CSTART3S.ASM 逐項相符 |
| #29 三個目的檔無法匯入 Ghidra | run 以 OMF 解析程式讀四個版本程式庫中全部的 `fpeinth`、`font8x8`，不含重定位欄位的 12 byte 片段沒有一段出現在 FD2.LE；repo rebuild_info/crt/fid_match.md | 刪除 | 只是 Ghidra 匯入功能的限制；這些模組沒有連結進原版，不影響任何結論 |
| #31 byte_match 的重定位目標沒有比對 | repo rebuild_info/crt/fid_match.md；run 對 121 個模組的 1319 個重定位欄位逐一比對，零差異 | 刪除 | 比對完成，結論寫進 fid_match.md |
| D8-1 0x49A06 的 174 byte 沒有拆解 | ghidra 0x49A06 data_crt_emu387_internal_constant_database_174b；run 印出 174 byte：兩張 8 × 10 byte 的表（堆疊指標、標記字）、4 byte 比較結果與 8 byte 商數位元，與 Ghidra 註解相同 | 刪除 | 四張表的內容寫在 Ghidra 的註解 |
| D8-2 兩張 64 格分派表沒有逐格解碼 | ghidra 0x49B74 data_crt_emu387_memory_op_dispatch_table；ghidra 0x49C74 data_crt_emu387_register_op_dispatch_table；ghidra 0x49E0E-0x49E32；ghidra 0x49EDF；run 列出兩張表，未定義的格子與 387 的指令編碼相符 | 刪除 | 索引是 reg × 8 + 運算碼的低 3 位元，每一格對應的指令由此決定，已寫在 Ghidra 的註解 |
| D7-2 近堆積描述子的前 8 byte | repo rebuild_info/crt/symbol_inventory.md | 刪除 | 由 9.5a 程式庫的反組譯查出，結論寫進 symbol_inventory.md |
| #21 羅德曼「15 回合內」 | ghidra 0x248B5-0x248BC fd2_chapter_23_end；ghidra 0x1A5B9；src src/battle/btl_init.c:41；repo chapters/chapter_23.md | 刪除 | 回合數從 1 起算，敵方行動完才加 1，要求小於 15，所以期限是第 14 回合；chapter_23.md 已寫明 |
| 已解結論：遊戲機制與內容 | repo chapters/_index.md；repo program_info/battle.md；repo program_info/field.md；repo resource_info/fdfield.md；repo resource_info/save_format.md；repo resource_info/overview.md；repo assets/names.md；src src/include/common.h:700-745 | 刪除 | 逐項確認正本都有，這一節只是重複；其中 runtime_char 的保留欄位寫成 +0x27，實際是 +0x28 |
| 已解結論：資源檔格式 | repo resource_info/tai.md；repo resource_info/fdother.md；repo resource_info/ani.md；repo resource_info/save_format.md；repo resource_info/fdshap.md | 刪除 | 同上 |
| 已解結論：重建分類與稽核 | repo rebuild_info/equivalence/pool_classification.md；repo rebuild_info/equivalence/watcom_abi.md；repo rebuild_info/equivalence/rules.md；repo rebuild_info/link/code_coverage.md；repo rebuild_info/ail/inventory.md；repo cut_content/story.md | 刪除 | 同上；其中的函式數已過時 |
