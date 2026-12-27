# rebuild_info/

`src/` 是已可用 Watcom C/C++ 9.5a 編譯、通過遊玩測試的 FD2.LE 重建成品，是本專案的 ground
truth。本資料夾是維護這份重建碼的 lasting reference：把 FD2.LE 對映回 C source 需要的
toolchain、vendor lib、連結環境與 ABI 細節，維護 `src/` 時要守住的等價鐵則，以及實際把它
建出來、跑起來、抓 bug 的經驗。`program_info/` 回答「FD2 現在做什麼」，本資料夾回答「怎麼把
它重建成等價執行檔、以及重建時哪裡會踩雷」。

等價目標是 Layer 2（functionally-exact），不追求 Layer 3（byte-exact），詳見
`equivalence/rules.md`。

## 從哪裡開始

- 想從零重現建置＋測試環境：`quickstart.md`
- 想把某個 `src/` 模組對回 Ghidra 符號與對應 program_info 文件：`src_map.md`
- 想理解 eqcheck / FD2_REPLAY / playthrough golden / 原版差分四種驗證手段，或改動 src/ 後要過哪些關卡：`verification.md`
- 想知道 src/ 與 Ghidra 的識別字、struct、enum、常數、全域與 header 該怎麼寫：`src_conventions.md`
- 想知道原版是哪一個編譯器產生的、原版的某一段指令對應 src/ 的哪一種寫法：`original_compiler.md`

## 子資料夾

| Sub-folder | 內容 |
|---|---|
| `equivalence/` | 維護 `src/` 的等價鐵則與結構分類：三層等價 invariant、時序敏感函式與 math intrinsic 例外、fall-through 六模式、絕對位址改 symbol、BSS scalar-as-array、四 pool 分類法、Watcom 32-bit ABI（三種 calling convention / `__CHK` / dispatch 簽名 / shared epilogue fragment）|
| `link/` | FD2.LE 的 LE binary 靜態 layout（3 object / DGROUP 內部排列 / fixup section 統計 / 入口流程）、object 1 的函式涵蓋、從 binary 反推的 `wlink` 命令與旗標政策、Watcom Easy OMF-386 格式 quirks、DOS/4GW bind stub |
| `crt/` | Watcom 9.5a CRT 的命名約定、符號 inventory、`crt_equivalent_*` wrapper、Function ID lookup table 與版本判定 |
| `ail/` | Miles AIL audio library 在 FD2.LE 內的 inventory、抽 `.obj` 邊界、ABI 契約（clobber pragma）、OMF emit 規約、public API 語意 |
| `build_test/` | 把 `src/` 實際 compile + link 出 FD2.EXE、放進完整遊戲環境對照原版實機 playtest 的工作流程與解過的 bug |
| `records/` | 判斷者紀錄：逐筆歸類、函式層級判斷、靜態 review 對照紀錄、資料物件、例外紀錄、詞彙補充請求、知識庫核對紀錄、第 2 層輸入清單、Ghidra 對齊的 flow override 與無 src/ 函式紀錄、手寫組語函式之間經暫存器共用的狀態，依種類分資料夾，格式、共通規則與各種類的點名腳本在 `records/_index.md` |

各 sub-folder 內含自己的 `_index.md`。

## 頂層檔案

