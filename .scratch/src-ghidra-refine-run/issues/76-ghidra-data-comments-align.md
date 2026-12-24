# 76: Ghidra 資料位址的註解與 src/ 對齊

Status: resolved
Blocked by: 36, 63, 64

## What to build

`rebuild_info/src_conventions.md` 規定註解以 src/ 為準、Ghidra 跟隨。函式的 plate 由 `tools/ghidra_align/` 在第 3 階段逐函式換成 src/ 標頭，但資料位址上的 PRE 與 PLATE 註解沒有任何工具比對，也沒有任何一張票負責。這些註解大多是早期分析留下的筆記，還帶著舊的全域與函式名、匈牙利式欄位名（`bTeam`、`bPortrait_id`），以及 `emit_action`、`link_vendor`、`emit_c_const`、`skip_unreachable_data` 這類已完工 pipeline 的流程字樣與「Re-verify」「Method A-E」的驗證流水帳。

規模（第 74 張以 HEAD 快照 `ghidra_snapshot/comments.txt` 統計）：2847 則註解中，含上述流程字樣的 1192 則，其中函式位址上約 690 則（第 3 階段的 plate 對齊會整份換掉），資料位址上約 635 則（object 2 的 PRE 606 則、PLATE 31 則，object 3 的 PRE 29 則、PLATE 2 則）；含匈牙利式欄位名的 177 則、含舊的 `data_string_` 名稱的 66 則（有重疊）。

做法：

1. 先決定資料位址註解的規則，寫進 `rebuild_info/src_conventions.md`：有 src/ 宣告的全域，註解與 src/ 宣告旁的註解是同一份文字（或寫明另一種對應方式）；外部函式庫、對齊空白與 src/ 沒有對應的資料，註解只寫依 asm 與資料 byte 確認的事實，不寫流程與驗證過程。
2. 依規則決定工具的做法：擴充 `tools/ghidra_align/` 比對資料註解，或另寫點名；工具只產證據、不預填內容，每則註解的內容由判斷者依 asm 寫。
3. 逐則處理第 2 項列出的每則資料註解（不抽樣）。下列已知項目一併處理：
   - `rebuild_info/records/data/object2_000521b3.md`（0x521B3～0x52538）與 `object2_00052539.md`（0x52539～0x5276A，70 段）：只改了與設計結論抵觸的註解，其餘仍有舊的函式名、匈牙利式欄位名與流程字樣。
   - 0x53AFB、0x53B17、0x53BE7、0x53BEB 的 plate 仍是舊名或舊說法（`object2_00053a81.md` 的套用者回報）。
   - `BYTE_ARRAY_000615FD`、`data_orphan_615fd_unknown_blob_1024b` 的說法（0x4E48D、0x4E52D、0x4E53E、0x4E555 四個存取函式與 0x61955 一帶的 plate）：0x615FD 現在是道具表的最後 1 byte（第 73 張）。

放在第 3 階段的三張改寫票之後：改寫期間的詞彙補充請求還會改全域名稱，註解要在名稱定案後才對齊。

## Acceptance criteria

- [x] 資料位址註解的規則寫進 `rebuild_info/src_conventions.md`
- [x] 比對工具有測試（對執行中的 Ghidra 實跑、真實資料），報告零差異
- [x] 資料位址上沒有 `emit_action` 等流程字樣、驗證流水帳、已不存在的名稱
- [x] Ghidra 修改沒有 error bookmark，存檔後匯出的快照與修改在同一個 commit
- [x] 受影響的 `_index.md` 已更新

依據：[spec](../spec.md)；來源：[第 74 張](74-phase2-leftover-ghidra-and-tool-data.md)第 10 項。

## Comments
- 第 33 張交接：為了讓英文檢查的資料範圍（`english_check.py --scope data`）歸零，0x5018D、0x50195、0x5029E、0x52549、0x52604、0x52618、0x619FD、0x61AF9、0x626B3 的 PRE 註解與 0x520E4、0x52549、0x526A7 的 plate 只把中文段落改成英文或對照表的名稱，內容沒有核對：其中仍有舊欄位名（0x5018D 的 `pStatus_flags_block[1]`／`[2]`）、流程字樣（「D3 follow-up audit」「A1 resolution (open_issues batch 2)」）與舊版面的欄位縮寫（0x619FD 的 DA／HT／DS／RN／MP／WH），由本票與 src/ 對齊時重寫。本票改寫註解後 `english_check.py --scope data` 要維持結束碼 0。
- 結案：
  - 規則在 `rebuild_info/src_conventions.md`「資料的註解」，比對用 `python tools/ghidra_align/ghidra_align.py --data`（零差異），改寫工具在 `tools/data_comments/`。
  - 1133 個位址逐則改寫，每個單位一個撰寫者、一個審核者（70 個 agent，約 1,300 萬 token、約 30 分鐘），審核改正 136 則。票列的已知項目都已處理；0x50195、0x5029E 是字串字面值，依規則沒有註解。
  - 範圍外的 211 筆發現：註解、標頭與知識庫的錯誤當下改正；其中 0x53C17 改成 `int32`、`hotkey_scancode` 不再標成 enum，`FD2.EXE` 等於 baseline。名稱與內容不符的遊戲識別字排成第 102 張，Ghidra 函式庫部分的標籤、型別、函式邊界、簽章與函式 plate 的流程字樣排成第 103 張。
  - 完整的 `ghidra_align.py` 仍有 `global-no-src` 238 筆（由資料紀錄處理）與 `global-type` 7 筆（第 103 張），都先於本票存在。
