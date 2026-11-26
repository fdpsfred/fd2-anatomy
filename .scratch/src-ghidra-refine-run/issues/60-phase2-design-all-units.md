# 60: 資料物件設計全量（workflow）

Status: ready-for-agent
Blocked by: 32, 57

## What to build

以[第 32 張](32-phase2-data-object-design.md)補強後的工具與它定下的單位清單，把全部資料物件設計、審核並套用完（[規劃票 10](../../src-ghidra-refine/issues/10-execution-orchestration.md) 第 6 節、[規劃票 24](../../src-ghidra-refine/issues/24-ghidra-data-without-src.md)、[規劃票 08](../../src-ghidra-refine/issues/08-vocabulary-conventions.md)）。第 32 張的 Comments 是本票的背景（各前置票的交接、試跑結果、工具 review 的決定），開工前先讀。

前置票：[32：第 2 階段工具補強與試批](32-phase2-data-object-design.md)、[57：單元測試對齊原版組語與正式建置](57-unit-tests-original-values-and-flags.md)（它先把寫入兩張指標表的測試改掉，本票才能把那兩張表宣告成 const）

開工條件：第 32 張的試批量測與全量推算已交使用者看過，使用者同意以 workflow 開跑。

做法：

- **批次**：照 `tools/data_design/_index.md`「每一批的流程」。第一批是其餘的基礎詞彙單位與只靠 key 清單的常數群組單位（角色編號、種族、職業等），一次一個；之後每批 20 個單位以內，設計與審核同時最多 6 個。
- **每批結束**：重大翻案給使用者白話摘要；交出的事項由腳本依單位名稱分派，只有 `new:` 的提議由編排者決定；跑一致性檢查，可疑群組以第二層判斷者裁決；記下這批的 token 與時間。
- **偏離推算時停下**：某一批的每單位平均 token 或套用時間超過第 32 張推算的 2 倍時，不開下一批，把數字與原因寫進 Comments 交使用者。
- **編排者不經手逐筆清單**：agent 只回傳摘要，細節在紀錄檔；編排者每批讀的是各紀錄的「重大翻案」「交出的事項」兩節與腳本的報告。

## Acceptance criteria

- [ ] 每個資料物件一份設計紀錄，含型別、長度、邊界與 asm 依據、每個 Ghidra 標籤的處置與審核結果；零散標籤在 `_unowned_*` 紀錄
- [ ] `runtime_char` +0x3C／+0x4E 等欄位爭議已以完整的歸類紀錄裁決（第 32 張試跑已完成）；全部重大翻案都給過使用者白話摘要
- [ ] header 與 Ghidra 端的 struct、常數、全域註解改成英文；Ghidra 建子系統 category、欄位改小寫底線、套用指定大小的 enum 型別
- [ ] 陣列中段標籤、資料定義、沒有名稱的 `DAT_`、沒有 fixup 支持的引用都由判斷者處置
- [ ] Ghidra 修改排成佇列，同一時間只有一個單位在套用，每次存檔、匯出快照、commit 後才換下一個；沒有 error bookmark
- [ ] 拆 struct 連帶的程式修改讓 FD2.EXE 出現名稱以外的差異時，由判斷者看 asm 找原因，調整寫法回到不變；只有未初始化全域在各自模組內換位、eqcheck `PASS[RELOC]` 的差異屬於 eqcheck 關卡，以 map 列出換位的全域並確認沒有跨符號存取即可；其他確實無法避免的差異才照一般改動過完整關卡並跑完整案例集
- [ ] 第 2 階段開始前 src/ 的 118 個 `uint32` 全域逐一由判斷者依 asm 決定寬度與號性（資料點名檢查 11）；指標全域依解參考的版面決定型別
- [ ] `data_fd2_battle_weapon_attack_anim_pattern_ptr_table_21` 與 `data_fd2_chapter_cutscene_event_script_ptr_table_106` 的表本身宣告成 const
- [ ] 中斷續跑時快照與 HEAD 不同就重新匯出，不還原
- [ ] `python tools/data_rollcall/data_rollcall.py --complete` 零失敗；`consistency.py` exit 0
- [ ] 以第 32 張加的轉錄乾跑（`## 紀錄對應` 能把每筆必要紀錄的 `target` 整筆轉成 src/ 寫法）對全部紀錄檢查，零缺漏；決定保留字面值的寫法被接受
- [ ] 每批的 token、時間與單位數記在 Comments

依據：[spec](../spec.md)。

