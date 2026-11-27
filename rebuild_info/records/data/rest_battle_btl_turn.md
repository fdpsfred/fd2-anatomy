# rest_battle_btl_turn
判斷者：agent-design
審核者：agent-review
審核結果：通過

## 設計

本單位是 `src/battle/btl_turn.c` 各函式中沒有其他單位列為候選的 19 筆必要紀錄，全部是 `named_const`，分布在七個函式：fd2_check_tile_event_post_action（0x13A44）、fd2_find_char_at_cursor_pos（0x12C0D）、fd2_find_char_by_id_or_template（0x12C60）、fd2_fire_chapter_turn_events_for_phase（0x1A813）、fd2_tick_status_effects_and_show_messages（0x1A866）、fd2_process_battle_drop_entries（0x1AA1D）、fd2_process_xp_and_level_up_for_char（0x1E292），以及 fd2_run_full_turn_cycle（0x1A30B）的一筆。這些函式的完整反組譯逐行讀過。本單位沒有全域、沒有 Ghidra 項目。設計沿用 HEAD 已有的常數，另外加六個常數：兩個與同批其他單位共用的新 enum，以及四個加進既有 enum 的成員。

**1. 沿用 HEAD 已有的常數（7 筆）。**

| 常數 | 值 | 位置與依據 |
| --- | --- | --- |
| `CHAPTER_EVENT_HANDLER_NONE`（field.h） | 0xFF | fd2_check_tile_event_post_action 0x13A7F 讀出 `chapter_battle_setup.step_events[事件號 − 1].handler_idx`（[0x53A55] + 0x33 + (n−1)×2），0x13A87 `CMP EDX,0xff`／0x13A8D JZ 時不寫，否則 0x13A95 把它寫進 `data_fd2_chapter_pending_event_handler_idx`（0x51A8F）。這個全域的「沒有」值就是 `CHAPTER_EVENT_HANDLER_NONE`，紀錄欄的 0xFF 與它同義（已 commit 的 object2_000514ca 的建議）。 |
| `CHAPTER_TURN_EVENT_COUNT`（field.h） | 16 | fd2_fire_chapter_turn_events_for_phase 的 EBX 從 0 起（0x1A823），0x1A828 `CMP EBX,0x10`／0x1A82B JGE（有號）離開，每項 3 byte、從 +3 起（0x1A837-0x1A840），就是 `chapter_battle_setup.turn_events[]` 的項數。 |
| `SPELL_LEARNING_PAIR_COUNT`（table.h） | 6 | fd2_process_xp_and_level_up_for_char 的 EBX 從 0 起（0x1E4EF），0x1E36F `CMP EBX,0x6`／0x1E372 JGE（有號）離開，每圈讀 [EDI+EBX×2]（等級，0x1E376）與 [EDI+EBX×2+1]（法術，0x1E384），就是一筆法術學習表項目的配對數（已 commit 的 object3_00060000 的建議）。 |
| `DROP_GOLD`、`DROP_EVENT`、`DROP_DIALOG`（common.h `enum drop_kind`） | 1、2、3 | fd2_process_battle_drop_entries 0x1AC70 讀出掉落紀錄的種類 byte，0x1AC73 `TEST` 為 0 走道具；0x1AB90 `CMP EAX,0x1` 加金錢（0x1ABFD）並顯示 0x1B3、0x1AC05 `CMP EAX,0x2` 以參數索引 0x51B91 的處理表呼叫（0x1AC1A）、0x1AC26 `CMP EAX,0x3` 以參數當章節文字頁顯示對話（0x1AC42-0x1AC49）。三個值正是 `enum drop_kind` 的成員（已 commit 的 runtime_char 的建議）。src/ 同一串 if 的種類 0（0x1AC73 `TEST`，沒有紀錄）一併寫成 `DROP_ITEM`，與 0 比較的 codegen 不變。 |
| `GAME_TEXT_ITEM_NAME_BASE`（dialog.h） | 0xB5 | fd2_process_battle_drop_entries 0x1AC88 `LEA EAX,[EBX+0xb5]`（EBX 是 0x1AC6C 讀出的道具 ID），0x1AC8E 寫進 `data_fd2_dialog_last_action_text_id_param`，供 0x1ACB7 推入的 0x1B0（`GAME_TEXT_DROP_ITEM_GOT`）插入道具名稱。 |

**2. 與同批其他單位共用的新 enum（2 個，`src/include/battle.h`）。**

