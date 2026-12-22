# 82: `fd2_delay_ms` 是 CRT 的 `delay`：移除 src/ 的包裝

Status: resolved
Blocked by: (none)

## What to build

[第 81 張](81-handwritten-asm-recheck.md)判定原版 `0x375B2` 的 `fd2_delay_ms` 不是遊戲函式，而是 CRT 程式庫的 `delay` 進入點：只有一條 `JMP` 到 `__delay`（`0x3DCCD`），位在 CRT 的 `fwrite`（`0x3744B`）與 `memset`（`0x375C0`）之間（`tools/compiler_id/data/no_probe.tsv`、`rebuild_info/records/functions/fd2_delay_ms.md`）。原版的 184 個呼叫點直接呼叫它。

src/ 現在把它寫成 `src/util/misc.c` 中一個呼叫 `delay(ms)` 的遊戲函式，重建版因此多一層帶堆疊探測的包裝，CRT 的 `delay` 另外連結進來。使用者決定移除包裝：

1. src/ 的每個 `fd2_delay_ms(...)` 呼叫改成直接呼叫 CRT 的 `delay(...)`，刪掉 `misc.c` 的定義與 `util.h` 的原型；確認呼叫點編出的指令與原版相同（`PUSH`、`CALL`、`ADD ESP,4`）。
2. Ghidra 的 `0x375B2` 改名為 `delay`（名稱依 CRT 的命名，不用 `fd2_` 開頭），簽章與 plate 同步；檢查 error bookmark 與呼叫慣例，存檔後重新匯出 `ghidra_snapshot/`。
3. 知識庫同步：`rebuild_info/crt/symbol_inventory.md`、`rebuild_info/crt/` 的對照表、`rebuild_info/records/functions/fd2_delay_ms.md`（函式層級判斷的去留依 `records/_index.md` 的規則）、`tools/compiler_id/data/no_probe.tsv` 與 `rebuild_info/original_compiler.md` 中提到它的地方、以名稱引用它的測試與名單（`tests/wgd/blocks/`、`tests/play/functions/` 等）。
4. `fd2_delay_400ms`（`0x353CC`）是編譯器合併結尾留下的片段，不在本票範圍；它在 src/ 的寫法只需跟著第 1 點改呼叫的對象。

## Acceptance criteria

- [x] src/ 沒有 `fd2_delay_ms` 的定義與原型，呼叫點直接呼叫 `delay`；重建版的 map 中沒有 `fd2_delay_ms`
- [x] 改動通過 `rebuild_info/verification.md`「改動 src/ 後的驗證關卡」，baseline 已更新
- [x] Ghidra、src/、知識庫三邊的名稱一致，快照已重新匯出，沒有 error bookmark
- [x] 以名稱引用它的名單、紀錄與工具都已同步，各自的點名與測試通過

依據：[第 81 張](81-handwritten-asm-recheck.md) Comments 的使用者決定。與[第 80 張](80-build-with-wpp386.md)沒有先後限制；後做的一張要以另一張完成後的建置為基準。

## Comments

