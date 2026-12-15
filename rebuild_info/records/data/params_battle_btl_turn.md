# params_battle_btl_turn
判斷者：agent-design
審核者：agent-review
審核結果：通過

## 設計

傳給 src/battle/btl_turn.c 中六個函式的參數常數，共 28 筆必要候選、20 組。依值的意義分成五類處理。

### 1. 格事件的觸發方式：新增 `enum tile_event_trigger`（field.h）

fd2_check_tile_event_post_action（0x13A44）的第 3 個參數只拿來與格事件紀錄 `tile_step_event` 的 +1 byte（`trigger`）比較相等：0x13A83 `MOVZX EAX,byte ptr [EAX+0x34]`（`step_events` 從區塊 +0x33 起，每項 2 byte，+0x34 是該項的 +1），0x13A8F `CMP EAX,dword ptr [ESP+0x14]`（0x13A4E `SUB ESP,0x8` 之後，[ESP+0x14] 是第 3 個參數），0x13A93 `JNZ` 不相等就不記下事件。呼叫者只傳兩種值：

| 常數 | 值 | 意義與依據 |
| --- | --- | --- |
| `TILE_EVENT_TRIGGER_STEP_ON` | 0 | 角色走進這一格：四個 fd2_walk_step_* 共用的尾段 0x13167 `PUSH 0x0`、0x13175 CALL 0x13A44（src/ 的四個呼叫） |
| `TILE_EVENT_TRIGGER_ACTION` | 1 | 角色在這一格上行動完：fd2_enemy_turn_action_dispatcher 的收尾 0x13E6C `PUSH 0x1`、0x13E77 CALL；fd2_player_action_menu_loop 行動成功的三個分支 0x18AE4、0x18B01、0x18B5B `PUSH 0x1`，各接 0x18AEF、0x18B0C、0x18B66 CALL |

- 放在 `src/include/field.h`，緊接在 `tile_step_event` 的斷言之後：值是格事件紀錄的欄位內容，`tile_step_event.trigger` 加上 `/* enum tile_event_trigger */`（1 byte 欄位，0x13A83 以 byte 讀取），Ghidra 的 enum 因此是 1 byte。
- 函式的第 3 個參數是 4 byte（0x13A8F 以 dword 比較），依 params_battle_btl_aisc.md 對 `enum team` 4 byte 參數的同樣考量，參數不加 `/* enum ... */`（ghidra_apply.py 不能把 1 byte 的 enum 套到 4 byte 的參數上），只把 src/ 的參數名改得說出它的意義；Ghidra 的參數型別不動。

### 2. 隊伍編號：沿用 `enum team`（common.h）

三個函式的第 1 個參數都是隊伍編號，三組都寫成 `TEAM_ENEMY`／`TEAM_NPC`／`TEAM_PLAYER`：

- **fd2_count_active_chars_for_team_filter**（0x1B5F1）：0x1B5FE 把第 1 個參數放進 EDI，0x1B623 `MOVZX EDX,byte ptr [EAX+0x6]`（`runtime_char.team`）、0x1B627 `CMP EDX,EDI`／0x1B629 `JNZ` 只計這個隊伍的角色。呼叫者 fd2_render_party_status_overview_content 0x1B516 `PUSH 0x0`、0x1B53A `PUSH 0x2`、0x1B55B `PUSH 0x1`，各接 CALL 0x1B5F1，結果當下一個數字的值。
- **fd2_tick_status_effects_and_show_messages**（0x1A866）：中毒段 0x1A89F `MOVZX EAX,byte ptr [ESI+0x6]`、0x1A8A3 `CMP EAX,dword ptr [ESP+0x14]`；計時段 0x1A984、0x1A988 同樣比較第 1 個參數與 `runtime_char.team`。呼叫者 fd2_run_full_turn_cycle 0x1A4CF `PUSH 0x1`、0x1A55C `PUSH 0x0`、0x1A795 `PUSH 0x2`。
- **fd2_fire_chapter_turn_events_for_phase**（0x1A813）：0x1A81F 把參數放進 ESI，0x1A84C `MOVZX EDX,byte ptr [EAX+0x5]`（回合事件 `chapter_turn_event` 的 +2 `phase`）、0x1A850 `CMP EDX,ESI`／`JNZ`。三個呼叫都緊接在同值的 fd2_tick_status_effects_and_show_messages 呼叫之前：0x1A4C5 `PUSH 0x1`／0x1A4C7 CALL 之後是 0x1A4CF `PUSH 0x1`／0x1A4D1 CALL 0x1A866，然後是 NPC 回合；0x1A552／0x1A55C 都推 0，然後是敵方回合；0x1A78B／0x1A795 都推 2，然後是我方回合。所以「階段」的值就是接下來要開始行動的隊伍編號，與同一處傳給狀態效果處理的隊伍值是同一個數，寫成 `enum team` 的常數。回合事件紀錄的 `phase` 欄位（uint8，0x1A84C 以 byte 讀取）加上 `/* enum team */`，與 `runtime_char.team` 一樣是 1 byte 的 `enum team`；函式的 4 byte 參數同第 1 部分的理由不加註明，名稱維持 `phase`（函式名也以 phase 稱呼它），註解寫明值是隊伍編號。

