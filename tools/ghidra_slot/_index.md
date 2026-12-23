# tools/ghidra_slot/ -- Ghidra 腳本的共用排隊

執行中的 Ghidra 一次只跑一支腳本：前一支還在跑時送出的 `run_ghidra_script`／`run_script_inline`，要等前一支結束才有回應（實測：`tools/asm_align/` 平常 2 秒的函式本體查詢，排在一支 150 秒的腳本後面花了 157 秒）。工具若直接送出請求，它的 HTTP 逾時會把排在別人後面的時間也算進去，一個 worktree 的長時間模擬就會讓另一個 worktree 的建置關卡逾時而回報失敗。所以排隊放在送出請求之前：每個送腳本的工具先取得這個名額，逾時只算自己的腳本，等待另外記錄。

| 檔案 | 用途 |
|---|---|
| `ghidra_slot.py` | 名額與 CLI。程式介面：`slot(工具名)` 回傳名額，`with` 進入時排隊取得、離開時釋放；`for_endpoint(端點, 工具名)` 給同時也呼叫其他端點的共用 `post`，只有端點是送腳本的兩個才取名額。另有 `held()`、`read_waits()`、`summarize()`。CLI：`status`、`waits [--by worktree\|tool] [--since 時間]`。 |
| `test_ghidra_slot.py` | 測試（見「測試」）。 |

## 規則

- **名額**：快取位置（`tools/shared_cache/` 的 `cache_root()`）底下 `ghidra_slot/slot.lock` 的檔案鎖，只有一個；先到先得：每個等待者在 `ghidra_slot/queue/` 有一個以到達時間命名、自己鎖住的檔案，每 0.25 秒檢查一次，前面沒有還活著的等待者時才去取名額。所有 worktree 用同一個快取位置，所以排同一個隊。
- **異常結束**：檔案鎖由作業系統在持有的程序結束時解除，被中止或當掉都一樣。等待者當掉時它的排隊檔也解鎖，由後面的等待者刪除。
- **同一個程序**：持有名額的執行緒可以再進入（持有期間再送一支腳本），不會卡住自己；同一個程序的其他執行緒照樣排隊。
- **逾時**：各工具的 HTTP 逾時在取得名額之後才起算。
- **範圍**：repo 中每個自己開 URL 送腳本的 Python 檔都要經過名額（測試掃描全部已追蹤與未追蹤的 `.py`，不含 `legacy/` 與被忽略的檔案：程式中的字串常數寫了這兩個端點、檔案又呼叫 `urlopen`，就必須有 `ghidra_slot.slot(` 或 `ghidra_slot.for_endpoint(`；docstring 不算）。新增送腳本的工具照做。agent 經 Ghidra MCP 執行的腳本不經這裡：它們很短，排在它後面的工具腳本只在 Ghidra 內多等這一小段。

## 等待紀錄

每次離開名額時在 `<快取>/ghidra_slot/waits.tsv` 加一列（Tab 分隔，第一列是欄名）：`acquired`（取得的本地時間）、`worktree`（checkout 的路徑）、`tool`、`wait_s`（排隊秒數）、`held_s`（持有秒數）、`slot`（固定 `ghidra`）、`pid`。被中止的持有者不留列。第 3 階段一次執行的等待由 `tools/rewrite_run/run_report.py` 從這份紀錄算進每個 agent 與單位。

## 測試

`python tools/ghidra_slot/test_ghidra_slot.py [-k Unit|Scan|Live]`，輸出寫到 `workspace/ghidra_slot/test/`。`Unit`、`Scan` 不需要 Ghidra，各用自己的暫存快取目錄；`Live` 需要開著 FD2.LE 的 Ghidra，以 WMI 開獨立的 process 執行。

- `Unit`：三個程序先後持有，後一個在前一個離開之後才進入、等待約等於前面的持有時間，三列紀錄的排隊與持有秒數相符；被結束的持有者不占著名額也不留紀錄；六個等待者依到達的先後取得，剛放開的持有者再來要排在後面；被結束的等待者不擋住後面的；同一執行緒再進入不卡住、只記一列，另一個執行緒等到外層離開；例外離開時釋放；`for_endpoint` 只對送腳本的端點取名額；不合法的工具名被拒。
- `Scan`：上述「範圍」的掃描零違規，而且掃描確實認得 `asm_align`、`emu`、`rollcall`、`ghidra_sync`、`code_compare` 的送出點；docstring 中的端點名稱不算。
- `Live`：一支只等待、不改任何東西的腳本經名額占住 Ghidra 40 秒，另一個程序同時執行 `asm_align` 的函式本體查詢：查詢的結果與單獨執行時相同，等待記在名額（不少於占用剩下的時間），查詢本身的持有時間與單獨執行時相當。