- src/：23 個檔的 184 個呼叫改成直接呼叫 `delay`（宣告來自 `fd2.h` 已經引入的 `<i86.h>`），刪掉 `src/util/misc.c` 的定義與 `util.h` 的原型。重建版的 map 沒有 `fd2_delay_ms`，`delay` 來自 `CLIB3S.LIB(delayxib)`。
- 驗證（直接在主線 checkout，`base` 是 `64c17ecc`）：
  - 建置與組語逐條比對通過。機器碼比對：70 個函式不同，差異正好是那 184 條 `CALL` 的目標（每個函式被標為改變的指令數加起來是 184，全部是 `replace`）；`fd2_delay_ms` 只有舊建置有；LE 標頭沒有不同。
  - 資料區段 `_RWD_matherr`（涵蓋它後面的 CRT 初始化表）不同：`delayxib` 模組現在緊接在 `fwrite` 之後連結，初始化表中 `__delay_init` 因此排到 `__setEFGfmt`、`__chk8087` 之前，與原版 `data_crt_xi_init_table` 的順序相同（`rebuild_info/crt/symbol_inventory.md`）；7 個 CRT 函式因引用這個區段而列為受影響，它們的機器碼沒有不同。
  - 靜態 review 點名 `failures 0`。
  - 整局差分：挑出 20 個案例，227 個檢查點全部一致。70 個函式中 44 個的改變區塊全部被執行、9 個部分、17 個沒有被任何案例進入（`fd2_animate_scroll_down_in_shop_dialog`、`fd2_animate_scroll_up_in_shop_dialog`、`fd2_animate_spell_full_screen_flash`、`fd2_chapter_02_end`、`fd2_chapter_10_end`、`fd2_chapter_20_end`、`fd2_chapter_22_end`、`fd2_chapter_23_end`、`fd2_chapter_27_end`、`fd2_chapter_29_end`、`fd2_chapter_30_end`、`fd2_chapter_event_handler_1f__ch9_reinforcement`、`fd2_chapter_event_handler_4c__ch29_major_cinematic`、`fd2_execute_aoe_spell_with_caster_portrait_radial_scatter`、`fd2_play_chapter_21_hidden_stage_unlock_cinematic`、`fd2_play_game_ending_cinematic`、`fd2_setup_chars_and_camera_for_intro`）。沒有被執行到的區塊只有靜態 review。
  - golden 5 個場景都通過（含傷害公式 oracle）；單元測試依範圍判定不必跑。
  - 第 2 層：受影響的計算類函式 3 個（`fd2_execute_attack_damage_calculation`、`fd2_execute_combat_hit_cinematic`、`fd2_play_spell_cast_sequence`）都還沒有規格（第 3 階段逐函式改寫時才寫），沒有可以重跑的既有證據。時序計數：受影響的時序敏感函式 16 個，沒有任何一個被既有的計時規格涵蓋；沒有手寫組語函式受影響。
  - baseline 已更新成這次的建置。
- Ghidra：`0x375B2` 改名為 `delay`（簽章 `void __cdecl delay(uint ms)`，是指向 `__delay` 的 thunk），plate 改寫；共 59 個 plate（含 `delay` 與 `__delay` 自己的）中 `fd2_delay_ms` 與更早的舊名 `__delay_thunk_375b2`、`fd2_delay_400ms_via_idle_thunk` 都換成現在的名稱，其中 5 個 plate 把 `delay` 的參數說成 BIOS tick 的地方改成毫秒（0x1E856、0x1F525、0x1F882、0x1F894、0x20421）。沒有 error bookmark，已存檔並重新匯出快照。`ghidra_align.py` 與 `english_check.py` 的差異都是第 3 階段尚未對齊的既有項目，沒有一筆來自這次改動。
- 知識庫與名單：
  - `rebuild_info/crt/lookup_9.5a.json` 新增 `delay`（`0x375B2`，`CLIB3S` 的 `delayxib` 模組，四個版本的模組逐 byte 相同），對照檢視重新產生（199 筆）；`symbol_inventory.md` 寫下參數的意義。
  - 判斷者紀錄：`functions/fd2_delay_ms.md` 刪除（它不再是遊戲函式），其餘紀錄中的名稱改成 `delay`，引用那份紀錄的句子改成引用 CRT 的原型。
  - `tools/compiler_id/data/no_probe.tsv` 去掉這一列，沒有堆疊探測的遊戲函式是 99 個（`original_compiler.md`、`equivalence/rules.md` 同步）；`crt` 這個判定不再使用，從工具移除。
  - `tests/wgd/blocks/`、`tests/play/functions/` 共 148 份名單去掉 `fd2_delay_ms` 那一列；`tools/code_emit/data/routing.json` 去掉它的條目。
  - `phase1_followups.tsv` 第 61 則（原型的參數名 `ticks` 應為 `ms`）隨原型刪除而解決，改歸本票。
- 派工計畫：`fd2_delay_ms` 是第 1 階段已 commit 的單位，改名後不再是工作清單的單位，`plan.py` 會當成「單位的組成變了」而停下。新增退出紀錄 `.scratch/src-ghidra-refine-run/phase3_retired.tsv`（`unit reason`），`tools/classify_run/plan.py` 依它分辨單位退出（規則見 `tools/rewrite_run/problems.md`「改名紀錄」）；`plan.py` 重跑通過（503 個單位），`tools/rewrite_run/test_plan.py`、`tools/classify_run/test_plan.py`、`test_problems.py` 通過。`tools/timing/test_timing.py`（畫格迴圈經 `delay` 走到 `__delay`）與 `tools/compiler_id/test_compiler_id.py`、`noprobe.py rollcall`（99 列）也通過。