### 3. 能力成長訊息的文字頁：加進 `enum game_text_page`（dialog.h）

fd2_roll_stat_gain_and_show_message（0x1E529）的第 3 個參數在 0x1E599 `PUSH dword ptr [ESP+0x38]`（7 次 push 後，即入口的 [ESP+0x1C]，第 3 個參數）推入，0x1E59D 推入 `data_fd2_all_game_text_ptr`（0x53A7D），0x1E5A3 CALL 0x15F84 `fd2_display_dialog_scene`：是 FDTXT.DAT entry 0 的頁編號。兩個呼叫者各推五次，配對的能力值與成長範圍依序是 AP（+0x37 與成長 +0）、DP（+0x39、+2）、DX（+0x3E、+4）、HP 上限（+0x42、+6）、MP 上限（+0x46、+8）：fd2_process_xp_and_level_up_for_char 0x1E452、0x1E468、0x1E482、0x1E49C、0x1E4B6；fd2_execute_class_promotion_with_dialog 0x3168F、0x316A2、0x316B8、0x316CE、0x316E4。頁內容（assets/text/global_text.md Page 490-494）：

| 常數 | 值 | 頁內容 |
| --- | --- | --- |
| `GAME_TEXT_AP_INCREASED` | 0x1EA | 「力量上升〈數字〉點！」 |
| `GAME_TEXT_DP_INCREASED` | 0x1EB | 「耐力上升〈數字〉點！」 |
| `GAME_TEXT_DX_INCREASED` | 0x1EC | 「速度上升〈數字〉點！」 |
| `GAME_TEXT_HP_MAX_INCREASED` | 0x1ED | 「MHP上升〈數字〉點！」 |
| `GAME_TEXT_MP_MAX_INCREASED` | 0x1EE | 「MMP上升〈數字〉點！」 |

依 consts_fdtxt_page.md 的命名方式（`GAME_TEXT_<內容>`，同類的 `GAME_TEXT_MOVE_INCREASED`），插在 `GAME_TEXT_LEVEL_UP`（0x1E9）之後、`GAME_TEXT_TOWN_SIGN_BASE`（0x1EF）之前。

### 4. 肖像對話框文字區的行：新增 `PORTRAIT_DIALOG_TEXT_LAST_LINE`，起點用 `PIXEL_ADDR`

- **0xA951F（I:0001e593:1）**：0x1E584-0x1E590 把行號（EDI，第 4 個參數）乘 0x17C0（19 × `SCREEN_PITCH`），0x1E593 `ADD EAX,0xa951f`，0x1E598 推入當 fd2_display_dialog_scene 的輸出位址。0xA951F = `SCREEN_BASE` + 119 × 0x140 + 95，與 param_fd2_display_dialog_scene_2.md 定的同一個畫面位址（肖像對話框文字區第 0 行），沿用它的寫法 `PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 95, 119)`。乘 0x17C0 的部分（stride_part，不是必要候選）在 src/ 寫成 `(uint32)row_idx * (DIALOG_LINE_HEIGHT * SCREEN_PITCH)`，即 19 列 × 列距。
- **3（I:0001e562:1）**：0x1E562 `CMP EDI,0x3`／0x1E565 `JNZ`，相等時 0x1E567 `DEC EDI` 並 0x1E568 呼叫 0x16E24 fd2_scroll_portrait_dialog_text_up_one_line，再寫在第 2 行。捲動函式（0x16E24）把文字區上移 3 × 5 + 4 = 19 列（0x16E69-0x16EB5 每次上移 3 列做 5 次，0x16EBF-0x16F04 再上移 4 列），正好是一行（行距 `DIALOG_LINE_HEIGHT` 0x13）；移動的範圍是文字區起點以下 0x48 列加上每次清掉的第 0x48 列（0x16E96、0x16EA2 `LEA EAX,[ESI+0x5a00]`），容得下第 0～3 行（第 3 行從第 57 列起，16 列高的字到第 72 列）。第 3 行確實會被寫：fd2_process_xp_and_level_up_for_char 學會法術的訊息（0x1E3B4-0x1E3C3）以行號 EBP 直接算位址、不先捲動，而 EBP 在五次成長之後可以是 3（0x1E4CF `MOV EBP,EAX`）。所以文字區有 4 行，3 是最下面一行的行號；成長訊息遇到它就先捲動、寫在它的上一行。新增 `PORTRAIT_DIALOG_TEXT_LAST_LINE = 3`，加進 dialog.h 已有的 `enum portrait_dialog_text_geometry`。比較是相等比較（`JNZ`），號性不影響。改寫上一行的行號在原版是 0x1E567 `DEC EDI`（不是立即數）；src/（fd2_roll_stat_gain_and_show_message）寫成 `row_idx = PORTRAIT_DIALOG_TEXT_LAST_LINE - 1`，值同為 2（重建版編成 `MOV ESI,2`，行為相同）。

