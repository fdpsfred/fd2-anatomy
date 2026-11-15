# 28: 第 1 階段：全集逐筆歸類（workflow）

Status: ready-for-agent
Blocked by: 01, 02, 03, 04, 05, 06, 07, 08, 09, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27

## What to build

判斷者依呼叫圖由葉往根，逐筆以中性寫法歸類全集中封閉事實以外的每個 key，並寫下函式層級判斷；只讀 Ghidra，不改 src/ 與 Ghidra（[規劃票 10](../../src-ghidra-refine/issues/10-execution-orchestration.md) 第 5 節、ADR 0003）。

前置票：[01：Ghidra 文字快照工具與基準快照](01-ghidra-snapshot.md)、[02：舊資料整理與存檔改章號](02-legacy-cleanup-and-save-names.md)、[03：全集列舉](03-universe-enumeration.md)、[04：涵蓋率檢查](04-code-coverage-check.md)、[05：框架位移](05-frame-offsets.md)、[06：立即數與位址來源證據](06-immediate-and-address-evidence.md)、[07：證據工作清單](07-evidence-worklist.md)、[08：判斷者紀錄格式與點名腳本](08-judge-records-and-rollcall.md)、[09：資料證據清單與資料點名](09-data-evidence-and-rollcall.md)、[10：整局差分：送鍵 TSR 與對稱比對](10-wgd-key-injection-and-compare.md)、[11：整局差分：戰場隨機巨集、涵蓋率版建置與案例挑選](11-wgd-battle-macros-and-case-selection.md)、[12：整局差分：城鎮到戰場（CH02～CH30）](12-wgd-town-to-battle.md)、[13：整局差分：CH01 新遊戲路徑](13-wgd-ch01-new-game.md)、[14：整局差分：城鎮選單巨集與陣亡衍生存檔](14-wgd-town-menu-macro.md)、[15：函式級模擬差分](15-function-emulation-differential.md)、[16：逐次呼叫計數與計時快照](16-per-call-instruction-count.md)、[17：組語逐條比對：正式化與建置整合](17-asm-align-gate.md)、[18：組語逐條比對：已知限制之一（本體版面與符號）](18-asm-align-limits-layout.md)、[19：組語逐條比對：已知限制之二（控制流）](19-asm-align-limits-flow.md)、[20：手寫組語 C 版的輸入輸出差分](20-portable-c-io-differential.md)、[21：Ghidra 對齊比對：函式](21-ghidra-align-functions.md)、[22：Ghidra 對齊比對：型別與全域](22-ghidra-align-types.md)、[23：英文檢查腳本](23-english-check.md)、[24：專有名詞錯誤寫法的出現位置腳本](24-proper-noun-occurrences.md)、[25：驗證關卡表與等價規則改寫](25-verification-docs.md)、[26：寫法慣例寫成正式規則](26-writing-conventions-doc.md)、[27：手寫組語建置巨集改成 FD2_PORTABLE_C](27-portable-c-build-macro.md)

## Acceptance criteria

- [ ] 以 workflow 派工，callee 全部 commit 後才派 caller，預設 6 個 agent、開跑時可調；每完成一個函式（或一組）就 commit 並印 n／N，續跑跳過已 commit 者；Ghidra 卡死依 CLAUDE.md 自動重啟
- [ ] 遞迴圈、帶框架被進入的片段與其進入者、ANI 解碼各自併組；共用結尾依點名結果決定是否併組
- [ ] 只以位址傳給 callee 的堆疊實體，擁有者與 callee 兩邊都依規定記錄
- [ ] 點名零缺漏：每筆非封閉事實都有紀錄、每個函式都有函式層級判斷、取堆疊位址的指令都被引用
- [ ] 重新匯出的 Ghidra 快照與基準快照逐 byte 相同

依據：[spec](../spec.md)。

## Comments