- `enum char_idx_sentinel { CHAR_IDX_NONE = -1 }`：fd2_find_char_at_cursor_pos 找到時 0x12C53 `MOV EAX,ESI` 回傳槽索引，走完 `data_fd2_battle_runtime_char_count` 個槽（0x12C27-0x12C2D）沒找到時 0x12C58 `MOV EAX,0xffffffff`；fd2_find_char_by_id_or_template 找到活著的相符角色時 0x12CAC 回傳槽索引，否則（含 0x12CB2-0x12CDF 的名冊後備搜尋）一律 0x12CE1 `MOV EAX,0xffffffff`。槽索引從 0 起，−1 不是任何槽。名稱與整段定義沿用同批的 rest_battle_btl_ai（尚未審核），逐字照抄它「## 套用」第 1 步的段落與錨點。
- `enum tile_attribute_pickup { TILE_ATTR_PICKUP_MASK = 0x60, ... }`：fd2_check_tile_event_post_action 呼叫 fd2_read_tile_attribute_at_pos（0x13A5C），輸出 +4～+7 是 `tile_attribute` 的 +0～+3（0x12E8E-0x12EA2），0x13A64 `TEST byte ptr [ESP+0x4],0x60`／0x13A69 JNZ：`tile_attribute.flags` 的寶物種類欄有任一位元時（寶箱或埋藏的寶物）不查踩格事件，直接結束。這是同批的 rest_anim_aniwalk（尚未審核）定義的寶物種類欄遮罩，名稱與整段定義逐字照抄它「## 套用」第 1 步的段落與錨點。

**3. 加進既有 enum 的成員（4 個）。**

| 常數 | 值 | 加進 | 意義與依據 |
| --- | --- | --- | --- |
| `GAME_TEXT_SPELL_NAME_BASE` | 0x1B9 | dialog.h `enum game_text_page` | 法術名稱的文字頁基底（法術 ID + 0x1B9，0x1B9～0x1DC 是 36 個法術名，Page 441 是「火炎術」）。fd2_process_xp_and_level_up_for_char 0x1E384 讀出學會的法術 ID，0x1E389 `LEA EDX,[EAX+0x1b9]`、0x1E38F 寫進 `data_fd2_dialog_last_action_text_id_param`，供 0x1E3C9 推入的 0x24B（`GAME_TEXT_SPELL_LEARNED`「學會了<頁>」）插入法術名稱。命名方式照 consts_fdtxt_page 為其他名稱表基底建議的寫法（`GAME_TEXT_ITEM_NAME_BASE` 這一類）。 |
| `GAME_TEXT_STATUS_ENDED_BASE` | 0x1E1 | dialog.h `enum game_text_page` | 狀態結束訊息的文字頁基底（`status_slot` + 0x1E1，0x1E1～0x1E6）：fd2_tick_status_effects_and_show_messages 第二輪的 EDI 是狀態槽索引（0x1A97A-0x1A982 從 0 到 5，0x1A994-0x1A9A8 遞減 [ESI+EDI+0x22] 到 0），0x1A9E6 `LEA EAX,[EDI+0x1e1]`、0x1A9EC 推入當 fd2_display_dialog_scene 的頁編號（0x1A9F3）。Page 481～486 依序是攻擊力、防禦力、速度增益效果消失，毒性、痲痺消退，封咒效果消失，正好對應 `STATUS_AP_UP`～`STATUS_SILENCE`。 |
| `STATUS_POISON_DAMAGE_DIVISOR` | 0xA | common.h `enum status_effect_rule` | 中毒每回合的傷害 = HP 上限 ÷ 10：0x1A8B3 讀 `hp_max`（+0x42），0x1A8B7 `MOV EBX,0xa`、0x1A8C1 `IDIV EBX`，0x1A8C3 商寫進 `data_fd2_dialog_last_action_value_param`、0x1A8C8 從 HP 扣掉，0x1A915 推入的 0x1E7（`GAME_TEXT_POISON_DAMAGE`）顯示同一個數。這是遊戲規則數值，與同一個 enum 中其他狀態效果的數值同類。 |
| `EXP_PER_LEVEL` | 0x64 | common.h `enum exp_rule` | 升一級消耗的經驗值 100：0x1E414 `CMP dword ptr [ESP+0x4],0x64`／0x1E419 JL（有號）時結束升級迴圈，每升一級 0x1E3EE `SUB dword ptr [ESP+0x4],0x64`。已 commit 的 consts_exp_level_rule 提議的名稱是 `XP_PER_LEVEL`；本單位改用 `EXP_` 前綴，與同一個 enum 的 `EXP_GAIN_PER_ACTION_MAX` 和 `runtime_char.exp` 欄位一致（提議不是定義，HEAD 中沒有 `XP_PER_LEVEL`）。 |

**4. 畫面位址（1 筆）。** fd2_process_xp_and_level_up_for_char 學會法術訊息的起始位址 0x1E3B4-0x1E3C3 算的是「EBP × 0x17C0 + 0xA951F」（EBP 是 fd2_roll_stat_gain_and_show_message 回傳的行號，0x1E4CF），0x1E3C8 推入當 fd2_display_dialog_scene 的第 3 個參數。0xA951F 是 0xA0000 + 119 × 320 + 95，與同一個函式 0x1E347 的 0x1E8 訊息、fd2_roll_stat_gain_and_show_message 已寫成的 `PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 95, 119)` 是同一個框，依 src_conventions.md「畫面位址」寫成 `PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 95, 119)`。行距 0x17C0 不是本單位的紀錄，保留字面（見「後續事項」第 7 項）。