### 5. 保留字面：runtime_char 角色槽 0x30、0x33

fd2_chapter_event_handler_11__ch5_dialog_with_state 0x346D6 `PUSH 0x30`（第 1 個參數）、0x346D4 `PUSH 0x33`（第 2 個參數），0x346D8 CALL 0x3419C fd2_set_combat_aux_block_byte_d_low4_for_char_range；被呼叫端 0x341B0 以第 1 個參數當迴圈起點、0x341A8 以第 2 個參數當上限，逐一改寫這些 `runtime_char` 的 AI 類別。這是第 5 章出場資料決定的戰場角色槽範圍，不是全域角色編號；runtime_char.md 對角色槽的同類值決定保留字面（params_battle_battle.md 的 `8` 也沿用），本單位同樣保留 `0x30`、`0x33`（src/ 的現有寫法）。

## 型別、長度、邊界與依據

- 新增的都是整數常數，依 src_conventions 寫成 enum 常數；全部以 `PUSH imm` 傳入或在 `CMP reg,imm` 中比較相等，換成名稱不改編碼。
- `enum tile_event_trigger` 只註明在 `tile_step_event.trigger`（uint8，+1，0x13A83 MOVZX byte），Ghidra 由 `ghidra_apply.py` 在 `/fd2/field` 建立 1 byte 的 `tile_event_trigger`，並把 `tile_step_event` 的 `trigger` 欄位改成它。
- `chapter_turn_event.phase`（uint8，+2，0x1A84C MOVZX byte）加 `/* enum team */`；Ghidra 的 `/fd2/common/team` 已是 1 byte（`runtime_char.team` 等），`ghidra_apply.py` 把欄位改成它。
- 四個 4 byte 參數（fd2_check_tile_event_post_action 第 3 個、fd2_count_active_chars_for_team_filter、fd2_tick_status_effects_and_show_messages、fd2_fire_chapter_turn_events_for_phase 的第 1 個）維持 `uint32`、不註明 enum（0x13A8F、0x1B627、0x1A8A3、0x1A850 都是 dword 的相等比較，號性無從區分）。
- `GAME_TEXT_*_INCREASED` 以 `PUSH imm32` 傳入（0x1E452 等 10 處）；callee 原樣轉推（0x1E599）。
- `PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 95, 119)` 展開成 `((SCREEN_BASE) + (119) * (SCREEN_PITCH) + (95))`，摺成 0xA951F，與 `(uint32)row_idx * (DIALOG_LINE_HEIGHT * SCREEN_PITCH)`（0x13 × 0x140 = 0x17C0，0x1E584-0x1E590）相加，結果仍是 `ADD EAX,0xa951f`。
- 本單位沒有全域、沒有 Ghidra 資料項目，所以沒有「全域型別」一節。

## 後續事項

followups.tsv 沒有任何一則。

別的單位交給本單位的事項：以單位名稱 `params_battle_btl_turn`、本單位 28 筆候選的 key 與指令位址搜尋 rebuild_info/records/data/，沒有點名本單位的項目。交給 `rest_battle_btl_turn` 的各項（character_growth.md、consts_exp_level_rule.md、object2_000514ca.md、object2_00053a4d.md、param_fd2_display_dialog_scene_2.md 的 0x1E3C3）不是本單位的候選，不在這裡處理。

