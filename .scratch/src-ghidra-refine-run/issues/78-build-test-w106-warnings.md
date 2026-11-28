# 78: `build_test.py` 因兩個 W106 編譯警告而 `gate_pass` 為 false

Status: ready-for-agent
Blocked by: (none)

## What to build

`python tools/code_emit/build_test.py` 在主線上編譯成功、測試全過，但回傳 `gate_pass: false`，因為 Watcom 對 src/ 報了兩個警告（`gate_pass` 的條件是建置成功且沒有警告）：

- `anim\aniwalk.c(222): Warning! W106: Constant out of range; truncated`
- `gfx\rndscene.c(302): Warning! W106: Constant out of range; truncated`

兩行都是把 `-WALK_STEP_PIXELS_PER_FRAME * WORK_AREA_PITCH` 指定給變數。正式建置（`build_fd2.py`）的 `build.out` 也有同樣兩個警告，但它不看警告，所以 `hash_check.py` 仍然通過。這是第 49 張在暫存 worktree 與主工作目錄各跑一次 `build_test.py` 時看到的（2026-11-29，主線 c28ae7fb；兩邊結果相同），不是第 49 張造成的：第 49 張沒有改 src/。

要做的事：

- 找出是哪個 commit 開始出現這兩個警告（兩個檔案最近的 src/ 改動在第 2 階段的資料物件設計與第 73 張）。
- 依 asm 判斷正確的寫法（常數的型別、目的變數的型別，或運算式的寫法），讓警告消失而 `FD2.EXE` 的內容不變；若內容會變，依 `rebuild_info/verification.md`「改動 src/ 後的驗證關卡」處理。
- 第 3 階段的合併關卡看 `error_count == 0 && warning_count == 0`，所以這張要在第 34 張之前完成。

## Acceptance criteria

- [ ] `build_test.py` 的結果 `warning_count` 為 0、`gate_pass` 為 true
- [ ] 正式建置的 `build.out` 沒有警告，並通過對應改動性質的驗證關卡
- [ ] 說明警告從哪個 commit 開始，以及當時的關卡為什麼沒有擋下；若是關卡的缺口，補上或另開票

依據：[spec](../spec.md)。

## Comments
