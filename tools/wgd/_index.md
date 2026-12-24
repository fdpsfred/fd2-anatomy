# wgd — 整局差分

原版 `FD2.EXE` 與重建版吃同一個存檔與同一份按鍵排程，在排程的靜置檢查點比對遊戲狀態，是第 3 層驗證。兩邊都跑未修改的執行檔，固定 cycles、DOSBox-X silent；按鍵由客體內的送鍵 TSR 送進 BIOS 鍵盤緩衝區。原理見 `rebuild_info/verification.md`「原版 runtime 差分」，何時要跑哪個指令見同文件「改動 src/ 後的驗證關卡」。

## 要做某件事時讀哪一份

| 要做的事 | 讀 |
| --- | --- |
| 寫或看懂按鍵排程；產生或修改戰場、城鎮、新遊戲案例 | `schedules.md` |
| 跑案例、挑案例；區塊涵蓋名單的格式、寫入與過期；原版結果快取 | `cases.md` |
| 單獨跑一邊或比對兩次執行；解讀輸出、檢查點為何不判定、比對了哪些欄位、快照留下哪些 | `output.md` |
| 區塊涵蓋率版怎麼做、建置或讀取為何被拒、改變的區塊怎麼回報 | `blockcov.md` |
| 各案例的值與驗收結果 | `tests/wgd/_index.md` |

## 常用指令

```
python tools/wgd/cases.py select --changes compare.json --run     # 改動後：挑案例、跑、回報改變的區塊
python tools/wgd/cases.py run 案例 ... --both                     # 要看原版的快照時：原版也重跑
python tools/wgd/cases.py run --all [--cov]                       # 完整案例集
python tools/wgd/cases.py list
```

需要 DOSBox-X、Watcom 與 LLVM（`clang`、`ld.lld`）；挑案例另需 `scipy`，區塊涵蓋率版另需 `keystone-engine`。同時執行數受 `tools/dosbox_slots/` 的名額限制。輸出在 `workspace/wgd/`。

## 檔案

| 檔案 | 內容 | 說明在 |
| --- | --- | --- |
| `cases.py` | 案例集：`list`、`run`、`select`、`merge-lists`、`rename` | `cases.md` |
| `origcache.py` | 原版結果快取 | `cases.md` |
| `wgd.py` | 單一案例的 `run`、`compare`、`diff`；套用例外紀錄 | `output.md` |
| `decode.py` | 跑一邊、解碼快照、判定檢查點 | `output.md` |
| `snapshot.py` | 讀 DOSBox-X 快照：定位 LE 物件與符號，讀出比對用的狀態 | `output.md` |
| `srcsize.py` | 從 src/ 的程式碼讀出堆積區塊的 `malloc` 長度 | `cases.md` |
| `dosrun.py` | 準備遊戲目錄、執行 DOSBox-X、逐張複製快照；`tools/fd2_diff/run_original.py` 也用它 | |
| `keyinj.S`、`keyinj.py` | 送鍵 TSR；排程的解析與 `KEYINJ.COM` 的產生 | `schedules.md` |
| `macro.py` | 戰場隨機選單巨集 | `schedules.md` |
| `endturn.py` | 「只按結束回合」排程：`write`、`probe` | `schedules.md` |
| `town.py` | 城鎮到戰場排程：`info`、`probe`、`write` | `schedules.md` |
| `newgame.py` | CH01 新遊戲排程：`probe`、`write` | `schedules.md` |
| `townmenu.py` | 城鎮選單巨集：`list`、`write` | `schedules.md` |
| `deadsave.py` | 執行時衍生指定隊員陣亡的存檔 | `schedules.md` |
| `blockcov.py` | 區塊涵蓋率版：`build`、`read`、`verify`、`timing` | `blockcov.md` |
| `field_survey.py` | 統計指定欄位在完整案例集上兩邊不同的情形，供判斷者決定例外；只統計、不判定。先以 `cases.py run` 留下兩邊的結果，選項見 `--help` | |
| `settle_check.py` | 改動穩定判定規則時的檢查：另跑原版（`run-original`）、比較新舊規則（`report`）、比較兩個 tag 的穩定狀態（`same-state`）、存成測試資料（`extract`） | |
| `testdata/settle/` | 穩定判定的真實快照序列，出處寫在各檔的 `note` | |

## 測試

```
python tools/wgd/test_<名稱>.py [-k 類別]
```

改了哪支工具就跑對應的測試。除了標明不需要的，都需要 DOSBox-X、Watcom 與 LLVM，並先從目前的 src/ 建置；輸出寫到 `workspace/wgd/` 底下各測試自己的資料夾，每次先清空。

| 測試 | 涵蓋 | 需要與時間 |
| --- | --- | --- |
| `test_wgd.py` | 排程、送鍵、快照解碼、穩定判定、比對；也測 `run_original.py` | 約 1 分鐘 |
| `test_cases.py` | 戰場排程、例外紀錄、挑選、名單、案例表 | 另需 `scipy`，約 2 分鐘；`-k Macro`、`EndTurn`、`Selection`、`BlockLists`、`CaseTable` 不跑 DOSBox-X，幾秒 |
| `test_town.py` | 城鎮到戰場 | 約 3 分鐘 |
| `test_newgame.py` | CH01 新遊戲、例外紀錄的格式 | 約 4 分鐘 |
| `test_townmenu.py` | 城鎮選單巨集、陣亡衍生存檔 | 約 3 分鐘 |
| `test_origcache.py` | 原版結果快取 | 約 6 分鐘，名額上限大於 4 時直接失敗；`-k Unit` 不需要 DOSBox-X，約半分鐘 |
| `test_blockcov.py` | 區塊涵蓋率版 | 每次都建置兩支 EXE；另需 `keystone-engine`、`unicorn` |
| `test_srcsize.py` | `srcsize.py` | 不需要 DOSBox-X |
| `test_field_survey.py` | `field_survey.py` | 不需要 DOSBox-X |