## 重大翻案

- src/battle/btl_turn.c fd2_fire_chapter_turn_events_for_phase 的註解把階段值說成「0 = enemy-turn start, 1 = end-of-player-turn, 2 = start-of-new-player-turn」，實際上階段值就是接下來要行動的隊伍編號：1 在 NPC 回合前、0 在敵方回合前、2 在我方回合前，三處都與緊接著傳給狀態效果處理的隊伍值相同（0x1A4C5／0x1A4CF、0x1A552／0x1A55C、0x1A78B／0x1A795），所以寫成 `TEAM_NPC`、`TEAM_ENEMY`、`TEAM_PLAYER`。

## 交出的事項

- **第 36 張（逐函式改寫）**：src/battle/btl_turn.c fd2_fire_chapter_turn_events_for_phase 的標頭註解「phase semantics: 0 = enemy-turn start, 1 = end-of-player-turn, 2 = start-of-new-player-turn」改成「the team whose turn starts next (`enum team`)」，參數可改名為 `team`（0x1A4C5、0x1A552、0x1A78B、0x1A84C-0x1A852）；fd2_check_tile_event_post_action 的標頭註解「expected_event_type discriminates the trigger source: 0 = … 1 = …」改用 `TILE_EVENT_TRIGGER_STEP_ON`／`TILE_EVENT_TRIGGER_ACTION`（0x13A8F）。本單位不動函式標頭。
- **rest_battle_btl_turn**：fd2_process_xp_and_level_up_for_char 學會法術訊息的位址 `(uint32)row * 0x17C0 + 0xA951F`（I:0001e3c3:1，0x1E3C3）與本單位 0x1E593 是同一個起點，可沿用 `PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 95, 119)`；那則訊息的行號可以是 `PORTRAIT_DIALOG_TEXT_LAST_LINE`（0x1E4CF、0x1E3B4-0x1E3C3）。

## 套用

只把字面值換成常數名、新增 enum 與註解，FD2.EXE 應逐 byte 不變；使 FD2.EXE 改變時還原並回報 blocked，不自行改寫。行號以本紀錄寫成時的 src/ 為準；已移動時以「函式名加原文」定位，只換本紀錄指明的那個字面值。本單位不依賴其他未 commit 單位。

### 1. src/include/field.h

(a) 在下面三行（HEAD 已有）

```c
ASSERT_OFFSET(tile_step_event, handler_idx, 0x00);
ASSERT_OFFSET(tile_step_event, trigger,     0x01);
ASSERT_SIZE(tile_step_event, 2);
```

之後、下一個 `typedef struct {` 之前插入（前後各空一行；這段在 `#pragma pack(1)` 範圍內也沒有關係，enum 不受 packing 影響）：

```c
/* Values of tile_step_event.trigger and of the third argument of
 * fd2_check_tile_event_post_action: how the unit reached the event tile. */
enum tile_event_trigger {
    TILE_EVENT_TRIGGER_STEP_ON = 0,  /* the unit walked onto the tile (every fd2_walk_step_*) */
    TILE_EVENT_TRIGGER_ACTION  = 1   /* the unit finished an action standing on the tile */
};
```

(b) `tile_step_event` 中的一行

```c
    uint8 trigger;       /* +1  matched against the third argument of fd2_check_tile_event_post_action */
```

換成

```c
    uint8 trigger;       /* +1  matched against the third argument of fd2_check_tile_event_post_action */ /* enum tile_event_trigger */
```

(c) `chapter_turn_event` 中的一行

```c
    uint8 phase;         /* +2  phase argument of fd2_fire_chapter_turn_events_for_phase it fires in */
```

換成

```c
    uint8 phase;         /* +2  phase argument of fd2_fire_chapter_turn_events_for_phase it fires in: the team whose turn starts next */ /* enum team */
```

### 2. src/include/dialog.h

(a) `enum game_text_page` 中，在下面這一行（HEAD 已有）

```c
    GAME_TEXT_LEVEL_UP                  = 0x1E9,  /* "level up" */
```

之後插入五行：

```c
    GAME_TEXT_AP_INCREASED              = 0x1EA,  /* "strength (AP) increased by <number>" */
    GAME_TEXT_DP_INCREASED              = 0x1EB,  /* "endurance (DP) increased by <number>" */
    GAME_TEXT_DX_INCREASED              = 0x1EC,  /* "speed (DX) increased by <number>" */
    GAME_TEXT_HP_MAX_INCREASED          = 0x1ED,  /* "max HP increased by <number>" */
    GAME_TEXT_MP_MAX_INCREASED          = 0x1EE,  /* "max MP increased by <number>" */
```

