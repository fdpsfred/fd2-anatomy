# 單元測試的建置與要不要跑

`build_test.py` 建置並執行單元測試，`unit_scope.py` 判斷一次改動要不要跑。什麼時候要跑、怎樣算通過，以 [`verification.md`](../../rebuild_info/verification.md) 為準；有哪些測試、建置設定由哪支腳本產生，見 [`tests/_index.md`](../../tests/_index.md)。

## build_test.py

```
python tools/code_emit/build_test.py [--only SUBSTRING] [--timeout 300] [--poll 2] [--hang-stall 20] [--changed PATHS]
```

在 DOSBox-X 內編譯整個 `src/` 與全部測試檔，連結成 `TEST.EXE` 並執行，結果以 JSON 印出，同時寫到 `workspace/emit_drive/last_build.json`。每次都從頭編譯。需要 DOSBox-X 與 Watcom（位置可用環境變數 `WATCOM` 指定）。

所有執行共用 `tests/OUT/`，開始時會刪掉其中遊戲檔以外的檔案，所以同一個 checkout 不能同時跑兩份。

| 旗標 | 作用 |
|---|---|
| `--only SUBSTRING` | 只執行 runner 名稱或測試檔路徑含這個字串的套件，區分大小寫，例如 `--only table/table`。仍然編譯全部檔案，所以省不到編譯時間；用途是避開排在前面而卡住的套件。沒有符合的套件時不啟動 |
| `--timeout` | 最多等幾秒，預設 300。從取得 DOSBox-X 名額（[`tools/dosbox_slots/`](../dosbox_slots/_index.md)）之後起算，排隊的時間不算 |
| `--poll` | 每隔幾秒檢查一次是否結束，預設 2 |
| `--hang-stall` | 測試開始執行後，超過幾秒沒有進度就判定卡住，預設 20 |
| `--changed` | 只把內容抄進 JSON 的 `changed` 欄，不影響編譯 |

`--only` 會在執行期間暫時改寫 `tests/testmain.c`，結束時還原。程序被強制中止而來不及還原時，用 `python tests/genbuild.py --apply` 重新產生完整的清單。

### 編譯器與旗標

單元測試用正式建置的編譯器與編譯旗標，定義取自 `tools/fd2_build/build_fd2.py`。下列情形不啟動，並印出原因：

- `tests/build.bat` 編譯某個檔案的編譯器與正式建置不同（測試檔以正式建置的預設編譯器為準），或少了正式建置另外給那個檔案的旗標，或多了正式建置沒有的旗標（`src/life/main.c` 的 `-Dmain=fd2_main` 除外，它讓遊戲的 `main` 不與測試的 `main` 重名）。
- `tests/dosbox.conf` 沒有替每支編譯器各留一行帶 `@PRODUCTION_CF@` 的 `set <編譯器>=`。這個標記會換成該編譯器的正式旗標。

`tests/dosbox.conf` 只是模板。實際使用的設定檔是每次產生的 `workspace/emit_drive/run.conf`，其中的掛載路徑指向執行這支工具的 checkout，所以可以在 worktree 中執行。

### 遊戲檔

執行前把真實遊戲檔複製到 `TEST.EXE` 的工作目錄 `tests/OUT/`，清單是程式中的 `GAME_FILES`，來源由 `tools/shared_cache/` 的 `game_dir()` 決定。

- 只有檔案不存在或大小不同時才複製。測試如果改了內容而大小不變，下次不會換回來，所以測試不能改寫這些檔案。
- 來源缺檔時不會停下，只列在 JSON 的 `missing_game_files`。

