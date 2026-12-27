# 108: 重新檢討白光柱特效當機的原因與修法

Status: ready-for-agent
Blocked by: 105

## What to build

使用者要求（2026-12-27）：重新檢討這個舊 bug 是否與有沒有連結 387 模擬器有關，以及當時的修法是否正確。

舊 bug：重建版在 86Box-macOS（Apple Silicon，開 recompiler）播放白光柱法術特效時當機，原版在同一環境正常，DOSBox-X 與 86Box 的 interpreter 也正常。紀錄在 `rebuild_info/build_test/playtest_bugs.md` F 類、`rebuild_info/equivalence/rules.md`「math intrinsic 呼叫形式」、`rebuild_info/link/wlink_settings.md`；修正是 commit `15d32073d`（2026-07-08，在三個 `.c` 檔於 `<math.h>` 之前定義 `__NO_MATH_OPS`），使用者事後實機確認不再當機。

需要重新檢討的理由：

- 當時的建置沒有連結 387 模擬器（`-fpi87`），原版有；第 105 張才改成 `-fpi`。當時沒有考慮這個差異。
- 「86Box 的 dynarec 誤執行 `__@DSQRT` 的 FTST／FSTSW／SAHF 路徑、`sqrt` 回傳 0.0」是由當機現場的暫存器推出的，紀錄中沒有直接量到。
- 當時的編譯器是 WCC386；現在遊戲檔以 WPP386 編譯，紀錄說定不定義 `__NO_MATH_OPS` 都一樣。

## Acceptance criteria

- [ ] 從 git 還原三個版本（修正前、修正後、現在），各自列出：浮點選項、編譯器、連結了哪些浮點模組、`sqrt`／`sin`／`cos` 的呼叫形式，與原版對照
- [ ] 逐條追出 `sqrt`、`__@DSQRT` 與錯誤處理路徑在執行時讀寫的全部狀態（FPU 控制字與狀態字、`__8087`／`__real87` 等 CRT 變數、模擬器安裝的中斷向量與 CR0 位元），附 asm 位址；每一項寫明有沒有連結模擬器會不會不同。由此回答：這個 bug 與模擬器有沒有關係，證據是什麼
- [ ] 隔離兩個變因：以修正前的 src/ 做出「有／沒有模擬器」×「有／沒有 `__NO_MATH_OPS`」四種建置，比對機器碼與連結結果；在本機能用的環境實際執行並記錄 `sqrt` 的回傳值與 `count`。本機重現不了當機時照實寫，不把沒有當機當成證明
- [ ] 原本的根因說法逐句分成「有直接證據」「推論」「不成立」；86Box 的缺陷要有可查的出處（86Box 的原始碼或問題紀錄），找不到就標明是推論
- [ ] 判定修法是否正確：現在的 `FD2.EXE` 中三個函式的呼叫形式與原版逐指令對照；`__NO_MATH_OPS` 在現在的建置有沒有作用、該保留還是移除，附理由。原版的迴圈在 `count` 為 0 時會不會同樣失控也要寫明
- [ ] 需要使用者在 86Box 上確認才能定論的部分，準備好可直接執行的檔案與步驟，寫在 Comments 交給使用者；不必等結果才結案
- [ ] 上述文件、`src/` 的註解與 `tools/fd2_build/build_fd2.py` 的註解改成查證後的結論；改到 src/ 時依 `rebuild_info/verification.md` 過關

依據：[spec](../spec.md)。

## Comments
