# tools/compiler_id/_index.md

判斷者：agent
commit：0b0f442aa

## L3-7 3:4b6541730d8e

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 工具判定原版遊戲函式的編譯器、有沒有混用、選項與原始碼語言，結論在 original_compiler.md | repo tools/compiler_id/survey.py:1-14；repo tools/compiler_id/memmodel.py:1-31；repo tools/compiler_id/fpmodel.py:1-22；repo tools/compiler_id/traces.py:1-19；repo rebuild_info/original_compiler.md:9-26 | 修改 | 原來沒有提到編譯選項；`memmodel.py` 與 `fpmodel.py` 判定的正是記憶體模型與浮點選項 |
| 工具只列事實，判斷寫在 signatures.py 與 data/ | repo tools/compiler_id/signatures.py:1-7；repo tools/compiler_id/explain.py:1-13；repo tools/compiler_id/data/no_probe.tsv:1-4 | 保留 | |
| 指令、環境、輸出、判讀的注意事項與測試在 usage.md | repo tools/compiler_id/usage.md | 修改 | 原來都寫在索引；索引只寫用途與指引，所以搬到新的 usage.md，核對結果在它自己的紀錄 |

## L11-17 6:81acf0d87981

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| fndiff.py、signedness.py 讀正式建置的目的檔 | repo tools/compiler_id/fndiff.py:35-36,83-119；repo tools/compiler_id/signedness.py:27-28,46-83；run `python tools/compiler_id/fndiff.py fd2_check_battle_end_condition`，differing 0、exit 0；run `python tools/compiler_id/signedness.py`，functions 0、places 0、exit 0 | 修改 | 從各節的指令中挑出改寫 src/ 時會用的，放到最前面 |
| wppcheck.py 在 DOSBox-X 內編譯 src/ 與 tests/ | repo tools/compiler_id/wppcheck.py:1-14,92-108；run `python tools/compiler_id/wppcheck.py`，84 次編譯、有訊息的 0 個、exit 0 | 保留 | |

## L21-41 21:ce223a1505a0

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| compile.py、wppcheck.py 的用途 | repo tools/compiler_id/compile.py:1-23；repo tools/compiler_id/wppcheck.py:1-14 | 修改 | 原來逐項說明 tag、旗標與內部函式；tag 與旗標搬到 usage.md，內部函式的說明在程式的 docstring |
| survey.py、diffcat.py、explain.py、fndiff.py、signedness.py 的用途 | repo tools/compiler_id/survey.py:1-14,205-237；repo tools/compiler_id/diffcat.py:1-22；repo tools/compiler_id/explain.py:1-13,50-79；repo tools/compiler_id/fndiff.py:1-26；repo tools/compiler_id/signedness.py:1-18 | 修改 | 原來同時寫輸出的欄位與做法，精簡成用途 |
| units.py 從共用的結尾找編譯單位，並可實驗兩檔合成一個單位 | repo tools/compiler_id/units.py:1-28,43-65,104-127 | 修改 | 原來描述併段的步驟，精簡成用途 |
| micro.py、datalay.py 的用途 | repo tools/compiler_id/micro.py:1-16；repo tools/compiler_id/datalay.py:1-20 | 修改 | 原來把每一份小型測試檔的內容都寫在這一列；改由檔案開頭的註解說明，對應表在 usage.md |
| asmdecl.py、noprobe.py 的用途 | repo tools/compiler_id/asmdecl.py:1-27；repo tools/compiler_id/noprobe.py:1-41 | 修改 | 精簡成用途 |
| dllload.py、memmodel.py、fpmodel.py 的用途 | repo tools/compiler_id/dllload.py:1-26；repo tools/compiler_id/memmodel.py:1-31；repo tools/compiler_id/fpmodel.py:1-22 | 修改 | 精簡成用途；實測的結果在 original_compiler.md |
| quirks.py、driver.py、strings_scan.py、traces.py 的用途 | repo tools/compiler_id/quirks.py:1-31；repo tools/compiler_id/driver.py:1-10；repo tools/compiler_id/strings_scan.py:1-9；repo tools/compiler_id/traces.py:1-19 | 修改 | quirks.py 原來列出每一項陷阱，那是 toolchain_quirks.md 的內容；其餘精簡 |

