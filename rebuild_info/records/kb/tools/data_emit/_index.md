# tools/data_emit/_index.md

判斷者：agent
commit：e2ce94915

## L3-8 5:936ad5a7b587

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 這個階段已經結束 | commit 15c78bfcd；repo tools/data_emit/data/data_routing.json；run `python -c` 統計全部 347 筆，emitted 與 reviewed 都是 true | 修改 | 原來當成現行流程，寫每寫好一張表就要跑；寫入流程的腳本已經刪除 |
| 比對內容用 code_compare 的 vs-original，任何型別、enum 常數與指標表都能比 | repo tools/code_compare/code_compare.py:1108-1160；run `python tools/code_compare/code_compare.py vs-original workspace/fd2_build/exe <名稱>...`，給 reconcile.py 找到的全部 311 個名稱，310 個相同，唯一不同的 data_fd2_graphics_sprite_blit_scaler_loop_state 每次使用前都先寫入（0x4EAF3、0x4EB25）；ghidra 0x4EAF3, 0x4EB25 fd2_blit_sprite_scaled_with_skip | 修改 | 原寫 verify_real.py 是內容正確的唯一憑據；它現在只認得少數寫法，而 vs-original 直接比建置出的執行檔 |
| 名稱與型別的差異用 ghidra_align | repo tools/ghidra_align/kinds.md:59-62 | 修改 | 新增；它逐項比對全域的名稱與型別，取代 reconcile.py |

## L12-15 4:62ac4305a858

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 檔案清單與資料夾現況相同 | run `ls tools/data_emit tools/data_emit/data`，除了 __pycache__ 就是表中的檔 | 保留 | |
| data_routing.json 是歷史紀錄，許多名稱是舊名 | repo tools/data_emit/data/data_routing.json；run 自寫腳本以位址對照 Ghidra 現在的標籤，347 筆中有 133 筆的名稱在該位址已經找不到 | 修改 | 補上記了哪些內容，以及要用位址對照 |
| rename_global.py 整字改名、不加 --apply 只列次數、不改 Ghidra | repo tools/data_emit/rename_global.py；run `python tools/data_emit/rename_global.py data_fd2_battle_item_effect_table data_fd2_xx`，exit 0，列出 70 個檔 179 處而沒有改動 | 保留 | |

## 刪除

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| kind=ptr_table 混有三種資料，要逐項區分 | commit 15c78bfcd | 刪除 | 只在把資料寫進 src/ 時需要，流程已結束 |
| 命名規則與 11 個名稱已對齊 | repo rebuild_info/src_conventions.md:18 | 刪除 | 命名規則以 src_conventions.md 與 src_map.md 為準；其餘是經過的紀錄 |
| Ghidra 的改名工具會強制加 g_ 前綴，要改用內嵌腳本 | repo tools/rewrite_run/rename.py | 刪除 | 與這個資料夾的工具無關；改名用 tools/rewrite_run/rename.py |
| 563 個標籤的帳目（376、186、1、0 與三類 undefined） | run 重新匯出並執行 reconcile.py，得到 562 個標籤，311 個有同名定義、251 個 undefined | 刪除 | 數字已過時，也會隨 src/ 與 Ghidra 改變 |
| 權威缺口以建置回報的未定義符號為準 | repo tools/fd2_build/build_fd2.py | 刪除 | 建置現在沒有未定義符號；說明屬於 tools/fd2_build/ |
| 用 reconcile.py 對照標籤有沒有同名定義，用 verify_real.py 逐 byte 比對初始值 | run 以重新匯出的 Ghidra 資料執行兩支：reconcile.py 把 13 筆在 src/ 有定義的資料列為 undefined，verify_real.py 311 筆中 232 筆 FAIL，其中 231 筆以 `code_compare.py vs-original` 比對是相同的 | 刪除 | 兩支工具已刪：沒有腳本產生它們的輸入，結論不可靠，功能由 `ghidra_align` 與 `code_compare` 取代 |
