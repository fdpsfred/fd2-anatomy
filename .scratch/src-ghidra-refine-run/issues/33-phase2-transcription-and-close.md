# 33: 中性寫法轉錄與第 2 階段收尾

Status: ready-for-agent
Blocked by: 60, 73, 74, 75

## What to build

把第 1 階段紀錄的中性寫法轉錄成正式名稱，並確認第 2 階段完成條件全部滿足（[規劃票 10](../../src-ghidra-refine/issues/10-execution-orchestration.md) 第 6 節）。

前置票：[60：資料物件設計全量（workflow）](60-phase2-design-all-units.md)；第 2 階段的收尾要在 [73](73-phase2-full-gate-data-changes.md)、[74](74-phase2-leftover-ghidra-and-tool-data.md)、[75](75-phase2-stale-tool-tests.md) 之後做，因為完成條件的資料點名與 Ghidra 對齊靠的工具測試（75）、以及 Ghidra 與資料的最後改動（74、73）都會影響收尾檢查的結果。

## Acceptance criteria

- [ ] 轉錄腳本只轉錄判斷者已做的決定，不做判斷；轉錄後點名（含 `target` 識別字檢查）零錯誤
- [ ] 以第 32 張加的點名選項（每筆 `named_const` 的 `target` 整筆都是反引號內的 src/ 寫法）跑點名零錯誤；轉錄的寫入部分沿用第 32 張的轉錄乾跑，兩者對同一筆紀錄的結果相同
- [ ] 英文檢查加上範圍選項並附測試（範圍的定義見 Comments「第 23 張交接」）
- [ ] 第 2 階段六項完成條件全部滿足：每個資料物件都已設計並審核；header 已拆分、斷言能編譯；轉錄完成、點名零錯誤；Ghidra 型別已建立並套用、沒有 error bookmark、已存檔並匯出快照；英文檢查（header 與資料）零待處理；資料點名零缺漏
- [ ] 工具與測試放在 `tools/` 下的工作資料夾，中間產物寫到 `workspace/` 下的對應資料夾；不假設暫存區已有任何資料
- [ ] 通過自己的測試與嚴格 review，對應的 `_index.md` 與文件已更新

依據：[spec](../spec.md)。

## Comments

- 來自實作票 08（`target` 識別字檢查的寫法）：點名腳本把 `target` 中以反引號標出的部分當成 src/ 寫法，只檢查其中的識別字存在於 src/ 的 header（C 關鍵字與 `offsetof` 除外）；反引號外的文字是中性寫法，不檢查。轉錄腳本要把正式名稱寫在反引號內，檢查才會涵蓋；要求整筆都已轉成 src/ 寫法的點名選項列在本票的驗收條件。
- 第 23 張交接：英文檢查是 `python tools/english_check/english_check.py`（規則與輸出見 `tools/english_check/_index.md`），目前只輸出全 repo 的結果，沒有依範圍篩選。本票的完成條件「英文檢查（header 與資料）零待處理」要先定義範圍：src/ 依 `segments.tsv` 的 `where`（header 檔案與資料定義所在的檔案行）、Ghidra 依 `kind` 與 `where`（型別、欄位、enum、`data_fd2_` 資料位址上的註解與名稱）；需要時在 `tools/english_check/` 加上範圍選項並附測試。
- 第 32 張交接（轉錄乾跑 `tools/data_design/transcribe.py` 與點名選項 `rollcall.py --transcribed`，做法見 `tools/data_design/_index.md`「transcribe.py」）。乾跑的定義是「無法轉錄的列」加上「轉錄後的副本跑點名比轉錄前多出的失敗」，寫入部分要沿用同一套規則。留給本票決定或處理的事：
  - 與直接位址封閉事實重疊的紀錄，轉錄後的寫法必須仍含封閉事實的對象名稱，否則乾跑失敗。HEAD 目前沒有重疊紀錄；將來 src/ 不以該名稱書寫時（處置是 `對應` 的字串常值、`static` 名稱），要決定改寫法、改 Ghidra 標籤名，還是調整 `--overlap` 的規則。
  - 整筆取代會丟掉原本的中性描述（例如「陣列第 EBX 筆」）。要不要把舊 `target` 併入 `note`，在寫入前決定；乾跑輸出的 `transcribed.tsv` 有 `old` 欄可用。
  - 轉錄後 `struct_field` 等類別 `target` 中的識別字，點名本身不檢查（檢查 4 只看 `named_const`），只靠資料點名檢查 10；要不要讓 `--transcribed` 檢查所有整筆反引號的 `target`。
  - 乾跑要求寫法只含可列印 ASCII，比資料點名檢查 10 嚴；字串或字元常值目前不能當 `named_const` 的寫法（引號內的字被當成識別字）。需要時檢查 4 與檢查 10 一起改。
  - HEAD 的點名（`python tools/rollcall/rollcall.py`）目前有 37 筆檢查 4 失敗：`runtime_char` 套用時改了欄位名，還沒被任何單位認領的 `named_const` 紀錄的 `target` 仍以反引號寫著舊名（`combat_aux_block`、`sprite_state`、`dx_current`、`stat4_current`、`archetype_flag`）。這些紀錄被認領並轉錄後才會消失；每個改名的單位 commit 後都可能再增加。本票收尾時點名必須回到零失敗。
  - `tools/rollcall/test_rollcall.py` 有 60 個測試失敗，原因是上一項（凡是斷言「沒有其他失敗」的測試都連帶失敗），另有兩個測試的前提在第 1 階段完成後已不成立（`test_stack_copy_scope_follows_the_function_judgments`、`test_complete_classify_names_the_missing_functions` 假設還有沒寫完紀錄的函式），要改寫成不依賴現況的寫法。新增的 4 個 `test_transcribed_*` 通過。
