# 88: 改用 WPP386（三）：三個工具接受程式碼段開頭的資料（`dllload.c` 改 flat 的前置）

Status: resolved
Blocked by: (none)

## What to build

使用者決定 `ail/dllload.c` 與原廠相同、以 flat 模型編譯（[第 80 張](80-build-with-wpp386.md) Comments「規劃」「要請使用者決定的事」第 3 點）。這會讓 `cword` 的兩份 4 byte 初值位於程式碼段、模組第一個函式之前。改法與試做結果在[第 85 張](85-mf-scope-and-adoption-cost.md) Comments (A) 的第 2～4 點：

1. `tools/wgd/blockcov.py` 的 `check_unreached`：遊戲函式視窗內沒有被任何走訪到達的 fixup 目標，在「指向它的每個 fixup 都是某條被走訪指令（`LEA` 除外）的記憶體運算元位移」時判定為資料；引用者所在的函式要一起走訪。以立即數或資料中的指標引用的目標仍然拒絕。
2. `tools/code_compare/`：函式的範圍不延伸到下一個模組開頭的資料。
3. `tools/compiler_id/`：`omf.functions`／`cid.object_functions` 接受 `_TEXT` 第一個符號之前的資料；`test_dllload_module_is_the_original_s` 的期望值跟著改。

這張票不改建置旗標（旗標在第 89 張改）。

## Acceptance criteria

- [x] 三個工具各有測試涵蓋新規則，包含仍然要拒絕的情形
- [x] 在暫存區把 `dllload.c` 改成 flat 建置：`blockcov.py build` 通過、機器碼比對不再把那 8 byte 算成前一個函式的指令、`cid.object_functions` 讀得過 `DLLLOAD.OBJ`
- [x] 現行建置下三個工具的結果不變；`_index.md` 同步

## Comments

- 完成。三個工具用同一條判定規則，各自以自己的資料來源實作：程式碼段中的一個位址，在「指向它的每個 fixup 都是某條指令（`LEA` 除外）的記憶體運算元位移」時是資料。理由是這種指令在原地讀寫、不產生位址，而程式碼只能經由順序落入、跳躍或呼叫，或經由一個位址值（立即數、`LEA`、資料中的指標）進入。
  - **`tools/wgd/blockcov.py`**：`check_unreached` 多允許這一種；引用的指令必須是 fixup 所在函式自己的區塊走訪走得到的，引用者不是遊戲函式時為了這項檢查另外走訪它。這項安全檢查用自己的走訪判定，不採用 `code_compare` 的判定結果。
  - **`tools/code_compare/`**：這種位址不再是「另外的起點」，而是程式碼物件中的資料區段（key 是「下一個程式碼符號`.pre-`距離」），和其他資料區段一樣比內容、一樣當目標的名稱；涵蓋檢查把它算成已涵蓋。`Build` 新增 `code_targets`、`code_data`、`sites`、`walk_all()`、`accessed_at()`、`index()`，`Dec` 新增 `mem`。
  - **`tools/compiler_id/`**：`omf.leading_data()` 判定 `_TEXT` 第一個公開符號之前的 byte，`omf.functions`（`cid.object_functions`、`noprobe.py` 經它）接受判定為資料的那一段；另外要求位移 0 有被引用、區段內沒有相對跳躍或呼叫進入這一段。`dllload.py` 回報的「第一個函式之前的 byte 數」改取自它，所以那一段不是資料時 `dllload.py` 也會停下（原本只回報不判定）。
- 與票面寫法不同的兩處：
  - 票寫「函式的範圍不延伸到下一個模組開頭的資料」。實作沒有切函式範圍：CRT 的啟動碼（`_cstart_`）入口之後就是自己的資料，再後面才是它的程式碼，範圍一切就會把後面的起點留在範圍之外。改成資料不當起點、自成資料區段，效果相同：前一個遊戲函式沒有任何指令落在那 8 byte，指令序列與指紋和 `-ms` 的建置相同。
  - 票寫「現行建置下三個工具的結果不變」。`blockcov.py build` 產生的 `blockcov.json` 前後逐欄相同，`compiler_id` 讀現行目的檔的結果相同；`code_compare` 對遊戲函式（`fd2_*`、`main`）與 vendor 函式的指紋全部相同，但同一條規則也適用於現行建置中 CRT 程式庫的 6 處資料（`_cstart_` 的一個變數、三角函式的 3 個常數、`itoa`／`ltoa` 的字元表），它們原本被當成指令解碼，現在是資料區段，所以 15 個 CRT 函式的指紋改變、涵蓋檢查少列 2 個 byte。這些函式沒有任何遊戲函式或 vendor 函式引用其中的資料，`compare base` 對現行建置仍是 ALL SAME。
- 驗收的實跑結果：
  - 暫存區的 flat 建置（`workspace/t88/blockcov_flat/`，旗標只在記憶體中把 `ail/dllload.c` 的選項換成 `-4s -mf`）：`blockcov.build()` 回傳 0（624 個遊戲函式、46492 條指令、11254 個區塊起點，與現行建置相同；未走到的範圍內目標 3 個：兩個初值各由 `DLL_size`、`DLL_load` 的一條指令引用，加上原有的 CRT 初始化常式），每個遊戲函式的指紋與現行建置相同。`code_compare compare base`：不同的函式只有 `DLL_size`、`DLL_load`，新增的資料區段是 `DLL_read@ail/dllload.c.pre-8`、`.pre-4`，`fd2_load_save_and_init_engine` 不在不同的函式之列。`cid.object_functions` 讀得過這份 `DLLLOAD.OBJ`（模組沒有遊戲函式，回傳空的），`omf.leading_data` 是 8、`omf.functions` 是 18 個函式。
  - 測試（整份，以獨立的 process 執行）：`test_code_compare.py` 31 個、`test_blockcov.py` 29 個、`test_compiler_id.py` 53 個，以及用到 `code_compare` 的 `test_unit_scope.py` 6 個、`test_golden_cov.py` 19 個、`tools/wgd/test_cases.py` 25 個，全部通過。新增的是 `CodeData`（8 個）、`FlatModule`（5 個）、`LeadingData`（4 個）與 `test_dllload_module_is_the_original_s` 的後段；各自的拒絕情形寫在三個工具的 `_index.md`。
- 做的過程中發現並當場修掉的問題：
  - `test_code_compare.py` 的 fixup 突變測試每改一個 fixup 就單獨重新索引 fixup，新的資料判定因此被清掉、之後的自我比對判定不同。`Build._index_fixups()` 改成保留已有的判定，整個重讀用 `index()`。
  - 兩份審查（規範、規格）提出後修掉的：`omf.leading_data` 原本沒檢查相對跳躍進入那一段；資料區段的結尾沒有把後面的起點算進去；`blockcov` 與 `code_compare` 各寫一份相同的掃描（改成共用 `Build.accessed_at`）；測試中寫死的位移改成從目的檔與 fixup 求出。
- 沒有留下待辦項目；換旗標時才能做的三件事已寫在[第 89 張](89-wpp386-switch-compiler.md) Comments。