(b) `enum portrait_dialog_text_geometry` 中的一行

```c
    PORTRAIT_DIALOG_TEXT_WIDTH = 0xD0  /* 208 bytes per row */
```

換成

```c
    PORTRAIT_DIALOG_TEXT_WIDTH     = 0xD0,  /* 208 bytes per row */
    PORTRAIT_DIALOG_TEXT_LAST_LINE = 3      /* index of the bottom one of the four text lines (0-3), DIALOG_LINE_HEIGHT rows apart */
```

### 3. src/include/battle.h

- 第 234 行：`void fd2_check_tile_event_post_action(uint32 x, uint32 y, uint32 arg);` → `void fd2_check_tile_event_post_action(uint32 x, uint32 y, uint32 trigger);`

### 4. src/battle/btl_turn.c

- 第 246-247 行（fd2_check_tile_event_post_action 的定義）：參數名 `expected_event_type` 改成 `trigger`（`uint32 expected_event_type)` → `uint32 trigger)`），函式內 `event_type == expected_event_type` 改成 `event_type == trigger`。標頭註解不改。
- 第 515 行：`fd2_fire_chapter_turn_events_for_phase(1);` → `fd2_fire_chapter_turn_events_for_phase(TEAM_NPC);`
- 第 516 行：`fd2_tick_status_effects_and_show_messages(1);` → `fd2_tick_status_effects_and_show_messages(TEAM_NPC);`
- 第 541 行：`fd2_fire_chapter_turn_events_for_phase(0);` → `fd2_fire_chapter_turn_events_for_phase(TEAM_ENEMY);`
- 第 542 行：`fd2_tick_status_effects_and_show_messages(0);` → `fd2_tick_status_effects_and_show_messages(TEAM_ENEMY);`
- 第 618 行：`fd2_fire_chapter_turn_events_for_phase(2);` → `fd2_fire_chapter_turn_events_for_phase(TEAM_PLAYER);`
- 第 619 行：`fd2_tick_status_effects_and_show_messages(2);` → `fd2_tick_status_effects_and_show_messages(TEAM_PLAYER);`
- 第 875 行（fd2_roll_stat_gain_and_show_message）：`if (row_idx == 3) {` → `if (row_idx == PORTRAIT_DIALOG_TEXT_LAST_LINE) {`（下一行的 `row_idx = 2;` 不改）
- 第 882 行：`(uint32)row_idx * 0x17C0 + 0xA951F, SCREEN_PITCH, DIALOG_TEXT_FILL_COLOR,` → `(uint32)row_idx * 0x17C0 + PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 95, 119), SCREEN_PITCH, DIALOG_TEXT_FILL_COLOR,`（超過行寬時把 `SCREEN_PITCH, DIALOG_TEXT_FILL_COLOR,` 移到下一行，照該呼叫既有的縮排）
- 第 957、959、961、963、965 行（fd2_process_xp_and_level_up_for_char）：`0x1EA` → `GAME_TEXT_AP_INCREASED`、`0x1EB` → `GAME_TEXT_DP_INCREASED`、`0x1EC` → `GAME_TEXT_DX_INCREASED`、`0x1ED` → `GAME_TEXT_HP_MAX_INCREASED`、`0x1EE` → `GAME_TEXT_MP_MAX_INCREASED`。同函式第 973 行學會法術訊息的 `(uint32)row * 0x17C0 + 0xA951F` 不改（不是本單位的紀錄）。
- 標頭註解（第 847 行等）不改。

### 5. src/ui_menu/promote.c（fd2_execute_class_promotion_with_dialog）

- 第 377 行：`&growth->ap, 0x1ea, 1);` → `&growth->ap, GAME_TEXT_AP_INCREASED, 1);`
- 第 380 行：`&growth->dp, 0x1eb, row);` → `&growth->dp, GAME_TEXT_DP_INCREASED, row);`
- 第 383 行：`&growth->dx, 0x1ec, row);` → `&growth->dx, GAME_TEXT_DX_INCREASED, row);`
- 第 385 行：`(short *)&rt_chars[char_idx].hp_max, &growth->hp, 0x1ed, row);` → `(short *)&rt_chars[char_idx].hp_max, &growth->hp, GAME_TEXT_HP_MAX_INCREASED, row);`
- 第 387 行：`(short *)&rt_chars[char_idx].mp_max, &growth->mp, 0x1ee, row);` → `(short *)&rt_chars[char_idx].mp_max, &growth->mp, GAME_TEXT_MP_MAX_INCREASED, row);`
- 第 393 行的 `row * 0x17c0 + 0xa951f` 不改（不是本單位的紀錄）。