- 第 60 張第二批交接：`rebuild_info/records/classify/` 中 `target` 寫著舊名 `data_fd2_large_game_state_buffer_ptr`（0x53A49，已改名 `data_fd2_graphics_work_area_ptr`）而不是 `object2_00053a49` 候選的紀錄：S:0001cbc2:R（stack_param，以反引號寫舊名）與 S:000179f9:W（local_var，沒有反引號）。它們不會被轉錄（沒有資料物件認領），轉錄時要另外把舊名改成新名；同類的「target 引用的識別字已被第 2 階段改名」的紀錄由轉錄前的點名找出。
- 第 60 張第五批交接：`rebuild_info/records/data/params_anim_anidec.md`「## 交出的事項」第二則：`rebuild_info/records/classify/` 七個函式的 8 筆紀錄（逐筆列在該則）的說明仍以反引號引用 ANI 解碼器兩個全域的舊名 `data_fd2_animation_ani_decoder_target_width`、`data_fd2_animation_ani_decoder_src_buf`（已由 `object2_00052539` 改名為 `..._target_size`、`..._palette_buf`），轉錄時要一起改成新名。
- 第 60 張第六批交接：`object2_00053a81`（`8da88353`）改名三個全域，`rebuild_info/records/classify/` 的說明文字中的舊名 `data_fd2_battle_party_member_count`、`data_fd2_resource_portrait_cache_total_size`、`data_fd2_chapter_event_or_battle_end_code` 轉錄時改成 `data_fd2_battle_runtime_char_count`、`data_fd2_battle_party_slot_count`、`data_fd2_battle_end_code`。
- 第 60 張結案交接（英文檢查的現況，2026-11-28 `python tools/english_check/english_check.py` 全 repo 的結果；本票定範圍後以範圍內的結果為準）：屬於 header 與資料的待處理段落都是遊戲名詞，沒有在 `assets/proper_nouns.md` 中整段相符，要由判斷者逐段決定改寫成英文或提補充請求把名詞加進對照表：(1) src/ 的 header 6 段：`src/include/ui_menu.h` 第 24～28 行 `enum town_menu_option` 成員註解的「酒店」「武器店」「出口」「道具店」「教會」，`src/include/table.h` 第 94 行 `ITEM_TYPE_SPECIAL` 註解的「the usable 眼 items」（「眼」單獨一字，不是對照表中的完整道具名）；(2) Ghidra 資料位址的 PRE 註解 24 段：0x5018D（力量魔法、防禦魔法、補做）、0x50195（補做）、0x5029E（轉職）、0x52549（必殺技）、0x52604 與 0x52618（全形引號「」）、0x619FD（最大傷害、命中率、攻擊距離、直線、攻擊範圍、消耗法力、作用對象、敵方、己方、最大傷害）、0x61AF9（友方士兵）、0x626B3（物理職、麻痹術、法師輔助）；(3) Ghidra 資料位址的 PLATE 3 段：0x520E4（武者凱麗）、0x52549（必殺技）、0x526A7（轉職）。其餘待處理（src/ 的 172 段與 Ghidra 2264 段 PLATE）在 `.c` 檔的函式註解與函式 plate，屬於第 3 階段逐函式改寫。
- 第 74 張交接（第 4、10 項，紀錄中的舊名）：第 2 階段改名的全域、欄位與型別，在 `rebuild_info/records/classify/` 的說明欄（`target` 以外）與 `rebuild_info/records/functions/` 的內文仍是舊名（例如 `data_fd2_battle_anim_phase`、`data_fd2_battle_party_member_count`、`data_fd2_large_game_state_buffer_ptr` 等；第 74 張只以其中 9 個全域舊名搜尋，就有一百多個 classify 檔與 17 個 functions 檔）。本票轉錄時一併改成新名。舊名與新名的對應是封閉事實：同一位址的標籤在 `UINT32_BASE`（`1c1b8713`）與 HEAD 兩份快照 `ghidra_snapshot/labels.txt` 中名稱不同者，欄位改名取兩份 `data_types.txt` 同一 struct 同一位移的欄位名；對應表由腳本即時算出，不手抄。說明中刻意提到舊名的句子（例如「舊名 X 已改成 Y」）由判斷者逐筆決定是否保留。