- 來自實作票 08（點名與共用結尾）：紀錄寫在 `rebuild_info/records/classify/<函式>.tsv` 與 `functions/<函式>.md`，格式見 `rebuild_info/records/_index.md`；完成條件是 `python tools/rollcall/rollcall.py --complete classify,functions` 零失敗（含堆疊位址複製都被引用；依據要以單一位址寫出該指令，範圍不算）。每個單位完成時可以不帶 `--complete` 跑一次，只檢查已寫的紀錄。共用結尾 0x10B46、0x1317D 經點名確認只有封閉事實，依規劃票 10 第 2 節自成一單位，不併組。點名報告另列出全部被其他函式跳進中段的位置（實作票 08 時是 119 個，其中 40 個有待判斷的 key，例如 `fd2_walk_step_right` 跳進 `fd2_walk_step_left` 的 0x1314F）。使用者決定這些位置照同一規則併組：派工前跑一次點名，`shared_tails.tsv` 中 `only_closed_facts` 為 `no` 的每一列，把擁有者與全部進入者以一個 `--group` 傳給 `tools/worklist/worklist.py`。實作票 08 時的量測：加上這 40 組後 worklist 全部檢查通過，處理單位 588 → 517、層數仍是 24，但 0x10056（`fd2_load_save_and_init_engine` 的致命錯誤出口，底層載入函式跳進來，有待判斷的 `I:0001005e:0`）把上層與底層函式連成一個環，形成 32 個函式的單位（第 8 層），由一個 agent 處理時要預留足夠的工作量。
- 進度（實作中）：
  - 派工工具在 `tools/classify_run/`（`plan.py` 產生單位與已完成清單、`classify.wf.js` 排程派工、`unit.py` 給判斷者的 todo／check／commit／done），做法與測試見它的 `_index.md`。`plan.py` 依點名結果把 40 處有待判斷 key 的共用尾段併組，單位 517 個、24 層。
  - 已 commit 7 個單位：`fd2_debug_print_ans_and_length`（實作票 08 的紀錄，以空 commit 加 `Classify-Unit` trailer 列為完成）與試跑的 6 個葉單位 `fd2_check_char_is_dead`、`fd2_check_char_status_immunity`、`fd2_blit_sprite_raw_with_header`、`fd2_tile_blit_24x24_passthrough`、`fd2_tile_blit_24x24_with_remap_table`、`fd2_rle_blit_sprite`（119 筆紀錄、待決 0）。
  - 試跑量測：判斷者每筆紀錄的輸出約 1.3k token（含思考），每個單位另有約 14 萬 token 的 cache 寫入；外推全集輸出約 2,000～2,600 萬 token、牆鐘 9～15 小時。使用者決定照這個做法全面展開。
  - 試跑發現不同判斷者對同類的值用了不同類別（24×24 圖塊的 0x18 一個歸 `named_const`、一個歸 `plain_value`；測試 bit 的 `SHL 1` 一個歸 `plain_value`、一個歸 `flag_value`），原因是類別沒有書面定義。使用者決定依規劃票 02、12、14、16 與試做紀錄的用法，把每個類別的定義寫進 `rebuild_info/records/_index.md`（布林歸 `flag_value`、等於陣列或結構長度的數歸 `named_const`、沒有元素意義的整段搬移歸 `block_range`），判斷者提示已指向定義。
  - 已 commit 的 7 個單位（含 `fd2_debug_print_ans_and_length`）以 `classify.wf.js` 的 `redo` 依類別定義重看完成。重看時三個同族 RLE 單位對「以移位測試位元或取出欄位的移位數」與「由命令 byte 算出的區塊長度」仍各寫各的，於是把兩者寫進定義（移位數歸 `plain_value`、遮罩意義寫在 note；長度不是 `len=` 的兩種形式時 `range` 留空、note 寫算式），`fd2_tile_blit_24x24_passthrough` 依新定義再重看一次，三個單位的同類 key 歸類一致。判斷者回報的 src/ 問題已交給第 36 張。
  - 全面展開完成：517 個單位都已 commit，19,897 筆紀錄、待決 0 筆，沒有放棄或未派的單位，Ghidra 沒有重啟；`rollcall.py --complete classify,functions` 零失敗；重新匯出的 Ghidra 快照與 HEAD 逐 byte 相同（以不經 git 換行過濾的 hash 逐檔比對）。
  - 判斷者回報 588 則後續事項，逐則分派：572 則交給其他票，列在 [`phase1_followups.tsv`](../phase1_followups.tsv)，各票的 Comments 已註明（29：1、32：92、36：485、39：8、42：33、43：29、47：1）；其餘屬於本票，處理如下。
  - 本票的處置：
    - 相依缺口：`tools/worklist/` 只以 `CALL` 所在本體的函式當 caller，走訪跳進別人共用尾段後遇到的 `CALL` 不成為走訪者的相依，`fd2_show_chapter_intro_text_dialog_mode_3`、`fd2_chapter_event_handler_14__ch6_dialog`、`fd2_chapter_event_handler_22__ch10_boss_defeat` 因此比 callee `fd2_display_dialog_scene` 所在的單位先 commit。已加上 `entered-call`／`entered-indirect` 邊（162 條，單位組成不變），以新的相依對照實際 commit 順序，違反的正好是這 3 個單位，重看它們。
    - 參數編號：`param:<函式>#<位置>` 從 0 起算，跳進尾段時尾段的 PUSH 也已算在內，工具沒有錯；判斷者回報的「少算 1」都是把它當成從 1 起算。已寫進 `tools/evidence/_index.md` 與判斷者提示。紀錄中 note 寫的參數序號與證據不符的有 124 筆（68 個函式），交給判斷者逐筆依 asm 核對。
    - 手寫組語：原版帶堆疊探測的函式中 32 位元暫存器間的 `MOV` 全部編成 `89`（1,262 次）、`ADD` 全部編成 `01`（977 次），`8B`／`03` 形式只出現在沒有堆疊探測的函式；已寫進 `GLOSSARY.md`「手寫組語函式」。用了這種編碼卻判為「否」的 11 個表格存取函式依定義重判。
    - 跨紀錄不一致與單筆錯誤，交給判斷者依 asm 重看：傳送光圈半徑 0xB（`fd2_animate_warp_in_expand`）、`data_fd2_battle_anim_phase` 寫 0（`fd2_chapter_24_end`）、`fd2_animate_status_effect_overlay_flicker` 第 2 個參數的意義、`data_fd2_chapter_current_chapter_id` 的起算（`fd2_run_recruitment_or_branch_screen`）、角色 0xE 的名稱（`fd2_chapter_12_post_action`）、0xA951F 的欄號（`fd2_roll_stat_gain_and_show_message`）、`fd2_fill_screen_rect_with_byte` 時序敏感的依據、`fd2_chapter_event_handler_0e__ch5_dialog_with_state` 的參數序號 note。
    - 不需修改：`fd2_animate_warp_portal_open_at`、`fd2_display_dialog_scene`、`fd2_composite_battle_frame_zero` 的函式層級判斷都存在（回報時對方單位還沒 commit）；立即數主體的 `near` 與延伸路徑本來就是文件註明的近似證據，相關紀錄已依 asm 寫對；同一段 fixup 裡相鄰兩張表互為間接呼叫候選是 `tools/worklist/_index.md` 註明的保守證據；判斷者共用暫存檔的問題，點名保證每個 key 屬於自己的函式、恰好一筆，所以混入的列不會通過，提示已改成每個單位用自己的 `workspace/classify_run/tmp/<單位>/`。
    - `classify.wf.js` 加 `focus` 參數，讓重看單位只看指定事項。上述 84 個單位以 `redo` 加 `focus` 重看。
  - 接續步驟：重看完成後再跑一次 `rollcall.py --complete classify,functions` 到零失敗、重新匯出 Ghidra 快照確認逐 byte 相同，重看回報的後續事項依同樣方式分派，然後勾選驗收條件。

