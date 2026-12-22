# tests/emu — 函式級模擬差分的驗收規格

`tools/emu/` 的驗收輸入：前三份重現[規劃票 05](../../.scratch/src-ghidra-refine/issues/05-function-emulation-differential-prototype.md)的試做，第四份確認過場類的計算類函式能以替身執行；四個函式都從 CH02 戰場起點快照出發。規格寫法見 `tools/emu/spec.md`「規格」，結果的讀法見 `tools/emu/compare.md`。這些不是逐函式改寫時的判斷者紀錄（那些在 `rebuild_info/records/emulation/`）。

| 檔案 | 函式 |
| --- | --- |
| `fd2_calc_magic_damage.md` | 魔法傷害：目標 × 法術 × 種子 |
| `fd2_calculate_combat_hit_outcome.md` | 命中判定：攻擊方 × 防守方 × 種子，第三個參數是輸出緩衝區 |
| `fd2_ai_score_physical_attack.md` | AI 物理攻擊評分：單位 × 陣營 |
| `fd2_execute_special_attack_skill.md` | 必殺技過場：施法者 × 必殺技，以替身執行（配置記憶體、載入真實的 DAT 資源、畫面與等待直接返回） |

執行：

```
python tools/emu/emu.py snap --chapters 2
python tools/emu/emu.py run fd2_calc_magic_damage --spec tests/emu/fd2_calc_magic_damage.md
```
