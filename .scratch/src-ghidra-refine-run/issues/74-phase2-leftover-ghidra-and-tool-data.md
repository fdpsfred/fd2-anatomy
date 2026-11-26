# 74: 第 2 階段留下的 Ghidra 整理與工具資料中的舊名

Status: ready-for-agent
Blocked by: 60

## What to build

[第 60 張](60-phase2-design-all-units.md)的設計者交給編排者、但不屬於任何資料物件單位（套用者的提交範圍只有 src/、tests/、`ghidra_snapshot/`、`tools/src_refine/data/` 與單位自己的紀錄）的項目。每一項先依 asm 與紀錄原文核對，再決定做法；做了 Ghidra 修改的要存檔、匯出快照並與修改同一個 commit。

1. **程式碼中的 `LE_PAGE_n` 標籤**（來源：`rebuild_info/records/data/_unowned_object1.md`「## 重大翻案」「## 交出的事項」）：`LE_PAGE_n` 是 LE 檔內的檔案位移（0xE548 +（n − 1）× 0x1000）被貼在同數值的記憶體位址上。資料區與映像以外的由各單位刪除；落在 object 1 指令起點上的 20 個（0x1A548、0x1D548、0x1E548、0x20548、0x24548、0x2B548、0x2C548、0x2D548、0x2E548、0x33548、0x34548、0x35548、0x39548、0x3B548、0x3C548、0x3F548、0x42548、0x47548、0x49548、0x4B548）不在資料點名範圍內，沒有單位會處理。刪除後移除 `tools/asm_align/asm_align.py` 與 `tools/program_analysis/data_audit/build_worklist.py` 中略過 `LE_PAGE_` 前綴的樣式，並確認 Ghidra 已沒有任何 `LE_PAGE_` 標籤。
2. **AIL 字串標籤落在填充 byte 上**（來源：`rebuild_info/records/data/object2_00050c82.md`「## 交出的事項」）：10 個 `data_ail_string_*` 標籤與字串項目的起點在對齊填充上，程式引用的起點晚 1～3 byte；另有三段沒有資料定義的 byte（0x51498～0x5149B、0x514A0～0x514A3、0x514A8）。要修正就要重新定義字串項目並把標籤連同位址後綴移到新位址（處置表沒有「移動標籤」）。
3. **EMU387 `__int7` 內部的 Ghidra 定義**（來源：`rebuild_info/records/data/_unowned_object1.md`、`object2_00053924.md`「## 交出的事項」）：指令被定義成 byte 陣列、跳躍表與常數被反組譯成指令、名稱與內容不符的標籤、以 EBP 存取 0x53924 卻沒有引用的指令。都在 vendor 函式庫內，不是資料點名的缺陷；決定整理或寫成已知限制（附理由）。
4. **工具資料與紀錄文字中的舊名**：第 2 階段改名的全域與欄位在下列檔案還是舊名或舊說法：`tools/code_emit/data/emit_issues.json`、`tools/data_emit/data/data_routing.json`（含 `data_fd2_animation_spell_overlay_blink_mask_table`，且沒有 0x51EED 的新表）、`tools/src_refine/data/src_info.json`、`src_info_by_name.json`（`data_fd2_large_game_state_buffer_ptr`，以及 `item_effect`、`character_growth`、`character_base` 的欄位描述，其中 `fd2_init_runtime_char_for_battle` 的 logic_summary 把 +7 寫成 magic_resist，實際是移動力）；`rebuild_info/records/functions/` 中以舊名描述的文字（`object2_00053a49.md` 列出 classify 與 functions 共 54 個檔，classify 的 `target` 由第 33 張處理）。先決定這些已完工 pipeline 的資料檔是改名、標註為歷史紀錄，還是刪除。
5. **已 commit 紀錄的「決定」位置欄引用舊名**：`base_work_area_geometry.md`、`base_screen_dimensions.md` 的「## 決定」位置欄寫著 `m:g:data_fd2_large_game_state_buffer_ptr`（`imm.tsv` 用途欄的原文）。確認證據的用途欄改用新名後，這兩份紀錄的決定表是否仍能展開（`unit.py check`、`data_rollcall.py --complete`）；不能時以重看流程改寫。
6. 之後各批的設計紀錄中交給編排者、而不屬於任何單位或其他票的項目，由第 60 張的編排者加進本清單。

## Acceptance criteria

- [ ] 清單每一項都依 asm 與紀錄原文核對過，結論與做法寫在本票 Comments
- [ ] Ghidra 沒有任何 `LE_PAGE_` 標籤，兩支工具不再有略過它的樣式，工具的測試通過
- [ ] Ghidra 的修改沒有 error bookmark，存檔後匯出的快照與修改在同一個 commit
- [ ] `python tools/data_rollcall/data_rollcall.py --complete` 與 `consistency.py` 在本票的修改後仍然通過
- [ ] 受影響的 `_index.md` 已更新

依據：[spec](../spec.md)。

## Comments
