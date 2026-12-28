# shared_cache 的用法與規則

指令見 [`_index.md`](_index.md)。

## 程式介面

其他工具把 `tools/shared_cache/` 加進 `sys.path` 後 `import shared_cache`，不自己組快取與遊戲檔的路徑。

| 函式 | 用途 |
|---|---|
| `cache_root()` | 快取位置 |
| `game_dir()` | 真實遊戲檔的資料夾 |
| `repo_file(路徑)` | 測試規格中相對 repo 根目錄的檔案：第一層是 `fd2_game_files` 時取 `game_dir()` 中的檔，其餘取這個 checkout 的檔 |
| `lookup(namespace, key, inputs)` | 找出保存的結果，回傳它的資料夾；沒有就回傳 `None` |
| `store(namespace, key, inputs, fill)` | 保存結果：`fill(資料夾)` 寫入結果檔，回傳結果的資料夾 |
| `discard(namespace, key)` | 刪除一個 key 底下所有指紋的結果，例如測試清空自己專用的 key。有程序開著其中的檔案時不刪，回傳 `False` |
| `fingerprint(inputs)` | 每項輸入的 sha256，`lookup` 與 `store` 會自己呼叫 |
| `mainline_build(commit)` | 一個 commit 的建置，見「主線建置」 |
| `prune_mainline()`、`prune_unused()` | 清理，見「清理規則」 |

## 位置規則

- **快取**：預設 `%USERPROFILE%\Documents\fd2-anatomy-cache\`；設了環境變數 `FD2_CACHE` 就用它的值。`cache_root()` 一律回傳絕對路徑。
- **遊戲檔**：`game_dir()` 是主工作目錄的 `fd2_game_files/`；設了環境變數 `FD2_GAME_DIR` 就用它的值。這個資料夾不進版控，連結的 worktree 裡沒有它，所以主工作目錄由 `git worktree list` 的第一筆決定；沒有設 `FD2_GAME_DIR`，而 `shared_cache.py` 所在的資料夾不屬於 git 工作目錄（例如 `git archive` 匯出的複本）時會報錯。
- **不自己組遊戲檔路徑**：`tools/` 與 `tests/` 下的 `.py` 不把以 `fd2_game_files` 開頭的字串拿去做 `/`、`+` 或當成呼叫引數；批次檔、shell 與 PowerShell 腳本、DOSBox-X 設定、Ghidra script（`.java`）完全不出現這個名稱。單元測試會掃描檢查。
- **結果**：放在 `<快取>/<namespace>/<key>/<指紋編號>/`，內含呼叫者寫入的檔案與 `entry.json`。namespace 與 key 只能用英數字、`_`、`.`、`-`，且不以 `.` 或 `-` 開頭。
- **其他共用檔案**：`dosbox_slots/`、`ghidra_slot/`、`rewrite_run/` 也在快取位置底下，放的是名額的鎖與各種紀錄，由 `tools/` 中同名的工具自己管理，不是這裡說的結果。

## 指紋規則

- 呼叫者把結果依賴的每一項輸入與工具版本列成 `{名稱: 值}`，至少一項；值可以是 bytes、字串或 `Path`（取檔案內容），其他型別會報錯。每一項各算 sha256，全部合起來的 sha256 是指紋編號。要列哪些輸入由使用快取的工具決定。
- `lookup` 只在這組輸入的指紋編號底下找。任何一項輸入改變、增加或減少，指紋編號就不同，等於沒有結果，由呼叫的工具重新產生後 `store`。工具不能假設快取已經存在。
- `entry.json` 記下每項輸入的 sha256 與每個結果檔的 sha256。`lookup` 重新計算並比對：輸入不符、`entry.json` 讀不出來、結果檔缺少、多出或內容不符，都當作沒有。
- 同一個 key 在不同指紋下的結果並存，互不覆蓋，所以不同 worktree 的工具版本不同時，各用各的。

## 寫入規則

- `store` 先在同一層建立 `.tmp-` 開頭的暫存資料夾，`fill` 寫完後才寫 `entry.json`，最後把整個資料夾改名成指紋編號。`fill` 丟出例外時暫存資料夾會刪掉；程序被中止時會留下暫存資料夾，但它永遠不會被讀取。
- 結果改名就位後不再修改。多個 worktree 同時寫同一份結果時，先改名的那一份留下，其他的丟掉自己那一份、改用留下的。同時在讀的程序只會看到完整的結果，或是沒有結果。
- 就位後內容損毀的結果，在下一次以相同輸入 `store` 時換掉。

## 主線建置

- `mainline_build(commit)` 回傳放有該 commit 的 `FD2.EXE` 與 `fd2.map` 的資料夾，namespace 是 `mainline`，key 是完整的 commit 編號。快取有就直接用，沒有就建置後存入。
- 建置時以 `git archive` 匯出該 commit 的 `src/`、`libs/` 與 `tools/fd2_build/`，再執行匯出的那一份 `build_fd2.py`，因為編譯旗標寫在裡面。匯出的來源與編譯中間檔放在系統的暫存資料夾，建置結束就刪除。
- `build_fd2.py` 的 `--src`、`--libs`、`--out`、`--no-gate` 是跨 commit 的約定。沒有這些選項的舊 commit 不能重建，會直接報錯。
- 建置時由呼叫的程序持有一個 DOSBox-X 名額（工具名 `mainline_build`），匯出的 `build_fd2.py` 沿用它，做法見 [`tools/dosbox_slots/usage.md`](../dosbox_slots/usage.md)。
- 不跑手寫組語函式的指令比對關卡，因為主線的 commit 進主線時已經通過。對不在主線上的 commit 使用時，關卡要另外跑。
- 同一份原始碼建置出的 `FD2.EXE` 逐 byte 相同；`fd2.map` 第 3 行是建立時間，會不同。

## 清理規則

命令列的 `prune` 依序做下列兩種清理；合併佇列每次合併後也會執行它。

- **主線建置**（`prune_mainline`）：只保留主線分支（預設 `main`）最新的 commit，以及每個工作目錄所接的主線 commit（`git worktree list` 列出的每個 HEAD 與主線的 merge-base；與主線沒有共同歷史的工作目錄沒有這樣的 commit）。其他全部刪除。
- **其他 namespace 的結果**（`prune_unused`）：刪除超過 30 天沒有被取用、也不是這段時間內存入的結果，因此變空的 key 資料夾一併移除（原本就空的資料夾不動）。`lookup` 成功時會把該結果 `entry.json` 的修改時間更新成當下，清理時就看這個時間。因此舊指紋的結果只要還有 worktree 在用就會留著。
- **殘留的暫存資料夾**：key 資料夾底下超過一天的 `.tmp-`、`.trash-` 資料夾兩種清理都會刪除。主線建置的 commit 底下有不到一天的這種資料夾時，視為別的程序正在建置，這一份留到下次清理。
- **使用中的檔案**：刪除前先把整個資料夾改名；有程序開著其中的檔案時改名失敗，這一份留到下次清理。
