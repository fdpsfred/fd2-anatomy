# rebuild_info/

把原版執行檔重建成 `FD2.EXE` 需要的知識：編譯器與程式庫、執行檔的結構與連結設定、呼叫慣例，維護 `src/` 時要守住的等價規則與寫法，以及怎麼建置、驗證與找出問題。遊戲程式做了什麼見 [`program_info/`](../program_info/_index.md)。

所有遊戲行為以原版執行檔為準；重建版要與它行為一致，不要求逐 byte 相同（層級的定義見 [`rules.md`](equivalence/rules.md#等價層級)）。

## 從哪裡開始

- 從零開始建置並測試：[`quickstart.md`](quickstart.md)
- 改完 `src/` 之後要通過哪些關卡：[`verification.md`](verification.md#改動-src-後的驗證關卡)
- 新寫或改寫程式碼時的寫法：[`src_conventions.md`](src_conventions.md)；改之前也要看等價規則 [`rules.md`](equivalence/rules.md)
- 原版的某一段指令對應哪一種 C 寫法：[`original_compiler.md`](original_compiler.md#原版的指令對應的寫法)
- 某個系統的程式在哪個檔案、對應哪些 Ghidra 名稱與說明文件：[`src_map.md`](src_map.md)
- 實際執行時與原版不同，想看類似的問題怎麼解決：[`playtest_bugs.md`](build_test/playtest_bugs.md)

## 檔案

| 檔案 | 內容 |
|---|---|
| [`quickstart.md`](quickstart.md) | 從零重現建置與測試環境的一頁說明：需要準備的工具與檔案、建置 `FD2.EXE`、確認結果與 baseline 相同、以腳本遊玩做回歸測試，細節連到各工具的文件 |
| [`verification.md`](verification.md) | 各種驗證手段的原理、限制與分工，以及改動 `src/` 或音效程式庫後，依改動性質必須通過的關卡與指令 |
| [`src_conventions.md`](src_conventions.md) | `src/` 與 Ghidra 的寫作規則：命名、註解、手寫組語函式的兩份實作、struct、列舉與常數、全域的型別、唯讀資料、header，以及 C++ 編譯器接受的寫法 |
| [`src_map.md`](src_map.md) | `src/` 的模組地圖：每個模組有哪些 `.c` 檔、Ghidra 中的代表名稱與說明文件，以及檔名與識別字的命名規則 |
| [`original_compiler.md`](original_compiler.md) | 原版的編譯器與原始碼語言：判定的證據、版本與編譯選項、記憶體模型、浮點選項、編譯單位，沒有堆疊探測的函式與 `DLLLOAD.C` 模組的判定，以及原版指令與 C 寫法的對照表 |

## 子資料夾

| 資料夾 | 內容 |
|---|---|
| [`equivalence/`](equivalence/_index.md) | 等價規則：等價層級、必須對齊原版指令的例外、相鄰的全域與函式順序落入的五種模式；另有呼叫慣例與函式的四個 pool 分類 |
| [`link/`](link/_index.md) | 原版執行檔的 LE 結構與函式涵蓋、重建版的連結設定與編譯旗標，以及目的檔格式（標準 32 位元 OMF 與 Easy OMF-386） |
| [`crt/`](crt/_index.md) | 原版連結的 Watcom 執行期程式庫（CRT）：版本與來源程式庫、函式的命名、每個函式來自哪個目的檔，以及位址與名稱的對照資料 |
| [`ail/`](ail/_index.md) | Miles 音效程式庫 AIL：函式與資料、呼叫介面、公開函式的行為，以及重建成 `ailv3.lib` 的規約與陷阱 |
| [`build_test/`](build_test/_index.md) | 建置 `FD2.EXE`、放進遊戲環境與原版對照遊玩的流程，實跑才發現的問題與根因，以及 Watcom、DOS、DOSBox-X 的陷阱 |
| [`records/`](records/_index.md) | 判斷者的紀錄：每一筆判斷的結論與依據，依種類分資料夾；種類、格式與檢查工具見它的 `_index.md` |
