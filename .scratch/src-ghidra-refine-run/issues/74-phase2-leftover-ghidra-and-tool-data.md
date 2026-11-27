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
6. **非遊戲的函式名稱與 summon 系列的函式改名**：`rebuild_info/records/data/object2_000521b3.md`「## 交出的事項」：0x26152、0x262EF、0x26528、0x26795、0x269D3、0x26BFD、0x26E39、0x272B8、0x274B0、0x275D6 十個 `fd2_tick_summon_*`／`fd2_render_summon_aura_sprite_ring` 其實是法術 0x00～0x09 的施放演出，相關的 13 張表與 0x53F42～0x540FB 的全域名稱中的 summon 也不符；`object2_00052539.md`：`fd2_ail_set_alloc_fnptr`（0x3615E）、`fd2_ail_set_free_fnptr`（0x3616E）可能是 AIL 函式庫的介面（推論），屬實時 `fd2_` 前綴不對。函式改名要 src/、Ghidra、知識庫一起改；決定是在這裡做還是交第 36 張。
7. **全域名稱與內容不符、交「命名一致性」決定的**：`data_fd2_tile_attribute_flags_buffer_ptr`（指向整筆 `tile_attribute`）、`data_fd2_portrait_sprite_cache` 與 `data_fd2_resource_portrait_cache_*`（快取的是 FDICON.B24 的戰場角色精靈，不是對話肖像）（`object2_00053a5d.md`）；`data_fd2_tile_event_data_table_ptr`（整個 `chapter_battle_setup` 區塊）（`object2_00053a4d.md`）；`data_fd2_tile_anim_table_base`（色盤轉換表）（`object2_00053a6d.md`）。`consistency.py` 只做封閉的檢查，這些由一位判斷者讀紀錄與 asm 決定改名與否，改名時 src/、Ghidra、知識庫一起改。
8. **「6 byte 檔頭加 +6 起位移表」的資源緩衝區共用型別**：`object2_00053a4d.md`、`object2_00053a5d.md`、`object2_00053a6d.md` 的「## 交出的事項」：0x53A4D、0x53A5D 的檔頭是寬、高、數量（`tile_sheet_header`），0x53A6D、0x53A81、0x53AD1 是 `LMI1` 簽名加數量；位移表項的讀取寬度也不一致；0x53A4D、0x53A6D 改成指標時 Watcom 編不回原版的指令順序。決定是否整批訂型別（由一個單位或本票），以及 codegen 限制怎麼處理。
9. **其他外部函式庫的資料定義**：`object2_000514ca.md`：CRT 兩張累計日數表（0x51944、0x5195E）被切成五段、標籤與內容不符；9 個 `data_ail_string_*` 標籤落在填充 byte 上（與第 2 項同一種現象，位址見紀錄）。`_unowned_image.md`：指向 `.image` 的引用從 fixup 位置出發、目標卻不是 fixup 的目標（0x10956、0x1095E 等），推論是 LE 載入器的產物，決定是否普查與處置。
10. **Ghidra 註解的整理**：`object2_000521b3.md`（0x521B3～0x52538）與 `object2_00052539.md`（0x52539～0x5276A，70 段）只改了與設計結論抵觸的註解，其餘仍有舊的函式名、匈牙利式欄位名（`bTeam`、`bPortrait_id`）與 `emit_action` 之類的流程字樣；`object2_000514ca.md` 的七個改名也留在工具資料（`tools/chevt_audit/enum_live_consequence.py`、`tools/code_emit/data/emit_issues.json`、`tools/data_emit/data/data_routing.json`、`tools/src_refine/data/src_info.json`、`src_info_by_name.json`）、`rebuild_info/equivalence/watcom_abi.md`、`rebuild_info/records/_index.md` 的範例與 classify／functions 共 93 個檔的說明文字（舊名與新名的對照在該紀錄）。與第 4 項一起決定。
11. 之後各批的設計紀錄中交給編排者、而不屬於任何單位或其他票的項目，由第 60 張的編排者加進本清單。

## Acceptance criteria

- [ ] 清單每一項都依 asm 與紀錄原文核對過，結論與做法寫在本票 Comments
- [ ] Ghidra 沒有任何 `LE_PAGE_` 標籤，兩支工具不再有略過它的樣式，工具的測試通過
- [ ] Ghidra 的修改沒有 error bookmark，存檔後匯出的快照與修改在同一個 commit
- [ ] `python tools/data_rollcall/data_rollcall.py --complete` 與 `consistency.py` 在本票的修改後仍然通過
- [ ] 受影響的 `_index.md` 已更新