## Comments
- 第 32 張交接（試批的結果，量測表與推算見第 32 張最後一則 Comments；使用者是否同意全量開跑尚未記錄）：(1) 一次執行中審核 3 輪沒過的單位會被放棄，紀錄檔留在工作目錄；把 `failed` 的最後意見原文放進下一次執行讓設計者接續即可（已 commit 的單位用 `redo`，未 commit 的單位重跑時設計者會自己讀紀錄檔）。(2) 一致性檢查的 `value_names` 群組在「常數的意義取決於同一個呼叫的另一個參數」時會整批出現而全部裁決為 `consistent`（音效索引 10 組、約 78 萬 token）；全量時這類群組先看設計紀錄是否已寫明劃分原則，再決定要不要逐組派判斷者。(3) 套用者偏離套用清單而關卡通過的寫法調整（`(int)`、`(uint32)` 轉型）列在 workflow 回傳的 `message`，每批結束時要讀。(4) `glyph_blit_state` 單位已有 12 筆由 `object3_00060000` 退回的 key，`gfx.h` 的 7 個匈牙利式欄位由它處理。
- 使用者同意全量開跑（2026-11-25）：看過第 32 張的試批量測表與全量推算（約 1.4～2.0 億子 agent token、workflow 執行 20～25 小時、手動 Ghidra 修改 300～400 項）後回答「第一項同意」。`glyph_blit_state` 隨本票處理，不單獨先跑；它 commit 後第 32 張的 `consistency.py` 條件才達成。本票仍要等前置的第 57 張完成才開工。
- 開工前的狀態（2026-11-25，第 32 張的 session 留下的）：前置的第 32、57 張都已 `resolved`。本票的單位中已有兩個 commit：`base_screen_buffer`（`f1280201`，identical）與 `glyph_blit_state`（`1ac3cf21`，identical）；這兩個之後 `assign_releases.py --write`、`plan.py`、`consistency.py`（exit 0）都已跑過。還沒做的：`base_screen_buffer` 紀錄的「## 重大翻案」「## 交出的事項」還沒讀、還沒給使用者摘要與分派，本票開工時先處理。其餘基礎詞彙單位（`base_work_area_geometry`、`base_composite_area`、`base_bios_tick`、`base_save_file`）與 14 個 `consts_*` 單位都還沒開始。使用者要求每張票用新的 session 實作：本票在自己的 session 進行，不在別張票的 session 接續。
- 開工（2026-11-25）：Ghidra、DOSBox-X、Watcom 都可用，Ghidra 沒有 error bookmark。`base_screen_buffer` 的重大翻案（ANI 解碼器第一個設定值是每個區塊輸出的 byte 數，不是寬度）已給使用者摘要；它交給逐函式改寫的事項寫進第 36 張，交給其他單位的留在紀錄由該單位的設計者讀取。第一批（其餘 4 個基礎詞彙單位與 14 個 `consts_*` 單位，`concurrency` 1、`limit` 18）以 workflow 執行中：task ID `welea3kp0`、run ID `wf_ef9593f5-972`（判斷是否還在跑要用 `TaskOutput(block:false)`）。
- 第一批結束（2026-11-26）：18 個單位（4 個基礎詞彙、14 個 `consts_*`），17 個 commit、全部 identical、手動 Ghidra 項目 0、沒有 error bookmark；`consts_figani_resource` 3 輪審核沒過（最後 3 項意見都是說明文字與 asm 不符，欄位歸屬沒有爭議），紀錄檔留在工作目錄，下一批以新增的 `carry` 參數把最後的意見交給設計者接續。
  - 量測：75 個 agent、子 agent token 合計 997 萬（每單位平均 55 萬，第 32 張對小單位的推算是 45 萬，沒有超過 2 倍）、workflow 執行 3 小時 32 分；套用 17 次平均 208 秒（177～425 秒，推算是 5.6 分鐘）；設計 29 次合計 6,571 秒、審核 29 次合計 4,488 秒。審核輪數：1 輪通過 9 個、2 輪 5 個、3 輪 3 個（`base_work_area_geometry`、`consts_fdtxt_page` 通過，`consts_figani_resource` 沒過）。
  - 工具：`design.wf.js` 加 `carry` 參數（未 commit 而審核輪數用完的單位，設計者從最後的意見接續）與測試；`tools/timing/test_timing.py`、`tools/src_refine/data/src_info.json` 刪掉已不存在的 `BIOS_TICK_COUNT`。
  - 套用者偏離清單：`base_work_area_geometry` 的七個 24×24 圖塊繪製函式，`for (row = 0x18; ...)` 照清單寫成 `TILE_SIZE` 時每個函式多 7 byte，寫成 `(int)TILE_SIZE` 才回到 identical；編排者接受這個寫法（與 `rebuild_info/src_conventions.md` 對 enum 常數的轉型慣例一致），紀錄的套用清單已補上。
  - 重大翻案（已給使用者白話摘要）：0x8088 與 [0x53A49] 的意義（`base_work_area_geometry`）、`BIOS_TICK_COUNT` 巨集刪除（`base_bios_tick`）、與 +0x07 比較的值是角色編號不是頭像編號（`consts_char_id`）、行動選單的職業加成沒有上限（`consts_job_id`）、「boss／archetype」其實是種族（`consts_race_id`）、三處文字頁註解（`consts_fdtxt_page`）、等級 30 歸零對所有角色成立（`consts_exp_level_rule`）、轉職目標是形態編號（`consts_promotion`）、使用效果代碼 0x05／0x0D 是回復、0x17 是傳送（`consts_item_use_effect`）、必殺技註解的法術名稱配錯（`consts_special_attack_multiplier`）、HP 條滿格是 0x46 段（`consts_hp_bar_geometry`）。
  - 交出的事項：給逐函式改寫的寫進第 36 張、給知識庫翻新的寫進第 39 張（都以紀錄名指回原文）；給其他單位的留在各紀錄。`assign_releases.py --write` 新增 30 筆（退回共 175 筆）；`new:` 提議 1 個：`consts_spell_id`（法術編號），編排者同意，加在單位清單最後（第 166 個）。
  - 一致性檢查：可疑群組 2 個（`runtime_char.job_id` 的 0x19、`runtime_char.level` 的 0x1E），兩個紀錄都已寫明劃分原則，編排者讀 asm（0x22DB0-0x22DB8、0x1C9A9-0x1C9AE、0x1E4F6）後裁決 `consistent`，沒有派第二層判斷者；`consistency.py` exit 0（退回點名 `FAIL` 0、命名格式問題 0）。
