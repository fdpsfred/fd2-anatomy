# tools/wgd/_index.md

判斷者：agent
commit：3d0dad371

## L3-3 1:5a4aab8723d5

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 兩邊吃同一個存檔與排程，在靜置檢查點比對，是第 3 層 | repo tools/wgd/wgd.py；repo tools/wgd/decode.py；repo rebuild_info/verification.md | 保留 |  |
| 原版未修改；重建版是正式建置或區塊涵蓋率版 | repo tools/wgd/cases.py；repo tools/wgd/blockcov.py；run `python tools/wgd/blockcov.py build`，exit 0 | 修改 | 原寫「兩邊都跑未修改的執行檔」；加上 `--cov` 時重建版那一邊跑的是連結時多加埋點的建置 |
| 固定 cycles、`-silent`、送鍵 TSR | repo tools/wgd/dosrun.py；repo tools/wgd/keyinj.S | 修改 | 補上 TSR 是什麼 |
| 原理與何時跑見 verification.md | repo rebuild_info/verification.md | 保留 |  |

## L7-14 8:b2c2e2fe5c57

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 排程、案例、輸出、區塊涵蓋率四份文件各涵蓋列出的主題 | repo tools/wgd/schedules.md；repo tools/wgd/cases.md；repo tools/wgd/output.md；repo tools/wgd/blockcov.md | 保留 |  |
| 案例清單與取值依據的位置 | repo tests/wgd/_index.md；repo tests/wgd/case_values.md | 修改 | 原寫「各案例的值與驗收結果」在 `tests/wgd/_index.md`；取值依據已搬到 case_values.md，驗收結果已刪除 |

## L18-23 6:d95fc3151aa5

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| `select --changes --run` | repo tools/wgd/cases.py；run `python tools/wgd/cases.py select fd2_calc_magic_damage --fixed fd2_calc_magic_damage --run --jobs 3`，挑出 12 個案例並以區塊涵蓋率版執行；run `python tools/wgd/cases.py select --changes compare.json`（不加 `--run`），exit 0，印出挑到的案例與沒有案例進入的函式；run `python tools/wgd/cases.py select --changes compare.json --run`，比對結果沒有差異，exit 0，挑到 0 個案例，照樣建置區塊涵蓋率版並印出空的改變區塊回報 | 保留 |  |
| `run 案例 --both` | repo tools/wgd/cases.py；run `python tools/wgd/cases.py run ch01_new_game --both`，exit 0，原版的來源是 `run`，3/3 個檢查點一致 | 保留 |  |
| `run --all [--cov]` | repo tools/wgd/cases.py；commit 57c44b3fd；commit ad964e037 | 保留 |  |
| `list` | run `python tools/wgd/cases.py list`，exit 0，列出 143 個案例 | 保留 |  |

## L25-25 1:847f4a179fc0

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 需要 DOSBox-X、Watcom、LLVM | repo tools/wgd/dosrun.py；repo tools/wgd/keyinj.py；repo tools/wgd/cases.py | 保留 |  |
| 四支程式一載入就需要 `capstone` 與 `keystone-engine`；挑案例需要 `scipy` | repo tools/wgd/cases.py；repo tools/wgd/blockcov.py；run 逐一 import `tools/wgd/` 的程式並列出載入的外部套件，只有這四支載入這兩個套件 | 修改 | 原寫只有區塊涵蓋率版需要 `keystone-engine`；`cases.py` 開頭就載入 `blockcov.py`，所以列案例也需要，另外漏寫 `capstone` |
| 同時執行數受名額限制；輸出在 `workspace/wgd/` | repo tools/wgd/dosrun.py；repo tools/wgd/wgd.py；repo tools/dosbox_slots/dosbox_slots.py | 保留 |  |

## L29-36 8:9990ffc3dada

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 六支程式的用途、子指令與說明所在 | repo tools/wgd/cases.py；repo tools/wgd/origcache.py；repo tools/wgd/wgd.py；repo tools/wgd/decode.py；repo tools/wgd/snapshot.py；repo tools/wgd/srcsize.py；repo tools/wgd/cases.md；repo tools/wgd/output.md | 保留 |  |

## L37-37 1:2c5586afab1f

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 準備目錄、執行、複製快照 | repo tools/wgd/dosrun.py | 保留 |  |
| 其他工具也用它 | repo tools/fd2_diff/run_original.py；repo tools/state_snap/state_snap.py；repo tools/key_timing/key_timing.py；repo tools/emu/battlesnap.py；repo tools/ail_extract/sound_run.py | 修改 | 原寫只有 `run_original.py`；用它的工具不只一支 |

## L38-45 8:25e32ec5d2e1

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 送鍵、五支產生器、陣亡存檔與區塊涵蓋率版的用途、子指令與說明所在 | repo tools/wgd/keyinj.py；repo tools/wgd/macro.py；repo tools/wgd/endturn.py；repo tools/wgd/town.py；repo tools/wgd/newgame.py；repo tools/wgd/townmenu.py；repo tools/wgd/deadsave.py；repo tools/wgd/blockcov.py；run 各支的 `--help`，子指令與表中相同 | 保留 |  |

