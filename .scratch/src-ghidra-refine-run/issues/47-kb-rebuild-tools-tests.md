# 47: 知識庫：重建資訊、工具、測試

Status: resolved
Blocked by: 46, 99, 103, 104, 105, 106, 109

## What to build

知識庫翻新第 5 步：逐句核對重建資訊、工具與測試文件，並實際跑過文件上的指令（[規劃票 25](../../src-ghidra-refine/issues/25-kb-renewal-process.md) 第 5 節）。

前置票：[46：知識庫：章節](46-kb-chapters.md)

範圍與單位：

- `rebuild_info/` 不含 `records/`（判斷者紀錄由各自的點名腳本檢查；現有 659 份，不在逐句核對的範圍），28 份約 3,600 行；`tools/` 的文件 47 份 3,950 行；`tests/` 的文件 21 份 1,229 行。分成這三批，一份文件一個 agent。
- **文件上的指令怎麼跑**（三批合計約 133 行指令，約 42 行涉及 DOSBox-X 或建置）：唯讀的指令直接跑；會改 src/、baseline 或進版控檔案的指令在暫存 worktree 跑，跑完確認主線沒有變；會改 Ghidra 並存檔的指令不重跑，以該工具自己的測試（或乾跑模式）通過，加上它最近一次實際執行的 commit 當證據；長時間的完整案例集引用第 37 張的執行紀錄。
- **一次性流程工具**（例如 `tools/src_refine/`、`tools/kb_overhaul/`、`tools/src_ghidra_refine/proto_*`）：由判斷者逐一決定保留並修好、或連同它的 `_index.md` 項目一起刪除；決定與理由寫進核對紀錄。仍被其他工具或文件引用的不能刪。

共同規則：範圍以[第 67 張](67-kb-rollcall-and-compare-tools.md)的範圍清單為準；程式碼區塊中的對話與文字全文、大型資料表由該票的比對工具核對，agent 逐句核對的是人寫的敘述。agent 只回傳摘要，被推翻或刪除的說法寫在核對紀錄，由第 48 張彙整。本票改動別張票已核對的文件時，要重新核對點名列出的失效段落。

## Acceptance criteria

- [x] 以文件為單位用 workflow 平行，預設 6 個 agent；一份文件完成就 commit，續跑跳過已 commit 者（以最多 6 個平行 agent 執行，不是一支 workflow）
- [x] 每份文件切段寫核對紀錄（說法、證據種類與位置、保留／修改／刪除），點名腳本確認每一行都被涵蓋、範圍與文件現況一致、正文引用全部存在而且對得上
- [x] 每一句都對照證據：對的保留、錯的改、過時的刪；找不到證據的刪除，或明確標成推論並附理由
- [x] 重複內容只留正本，其餘改成一句話加連結（正本的歸屬依 spec 故事 95；改成連結的段落在核對紀錄中結論寫「改成連結」，點名檢查連結存在）；專有名詞錯誤寫法與以 0 起算的章號逐處改正
- [ ] 工具與測試文件上的每個指令都實際跑過，需要 DOSBox-X 的照跑；長時間的完整案例集引用實作票 37 的執行紀錄（使用者縮減範圍而取消，沒有以最後一版全部跑過；沒跑的列在 Comments）
- [ ] 跑不起來的由判斷者決定修腳本或修文件（跑過而失敗的都已處理，只剩 `test_dosbox_slots.py` 的一項沒有重跑確認，由使用者縮減範圍而取消）
- [x] 會改變 `FD2.EXE` 的發現都已查證並記進 [`program_fixes.md`](../program_fixes.md)；本票結束時 `FD2.EXE` 與開工時的 baseline 相同

依據：[spec](../spec.md)。

## Comments