**5. 退回的 3 筆。**

- I:0001aac7:1（0x1AAC7 `CMP dword ptr [ESP],0x1`）：fd2_text_dialog_typewriter_loop（0x19953，定義在 `src/dialog/dialog.c`）的回傳碼，回傳值的詞彙屬於該函式所在的單位，退回 `rest_dialog_dialog`；已 commit 的 object2_00053a81 對同一個函式的回傳碼（0x19DA3）也這樣退回。
- I:0001acd4:1（0x1ACD4 `CMP EAX,-0x1`）：fd2_add_item_to_inventory（0x1BB8C，定義在 `src/ui_menu/status.c`）的「背包已滿」回傳值，退回該函式所在的 `rest_ui_menu_status`。
- D:0001a63d:1（0x1A63D `LEA EAX,[ESI+0x53]`）：fd2_run_full_turn_cycle 回合數動畫第 ESI 格的精靈索引 0x53 + ESI，0x1A640 推入當 fd2_alloc_and_blit_indexed_sprite_chunk（0x15F0E，0x1A655）的第 6 個參數，精靈表是 [0x53A81]（0x1A64F）。UI 精靈表的精靈索引屬於 `consts_ui_sprite_index`。

## 型別、長度、邊界與依據

- 不新增 struct、陣列或全域；新增的常數都只出現在運算式中，沒有儲存位置以它們取值，所以不加 `/* enum */` 註解。
- `enum char_idx_sentinel` 有負值成員，是有號 `int`；兩處是 `return CHAR_IDX_NONE;`（函式回傳 `int`），與 `return -1;` 相同。
- 以下各 enum 都沒有負值成員，9.5a 把它們的常數當無號（src_conventions.md「enum 常數用在有號比較時要轉型」）：
  - `CHAPTER_TURN_EVENT_COUNT`：0x1A82B 是有號 JGE，`int i` 的比較寫成 `i < (int)CHAPTER_TURN_EVENT_COUNT`。
  - `SPELL_LEARNING_PAIR_COUNT`：0x1E372 是有號 JGE，src/ 左邊已是 `(int)spell_pair_iter`，寫成 `(int)spell_pair_iter < (int)SPELL_LEARNING_PAIR_COUNT`。
  - `EXP_PER_LEVEL`：0x1E419 是有號 JL。src/ 現在的迴圈條件是 `remaining_xp > 99`（`int`），為了保證 codegen 不變，保留比較運算子，寫成 `remaining_xp > (int)EXP_PER_LEVEL - 1`（常數摺成 99，與現在逐字等價）。減法寫成 `remaining_xp - (int)EXP_PER_LEVEL`（`int` 運算，與 `- 100` 相同）。
  - `STATUS_POISON_DAMAGE_DIVISOR`：src/ 的被除數是 `(uint32)` 的 HP 上限（函式標頭已說明以無號除法等價於原版的有號 IDIV，被除數來自 0x1A8B3 的 `MOVZX`，非負），除數換成無號常數後運算型別不變（`uint32 / 10` 本來就是無號除法），不轉型。
  - `CHAPTER_EVENT_HANDLER_NONE`、`DROP_*`、`TILE_ATTR_PICKUP_MASK` 只用在相等比較與 `&`（0x13A87 JZ、0x1AB93／0x1AC08／0x1AC29 JNZ、0x13A64 `TEST` byte），號性不影響指令。
  - `GAME_TEXT_ITEM_NAME_BASE`、`GAME_TEXT_SPELL_NAME_BASE`、`GAME_TEXT_STATUS_ENDED_BASE` 加到 `uint32` 上（`entry_value`、`spell_id`、`(uint32)timer_slot`），運算型別不變。
- Ghidra 端既有 enum 的大小：`exp_rule` 1 byte（0x64 放得下）、`status_effect_rule` 1 byte（0xA 放得下）、`game_text_page` 2 byte（0x1B9、0x1E1 放得下），都不必改大小（`get_enum_values` 查得）。
- 邊界：法術名稱頁 0x1B9～0x1DC（法術 ID 0x00～0x23）；狀態結束頁 0x1E1～0x1E6（`status_slot` 0～5，0x1A97F 的上限 6 不含）；回合事件 16 項；法術配對 6 組；寶物種類欄是 `tile_attribute.flags` 的位元 5～6。

## 後續事項

本單位沒有分派的後續事項（followups.tsv 是空的）。已寫的其他設計紀錄的「交出的事項」中指名本單位的各項，逐項讀 asm 核對：

