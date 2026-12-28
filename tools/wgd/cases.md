# 案例集、區塊涵蓋名單與原版結果快取

## 案例集與挑選

```
python tools/wgd/cases.py list
python tools/wgd/cases.py run {案例 ... | --all} [--cov [--changes compare.json]] [--jobs 4] [--both] [--cycles "fixed 20000"]
python tools/wgd/cases.py select [函式 ...] [--file 名單.txt] [--changes compare.json] [--fixed 函式 ...] [--run] [--jobs 4] [--both]
python tools/wgd/cases.py merge-lists [結果目錄]
python tools/wgd/cases.py rename 舊名 新名
```

`list` 列出案例表的每個案例：存檔、排程，以及名單記錄的長度與進入的函式數。

### run

從目前的 src/ 建置重建版，每個案例跑一次並與原版比對。案例名稱與 `--all` 只能擇一。

- 不加 `--cov` 跑正式建置；`--cov` 改跑區塊涵蓋率版（`blockcov.md`），並留下涵蓋結果。
- `--changes compare.json`（`tools/code_compare/` 的比對結果，要與 `--cov` 一起用）回報改變的區塊有沒有被執行到。比對結果的新建置必須就是目前 src/ 的建置，否則開跑前就報錯。
- 原版那一邊預設取快取；`--both` 讓原版也重新跑，不讀也不寫快取，用在需要原版的快照或要驗證快取時。
- `--jobs` 是同時進行的執行數（原版與重建版各算一個，預設 4），實際上還受 `tools/dosbox_slots/` 的名額限制。`--cycles` 必須是 `fixed`。
- 有案例不一致或執行失敗時結束碼是 1；一個案例失敗不影響其他案例。不判定的檢查點不算不一致，所以也要看印出的判定數。
- 每次執行都有牆鐘時限，由排程的鍵數決定（算法見 [`output.md`](output.md)「執行」），`cases.py` 沒有選項可以改。執行得太慢（例如同時跑太多 DOSBox-X）會到時限而中止：該邊印出 `timeout`，沒走到的檢查點是 `missing`，案例因此判為不一致，也不留下涵蓋結果。這種不一致只表示沒有跑完，看不出行為是否不同；先在沒有其他負載時以 `--jobs 1` 單獨重跑，再判斷。
- 每個案例印一行：原版的來源（`cached` 取自快取、`produced` 這次產生並存入、`run` 以 `--both` 重跑）、長度（BIOS tick）、是否一致、判定的檢查點數與全部的檢查點數；加了 `--cov` 時另有執行過的區塊數、進入的函式數與有沒有留下涵蓋結果。摘要寫到 `workspace/wgd/cases_summary.json`，改變區塊的回報寫到 `workspace/wgd/changed_blocks.json`。

### select

從區塊涵蓋名單挑出能進入全部指定函式、長度總和最短的案例集合。

- 函式可以寫在命令列、`--file`（一行一個，`#` 開頭的行略過），或以 `--changes` 取比對結果中受影響的遊戲函式。`--changes` 取到的 CRT 與 vendor 函式沒有區塊涵蓋，不參與挑選。
- `--fixed 函式 ...` 用在行為修正：這些函式也算進指定函式；除了最短集合，另加進入每個被修正函式的最短 12 個案例（不到 12 個就全部）。
- `--run` 接著以 `run --cov` 的方式跑挑出的案例，結束碼的意思與 `run` 相同；沒有挑到案例但有 `--changes` 時，照樣建置並回報。
- 沒有任何案例進入的函式會另外列出，整局差分驗證不到它們。沒有名單的案例不參與挑選，會印出名稱。

### 區塊涵蓋名單

`tests/wgd/blocks/<案例>.txt` 開頭三行註解是說明、`# schedule 排程摘要 keys 鍵數`、`# ticks 案例長度`（原版的 `done_tick`）；之後每個進入過的遊戲函式一行 `函式名稱 指紋 序號`。指紋是寫名單時該函式的 `code_compare` 指紋；序號是執行過的區塊在函式走訪順序中的位置，例如 `0-3,5`。

