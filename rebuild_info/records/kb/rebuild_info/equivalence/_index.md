# rebuild_info/equivalence/_index.md

判斷者：agent
commit：440efce3d

## L3-3 1:c3ec8b9dcabf

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 本資料夾是維護 `src/` 的等價規則，加上對應 C 原始碼用的分類與呼叫慣例 | repo rebuild_info/equivalence/rules.md:1-5；repo rebuild_info/equivalence/watcom_abi.md:1-3；repo rebuild_info/equivalence/pool_classification.md:1-8 | 保留 | |
| 等價目標是 Layer 2，不要求逐 byte 相同 | repo rebuild_info/equivalence/rules.md | 改成連結 | 原來在這裡寫 Layer 2、Layer 3 的英文名稱；定義以 `rules.md`「等價層級」為正本，這裡只留一句 |

## L5-11 6:f278b0728e3e

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 資料夾中的文件只有這三份 | run `git ls-files rebuild_info/equivalence`，除 `_index.md` 外是 `pool_classification.md`、`rules.md`、`watcom_abi.md` | 保留 | |
| `rules.md` 的內容：三個層級、三種例外、字串與絕對位址、相鄰與索引 | repo rebuild_info/equivalence/rules.md:7-244 | 修改 | 原來把手寫組語規則的小節逐項列出，又把相鄰全域的規則稱為「scalar-as-array」；索引只留主題，細節在 `rules.md` |
| 順序落入有五種模式 A～E | repo rebuild_info/equivalence/rules.md:246-287 | 修改 | 原寫「6 種模式（A..F）」；`rules.md` 只有模式 A 到 E |
| `watcom_abi.md` 的內容 | repo rebuild_info/equivalence/watcom_abi.md:5-211 | 修改 | 原來沒有提到 CRT 數學函式的 double 回傳，又列出堆疊框架一節的細項與 `enum` 的號性等結論；補上前者，後者由 `watcom_abi.md` 提供 |
| `pool_classification.md` 的內容 | repo rebuild_info/equivalence/pool_classification.md:1-112 | 修改 | 原來只寫命名分類與兩種填充；文件還說明怎麼列出一個 pool 的函式與軟體中斷的 stub 表 |

## L13-17 4:9fafe0ac796e

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 呼叫圖與 pool 分類由 `tools/program_analysis/` 產生 | repo tools/program_analysis/_index.md；run `python tools/program_analysis/build_call_graph.py --out <暫存資料夾>`，exit 0，寫出 `call_graph.json`、`.dot`、`.md`，每個函式都有 pool | 改成連結 | 原來有「全程式 call graph」一節，同一個重生步驟的連結寫了兩次；合併成一個連結 |
| 改動 `src/` 後的關卡在 `verification.md` | repo rebuild_info/verification.md:177-596 | 保留 | 新增的連結 |
| 違反等價規則造成的實際錯誤在 `playtest_bugs.md` | repo rebuild_info/build_test/playtest_bugs.md:1-8,18-180 | 保留 | 新增的連結 |

## 刪除

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| `src/` 是本專案的 ground truth | repo GLOSSARY.md；repo rebuild_info/equivalence/rules.md:3 | 刪除 | 所有遊戲行為的唯一正解是原版執行檔，`src/` 是依它重建的 |
| `src/` 可用 Watcom 9.5a 編譯、已通過遊玩測試 | repo rebuild_info/original_compiler.md；repo rebuild_info/build_test/playtest_bugs.md | 刪除 | 屬於專案狀態，不是這個資料夾的用途；編譯器與實機測試各有正本 |
| 分類由 `categorise()` 決定，emit_action 由 `emit_action_for()` 產生 | repo tools/program_analysis/build_call_graph.py:83-108；repo rebuild_info/equivalence/pool_classification.md:3-4 | 刪除 | 說法正確，但屬於工具的內部步驟；`pool_classification.md` 與工具自己的文件已有說明 |
| call graph 不常駐，要用時重生 | repo tools/program_analysis/_index.md | 刪除 | 說法正確；輸出位置與指令已寫在工具的文件 |