- 第二批執行中（2026-11-26 開始）：`concurrency` 6、`limit` 20、`carry` 帶 `consts_figani_resource` 的 3 項意見（參數存在 `workspace/data_design/batch2_args.json`，只供本次查看）；task ID `wsw5rj94s`、run ID `wf_11129031-598`。`carry` 加入後只跑了 workflow 的 dry 測試（`test_carry`、`test_limit_stage_and_redo`、`test_restarts_in_two_generations`），`test_data_design.py` 整份要等 Ghidra 沒有套用者在用時再跑。
- 第二批第一次執行（`wsw5rj94s`）在約 46 分鐘時撞到使用額度上限而中斷：只有 `enemy_data`（`e892f042`，identical，手動 Ghidra 1 項）commit，19 個單位的設計紀錄留在工作目錄（3 個已審核通過、6 個被退回、其餘還沒審核或審核中斷），子 agent token 767 萬。中斷時 `object2_00050000` 的套用已 `begin`、還沒改任何東西，`apply.py reset` 確認 src/ 與 Ghidra 都等於 HEAD。續跑（task ID `wxjsno8js`、run ID `wf_5fb3c1f3-1ff`）用新的 run，不用 `resumeFromRunId`（平行呼叫的快取依位置重播，對不上）：重跑 `plan.py`（已審核通過的 3 個單位直接排入套用），被退回的 6 個單位的審核意見從中斷那次的 journal 取出，以 `carry` 交給設計者（`workspace/data_design/batch2b_args.json`）。
- 第二批結束（2026-11-26）：20 個單位中 17 個 commit（第一次執行 1 個、續跑 16 個；identical 11、eqcheck PASS[RELOC] 5、PASS[STRICT] 1，換位的全域都由套用者逐一確認取址使用處在自己的範圍內並更新 baseline），沒有 error bookmark。沒完成的 4 個下一批以 `carry` 接續：`object2_000521b3`（3 輪審核沒過，最後 2 項意見都是 Ghidra 註解沒列進「### 手動」）、`object2_00052539` 與 `object2_000514ca`（套用受阻：函式指標表的全域型別列在試跑才被 Java 拒絕，`--hand-done` 算不到；工具已修正，見下）、`object2_00053a4d`（交完整關卡：改成指標型別後以 `(uint32)NAME` 讀取讓 Watcom 不再把位移併進定址模式，16 個函式變長；依驗收條件由判斷者調整寫法回到不變，不走完整關卡）。
  - 量測：續跑 73 個 agent、子 agent token 888 萬、2 小時 32 分；加上被中斷的第一次執行 767 萬，這批合計 1,655 萬，每單位約 83 萬（第 32 張對 30～150 項的單位推算 80 萬，150 以上的 120 萬，沒有超過 2 倍）。套用 19 次平均 455 秒、最長 1,596 秒（推算 5.6 分鐘，平均沒有超過 2 倍；長的是換位全域多、手動項目多的資料區段單位）。手動 Ghidra 項目 48 個。
  - 工具：`ghidra_apply.py` 在規劃階段就把型別含函式的描述列為做不到的項目（`GhidraApply.java` 不建函式型別，原本要到試跑才拒絕，`--hand-done` 因此算不到）；`design.wf.js` 的 `carry` 也接受已審核通過、但套用受阻或交完整關卡的單位，讓它回到設計與審核，不直接套用。兩者都有測試。`tools/asm_align/test_asm_align.py` 的 `test_name_at_two_addresses_rejected` 原本寫死 `data_fd2_battle_spell_bit_mask_lookup_table` 當資料段的 static，它從試跑的 `cabf1299` 起已是外部連結，測試因此失敗；改成從 map 取一個資料段 static，53 項重跑後 `ImageAndMap` 通過。
  - 套用者偏離清單：`object2_00053a49` 有三處 `panel_anchor` 照清單寫時 Watcom 對調了 imul 與指標載入，寫成 `(uint32)(int)(x * TILE_SIZE)` 回到原本的指令；`object2_0005202c` 的 6 則 PRE 註解以 `set_comment` 傳空字串清不掉，改用 `run_script_inline`；`object2_00050004` 第一次 commit 時存檔因 transaction 仍在進行而失敗，以 MCP 存檔後重跑成功。編排者接受這些做法。
  - 重大翻案（已給使用者白話摘要）：職業編號另有 0x1B、0x1C（`enemy_data`）；0x50000 是 CRT 的 `__nullarea`（`object2_00050000`）；`LE_PAGE_n` 標籤是檔案位移被貼在記憶體位址上（`object2_00050004`、`_unowned_object1`）；道具編號 0x80 以上是防具不是魔法書，裝備規則是武器類與防具類各一件，且有兩套不一致的武器／防具判斷（`inventory_slot`、`item_effect`）；道具表 +22、+17、+18、+19、+15／+16、+2～+8 的意義與號性（`item_effect`）；FIGANI 檔頭是三個 byte、姿勢資料塊開頭是 x、y 位移（`consts_figani_resource`）；狀態閃爍顏色表對畫面沒有作用、0x52006 是色帶起點色號表（`object2_00051ee5`）；387 模擬器狀態區塊只有 124 byte、0x539A0 是 CRT 的兩個函式指標（`object2_00053924`、`object2_000539a0`）；戰鬥氣泡第 0 組是防守方、抖動來自麻痺不是睡眠（`object2_000539a0`）；角色基礎表 +8 是法術位元圖、+0x0C 前兩個是已裝備道具（`character_base`）；0x53A49 是像素工作區的指標（`object2_00053a49`）；0x5204E 是標題畫面捲動動畫的觸發列號、第 10 章 X 座標表是一張完整的表（`object2_0005202c`）。
  - 交出的事項的去處：逐函式改寫寫進第 36 張；知識庫寫進第 39（`assets/`、`resource_info/`）、42（`program_info/`）、47（`rebuild_info/link/`）張；痕跡線索寫進第 68 張，並要求線索工具納入設計紀錄；道具表起點的完整做法寫進第 73 張；classify 中引用舊名的兩筆寫進第 33 張；不屬於任何單位的 Ghidra 整理（程式碼中的 20 個 `LE_PAGE_n`、AIL 字串標籤落在填充 byte、EMU387 內部定義）與工具資料中的舊名開成[第 74 張](74-phase2-leftover-ghidra-and-tool-data.md)，排在第 34 張之前。交給已 commit 單位的事項以重看處理（下一批的 `redo`）：`consts_fdtxt_page`（`inventory_slot` 退回的 I:0001857b:1，`consistency.py` 的退回點名唯一的 `FAIL`）、`consts_job_id`（0x1B、0x1C）、`object3_00060000`（`job_allowed_items_entry.item_types` 的 enum 註解、`table.h` 剩下的整數 `#define`）、`object2_0005202c`（0x5204E 改名）、`object2_00050000`（標籤改名 `data_crt_nullarea`）、`object2_00050004`（子系統段不符的字串標籤改名）。單位清單中 `object2_00053a49` 的 `name:` 種子改成新名 `data_fd2_graphics_work_area_ptr`。
  - `assign_releases.py --write` 新增 3 筆（退回共 178 筆），沒有 `new:` 提議；`consistency.py`：可疑群組 0、命名格式問題 0、退回點名 `FAIL` 1（上述 `consts_fdtxt_page`，下一批重看）。