### 6. src/gfx/rndstat.c（fd2_render_party_status_overview_content）

- 第 982 行：`fd2_count_active_chars_for_team_filter(0);` → `fd2_count_active_chars_for_team_filter(TEAM_ENEMY);`
- 第 985 行：`fd2_count_active_chars_for_team_filter(2);` → `fd2_count_active_chars_for_team_filter(TEAM_PLAYER);`
- 第 988 行：`fd2_count_active_chars_for_team_filter(1);` → `fd2_count_active_chars_for_team_filter(TEAM_NPC);`

### 7. fd2_check_tile_event_post_action 的呼叫者

- src/anim/aniwalk.c 第 119、188、270、340 行（fd2_walk_step_down、fd2_walk_step_left、fd2_walk_step_up、fd2_walk_step_right 各一處）：`data_fd2_battle_cursor_world_y, 0);` → `data_fd2_battle_cursor_world_y, TILE_EVENT_TRIGGER_STEP_ON);`
- src/battle/btl_ai.c 第 726 行（fd2_enemy_turn_action_dispatcher）：`(uint32)pChar[0], (uint32)pChar[1], 1);` → `(uint32)pChar[0], (uint32)pChar[1], TILE_EVENT_TRIGGER_ACTION);`
- src/ui_menu/menu.c 第 411、433、448 行（fd2_player_action_menu_loop）：`fd2_check_tile_event_post_action(pchar->pos_x, pchar->pos_y, 1);` → `fd2_check_tile_event_post_action(pchar->pos_x, pchar->pos_y, TILE_EVENT_TRIGGER_ACTION);`

### 8. 檢查

- 每個 `.c` 只 include `fd2.h`，由它帶入 `common.h`、`field.h`、`dialog.h`、`gfx.h`，不需新增 include。
- tests/ 不需修改：本設計沒有改任何識別字名稱（參數改名只在 battle.h 原型與 btl_turn.c 定義）；tests/testglob.c 第 861 行的 fd2_roll_stat_gain_and_show_message 替身不動。
- 建置後 FD2.EXE 應與套用前逐 byte 相同（`apply.py gate` 應為 identical）；若不同就還原並回報 blocked。
- src/field/chevt1.c 第 736 行的 `0x30`、`0x33` 不改。

Ghidra 的 `enum tile_event_trigger`（`/fd2/field`，1 byte）、`enum game_text_page` 新增的五個成員與 `enum portrait_dialog_text_geometry` 新增的成員（`/fd2/dialog`）由 `ghidra_apply.py` 依 header 建立；它也依 header 把 `tile_step_event.trigger` 改成 `tile_event_trigger`、`chapter_turn_event.phase` 改成 `team`。

### 手動

- fd2_check_tile_event_post_action（0x13A44）：第 3 個參數改名為 `trigger`（型別維持 `uint`）。

## Ghidra 標籤

| 位址 | 標籤 | 處置 | src/ 寫法 | 依據 |
| --- | --- | --- | --- | --- |

## 決定