1. `character_growth`（0x1E4D9）第（1）項：I:0001e4d9:1 已由 character_growth 認領為 `SPELL_LEARNING_IDX_NONE`，HEAD 的 src/ 已是這個寫法，本單位不處理（0x1E4D5 讀 `spell_learning_idx`、0x1E4D9 `CMP EAX,0xff`）。第（2）（3）項是 fd2_roll_stat_gain_and_show_message 與 fd2_process_xp_and_level_up_for_char 的函式標頭與 plate 文字，屬於逐函式改寫（第 36 張）；本單位不動函式標頭，見「交出的事項」（0x1E2F8-0x1E2FD）。
2. `consts_exp_level_rule`（I:0001e3ee:1、I:0001e414:1）：成立，由本單位認領，加 `EXP_PER_LEVEL` 進 `enum exp_rule`（名稱改用 `EXP_` 前綴的理由見「設計」第 3 項）；迴圈條件保留 `>` 的形式，寫成 `> (int)EXP_PER_LEVEL - 1`，FD2.EXE 不變。依據：0001e3ee, 0001e414, 0001e419
3. `object2_000514ca`（0x13A87）：成立，寫 `CHAPTER_EVENT_HANDLER_NONE`（「設計」第 1 項）。依據：00013a7f, 00013a87, 00013a8d, 00013a95
4. `object2_00053a4d`（I:0001a828:1）：成立，寫 `CHAPTER_TURN_EVENT_COUNT`（有號比較加 `(int)` 轉型）。依據：0001a823, 0001a828, 0001a82b
5. `object3_00060000`（I:0001e36f:1）：成立，寫 `(int)SPELL_LEARNING_PAIR_COUNT`。該則提到的 M:0001e376:R、M:0001e384:R 不在本單位的候選中，src/ 這兩處仍以 `pSpellLearn[spell_pair_iter * 2]`、`[... * 2 + 1]` 存取（`pSpellLearn` 是 `uint8 *`），改成 `spell_learning_pair` 欄位要改區域變數的型別，屬於逐函式改寫，本單位不動。依據：0001e36f, 0001e376, 0001e384
6. `runtime_char`（I:0001ab90:1、I:0001ac05:1、I:0001ac26:1）：成立，寫 `DROP_GOLD`、`DROP_EVENT`、`DROP_DIALOG`。依據：0001ac70, 0001ab90, 0001ac05, 0001ac26
7. `param_fd2_display_dialog_scene_2`、`param_fd2_display_dialog_scene_7`、`params_battle_btl_turn`（I:0001e3c3:1，0x1E3C3）：起點 0xA951F 成立，寫 `PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 95, 119)`。行距 0x17C0（= `DIALOG_LINE_HEIGHT * SCREEN_PITCH`，由 0x1E3B4-0x1E3C0 的移位與減法組成）不是本單位的紀錄，保留字面，與 HEAD 中 fd2_roll_stat_gain_and_show_message 同一式的寫法一致。params_battle_btl_turn 說訊息行號可以是 `PORTRAIT_DIALOG_TEXT_LAST_LINE`：不成立，0x1E3B4 的 EBP 是 0x1E4CF `MOV EBP,EAX` 保存的 fd2_roll_stat_gain_and_show_message 回傳值，是變數，沒有常數可具名。依據：0001e3b4-0001e3c8, 0001e4cf
8. `rest_anim_aniwalk`（`fd2_check_tile_event_post_action` 的 `(tile_buf[4] & 0x60) == 0`）：成立，寫 `TILE_ATTR_PICKUP_MASK`，定義段逐字照抄。依據：00012e8e, 00013a64, 00013a69
9. `rest_battle_btl_ai`（0x12C58、0x12CE1）：成立，兩個 `return -1;` 寫 `return CHAR_IDX_NONE;`，定義段逐字照抄。依據：00012c53, 00012c58, 00012cac, 00012ce1
10. `consts_fdtxt_page`（其他名稱表的基底，spell_id + 0x1B9）：成立，本單位持有 D:0001e389:1，加 `GAME_TEXT_SPELL_NAME_BASE` 進 `enum game_text_page`。依據：0001e384, 0001e389, 0001e38f

## 重大翻案

- `src/battle/btl_turn.c` fd2_check_tile_event_post_action 的函式標頭說它略過「動畫事件格」與「沒有地形類別的格子」，兩者都不對：0x60 是寶物種類欄，略過的是放了寶箱或埋藏寶物的格子；讀出的 +2 word 是地圖格的事件號（`battle_tile.flags` 的低 5 bit），不是地形類別，事件號 0 才略過。依據：00012e6d-00012e79, 00013a64, 00013a6b-00013a72

## 交出的事項