- **涵蓋結果**：`--cov` 只寫這個 checkout 的 `workspace/wgd/block_results/`，不動 `tests/`。兩邊都讀完全部鍵而且比對一致的案例才留下結果；其餘不留，`tests/` 中原有的名單照樣有效，結果目錄中同一案例先前留下的結果也不會刪除。
- **寫入名單（`merge-lists`）**：執行的結果只由合併佇列與里程碑寫進名單，worktree 不 commit 這種改動。它以結果目錄中的案例取代同名的名單，其他案例不動，寫入後刪除結果；任何一份結果不合格（不在案例表、格式不符、排程已改變）就整批拒絕。不給目錄時用這個 checkout 自己的結果目錄。
- **改名（`rename`）**：只改名的改動不會跑案例，所以要用這個指令改寫名單中的函式名稱；`tools/rewrite_run/rename.py` 改名時會自動執行它。有名單已經含有新名稱時拒絕，什麼都不寫。
- **過期的記錄**：函式的指紋與目前建置不同時，不採用它的區塊序號，但「這個案例有沒有進入這個函式」照樣採用，因為改寫必須與原版行為一致。唯一的例外是 `fd2_portrait_blink_animation_step`：對話逐字輸出時，還沒看到鍵才呼叫它，所以同一個案例進不進入它會隨建置而變（推論：送鍵依 BIOS tick，而各建置執行到檢查按鍵處的時間略有不同）。它不寫任何比對的欄位。名單在這個函式上不準時不會漏驗，因為改變的區塊有沒有執行到，一律看這次執行的位元圖。

## 原版結果快取

原版的穩定狀態只由輸入決定，所以輸入不變時每個案例的原版只跑一次，`checkpoints.json` 與 `run.json` 存在 `tools/shared_cache/` 的共用快取（namespace `wgd_original`，key 是案例名稱），所有 worktree 共用。快照不保存；比對不一致而要看原版的快照時，用 `cases.py run 案例 --both`。

- **指紋**：原版 EXE 與遊戲檔、存檔內容、排程的鍵流與 `rest=`、`keyinj.S` 與 LLVM 版本、DOSBox-X 執行檔、cycles 與 turbo、`keyinj.py`／`dosrun.py`／`decode.py`／`snapshot.py` 中原版用得到的程式，以及解碼時從 src/ 取的符號位址、寬度、號性與兩個 `malloc` 長度。任何一項改變就自動重跑原版。
- **不影響快取的改動**：上述 Python 程式的註解、docstring 與排版，排程的註解、src/ 的註解（宣告後面的位址註解除外，符號位址取自它），`keyinj.S` 的換行格式（CRLF 或 LF；它的註解會影響快取）、`wgd.py`／`cases.py`／`blockcov.py`／`origcache.py`、例外紀錄（比對時才套用），以及沒有改變上述符號與長度的 src/ 改動。
- `origcache.py` 的 `NOT_RUN` 列出 `snapshot.py`、`keyinj.py` 中原版用不到的頂層定義。列出的定義改名或刪除時要同步，否則計算指紋時報錯；新增只有重建版用到的定義也列進去，才不會讓全部快取失效。
- `srcsize.py` 不在指紋的程式之列：它只算隊伍名單與章節事件狀態兩個堆積區塊的 `malloc` 長度，而算出的長度本身就是指紋的一項。它去掉註解後讀程式碼，以 `src/include/` 的 enum 常數計算引數；算不出來（`sizeof`、變數、不認得的名稱），或同一個指標在 src/ 中找不到長度、找到不只一種長度，就報錯。
- **產生的條件**：DOSBox-X 名額上限大於 4 時拒絕產生（`--both` 不存快取，不受此限），錯誤訊息附上改回 4 的指令。同時跑太多會讓快照變稀疏、檢查點判定不出來。執行時也不能有其他重負載，這一點工具查不出來，由執行的人負責。
- **不存入的結果**：沒有以 `done` 結束的執行（`timeout`、`exited`，意思見 [`output.md`](output.md)「輸出」），以及執行期間輸入被改動的執行。這次比對照用，下次會重跑。
- 舊指紋的結果不會立刻刪除；`shared_cache.py prune` 清理 30 天沒有被取用的結果（[`tools/shared_cache/usage.md`](../shared_cache/usage.md)「清理規則」）。
