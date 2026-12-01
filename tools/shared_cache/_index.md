# tools/shared_cache/ -- repo 外的共用快取與遊戲檔位置

所有 git worktree 共用、放在 repo 外的快取，以及「真實遊戲檔在哪裡」的唯一出處。其他工具以
`sys.path.insert(0, <tools>/shared_cache)`、`import shared_cache` 使用，不自己組路徑。

## 元件

| 檔案 | 用途 |
|---|---|
| `shared_cache.py` | 快取位置（`cache_root`）、遊戲檔位置（`game_dir`；測試規格中相對 repo 根目錄的檔案以 `repo_file` 解析：第一層是遊戲檔資料夾的取 `game_dir()` 中的檔，其餘取這個 checkout 的）、指紋與結果的存取（`fingerprint`、`lookup`、`store`、`discard`）、主線建置的取用與清理（`mainline_build`、`prune_mainline`）、其他結果的清理（`prune_unused`）。CLI：`where`、`game-dir`、`mainline-build [COMMIT]`、`prune [--mainline main]`。 |
| `test_shared_cache.py` | 單元測試用暫存的快取目錄與暫存的 git repo（`-k Unit`，不需要 DOSBox-X）；整合測試（`Worktree`）在這個 repo 的暫存 worktree 中檢查已 commit 的 HEAD，`src/`、`libs/`、`tools/`、`tests/` 有未 commit 的改動時不執行。 |

## 位置規則

- **快取**：預設 `%USERPROFILE%\Documents\fd2-anatomy-cache\`；設了環境變數 `FD2_CACHE` 就用它的值。`cache_root()` 一律回傳絕對路徑，交給 DOSBox-X 的路徑要用它，因為 DOSBox-X 不展開 `%USERPROFILE%`。
- **遊戲檔**：`game_dir()` 是主工作目錄的 `fd2_game_files/`。這個資料夾不進版控，連結的 worktree 裡沒有它，所以由 `git worktree list` 的第一筆（主工作目錄）決定；設了環境變數 `FD2_GAME_DIR` 就用它的值。`tools/` 與 `tests/` 下的 `.py` 都不自己用這個資料夾名稱組路徑：測試解析每個檔，找出把以這個名稱開頭的字串拿去做 `/`、`+` 或當成呼叫引數的地方；批次檔、DOSBox-X 設定與 Ghidra script 則不得出現這個名稱。
- **結果**：`<快取>/<namespace>/<key>/<指紋編號>/`，內含呼叫者寫入的檔案與 `entry.json`。namespace 與 key 只能用英數字、`_`、`.`、`-`，且不以 `.` 或 `-` 開頭。

## 指紋規則

- 呼叫者把結果依賴的每一項輸入與工具版本列成 `{名稱: 值}`，值可以是 bytes、字串或檔案路徑（取檔案內容）。每一項各算 sha256，全部合起來的 sha256 是指紋編號。要列哪些輸入由使用快取的工具決定。
- `lookup(namespace, key, inputs)` 只在這組輸入的指紋編號底下找；任何一項輸入改變、增加或減少，指紋編號就不同，等於沒有，回傳 `None`，由呼叫的工具重新產生後 `store`。工具不能假設快取已經存在。
- `entry.json` 記下每項輸入的 sha256 與每個結果檔的 sha256。讀取時重新計算：輸入不符、`entry.json` 讀不出來、結果檔缺少、多出或內容不符，都當作沒有。
- `discard(namespace, key)` 刪除一個 key 底下所有指紋的結果（測試清空自己專用的 key）；有程序正開著其中的檔案時不刪、回傳 False。
- 同一個 key 在不同指紋下的結果並存，互不覆蓋：不同 worktree 的工具版本不同時，各用各的。輸入或工具版本改變後不再被取用的舊結果由清理刪除（見「清理規則」）。

## 寫入規則

- `store(namespace, key, inputs, fill)` 先在同一層建立 `.tmp-` 開頭的暫存資料夾，`fill(資料夾)` 寫完結果檔後才寫 `entry.json`，最後把整個資料夾改名成指紋編號。寫入中途失敗或程序被中止，只會留下暫存資料夾，它永遠不會被讀取。
- 結果改名就位後不再修改。多個 worktree 同時寫同一份結果時，先改名的那一份留下，其他的丟掉自己那一份改用留下的；同時讀取的程序看到的不是完整的結果就是沒有。
- 指紋相同但內容損毀的結果（就位後被改動）在下一次 `store` 時換掉。
- 主線建置時匯出的來源與編譯中間檔放在系統暫存資料夾，建置結束就刪除。

## 主線建置

- `mainline_build(commit)` 回傳放有該 commit 的 `FD2.EXE` 與 `fd2.map` 的資料夾，namespace 是 `mainline`、key 是完整的 commit 編號。快取有就直接用；沒有就以 `git archive` 匯出該 commit 的 `src/`、`libs/` 與 `tools/fd2_build/`，執行匯出的那一份 `build_fd2.py --src … --libs … --out … --no-gate` 建置後存入。建置時由這個程序持有一個 DOSBox-X 名額（`tools/dosbox_slots/`，工具名 `mainline_build`），匯出的 script 沿用它；匯出的樹沒有 `tools/dosbox_slots/`，所以這個 checkout 的那一份放進子程序的 `PYTHONPATH`。編譯旗標寫在 `build_fd2.py`，所以用的是該 commit 自己的那一份；這四個選項是跨 commit 的約定，沒有這些選項的舊 commit 不能為快取重建，會直接報錯。
- 不跑組語逐條比對關卡：主線的 commit 合併時已經通過。
- 同一個 commit 建置出的 `FD2.EXE` 逐 byte 相同；`fd2.map` 第 3 行是建立時間，不要求相同。

## 清理規則

- `prune_mainline()`（CLI：`prune`）只保留兩種主線建置：主線分支（預設 `main`）最新的 commit，以及每個工作目錄所接的主線 commit（`git worktree list` 列出的每個 HEAD 與主線的 merge-base）。其他全部刪除。
- 與主線沒有共同歷史的工作目錄沒有所接的主線 commit，不影響保留名單。
- 底下有不到一天的 `.tmp-` 暫存資料夾的 commit 正在被別的程序建置，這一份留到下次清理。
- 刪除前先把整個資料夾改名；有程序正開著其中的檔案時改名失敗，這一份也留到下次清理。
- 超過一天的 `.tmp-`、`.trash-` 殘留資料夾一併刪除。
- 其他 namespace 的結果由 `prune_unused()` 清理：`lookup` 每次成功就把該結果 `entry.json` 的修改時間更新成當下，超過 30 天沒有被取用（也不是這段時間內存入）的結果刪除，清空的 key 資料夾一併移除。輸入或工具版本改變後留在舊指紋底下的結果就是這樣消失的；還有 worktree 在用的舊版本結果因為持續被取用而留著。
- CLI 的 `prune` 兩種清理都做。

## 跑法

```bash
python tools/shared_cache/shared_cache.py where                 # 快取位置
python tools/shared_cache/shared_cache.py game-dir              # 遊戲檔位置
python tools/shared_cache/shared_cache.py mainline-build HEAD   # 取得（必要時建置）一個 commit 的建置
python tools/shared_cache/shared_cache.py prune                 # 清理主線建置與 30 天沒被取用的結果
python tools/shared_cache/test_shared_cache.py -k Unit          # 單元測試
python tools/shared_cache/test_shared_cache.py                  # 全部（整合測試要 DOSBox-X 與 Watcom）
```
