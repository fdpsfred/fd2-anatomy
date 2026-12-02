# 1：fd2_check_char_status_immunity 改名 fd2_check_char_is_flying

## 提議寫法

- 函式 `fd2_check_char_status_immunity`（0x1F183）改成 `fd2_check_char_is_flying`，原型不變：`int fd2_check_char_is_flying(uint32 char_idx);`（src/include/battle.h）。
- `FOOTSTEP_SFX_PERIOD_STATUS_IMMUNE`（src/include/anim.h，值 6）改成 `FOOTSTEP_SFX_PERIOD_FLYING`。
- `COMMON_SFX_FOOTSTEP_STATUS_IMMUNE`（src/include/audio.h，值 0x0A）改成 `COMMON_SFX_FOOTSTEP_FLYING`。
- 提出者的備案：審核者認為「flying」的推論不夠時，改用中性的 `fd2_check_char_ignores_terrain`。

## 理由與 asm 位址（提出者）

- 函式本體 0x1F183-0x1F1CB 只判斷三個欄位：`form_id`（+0x07）等於 0x1C（`CHAR_DAKSE`）回 0；`job_id`（+0x20）等於 0x13（`JOB_DRAGON_KNIGHT`）回 1；`race_id`（+0x1F）等於 4（`RACE_DRAGONKIN`）或 5（`RACE_DEMON`）回 1；其餘回 0。本體不讀任何狀態欄位。
- 17 個呼叫點分屬 13 個函式，沒有一個在狀態效果的施加流程；用途都是「不受腳下地形影響」：走飛行類的移動成本列、不吃地形的 AP／DP 加成、三個地系法術無效、動畫地形不重畫在它上面、施法演出的背景取法、腳步聲不同。
- 現名與 Ghidra plate 的「免疫睡眠／沉默／中毒／凍結等狀態效果」在 asm 中沒有依據；plate 的「0x13 = 僧侶/牧師類」「4 = 神聖型」「5 = 反魔型」與 consts_job_id.md、consts_race_id.md 不符。

## 相關的 key

- 函式 fd2_check_char_status_immunity @ 0x1F183。
- I:0002ca21:1（fd2_tick_walk_step_footstep_sfx，腳步聲週期 6；object2_00053f42.md、rest_anim_aniui.md）。
- I:0002ca3c:0（fd2_tick_walk_step_footstep_sfx，音效 0x0A；param_fd2_play_sfx_with_handle.md）。

## 提出者

單位 fd2_check_char_status_immunity 的改寫者（第 36 張）。

## 狀態

通過。審核者：詞彙補充請求審核 agent（Ghidra 對齊佇列）。

## 審核結果

審核者獨立讀了函式本體與 17 個呼叫點前後的指令，結論如下。

函式本體（0x1F183-0x1F1CB）：0x1F18D-0x1F1A1 以堆疊參數乘 0x50 加 [0x53A45] 取得單位；0x1F1A3-0x1F1AA +0x07 等於 0x1C 跳到 0x1F1C9 回 0；0x1F1AC-0x1F1B3 +0x20 等於 0x13 跳到 0x1F1C3 回 1；0x1F1B5-0x1F1C1 +0x1F 等於 4 或 5 回 1，否則回 0。沒有讀任何狀態欄位，與提出者所述相同。

17 個呼叫點（位址是 CALL 指令）：

