# tools/frame/rules.md

判斷者：agent
commit：7e96c1ed3

## L3-3 1:3ca9051aeb99

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 本文件的內容範圍 | repo tools/frame/FrameFacts.java:232-581；repo tools/frame/frame.py:177-285 | 修改 | 新文件；內容原在 _index.md 的「獨立推算的規則」「檢查」兩節 |

## L7-13 7:6b6b8076b368

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 走訪的起點與範圍，不進入呼叫，入口 ESP 為 0 | repo tools/frame/FrameFacts.java:152-162,371-376,447-459,635-637 | 保留 | |
| 追蹤的值與會傳遞的四種運算；不追蹤記憶體 | repo tools/frame/FrameFacts.java:537-581 | 保留 | |
| 流程型態用指令本身的，不採用 flow override | repo tools/frame/FrameFacts.java:235-238,384 | 保留 | |
| 計算跳躍的目標取自 Ghidra 的流程參考，沒有目標就有問題 | repo tools/frame/FrameFacts.java:260-265,439-443 | 修改 | 新增；這是推算仍然依賴 Ghidra 的地方，原來沒有寫 |
| CALL 之後加回推入量與清除量，只保留 ESP 與 EBP | repo tools/frame/FrameFacts.java:388-434 | 保留 | |
| 清除量是走得到的 RET n 的唯一值；走不到 RET 代表不返回 | repo tools/frame/FrameFacts.java:240-277,426-427；ghidra 0x36CD7 __CHK | 保留 | |
| 合流時 ESP 必須相同，其他暫存器只保留相同的值 | repo tools/frame/FrameFacts.java:455-474 | 保留 | |
| 運算元位址的計算與 idx | repo tools/frame/FrameFacts.java:488-498,507-527 | 保留 | |

## L17-25 6:7f6724acc2d3

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 間接呼叫的形式，有沒有比例或沒有索引的 | ghidra 0x1197B fd2_game_main_loop；ghidra 0x2B0B9 fd2_play_spell_cast_sequence；ghidra 0x36DE7 exit；run `python tools/frame/frame.py --out DIR`，tables.tsv 列出三種形式 | 修改 | 原來沒有提到沒有索引的形式，走訪跳進 CRT 的 exit 後會遇到 |
| 依指令本身的流程型態判定；Ghidra 在 0x25F10 存了一個目標 | repo tools/frame/FrameFacts.java:394-411；ghidra 0x25F10 fd2_main_menu_dispatcher；ghidra 0x3231B fd2_chapter_01_init | 修改 | 意思不變；補上例子的位址 |
| 表位址與表中的程式碼位址都有 fixup | repo tools/coverage/test_coverage.py；run `python tools/frame/test_frame.py`，test_indirect_call_tables_match_the_game_file 以獨立的 LE 解析器逐筆核對通過 | 保留 | |
| 由 fixup 找出表位址、候選目標與清除量的三個步驟 | repo tools/frame/FrameFacts.java:295-344 | 修改 | 意思不變；改成分步驟寫，並說明相鄰的表會連成一段 |
| 間接呼叫之後的位置標 ind | repo tools/frame/FrameFacts.java:417-424,469-473,495 | 保留 | |

## L29-29 1:5de85922de22

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 為了區分過時與本來就不產生而重跑 | repo tools/frame/FrameFacts.java:59-64；repo tools/frame/frame.py:177-197 | 保留 | |
| 在會回復的 transaction 裡依入口順序重跑兩輪，不留下改動 | repo tools/frame/FrameFacts.java:164-178；run `python tools/frame/test_frame.py`，test_program_is_not_modified 與 test_two_runs_are_byte_identical 通過 | 修改 | 去掉「工作結束時重新匯出快照應與 HEAD 相同」；測試已經直接比對執行前後的修改狀態 |

## L33-39 7:fdc457725915

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 檢查 1 | repo tools/frame/frame.py:203-212 | 保留 | |
| 檢查 2 | repo tools/frame/frame.py:214-221,254-262；repo tools/frame/FrameFacts.java:382,429,438,441,462 | 保留 | |
| 檢查 3 | repo tools/frame/frame.py:223-251 | 修改 | 意思不變；片段的定義移到下一節 |
| 檢查 4、5 | repo tools/frame/frame.py:253-274 | 保留 | |

## L43-49 5:7fe74d77d22f

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 片段的三個條件 | repo tools/frame/frame.py:223-242；ghidra 0x34BE7 fd2_spawn_group_1_and_show_dialog_page_1；run `python tools/frame/frame.py --out DIR`，報告列出的片段都符合 | 修改 | 從檢查 3 的長句拆成條列，補上至少要有一個進入者 |
| 減去 r 是進入者看到的 ESP | repo tools/frame/frame.py:160-164 | 保留 | |

## L53-62 9:bc0db6ecc8b7

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| indep-unknown 與 ghidra-multiple 沒有可接受的成因 | repo tools/frame/frame.py:167-197,264-269 | 修改 | 新增 |
| indexed-guess、lea、indexed、after-indirect-call 的條件 | repo tools/frame/frame.py:177-191；run `python tools/frame/frame.py --out DIR`，依序 32、189、131、146 筆 | 保留 | |
| stale 的條件與補回的方法 | repo tools/frame/frame.py:192-193；repo tools/frame/FrameFacts.java:167-178；run `python tools/frame/frame.py --out DIR`，目前沒有這種運算元 | 修改 | 原來另有一段談這個成因的地位，並說留到逐函式改寫時修正；改成直接寫補回的方法 |
| ebp-not-stack 的條件 | repo tools/frame/frame.py:155-157,194-196；ghidra 0x4E5BC-0x4E60F fd2_rle_blit_with_palette_remap；run `python tools/frame/frame.py --out DIR`，12 筆 | 修改 | 原寫「EBP 不是堆疊位址」；程式檢查的是推算的 EBP 未知，寫成實際的條件，再說明原因 |