依據：[spec](../spec.md)。

## Comments
- 第 60 張第四批交接（併入清單）：第 8 項加上 `object2_00053f42.md` 的城鎮精靈集 0x54147 與音效庫（起點 +6 起的 int32 位移表，0x2DA60、0x25ADC-0x25AE3，目前宣告成 `uint8 *`）。第 4 項加上同一份紀錄列的 11 個舊名（`data_fd2_chapter_intro_menu_cursor_state`、`data_fd2_ui_menu_visible_item_count`、`data_fd2_battle_summon_spell_anim_phase_byte`、variant a／b 的 `color_idx_array`、`jitter_byte_array`、`color_rotation_counter`、variant d 的 `color_idx_array`、`color_rotation_counter`），出現在 `tools/code_emit/data/`、`tools/data_emit/data/`、`tools/src_refine/data/` 的 JSON 與 `rebuild_info/records/classify/`、`functions/` 的說明文字。`.scratch/src-ghidra-refine-run/data_units.tsv` 中已 commit 單位的 `name:` 種子刻意保留舊名：種子只用來找證據，而證據（`imm.tsv` 的用途欄、第 1 階段 `target`）寫的是舊名。
- 第 60 張第五批交接（併入清單）：第 4 項加上 `params_anim_anidec.md`「## 交出的事項」第三則：`tools/src_refine/data/src_info.json` 與 `tools/data_emit/data/data_routing.json` 仍以 ANI 解碼器兩個全域的舊名（`data_fd2_animation_ani_decoder_target_width`、`..._src_buf`，0x52760、0x52766）當鍵與說明。第 6 項加上 `param_memmove.md`「## 重大翻案」第一則：`fd2_animate_scroll_up_in_shop_dialog`、`fd2_animate_scroll_down_in_shop_dialog` 也被隊伍名單、轉職、復活等城鎮選單呼叫（0x2DFCF、0x2E7E5、0x2EA08、0x30D94、0x31356 等），是各選單共用的清單捲動區，函式名稱的「shop dialog」不對。
- 第 60 張第六批交接（`object2_00053a81`，`8da88353`）：第 4 項加上 `tools/src_ghidra_refine/proto_t2b_state.py`、`proto_wgd_orig.py`、`proto_wgd_sym.py`、`tools/data_emit/data/data_routing.json`、`tools/src_refine/data/src_info*.json` 與 `rebuild_info/records/functions/` 中的舊名 `data_fd2_battle_party_member_count`（→ `data_fd2_battle_runtime_char_count`）、`data_fd2_resource_portrait_cache_total_size`（→ `data_fd2_battle_party_slot_count`）、`data_fd2_chapter_event_or_battle_end_code`（→ `data_fd2_battle_end_code`）（`tools/wgd/snapshot.py`、`tools/fd2_diff/extract_state.py` 已於 `2ccdd10e` 改正）；第 7 項加上 0x53B17 `data_fd2_resource_portrait_cache_id_list_base`、0x53BDF `data_fd2_resource_portrait_cache_count`（快取的是 FDICON.B24 的戰場角色精靈）與 0x53EC4 `data_fd2_battle_spell_aoe_count_and_fx_queue_idx`（也當浮動數字佇列長度，0x1E00A、0x1E1D0）；第 8 項加上 0x53A81、0x53A85、0x53A89、0x53AD1 三張精靈表與肖像緩衝區的位移表（0x16579 dword、0x1664F／0x16C12 讀低 16 位元），它們的 `NAME + *(T *)(NAME + 6 + i * 4)` 讀法在全域改成指標時有與 0x53A4D 相同的 codegen 限制；第 10 項加上 0x53AFB、0x53B17、0x53BE7、0x53BEB 的 plate 仍是舊名或舊說法（套用者回報，不在手動清單內）。
- 第 60 張第六批 B 交接：第 7 項（命名一致性）加上 `fd2_chapter_event_handler_3d__ch26_wode_recruit` 的 wode 依 `assets/proper_nouns.md` 應為 ward（0x35790，`param_fd2_load_dat_resource.md`）；另有一項資料寫法：`src/table/btltab.c` 的 `data_fd2_battle_view_window_width_tiles = 13`、`..._height_tiles = 8` 的初值可以寫成 `BATTLE_VIEW_COLS`、`BATTLE_VIEW_ROWS`（資料 byte 不變，0x12715-0x12724、0x13363-0x13374；`param_fd2_composite_battle_tile_map.md` 交給已 commit 的 `object2_000514ca`），在這裡或以該單位重看處理。
