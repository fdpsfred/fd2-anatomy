# tools/code_compare/limits.md

判斷者：agent
commit：582d8faad

## L3-7 3:5d1432a80175

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 比對規則在 output.md | repo tools/code_compare/output.md | 保留 | |
| 誤報只會讓驗證多做，不會漏掉改動 | repo tools/code_compare/code_compare.py:748-780,941-1034 | 修改 | 自 _index.md 移來；原寫「沒有已知的漏報」，會漏的情況另寫在下一節 |

## L9-12 4:2b7a45a82b60

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 緊鄰在後的符號不同時，只讀前一個符號的函式也列為受影響，不分模組 | repo tools/code_compare/code_compare.py:838-847,1003-1019；run 把 `data_fd2_battle_job_crit_rate_table` 的第一個 byte 反相後比對：同模組前一張表的讀者 `fd2_execute_ai_offensive_spell`、`fd2_spell_selection_menu_main` 也列出，對 `data_fd2_battle_item_effect_table` 做同樣的事，不同模組的 `fd2_tick_cast_anim_thunderbolt` 也列出 | 修改 | 原寫只有目標靠近模組結尾時才會；實際上每個引用都把上方最近符號算進來 |
| 兩張表的名稱互換時，兩個區段判定不同，引用的函式判定不同或列為受影響 | commit 12b906f0；run 以快取中的建置比對它與前一個 commit：5 個函式與 2 個資料區段不同，`fd2_play_game_ending_cinematic` 只因上方最近符號列為受影響；run 把目前建置的 map 中兩個名稱對調後與原來的比對：`data_fd2_battle_item_effect_table` 與不相鄰的 `data_fd2_ui_password_answer_table` 對調時，函式不同 0 個、受影響 5 個，與緊接在後的 `data_fd2_battle_class_promotion_data_table` 對調時，只有 `fd2_get_item_effect_entry` 判定不同 | 修改 | 原寫引用的函式都判定不同、內容跟著名稱一起搬；實際上三種寫法有一種相同就只列為受影響，而且這種情形是內容留在原位、只有名稱對調 |
| 沒有名字的資料在同模組內搬動會誤報，跨模組不會，除非沒有模組範圍 | repo tools/code_compare/code_compare.py:419-471；commit c0d8f3c1；run 比對它與前一個 commit：有模組範圍時資料區段沒有不同、受影響 0 個，只依符號切時 1 個區段不同、受影響 3 個 | 保留 | |
| 只有區塊的擺放位置改變時判定不同 | repo tools/code_compare/code_compare.py:664-715 | 修改 | 補上原因：分支目標以相對入口的位移比對 |

## L13-13 1:b6a45a3910d1

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 第一個 byte 不是位址的常數表仍當成函式解碼，內容像相對跳躍時會隨相對位置判定不同 | repo tools/code_compare/code_compare.py；run 對目前建置取 `data_ail_dig_pitch_bend_freq_scale_table` 的比對內容：508 byte 中沒有 fixup，解出 199 條指令，其中有寫成 `AIL_internal_dpmi_lock_wave_synth`、`VMM_lock_range` 等符號加位移的假跳躍 | 修改 | 新增；改成認得位址表之後仍然留下的情形，只會多報 |

## L17-19 3:7f1c66facba4

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 版面改變而程式碼與資料不變時判定相同，越界讀到的鄰居卻不同 | repo tools/code_compare/code_compare.py:748-780；repo rebuild_info/equivalence/rules.md:216-233；repo tools/oob_index_audit/scan_oob_index.py:1-30；repo tools/rewrite_run/rewrite.wf.js:151 | 修改 | 「第 3 階段找差異的步驟」改成讀原版 asm 的靜態 review |
| 結尾真的增減 1～3 個 0 時會當成只差填充，界內讀到的 byte 仍相同 | repo tools/code_compare/code_compare.py:780-810 | 保留 | |
| 沒有被比到的 byte 由 `coverage` 列出 | repo tools/code_compare/code_compare.py:1037-1069；run `coverage workspace/fd2_build/exe`，110 段、1943 bytes，其中包含走不到的 fixup 欄位（0x3D7FC，在 CRT 的 `_cstart_` 內）；run `test_code_compare.py -k test_coverage_`，2 項 OK | 修改 | 新增；原來沒有列在判斷不到的情況中 |

## L23-26 3:43a009a8f933

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 切符號的粒度不同，指標指到表的中間時判定不同 | repo tools/code_compare/code_compare.py:1138-1195；run 對全部 324 個 `data_fd2_` 符號比對，3 個不同，其中 2 個是指標指到 Ghidra 在表內另有名稱的位置，`data_fd2_chapter_cutscene_event_script_ptr_table_106` 是其中之一 | 修改 | 新增具體情形，取代「全部比會得到大量不同」 |
| 執行期先寫入的變數會判定不同但不影響行為 | ghidra 0x4EAF3, 0x4EB25, 0x4EB7E, 0x4EB84 fd2_blit_sprite_scaled_with_skip；ghidra 0x627BA data_fd2_graphics_sprite_blit_scaler_loop_state；run `vs-original` 印出重建版 00、原版 40 | 修改 | 新增；兩個欄位的寫入都在讀取之前，除此之外沒有其他引用 |