- 第三批執行中（2026-11-26 開始）：`concurrency` 6、`limit` 20，`carry` 4 個單位、`redo` 6 個單位（參數存在 `workspace/data_design/batch3_args.json`，只供本次查看）；task ID `wzgbqqaf8`、run ID `wf_c7fe9cfc-985`。開跑前 `test_data_design.py` 51 項、`test_ghidra_apply.py` 22 項全過。
- 第三批結束（2026-11-26）：新單位 18 個 commit、重看 4 個 commit（`consts_fdtxt_page`、`object2_0005202c`、`object3_00060000`、`consts_job_id`），單位清單 167 個中 62 個已 commit；identical 16、eqcheck PASS[RELOC] 4、PASS[STRICT] 1（`object2_0005202c` 重看），換位的全域都由套用者逐一確認並更新 baseline，沒有 error bookmark。上一批交下的 4 個 `carry` 單位全部完成。沒完成的 4 個：`object2_00053f42`（3 輪審核沒過，「### 手動」的 Ghidra 註解不夠具體）、`object2_00053a81`（交完整關卡：15 個指標全域改型別後 44 個函式的指令不同，另有兩個全域的號性要重訂；依驗收條件交回判斷者逐處挑寫法）、`object2_00050000` 與 `object2_00050004`（重看 3 輪審核沒過，改過的紀錄留在工作目錄、還沒 commit）。
  - 量測：119 個 agent、子 agent token 1,456 萬（每單位約 66 萬）、4 小時 24 分；套用 23 次平均 582 秒、最長 4,926 秒（`object2_00053a4d`，第一次 gate changed 後重寫讀法）；手動 Ghidra 項目 38 個。沒有超過第 32 張推算的 2 倍。
  - 套用者偏離清單：`object2_00053a5d` 的四處位移表讀法改寫成 `(uint8 *)base + c + idx * 4` 等形式才回到原本的指令，並逐筆比對了 7,469 筆 LE fixup；`object2_00052539` 的套用者改了清單要求的 `tools/src_ghidra_refine/` 兩個工具（不在 `unit.py commit` 的路徑內，編排者另行 commit）。編排者接受。
  - 重大翻案（已給使用者白話摘要）：職業編號共 29 個（0x1B 空白名稱、0x1C「？？？」，達克塞也是 0x1C）；道具名稱頁基底 0xB5；「戰鬥動畫相位」其實是游標疊圖模式、「視窗最大 x／y」是寬與高、「移動力地形修正表」修正的是攻擊力、「AI 行動後果表」是全部章節事件的處理函式表（`object2_000514ca`）；0x523B9 分派的是法術 0x00～0x09 的施放演出、不是召喚，五張「y 位移」表其實是水平位移（`object2_000521b3`）；每章分類表標的是沒有開場選單的章節，ANI 解碼器的「來源緩衝區」是色盤輸出、「目標寬度」是輸出 byte 數（`object2_00052539`）；出場位置表的格式、出場紀錄 +0x15 是出場群組不是種族、+0x02 是 AI 要撿取的格事件（`object2_00053a4d`）；圖塊組開頭 6 byte 是寬高數量、「AoE」標記其實是敵方阻擋標記（`object2_00053a5d`）；FDOTHER.DAT 第 3 項是 23 張色盤轉換表（`object2_00053a6d`）；游標精靈表開頭 6 byte 是寬高數量、0xA0504 是戰場視窗的左上角（兩個參數單位）；過場腳本有兩段長度與內容不符（`object3_00062980`）。
  - 交出的事項的去處：逐函式改寫寫進第 36 張；知識庫寫進第 39（`assets/`、`resource_info/`、專有名詞）、42（`program_info/`）、46（章節）、48（`GLOSSARY.md`）張；痕跡線索寫進第 68 張；會改變 FD2.EXE 資料的寫進第 73 張（傳送目的格的初值、四張沒有 `const` 的唯讀表、原版有而 src/ 沒有的 16 byte）；不屬於任何單位的寫進第 74 張（summon 系列與 AIL 介面的函式改名、交命名決定的全域名稱、資源緩衝區的共用型別、CRT 與 AIL 的資料定義、`.image` 引用、Ghidra 註解與工具資料的舊名）。交給已 commit 單位的事項排進下一批的 `redo`：`object3_00060000`（0x60060、0x60064 改成 `tile_attribute *`、`battle_tile_map *`）、`object2_00052539`（四張掉落紀錄初值表改成 `drop_record`）。`new:` 提議 1 個：`consts_ui_sprite_index`（UI 精靈索引 18 筆），編排者同意，加在單位清單最後（第 167 個）。
  - `assign_releases.py --write` 新增 27 筆（退回共 205 筆）；`consistency.py` exit 0（可疑群組 0、退回點名 `FAIL` 0、命名格式問題 0）。
