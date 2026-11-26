# 73: 第 2 階段設計中會改變 FD2.EXE 資料內容的修改

Status: ready-for-agent
Blocked by: 60

## What to build

第 2 階段的套用只允許 FD2.EXE 不變，或只有名稱與未初始化全域換位的差異（[第 32 張](32-phase2-data-object-design.md)第 6 節、`tools/data_design/_index.md`）。設計者依 asm 得出、但照做會改變 FD2.EXE 資料內容或資料所在區段的結論不在該階段套用，集中在這張票，照一般改動過 `rebuild_info/verification.md`「改動 src/ 後的驗證關卡」的完整關卡後更新 baseline。每一項動手前先依 asm 重新核對；第 60 張進行中交來的同類事項加在下面的清單。

### 清單

1. **道具表的起點**（來源：`rebuild_info/records/data/object3_00060000.md`「重大翻案」「交出的事項」）。道具記錄從道具類型開始，表的起點是 0x602AD，不是 0x602AC；現行 `item_effect` 的 +0 `unknown_00` 屬於前一張表（`data_fd2_orphan_packed3_table`，因此正好 100 筆、每筆 3 byte，共 300 byte），每筆道具記錄的最後 1 byte 才是沒有讀取者的 0，0x615FD 是最後一筆道具的最後 1 byte。依據 0x4E572-0x4E57F、0x4DB8A-0x4DB98、0x4E490-0x4E49E。設計者說明這項結論中「沒有任何存取落在現行 +0」是對照第 1 階段紀錄，沒有逐一重讀全部呼叫者的 asm；動手前要逐一重讀。要改的：`item_effect` 的版面與斷言、`data_fd2_orphan_packed3_table` 改成 300 byte、0x615FD 併入道具表、Ghidra 的資料定義，以及 `assets/tables/item_effect.md` 的說法。
2. **道具類型常數**。`table.h` 的 `ITEM_TYPE_ARMOR`（0x10）與 `ITEM_TYPE_ACCESSORY`（0x18）與表的內容不符；`src/table/btltab3.c` 對「職業可裝備道具類型表」的類型舉例也不符。表中實際的類型值見同一份紀錄（0x1C1FE 讀的 byte）。常數由 `item_effect` 單位設計，這裡只負責它留下的、會改到 FD2.EXE 的部分。
3. **兩張唯讀指標表宣告成 const**。`data_fd2_battle_weapon_attack_anim_pattern_ptr_table_21`（0x61955）與 `data_fd2_chapter_cutscene_event_script_ptr_table_106`（0x627D8）沒有任何寫入（0x4E536、0x4E801 只讀），src/ 的陣列本身沒有 const；加上 const 可能改變資料所在的區段。`tests/table/table.c` 的 `test_weapon_anim_deref`、`test_cutscene_script_deref` 會寫入這兩張表，要一起改寫成不寫入（測試不得讓唯讀資料降為可寫）。
4. **原版有、src/ 沒有定義的 byte**。0x60179（1 byte）與 0x6017D～0x60180（4 byte）在原版是沒有任何引用的 0，src/ 沒有對應的定義。依 `rebuild_info/equivalence/rules.md` 判斷是否需要補上。

## Acceptance criteria

- [ ] 清單每一項都已依 asm 重新核對，結論寫在對應的資料物件紀錄
- [ ] 每一項的修改都通過 `rebuild_info/verification.md` 依改動性質列出的關卡，baseline 已更新
- [ ] Ghidra 的資料定義與 src/ 一致，沒有 error bookmark，快照與修改在同一個 commit
- [ ] 受影響的知識庫文件與 `_index.md` 已更新

依據：[spec](../spec.md)。

## Comments
- 第 60 張第二批交接：`rebuild_info/records/data/item_effect.md`「## 交出的事項」第一項是清單第 1 項（道具表起點 0x602AD）的完整做法：`data_fd2_orphan_packed3_table` 改成 300 byte、`item_effect` 去掉 +0 並在最後補 1 個 byte、`fd2_get_item_effect_entry` 回傳 `const item_effect *`、23 個呼叫點改成欄位名；要同時改 `object3_00060000` 紀錄的「全域型別」（0x60181、0x602AC）與「Ghidra 標籤」（0x615FD）。
- 第 60 張第三批交接（加入清單）：(5) 傳送目的格兩個全域 0x51CF9、0x51CFD 在原版映像的初值是 0x12，src/ 定義成沒有初值；敵方 AI 施放法術 0x17 時會讀到初值（是否會發生是推論），來源 `rebuild_info/records/data/object2_000514ca.md`「## 交出的事項」。(6) 沒有寫入卻沒有 `const` 的表：0x51A93 `data_fd2_graphics_forced_tile_anim_frame`、0x51B91 `data_fd2_chapter_event_handler_table`、0x51D01 `data_fd2_battle_spell_handler_table`（同上）與 0x523B9 `data_fd2_battle_spell_cast_cinematic_phase_handler_table`（`object2_000521b3.md`）。(7) 0x51EC5 起 16 byte 原版有、src/ 沒有定義（`object2_000514ca.md`），與清單第 4 項同類。
- 第 60 張第四批交接（加入清單）：(8) 0x5276A `data_fd2_animation_ani_decoder_frame_dispatch_table` 沒有任何寫入（唯一的引用是 0x36CBC 的間接呼叫），src/ 的陣列沒有 `const`，`tests/testglob.c` 另有一份 `void *[10]` 的定義，與清單第 3、6 項同類（`object2_00052539.md`「## 交出的事項」）。(9) 0x50004～0x502EC 在原版是依函式順序排列的字面值區，src/ 把其中 14 筆寫成 `src/table/` 的具名 `const` 全域、其餘寫成字面值，`"LX"`（0x502F0）原版是 0x363D1 與 0x36569 共用一份、src/ 寫成兩個字面值（`object2_00050004.md`「## 交出的事項」）；只影響資料排列、不影響行為，要決定處理或寫明不處理的理由。
