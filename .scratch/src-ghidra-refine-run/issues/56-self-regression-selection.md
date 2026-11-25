# 56: 自我回歸測試依改動挑選

Status: ready-for-agent
Blocked by: 50, 57

## What to build

每改一個函式，golden 只跑進入受影響函式的場景，單元測試只在改動碰到受測函式或它們讀的表時才跑；整套只在里程碑跑。依據 [測試策略票 05](../../phase3-test-efficiency/issues/05-self-regression-coverage.md) 與 [測試策略票 07](../../phase3-test-efficiency/issues/07-self-regression-role.md)。

- **golden 的「場景 → 進入過的函式」名單**：用 `build_replay.py --cov`（`-ep` 涵蓋率版）逐一跑有 golden 的場景，記下每個場景進入過的遊戲函式。函式層級就夠，不做區塊涵蓋：golden 只用來挑場景，改變區塊有沒有被執行由整局差分回答，而 golden 進入的函式整局差分都有涵蓋。名單放在 `tests/` 底下、進 git，由合併佇列在跑過 golden 時寫入，每個里程碑整份重新產生一次（[測試策略票 10](../../phase3-test-efficiency/issues/10-storage-and-pre-rewrite-build.md)）。
- **`run_all.py` 接受場景清單**：現在的 `--only` 是子字串過濾、一次只能給一個。改成能給一串場景，並提供「受影響函式 → 要跑的場景」的挑選指令；一個場景都不必跑時，也不必做 replay 建置。
- **單元測試只在相關時跑**：`build_test.py --only` 仍要編譯整個 src/，子集省不到時間，所以做法是整個跑或整個不跑。受影響函式（實作票 50 的輸出：機器碼不同的函式，以及引用內容不同資料區段的函式）與「受測函式及它們讀的表」有交集才跑。受測函式與表的名單從測試原始碼與建置即時求出，不手寫在腳本裡。
- 期望值與原版 asm 衝突時，以原版為準修改測試，不改 src/ 去配合測試（測試本身的對齊由實作票 57 處理）。

## Acceptance criteria

- [ ] golden 函式名單的產生指令；用它產生的名單，每個場景與逐一跑 `-ep` 涵蓋率版並對回函式名稱的結果相同
- [ ] `run_all.py` 接受場景清單；挑選指令對「沒有場景進入的函式」回報不必跑，對有進入的函式列出全部進入它的場景
- [ ] 寫入 golden 名單的指令（由[第 61 張](61-phase3-dispatch-and-queues.md)的合併佇列呼叫）：只更新跑過的場景
- [ ] 單元測試的相關判斷：改到受測函式、改到它們讀的表、兩者都沒改到的三種情況都有測試，前兩種要跑、第三種不跑
- [ ] `tools/fd2_play/_index.md`、`tools/code_emit/_index.md` 與 `tests/` 相關 `_index.md` 寫明名單、挑選規則與寫入流程

依據：[spec](../spec.md)。

## Comments
