# 92: 改用 WPP386（七）：golden 全部場景、傷害公式 oracle 與單元測試

Status: ready-for-agent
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

- [ ] 每個場景的 golden 與 `combat_attack` 的傷害公式 oracle 都 PASS
- [ ] `tests/play/functions/` 已整份重產並 commit
- [ ] `build_test.py` 的 `gate_pass` 為 true、`tests_failed` 為 0