## L46-48 3:8fcf82803699

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| `field_survey.py` 只統計、不判定，讀兩邊留下的結果 | repo tools/wgd/field_survey.py；run 以 python 呼叫它的 `survey` 與 `write`（輸出改寫到暫存處），143 個案例、判定 3530 個檢查點，沒有未涵蓋的差異 | 保留 |  |
| `settle_check.py` 的四個子指令 | repo tools/wgd/settle_check.py；run 以 python 呼叫 `report`、`same-state`、`extract`（輸出改寫到暫存處），`report` 與 `extract` 結束碼 0；run `python tools/wgd/settle_check.py run-original ch01_new_game --tag t47`，exit 0，3 個檢查點都是 settled | 保留 |  |
| `same-state` 不套用例外紀錄 | repo tools/wgd/settle_check.py；run `same-state --a orig --b rebuild`，結束碼 1，列出 `CONSUMED` 等已有例外紀錄的差異 | 修改 | 新增；拿它比較原版與重建版會列出不算不一致的差異 |
| 測試資料由 `test_wgd.py` 使用，出處在 `note` | repo tools/wgd/test_wgd.py；repo tools/wgd/testdata/settle/changing.json；repo tools/wgd/testdata/settle/close.json；repo tools/wgd/testdata/settle/late.json；repo tools/wgd/testdata/settle/sparse.json | 修改 | 補上哪支測試使用 |

## L52-56 4:deb263894dcf

commit：71547ccc1

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 測試的跑法與 `-k` | repo tools/wgd/test_wgd.py；repo tools/wgd/test_cases.py；repo tools/wgd/test_town.py；repo tools/wgd/test_newgame.py；repo tools/wgd/test_townmenu.py；repo tools/wgd/test_origcache.py；repo tools/wgd/test_blockcov.py；repo tools/wgd/test_srcsize.py；repo tools/wgd/test_field_survey.py | 保留 |  |
| 共同的需要 | repo tools/wgd/test_wgd.py；repo tools/wgd/test_cases.py；repo tools/wgd/test_town.py；repo tools/wgd/test_newgame.py；repo tools/wgd/test_townmenu.py；repo tools/wgd/test_origcache.py；repo tools/wgd/test_blockcov.py；repo tools/wgd/test_srcsize.py；repo tools/wgd/test_field_survey.py；run 逐一 import 九支測試並列出載入的外部套件，只有 `test_wgd.py` 與 `test_srcsize.py` 不載入 `capstone` 與 `keystone` | 修改 | 補上 Python 套件 |
| 輸出與建置的位置、不要同時跑 | repo tools/wgd/test_wgd.py；repo tools/wgd/test_cases.py；repo tools/wgd/test_town.py；repo tools/wgd/test_newgame.py；repo tools/wgd/test_townmenu.py；repo tools/wgd/test_origcache.py；repo tools/wgd/test_blockcov.py；repo tools/wgd/test_srcsize.py；repo tools/wgd/test_field_survey.py；repo tools/wgd/blockcov.py；repo tools/fd2_build/build_fd2.py | 修改 | 原來只寫輸出在各測試自己的資料夾；建置其實寫到共用的目錄，會互相覆蓋 |

## L58-68 11:af5af8a85d2a

commit：71547ccc1

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 各測試涵蓋的工具 | repo tools/wgd/test_wgd.py；repo tools/wgd/test_cases.py；repo tools/wgd/test_town.py；repo tools/wgd/test_newgame.py；repo tools/wgd/test_townmenu.py；repo tools/wgd/test_origcache.py；repo tools/wgd/test_blockcov.py；repo tools/wgd/test_srcsize.py；repo tools/wgd/test_field_survey.py | 保留 |  |
| `test_cases.py` 五個類別不跑 DOSBox-X；另需 `scipy` | repo tools/wgd/test_cases.py；repo tools/wgd/cases.py；run `python tools/wgd/test_cases.py -k Macro -k EndTurn -k Selection -k BlockLists -k CaseTable`，exit 0，19 項通過，9 秒 | 保留 |  |
| `test_origcache.py` 名額上限大於 4 時失敗；`-k Unit` 仍需要 LLVM | repo tools/wgd/test_origcache.py；repo tools/wgd/keyinj.py；repo tools/wgd/origcache.py；run `python tools/wgd/test_origcache.py -k Unit`，exit 0，20 項通過，44 秒 | 修改 | 補上 LLVM：指紋要取 `clang` 與 `ld.lld` 的版本 |
| `test_blockcov.py` 每次建置兩支 EXE，另需 `unicorn` | repo tools/wgd/test_blockcov.py；repo tools/wgd/blockcov.py；run `python tools/wgd/test_blockcov.py`，exit 0，33 項通過，1040 秒 | 修改 | 補上時間；建置在 `setUpModule`，加 `-k` 也會做；`keystone-engine` 移到共同的需要 |
| 兩支測試不需要外部工具 | repo tools/wgd/test_srcsize.py；repo tools/wgd/test_field_survey.py | 修改 | 原來只寫不需要 DOSBox-X；它們也不建置、不組譯 |
| 各測試的時間 | run `python tools/wgd/test_wgd.py`，exit 0，35 項通過，126 秒；run `python tools/wgd/test_cases.py`，exit 0，25 項通過，119 秒；run `python tools/wgd/test_town.py`，exit 0，13 項通過，304 秒；run `python tools/wgd/test_newgame.py`，exit 0，14 項通過，417 秒；run `python tools/wgd/test_townmenu.py`，exit 0，13 項通過，541 秒；run `python tools/wgd/test_origcache.py`，exit 0，24 項通過，391 秒；run `python tools/wgd/test_srcsize.py`，exit 0，3 項通過，0.2 秒；run `python tools/wgd/test_field_survey.py`，exit 0，3 項通過，0.1 秒 | 修改 | 依實測更正：`test_wgd.py` 原寫 1 分鐘、`test_town.py` 與 `test_townmenu.py` 3 分鐘、`test_newgame.py` 4 分鐘、`test_origcache.py` 6 分鐘（`-k Unit` 半分鐘）；補上機器忙時更久 |