- 第四批（2026-11-26）：Ghidra、DOSBox-X、Watcom 可用，沒有 error bookmark；`plan.py` 沒有警告、三份未涵蓋清單都是 0。`concurrency` 6、`limit` 20，`carry` 2 個單位、`redo` 4 個單位（參數即 `next_batch_args.json`）；task ID `wgfowyb0j`、run ID `wf_39591b6d-9a1`（判斷是否還在跑要用 `TaskOutput(block:false)`）。

- 第四批結束（2026-11-26）：新單位 12 個 commit（含上一批 `carry` 的 `object2_00053f42`）、重看 4 個 commit（`object2_00050000`、`object2_00050004`、`object2_00052539`、`object3_00060000`），單位清單 167 個中 74 個已 commit；identical 15、eqcheck PASS[RELOC] 1（`object2_00053f42`，`anisummn.c` 三個 byte 全域在模組內換位，套用者逐一確認並更新 baseline），沒有 error bookmark。沒完成的 8 個：
  - 兄弟單位互相矛盾：`param_fd2_display_dialog_scene_4`／`_5`／`_6`（顏色 enum 的名稱與擁有者、`src/field/chevt1.c` 8 段註解由誰改寫）與 `param_malloc`／`param_memmove`（同一批常數的名稱與分工），同時設計時各自讀對方寫到一半的紀錄，3 輪中互換了寫法。編排者定案（寫在下一批的 `carry`）：scene_4／5 共用一個 `enum dialog_text_color`（0x4C、0xC9、0xCD 三個成員），scene_6 保留 `enum dialog_text_bg`；chevt1.c 以 HEAD 的文字為準，三個單位各自只換自己的值；malloc／memmove 採用 memmove 現在的名稱與切法，共用的定義兩份紀錄逐字相同、沒有才插入。
  - `object2_00053a81`：src/ 照清單改完後關卡是 eqcheck PASS[RELOC]（上一批的 44 個函式不同已由設計者逐處挑寫法解決），但 `ghidra_apply.py` 算不出 `enum dialog_portrait_pos` 的值：成員寫成 `PIXEL_ADDR(...)`，而 `tools/ghidra_align/` 的常數求值只展開 object-like 巨集。下一批以 `carry` 改紀錄（手動建 enum 或改寫運算式）。
  - `param_fd2_load_dat_resource`、`param_fd2_composite_battle_tile_map`：已審核通過，但套用要用 `object2_00053a81` 新增的 `enum chapter_id`、`enum battle_view_tiles`，前置單位還沒 commit 而受阻。紀錄不用改，排在 `object2_00053a81` commit 之後的那一次執行（直接套用）。
  - 量測：97 個 agent、子 agent token 1,218 萬（處理 24 個單位，每單位約 51 萬）、2 小時 20 分；設計 39 次合計 13,588 秒、審核 39 次合計 5,751 秒、套用 19 次平均 325 秒（最長 1,158 秒，`object2_00053f42`）；手動 Ghidra 項目 59 個。審核輪數：1 輪通過 13 個、2 輪 2 個、3 輪 1 個。沒有超過第 32 張推算的 2 倍。
  - 工具：設計者與審核者的指示加上「與其他未 commit 單位共用的修改」的規則（共用的新定義逐字相同、沒有才插入；多個單位要改的文字只換自己的值；確實依賴前置單位的寫明，前置單位 commit 前受阻、紀錄不必改；enum 成員的值不用函式型巨集），`tools/data_design/_index.md` 的流程第 3 步與 `ghidra_apply.py` 不做的項目同步補上。
  - 套用者偏離清單：`object2_00053f42` 在圖集位移表的解參考內層改用指標運算 `*(T *)(atlas + k)`、外層保留 `(uint32)`，照清單加 `(uint32)` 會讓 10 個函式變大；`param_fd2_display_dialog_scene_7` 的套用清單要求先照 scene_5 的草稿改 chevt1.c，因此 HEAD 的 8 段註解寫著 src/ 沒有定義的 `DIALOG_GLYPH_SHADOW_COLOR`（只在註解中，由 scene_5 下一批改正），它的 enum 參數型別由套用者以 inline script 手動建立；`param_fd2_display_dialog_scene_2` 的紀錄行號比實際少 2 行，套用者照同一行的字面值換在實際位置；`param_fd2_display_dialog_scene_1` 的 commit 訊息把新增的 58 個常數誤寫成 54 個（紀錄與 src/ 正確，commit 不改寫）；四個套用者各誤跑一次唯讀的 `git diff --stat`。編排者接受。
  - 重大翻案（已給使用者白話摘要）：0x50000 是 Watcom CRT 的 `__nullarea`（`object2_00050000`）；三份「Out of Memory」都由 `fd2_load_save_and_init_engine` 使用，三個 `"rb"` 開的是 FDICON.B24，`"%02d"` 是戰鬥預覽的章節編號（`object2_00050004`）；每章分類表標的是沒有開場選單的章節、ANI 解碼器兩個全域的意義、姿勢座標表與復活費用表的註解、對話框翅膀動畫的除數方向（`object2_00052539`）；0x60060 存的是圖塊屬性表（`object3_00060000`）；左右面板其實是上下捲動指示（`param_fd2_dialog_sprite_blit_normal`）；傳給出場函式的數字是出場群組，不是頭像組或種族（`param_fd2_load_chapter_portraits_and_dump_tmp`）；數字繪製的第 4 個參數是精靈索引不是顏色（`param_fd2_render_decimal_number_to_buffer`）；對話第 8 個參數是行距（`param_fd2_display_dialog_scene_7`）；部隊狀態總覽的兩頁是勝敗條件、結局的頁 0xA／0xB 是角色卡欄位標籤（`param_fd2_display_dialog_scene_1`）；0x5412B 是城鎮選設施的游標、0x5413F 是清單總項數、法術演出的「色彩」「抖動」「階段」其實是水平位置、精靈基底與畫格編號、章節中繼資料 +3／+0xF／+0x17 是三家商店的道具清單（`object2_00053f42`）。
  - 交出的事項的去處：逐函式改寫寫進第 36 張；`program_info/` 寫進第 42 張；痕跡線索（0x502C5 沒有引用的字串）第 68 張已有；ANI 解碼器分派表 0x5276A 沒有 `const`、字面值區的排列寫進第 73 張；資源位移表的共用型別與 `object2_00053f42` 的 11 個舊名寫進第 74 張。交給已 commit 單位的事項排進下一批的 `redo`：`param_fd2_blit_sheet_sprite_at_offset`（0x2DE89、0x30B1F 改交 `consts_ui_sprite_index`）、`object2_00052539`（商店文字頁表的初值是否寫成 `enum game_text_page`）。給 `consts_fdtxt_page` 的一則只是告知它的 enum 多了 `GAME_TEXT_TOWN_SIGN_BASE`（`object2_00053f42` 的審核已核對），不需動作。其餘交給未 commit 單位的由各單位的設計者讀取。
  - `assign_releases.py --write` 新增 93 筆（全部給 `consts_ui_sprite_index`，退回共 297 筆），沒有 `new:` 提議；`consistency.py`：可疑群組 4 個（`value_names`），編排者讀 asm 裁決全部 `consistent`（城鎮游標的循環上限與教會、結局文字的兩頁、RLE 被呼叫端的轉型），寫進 `consistency_judged.tsv` 後 exit 0（退回點名 `FAIL` 0、命名格式問題 0）。

