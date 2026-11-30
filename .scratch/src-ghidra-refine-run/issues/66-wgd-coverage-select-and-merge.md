# 66: 涵蓋名單的挑案例、合併寫入與舊名單轉換

Status: ready-for-agent
Blocked by: 54

## What to build

[第 54 張](54-wgd-block-coverage-lists.md)做出新格式的涵蓋名單之後，這張票把它接進每個函式的日常流程。依據 [測試策略票 03](../../phase3-test-efficiency/issues/03-block-level-coverage.md) 與 [測試策略票 10](../../phase3-test-efficiency/issues/10-storage-and-pre-rewrite-build.md)「涵蓋名單」「過期記錄」。

- **挑案例**（`cases.py select`）只看「案例有沒有進入這個函式」，不受指紋影響：第 3 階段每次改寫都要求與原版行為一致，哪些案例進入哪些函式不會因改寫而變。
- **只由合併佇列寫入名單**：worktree 不 commit 名單，只把這次跑出的涵蓋結果交出；提供一個指令讓合併佇列（[第 61 張](61-phase3-dispatch-and-queues.md)）把一個 worktree 的結果寫進主線的名單。
- 完整案例集照樣可以用正式建置（不是涵蓋率版）只跑重建版那一邊，作為里程碑的最後判定。
- `-ep` 的涵蓋率版（`covbuild.py`、`covread.py`）在整局差分中不再使用；golden 的函式名單仍用 `build_replay.py --cov`（實作票 56）。整局差分這邊的 `-ep` 程式碼由實作者確認沒有其他使用者後刪除。

## Acceptance criteria

- [ ] `cases.py select <函式> ... --run` 依新名單挑出最短的案例集合，重建版跑區塊涵蓋率版、原版取快取，並回報每個受影響函式的改變區塊執行情況；沒有任何案例進入的函式照樣列出
- [ ] 指紋過期的函式仍依「有沒有進入」參與挑案例；有測試
- [ ] 在一個暫存 worktree 實際改寫一個函式（不進主線），讓它有一部分改變區塊被選中的案例執行、一部分沒有，回報與手動對照位元圖的結果相同
- [ ] 合併佇列寫入名單的指令：只寫該 worktree 跑過的案例，兩個 worktree 先後寫入不會互相蓋掉對方的案例
- [ ] 第 54 張寫出新格式名單後，`tests/wgd/coverage/` 的舊格式檔案與讀它的程式碼刪除；整局差分的 `-ep` 程式碼沒有其他使用者時刪除
- [ ] `tools/wgd/_index.md`、`tests/wgd/_index.md` 寫明挑案例規則與寫入流程

依據：[spec](../spec.md)。

## Comments

- 來自第 54 張：`select` 已改讀 `tests/wgd/blocks/` 的「進入的函式」（不看指紋），`cases.py run --cov --changes compare.json` 已能跑區塊涵蓋率版並回報改變區塊；本票的 `select --run` 只要改成以 `--cov` 跑、並把挑出的案例與受影響函式接到這個回報。`block_details` 是過期判斷的現成函式。`tests/wgd/coverage/` 只剩 `blockcov.py verify` 與 `test_cases.py`（`Selection.test_coverage_file_round_trip`、`CaseTable` 的兩個 `-ep` 名單測試）在讀，`cases.py` 的 `write_coverage`／`read_coverage` 與 `COVERAGE` 隨之刪除。
