# tests/timing/scroll_portrait_dialog_text.md

判斷者：agent
commit：ff9d66462

## L3-3 1:ec547831de0e

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 函式的檔案、位址與用途 | src src/dialog/dialog.c:671-705 fd2_scroll_portrait_dialog_text_up_one_line；ghidra 0x16E24-0x16F0A fd2_scroll_portrait_dialog_text_up_one_line | 修改 | 補上原版位址與函式做什麼 |
| 文字排到最下面一行時才被呼叫，共三個呼叫點 | ghidra 0x15FE5-0x15FEC, 0x1633A-0x16341 fd2_display_dialog_scene；ghidra 0x1E562-0x1E568 fd2_roll_stat_gain_and_show_message；run 以 Ghidra 列出引用：只有這三處 | 修改 | 新增；原來沒有說明為什麼要直接呼叫 |
| 兩種計時快照不會呼叫到，從 CH02 待命快照直接呼叫三次 | repo tests/timing/scroll_portrait_dialog_text.md；repo tools/timing/timing.py；ghidra 0x15FEC, 0x16341, 0x1E568 | 修改 | 待命與顯示移動範圍時沒有開著的肖像對話框，補上這個理由 |

## L5-9 4:715442ac4db2

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 沒有參數，路徑只由肖像位置決定，三個值涵蓋全部路徑 | ghidra 0x16E31, 0x16E3D, 0x16E4D fd2_scroll_portrait_dialog_text_up_one_line；run 以 Unicorn 對原版與重建版的 CH02 待命快照執行規格的三個呼叫並記錄執行過的位址：兩邊本函式的每條指令都有執行，每個條件跳躍的兩側都有走到 | 保留 | |
| 0x728 是上方對話框，起點 0xA0B4F | ghidra 0x16174, 0x16397 fd2_display_dialog_scene；ghidra 0x16E59 fd2_scroll_portrait_dialog_text_up_one_line；src src/include/dialog.h:210-213 | 修改 | 寫入處原來只列 0x16174，漏了 0x16397 |
| 0x9017 是下方對話框，起點 0xA951F | ghidra 0x1625E, 0x16413 fd2_display_dialog_scene；ghidra 0x19660 fd2_dialog_open_speaker_portrait；ghidra 0x16E60 fd2_scroll_portrait_dialog_text_up_one_line；src src/include/dialog.h:210-213 | 修改 | 寫入處原來只列 0x1625E，漏了 0x16413 與 0x19660 |
| 0 在對白開啟的對話框關閉後寫入，直接跳到結尾 | ghidra 0x164AC-0x164D7 fd2_display_dialog_scene；ghidra 0x16E47, 0x16F07 fd2_scroll_portrait_dialog_text_up_one_line | 修改 | 原寫「對話框關閉後」；只有對白自己開啟的對話框關閉時才寫入 |
| 遊戲中的呼叫者不會在值為 0 時呼叫 | ghidra 0x15FCD-0x15FEC, 0x16322-0x16341 fd2_display_dialog_scene；ghidra 0x1E32D fd2_process_xp_and_level_up_for_char；ghidra 0x3163E fd2_execute_class_promotion_with_dialog；ghidra 0x19604-0x19660 fd2_dialog_open_speaker_portrait；run 解析 FDTXT.DAT 第 0 筆的 0x1E8～0x1EE、0x24B、0x253 頁：都沒有開啟說話者對話框的控制碼，不會走到 0x164D7 | 修改 | 新增；規格要求刻意取遊戲不會出現的值時要寫明 |

## L11-11 1:a5a51a7471ac

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 6 趟搬移直接改寫畫面，中間沒有等待 | ghidra 0x16E65-0x16F04 fd2_scroll_portrait_dialog_text_up_one_line；src src/dialog/dialog.c:685-703 fd2_scroll_portrait_dialog_text_up_one_line | 保留 | |
| 只呼叫三個 CRT 函式，都執行並計入，不需要 `marker` | ghidra 0x16E29, 0x16E8D, 0x16EA9, 0x16EE3, 0x16EFF fd2_scroll_portrait_dialog_text_up_one_line；repo tools/timing/spec.md | 修改 | 原來漏了入口的 `__CHK` |

## L13-15 3:258436b41435

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 指紋是函式唯一讀取的遊戲變數；次數與長度是常數 | ghidra 0x16E31, 0x16E3D, 0x16E4D, 0x16E69, 0x16E96, 0x16E9B, 0x16EB2, 0x16EBF, 0x16EEC, 0x16EF1 fd2_scroll_portrait_dialog_text_up_one_line | 保留 | |
| `memset` 的指令數取決於目的位址的對齊，上方與下方對話框不同 | ghidra 0x16EA2, 0x16EF8 fd2_scroll_portrait_dialog_text_up_one_line；ghidra 0x3DD16 __STOSB；ghidra 0x3DD4B __STOSD；run 以 Unicorn 對原版的 CH02 待命快照執行規格的三個呼叫：上方比下方多 113 條指令 | 修改 | 新增；原文讀起來像兩個對話框的指令數相同 |
| 畫面內容不影響執行的指令 | ghidra 0x373D2-0x37411 memmove；ghidra 0x3DD14 __STOSB；ghidra 0x3DD6E __STOSD | 保留 | 來源都在目的之後，`memmove` 固定往前搬；兩處 `CMP` 讀了畫面，結果沒有被使用 |

## L17-26 10:73214dac8b3b

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 規格區塊：CH02 待命快照、三組值各呼叫一次、追蹤的函式與指紋 | repo tools/timing/spec.md；ghidra 0x53C67 data_fd2_dialog_active_portrait_blit_offset；run 以 `tools/timing/timing.py` 的 `parse_spec` 與 `write_job` 解析：寫入 0x728、0x9017、0 各一次，每次之後呼叫一次 | 保留 | |

## 刪除

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 結果：兩邊各 3 次呼叫、3 種共同指紋，計數全部相等 | repo tools/timing/output.md | 刪除 | 單次執行的結果，每次重跑都會由工具產生，不是規格 |