讀檔的函式怎樣測試，見 [單元測試的執行與判讀](../../rebuild_info/build_test/workflow.md#單元測試的執行與判讀)。

### 怎樣判定結束

下列任何一項成立就結束，沒有固定的等待時間：

- `tests/OUT/DONE.TXT` 出現：批次檔跑完了。
- DOSBox-X 自己結束。
- `tests/OUT/HB.TXT` 的內容超過 `--hang-stall` 秒沒有改變：判定卡住。每個測試開始時都把自己的名稱寫進這個檔再關閉，所以卡住時檔中就是卡住的測試。編譯階段還沒有這個檔，那時卡住只能等到 `--timeout`。
- 到了 `--timeout`。

### 結果

通過的條件是 `gate_pass` 為 `true`。結束碼只表示有沒有跑完：0 是 `DONE.TXT` 出現過（測試失敗時也是 0），2 是沒有跑完，1 是不啟動。

| 欄位 | 內容 |
|---|---|
| `gate_pass` | `build_ok` 成立，而且沒有編譯警告 |
| `build_ok` | 跑完、沒有編譯與連結錯誤、有測試總結而且失敗數是 0 |
| `done` | `DONE.TXT` 是否出現 |
| `failure_mode` | `completed`：跑完，但仍可能有編譯、連結錯誤或測試失敗；`crash`：測試輸出中有 DOS/4GW 的當機訊息；`hang`：`HB.TXT` 停止更新；`aborted`：DOSBox-X 結束而沒有 `DONE.TXT`；`timeout`：到了 `--timeout` |
| `hung_test` | 卡住的測試，前面的數字是它在這次執行中的序號 |
| `errors`、`error_count`；`warnings`、`warning_count` | 編譯器的 `Error!`、`Warning!` 與連結器的 `Error(編號)`。連結器的 `Warning(1027)`（重複定義）不算，它是 `tests/testglob.c` 的替身造成的，見 [同一個符號定義兩次](../../rebuild_info/build_test/toolchain_quirks.md#同一個符號定義兩次) |
| `tests_passed`、`tests_failed` | 測試總結的數字；沒有總結時是 `null` |
| `crash_dump` | DOS/4GW 當機訊息的前幾行 |
| `dosbox_fault` | DOSBox-X 紀錄檔中的存取錯誤訊息。有內容時，`hang` 可能其實是存取錯誤 |
| `build_out_tail`、`test_out_tail` | 編譯連結輸出與測試輸出的最後幾行 |
| `staged_game_files`、`missing_game_files` | 這次複製的遊戲檔、來源缺少的遊戲檔 |
| `only_runners` | `--only` 選到的 runner |
| `elapsed_sec` | 執行秒數，不含排隊 |

完整的輸出在 `tests/OUT/`：`BUILD.OUT`（編譯與連結）、`TEST.OUT`（測試）、`dosbox.log` 與 `dosbox_stdio.log`（DOSBox-X）、`TEST.EXE`，目的檔在 `obj/`。

## unit_scope.py

`build_test.py` 每次都編譯全部檔案，只跑一部分省不到時間，所以單元測試整個跑或整個不跑。這支工具判斷要不要跑。

```
python tools/code_emit/unit_scope.py check COMPARE.json [--run] [--base COMMIT]
python tools/code_emit/unit_scope.py scope BUILD
```

- `check` 讀 `tools/code_compare/` 的 `compare.json` 與這個 checkout 的原始碼改動，印出 `RUN` 或 `SKIP` 與理由，並寫到 `workspace/emit_drive/unit_scope.json`。加 `--run` 時，結果是 `RUN` 就接著執行 `build_test.py`。
- `scope` 列出某個建置中的受測範圍。`BUILD` 的寫法與 [`code_compare`](../code_compare/_index.md) 相同：資料夾、git commit 或 `base`。

`check` 的結束碼：

| 結束碼 | 意義 |
|---|---|
| 0 | `SKIP`；或 `RUN` 而沒有加 `--run`；或加了 `--run` 而單元測試通過 |
| 1 | 加了 `--run`，單元測試沒有通過或沒有產生結果 |
| 2 | 無法判斷：輸入檔或 commit 不對，或 `compare.json` 的新建置在比對後被換掉（sha256 不同） |

### 受測範圍

受測範圍每次從測試原始碼與新建置求出，沒有手寫的清單。套件檔是 `tests/genbuild.py` 的 `suite_files()` 找到的測試檔；註解、字串與字元常數中的名稱不算。

- **受測函式**：套件檔提到的遊戲函式（`fd2_*` 與 `main`），以及它們直接或間接呼叫、取位址的遊戲函式。
- **表**：套件檔提到的資料符號，以及受測函式引用的位址的下方與上方最近的資料符號。兩個都算，所以會多列一些相鄰而沒有用到的資料。

### 判定為 RUN 的情形

下列任何一項成立就是 `RUN`，都不成立才是 `SKIP`：

- 受影響的函式中有受測函式。受影響的函式是機器碼不同、只有新建置才有，或引用到不同資料區段的函式。
- 內容不同或新增的資料區段中有表。
- 套件檔提到的 `fd2_`、`data_fd2_` 名稱在新建置中不存在，也就是被改名或刪除了。
- 這個 checkout 改了測試建置的輸入：`src/include/` 或 `tests/include/` 底下的任何檔案、套件檔，或 `tests/` 的 `testglob.c`、`testmain.c`、`build.bat`、`dosbox.conf`、`test.lnk`、`genbuild.py`。只改註解也算。

最後一項是因為機器碼看不出這些改動。例如只改一個原型的回傳型別，受測函式的機器碼不變，`tests/testglob.c` 中同名的替身卻會編譯不過。

這裡的改動是 checkout 與 base 的差異，包括 base 之後的 commit、還沒 commit 的改動，以及沒有追蹤而未被忽略的檔案。base 預設是 `HEAD` 與 `main` 的 merge-base，可用 `--base` 指定。