- 第五批（2026-11-27）：Ghidra、DOSBox-X、Watcom 可用，沒有 error bookmark；`plan.py` 沒有警告、三份未涵蓋清單都是 0。參數即 `next_batch_args.json`（`concurrency` 6、`only` 20 個、`carry` 6 個、`redo` 2 個）；task ID `wgrxu0ukj`、run ID `wf_c32a4ff8-b08`（判斷是否還在跑要用 `TaskOutput(block:false)`）。

- 第五批結束（2026-11-27）：新單位 12 個 commit（含上一批 `carry` 的 scene_4／5／6 與 `param_memmove`）、重看 1 個 commit（`param_fd2_blit_sheet_sprite_at_offset`），單位清單 167 個中 86 個已 commit；identical 12、eqcheck PASS[RELOC] 1（`param_memmove`，4 個模組 20 個未初始化全域換位，套用者逐一確認 90 處取址使用處並更新 baseline），沒有 error bookmark。沒完成的 8 個加 1 個重看：
  - 審核 3 輪沒過：`object2_00053a81`（「## 套用」第 6、7 項改同一行而順序衝突；同批其他單位 commit 後行號與 HEAD 對不上，chintro.c 的 `data_fd2_ui_menu_cursor_idx == 0` 原文不唯一）、`params_anim_aniwalk`（紀錄中殘留一段以 `## ` 起頭的破碎段落與已過時的「請編排者定案」）。
  - 套用受阻、紀錄要改：`params_battle_btl_aisc`（`fd2_ai_score_item_use` 第 2 個參數 4 byte，Ghidra 的 `enum team` 1 byte，「### 手動」沒寫這個參數在 Ghidra 的型別）、`params_anim_anisummn`（9 個函式的第 5 個參數在 Ghidra 是 1 byte，改大小不是腳本做的事，「### 手動」沒列）。
  - 只因前置單位沒 commit 而受阻（已審核通過，紀錄不必改）：`param_malloc`（要 `object2_00053a81` 的 `TILE_EVENT_FLAGS_SIZE`）、`params_library`（要 `param_malloc`）、`params_anim_anicine`、`params_anim_anispell`（要 `param_fd2_load_dat_resource`，它又要 `object2_00053a81`）。
  - 重看 `object2_00052539`：紀錄已審核通過，套用因工具錯誤受阻（見下）。
  - 量測：84 個 agent、子 agent token 923 萬（處理 22 個單位，每單位約 42 萬）、1 小時 38 分；設計 32 次合計 6,880 秒、審核 32 次合計 5,884 秒、套用 20 次平均 228 秒（最長 595 秒）；手動 Ghidra 項目 3 個。審核輪數：1 輪通過 10 個、2 輪 3 個。沒有超過第 32 張推算的 2 倍。
  - Ghidra 修改遺失（已修正）：`param_fd2_display_dialog_scene_4` 的 `ghidra_apply.py` 在 17:15:26 回報已 commit `fd2_display_dialog_scene` 第 4 個參數改成 `enum dialog_text_color`，8 秒後的 `apply.py ghidra` 已比不出差異，commit `76e4d248` 的快照仍是 `int`。同一時段 `params_battle_battle` 的審核者以 `dry_run` 呼叫了 7 次 `disassemble_bytes`（17:15:20～17:15:26）；Ghidra 把同時進行的 transaction 合併，回滾的一方連帶丟掉了套用者的修改（推論，依時間吻合與單獨重做時修改保留住）。編排者以 `--base 76e4d248^` 重套並以 `unit.py commit --redo` 補 commit（`a90e4fde`，只有快照一行）。逐一乾跑全部 86 個已 commit 單位（以各自的父 commit 為基準，手動項目視為已做），其餘單位的 Ghidra 都在目標狀態；再以六次執行的 transcript 找出回滾型呼叫與套用者寫入時間重疊的 3 處手動寫入，逐一核對：`enemy_data` 的 `fd2_get_enemy_data_entry` 原型還在，另兩處是唯讀查詢。
  - 工具：設計者、審核者與一致性判斷者的指示改成只准用不開 transaction 的唯讀 MCP 呼叫（明列 `disassemble_bytes`、`emulate_*`、`run_script_inline` 等，帶 `dry_run` 也不行）；`unit.py commit` 存檔後以 `ghidra_apply.py` 對 HEAD 乾跑（`--hand-done`），還有變更就不 commit；`ghidra_apply.py` 數「### 手動」時把接在列表標記後開始的程式碼區塊（`   - ````）也當成 fence（`object2_00052539` 有 7 個這種區塊，原本數成 0 項而 `--hand-done` 拒絕）。`test_ghidra_apply.py` 兩個測試從第三批起就過時（已 commit 的函式指標型別是手動項目、`object2_00053f42` 的手動小節開頭先有一段說明），改成照 `--hand-done` 的規則；加上 fence 與存檔後乾跑檢查的測試。`test_ghidra_apply.py` 23 項全過；`test_data_design.py`、`test_transcribe.py` 執行時被系統以記憶體不足停掉，還沒有結果，下一批開跑前要在 Ghidra 沒有套用者時重跑。
  - 套用者偏離清單：`param_outp`、`param_memmove` 的套用者各誤跑一次唯讀的 `git diff --stat`；`param_outp` 的 spellsel.c 行號比紀錄多 1 行，照同一行的字面值換在實際位置；`param_fd2_display_dialog_scene_6` 的 `unit.py check` 第一次因 Ghidra 狀態變動沒跑完，重跑通過。編排者接受。
  - 重大翻案（已給使用者白話摘要）：chevt1.c 把 0x4C 寫成對話框 Y 座標，其實是字形陰影色（scene_5）；src/ 把清單的選取色叫「邊框」，其實是字形本體色（scene_4）；商店捲動函式也被隊伍名單、轉職、復活選單共用，狀態面板標頭的位移列號寫錯（`param_memmove`）；傷害數字函式的第 2 個參數是「數字 0」精靈的索引不是字元，狀態疊圖函式的參數是法術編號（`params_anim_anicombt`）；出場動畫的 1、2、4、5 是出場群組不是隊伍欄位或種族（`params_anim_aniui`）；招募畫面的選取狀態陣列最多用到 31 格、原版只清 30 格（`param_memset`）；ANI 解碼器設定函式的兩個參數是輸出總長度與色盤位置（`params_anim_anidec`）；找裝備函式的參數是武器類／防具類，解除狀態的回復與附加狀態的傷害實際恆為 9 點（`params_battle_battle`）。
  - 交出的事項的去處：逐函式改寫寫進第 36 張；知識庫（狀態增減量恆為 9）寫進第 39 張；痕跡線索（施法者參數不被讀）寫進第 68 張；classify 中 ANI 解碼器兩個全域的舊名寫進第 33 張；`src_info.json`、`data_routing.json` 的舊名與「shop dialog」捲動函式的命名寫進第 74 張。scene_4／5 交給編排者的「整段逐字相同」已由兩者都 identical 地 commit 結案。其餘交給未 commit 單位的由各單位的設計者讀取。
  - `assign_releases.py --write` 新增 53 筆（退回共 350 筆），沒有 `new:` 提議；重跑 `plan.py` 後三份未涵蓋清單都是 0；`consistency.py`：可疑群組 4 個（`value_names`），編排者讀 asm 裁決全部 `consistent`（角色槽 8 的記數法、兩個來源不同的法術位元圖複製、0x4A 的兩種畫面用途、0xFF 的閃屏與空 slot），寫進 `consistency_judged.tsv` 後 exit 0（退回點名 `FAIL` 0、命名格式問題 0）。