- 給第 36 張（逐函式改寫），`src/battle/btl_turn.c` fd2_check_tile_event_post_action：函式標頭「Skips animated event-tiles (tile_buf[4] & 0x60) and tiles with no terrain class. Otherwise indexes tile_event_data_table by (terrain_class - 1)」改成「略過寶物格（`TILE_ATTR_PICKUP_MASK`）與事件號 0 的格子，以事件號 − 1 索引 `chapter_battle_setup.step_events`」；區域變數 `terrain_class` 改名為事件號，`rec_addr + 0x33`／`+ 0x34` 改用 `step_events[].handler_idx`／`.trigger`。依據：00012e6d-00012e79, 00013a64, 00013a6b-00013a83
- 給第 36 張：character_growth 交給本單位的第（2）（3）項（fd2_roll_stat_gain_and_show_message 與 fd2_process_xp_and_level_up_for_char 的標頭與 plate 仍寫 `growth_pair[]`、`pGrowth+6` 等舊說法），本單位不動函式標頭，改寫這兩個函式時處理。依據：0001e2f8-0001e2fd
- 給 `rest_dialog_dialog`：本單位退回 I:0001aac7:1（0x1AAC7 `CMP dword ptr [ESP],0x1`，fd2_text_dialog_typewriter_loop 的回傳碼），src/ 的位置是 `src/battle/btl_turn.c` fd2_process_battle_drop_entries 的 `typewriter_result == 1`。
- 給 `rest_ui_menu_status`：本單位退回 I:0001acd4:1（0x1ACD4 `CMP EAX,-0x1`，fd2_add_item_to_inventory 的「背包已滿」回傳值），src/ 的位置是 `src/battle/btl_turn.c` fd2_process_battle_drop_entries 的 `add_result == -1`。
- 給 `consts_ui_sprite_index`：本單位退回 D:0001a63d:1（0x1A63D `LEA EAX,[ESI+0x53]`，回合數動畫的第一個 UI 精靈索引），src/ 的位置是 `src/battle/btl_turn.c` fd2_run_full_turn_cycle 的 `sprite_idx = (uint32)(step + 0x53);`。
- 給 `rest_spell_spellsel`（或持有 `src/spell/spellsel.c` 法術名稱頁的單位）：法術 ID + 0x1B9 請寫本單位加進 `enum game_text_page` 的 `GAME_TEXT_SPELL_NAME_BASE`，並照「## 套用」第 3 步的條件插入同一行；本單位沒有讀那一處的 asm。
- 給編排者：本單位逐字沿用兩個尚未審核的單位的共用定義——rest_battle_btl_ai 的 `enum char_idx_sentinel`（錨點 `/* ---- globals ---- */`）與 rest_anim_aniwalk 的 `enum tile_attribute_pickup`（錨點 `/* Battle tile map: FDFIELD.DAT resource chapter * 3, pointed to by`）。任一份在審核中改了名稱或段落文字，本紀錄的「## 套用」第 1、2 步與紀錄對應要跟著改，由編排者定案。

## 套用

**前置單位**：無。用到的既有名稱 `CHAPTER_EVENT_HANDLER_NONE`、`CHAPTER_TURN_EVENT_COUNT`、`SPELL_LEARNING_PAIR_COUNT`、`DROP_ITEM`、`DROP_GOLD`、`DROP_EVENT`、`DROP_DIALOG`、`GAME_TEXT_ITEM_NAME_BASE`、`PIXEL_ADDR`、`SCREEN_BASE`、`SCREEN_PITCH` 都已在 HEAD 的 header 中。第 1、2 步的段落可能已由同批的其他單位（rest_battle_btl_ai、rest_anim_aniwalk、rest_battle_btl_aitg、rest_ui_menu_menufld）先插入；第 3～6 步的成員也可能已由其他單位先插入：檔中還沒有就照步驟插入；已有就確認逐字相同後跳過；已有但文字不同就停下回報 blocked，不自行改寫。

src/ 的修改只加常數並以同值的常數換字面值，不改任何運算；FD2.EXE 預期逐 byte 不變，以 `apply.py gate` 判定（應為 identical）；任何一項使 FD2.EXE 改變時，還原那一項並回報，不自行改寫。行號是 HEAD 的行號，以引號中的原文定位；原文找不到或不只一處（另有註明的除外）就停下回報 blocked。函式標頭註解一律不動。

1. （共用定義，與 rest_battle_btl_ai 逐字相同）`src/include/battle.h`：檔中還沒有下面這一段就插在 `/* ---- globals ---- */` 這一行之前（前後各留一個空行）；已有就確認逐字相同後跳過，不同就停下回報 blocked。

   ```c
   /* Character slot index that names no unit: fd2_find_char_by_id_or_template
    * and fd2_find_char_at_cursor_pos return it when no living unit matches. */
   enum char_idx_sentinel {
       CHAR_IDX_NONE = -1
   };
   ```

2. （共用定義，與 rest_anim_aniwalk 逐字相同）`src/include/battle.h`：檔中還沒有 `enum tile_attribute_pickup` 時，在 `/* Battle tile map: FDFIELD.DAT resource chapter * 3, pointed to by` 這一行之前插入下面這一段（段後空一行）；已有就確認逐字相同後跳過，不同就停下回報 blocked：