| 檔案 | 內容 |
|---|---|
| `original_compiler.md` | 原版的編譯器與原始碼語言：遊戲函式是 Watcom C++ 編譯器 WPP386 的輸出而原始碼是 C 風格，三條證據（字串常數的份數、迴圈的排列、位元組比較）與逐函式距離（兩個編譯器的對照，以及重建版實際建置與原版的距離）、沒有分辨力的項目、版本與編譯選項、記憶體模型（遊戲函式是 flat 模型的依據、兩種模型在兩個編譯器下可觀察的差別）、浮點選項（遊戲的程式用 `-fpi` 的依據、原版每個含浮點運算的目的檔、連入的 387 模擬器做什麼）、會留痕跡的 C++ 用法逐項的查法、沒有堆疊探測的 91 個函式逐一的判定（手寫組語、編譯器留下的片段、關掉探測編譯的函式；後者屬於音效程式庫另外編譯的 `DLLLOAD.C` 模組）、`DLLLOAD.C` 模組的 18 個函式（判定依據與原廠原始碼的出處、WCC386 加 `-4s` 時逐函式與原版的距離全為 0、原廠的 flat 記憶體模型、它放在程式碼段的 8 byte 初值與讀程式碼段的工具對這一段的判定）與「編譯器產不出」各條依據的驗證、手寫組語函式的 `cdecl` 宣告（原版呼叫點的證據與逐函式的建置實驗）、改寫 src/ 用的寫法對照表（原版的指令在 WPP386 下對應哪一種寫法：比較、遮罩、常數、迴圈，與在個別函式上實測的寫法；`ail/dllload.c` 在 WCC386 下的對應另列） |
| `quickstart.md` | 從零重現建置＋測試環境的端到端單頁：Watcom 掛載、vendor lib 重生、`build_fd2.py` 建置、golden playtest 驗證，各步指向對應 `tools/*/_index.md` |
| `src_conventions.md` | src/ 與 Ghidra 的正式寫作規則：真相來源與英文規定、命名（小寫底線、專有名詞常數的類別前綴）、函式標頭與 plate、全域的標頭與 Ghidra 資料位址的註解、手寫組語函式兩份實作的排列與寫法（共用標頭、區段與標籤、區段的 `modify`、經暫存器傳遞的函式的原型）、struct 版面與 `offsetof`／`sizeof` 斷言、enum 常數搭配固定寬度整數與 `/* enum X */` 註解、遮罩旗標與 bitfield 的例外、`#define` 的用途、欄位選擇器、畫面位址、文字 ID、全域的型別、依子系統拆分的 header 與 Ghidra category、C++ 編譯器接受的寫法（`extern "C"` 的位置、函式指標表的定義、檔名維持 `.c`、只保證 WPP386 可編譯）、Ghidra 中寫法不同的資料怎麼對上 src/ |
| `src_map.md` | `src/` 16 個模組 ↔ Ghidra 命名體系（`fd2_` / `data_fd2_` / `crt_` / `AIL_` 與 `DLLLOAD.C` 的原廠名稱）↔ 對應 program_info 文件的三欄導航總覽，含 8.3 檔名與符號命名規則 |
| `verification.md` | eqcheck（rename 功能等價 gate）、FD2_REPLAY（gated replay 建置）、playthrough golden、原版 runtime 差分四種驗證手段的 KB 級說明（含驅動原版的按鍵注入：autotype 的限制與依模擬時間送鍵），各段指向對應工具；改動 src/ 後依改動性質分三級（只改註解 / 只改名稱 / 改到 code 或 data）的必過關卡與指令：改到 code 或 data 時以機器碼比對分快速通道與完整路徑，完整路徑的組語逐條比對、靜態 review 點名、只跑受影響函式的整局差分與改變區塊回報、第 2 層模擬差分、時序計數、自我回歸的挑選與 golden 重新凍結，合併佇列與 Ghidra 對齊佇列、里程碑、DOSBox-X 同時數，baseline 由合併佇列更新 |

## 實機 playtest 根因

`build_test/playtest_bugs.md` 是「Layer-2 功能等價 emit 在真實遊戲執行時悄悄偏離原版」這類 bug 的
正典，按八個根因類別 A–H 整理：A 跨 vendor 呼叫的暫存器 clobber、B 未初始化全域（`_BSS`）
scalar 相鄰與順序、C 資料型別號性、D 熱迴圈 codegen 時序、E 硬編絕對位址、F math intrinsic 呼叫
形式、G stack-probe 分佈、H 折疊基底歸錯符號。每類含症狀、一句根因、教訓與排障經驗，機制細節指向
對應正典。

## 對照組資料

CRT 版本判定用的 4 個版本 fidb（9.5a 正本 + 9.5/9.5b/9.5c 對照組）與 FidQuery 結果屬 pipeline
intermediate，不入 git，重生方式見 `tools/program_analysis/crt_fid_match/_index.md`。
