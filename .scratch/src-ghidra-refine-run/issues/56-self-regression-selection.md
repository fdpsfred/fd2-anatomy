# 56: 自我回歸測試依改動挑選

Status: resolved
Blocked by: 50, 57

## What to build

每改一個函式，golden 只跑進入受影響函式的場景，單元測試只在改動碰到受測函式或它們讀的表時才跑；整套只在里程碑跑。依據 [測試策略票 05](../../phase3-test-efficiency/issues/05-self-regression-coverage.md) 與 [測試策略票 07](../../phase3-test-efficiency/issues/07-self-regression-role.md)。

- **golden 的「場景 → 進入過的函式」名單**：用 `build_replay.py --cov`（`-ep` 涵蓋率版）逐一跑有 golden 的場景，記下每個場景進入過的遊戲函式。函式層級就夠，不做區塊涵蓋：golden 只用來挑場景，改變區塊有沒有被執行由整局差分回答，而 golden 進入的函式整局差分都有涵蓋。名單放在 `tests/` 底下、進 git，由合併佇列在跑過 golden 時寫入，每個里程碑整份重新產生一次（[測試策略票 10](../../phase3-test-efficiency/issues/10-storage-and-pre-rewrite-build.md)）。
- **`run_all.py` 接受場景清單**：現在的 `--only` 是子字串過濾、一次只能給一個。改成能給一串場景，並提供「受影響函式 → 要跑的場景」的挑選指令；一個場景都不必跑時，也不必做 replay 建置。
- **單元測試只在相關時跑**：`build_test.py --only` 仍要編譯整個 src/，子集省不到時間，所以做法是整個跑或整個不跑。受影響函式（實作票 50 的輸出：機器碼不同的函式，以及引用內容不同資料區段的函式）與「受測函式及它們讀的表」有交集才跑。受測函式與表的名單從測試原始碼與建置即時求出，不手寫在腳本裡。
- 期望值與原版 asm 衝突時，以原版為準修改測試，不改 src/ 去配合測試（測試本身的對齊由實作票 57 處理）。

## Acceptance criteria

- [x] golden 函式名單的產生指令；用它產生的名單，每個場景與逐一跑 `-ep` 涵蓋率版並對回函式名稱的結果相同
- [x] `run_all.py` 接受場景清單；挑選指令對「沒有場景進入的函式」回報不必跑，對有進入的函式列出全部進入它的場景
- [x] 寫入 golden 名單的指令（由[第 61 張](61-phase3-dispatch-and-queues.md)的合併佇列呼叫）：只更新跑過的場景
- [x] 單元測試的相關判斷：改到受測函式、改到它們讀的表、兩者都沒改到的三種情況都有測試，前兩種要跑、第三種不跑
- [x] `tools/fd2_play/_index.md`、`tools/code_emit/_index.md` 與 `tests/` 相關 `_index.md` 寫明名單、挑選規則與寫入流程

依據：[spec](../spec.md)。

## Comments

- 結案（2026-11-30）：
  - **golden 名單**：`tools/fd2_play/golden_cov.py`（`map`、`select`、`merge`、`rename`），名單在 `tests/play/functions/<場景>.txt`。`run_all.py --cov` 一律先建目前 src/ 的涵蓋率版，通過的場景把進入的遊戲函式寫到結果目錄，沒通過的場景刪除先前的結果；`merge` 的檢查與只寫自己場景的做法比照 `tools/wgd/cases.py merge-lists`。名單記場景的 sha256（script、jump_chapter、起始存檔內容），不符或缺名單的場景視為不明，有要查的函式時一律跑。
  - `COV.BIN` 的每個位元都必須恰好對到一個函式入口，否則判定失敗；遊戲函式是 `fd2_*`／`main` 且模組在 `src/` 中（`tests/play/` 的 harness 不算）。主線名單 5 份：`boot` 24、`ch01_intro` 99、`combat_attack` 148、`combat_move` 78、`continue_load` 75，聯集 166，與測試策略票 05 的量測相同。`Lists` 測試逐一單獨跑每個場景、以原型 `proto_cov_map.py` 對回，結果與名單相同；原型不讀 static 符號，它的「unmapped bits」恰好是進入過的 harness static 函式數。
  - **`run_all.py`**：場景改成位置參數（取代子字串的 `--only`，`tools/shared_cache/test_shared_cache.py` 的呼叫跟著改），`--for 函式...`／`--changes compare.json` 依名單挑選，挑不到就不建置也不執行（結束碼 0）。
  - **單元測試**：`tools/code_emit/unit_scope.py`（`check`、`scope`）。受測範圍每次從套件檔與比對結果的新建置求出：套件點名的遊戲函式加上它們呼叫的遊戲函式（遞移），表是套件點名的資料符號加上受測函式以兩種寫法引用的資料區段。HEAD 上受測函式 16 個，與測試策略票 05 相同。另外：套件點名的名稱在新建置中不存在時也判定要跑。
  - `code_compare.affected_functions` 抽成共用（`tools/wgd/cases.py`、`golden_cov.py`、`unit_scope.py` 都用），`Build.file_offset` 從 `test_code_compare.py` 移進 `code_compare.py`。`run_play.py` 的清理加上 `COV.BIN`，避免讀到上一次執行留下的涵蓋結果。
  - 審查（Standards、Spec 兩軸）後的修正：`select` 以函式名稱查名單，只改名的改動（機器碼相同）不會跑 golden 去改寫名單，所以加了 `golden_cov.py rename` 與同樣問題的 `tools/wgd/cases.py rename`，並且 `--changes` 的改名對也以舊名查；`--cov` 原本可能用到舊的涵蓋率版，改成一律重建；失敗場景的舊結果會留著被合併，改成先刪除；挑選時讀不出比對結果或名單改成結束碼 2；`is_game_function` 改用 `asm_align` 的那一份；測試不再寫到正式的輸出檔、不再 import 另一個測試檔；文件拿掉會過期的數量與暫存區的輸入路徑範例。改名轉錄、只改 `FD2_REPLAY`／harness 時跑全部 golden、合併佇列的呼叫方式已寫進第 61 張 Comments。
  - 測試（以 WMI 開獨立的 process）：`test_golden_cov.py` 19 項、`test_unit_scope.py` 6 項、`test_code_compare.py -k Unit -k test_cli` 8 項、`test_cases.py -k BlockLists -k Selection` 9 項全部通過。