| 位置 | 值 | 筆數 | src/ 寫法 | 依據 | 說明 |
| --- | --- | --- | --- | --- | --- |
| param:fd2_check_tile_event_post_action#2 | 0x1 | 4 | TILE_EVENT_TRIGGER_ACTION | 00013a83, 00013a8f, 00013e6c, 00018ae4, 00018b01, 00018b5b | 格事件觸發方式：角色在格上行動完 |
| param:fd2_roll_stat_gain_and_show_message#2 | 0x1ea | 2 | GAME_TEXT_AP_INCREASED | 0001e452, 0003168f, 0001e599-0001e5a3 | entry 0 頁 0x1EA「力量上升〈數字〉點！」 |
| param:fd2_roll_stat_gain_and_show_message#2 | 0x1eb | 2 | GAME_TEXT_DP_INCREASED | 0001e468, 000316a2, 0001e599-0001e5a3 | entry 0 頁 0x1EB「耐力上升〈數字〉點！」 |
| param:fd2_roll_stat_gain_and_show_message#2 | 0x1ec | 2 | GAME_TEXT_DX_INCREASED | 0001e482, 000316b8, 0001e599-0001e5a3 | entry 0 頁 0x1EC「速度上升〈數字〉點！」 |
| param:fd2_roll_stat_gain_and_show_message#2 | 0x1ed | 2 | GAME_TEXT_HP_MAX_INCREASED | 0001e49c, 000316ce, 0001e599-0001e5a3 | entry 0 頁 0x1ED「MHP上升〈數字〉點！」 |
| param:fd2_roll_stat_gain_and_show_message#2 | 0x1ee | 2 | GAME_TEXT_MP_MAX_INCREASED | 0001e4b6, 000316e4, 0001e599-0001e5a3 | entry 0 頁 0x1EE「MMP上升〈數字〉點！」 |
| param:fd2_check_tile_event_post_action#2 | 0x0 | 1 | TILE_EVENT_TRIGGER_STEP_ON | 00013a83, 00013a8f, 00013167, 00013175 | 格事件觸發方式：角色走進格子（四個 fd2_walk_step_* 的共用尾段） |
| param:fd2_count_active_chars_for_team_filter#0 | 0x0 | 1 | TEAM_ENEMY | 0001b516, 0001b623-0001b629 | 隊伍編號，與 runtime_char.team 比較 |
| param:fd2_count_active_chars_for_team_filter#0 | 0x1 | 1 | TEAM_NPC | 0001b55b, 0001b623-0001b629 | 隊伍編號，與 runtime_char.team 比較 |
| param:fd2_count_active_chars_for_team_filter#0 | 0x2 | 1 | TEAM_PLAYER | 0001b53a, 0001b623-0001b629 | 隊伍編號，與 runtime_char.team 比較 |
| param:fd2_fire_chapter_turn_events_for_phase#0 | 0x0 | 1 | TEAM_ENEMY | 0001a552, 0001a55c, 0001a84c-0001a852 | 回合事件階段＝接下來行動的隊伍：敵方回合前，與同處傳給狀態效果處理的隊伍值相同 |
| param:fd2_fire_chapter_turn_events_for_phase#0 | 0x1 | 1 | TEAM_NPC | 0001a4c5, 0001a4cf, 0001a84c-0001a852 | 回合事件階段＝接下來行動的隊伍：NPC 回合前 |
| param:fd2_fire_chapter_turn_events_for_phase#0 | 0x2 | 1 | TEAM_PLAYER | 0001a78b, 0001a795, 0001a84c-0001a852 | 回合事件階段＝接下來行動的隊伍：我方回合前 |
| param:fd2_roll_stat_gain_and_show_message#3 | 0x3 | 1 | PORTRAIT_DIALOG_TEXT_LAST_LINE | 0001e562-0001e568, 00016e69-00016f04, 0001e3b4-0001e3c3 | 肖像對話框文字區最下面一行（共 4 行）的行號；成長訊息遇到它先捲動一行 |
| param:fd2_roll_stat_gain_and_show_message#3 | 0xa951f | 1 | PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 95, 119) | 0001e584-0001e598 | 肖像對話框文字區第 0 行的畫面位址，沿用 param_fd2_display_dialog_scene_2 的寫法 |
| param:fd2_set_combat_aux_block_byte_d_low4_for_char_range#0 | 0x30 | 1 | 0x30 | 000346d6, 000346d8, 000341b0 | 保留字面：第 5 章出場資料決定的 runtime_char 角色槽範圍起點，沿用 runtime_char.md 對角色槽的決定 |
| param:fd2_set_combat_aux_block_byte_d_low4_for_char_range#1 | 0x33 | 1 | 0x33 | 000346d4, 000346d8, 000341a8 | 保留字面：第 5 章出場資料決定的 runtime_char 角色槽範圍終點（含），沿用 runtime_char.md 對角色槽的決定 |
| param:fd2_tick_status_effects_and_show_messages#0 | 0x0 | 1 | TEAM_ENEMY | 0001a55c, 0001a89f-0001a8a7 | 隊伍編號，與 runtime_char.team 比較 |
| param:fd2_tick_status_effects_and_show_messages#0 | 0x1 | 1 | TEAM_NPC | 0001a4cf, 0001a89f-0001a8a7 | 隊伍編號，與 runtime_char.team 比較 |
| param:fd2_tick_status_effects_and_show_messages#0 | 0x2 | 1 | TEAM_PLAYER | 0001a795, 0001a89f-0001a8a7 | 隊伍編號，與 runtime_char.team 比較 |

