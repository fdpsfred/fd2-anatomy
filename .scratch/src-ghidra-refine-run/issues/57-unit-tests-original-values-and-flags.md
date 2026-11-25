# 57: 單元測試對齊原版組語與正式建置

Status: ready-for-agent
Blocked by: (none)

## What to build

`build_test.py` 的單元測試在第 3 階段要測正式 EXE 的機器碼，期望值要有原版依據。依據 [測試策略票 07](../../phase3-test-efficiency/issues/07-self-regression-role.md)「單元測試」與 [測試策略票 05](../../phase3-test-efficiency/issues/05-self-regression-coverage.md)「期望值的來源」。

- **編譯旗標改成與正式建置相同**：`tests/dosbox.conf` 現在是 `-bt=dos4g -3s -ms -s -zp4`，正式建置（`tools/fd2_build/build_fd2.py`）是 `-bt=dos4g -fp5 -fpi87 -3s -ms -zp4`。差異沒有刻意的理由：正式建置與 replay 建置為了對齊原版的堆疊檢查與 x87 浮點拿掉 `-s`、加上 `-fp5 -fpi87`，測試沒有跟著改。旗標直接取自正式建置的同一處定義，不另寫一份。要不要直接重用正式建置的 .obj，由實作者決定並在 `_index.md` 寫明理由。
- **期望值一律照原版組語寫出的數值**，每個期望值註明所依據的原版 asm 位址：
  - `&table[i]` 寫法的 7 個測試（道具效果、魔法效果各 2、敵人、角色基礎、角色成長）改成以原版的乘數與偏移寫出位址差（例如道具效果表 `i*0x17`）。
  - 指標表寫入後讀回的 2 個測試（攻擊動畫 `data_fd2_battle_weapon_attack_anim_pattern_ptr_table_21`、劇情腳本 `data_fd2_chapter_cutscene_event_script_ptr_table_106`）改成不寫入，直接讀原版表中的某一筆、比對它指向的位置。兩張表本身改 const 由實作票 32 處理。
  - 亂數的 2 個測試釘住原版組語算出的數值（從 0 出發依序為 `0x80A4`、`0x85C0`）。
  - 加密「做兩次還原」保留：另外 3 個加密測試已釘住金鑰串流，它只是多一道性質檢查。
- `test_checksum_u32_wrap` 改名、修正註解：它測的是大總和（`0xFF03FC`），不會溢位繞回。
- `fd2_get_orphan_packed3_table_entry` 在原版沒有呼叫者，單元測試是它唯一的執行期檢查；期望值（`*3`）與原版一致，保留，但不算關卡的必要條件。

## Acceptance criteria

- [ ] `build_test.py` 用與正式建置相同的旗標，末行 `0 failed`（拿掉 `-s`、加上 `-fp5 -fpi87` 後測試能否連結還沒有實測；連結不起來時由實作者找出原因修正，不能改回舊旗標）
- [ ] 上列 11 個測試改寫、1 個測試改名，每個期望值附原版 asm 位址，由判斷者對照 Ghidra 的原版組語確認
- [ ] 突變驗證：把某張表的筆長或乘數故意改錯（只在暫存複本），改寫後的 `&table[i]` 測試會失敗
- [ ] 單元測試不再寫入原版沒有寫入的表
- [ ] `tools/code_emit/_index.md` 與 `tests/` 相關 `_index.md` 更新

依據：[spec](../spec.md)。

## Comments

- 與第 2 階段的先後：本票先把寫入 `data_fd2_battle_weapon_attack_anim_pattern_ptr_table_21`、`data_fd2_chapter_cutscene_event_script_ptr_table_106` 的兩個測試（`tests/table/table.c`）改成不寫入；[第 60 張](60-phase2-design-all-units.md)之後才把這兩張表宣告成 const。兩張票都會改 `tests/table/table.c`，所以第 60 張排在本票之後。