```c
/* Pickup class of a tile: bits 5-6 of tile_attribute.flags. A tile with
 * either bit set holds a chapter_battle_setup.pickups[] entry, indexed by
 * its tile event number; the class picks the prompt of
 * fd2_handle_tile_event_interaction, and only chests are redrawn open once
 * taken (fd2_tick_tile_event_animations). */
enum tile_attribute_pickup {
    TILE_ATTR_PICKUP_MASK   = 0x60,
    TILE_ATTR_PICKUP_CHEST  = 0x20,  /* chest: GAME_TEXT_CHEST_OPEN_PROMPT */
    TILE_ATTR_PICKUP_BURIED = 0x40   /* buried treasure: GAME_TEXT_TREASURE_DIG_PROMPT */
};

```

3. `src/include/dialog.h` `enum game_text_page`：
   - 檔中還沒有 `GAME_TEXT_SPELL_NAME_BASE` 時，在第 49 行 `    GAME_TEXT_SHOP_WELCOME              = 0x1B8,  /* "welcome, what do you need?" shop greeting */` 之後插入一行（已有就確認逐字相同後跳過，不同就停下回報 blocked）：
     `    GAME_TEXT_SPELL_NAME_BASE           = 0x1B9,  /* spell name page = spell_id + base (0x1B9-0x1DC) */`
   - 檔中還沒有 `GAME_TEXT_STATUS_ENDED_BASE` 時，在第 52 行 `    GAME_TEXT_BAG_FULL                  = 0x1E0,  /* "items are full" */` 之後插入一行（同上）：
     `    GAME_TEXT_STATUS_ENDED_BASE         = 0x1E1,  /* status-ended page = status_slot + base (0x1E1-0x1E6) */`
4. `src/include/common.h` `enum status_effect_rule`：檔中還沒有 `STATUS_POISON_DAMAGE_DIVISOR` 時，在第 136 行 `enum status_effect_rule {` 之後插入一行（同上）：
   `    STATUS_POISON_DAMAGE_DIVISOR = 0xA, /* 10: poison takes hp_max / this HP at the start of the unit's phase (fd2_tick_status_effects_and_show_messages) */`
5. `src/include/common.h` `enum exp_rule`：檔中還沒有 `EXP_PER_LEVEL` 時，在第 466 行 `enum exp_rule {` 之後插入一行（同上）：
   `    EXP_PER_LEVEL            = 0x64, /* 100: EXP that one level-up consumes (fd2_process_xp_and_level_up_for_char) */`
6. `src/battle/btl_turn.c`（只改下列程式碼行）：
   - fd2_tick_status_effects_and_show_messages 第 47 行 `            damage = (uint32)*(uint16 *)(pChar + 0x42) / 10;` 改成 `            damage = (uint32)*(uint16 *)(pChar + 0x42) / STATUS_POISON_DAMAGE_DIVISOR;`（0x1A8B7）。
   - 同函式第 87 行 `                            (uint32)timer_slot + 0x1E1,` 改成 `                            (uint32)timer_slot + GAME_TEXT_STATUS_ENDED_BASE,`（0x1A9E6）。第 73 行的 `timer_slot < 6` 不動。
   - fd2_find_char_at_cursor_pos 第 126 行 `    return -1;` 與 fd2_find_char_by_id_or_template 第 173 行 `    return -1;` 都改成 `    return CHAR_IDX_NONE;`（0x12C58、0x12CE1；這兩行原文相同，兩行都要改）。函式標頭的 `-1` 說明不動。
   - fd2_check_tile_event_post_action 第 256 行 `    if ((tile_buf[4] & 0x60) == 0) {` 改成 `    if ((tile_buf[4] & TILE_ATTR_PICKUP_MASK) == 0) {`（0x13A64）。
   - 同函式第 265 行 `            if (consequence_idx != 0xFF &&` 改成 `            if (consequence_idx != CHAPTER_EVENT_HANDLER_NONE &&`（0x13A87）。
   - fd2_fire_chapter_turn_events_for_phase 第 652 行 `    for (i = 0; i < 0x10; i++) {` 改成 `    for (i = 0; i < (int)CHAPTER_TURN_EVENT_COUNT; i++) {`（0x1A828）。
   - fd2_process_battle_drop_entries 第 714 行 `        if (entry_type == 0) {` 改成 `        if (entry_type == DROP_ITEM) {`；第 774 行 `        } else if (entry_type == 1) {` 改成 `        } else if (entry_type == DROP_GOLD) {`（0x1AB90）；第 790 行 `        } else if (entry_type == 2) {` 改成 `        } else if (entry_type == DROP_EVENT) {`（0x1AC05）；第 794 行 `        } else if (entry_type == 3) {` 改成 `        } else if (entry_type == DROP_DIALOG) {`（0x1AC26）。
   - 同函式第 719 行 `                entry_value + 0xB5;` 改成 `                entry_value + GAME_TEXT_ITEM_NAME_BASE;`（0x1AC88）。同函式的 `add_result == -1`、`typewriter_result == 1`（退回的兩筆）與 `fd2_delay_ms(100)`、`fd2_delay_ms(200)` 不動。
   - fd2_process_xp_and_level_up_for_char 第 949 行 `    while (remaining_xp > 99) {` 改成 `    while (remaining_xp > (int)EXP_PER_LEVEL - 1) {`（0x1E414）。
   - 同函式第 970 行 `            for (spell_pair_iter = 0; (int)spell_pair_iter < 6;` 改成 `            for (spell_pair_iter = 0; (int)spell_pair_iter < (int)SPELL_LEARNING_PAIR_COUNT;`（0x1E36F）。
   - 同函式第 976 行 `                        spell_id + 0x1B9;` 改成 `                        spell_id + GAME_TEXT_SPELL_NAME_BASE;`（0x1E389）。
   - 同函式第 980 行 `                        (uint32)row * 0x17C0 + 0xA951F,` 改成 `                        (uint32)row * 0x17C0 + PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 95, 119),`（0x1E3C3）。
   - 同函式第 987 行 `        remaining_xp = remaining_xp - 100;` 改成 `        remaining_xp = remaining_xp - (int)EXP_PER_LEVEL;`（0x1E3EE）。
   - fd2_run_full_turn_cycle 第 580 行的 `0x53`（退回）與第 847 行函式標頭中的 `0xA951F` 不動。
