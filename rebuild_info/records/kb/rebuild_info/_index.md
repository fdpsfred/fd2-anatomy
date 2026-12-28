# rebuild_info/_index.md

判斷者：agent
commit：61068403e

## L3-5 2:49380a3e9a71

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 本資料夾的主題：編譯器與程式庫、執行檔結構與連結設定、呼叫慣例、等價規則與寫法、建置與驗證 | repo rebuild_info/original_compiler.md；repo rebuild_info/crt/fid_match.md；repo rebuild_info/link/le_layout.md；repo rebuild_info/link/wlink_settings.md；repo rebuild_info/equivalence/watcom_abi.md；repo rebuild_info/equivalence/rules.md；repo rebuild_info/build_test/workflow.md | 修改 | 原來以「lasting reference」「toolchain」「鐵則」「踩雷」等詞描述，內容相同，改成白話 |
| 遊戲程式做了什麼見 `program_info/` | repo program_info/_index.md | 保留 | |
| 所有遊戲行為以原版執行檔為準 | repo GLOSSARY.md | 修改 | 原寫「`src/` 是本專案的 ground truth」；`GLOSSARY.md` 的定義是原版執行檔才是遊戲行為的唯一正解，`src/` 與它不同時要改 `src/` |
| 重建版要行為一致，不要求逐 byte 相同；層級的定義在 `rules.md` | repo rebuild_info/equivalence/rules.md | 改成連結 | 原來直接寫 Layer 2 與 Layer 3 的名稱，定義以 `rules.md` 為正本 |

## L9-14 6:66e19c56a8ff

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 建置並測試的起點是 `quickstart.md` | repo rebuild_info/quickstart.md | 保留 | |
| 改完 `src/` 要通過的關卡在 `verification.md` | repo rebuild_info/verification.md | 修改 | 原寫「四種驗證手段」；文件說明的不只四種，還有組語逐條比對、靜態 review、函式級模擬差分與時序計數，所以只指向關卡一節 |
| 寫法看 `src_conventions.md`，改之前也看 `rules.md` | repo rebuild_info/src_conventions.md；repo rebuild_info/equivalence/rules.md | 修改 | 補上等價規則的入口 |
| 指令與寫法的對照在 `original_compiler.md` 的「原版的指令對應的寫法」 | repo rebuild_info/original_compiler.md | 修改 | 改成直接連到那一節 |
| 系統與檔案、Ghidra 名稱、說明文件的對照在 `src_map.md` | repo rebuild_info/src_map.md | 保留 | |
| 實跑時與原版不同的問題在 `playtest_bugs.md` | repo rebuild_info/build_test/playtest_bugs.md | 改成連結 | 原來有「實機 playtest 根因」一節，重列 A～H 八類的名稱；那份文件開頭就有根因總覽表 |

## L18-24 7:fb36da4f2f29

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 頂層除 `_index.md` 外只有這五份文件 | run `ls rebuild_info`，是 `original_compiler.md`、`quickstart.md`、`src_conventions.md`、`src_map.md`、`verification.md` 與六個資料夾 | 保留 | |
| `quickstart.md` 的內容 | repo rebuild_info/quickstart.md | 修改 | 原寫的步驟是 Watcom 掛載、重生程式庫、建置與 golden 驗證；程式庫已隨 repo 提供、不必重生，步驟改成與那份文件現在的內容相同 |
| `verification.md` 的內容 | repo rebuild_info/verification.md | 修改 | 原來逐項列出各級關卡的步驟；索引只寫用途，步驟由那份文件提供 |
| `src_conventions.md` 的內容 | repo rebuild_info/src_conventions.md | 修改 | 原來逐項列出各節的細節；補上原來漏掉的唯讀資料一節 |
| `src_map.md` 的內容 | repo rebuild_info/src_map.md | 修改 | 原寫「三欄導航總覽」；表格有四欄：模組、`.c` 檔、Ghidra 中的代表、說明文件 |
| `original_compiler.md` 的內容 | repo rebuild_info/original_compiler.md | 修改 | 原來把各節的結論與數字都寫進索引；細節由那份文件提供，並補上原來漏掉的編譯單位一節 |

## L28-35 8:de3c183723d8

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 子資料夾只有這六個，各有 `_index.md` | run `ls rebuild_info/*/_index.md` 列出六份 | 保留 | |
| `equivalence/` 的內容 | repo rebuild_info/equivalence/rules.md；repo rebuild_info/equivalence/watcom_abi.md；repo rebuild_info/equivalence/pool_classification.md | 修改 | 原寫「fall-through 六模式」，`rules.md` 的順序落入模式是 A～E 五種；「BSS scalar-as-array」改稱相鄰的全域 |
| `link/` 的內容 | repo rebuild_info/link/le_layout.md；repo rebuild_info/link/code_coverage.md；repo rebuild_info/link/wlink_settings.md；repo rebuild_info/link/omf_386.md | 修改 | 原寫「從 binary 反推的 `wlink` 命令」，`wlink_settings.md` 記的是重建版的設定；目的檔格式原來只寫 Easy OMF-386，實際也說明標準的 32 位元 OMF |
| `crt/` 的內容 | repo rebuild_info/crt/fid_match.md；repo rebuild_info/crt/symbol_inventory.md；repo rebuild_info/crt/matched_function_sources.md；repo rebuild_info/crt/lookup_9.5a.json | 修改 | 原來把 `crt_equivalent_*` 概括成「預設處理常式」並單獨列出，改寫成整個資料夾的用途 |
| `ail/` 的內容 | repo rebuild_info/ail/inventory.md；repo rebuild_info/ail/calling_convention.md；repo rebuild_info/ail/public_api_semantics.md；repo rebuild_info/ail/omf_emit_rules.md；repo rebuild_info/ail/build_quirks.md | 修改 | 用詞改成白話，補上建置與執行的陷阱 |
| `build_test/` 的內容 | repo rebuild_info/build_test/workflow.md；repo rebuild_info/build_test/playtest_bugs.md；repo rebuild_info/build_test/toolchain_quirks.md | 修改 | 補上工具陷阱 |
| `records/` 的內容 | repo rebuild_info/records/_index.md | 改成連結 | 原來逐一列出紀錄的種類，與 `records/_index.md` 的「種類」表重複，而且漏了對話說話者、刪減與未用、runtime 確認、英文以外文字的判斷等種類 |

## 刪除

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 「對照組資料」一節：四個版本的 fidb 與 FidQuery 結果不入 git，重生方式見工具文件 | repo tools/program_analysis/crt_fid_match/_index.md | 刪除 | 工具文件已寫中間產物不進版控與重做的步驟，`crt/_index.md` 也連到它 |
| 根因類別 A～H 的名稱、每類含哪些內容 | repo rebuild_info/build_test/playtest_bugs.md | 刪除 | 與該文件的根因總覽重複；入口改寫在「從哪裡開始」 |