- 第 28 張交接：第 1 階段判斷者回報的後續事項列在 [`phase1_followups.tsv`](../phase1_followups.tsv)（`n unit tickets text`），`tickets` 含 47 的 1 則由本票處理。每則都是判斷者讀 asm 時的線索，處理前要依 asm 核對。
- 第 32 張交接（`runtime_char` 設計）：工具與測試的註解仍用舊欄位名：`tools/fd2_play/expect.py`（`dx_current`、`stat4_current`，+0x4C／+0x4E 現在是 `hit`、`evade`）、`tools/program_analysis/realfile_groundtruth/dump_real.py`（`portrait_id`，+0x07 現在是 `form_id`）、`tests/include/minipfix.h`（`status_flags_block`）、`tests/testglob.c`（`sprite_state`）。核對這些文件時一併改成現名。
- 第 60 張第二批交接：`rebuild_info/records/data/_unowned_object1.md`「## 交出的事項」給 `rebuild_info/link/code_coverage.md` 的更新（第 19 列 0x45120 是 `uint[128]`；第 1 列與「遊戲函式中沒有 fixup 的參考」表中已刪除的 6 筆引用）由本票處理。
- 第 36 張交接：逐函式改寫時 agent 發現、屬於知識庫的過時或與 asm 不符的說法列在 [`phase3_kb_followups.tsv`](../phase3_kb_followups.tsv)（`n time unit role text`，由 `python tools/rewrite_run/problems.py kb` 在每次執行結束後接續寫入，說明見 `tools/rewrite_run/problems.md`「problems.py」）。每則所指的文件屬於本票範圍的由本票處理；每則都只是線索，處理前要依 asm 核對。
- 使用者決定（2026-12-25）：範圍內的文件比開票時多（第 67 張的範圍清單現為 278 份、約 19,100 行，增加的多數是 `tests/timing/`、`tests/func_io/` 的測試規格檔），仍然每份文件一個 agent 逐份核對，規格檔也一樣，不合併、不排除。
- 第 39 張交接：核對 `resource_info/` 與 `assets/` 時發現的不符，列在 [`kb39_followups.tsv`](../kb39_followups.tsv)（`n ticket doc text`），`ticket` 是 47 的由本票處理。每則都是線索，處理前要依 asm 核對。
- 使用者決定（2026-12-25）：同意刪除 `tools/kb_overhaul/rebase_row_addr.py`（已沒有用途，而且一執行就會改寫兩份文件），由本票處理，相對應的 `_index.md` 一併更新。
- 第 42 張交接：`rebuild_info/ail/inventory.md`、`rebuild_info/ail/public_api_semantics.md` 各改了一句（SETSOUND 寫的是 `MDI.INI` 與 `DIG.INI`；`AIL_set_sequence_loop_count` 在轉職、復活與復活後的曲子傳 1），`rebuild_info/verification.md` 補上整局差分沒有音效卡時不涵蓋的範圍，`rebuild_info/src_map.md` 的 `fd2_game_main_loop` 移到 ui_menu 一列。其餘沒有核對。
- 第 105 張交接：建置選項由 `-fpi87` 改成 `-fpi`，重建版與原版一樣連入 387 模擬器。依據在 `rebuild_info/original_compiler.md`「浮點選項」；`rebuild_info/link/wlink_settings.md`、`rebuild_info/crt/symbol_inventory.md`、`tools/fd2_build/_index.md` 只更正了與此有關的說法，其餘沒有核對。
- 使用者決定（2026-12-26）：main 改成帶參數與浮點選項的調查各開一張票（第 104、105 張），在本票之前做；整局差分不加音效卡設定，維持 `rebuild_info/verification.md` 寫明的限制。
- 第 43 張交接（工具測試補跑時的三個未做小項，由本票處理或寫明不做的理由）：`tools/frame/test_frame.py` 因目前沒有存下值與重跑值不同的引用而略過的測試，改成直接比對執行前後 Ghidra 的修改狀態；`tools/rewrite_run/plan.py` 的工作包提醒加註函式現名；`hsplit.py` 的 `defined_in` 可能混有磁碟機代號（只影響顯示）。
- 第 99 張交接：`rebuild_info/original_compiler.md`「證據」等節的數字量自 `c7ec6828` 的 src/，不是現況；核對時以那個版本重現，不要拿現在的 src/ 比。`tools/compiler_id/_index.md` 有些說明寫了內部步驟，依 `_index.md` 的規範精簡。
- 第 104 張交接：`tools/program_analysis/build_call_graph.py` 與 `function_audit/build_worklist.py` 的 CRT 名稱集合改了一項（`__FpAbort`），改完沒有執行。核對這兩支時從 Ghidra 取新資料實際執行一次；它們各自抄了一份相同的集合，而且假設 `workspace/` 已有資料，一併處理。
- 使用者決定（2026-12-28）：過程中發現、修正後會改變 `FD2.EXE` 的事項先不修，記進 [`program_fixes.md`](../program_fixes.md)（要記什麼、怎麼記寫在該檔開頭），等第 47、48 張都完成、清單固定後一起開票修正並跑長測試。不改變 `FD2.EXE` 的修正照常在本票做。
- 使用者決定（2026-12-29）：「在這個階段要求工具完全沒有瑕疵已經沒有意義」，本票停止修工具的小瑕疵、補工具測試與審查工具文件。「除了臨時性的一次性工具，其他所有工具都有機會被重複利用，要留下來」，所以工具不再刪除，先前刪掉而仍可使用的也已恢復（`tools/data_emit/rename_global.py`、`tools/data_design/` 的 `fix_off32_purge.py` 與 `consistency.py`、`tools/rsrc_unresolved/analyze.py`、`tools/src_refine/limit_wait.py`、`tools/program_analysis/` 的 `function_audit/`、`jump_table_audit/`、`realfile_groundtruth/` 與 `data_audit/sync_check.py`）。
- 結論：範圍內 313 份文件都有核對紀錄，`kb_rollcall.py check --ticket 47` 全部通過；第 39、42、43、46 張的文件也沒有失效的段落。`FD2.EXE` 與 baseline 相同。會改變 `FD2.EXE` 的發現一項（`src/crt/crt.c` 四個沒有人用的函式），與一項會讓原版結果快取失效的工具修正，都在 `program_fixes.md`。刪除的一次性工具（已壞掉的、已結束流程的派工腳本、被正式工具取代的 `proto_*` 試做腳本）與理由寫在各資料夾的核對紀錄。
- 沒有做完、由使用者縮減範圍而取消的：
  - `test_emu.py`、`test_func_io.py` 整支通過之後，工具又改過，沒有再整支重跑；`test_dosbox_slots.py` 26 項中有 1 項失敗，原因判斷是當時有別的測試在用 DOSBox-X，沒有在獨占時重跑確認。`test_rename.py`、`test_state_snap.py`、`test_blockcov.py`、`test_shared_cache.py` 沒有以最後一版重跑。
  - 8 份計數規格沒有以最後一版的 `timing.py` 重跑：`animate_money_decrement`、`animate_money_increment`、`animate_town_menu_options_spread`、`dialog_pixel_blits`、`dialog_yes_no_prompt_loop`、`party_roster_grid`、`restore_cross_menu_area_from_buffer`、`chapter_24_end`。集中修正票的關卡會用到計數時照常執行。
  - `tools/rewrite_run/queues.md` 沒有經過第二人審查，`tools/dosbox_slots/` 的文件沒有定案；兩者的核對紀錄點名都通過。
- 交給第 48 張的事項寫在該票的 Comments。
