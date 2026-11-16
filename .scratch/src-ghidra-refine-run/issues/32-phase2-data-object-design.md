# 32: 資料物件設計、審核與 Ghidra 型別（workflow）

Status: ready-for-agent
Blocked by: 31

## What to build

以資料物件為單位，在完整的歸類紀錄上設計 struct、enum、常數，另一個 agent 審核；同時處理 Ghidra 的資料標籤與資料定義（[規劃票 10](../../src-ghidra-refine/issues/10-execution-orchestration.md) 第 6 節、[規劃票 24](../../src-ghidra-refine/issues/24-ghidra-data-without-src.md)、[規劃票 08](../../src-ghidra-refine/issues/08-vocabulary-conventions.md)）。

前置票：[31：header 拆分：收尾](31-header-split-contract.md)

## Acceptance criteria

- [ ] 每個資料物件一份設計紀錄，含型別、長度、邊界與 asm 依據、每個 Ghidra 標籤的處置與審核結果；零散標籤另有一份紀錄
- [ ] `runtime_char` +0x3C／+0x4E 等欄位爭議以完整的歸類紀錄裁決；重大翻案給使用者白話摘要
- [ ] header 與 Ghidra 端的 struct、常數、全域註解改成英文；Ghidra 建子系統 category、欄位改小寫底線、套用指定大小的 enum 型別
- [ ] 符合條件的 `fix_off32_` 標籤由腳本刪除；陣列中段標籤、資料定義、沒有名稱的 `DAT_` 由判斷者處置
- [ ] Ghidra 修改排成佇列，同一時間只有一個 agent 改 Ghidra，每次存檔、匯出快照、commit 後才換下一個；沒有 error bookmark
- [ ] 拆 struct 連帶的程式修改讓 FD2.EXE 出現名稱以外的差異時，由判斷者看 asm 找原因，調整寫法回到不變；只有未初始化全域在各自模組內換位、eqcheck `PASS[RELOC]` 的差異屬於 eqcheck 關卡，以 map 列出換位的全域並確認沒有跨符號存取即可；其他確實無法避免的差異才照一般改動過完整關卡並跑完整案例集
- [ ] src/ 現有 125 個 `uint32` 全域逐一由判斷者依 asm 決定寬度與號性；指標全域依解參考的版面決定型別
- [ ] 中斷續跑時快照與 HEAD 不同就重新匯出，不還原
- [ ] 資料點名零缺漏

依據：[spec](../spec.md)。

## Comments

- 來自實作票 09（資料點名的基準與決定）：資料點名是 `tools/data_rollcall/data_rollcall.py`，紀錄格式在 `rebuild_info/records/_index.md` 的 `data/` 與 `exceptions/` 兩節。以第 0 階段的 Ghidra 狀態跑出的基準（11020 筆失敗）：
  - 資料標籤 9123 個（不在指令起點的標籤）：src/ 有同名識別字 391、`fix_off32_` 封閉事實 7892、沒有歸宿 840（含 AIL、CRT、對齊空白、LE 檔頭、orphan、src/ 寫法不同的 `data_fd2_`、指令中段的 `LE_PAGE_n` 等）。另有 3 個 `fix_off32_` 封閉事實在指令起點，檢查 6 一共報 7895 筆，等於規劃票 24 的總數。
  - 使用者決定：標籤是否屬於外部函式庫、對齊空白或 LE 檔頭不是封閉事實，由判斷者在 `data/` 紀錄寫處置 `外部` 並附依據（資料證據清單 `tools/data_evidence/` 列出每個項目被哪些函式引用）。所以這 840 個每個都要有一列紀錄。
  - 沒有名稱的 `DAT_` 位址 5 個（全部只被 CRT、AIL 引用），處置 `取名` 或 `刪除引用`，要 Ghidra 照做後才通過。
  - 沒有 LE fixup 支持的引用 1151 筆（`0x46C` 等 BIOS 資料區、`0x999999xx` 這類誤當位址的立即數、Ghidra 依常數推出的位址），每筆一列 `保留引用` 或 `刪除引用`。指向 `.image` 的 6262 筆引用全部從 fixup site 出發，是載入格式的產物，不在範圍內。
  - 資料定義缺陷 1051 個：`undef` 932（超出 1 byte 預設單元，即規劃票 24 的 932 筆）、`mid` 107、`cross` 10、`long` 2；每個要修正或寫附 asm 理由的例外。
  - 檢查 9：78 個不是封閉事實的直接位址 key，第 1 階段的逐筆歸類完成後就會有紀錄；資料定義修正後，重疊的紀錄要以反引號寫出封閉事實的對象（`rollcall.py --overlap`）。
  - `fix_off32_` 的刪除腳本尚未建立，屬於本票「符合條件的 `fix_off32_` 標籤由腳本刪除」。刪除條件與資料點名的封閉事實判定相同（`data_rollcall.fixup_closed`：名稱、來源 ANALYSIS、位址恰好是一筆 LE fixup），刪除腳本要逐一檢查、不符合的交判斷者。
