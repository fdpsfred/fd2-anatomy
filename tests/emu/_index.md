# tests/emu — 函式級模擬差分的驗收規格

這些規格是 `tools/emu/` 自己的驗收輸入：[`test_emu.py`](../../tools/emu/test_emu.py) 會逐份執行，用來確認工具本身正常。它們不是改動 `src/` 後的關卡規格；關卡用的規格由判斷者依 asm 寫在 [`rebuild_info/records/emulation/`](../../rebuild_info/records/emulation/_index.md)，同一個函式在兩處的規格可能不同。

四份規格都從 CH02 戰場起點的快照出發，輸入範圍與理由寫在各自的正文。語法見 [`tools/emu/spec.md`](../../tools/emu/spec.md)，結果的讀法見 [`tools/emu/compare.md`](../../tools/emu/compare.md)。

| 檔案 | 受測函式 | 適合當哪種寫法的範例 |
| --- | --- | --- |
| `fd2_calc_magic_damage.md` | 法術傷害 | 參數與亂數種子的組合 |
| `fd2_calculate_combat_hit_outcome.md` | 物理攻擊的命中、暴擊與傷害 | 以測試緩衝區當輸出參數，不比回傳值 |
| `fd2_ai_score_physical_attack.md` | AI 物理攻擊評分 | 以 `maxsteps` 設定步數上限。這裡只是示範寫法：每次執行最多約 133 萬步，預設的 200 萬就夠 |
| `fd2_execute_special_attack_skill.md` | 劍技的演出與傷害 | 以替身執行過場類函式 |

執行一份規格（先拍快照，再模擬；需要的環境與其他選項見 [`tools/emu/_index.md`](../../tools/emu/_index.md)「指令」）：

```
python tools/emu/emu.py snap --chapters 2
python tools/emu/emu.py run fd2_calc_magic_damage --spec tests/emu/fd2_calc_magic_damage.md
```

`run` 要以 `--spec` 指定這裡的檔案，不寫時讀的是 `rebuild_info/records/emulation/` 的同名規格。