| 呼叫點 | 函式 | 回傳值的用途 |
| --- | --- | --- |
| 0x116CA | fd2_wait_for_action_target_input | 非 0 時移動類別改成 0x13（0x116D2-0x116D6），傳給 0x4E555 取移動成本列 |
| 0x1415B | fd2_ai_seek_optimal_position | 同上（0x14163-0x14167） |
| 0x142D5 | fd2_ai_score_physical_attack | 同上（0x142DD-0x142E1） |
| 0x14BBB | fd2_ai_walk_to_target_tile | 同上（0x14BC3-0x14BC7） |
| 0x188E6 | fd2_player_action_menu_loop | 同上（0x188EE-0x188F2） |
| 0x143CD、0x14536 | fd2_ai_score_physical_attack | 地形的 AP／DP 百分比加成（0x51A12、0x51A2A 兩張表）：回傳 0 時跳過（0x143D7 JZ 0x14430、0x14540 JZ 0x14586），非 0 才計入 |
| 0x1ED82、0x1EDC7 | fd2_execute_attack_damage_calculation | 同兩張表的加成：非 0 時跳過（0x1ED8C JNZ 0x1EDC3、0x1EDD1 JNZ 0x1EE08） |
| 0x2A05A、0x2A0A0 | fd2_calculate_combat_hit_outcome | 同上（0x2A064 JNZ 0x2A09C、0x2A0AA JNZ 0x2A0E1） |
| 0x1C7E1 | fd2_calc_magic_damage | 法術編號 0x0A～0x0C（0x1C7C6-0x1C7D8）才呼叫，非 0 時回傳 0、不抽亂數（0x1C7EB JNZ 0x1C816） |
| 0x15BED | fd2_score_spell_candidate | 法術編號 0x0A～0x0C（0x15BA0 小於 0xD、0x15BE1 不小於 0xA）時，非 0 的目標不計分（0x15BF7 JNZ 0x15BD6） |
| 0x12A3D | fd2_redraw_terrain_tiles_under_chars | 非 0 的單位跳過（0x12A47 JNZ 0x12A2F），不把地形格重畫在它上面 |
| 0x2A8CC | fd2_play_spell_cast_sequence | 非 0 而且該章有預設背景（[章號+0x52363] 不是 0）時用預設背景，否則用所站地形的屬性 +6（0x2A8D4-0x2A8DC） |
| 0x2B639 | fd2_resolve_terrain_for_aoe_targets | 同上的取法（0x2B641-0x2B649） |
| 0x2CA0E | fd2_tick_walk_step_footstep_sfx | 非 0 時腳步聲週期 6、音效 0x0A（0x2CA16-0x2CA3C） |

與提出者的清單不同的地方：0x143CD、0x14536 不是移動成本，是地形的 AP／DP 加成，而且方向與實際傷害計算相反（AI 評分只在回傳非 0 時計入加成，傷害計算在回傳非 0 時跳過）。這是原版的行為，src/battle/btl_aisc.c 的寫法與 asm 相同；它不影響這個判定是哪一類單位。

移動成本表 0x61646（每列 20 byte）的 0x13 那一列是 `01 01 01 01 01 14 01 …`：只有地形 5 是 0x14，其餘都是 1；一般職業的列（例如第 1 列 `01 14 01 02 02 14 01 …`）地形 1 是 0x14、地形 3 與 4 是 2。也就是判定成立的單位走每一種可通行地形的成本都是 1，還能通過一般職業不能走的地形 1。

結論：

- 現名的「狀態免疫」沒有任何 asm 依據：本體不讀狀態欄位，17 個呼叫點沒有一個在狀態效果的施加流程，必須換掉。
- 全部用途都是「不受腳下地形影響」，判定條件是龍騎士、龍人、魔族三種單位，成本列又讓它通過一般職業不能走的地形。採用 `fd2_check_char_is_flying`。「飛行」是推論（依據是上列用途、成本列的內容與三個判定值的名稱，原版沒有字串可佐證）；中性的備案 `fd2_check_char_ignores_terrain` 說不出移動成本列與腳步聲這兩個用途，所以不採用。
- 兩個常數跟著改成 `FOOTSTEP_SFX_PERIOD_FLYING`、`COMMON_SFX_FOOTSTEP_FLYING`（0x2CA21 的 6 與 0x2CA3C 的 0x0A 都只在回傳非 0 的分支使用）。

套用：

- src/include/anim.h、src/include/audio.h 的常數與註解，資料物件紀錄 object2_00053f42.md、rest_anim_aniui.md、param_fd2_play_sfx_with_handle.md 中這兩個常數的說明。
- 三個名稱以 `tools/rewrite_run/rename.py` 轉錄到 src/、tests/、紀錄、兩份名單與 Ghidra（函式名、兩個 enum 成員）。
- 函式自己的標頭註解與 Ghidra plate 由單位 fd2_check_char_status_immunity（改名後 fd2_check_char_is_flying）的改寫與 Ghidra 對齊處理；其他函式的 plate 與註解中「immune」的說法由各自的單位在改寫與對齊時處理。
- 知識庫中「狀態免疫」的說法（program_info/battle.md、program_info/pathfind.md、program_info/ui_menu.md）交給第 39 張。

## 意義被推翻而受影響的函式

- fd2_calc_magic_damage（已改寫、已對齊）：標頭註解把這個判定寫成「immune defender」，區域變數叫 `immune`（src/ 與 Ghidra 同名）。判定的意義是飛行單位，地系法術打不到它；要依新的意義重看註解與區域變數名稱。行為與機器碼不受影響。