- 來自實作票 22（型別與全域的對齊基準，數字見第 22 張）：Ghidra 型別要放 `/fd2/<header 檔名主幹>`、欄位小寫底線與 src/ 同名；字串全域在 Ghidra 套 `char[N]`（`string` 型別不算相同）；`consts.h` 的 46 個整數 `#define` 要改成 enum 常數；172 個只有 Ghidra 有的 `data_fd2_` 標籤（多為陣列中段與 src/ 合併成一個陣列的部分）由判斷者處置。`ghidra_align` 不計算 bitfield 與 pack(1) 以外的版面（報 `src-unparsed`）：判斷者若依 ADR 0002 的例外決定用 bitfield，要先擴充 `tools/ghidra_align/` 的版面計算與 Ghidra 的 bitfield 對應，再改 src/。
- 來自 [自我回歸測試的涵蓋對應](../../phase3-test-efficiency/issues/05-self-regression-coverage.md)：`data_fd2_battle_weapon_attack_anim_pattern_ptr_table_21`（0x61955）與 `data_fd2_chapter_cutscene_event_script_ptr_table_106`（0x627D8）在原版只有各自存取函式的一筆讀取（`fd2_get_attack_anim_pattern_for_weapon`、`fd2_get_cutscene_event_script`），沒有寫入；src/ 目前只把指向的內容宣告成 const，表本身不是 const。`tests/table/table.c` 的 `test_weapon_anim_deref`、`test_cutscene_script_deref` 會寫入這兩張表。設計這兩個資料物件時表本身要宣告成 const，這兩個測試要一起改寫成不寫入表（測試不得讓唯讀資料降為可寫）。
- 第 26 張交接：寫法規則在 `rebuild_info/src_conventions.md`。規劃票 08 第 1 節要求 src/ `glyph_blit_state` 的匈牙利式欄位也改成小寫底線，本張設計這個 struct 時一併處理。bitfield 例外的 asm 理由寫在提出它的資料物件紀錄或詞彙補充請求中。
- 第 28 張交接：第 1 階段判斷者回報的後續事項列在 [`phase1_followups.tsv`](../phase1_followups.tsv)（`n unit tickets text`），`tickets` 含 32 的 93 則由本票處理。每則都是判斷者讀 asm 時的線索，處理前要依 asm 核對。其中第 223～225、280、283、284 則是同一個 AI 行為類別（runtime_char +0x34 低 4 bit）的 enum，第 267 則的 +0x26 欄位是睡眠還是麻痺也在這裡決定，再交給第 36 張改註解。
- 第 29 張交接（`phase1_followups.tsv` 第 325 則，已依 asm 核對）：`I:0001d7e4:1` 的 8 寫進框架 −0x10，供 0x1D7F3 的 `IDIV` 以記憶體運算元相除，餘數 EDX 當 0x52024 位元遮罩表（8 項）框架副本的索引；src/ 寫成字面值 `% 8`。這張表與除數 8 的具名方式在本張設計；表是否宣告在 header 由第 30 張決定。
- 第 29 張交接：`consts.h` 原有的常數中，下列在 src/ 沒有任何使用者，數值也有和現行表長不符的，搬到新 header 時照原樣保留，由本張依資料物件決定保留、改值或刪除：`ITEM_TYPE_*`、`ITEM_COUNT`、`ITEM_ID_MAX`、`SPELL_COUNT`、`SPELL_ID_MAX`、`JOB_COUNT`、`JOB_ID_MAX`、`CHARACTER_BASE_COUNT`、`CHARACTER_GROWTH_COUNT`、`ENEMY_DATA_COUNT`、`SPELL_LEARNING_COUNT`、`CHAPTER_COUNT`、`CHAPTER_INTRO_COUNT`、`INVENTORY_SLOT_COUNT`、`CHARFLAG_CANNOT_ACT`、`TEAM_NPC`、`SLOT_EQUIPPED`、`SLOT_EMPTY`、`PORTRAIT_ID_MAX`、`ADDR_*`（7 個）、`*_HANDLER_SLOTS`／`*_ACTION_SLOTS`／`SPELL_DISPATCH_SLOTS`（5 個）。其中 `CHAPTER_INIT_HANDLER_SLOTS` 是 28，而 `data_fd2_chapter_init_handler_table` 宣告 30 項；`SPELL_DISPATCH_SLOTS` 是 36，而 `data_fd2_battle_spell_handler_table` 宣告 28 項。
- 第 30 張交接（第 325 則的 header 歸屬）：`data_fd2_battle_spell_bit_mask_lookup_table`（0x52024）維持 `src/spell/spellsel.c` 的 `static const`，不宣告在 `spell.h`。依據：Ghidra 引用只有 `fd2_grant_spell_to_char` 的 0x1D7B2（取址）與 0x1D7B7（讀），都在同一檔；宣告到 header 就要拿掉 `static`、改變連結屬性，卻沒有跨檔使用者。因此 `I:0001d7e4:1` 等紀錄的 `named_const` target 不能以反引號引用這張表（點名只承認 header 中的識別字），本張設計具名方式時要考慮這點。
- 第 31 張交接：每個 struct 定義後面都有 `ASSERT_OFFSET`／`ASSERT_SIZE`（巨集在 `common.h`，寫法見 `rebuild_info/src_conventions.md`「struct 版面」）。拆 byte 區塊、改欄位名或新增 struct 時，斷言要跟著改，每個新欄位一行，數值取原版版面（Ghidra 的 struct、表格文件、asm 的存取位移），不從 src/ 的宣告抄；改完正式建置即會檢查。`tools/header_split/assert_probe.py` 可重測斷言機制本身。
- 第 31 張交接：header 只要新增識別字（型別、斷言、enum 常數），同一模組內的未初始化全域就可能換位（實測多一個無關 typedef 就換位 11 個），FD2.EXE 不可能逐 byte 不變，所以驗收條件把這類差異歸到 eqcheck 關卡（`rebuild_info/verification.md` 關卡表）。確認方式同第 30、31 張：比對改動前後的 wlink map 列出換位的全域，跑 `tools/oob_index_audit`，逐一檢查換位全域中被取址或轉型存取的地方都在該全域自己的範圍內（`rebuild_info/equivalence/rules.md`「相鄰性不變式」）。
- 工具與試跑（進行中）：
  - 派工工具在 `tools/data_design/`（做法見它的 `_index.md`）；資料點名加了檢查 10，設計紀錄要有審核兩行與 `## 紀錄對應` 表（每筆紀錄的 src/ 寫法，第 33 張轉錄的依據；格式見 `rebuild_info/records/_index.md`）。單位清單在 [`data_units.tsv`](../data_units.tsv)，由編排者依證據排出，種子只決定候選、不決定歸屬。
  - `fix_off32_` 封閉事實 7895 個已由 `tools/data_design/fix_off32_purge.py` 逐一檢查後刪除（b7443008）。
  - 試跑 3 個單位全部 commit：`runtime_char`（bc79f2c7，eqcheck PASS[RELOC]）、`data_fd2_battle_spell_bit_mask_lookup_table`（cabf1299，PASS[RELOC]，第 325 則：表改為外部連結並宣告在 `spell.h`，除數 8 保留字面）、`consts_bgm_track`（9934f909，identical）。三個都在第一輪審核通過。第 223～225、267、280、283、284、314、339、370 則已在 `runtime_char` 紀錄中下結論；+0x3C 是經驗值、+0x4E 是迴避。
  - 試跑量測：9 個 agent、約 43 分鐘；workflow 回報子 agent 合計約 160 萬 token。輸出 token：`runtime_char` 設計 27 萬、審核 4.2 萬、套用 11.3 萬；位元遮罩表合計約 4 萬；樂曲編號合計約 8.1 萬。套用排單一佇列，每個單位至少建置兩次加點名與快照，是全面開跑時的瓶頸。
  - 全面開跑前要做：排出完整的單位清單；把第 32 張其餘 82 則後續事項分派到單位；試跑回報要建單位的事項：(1) `runtime_char` 退回的 104 筆需要的常數群組：角色編號（含 0x20～0x43 轉職形態）、種族、職業、FDTXT 文字頁基底、經驗與等級規則、狀態效果規則、轉職資料、道具使用效果代碼、必殺技傷害倍率、目標候選緩衝區大小 100、HP 條幾何、FIGANI 資源編號、第 16 章 hp_max 門檻、傳送術 MP 消耗（位址見各列的說明）；(2) `data_fd2_shared_menu_party_roster_buffer_ptr`（0x53BF7）與 `data_fd2_dialog_current_speaker_char_ptr`（0x53C1B）的解參考都是 `runtime_char` 版面，所在單位要依 asm 決定是否改成 `runtime_char *`；(3) 0x53A55 指向的格事件表每筆 3 byte、格式與 `runtime_char.drop` 相同（0x13CC5～0x13CD6、0x13A7F～0x13A83），設計時考慮共用 `drop_record`。