7. tests/ 沒有使用這些字面值所在的寫法，不必改；沒有改名。

Ghidra：新的 `enum char_idx_sentinel`、`enum tile_attribute_pickup` 由 `ghidra_apply.py` 依 battle.h 建在 `/fd2/battle`；`game_text_page`（`/fd2/dialog`）、`status_effect_rule`、`exp_rule`（`/fd2/common`）跟著 header 增加成員，大小不變。

### 手動

- 無（沒有全域、標籤、參數或欄位的修改）。

## Ghidra 標籤

| 位址 | 標籤 | 處置 | src/ 寫法 | 依據 |
| --- | --- | --- | --- | --- |

## 決定

| 位置 | 值 | 筆數 | src/ 寫法 | 依據 | 說明 |
| --- | --- | --- | --- | --- | --- |
| expr:INT_ADD | 0x64 | 2 | EXP_PER_LEVEL | 0001e3ee, 0001e414, 0001e419 | 升一級消耗的經驗值 100；有號比較，src/ 寫成 > (int)EXP_PER_LEVEL - 1 與 - (int)EXP_PER_LEVEL |
| const | 0x60 | 1 | TILE_ATTR_PICKUP_MASK | 00012e8e, 00013a64, 00013a69 | tile_attribute.flags 的寶物種類欄遮罩：寶物格不查踩格事件 |
| local:fd2_fire_chapter_turn_events_for_phase:entry_iter | 0x10 | 1 | CHAPTER_TURN_EVENT_COUNT | 0001a823, 0001a828, 0001a82b | chapter_battle_setup.turn_events 的項數；有號比較，src/ 寫成 (int)CHAPTER_TURN_EVENT_COUNT |
| local:fd2_process_xp_and_level_up_for_char:spell_pair_iter | 0x6 | 1 | SPELL_LEARNING_PAIR_COUNT | 0001e36f, 0001e372, 0001e376, 0001e384 | 一筆法術學習表項目的配對數；有號比較，src/ 寫成 (int)SPELL_LEARNING_PAIR_COUNT |
| m:b:local:fd2_process_battle_drop_entries:entry_iter+? | 0x1 | 1 | DROP_GOLD | 0001ac70, 0001ab90, 0001abfd | 掉落種類：金錢 |
| m:b:local:fd2_process_battle_drop_entries:entry_iter+? | 0x2 | 1 | DROP_EVENT | 0001ac05, 0001ac1a | 掉落種類：以參數索引章節事件處理表 |
| m:b:local:fd2_process_battle_drop_entries:entry_iter+? | 0x3 | 1 | DROP_DIALOG | 0001ac26, 0001ac42-0001ac49 | 掉落種類：以參數當章節文字頁顯示對話 |
| m:b:ptr:f:runtime_char[]+0x42 | 0xa | 1 | STATUS_POISON_DAMAGE_DIVISOR | 0001a8b3, 0001a8b7, 0001a8c1, 0001a8c8 | 中毒每回合傷害 = hp_max / 10 |
| m:f:tile_step_event.handler_idx | 0xff | 1 | CHAPTER_EVENT_HANDLER_NONE | 00013a7f, 00013a87, 00013a95 | 踩格事件沒有處理函式；與 data_fd2_chapter_pending_event_handler_idx 的「沒有」值同義 |
| ret:fd2_add_item_to_inventory | 0xffffffff | 1 | - | 0001accc, 0001acd4 | → rest_ui_menu_status：fd2_add_item_to_inventory 的背包已滿回傳值，詞彙屬於該函式所在的單位 |
| ret:fd2_find_char_at_cursor_pos | 0xffffffff | 1 | CHAR_IDX_NONE | 00012c27-00012c2d, 00012c53, 00012c58 | 游標位置上沒有活著的角色時回傳 −1，不是任何槽索引 |
| ret:fd2_find_char_by_id_or_template | 0xffffffff | 1 | CHAR_IDX_NONE | 00012cac, 00012cb2-00012cdf, 00012ce1 | 沒有活著的相符角色時回傳 −1，不是任何槽索引 |
| ret:fd2_roll_stat_gain_and_show_message | 0xa951f | 1 | PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 95, 119) | 0001e3b4-0001e3c8, 0001e347 | 右側肖像對話框文字區第 0 行的畫面位址（第 95 欄、第 119 列） |
| ret:fd2_text_dialog_typewriter_loop | 0x1 | 1 | - | 0001aac2, 0001aac7 | → rest_dialog_dialog：fd2_text_dialog_typewriter_loop 的回傳碼，詞彙屬於該函式所在的單位 |

