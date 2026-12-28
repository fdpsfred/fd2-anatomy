# tools/asm_align/rules.md

判斷者：agent
commit：c4349225f

## L3-7 3:3830c6e798ac

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 規則的正本是這一份，指令與紀錄欄位在另外兩份 | repo tools/asm_align/_index.md；repo tests/asm_align/_index.md | 修改 | 規則從 `_index.md` 移來 |
| 物件表、page map、fixup 表從檔案讀出，套用內部 fixup | repo tools/asm_align/asm_align.py:120-149；repo tools/program_analysis/data_audit/parse_le_fixup.py | 修改 | 原寫三者都由 `parse_le_fixup.py` 讀；它只給 page map 的位置，內容由 `Image` 讀 |

## L9-13 4:652a21afdd4e

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 名稱由 `list_functions`、`list_globals` 取得，自動名稱不算符號 | repo tools/asm_align/asm_align.py:105-107,286-300 | 保留 | |
| 兩個多段本體的例子 | ghidra 0x1F81E fd2_load_and_fade_in_cinematic_image；ghidra 0x205BE fd2_check_battle_end_condition；ghidra 0x205DA fd2_init_battle_state_for_chapter；run 以 `orig_bodies()` 列出每個遊戲函式的本體，多段的正好是這兩個，`fd2_init_battle_state_for_chapter` 的本體是 0x205DA～0x2067C | 保留 | 補上第二段的位址 |
| `get_function_by_address` 只給最低與最高位址 | run 以 0x1F81E 查詢，回報 `Body: 0001f503 - 0001f881`，中間的其他函式也落在內 | 保留 | |

## L15-25 10:66994806a6a7

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| map 列出 static，符號行由共用讀法讀 | repo tools/asm_align/asm_align.py:226-248；repo tools/fd2_build/wlink_map.py:1-75 | 保留 | 符號行兩種寫法的說明改指向正本 |
| segment N 是 LE 物件 N，segment 0 是絕對符號 | repo tools/asm_align/asm_align.py:233-242；run 讀目前建置的 map，segment 0 只有 `_fltused_` 與 `__DOSseg__` 兩行 | 保留 | |
| 範圍到下一個 code 符號，在模組程式碼段結尾截斷 | repo tools/asm_align/asm_align.py:200-218,258-273；run 比較有無 `.obj` 時的範圍，目前建置有 2 個函式被截短 | 保留 | |
| 只有正式建置的 map 列出段長度，一律從 `.obj` 算；程式庫成員與找不到 `.obj` 的模組不截斷 | repo tools/asm_align/asm_align.py:197-207,264-267；repo tools/fd2_build/build_fd2.py:210-225；run 在 tools/fd2_play/build_replay.py 搜尋 `verbose`，沒有 | 修改 | 原寫 map 都沒有段長度 |
| 無法判定的情形 | repo tools/asm_align/asm_align.py:200-218,229-272,750-754 | 修改 | 改成條列；補上原來沒列的幾種：符號在段結尾之後、segment 編號超過物件數、沒有程式碼符號、沒有 `__CHK` |

## L29-35 5:115748b724a6

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| fixup 欄位、相對跳躍欄位的處理 | repo tools/asm_align/asm_align.py:357-388,453-463,556-562 | 保留 | |
| 方向位元對的條件與範圍 | repo tools/asm_align/asm_align.py:422-450 | 修改 | 原寫「opcode 第 1 位元相反」容易看成最低位元，註明是值 2 的那一位 |
| 前綴在 capstone 的文字上可能消失，順序互換時文字相同 | run 以 capstone 解碼：`F2 A5` 印成 `movsd`、`F3 8B 00` 與 `8B 00` 同文字、`2E 74 00` 與 `3E 74 00` 都印成 `je`、`F3 66 A5` 與 `66 F3 A5` 同文字 | 修改 | 原寫前綴「會消失」；`2E 8B 00` 仍印出 `cs:`，改成「可能不出現」 |

## L39-54 14:12fcb039f21d

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 各種指令的後繼 | repo tools/asm_align/asm_align.py:425-428,470-487,563-600 | 保留 | 改成表格 |
| `_exit` 最後一條是 `CALL __exit`，之後是另一個函式的入口 | ghidra 0x36DF6-0x36E0D _exit；run 解碼 0x36DF6 起的本體，0x36E08 是 `CALL __exit`，下一個位址 0x36E0D 是 `__open_flags` 的入口 | 保留 | |
| 不會返回名單不取 Ghidra 的屬性 | repo tools/asm_align/asm_align.py:708-724；repo tests/asm_align/_index.md | 保留 | |
| 尾呼叫與跳回自己範圍的規則 | repo tools/asm_align/asm_align.py:491-493,568-586 | 保留 | 刪去第二個例子（往下落進另一個函式入口），程式的註解已有 |
| 走過的位址對不重走、配對衝突算序列不同、序列不同一律失敗 | repo tools/asm_align/asm_align.py:540-556,601-602,813-818 | 保留 | |

## L58-61 3:f181a1be3f75

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| `tailmerge` 的處理與連續上限 | repo tools/asm_align/asm_align.py:108,519-539 | 保留 | |
| 原版 `fd2_play_palette_fade_to_black` 的最後一條是跳出本體的 `JMP` | ghidra 0x1F88F fd2_play_palette_fade_to_black；run 解碼 0x1F882 起的本體，0x1F88F 是 `JMP 0x1F51E`，落在 `fd2_load_and_fade_in_cinematic_image` 的第二段 | 保留 | 補上位址 |
| `unreached` 的範圍與負位移 | repo tools/asm_align/asm_align.py:603-615 | 保留 | |
| 沒記錄與過期的都失敗 | repo tools/asm_align/asm_align.py:838-843 | 保留 | |

## L65-71 5:5dae83f66179

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 遊戲函式沒有探測就要在名單上；名單上的要在 map 而且沒有探測 | repo tools/asm_align/asm_align.py:728-767；run 目前建置沒有探測的遊戲函式與名單的 68 個完全相同 | 保留 | |
| 堆疊探測的認法與合併的開頭 | repo tools/asm_align/asm_align.py:732-747；run 目前建置有 9 個開頭合併的函式，例如 `fd2_show_dialog_page_3` 是 `PUSH 28h; JMP fd2_chapter_event_handler_18__ch7_captain_defeat+5` | 保留 | |
| 通過的條件 | repo tools/asm_align/asm_align.py:838-843 | 保留 | |