- 工具 review 已完成並修正（Standards 與 Spec 兩軸，修正後再由獨立 reviewer 檢查一次）。決定與結論：
  - Ghidra 經 MCP 的修改沒有 undo 可用，`close_program` 會跳出擋住 GUI 的對話框，所以 Ghidra 無法自動還原。套用者放棄時逐項改回，`apply.py begin`／`reset` 以快照加上 reference／equate 指紋（`GhidraState.java`，快照不含這兩者）驗證 Ghidra 等於 HEAD；不等時 workflow 停下，交編排者處理。
  - 驗收條件「125 個 `uint32` 全域」以資料點名檢查 11 點名。封閉清單是第 2 階段工具之前（`1c1b8713`）`src/*.c` 中檔案範圍的 `uint32` 物件，共 118 個（另 2 個是 AIL 的 vendor 全域）。125 是規劃當時的數字；設計紀錄以「## 全域型別」表記錄每個全域的型別。
  - 退回（`-`）的紀錄由編排者逐筆指派給應屬的單位，寫成 `.scratch/src-ghidra-refine-run/data_unit_keys/<單位>.tsv`；`consistency.py` 點名每筆最後由被指派的單位認領。
  - 重大翻案與交出的事項寫在設計紀錄的「## 重大翻案」「## 交出的事項」兩節，不只放在 workflow 的回傳值；workflow 中斷時不會遺失。
  - 套用遇到無法避免的程式碼或資料差異時，workflow 不放棄該單位，而是列在 `full_gate`，由編排者照一般改動過完整關卡。
- review 與一致性檢查（使用者決定）：
  - 全面開跑前先以 code-review 檢查工具（`tools/data_design/` 與資料點名檢查 10，1c1b8713..2f7a7d1c），修正後才開跑；工具一旦有錯會擴散到全部單位。票完成時不再對整張票的 diff 做通用 code-review：逐單位已有讀 asm 的獨立審核與機械關卡，通用 review 無法重新判斷欄位意義。
  - 每批結束做一次跨單位一致性檢查，分兩層，避免單一 agent 讀全部紀錄：第一層由腳本抽出詞彙索引（名稱、值、enum、header、單位）並列出可疑項目（同名重複定義、同值不同名、退回 `-` 的紀錄沒被它指名的物件認領、命名格式不合規範），只產證據，其中「退回的紀錄被指名物件認領」是封閉的事實比對，做成點名檢查；第二層每個可疑群組派一個判斷者，只讀該組紀錄與 asm 裁決，需要改的回到該單位重看。每批只比對新增的詞彙與已 commit 的索引；收尾時最後一次檢查零待處理。