## L45-54 10:28c510188a26

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| omf.py 讀標準的 32 位元 OMF，parse 與 objects 不能讀 Easy OMF-386，library 兩種都可以 | repo tools/compiler_id/omf.py:1-27,145-193；run 以 omf.py 的 _parse 逐一讀 9.5a 的 CLIB3S.LIB，316 個標準模組都讀得到，有 COMENT 0xAA「80386」的 55 個都讀不了，library 讀出 371 個模組；run 以 omf.py 的 objects 讀同一個 LIB，以 OmfError 拒絕，訊息是「an Easy OMF-386 module, not read here」；run test_compiler_id.py 的 test_easy_omf_module_is_refused，修正前失敗、修正後通過 | 修改 | 原寫「目的檔（Easy OMF-386）」；編譯器的輸出是標準的 32 位元 OMF，而且這支程式讀不了 Easy OMF-386，所以改正並寫明限制 |
| 函式的程式碼不一定連續，pieces 給出每一段 | repo tools/compiler_id/omf.py:504-537；ghidra 0x205BE-0x205D9, 0x2067D-0x206C4 | 修改 | 原來在這一列寫出整套判定規則與例外；規則在 pieces 與 leading_data 的 docstring，索引只留結論 |
| cid.py、signatures.py 的用途 | repo tools/compiler_id/cid.py:1-7,35-47,125-134,289-303,343-345,357-374,403-407；repo tools/compiler_id/signatures.py:1-7 | 修改 | 原來寫出找出各段的步驟與兩個例子；步驟在 docstring，例子在 original_compiler.md |
| micro/*.c 每一份的用途寫在開頭的註解 | repo tools/compiler_id/micro/loops.c:1；repo tools/compiler_id/micro/runon.c:1-7；repo tools/compiler_id/micro/layout.c:1-6；run 讀 28 份小型測試檔的開頭，每一份都有說明 | 修改 | 原來散在三列中逐份說明 |
| 三份 data/ 紀錄的內容 | repo tools/compiler_id/data/nearer_wcc.tsv:1；repo tools/compiler_id/data/no_probe.tsv:1-5；repo tools/compiler_id/data/asm_decl.tsv:1-6；run `python tools/compiler_id/noprobe.py rollcall`，failures 0；run `python tools/compiler_id/asmdecl.py --rollcall`，failures 0 | 修改 | 原來附在工具的說明裡，改成各自一列 |
| 清單與資料夾現況相同 | run `ls tools/compiler_id tools/compiler_id/data`，除 __pycache__ 與 _index.md、usage.md 外都在表中 | 保留 | |

## 刪除

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 測試各類別逐項驗證了什麼（「測試」一節的四大段） | repo tools/compiler_id/test_compiler_id.py | 刪除 | 索引不寫測試內容；每一項的說明在測試的名稱與 docstring，跑法搬到 usage.md |
| `fd2_check_battle_end_condition`、`fd2_play_palette_fade_to_black` 兩個函式的入口與迴圈位址 | ghidra 0x205BE, 0x2067D, 0x1F882, 0x1F503；repo rebuild_info/original_compiler.md:120 | 刪除 | 內容正確，但正本在 original_compiler.md「逐函式的距離」 |
| 快照給 `fd2_load_and_fade_in_cinematic_image` 的大小是 0x86 = 0x64 + 0x22 | repo tools/compiler_id/cid.py:208-219 | 刪除 | 說明為什麼不用快照的大小，屬於程式的實作，理由已寫在 elsewhere 的 docstring |
| 腳本中沒有寫死的位址或數量 | repo tools/compiler_id/traces.py:159；repo tools/compiler_id/test_compiler_id.py:888-918 | 刪除 | 開發規範，不是使用者需要的說明 |