## 個別決定

| key | src/ 寫法 | 說明 |
| --- | --- | --- |
| D:0001a63d:1 | - | → consts_ui_sprite_index 回合數動畫第一個 UI 精靈的索引 0x53（LEA EAX,[ESI+0x53] 推給 fd2_alloc_and_blit_indexed_sprite_chunk 第 6 個參數） |
| D:0001a9e6:1 | GAME_TEXT_STATUS_ENDED_BASE | 狀態結束訊息的文字頁基底：頁 = 狀態槽索引 + 0x1E1（Page 481～486） |
| D:0001ac88:1 | GAME_TEXT_ITEM_NAME_BASE | 道具名稱的文字頁基底：頁 = 道具 ID + 0xB5 |
| D:0001e389:1 | GAME_TEXT_SPELL_NAME_BASE | 法術名稱的文字頁基底：頁 = 法術 ID + 0x1B9 |

## 紀錄對應

| key | src/ 寫法 | 說明 |
| --- | --- | --- |
| I:00012c58:1 | CHAR_IDX_NONE | 游標位置上沒有活著的角色時回傳 −1，不是任何槽索引 |
| I:00012ce1:1 | CHAR_IDX_NONE | 沒有活著的相符角色時回傳 −1，不是任何槽索引 |
| I:00013a64:1 | TILE_ATTR_PICKUP_MASK | tile_attribute.flags 的寶物種類欄遮罩：寶物格不查踩格事件 |
| I:00013a87:1 | CHAPTER_EVENT_HANDLER_NONE | 踩格事件沒有處理函式；與 data_fd2_chapter_pending_event_handler_idx 的「沒有」值同義 |
| D:0001a63d:1 | - | → consts_ui_sprite_index 回合數動畫第一個 UI 精靈的索引 0x53（LEA EAX,[ESI+0x53] 推給 fd2_alloc_and_blit_indexed_sprite_chunk 第 6 個參數） |
| I:0001a828:1 | CHAPTER_TURN_EVENT_COUNT | chapter_battle_setup.turn_events 的項數；有號比較，src/ 寫成 (int)CHAPTER_TURN_EVENT_COUNT |
| I:0001a8b7:1 | STATUS_POISON_DAMAGE_DIVISOR | 中毒每回合傷害 = hp_max / 10 |
| D:0001a9e6:1 | GAME_TEXT_STATUS_ENDED_BASE | 狀態結束訊息的文字頁基底：頁 = 狀態槽索引 + 0x1E1（Page 481～486） |
| I:0001aac7:1 | - | → rest_dialog_dialog：fd2_text_dialog_typewriter_loop 的回傳碼，詞彙屬於該函式所在的單位 |
| I:0001ab90:1 | DROP_GOLD | 掉落種類：金錢 |
| I:0001ac05:1 | DROP_EVENT | 掉落種類：以參數索引章節事件處理表 |
| I:0001ac26:1 | DROP_DIALOG | 掉落種類：以參數當章節文字頁顯示對話 |
| D:0001ac88:1 | GAME_TEXT_ITEM_NAME_BASE | 道具名稱的文字頁基底：頁 = 道具 ID + 0xB5 |
| I:0001acd4:1 | - | → rest_ui_menu_status：fd2_add_item_to_inventory 的背包已滿回傳值，詞彙屬於該函式所在的單位 |
| I:0001e36f:1 | SPELL_LEARNING_PAIR_COUNT | 一筆法術學習表項目的配對數；有號比較，src/ 寫成 (int)SPELL_LEARNING_PAIR_COUNT |
| D:0001e389:1 | GAME_TEXT_SPELL_NAME_BASE | 法術名稱的文字頁基底：頁 = 法術 ID + 0x1B9 |
| I:0001e3c3:1 | PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 95, 119) | 右側肖像對話框文字區第 0 行的畫面位址（第 95 欄、第 119 列） |
| I:0001e3ee:1 | EXP_PER_LEVEL | 升一級消耗的經驗值 100；有號比較，src/ 寫成 > (int)EXP_PER_LEVEL - 1 與 - (int)EXP_PER_LEVEL |
| I:0001e414:1 | EXP_PER_LEVEL | 升一級消耗的經驗值 100；有號比較，src/ 寫成 > (int)EXP_PER_LEVEL - 1 與 - (int)EXP_PER_LEVEL |
