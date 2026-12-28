# tools/src_ghidra_refine/_index.md

判斷者：agent
commit：97fe92807

## L3-3 1:3f5e05e08963

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 只留下還被引用的試做腳本；正式工作用正式工具 | run `git grep proto_`，每支腳本都在 L5-11 列出的地方出現；repo tools/asm_align/_index.md；repo tools/wgd/_index.md；repo tools/fd2_play/golden_cov.py | 修改 | 原寫輸出一律寫到固定的資料夾；`proto_le_flatten.py` 寫到參數指定的位置、`proto_cov_map.py` 只印在畫面，所以移到各腳本說明。組語比對的正式工具另外寫出，表中沒有它 |

## L5-9 5:6f08b0319f50

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 三支測試用 proto_asmalign_build.py 建置要測的重建版 | repo tools/asm_align/test_asm_align.py:61-64,128；repo tools/timing/test_timing.py:68-85；repo tools/func_io/test_func_io.py:47-59 | 修改 | 原寫「建置手寫組語版」；asm_align 的測試也建置 `c` 變體 |
| ADR 0001 與 workflow.md 引用三支編譯器實測；其中一支用到 proto_le_flatten.py | repo docs/adr/0001-handwritten-asm-functions-as-inline-asm.md:18；repo rebuild_info/build_test/workflow.md:57；repo tools/src_ghidra_refine/proto_asmalign_auxsyntax_probe.py:233 | 修改 | 補上連結與各自引用的是什麼；workflow.md 只引用 `compile_cases()` |
| test_golden_cov.py 拿 proto_cov_map.py 的結果來比 | repo tools/fd2_play/test_golden_cov.py:7-9,37,259 | 保留 |  |

## L11-11 1:5dfd08a27f53

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 旗標、案例與輸出檔寫在檔案開頭；輸出路徑的根目錄 | repo tools/src_ghidra_refine/proto_asmalign_build.py:1-37；repo tools/src_ghidra_refine/proto_asmalign_probe.py:1-26；repo tools/src_ghidra_refine/proto_asmalign_tailmerge_probe.py:1-35；repo tools/src_ghidra_refine/proto_asmalign_auxsyntax_probe.py:1-37 | 修改 | 新增；細節原來整段抄在索引，現在指到檔案開頭的說明 |

## L13-21 9:e807dabb3087

commit：ff7ee21ca

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| proto_asmalign_build.py 的變體、--merge-rle、不跑關卡、輸出位置 | repo tools/src_ghidra_refine/proto_asmalign_build.py:325-327,371-373,402-452；run 讀 `wrapped_edits()`，結果是空的，`asm_funcs()` 的 68 個函式全部來自 src/ | 修改 | 原寫把目標函式包成 C 與組語兩份；src/ 已有全部的組語版，現在沒有要包裝的函式，實際只搬動 `pixels_decode_rle`。補上 `--replay-flags` 的輸出資料夾 |
| proto_asmalign_probe.py 實測哪些寫法 | repo tools/src_ghidra_refine/proto_asmalign_probe.py:37,46-60,252-275,352-370,416-456 | 修改 | 縮短，案例細節在檔案內 |
| proto_asmalign_tailmerge_probe.py 實測尾段合併；compile_cases() 是共用函式 | repo tools/src_ghidra_refine/proto_asmalign_tailmerge_probe.py:1-35,46,581-649 | 修改 | 縮短，案例細節在檔案內 |
| proto_asmalign_auxsyntax_probe.py 實測註解位置與長度上限 | repo tools/src_ghidra_refine/proto_asmalign_auxsyntax_probe.py:52,83-122,146-161 | 修改 | 縮短，案例細節在檔案內 |
| proto_le_flatten.py 的作用與輸出 | repo tools/src_ghidra_refine/proto_le_flatten.py:27-67；run `python tools/src_ghidra_refine/proto_le_flatten.py fd2_game_files/FD2.EXE OUT`，3 個物件、7944 筆 fixup，另寫 OUT.objects.json | 修改 | 刪掉「重建版以此匯入 Ghidra」：現在的使用者是直接呼叫 `flatten()` 的兩支腳本 |
| proto_cov_map.py 可合併多次執行、只印在畫面、用目前的 map | repo tools/src_ghidra_refine/proto_cov_map.py:21,56-72；run 對 boot 與 combat_attack 兩次執行的資料夾，合併結果 141 / 620 個遊戲函式 | 修改 | 補上用的是哪一份 map：map 與產生 COV.BIN 的建置不同時結果會錯 |
| 輸出資料夾一次只給一個行程使用，讀輸出的程式以 `hold()` 占用；`test_proto_asmalign_build.py` 測試占用與等待 | repo tools/src_ghidra_refine/proto_asmalign_build.py；repo tools/timing/test_timing.py；repo tools/func_io/test_func_io.py；repo tools/asm_align/test_asm_align.py；run `test_proto_asmalign_build.py`，3 項通過：占用時另一個行程的建置會等待，占用者結束後才開始，三支測試都在清空自己的資料夾之前先占用 | 修改 | 新增 |

## 刪除

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 各腳本的案例名稱、步驟、紀錄格式與判定規則 | repo tools/src_ghidra_refine/proto_asmalign_tailmerge_probe.py | 刪除 | 原在檔案用途表；都是內部步驟，各檔開頭的說明已有 |
| Ghidra 沒有可用的 LE 載入器，重建版以此 raw 匯入 | run `git grep proto_le_flatten`（不計工作議題檔與核對紀錄），只有 tools/src_ghidra_refine/ 內的兩支腳本呼叫它 | 刪除 | 原在 `proto_le_flatten.py` 一列；沒有現行流程這樣匯入 |
| 組語比對早期版、城鎮巨集與送鍵 TSR 的七支腳本（proto_asmalign_insncmp_cs*、proto_town_macro、proto_keyinj*、proto_kbd_heartbeat、proto_wgd_orig） | run `git grep` 每個檔名，資料夾以外只有改名請求的紀錄與 DOSBox-X 豁免清單提到；repo tools/asm_align/_index.md；repo tools/wgd/_index.md | 刪除 | 一次性的試做，正式工具已取代，沒有程式使用；早期版還會誤報一個函式 |