## 個別決定

| key | src/ 寫法 | 說明 |
| --- | --- | --- |

## 紀錄對應

| key | src/ 寫法 | 說明 |
| --- | --- | --- |
| I:00013167:0 | TILE_EVENT_TRIGGER_STEP_ON | 格事件觸發方式：角色走進格子（四個 fd2_walk_step_* 的共用尾段） |
| I:00013e6c:0 | TILE_EVENT_TRIGGER_ACTION | 格事件觸發方式：角色在格上行動完 |
| I:00018ae4:0 | TILE_EVENT_TRIGGER_ACTION | 格事件觸發方式：角色在格上行動完 |
| I:00018b01:0 | TILE_EVENT_TRIGGER_ACTION | 格事件觸發方式：角色在格上行動完 |
| I:00018b5b:0 | TILE_EVENT_TRIGGER_ACTION | 格事件觸發方式：角色在格上行動完 |
| I:0001a4c5:0 | TEAM_NPC | 回合事件階段＝接下來行動的隊伍：NPC 回合前 |
| I:0001a4cf:0 | TEAM_NPC | 隊伍編號，與 runtime_char.team 比較 |
| I:0001a552:0 | TEAM_ENEMY | 回合事件階段＝接下來行動的隊伍：敵方回合前，與同處傳給狀態效果處理的隊伍值相同 |
| I:0001a55c:0 | TEAM_ENEMY | 隊伍編號，與 runtime_char.team 比較 |
| I:0001a78b:0 | TEAM_PLAYER | 回合事件階段＝接下來行動的隊伍：我方回合前 |
| I:0001a795:0 | TEAM_PLAYER | 隊伍編號，與 runtime_char.team 比較 |
| I:0001b516:0 | TEAM_ENEMY | 隊伍編號，與 runtime_char.team 比較 |
| I:0001b53a:0 | TEAM_PLAYER | 隊伍編號，與 runtime_char.team 比較 |
| I:0001b55b:0 | TEAM_NPC | 隊伍編號，與 runtime_char.team 比較 |
| I:0001e452:0 | GAME_TEXT_AP_INCREASED | entry 0 頁 0x1EA「力量上升〈數字〉點！」 |
| I:0001e468:0 | GAME_TEXT_DP_INCREASED | entry 0 頁 0x1EB「耐力上升〈數字〉點！」 |
| I:0001e482:0 | GAME_TEXT_DX_INCREASED | entry 0 頁 0x1EC「速度上升〈數字〉點！」 |
| I:0001e49c:0 | GAME_TEXT_HP_MAX_INCREASED | entry 0 頁 0x1ED「MHP上升〈數字〉點！」 |
| I:0001e4b6:0 | GAME_TEXT_MP_MAX_INCREASED | entry 0 頁 0x1EE「MMP上升〈數字〉點！」 |
| I:0001e562:1 | PORTRAIT_DIALOG_TEXT_LAST_LINE | 肖像對話框文字區最下面一行（共 4 行）的行號；成長訊息遇到它先捲動一行 |
| I:0001e593:1 | PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 95, 119) | 肖像對話框文字區第 0 行的畫面位址，沿用 param_fd2_display_dialog_scene_2 的寫法 |
| I:0003168f:0 | GAME_TEXT_AP_INCREASED | entry 0 頁 0x1EA「力量上升〈數字〉點！」 |
| I:000316a2:0 | GAME_TEXT_DP_INCREASED | entry 0 頁 0x1EB「耐力上升〈數字〉點！」 |
| I:000316b8:0 | GAME_TEXT_DX_INCREASED | entry 0 頁 0x1EC「速度上升〈數字〉點！」 |
| I:000316ce:0 | GAME_TEXT_HP_MAX_INCREASED | entry 0 頁 0x1ED「MHP上升〈數字〉點！」 |
| I:000316e4:0 | GAME_TEXT_MP_MAX_INCREASED | entry 0 頁 0x1EE「MMP上升〈數字〉點！」 |
| I:000346d4:0 | 0x33 | 保留字面：第 5 章出場資料決定的 runtime_char 角色槽範圍終點（含），沿用 runtime_char.md 對角色槽的決定 |
| I:000346d6:0 | 0x30 | 保留字面：第 5 章出場資料決定的 runtime_char 角色槽範圍起點，沿用 runtime_char.md 對角色槽的決定 |
