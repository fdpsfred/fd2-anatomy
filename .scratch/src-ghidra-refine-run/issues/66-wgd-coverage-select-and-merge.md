# 66: 涵蓋名單的挑案例、合併寫入與舊名單轉換

Status: resolved
Blocked by: 54

## What to build

[第 54 張](54-wgd-block-coverage-lists.md)做出新格式的涵蓋名單之後，這張票把它接進每個函式的日常流程。依據 [測試策略票 03](../../phase3-test-efficiency/issues/03-block-level-coverage.md) 與 [測試策略票 10](../../phase3-test-efficiency/issues/10-storage-and-pre-rewrite-build.md)「涵蓋名單」「過期記錄」。

- **挑案例**（`cases.py select`）只看「案例有沒有進入這個函式」，不受指紋影響：第 3 階段每次改寫都要求與原版行為一致，哪些案例進入哪些函式不會因改寫而變。
- **只由合併佇列寫入名單**：worktree 不 commit 名單，只把這次跑出的涵蓋結果交出；提供一個指令讓合併佇列（[第 61 張](61-phase3-dispatch-and-queues.md)）把一個 worktree 的結果寫進主線的名單。
- 完整案例集照樣可以用正式建置（不是涵蓋率版）只跑重建版那一邊，作為里程碑的最後判定。
- `-ep` 的涵蓋率版（`covbuild.py`、`covread.py`）在整局差分中不再使用；golden 的函式名單仍用 `build_replay.py --cov`（實作票 56）。整局差分這邊的 `-ep` 程式碼由實作者確認沒有其他使用者後刪除。

## Acceptance criteria

- [x] `cases.py select <函式> ... --run` 依新名單挑出最短的案例集合，重建版跑區塊涵蓋率版、原版取快取，並回報每個受影響函式的改變區塊執行情況；沒有任何案例進入的函式照樣列出
- [x] 指紋過期的函式仍依「有沒有進入」參與挑案例；有測試
- [x] 在一個暫存 worktree 實際改寫一個函式（不進主線），讓它有一部分改變區塊被選中的案例執行、一部分沒有，回報與手動對照位元圖的結果相同
- [x] 合併佇列寫入名單的指令：只寫該 worktree 跑過的案例，兩個 worktree 先後寫入不會互相蓋掉對方的案例
- [x] 第 54 張寫出新格式名單後，`tests/wgd/coverage/` 的舊格式檔案與讀它的程式碼刪除；整局差分的 `-ep` 程式碼沒有其他使用者時刪除
- [x] `tools/wgd/_index.md`、`tests/wgd/_index.md` 寫明挑案例規則與寫入流程

依據：[spec](../spec.md)。

## Comments

- 來自第 54 張：`select` 已改讀 `tests/wgd/blocks/` 的「進入的函式」（不看指紋），`cases.py run --cov --changes compare.json` 已能跑區塊涵蓋率版並回報改變區塊；本票的 `select --run` 只要改成以 `--cov` 跑、並把挑出的案例與受影響函式接到這個回報。`block_details` 是過期判斷的現成函式。`tests/wgd/coverage/` 只剩 `blockcov.py verify` 與 `test_cases.py`（`Selection.test_coverage_file_round_trip`、`CaseTable` 的兩個 `-ep` 名單測試）在讀，`cases.py` 的 `write_coverage`／`read_coverage` 與 `COVERAGE` 隨之刪除。

- 結案（2026-11-30）：
  - `cases.py run --cov` 不再寫 `tests/wgd/blocks/`，只把有資格的案例的名單寫到這個 checkout 的結果目錄 `workspace/wgd/block_results/<案例>.txt`；沒有資格的執行（含失敗）不留結果。第 54 張原本的「不符合條件就刪除原有名單」不再採用：案例進入哪些函式不因改寫而變，區塊細節有指紋判斷過期，刪除只會讓案例從挑選中消失。
  - `cases.py merge-lists [結果目錄]`（`merge_results`）由合併佇列在主線 checkout 執行：先檢查全部結果（案例在案例表中、名單讀得出、排程摘要與鍵數等於案例目前的排程、沒有其他檔案），任一不成立就整批拒絕；之後只寫結果目錄中的案例，寫完刪除已合併的結果。`BlockList` 多記排程摘要。
  - `cases.py select` 加 `--changes compare.json`：比對結果中的受影響遊戲函式加進挑選對象；`--run` 以區塊涵蓋率版跑挑出的案例，有 `--changes` 時回報改變的區塊，沒有案例被挑出時照樣回報（全部 `not entered`）。`select_from_lists` 只看進入的函式。
  - 刪除 `tests/wgd/coverage/`、`covbuild.py`、`covread.py`、`wgd.py` 的 `coverage.json` 寫出、`cases.py` 的 `write_coverage`／`read_coverage`／`COVERAGE`；`is_game_function` 移到 `blockcov.py`；`blockcov.py verify` 改與區塊涵蓋名單比對（進入的函式與案例長度）。`build_replay.py --cov` 的 `-ep` 與 `make_pro_obj.py` 是 golden 用的，保留。`decode.run` 的 `before_decode` 參數已沒有呼叫者，但 `decode.py` 的程式碼是原版結果快取的指紋輸入，拿掉會讓全部原版結果失效，所以保留並在 docstring 寫明。
  - 實測（暫存 worktree，不進主線）：把 `fd2_check_party_has_char_id` 的兩個 `return` 改成恆等的 `(uint32)(iter >= 0)`／`(uint32)(iter < 0)`（先試的自我指定與 `volatile` 自我指定都被 Watcom 9.5a 消掉，機器碼不變）。`code_compare.py compare base` 只列出這個函式；`select --changes … --run` 挑出 `ch15_town`（1446 tick），與原版 3／3 一致，回報 `partial`：改變的 4 個區塊中序號 1、4、5 執行過、序號 3（沒找到時的返回路徑）沒有，列進靜態 review。手動對照：改變的指令落在區塊 1、3、4、5，`blocks.json` 的命中有 1、4、5、沒有 3，與回報相同。`merge-lists` 在 worktree 中只改寫 `ch15_town.txt`，而且只有這個函式那一行的指紋不同。
  - 實測中發現並修正：原版結果快取的指紋直接取 `keyinj.S` 的 bytes，主線 checkout 是 LF、新 worktree 依 `core.autocrlf` 是 CRLF，所以 worktree 永遠查不到主線產生的原版結果（這次的 `ch15_town` 因此在 worktree 重跑了原版）。`origcache.source_text` 把 CRLF 視同 LF，原版結果快取與 `blockcov.py` 參考建置位址快取都用它；主線既有的指紋不變（三個案例確認仍命中），worktree 的指紋與主線相同。`test_origcache.py` 加了 CRLF／LF 兩種換行都不讓結果失效的測試。

