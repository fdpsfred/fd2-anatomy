# tests/emu/_index.md

判斷者：agent
commit：1f4301667

## L3-3 1:ff3d856b12c1

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 規格是 `tools/emu/` 自己的驗收輸入，`test_emu.py` 逐份執行 | repo tools/emu/test_emu.py:567-589；run `python tools/emu/test_emu.py`，exit 0，23 項通過，四份規格的比對報告都是 ok，執行次數 63、48384、28224、4 | 修改 | 原寫「前三份重現規劃票 05 的試做，第四份確認過場類函式能以替身執行」並連到規劃票；票的編號與流水帳不留在正文，改寫它們現在的用途 |
| 不是改動 src/ 後的關卡規格；關卡用的由判斷者依 asm 寫在 `rebuild_info/records/emulation/` | repo rebuild_info/verification.md；repo rebuild_info/records/emulation/_index.md | 修改 | 原寫「不是逐函式改寫時的判斷者紀錄」，沒有說明關卡該用哪一份；補上並改成連結 |
| 同一個函式在兩處的規格可能不同 | repo rebuild_info/records/emulation/fd2_calc_magic_damage.md:25-28；repo rebuild_info/records/emulation/fd2_execute_special_attack_skill.md:39-44；run 以 diff 逐份比對四個函式在兩處的規格，四份都不同 | 修改 | 新增：四個函式在兩處都有同名規格，容易拿錯 |

## L5-5 1:82a36e876890

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 四份規格都從 CH02 戰場起點的快照出發，輸入範圍與理由寫在各自的正文 | run 以 `emu.parse_spec` 解析四份規格，起始快照都是第 2 章；repo tools/emu/battlesnap.py:4-12 | 保留 | |
| 語法與結果的讀法在哪一份 | repo tools/emu/spec.md；repo tools/emu/compare.md | 修改 | 純文字路徑改成 Markdown 連結 |

## L7-12 6:57b7b7460fa7

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| `fd2_calc_magic_damage.md`：法術傷害；參數與亂數種子的組合 | ghidra 0x1C75E fd2_calc_magic_damage；repo tests/emu/fd2_calc_magic_damage.md | 修改 | 原寫「目標 × 法術 × 種子」；輸入寫在規格的正文，索引改寫可當哪種寫法的範例 |
| `fd2_calculate_combat_hit_outcome.md`：物理攻擊的命中、暴擊與傷害；第三個參數是輸出緩衝區，不比回傳值 | ghidra 0x29F72 fd2_calculate_combat_hit_outcome；repo tests/emu/fd2_calculate_combat_hit_outcome.md | 修改 | 原寫「命中判定」；函式還算出暴擊、中毒、連擊與傷害，寫進第三個參數所指的結構 |
| `fd2_ai_score_physical_attack.md`：AI 物理攻擊評分；示範 `maxsteps`，每次最多約 133 萬步，預設的 200 萬就夠 | ghidra 0x14237 fd2_ai_score_physical_attack；repo tests/emu/fd2_ai_score_physical_attack.md；repo tools/emu/spec.md；run `python tools/emu/test_emu.py` 的這份規格比對報告：63 次執行，原版 147～1331897 步，重建版 147～1331827 步 | 修改 | 原寫「單位 × 陣營」；輸入寫在規格的正文，索引改寫可當哪種寫法的範例 |
| `fd2_execute_special_attack_skill.md`：劍技的演出與傷害；以替身執行 | ghidra 0x276EC fd2_execute_special_attack_skill；repo tests/emu/fd2_execute_special_attack_skill.md | 修改 | 原本這一欄列出每種替身的做法，已寫在規格的正文與 `tools/emu/spec.md`「替身」 |

## L14-14 1:7e9e17769713

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 先拍快照再模擬；需要的環境與其他選項見 `tools/emu/_index.md`「指令」 | repo tools/emu/emu.py:394-398；repo tools/emu/_index.md:15-25 | 修改 | 原本只寫「執行：」，補上順序與選項的所在 |

## L16-19 4:9a0289fb2bf4

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| `emu.py snap --chapters 2` 拍兩邊的 CH02 快照 | run `python tools/emu/emu.py snap --chapters 2,5,26`，exit 0，第 2 章原版取自快取、重建版重拍（實跑時一次拍三章，沒有另外單獨拍第 2 章）；repo tools/emu/emu.py | 保留 | |
| `emu.py run fd2_calc_magic_damage --spec tests/emu/fd2_calc_magic_damage.md` | run 同一個指令，exit 0：48384 次執行兩邊都是 ok，行為不同、輸入不一致、未完成都是 0 | 保留 | |

## L21-21 1:2dbdc195f182

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| `run` 不寫 `--spec` 時讀 `rebuild_info/records/emulation/` 的同名規格 | repo tools/emu/emu.py:837-839；run `python tools/emu/emu.py run fd2_calc_magic_damage --spec rebuild_info/records/emulation/fd2_calc_magic_damage.md`，跑的是第 2、5、26 章，與這裡的規格不同，exit 0 | 修改 | 新增：漏寫 `--spec` 會改跑另一份規格而不會報錯 |
