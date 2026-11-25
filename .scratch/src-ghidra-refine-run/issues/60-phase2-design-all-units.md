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