## 交接（給下一個 session）

第五批收尾後停下，第六批在新的 session 開始。接續的步驟：

1. 確認 Ghidra、DOSBox-X、Watcom 都可用；`git status` 只剩下面列的設計紀錄。
2. 在 Ghidra 沒有套用者時依序重跑 `python tools/data_design/test_data_design.py` 與 `python tools/data_design/test_transcribe.py`（第五批收尾時被系統以記憶體不足停掉），全過才開跑。
3. 照 `tools/data_design/_index.md`「每一批的流程」從步驟 1 開始：`python tools/data_design/plan.py --units .scratch/src-ghidra-refine-run/data_units.tsv`。
4. **第六批 A**：以 Workflow 執行 `tools/data_design/design.wf.js`，參數用 [`next_batch_args.json`](../next_batch_args.json)（`only` 只有 `object2_00053a81`，`carry` 是它最後的審核意見與編排者的補充）。只跑這一個單位，讓 HEAD 在它設計、審核、套用期間不變（它兩批都因同批其他單位改動 src/ 而行號對不上）。
5. **第六批 B**：A commit 後重跑 `plan.py`，以 [`next_batch_args_b.json`](../next_batch_args_b.json) 執行：已審核通過、等前置單位的 6 個（`param_fd2_composite_battle_tile_map`、`param_fd2_load_dat_resource`、`param_malloc`、`params_library`、`params_anim_anicine`、`params_anim_anispell`，依單位編號依序套用，正好符合前置順序），`carry` 3 個（`params_anim_aniwalk`、`params_anim_anisummn`、`params_battle_btl_aisc`），編號 95～105 的 11 個新單位，`redo` 的 `object2_00052539`。A 沒有 commit 時 B 不開跑，先處理 A。兩份參數檔用完刪掉或換成下一批的。
6. 工作目錄中留下的設計紀錄（不要刪）：`object2_00053a81.md`、`params_anim_aniwalk.md`、`params_anim_anisummn.md`、`params_battle_btl_aisc.md`（由 `carry` 接續）、`param_fd2_composite_battle_tile_map.md`、`param_fd2_load_dat_resource.md`、`param_malloc.md`、`params_library.md`、`params_anim_anicine.md`、`params_anim_anispell.md`（已審核通過，等前置單位），以及修改中的 `object2_00052539.md`（重看，已審核通過）。
7. 進度：167 個單位中 86 個已 commit，還有 81 個；照每批 20 個約 4 批，之後可能再一兩次只做重看的執行。每批結束照本票前幾批的做法收尾。
