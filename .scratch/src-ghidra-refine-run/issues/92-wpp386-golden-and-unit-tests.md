# 92: 改用 WPP386（七）：golden 全部場景、傷害公式 oracle 與單元測試

Status: resolved
Blocked by: 89

## What to build

[第 80 張](80-build-with-wpp386.md) Comments「規劃」 第 5 項第 3 步、`rebuild_info/verification.md`「里程碑」的後三個指令：

```
python tools/fd2_play/run_all.py --cov --build
python tools/fd2_play/golden_cov.py merge
python tools/code_emit/build_test.py
```

行為沒有改變，golden 應該不用重新凍結。有場景不符時依「發現差異時」追到函式並修正；只有確認是行為修正、且對照過原版同一情境的畫面，才依 `verification.md` 的規定重新凍結。

## Acceptance criteria

- [x] 每個場景的 golden 與 `combat_attack` 的傷害公式 oracle 都 PASS
- [x] `tests/play/functions/` 已整份重產並 commit
- [x] `build_test.py` 的 `gate_pass` 為 true、`tests_failed` 為 0

## Comments

- 完成。三個指令都以獨立的 process 執行、結束碼 0：
  - `python tools/fd2_play/run_all.py --cov --build`：重建涵蓋率版後 5 個場景（`boot`、`ch01_intro`、`combat_attack`、`combat_move`、`continue_load`）全部 PASS，`combat_attack` 的傷害公式 oracle 通過。
  - `python tools/fd2_play/golden_cov.py merge`：5 份名單整份重產（17、92、141、71、68 個函式），內容與已 commit 的 `tests/play/functions/` 逐行相同，所以沒有要 commit 的差異。
  - `python tools/code_emit/build_test.py`：`gate_pass` true、編譯錯誤與警告都是 0、`tests_passed` 30、`tests_failed` 0（`tests/testmain.c` 現有的 3 個套件）。
- 另外以非涵蓋率的 replay 建置跑了一次 `python tools/fd2_play/run_all.py --build`（涵蓋率版的手寫組語函式走可攜 C 版，這一次走組語版，建置含組語逐條比對關卡）：5 個場景同樣全部 PASS、oracle 通過。
- 沒有場景不符，golden 沒有重新凍結，src/ 沒有改動，baseline 不變。
