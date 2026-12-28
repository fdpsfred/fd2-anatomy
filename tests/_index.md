# tests — 測試的程式、規格與資料

各種測試的輸入、規格與凍結的結果，以及單元測試的程式。執行測試的工具在 `tools/`；什麼時候要跑哪一種、怎樣算通過、各能證明什麼，見 [`rebuild_info/verification.md`](../rebuild_info/verification.md)。

## 差分與回歸測試的資料

| 資料夾 | 內容 | 使用的工具 |
|---|---|---|
| [`wgd/`](wgd/_index.md) | 整局差分的案例表、按鍵排程與區塊涵蓋名單 | [`tools/wgd/`](../tools/wgd/_index.md) |
| [`saves/`](saves/_index.md) | 測試的起始存檔：第 2～30 章開打前的隊伍、30 章的戰場起點 | 整局差分、快照與 `tools/fd2_diff/` 等工具 |
| [`emu/`](emu/_index.md) | 函式級模擬差分工具的驗收規格。關卡用的規格在 `rebuild_info/records/emulation/` | [`tools/emu/`](../tools/emu/_index.md) |
| [`timing/`](timing/_index.md) | 逐次呼叫計數的規格與容許差別的紀錄 | [`tools/timing/`](../tools/timing/_index.md) |
| [`func_io/`](func_io/_index.md) | 手寫組語函式 C 版的輸入輸出差分規格 | [`tools/func_io/`](../tools/func_io/_index.md) |
| [`asm_align/`](asm_align/_index.md) | 組語逐條比對關卡的函式名單與例外紀錄 | [`tools/asm_align/`](../tools/asm_align/_index.md) |
| [`play/`](play/_index.md) | playthrough 測試：編進 `FD2RP.EXE` 的程式、場景與凍結的結果。和重建版自己先前的結果比對，`combat_attack` 場景另外核對傷害公式；不和原版比對 | [`tools/fd2_play/`](../tools/fd2_play/_index.md) |

## 單元測試

只測三類不依賴畫面、音效與檔案的基礎函式，不隨新函式擴充；其他函式由上面的測試負責。

| 測試檔 | 受測的 src | 受測函式 |
|---|---|---|
| `battle/btlrng.c` | `src/battle/battle.c` | 亂數遞推 `fd2_advance_rng_state` |
| `save/savecsum.c` | `src/save/save.c` | 存檔的檢查碼 `fd2_save_compute_checksum` 與加解密 `fd2_save_crypt_buffer` |
| `table/table.c` | `src/table/table.c` | 各張數值表的查詢函式 |

```
python tools/code_emit/build_test.py
```

這個指令編譯 `src/` 與測試並執行，結果以 JSON 印出。怎麼讀結果、其他旗標，以及一次改動要不要跑單元測試，見 [`tools/code_emit/build_test.md`](../tools/code_emit/build_test.md)。

### 修改測試

- 期望值依原版 asm 算出，在註解寫明依據的位址，不從 `src/` 的寫法推得；例如表的位移寫成原版的乘數，不寫成 `&table[i]`，否則 `src/` 的筆長改錯時測試會跟著錯。
- `python tests/where.py <子資料夾>/<檔名>.c` 印出測試某個 `src/` 檔的程式應該放在哪個檔、進入函式叫什麼名稱。檔名要符合 DOS 8.3；一個測試檔接近 1000 行時，分成檔名以 1、2 結尾的幾個檔。
- 新增或移除 `src/` 或測試的 `.c` 檔後，執行 `python tests/genbuild.py --apply` 更新建置檔；不加 `--apply` 只列出測試檔，不寫入。

### 檔案

| 檔案 | 用途 |
|---|---|
| `testmain.c` | 測試程式的 `main`：依序執行各測試檔並印出通過與失敗的數目 |
| `testglob.c` | 連結用的替身函式與共用的全域變數 |
| `include/testharn.h` | 測試用的巨集（`RUN_TEST`、`ASSERT_EQ` 等） |
| `include/blitprob.h` | `testglob.c` 使用的探測圖塊 |
| `genbuild.py` | 掃描 `src/` 與 `tests/`，產生 `build.bat`、`test.lnk`、`testmain.c` 中呼叫測試的兩段，以及 `dosbox.conf` 中設定編譯器的各行。這些內容不要手改 |
| `naming.py` | `genbuild.py` 與 `where.py` 共用的命名規則 |
| `where.py` | 查 `src/` 的檔對應哪個測試檔；`src/` 下沒有的檔會拒絕 |
| `build.bat`、`test.lnk` | 在 DOSBox-X 內編譯、連結與執行的批次檔與連結指示檔 |
| `dosbox.conf` | DOSBox-X 設定的模板，由 `build_test.py` 填入路徑與編譯旗標後使用，不能直接執行 |
| `dosbox_dbg.conf` | 手動用的設定：開啟視窗執行已經建好的 `TEST.EXE`。使用前把 `D:` 改成本機 Watcom 的路徑，並從 repo 根目錄啟動 DOSBox-X |
| `test_where.py` | `where.py` 的測試 |
| `test_workspace_out.py` | 測試 `tools/` 中會先清空輸出資料夾的工具，確認它們拒絕把 `workspace/` 本身當成輸出資料夾 |

建置與執行的輸出在 `tests/OUT/`，不進版控。
