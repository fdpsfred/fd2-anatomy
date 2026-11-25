# param_fd2_play_sfx_with_handle
判斷者：agent-design
審核者：agent-review
審核結果：通過

## 設計

`fd2_play_sfx_with_handle`（0x25A96）的第 2 個參數是「第 1 個參數指向的音效庫」中的樣本索引：0x25ADC-0x25AE3 把它乘 4 加上音效庫起點，讀庫內 +6 起的位移表。同一個數字在不同的音效庫是不同的聲音，所以這個參數沒有單一的取值集合。本設計依音效庫分開處理，在 `src/include/audio.h` 新增兩個 enum：

**`enum sfx_index`：與音效庫無關的哨兵值。**

| 常數 | 值 | 意義與依據 |
| --- | --- | --- |
| SFX_STOP | -1 | 不是樣本：只停止、不播放。0x25AC7-0x25ACD 先無條件 AIL_stop_sample 停掉樣本 0，0x25AD5 `CMP dword ptr [ESP+0x14], -1`，相等時 0x25ADA 跳到 0x25B40 返回。`fd2_play_sfx_sample_from_bank`（0x25B45）對樣本 1 做同樣的事：0x25B76-0x25B7C 停止、0x25B84 與 −1 比較、0x25B89 跳到返回，所以同一個常數兩個函式共用 |

**`enum common_sfx`：共用音效庫的樣本索引。** 共用音效庫是 FDOTHER.DAT 第 0x1F 項，由 `main` 載入一次後整個執行期間都在（0x25C63 推入 0x1F、0x25C70 呼叫 `fd2_load_dat_resource`、0x25C78 存進 `data_fd2_audio_fdother_sfx_bank_buf_ptr`，0x53EEC），戰鬥、選單、對話、存檔等各子系統都從它播放。下表每個常數的名稱依「程式在哪裡播它」取（推論：名稱描述的是播放時機，樣本本身的內容沒有實際聆聽核對）。

| 常數 | 值 | 播放時機與依據（每處的第 1 個參數都是 `PUSH dword ptr [0x53EEC]`） |
| --- | --- | --- |
| COMMON_SFX_CURSOR_MOVE | 0x00 | 方向鍵移動游標：戰場游標（0x11A2B、0x11A4C、0x11A6D、0x11A8E，各自接著呼叫 fd2_cursor_move_up／down／left／right）、選目標（0x11799）、道具格（0x1BA4D 起 6 處）、法術清單（0x1D584 起 6 處）、章節交接選單（0x2CE81、0x2CEB3）、章節 intro 選單（0x2D7DB、0x2D80D）、商店（0x2DFA2 起 4 處）、隊員名單（0x2E7B8 起 4 處、0x2E9DC、0x2EA38）、招募畫面（0x31A83 起 4 處），共 35 處 |
| COMMON_SFX_CONFIRM | 0x01 | 章節交接選單按下確定（0x2CF24，選項 2 以外；這一處的播放次數是 3） |
| COMMON_SFX_TEXT_TICK | 0x02 | 對話逐字顯示的每一步（`fd2_portrait_blink_animation_step` 0x1653E，之後等 1 個 BIOS tick） |
| COMMON_SFX_DEATH | 0x03 | 死亡動畫開始（`fd2_play_death_animation_and_mark_dead` 0x1DDA2） |
| COMMON_SFX_HEAL | 0x04 | 休息回復 HP：AI 單位待機回復（`fd2_ai_pass_turn_with_heal` 0x14035）、回合結束時未行動單位的回復（`fd2_run_full_turn_cycle` 0x1A3D7） |
| COMMON_SFX_PANEL_SLIDE_IN | 0x05 | 面板滑入畫面：狀態畫面滑入的第 0xB 與第 5 格（0x17ED6）、法術面板滑回（0x17C4E）、存檔欄位面板滑入前（0x30607）、招募畫面滑入的第 0xB 與第 5 格（0x31A07） |
| COMMON_SFX_PANEL_SLIDE_OUT | 0x06 | 面板滑出畫面：狀態畫面的中間面板滑出前（0x17B26）、狀態畫面收尾的第 0 與第 7 格（0x17D1E）、招募畫面收尾的第 0 與第 7 格（0x31B6E） |
| COMMON_SFX_SELECT | 0x07 | 選取：在戰場選到可行動的我方單位、進行動選單前（`fd2_game_main_loop` 0x11932）；存檔欄位上下移動（0x306AD、0x306E9）；招募畫面按 Enter 切換選取（0x31A44，經 `fd2_play_sfx_sample_from_bank`） |
| COMMON_SFX_SETTINGS_DIALOG | 0x08 | 設定對話框滑入（0x1748D）與滑出（0x176CB）開始時各一次 |
| COMMON_SFX_FOOTSTEP | 0x09 | 走路的腳步聲，職業節奏類別 0（每 6 格）與 1（每 4 格）共用（`fd2_tick_walk_step_footstep_sfx` 0x2CA83） |
| COMMON_SFX_FOOTSTEP_STATUS_IMMUNE | 0x0A | `fd2_check_char_status_immunity` 回傳非 0 的單位的腳步聲，每 6 格（0x2CA3C） |
| COMMON_SFX_FOOTSTEP_SLOW | 0x0B | 其他節奏類別的腳步聲，每 9 格（0x2CABB） |
| COMMON_SFX_TREASURE | 0x0C | 取得地圖事件的寶物：敵方走到事件格取得（`fd2_enemy_turn_action_dispatcher` 0x13D0B）、我方確認開啟（`fd2_handle_tile_event_interaction` 0x191A1），兩處都經 `fd2_play_sfx_sample_from_bank` |

播放時機的敘述取自 src/ 中各呼叫處前後的程式碼；每一處的音效庫與索引都以 asm 核對（索引的 `PUSH imm8`、緊接的音效庫 `PUSH`、`CALL`）。0x07 與 0x0C 經 `fd2_play_sfx_sample_from_bank` 播放的 3 處不在本單位的候選中，但播放的是同一個共用庫的樣本（0x13D0D、0x191A3、0x31A46 都推入 [0x53EEC]），所以由本物件一併認領，寫在「個別決定」；`fd2_play_sfx_sample_from_bank` 的哨兵比較（0x25B84）同理。

**其他音效庫的索引保留字面值。** 其餘音效庫都是某一段演出自己載入、用完就釋放的專用庫，索引只在那一段程式碼裡有意義，而且庫的內容無法從程式碼說出，名稱只能重述數字（比照 `src_conventions.md`「文字 ID」說不出內容時保留數字的做法；呼叫處的第 1 個引數已寫明是哪個庫）：

- 法術音效庫 `data_fd2_audio_status_effect_sfx_handle_ptr`（0x53B13）：`fd2_load_status_effect_sfx` 載入 FDOTHER.DAT 第 0x50 項；樣本主要由資料表 `data_fd2_animation_spell_sfx_id_table` 依法術選出（0x1C650 `MOVZX` 讀出後 0x1C655 推入），程式碼中的字面值（0、1、2、3、5、7、8、0xA、0xB、0xD、0xF）是同一個索引空間裡依法術編號與畫格補播的樣本（例如 0x1C6B0-0x1C6BC：法術 0x16 的第 7 格播樣本 3）。`fd2_chapter_25_init` 把同一個全域改載入第 0x58 項（0x339E3 等 4 處播樣本 1），同一個全域在不同時候是不同的庫。
- 召喚與施法音效庫 `data_fd2_audio_summon_spell_sfx_bank_buf_ptr`（0x5411F）：依召喚術或法術載入不同的 FDOTHER.DAT 項目，索引 0～3 的意義隨載入的項目而定。
- 區域變數持有的庫：標題畫面（0x1FBCB、0x1FE76、0x1FE96、0x1FED5）、出場特效（0x32BC9）、戰鬥動畫未命中時的樣本 0（0x297A8）。
- 快速模式攻擊音效庫 `data_fd2_audio_speed_mode_attack_sfx_bank_buf_ptr`（0x53B0F，FDOTHER.DAT 第 0x40 項）：未命中時的樣本 4（0x1EA18）。

`fd2_play_sfx_with_handle` 的第 2 個參數維持 `int`，不加 `/* enum */` 註解：它的取值集合隨第 1 個參數而變，若註明成 `common_sfx`，Ghidra 會把其他音效庫的索引也顯示成共用庫的常數名。兩個 enum 因此沒有任何儲存位置註明，只提供常數名。

## 型別、長度、邊界與依據

- 參數寬度與號性：0x25AD5 `CMP dword ptr [ESP+0x14], -1` 是 dword 的相等比較，0x25ADC-0x25AE0 以 32 位元讀出後 `SHL EAX, 2`；沒有大小比較，號性無從由 asm 區分，維持 src/ 現有的 `int`（`fd2_play_sfx_sample_from_bank` 維持 `uint32`）。呼叫端全部以 `PUSH imm8`（符號擴展成 dword）傳入。
- SFX_STOP 寫成 −1：C 的 enum 常數必須能以 int 表示。傳給 `int` 參數時就是 −1；與 `uint32` 的 `sfx_id` 比較時（`fd2_play_sfx_sample_from_bank`）轉型成 0xFFFFFFFF，產生的 `PUSH -1`、`CMP dword ptr [..], -1` 與原版相同。
- `enum common_sfx` 沒有負值成員，9.5a 把它的常數當成無號；本設計中這些常數只當引數或指定給 `int` 區域變數（`fd2_tick_walk_step_footstep_sfx` 的 `sfx_id`），沒有任何比較，不涉及 `src_conventions.md` 的有號比較轉型規則。
- 邊界：函式不檢查索引上限（0x25ADC 起直接算位址）；共用庫實際有幾個樣本沒有由程式碼得知，表中只列程式碼以字面值使用的 0x00～0x0C。
- 兩個 enum 沒有被註明的儲存位置，Ghidra 端由腳本以放得下的最小大小建立在 `/fd2/audio`。

## 後續事項

本單位沒有分派的後續事項；已 commit 的其他設計紀錄的「交出的事項」中沒有指名本單位或本單位候選的項目。

## 重大翻案

無

## 交出的事項

- 給 `params_audio_audio`：`fd2_play_sfx_sample_from_bank` 第 2 個參數的候選中，哨兵比較 I:00025b84:1（0x25B84）與共用庫的 3 筆 I:00013d0b:0（0x13D0B）、I:000191a1:0（0x191A1）、I:00031a44:0（0x31A44）已由本物件認領（SFX_STOP、COMMON_SFX_TREASURE、COMMON_SFX_SELECT）。其餘候選的音效庫是召喚庫 [0x5411F] 或標題畫面的區域庫（例如 0x282B5、0x1FD1E），依本設計的原則是專用庫的索引，建議保留字面值。
- 給知識庫翻新：FDOTHER.DAT 第 0x1F 項（`main` 0x25C63-0x25C78 載入到 0x53EEC）是整個執行期間共用的音效庫，`enum common_sfx` 是它的樣本索引表；知識庫描述音效時可引用這組名稱。

## 套用

src/ 修改（只換常數名與加宣告，FD2.EXE 應逐 byte 不變）：

1. `src/include/audio.h`：在 `enum bgm_track { ... };` 之後、`/* ---- globals ---- */` 之前加入：

```c
/* Sample-index sentinel of fd2_play_sfx_with_handle and
 * fd2_play_sfx_sample_from_bank: both stop their sample slot and return
 * without starting a sample when the index is SFX_STOP. A real index selects
 * an entry of the bank passed as the first argument, so its meaning depends
 * on the bank; only the common bank has named indices (enum common_sfx). */
enum sfx_index {
    SFX_STOP = -1
};

/* Sample indices of the common SFX bank, FDOTHER.DAT[0x1F]
 * (data_fd2_audio_fdother_sfx_bank_buf_ptr), which main loads once and keeps
 * for the whole run. Named after where the code plays each sample. Banks that
 * one sequence loads and frees (spell, summon, title, cinematic banks) keep
 * literal indices. */
enum common_sfx {
    COMMON_SFX_CURSOR_MOVE            = 0x00, /* arrow-key cursor step in the battle map and every menu */
    COMMON_SFX_CONFIRM                = 0x01, /* confirm in the chapter-transition menu */
    COMMON_SFX_TEXT_TICK              = 0x02, /* each step of the dialog typewriter */
    COMMON_SFX_DEATH                  = 0x03, /* start of the death animation */
    COMMON_SFX_HEAL                   = 0x04, /* resting units recover HP */
    COMMON_SFX_PANEL_SLIDE_IN         = 0x05, /* a status / save / recruitment panel slides in */
    COMMON_SFX_PANEL_SLIDE_OUT        = 0x06, /* a status / recruitment panel slides out */
    COMMON_SFX_SELECT                 = 0x07, /* pick a unit to act, step the save-slot cursor, toggle a recruit */
    COMMON_SFX_SETTINGS_DIALOG        = 0x08, /* settings dialog slides open or closed */
    COMMON_SFX_FOOTSTEP               = 0x09, /* walk step, cadence classes 0 and 1 */
    COMMON_SFX_FOOTSTEP_STATUS_IMMUNE = 0x0A, /* walk step of units fd2_check_char_status_immunity accepts */
    COMMON_SFX_FOOTSTEP_SLOW          = 0x0B, /* walk step of the remaining cadence classes, every 9 frames */
    COMMON_SFX_TREASURE               = 0x0C  /* a unit takes a tile-event treasure */
};
```

2. `src/audio/audio.c`（只改程式碼，函式標頭註解不動，Ghidra 的 plate 因此不變）：
   - `fd2_stop_and_free_status_effect_sfx`：`data_fd2_audio_status_effect_sfx_handle_ptr, 0xFFFFFFFF, 1);` 改成 `data_fd2_audio_status_effect_sfx_handle_ptr, SFX_STOP, 1);`。
   - `fd2_play_sfx_with_handle`：`if (sfx_id == -1) return;` 改成 `if (sfx_id == SFX_STOP) return;`。
   - `fd2_play_sfx_sample_from_bank`：`if (sfx_id == 0xFFFFFFFF) return;` 改成 `if (sfx_id == (uint32)SFX_STOP) return;`。
3. 其餘呼叫 `fd2_play_sfx_with_handle` 而第 2 個引數是 −1 的 7 處，引數改成 `SFX_STOP`（第 1、3 個引數不動）：
   - `src/anim/aniend.c` `fd2_title_attract_and_main_menu` 第 326 行：`0xFFFFFFFF` → `SFX_STOP`。
   - `src/anim/anispell.c` `fd2_play_ani_file_animation_sequence` 第 94 行：`-1` → `SFX_STOP`；`fd2_play_spell_cast_sequence` 第 821 行：`-1` → `SFX_STOP`。
   - `src/spell/spellcin.c` `fd2_execute_special_attack_skill` 第 1270 行的呼叫（引數在第 1271 行）：`0xffffffff` → `SFX_STOP`；`fd2_execute_summon_spell_cast` 第 1546 行的呼叫（引數在第 1547 行）：`0xffffffff` → `SFX_STOP`。
   - `src/anim/anicine.c` `fd2_play_figani_char_intro_animation` 第 287 行：`-1` → `SFX_STOP`；`fd2_play_full_combat_cinematic` 第 581 行：`-1` → `SFX_STOP`。
4. 第 1 個引數是 `data_fd2_audio_fdother_sfx_bank_buf_ptr` 的 `fd2_play_sfx_with_handle` 呼叫，第 2 個引數的字面值逐一換成常數（行號是呼叫起始行；引數可能在下一行；第 3 個引數不動）：

| 檔案 | 函式 | 呼叫起始行 | 原引數 | 改成 |
| --- | --- | --- | --- | --- |
| src/input/input.c | fd2_wait_for_action_target_input | 674 | 0 | COMMON_SFX_CURSOR_MOVE |
| src/ui_menu/menu.c | fd2_game_main_loop | 233 | 7 | COMMON_SFX_SELECT |
| src/ui_menu/menu.c | fd2_game_main_loop | 282、287、292、297 | 0 | COMMON_SFX_CURSOR_MOVE |
| src/ui_menu/status.c | fd2_open_status_screen_with_slide_in | 221 | 5 | COMMON_SFX_PANEL_SLIDE_IN |
| src/ui_menu/status.c | fd2_open_char_status_screen | 277 | 6 | COMMON_SFX_PANEL_SLIDE_OUT |
| src/ui_menu/status.c | fd2_open_char_status_screen | 313 | 5 | COMMON_SFX_PANEL_SLIDE_IN |
| src/ui_menu/status.c | fd2_open_char_status_screen | 336 | 6 | COMMON_SFX_PANEL_SLIDE_OUT |
| src/ui_menu/status.c | fd2_inventory_grid_input_step | 880、885、889、894、898、906 | 0 | COMMON_SFX_CURSOR_MOVE |
| src/spell/spellsel.c | fd2_spell_select_input_loop | 230、235、240、245、250、258 | 0 | COMMON_SFX_CURSOR_MOVE |
| src/field/chtrans.c | fd2_chapter_transition_menu | 384、391 | 0 | COMMON_SFX_CURSOR_MOVE |
| src/field/chtrans.c | fd2_chapter_transition_menu | 406 | 1（後面的 3 不動） | COMMON_SFX_CONFIRM |
| src/ui_menu/chintro.c | fd2_chapter_intro_menu_input_loop | 42、49 | 0 | COMMON_SFX_CURSOR_MOVE |
| src/ui_menu/chintro.c | fd2_party_roster_single_select_loop | 594、610、624、632 | 0 | COMMON_SFX_CURSOR_MOVE |
| src/ui_menu/chintro.c | fd2_party_roster_class_select_loop | 736、752 | 0 | COMMON_SFX_CURSOR_MOVE |
| src/ui_menu/shop.c | fd2_shop_menu_input_loop | 93、111、126、134 | 0 | COMMON_SFX_CURSOR_MOVE |
| src/ui_menu/promote.c | fd2_run_recruitment_or_branch_screen | 787 | 5 | COMMON_SFX_PANEL_SLIDE_IN |
| src/ui_menu/promote.c | fd2_run_recruitment_or_branch_screen | 815、823、833、839 | 0 | COMMON_SFX_CURSOR_MOVE |
| src/ui_menu/promote.c | fd2_run_recruitment_or_branch_screen | 851 | 6 | COMMON_SFX_PANEL_SLIDE_OUT |
| src/dialog/dialog.c | fd2_portrait_blink_animation_step | 352 | 2 | COMMON_SFX_TEXT_TICK |
| src/anim/anicombt.c | fd2_play_death_animation_and_mark_dead | 529 | 3 | COMMON_SFX_DEATH |
| src/battle/btl_aitg.c | fd2_ai_pass_turn_with_heal | 357 | 4 | COMMON_SFX_HEAL |
| src/battle/btl_turn.c | fd2_run_full_turn_cycle | 481 | 4 | COMMON_SFX_HEAL |
| src/save/save.c | fd2_save_slot_selector_ui | 515 | 5 | COMMON_SFX_PANEL_SLIDE_IN |
| src/save/save.c | fd2_save_slot_selector_ui | 543、549 | 7 | COMMON_SFX_SELECT |
| src/ui_menu/menucfg.c | fd2_open_settings_dialog_with_slide | 136 | 8 | COMMON_SFX_SETTINGS_DIALOG |
| src/ui_menu/menucfg.c | fd2_close_settings_dialog_with_slide | 209 | 8 | COMMON_SFX_SETTINGS_DIALOG |

   行號以本紀錄寫成時的 src/ 為準；若已移動，以「該函式內第 1 個引數是 `data_fd2_audio_fdother_sfx_bank_buf_ptr`、第 2 個引數是該字面值的 `fd2_play_sfx_with_handle` 呼叫」定位，上列每個函式內符合的呼叫都要換。
5. `src/anim/aniui.c` `fd2_tick_walk_step_footstep_sfx`：區域變數 `sfx_id` 的四個指定改成常數（變數型別 `int` 不動，函式標頭註解不動）：第 52 行 `sfx_id = 10;` → `sfx_id = COMMON_SFX_FOOTSTEP_STATUS_IMMUNE;`；第 59 與第 62 行 `sfx_id = 9;` → `sfx_id = COMMON_SFX_FOOTSTEP;`；第 65 行 `sfx_id = 11;` → `sfx_id = COMMON_SFX_FOOTSTEP_SLOW;`。
6. 第 1 個引數是 `data_fd2_audio_fdother_sfx_bank_buf_ptr` 的 `fd2_play_sfx_sample_from_bank` 呼叫：
   - `src/battle/btl_ai.c` `fd2_enemy_turn_action_dispatcher` 第 644 行的呼叫（引數在第 645 行）：`0xc` → `COMMON_SFX_TREASURE`。
   - `src/ui_menu/menufld.c` `fd2_handle_tile_event_interaction` 第 83 行的呼叫（引數在第 84 行）：`0xc` → `COMMON_SFX_TREASURE`。
   - `src/ui_menu/promote.c` `fd2_run_recruitment_or_branch_screen` 第 804 行的呼叫（引數在第 805 行）：`7` → `COMMON_SFX_SELECT`。
7. 其他音效庫（第 1 個引數是 `data_fd2_audio_status_effect_sfx_handle_ptr`、`data_fd2_audio_summon_spell_sfx_bank_buf_ptr`、`data_fd2_audio_speed_mode_attack_sfx_bank_buf_ptr`、`data_fd2_audio_figani_sfx_bank_buf_ptr` 或區域變數）的呼叫，−1 以外的索引都不動。
8. `src/include/audio.h` 的原型不動（`fd2_play_sfx_with_handle(uint32, int, int)`、`fd2_play_sfx_sample_from_bank(uint32 bank_ptr, uint32 sfx_id, uint32 loop_count)`）。tests/ 沒有引用這些字面值的 src/ 寫法，不需修改。
9. 建置後 FD2.EXE 應與套用前逐 byte 相同（`apply.py gate` 應為 identical）。

Ghidra：`ghidra_apply.py` 依 header 在 `/fd2/audio` 建立 `sfx_index` 與 `common_sfx` 兩個 enum；沒有標籤、全域或函式簽章要改。

### 手動

無

## Ghidra 標籤

| 位址 | 標籤 | 處置 | src/ 寫法 | 依據 |
| --- | --- | --- | --- | --- |

## 決定

| 位置 | 值 | 筆數 | src/ 寫法 | 依據 | 說明 |
| --- | --- | --- | --- | --- | --- |
| param:fd2_play_sfx_with_handle#1 | 0x0 | 40 | COMMON_SFX_CURSOR_MOVE | 00011799, 00011a2b, 00011a4c, 00011a6d, 00011a8e, 0001ba4d, 0001ba6a, 0001ba95, 0001bab6, 0001bae6, 0001bb22, 0001d584, 0001d5a1, 0001d5cd, 0001d5ee, 0001d61f, 0001d653, 0002ce81, 0002ceb3, 0002d7db, 0002d80d, 0002dfa2, 0002e008, 0002e04d, 0002e078, 0002e7b8, 0002e816, 0002e85b, 0002e88b, 0002e9dc, 0002ea38, 00031a83, 00031aa9, 00031ad2, 00031af8, 0001179b, 00011a2d, 0001ba4f, 0001d586, 0002ce83, 0002d7dd, 0002dfa4, 0002e7ba, 0002e9de, 00031a85 | 35 筆的第 1 個參數都是 [0x53EEC]（共用音效庫），在方向鍵移動游標的分支播放；另外 5 筆的音效庫不是共用庫，列在個別決定 |
| param:fd2_play_sfx_with_handle#1 | 0x1 | 18 | 1 | 00026217, 00026516, 00026639, 00026b49, 00026e1a, 0002729c, 00027490, 0002757d, 000276a6, 00028334, 00028439, 0001c301, 0001fed5, 000339e3, 00033a0c, 00033a35, 00033a5e, 00026219, 00028336, 0001c303, 0001fed7, 000339e5 | 保留字面：17 筆的音效庫是用完就釋放的專用庫（召喚庫 [0x5411F] 11 筆、[0x53B13] 5 筆、標題庫 1 筆），索引只在該庫內有意義；共用庫的 1 筆列在個別決定 |
| param:fd2_play_sfx_with_handle#1 | 0xffffffff | 9 | SFX_STOP | 0001d502, 0001ff58, 0002058f, 00025ad5, 00027f24, 00028552, 00028a38, 000290cc, 0002b4cf, 00025ac7-00025ada | 哨兵值：0x25AC7-0x25ACD 先停止樣本 0，0x25AD5 與 −1 比較、相等就在 0x25ADA 跳到返回；8 個呼叫端都緊接在釋放音效庫之前，與音效庫是哪一個無關 |
| param:fd2_play_sfx_with_handle#1 | 0x2 | 8 | 2 | 0001fe76, 0001fe96, 0002186b, 00021aaa, 00026715, 00026920, 00026ebf, 0001fe78, 0002186d, 00026717 | 保留字面：7 筆是專用庫（標題庫 2、[0x53B13] 2、召喚庫 3）；共用庫的 1 筆列在個別決定 |
| param:fd2_play_sfx_with_handle#1 | 0xb | 6 | 0xb | 00021ae5, 00021ba5, 00022128, 0002215f, 0002467d, 00021ae7, 0002467f | 保留字面：5 筆是 [0x53B13] 法術音效庫的樣本 0xB；共用庫的 1 筆列在個別決定 |
| param:fd2_play_sfx_with_handle#1 | 0x5 | 5 | COMMON_SFX_PANEL_SLIDE_IN | 00017c4e, 00017ed6, 00030607, 00031a07, 00017c50, 00017ed8, 00030609, 00031a09 | 4 筆是共用庫，都在面板滑入畫面的迴圈之前或之中播放；[0x53B13] 的 1 筆列在個別決定 |
| param:fd2_play_sfx_with_handle#1 | 0x3 | 4 | 3 | 0001c6bc, 000265b1, 00026f57, 0001c656, 000265b3, 00026f59 | 保留字面：3 筆是專用庫（[0x53B13] 1、召喚庫 2）；共用庫的 1 筆列在個別決定 |
| param:fd2_play_sfx_with_handle#1 | 0x7 | 4 | COMMON_SFX_SELECT | 00011932, 000306ad, 000306e9, 00011934, 000306af, 000306eb | 3 筆是共用庫：選到可行動的我方單位（接著開行動選單）、存檔欄位上下移動；[0x53B13] 的 1 筆列在個別決定 |
| param:fd2_play_sfx_with_handle#1 | 0x4 | 3 | COMMON_SFX_HEAL | 00014035, 0001a3d7, 00014037, 0001a3d9 | 2 筆是共用庫，都在休息回復 HP 的畫面播放；[0x53B0F] 的 1 筆列在個別決定 |
| param:fd2_play_sfx_with_handle#1 | 0x6 | 3 | COMMON_SFX_PANEL_SLIDE_OUT | 00017b26, 00017d1e, 00031b6e, 00017b28, 00017d20, 00031b70 | 3 筆都是共用庫，在面板滑出畫面的迴圈之前或之中播放 |
| param:fd2_play_sfx_with_handle#1 | 0x8 | 3 | COMMON_SFX_SETTINGS_DIALOG | 0001748d, 000176cb, 0001748f, 000176cd | 2 筆是共用庫，設定對話框滑入與滑出各播一次；[0x53B13] 的 1 筆列在個別決定 |
| param:fd2_play_sfx_with_handle#1 | 0xa | 2 | COMMON_SFX_FOOTSTEP_STATUS_IMMUNE | 0002ca3c, 0002cabd | 共用庫的 1 筆（0x2CA3C 推入後跳到 0x2CABD 推入 [0x53EEC]）；[0x53B13] 的 1 筆列在個別決定 |
| param:fd2_play_sfx_with_handle#1 | 0x9 | 1 | COMMON_SFX_FOOTSTEP | 0002ca83, 0002cabd | 0x2CA83 推入後跳到 0x2CABD 推入 [0x53EEC] |
| param:fd2_play_sfx_with_handle#1 | 0xd | 1 | 0xd | 000217aa, 000217ac | 保留字面：[0x53B13] 法術音效庫的樣本 0xD |
| param:fd2_play_sfx_with_handle#1 | 0xf | 1 | 0xf | 0001c739, 0001c656 | 保留字面：[0x53B13] 法術音效庫的樣本 0xF（0x1C739 推入後跳到 0x1C656 推入 [0x53B13]） |

## 個別決定

| key | src/ 寫法 | 說明 |
| --- | --- | --- |
| I:000297a8:0 | 0 | 保留字面：音效庫是區域變數 [ESP+0xC4]（0x297B9 推入）的戰鬥動畫專用庫，不是共用庫 |
| I:0002b7c9:0 | 0 | 保留字面：音效庫是 [0x5411F]（0x2B7CB 推入），施法與召喚的專用庫 |
| I:0001d6da:0 | 0 | 保留字面：音效庫是 [0x53B13]（0x1D6DC 推入），法術音效庫 |
| I:0001fbcb:0 | 0 | 保留字面：音效庫是區域變數 [ESP+0x5C]（0x1FBCD 推入）的標題畫面專用庫 |
| I:00032bc9:0 | 0 | 保留字面：音效庫是區域變數 [ESP+8]（0x32BCB 推入）的出場特效專用庫 |
| I:0002cf24:0 | COMMON_SFX_CONFIRM | 共用庫 [0x53EEC]（0x2CF26 推入）；章節交接選單按下確定時播放 |
| I:0001653e:0 | COMMON_SFX_TEXT_TICK | 共用庫 [0x53EEC]（0x16540 推入）；對話逐字顯示的每一步播放 |
| I:0002cabb:0 | COMMON_SFX_FOOTSTEP_SLOW | 共用庫 [0x53EEC]（0x2CABD 推入）；每 9 個畫格一次的腳步聲 |
| I:0001c6d1:0 | 5 | 保留字面：0x1C6D3 跳到 0x1C656 推入 [0x53B13]，法術音效庫的樣本 5 |
| I:0001dda2:0 | COMMON_SFX_DEATH | 共用庫 [0x53EEC]（0x1DDA4 推入）；死亡動畫開始時播放 |
| I:0001c6e1:0 | 7 | 保留字面：0x1C6E3 跳到 0x1C656 推入 [0x53B13]，法術音效庫的樣本 7 |
| I:0001ea18:0 | 4 | 保留字面：音效庫是 [0x53B0F]（0x1EA1A 推入），快速模式的攻擊音效庫 |
| I:0001c6fd:0 | 8 | 保留字面：0x1C6FF 跳到 0x1C656 推入 [0x53B13]，法術音效庫的樣本 8 |
| I:0001c719:0 | 10 | 保留字面：0x1C71B 跳到 0x1C656 推入 [0x53B13]，法術音效庫的樣本 0xA |
| I:00025b84:1 | SFX_STOP | 不在候選中：fd2_play_sfx_sample_from_bank 的同一個哨兵值，0x25B76-0x25B89 停止樣本 1 後與 −1 比較、相等就返回 |
| I:00031a44:0 | COMMON_SFX_SELECT | 不在候選中：經 fd2_play_sfx_sample_from_bank 播放共用庫 [0x53EEC]（0x31A46 推入）的樣本 7，招募畫面切換選取 |
| I:00013d0b:0 | COMMON_SFX_TREASURE | 不在候選中：經 fd2_play_sfx_sample_from_bank 播放共用庫 [0x53EEC]（0x13D0D 推入）的樣本 0xC，敵方取得地圖事件的寶物 |
| I:000191a1:0 | COMMON_SFX_TREASURE | 不在候選中：經 fd2_play_sfx_sample_from_bank 播放共用庫 [0x53EEC]（0x191A3 推入）的樣本 0xC，我方確認開啟寶箱 |

## 紀錄對應

| key | src/ 寫法 | 說明 |
| --- | --- | --- |
| I:00011799:0 | COMMON_SFX_CURSOR_MOVE | 35 筆的第 1 個參數都是 [0x53EEC]（共用音效庫），在方向鍵移動游標的分支播放；另外 5 筆的音效庫不是共用庫，列在個別決定 |
| I:00011932:0 | COMMON_SFX_SELECT | 3 筆是共用庫：選到可行動的我方單位（接著開行動選單）、存檔欄位上下移動；[0x53B13] 的 1 筆列在個別決定 |
| I:00011a2b:0 | COMMON_SFX_CURSOR_MOVE | 35 筆的第 1 個參數都是 [0x53EEC]（共用音效庫），在方向鍵移動游標的分支播放；另外 5 筆的音效庫不是共用庫，列在個別決定 |
| I:00011a4c:0 | COMMON_SFX_CURSOR_MOVE | 35 筆的第 1 個參數都是 [0x53EEC]（共用音效庫），在方向鍵移動游標的分支播放；另外 5 筆的音效庫不是共用庫，列在個別決定 |
| I:00011a6d:0 | COMMON_SFX_CURSOR_MOVE | 35 筆的第 1 個參數都是 [0x53EEC]（共用音效庫），在方向鍵移動游標的分支播放；另外 5 筆的音效庫不是共用庫，列在個別決定 |
| I:00011a8e:0 | COMMON_SFX_CURSOR_MOVE | 35 筆的第 1 個參數都是 [0x53EEC]（共用音效庫），在方向鍵移動游標的分支播放；另外 5 筆的音效庫不是共用庫，列在個別決定 |
| I:00013d0b:0 | COMMON_SFX_TREASURE | 不在候選中：經 fd2_play_sfx_sample_from_bank 播放共用庫 [0x53EEC]（0x13D0D 推入）的樣本 0xC，敵方取得地圖事件的寶物 |
| I:00014035:0 | COMMON_SFX_HEAL | 2 筆是共用庫，都在休息回復 HP 的畫面播放；[0x53B0F] 的 1 筆列在個別決定 |
| I:0001653e:0 | COMMON_SFX_TEXT_TICK | 共用庫 [0x53EEC]（0x16540 推入）；對話逐字顯示的每一步播放 |
| I:0001748d:0 | COMMON_SFX_SETTINGS_DIALOG | 2 筆是共用庫，設定對話框滑入與滑出各播一次；[0x53B13] 的 1 筆列在個別決定 |
| I:000176cb:0 | COMMON_SFX_SETTINGS_DIALOG | 2 筆是共用庫，設定對話框滑入與滑出各播一次；[0x53B13] 的 1 筆列在個別決定 |
| I:00017b26:0 | COMMON_SFX_PANEL_SLIDE_OUT | 3 筆都是共用庫，在面板滑出畫面的迴圈之前或之中播放 |
| I:00017c4e:0 | COMMON_SFX_PANEL_SLIDE_IN | 4 筆是共用庫，都在面板滑入畫面的迴圈之前或之中播放；[0x53B13] 的 1 筆列在個別決定 |
| I:00017d1e:0 | COMMON_SFX_PANEL_SLIDE_OUT | 3 筆都是共用庫，在面板滑出畫面的迴圈之前或之中播放 |
| I:00017ed6:0 | COMMON_SFX_PANEL_SLIDE_IN | 4 筆是共用庫，都在面板滑入畫面的迴圈之前或之中播放；[0x53B13] 的 1 筆列在個別決定 |
| I:000191a1:0 | COMMON_SFX_TREASURE | 不在候選中：經 fd2_play_sfx_sample_from_bank 播放共用庫 [0x53EEC]（0x191A3 推入）的樣本 0xC，我方確認開啟寶箱 |
| I:0001a3d7:0 | COMMON_SFX_HEAL | 2 筆是共用庫，都在休息回復 HP 的畫面播放；[0x53B0F] 的 1 筆列在個別決定 |
| I:0001ba4d:0 | COMMON_SFX_CURSOR_MOVE | 35 筆的第 1 個參數都是 [0x53EEC]（共用音效庫），在方向鍵移動游標的分支播放；另外 5 筆的音效庫不是共用庫，列在個別決定 |
| I:0001ba6a:0 | COMMON_SFX_CURSOR_MOVE | 35 筆的第 1 個參數都是 [0x53EEC]（共用音效庫），在方向鍵移動游標的分支播放；另外 5 筆的音效庫不是共用庫，列在個別決定 |
| I:0001ba95:0 | COMMON_SFX_CURSOR_MOVE | 35 筆的第 1 個參數都是 [0x53EEC]（共用音效庫），在方向鍵移動游標的分支播放；另外 5 筆的音效庫不是共用庫，列在個別決定 |
| I:0001bab6:0 | COMMON_SFX_CURSOR_MOVE | 35 筆的第 1 個參數都是 [0x53EEC]（共用音效庫），在方向鍵移動游標的分支播放；另外 5 筆的音效庫不是共用庫，列在個別決定 |
| I:0001bae6:0 | COMMON_SFX_CURSOR_MOVE | 35 筆的第 1 個參數都是 [0x53EEC]（共用音效庫），在方向鍵移動游標的分支播放；另外 5 筆的音效庫不是共用庫，列在個別決定 |
| I:0001bb22:0 | COMMON_SFX_CURSOR_MOVE | 35 筆的第 1 個參數都是 [0x53EEC]（共用音效庫），在方向鍵移動游標的分支播放；另外 5 筆的音效庫不是共用庫，列在個別決定 |
| I:0001c301:0 | 1 | 保留字面：17 筆的音效庫是用完就釋放的專用庫（召喚庫 [0x5411F] 11 筆、[0x53B13] 5 筆、標題庫 1 筆），索引只在該庫內有意義；共用庫的 1 筆列在個別決定 |
| I:0001c6bc:0 | 3 | 保留字面：3 筆是專用庫（[0x53B13] 1、召喚庫 2）；共用庫的 1 筆列在個別決定 |
| I:0001c6d1:0 | 5 | 保留字面：0x1C6D3 跳到 0x1C656 推入 [0x53B13]，法術音效庫的樣本 5 |
| I:0001c6e1:0 | 7 | 保留字面：0x1C6E3 跳到 0x1C656 推入 [0x53B13]，法術音效庫的樣本 7 |
| I:0001c6fd:0 | 8 | 保留字面：0x1C6FF 跳到 0x1C656 推入 [0x53B13]，法術音效庫的樣本 8 |
| I:0001c719:0 | 10 | 保留字面：0x1C71B 跳到 0x1C656 推入 [0x53B13]，法術音效庫的樣本 0xA |
| I:0001c739:0 | 0xf | 保留字面：[0x53B13] 法術音效庫的樣本 0xF（0x1C739 推入後跳到 0x1C656 推入 [0x53B13]） |
| I:0001d502:0 | SFX_STOP | 哨兵值：0x25AC7-0x25ACD 先停止樣本 0，0x25AD5 與 −1 比較、相等就在 0x25ADA 跳到返回；8 個呼叫端都緊接在釋放音效庫之前，與音效庫是哪一個無關 |
| I:0001d584:0 | COMMON_SFX_CURSOR_MOVE | 35 筆的第 1 個參數都是 [0x53EEC]（共用音效庫），在方向鍵移動游標的分支播放；另外 5 筆的音效庫不是共用庫，列在個別決定 |
| I:0001d5a1:0 | COMMON_SFX_CURSOR_MOVE | 35 筆的第 1 個參數都是 [0x53EEC]（共用音效庫），在方向鍵移動游標的分支播放；另外 5 筆的音效庫不是共用庫，列在個別決定 |
| I:0001d5cd:0 | COMMON_SFX_CURSOR_MOVE | 35 筆的第 1 個參數都是 [0x53EEC]（共用音效庫），在方向鍵移動游標的分支播放；另外 5 筆的音效庫不是共用庫，列在個別決定 |
| I:0001d5ee:0 | COMMON_SFX_CURSOR_MOVE | 35 筆的第 1 個參數都是 [0x53EEC]（共用音效庫），在方向鍵移動游標的分支播放；另外 5 筆的音效庫不是共用庫，列在個別決定 |
| I:0001d61f:0 | COMMON_SFX_CURSOR_MOVE | 35 筆的第 1 個參數都是 [0x53EEC]（共用音效庫），在方向鍵移動游標的分支播放；另外 5 筆的音效庫不是共用庫，列在個別決定 |
| I:0001d653:0 | COMMON_SFX_CURSOR_MOVE | 35 筆的第 1 個參數都是 [0x53EEC]（共用音效庫），在方向鍵移動游標的分支播放；另外 5 筆的音效庫不是共用庫，列在個別決定 |
| I:0001d6da:0 | 0 | 保留字面：音效庫是 [0x53B13]（0x1D6DC 推入），法術音效庫 |
| I:0001dda2:0 | COMMON_SFX_DEATH | 共用庫 [0x53EEC]（0x1DDA4 推入）；死亡動畫開始時播放 |
| I:0001ea18:0 | 4 | 保留字面：音效庫是 [0x53B0F]（0x1EA1A 推入），快速模式的攻擊音效庫 |
| I:0001fbcb:0 | 0 | 保留字面：音效庫是區域變數 [ESP+0x5C]（0x1FBCD 推入）的標題畫面專用庫 |
| I:0001fe76:0 | 2 | 保留字面：7 筆是專用庫（標題庫 2、[0x53B13] 2、召喚庫 3）；共用庫的 1 筆列在個別決定 |
| I:0001fe96:0 | 2 | 保留字面：7 筆是專用庫（標題庫 2、[0x53B13] 2、召喚庫 3）；共用庫的 1 筆列在個別決定 |
| I:0001fed5:0 | 1 | 保留字面：17 筆的音效庫是用完就釋放的專用庫（召喚庫 [0x5411F] 11 筆、[0x53B13] 5 筆、標題庫 1 筆），索引只在該庫內有意義；共用庫的 1 筆列在個別決定 |
| I:0001ff58:0 | SFX_STOP | 哨兵值：0x25AC7-0x25ACD 先停止樣本 0，0x25AD5 與 −1 比較、相等就在 0x25ADA 跳到返回；8 個呼叫端都緊接在釋放音效庫之前，與音效庫是哪一個無關 |
| I:0002058f:0 | SFX_STOP | 哨兵值：0x25AC7-0x25ACD 先停止樣本 0，0x25AD5 與 −1 比較、相等就在 0x25ADA 跳到返回；8 個呼叫端都緊接在釋放音效庫之前，與音效庫是哪一個無關 |
| I:000217aa:0 | 0xd | 保留字面：[0x53B13] 法術音效庫的樣本 0xD |
| I:0002186b:0 | 2 | 保留字面：7 筆是專用庫（標題庫 2、[0x53B13] 2、召喚庫 3）；共用庫的 1 筆列在個別決定 |
| I:00021aaa:0 | 2 | 保留字面：7 筆是專用庫（標題庫 2、[0x53B13] 2、召喚庫 3）；共用庫的 1 筆列在個別決定 |
| I:00021ae5:0 | 0xb | 保留字面：5 筆是 [0x53B13] 法術音效庫的樣本 0xB；共用庫的 1 筆列在個別決定 |
| I:00021ba5:0 | 0xb | 保留字面：5 筆是 [0x53B13] 法術音效庫的樣本 0xB；共用庫的 1 筆列在個別決定 |
| I:00022128:0 | 0xb | 保留字面：5 筆是 [0x53B13] 法術音效庫的樣本 0xB；共用庫的 1 筆列在個別決定 |
| I:0002215f:0 | 0xb | 保留字面：5 筆是 [0x53B13] 法術音效庫的樣本 0xB；共用庫的 1 筆列在個別決定 |
| I:0002467d:0 | 0xb | 保留字面：5 筆是 [0x53B13] 法術音效庫的樣本 0xB；共用庫的 1 筆列在個別決定 |
| I:00025ad5:1 | SFX_STOP | 哨兵值：0x25AC7-0x25ACD 先停止樣本 0，0x25AD5 與 −1 比較、相等就在 0x25ADA 跳到返回；8 個呼叫端都緊接在釋放音效庫之前，與音效庫是哪一個無關 |
| I:00025b84:1 | SFX_STOP | 不在候選中：fd2_play_sfx_sample_from_bank 的同一個哨兵值，0x25B76-0x25B89 停止樣本 1 後與 −1 比較、相等就返回 |
| I:00026217:0 | 1 | 保留字面：17 筆的音效庫是用完就釋放的專用庫（召喚庫 [0x5411F] 11 筆、[0x53B13] 5 筆、標題庫 1 筆），索引只在該庫內有意義；共用庫的 1 筆列在個別決定 |
| I:00026516:0 | 1 | 保留字面：17 筆的音效庫是用完就釋放的專用庫（召喚庫 [0x5411F] 11 筆、[0x53B13] 5 筆、標題庫 1 筆），索引只在該庫內有意義；共用庫的 1 筆列在個別決定 |
| I:000265b1:0 | 3 | 保留字面：3 筆是專用庫（[0x53B13] 1、召喚庫 2）；共用庫的 1 筆列在個別決定 |
| I:00026639:0 | 1 | 保留字面：17 筆的音效庫是用完就釋放的專用庫（召喚庫 [0x5411F] 11 筆、[0x53B13] 5 筆、標題庫 1 筆），索引只在該庫內有意義；共用庫的 1 筆列在個別決定 |
| I:00026715:0 | 2 | 保留字面：7 筆是專用庫（標題庫 2、[0x53B13] 2、召喚庫 3）；共用庫的 1 筆列在個別決定 |
| I:00026920:0 | 2 | 保留字面：7 筆是專用庫（標題庫 2、[0x53B13] 2、召喚庫 3）；共用庫的 1 筆列在個別決定 |
| I:00026b49:0 | 1 | 保留字面：17 筆的音效庫是用完就釋放的專用庫（召喚庫 [0x5411F] 11 筆、[0x53B13] 5 筆、標題庫 1 筆），索引只在該庫內有意義；共用庫的 1 筆列在個別決定 |
| I:00026e1a:0 | 1 | 保留字面：17 筆的音效庫是用完就釋放的專用庫（召喚庫 [0x5411F] 11 筆、[0x53B13] 5 筆、標題庫 1 筆），索引只在該庫內有意義；共用庫的 1 筆列在個別決定 |
| I:00026ebf:0 | 2 | 保留字面：7 筆是專用庫（標題庫 2、[0x53B13] 2、召喚庫 3）；共用庫的 1 筆列在個別決定 |
| I:00026f57:0 | 3 | 保留字面：3 筆是專用庫（[0x53B13] 1、召喚庫 2）；共用庫的 1 筆列在個別決定 |
| I:0002729c:0 | 1 | 保留字面：17 筆的音效庫是用完就釋放的專用庫（召喚庫 [0x5411F] 11 筆、[0x53B13] 5 筆、標題庫 1 筆），索引只在該庫內有意義；共用庫的 1 筆列在個別決定 |
| I:00027490:0 | 1 | 保留字面：17 筆的音效庫是用完就釋放的專用庫（召喚庫 [0x5411F] 11 筆、[0x53B13] 5 筆、標題庫 1 筆），索引只在該庫內有意義；共用庫的 1 筆列在個別決定 |
| I:0002757d:0 | 1 | 保留字面：17 筆的音效庫是用完就釋放的專用庫（召喚庫 [0x5411F] 11 筆、[0x53B13] 5 筆、標題庫 1 筆），索引只在該庫內有意義；共用庫的 1 筆列在個別決定 |
| I:000276a6:0 | 1 | 保留字面：17 筆的音效庫是用完就釋放的專用庫（召喚庫 [0x5411F] 11 筆、[0x53B13] 5 筆、標題庫 1 筆），索引只在該庫內有意義；共用庫的 1 筆列在個別決定 |
| I:00027f24:0 | SFX_STOP | 哨兵值：0x25AC7-0x25ACD 先停止樣本 0，0x25AD5 與 −1 比較、相等就在 0x25ADA 跳到返回；8 個呼叫端都緊接在釋放音效庫之前，與音效庫是哪一個無關 |
| I:00028334:0 | 1 | 保留字面：17 筆的音效庫是用完就釋放的專用庫（召喚庫 [0x5411F] 11 筆、[0x53B13] 5 筆、標題庫 1 筆），索引只在該庫內有意義；共用庫的 1 筆列在個別決定 |
| I:00028439:0 | 1 | 保留字面：17 筆的音效庫是用完就釋放的專用庫（召喚庫 [0x5411F] 11 筆、[0x53B13] 5 筆、標題庫 1 筆），索引只在該庫內有意義；共用庫的 1 筆列在個別決定 |
| I:00028552:0 | SFX_STOP | 哨兵值：0x25AC7-0x25ACD 先停止樣本 0，0x25AD5 與 −1 比較、相等就在 0x25ADA 跳到返回；8 個呼叫端都緊接在釋放音效庫之前，與音效庫是哪一個無關 |
| I:00028a38:0 | SFX_STOP | 哨兵值：0x25AC7-0x25ACD 先停止樣本 0，0x25AD5 與 −1 比較、相等就在 0x25ADA 跳到返回；8 個呼叫端都緊接在釋放音效庫之前，與音效庫是哪一個無關 |
| I:000290cc:0 | SFX_STOP | 哨兵值：0x25AC7-0x25ACD 先停止樣本 0，0x25AD5 與 −1 比較、相等就在 0x25ADA 跳到返回；8 個呼叫端都緊接在釋放音效庫之前，與音效庫是哪一個無關 |
| I:000297a8:0 | 0 | 保留字面：音效庫是區域變數 [ESP+0xC4]（0x297B9 推入）的戰鬥動畫專用庫，不是共用庫 |
| I:0002b4cf:0 | SFX_STOP | 哨兵值：0x25AC7-0x25ACD 先停止樣本 0，0x25AD5 與 −1 比較、相等就在 0x25ADA 跳到返回；8 個呼叫端都緊接在釋放音效庫之前，與音效庫是哪一個無關 |
| I:0002b7c9:0 | 0 | 保留字面：音效庫是 [0x5411F]（0x2B7CB 推入），施法與召喚的專用庫 |
| I:0002ca3c:0 | COMMON_SFX_FOOTSTEP_STATUS_IMMUNE | 共用庫的 1 筆（0x2CA3C 推入後跳到 0x2CABD 推入 [0x53EEC]）；[0x53B13] 的 1 筆列在個別決定 |
| I:0002ca83:0 | COMMON_SFX_FOOTSTEP | 0x2CA83 推入後跳到 0x2CABD 推入 [0x53EEC] |
| I:0002cabb:0 | COMMON_SFX_FOOTSTEP_SLOW | 共用庫 [0x53EEC]（0x2CABD 推入）；每 9 個畫格一次的腳步聲 |
| I:0002ce81:0 | COMMON_SFX_CURSOR_MOVE | 35 筆的第 1 個參數都是 [0x53EEC]（共用音效庫），在方向鍵移動游標的分支播放；另外 5 筆的音效庫不是共用庫，列在個別決定 |
| I:0002ceb3:0 | COMMON_SFX_CURSOR_MOVE | 35 筆的第 1 個參數都是 [0x53EEC]（共用音效庫），在方向鍵移動游標的分支播放；另外 5 筆的音效庫不是共用庫，列在個別決定 |
| I:0002cf24:0 | COMMON_SFX_CONFIRM | 共用庫 [0x53EEC]（0x2CF26 推入）；章節交接選單按下確定時播放 |
| I:0002d7db:0 | COMMON_SFX_CURSOR_MOVE | 35 筆的第 1 個參數都是 [0x53EEC]（共用音效庫），在方向鍵移動游標的分支播放；另外 5 筆的音效庫不是共用庫，列在個別決定 |
| I:0002d80d:0 | COMMON_SFX_CURSOR_MOVE | 35 筆的第 1 個參數都是 [0x53EEC]（共用音效庫），在方向鍵移動游標的分支播放；另外 5 筆的音效庫不是共用庫，列在個別決定 |
| I:0002dfa2:0 | COMMON_SFX_CURSOR_MOVE | 35 筆的第 1 個參數都是 [0x53EEC]（共用音效庫），在方向鍵移動游標的分支播放；另外 5 筆的音效庫不是共用庫，列在個別決定 |
| I:0002e008:0 | COMMON_SFX_CURSOR_MOVE | 35 筆的第 1 個參數都是 [0x53EEC]（共用音效庫），在方向鍵移動游標的分支播放；另外 5 筆的音效庫不是共用庫，列在個別決定 |
| I:0002e04d:0 | COMMON_SFX_CURSOR_MOVE | 35 筆的第 1 個參數都是 [0x53EEC]（共用音效庫），在方向鍵移動游標的分支播放；另外 5 筆的音效庫不是共用庫，列在個別決定 |
| I:0002e078:0 | COMMON_SFX_CURSOR_MOVE | 35 筆的第 1 個參數都是 [0x53EEC]（共用音效庫），在方向鍵移動游標的分支播放；另外 5 筆的音效庫不是共用庫，列在個別決定 |
| I:0002e7b8:0 | COMMON_SFX_CURSOR_MOVE | 35 筆的第 1 個參數都是 [0x53EEC]（共用音效庫），在方向鍵移動游標的分支播放；另外 5 筆的音效庫不是共用庫，列在個別決定 |
| I:0002e816:0 | COMMON_SFX_CURSOR_MOVE | 35 筆的第 1 個參數都是 [0x53EEC]（共用音效庫），在方向鍵移動游標的分支播放；另外 5 筆的音效庫不是共用庫，列在個別決定 |
| I:0002e85b:0 | COMMON_SFX_CURSOR_MOVE | 35 筆的第 1 個參數都是 [0x53EEC]（共用音效庫），在方向鍵移動游標的分支播放；另外 5 筆的音效庫不是共用庫，列在個別決定 |
| I:0002e88b:0 | COMMON_SFX_CURSOR_MOVE | 35 筆的第 1 個參數都是 [0x53EEC]（共用音效庫），在方向鍵移動游標的分支播放；另外 5 筆的音效庫不是共用庫，列在個別決定 |
| I:0002e9dc:0 | COMMON_SFX_CURSOR_MOVE | 35 筆的第 1 個參數都是 [0x53EEC]（共用音效庫），在方向鍵移動游標的分支播放；另外 5 筆的音效庫不是共用庫，列在個別決定 |
| I:0002ea38:0 | COMMON_SFX_CURSOR_MOVE | 35 筆的第 1 個參數都是 [0x53EEC]（共用音效庫），在方向鍵移動游標的分支播放；另外 5 筆的音效庫不是共用庫，列在個別決定 |
| I:00030607:0 | COMMON_SFX_PANEL_SLIDE_IN | 4 筆是共用庫，都在面板滑入畫面的迴圈之前或之中播放；[0x53B13] 的 1 筆列在個別決定 |
| I:000306ad:0 | COMMON_SFX_SELECT | 3 筆是共用庫：選到可行動的我方單位（接著開行動選單）、存檔欄位上下移動；[0x53B13] 的 1 筆列在個別決定 |
| I:000306e9:0 | COMMON_SFX_SELECT | 3 筆是共用庫：選到可行動的我方單位（接著開行動選單）、存檔欄位上下移動；[0x53B13] 的 1 筆列在個別決定 |
| I:00031a07:0 | COMMON_SFX_PANEL_SLIDE_IN | 4 筆是共用庫，都在面板滑入畫面的迴圈之前或之中播放；[0x53B13] 的 1 筆列在個別決定 |
| I:00031a44:0 | COMMON_SFX_SELECT | 不在候選中：經 fd2_play_sfx_sample_from_bank 播放共用庫 [0x53EEC]（0x31A46 推入）的樣本 7，招募畫面切換選取 |
| I:00031a83:0 | COMMON_SFX_CURSOR_MOVE | 35 筆的第 1 個參數都是 [0x53EEC]（共用音效庫），在方向鍵移動游標的分支播放；另外 5 筆的音效庫不是共用庫，列在個別決定 |
| I:00031aa9:0 | COMMON_SFX_CURSOR_MOVE | 35 筆的第 1 個參數都是 [0x53EEC]（共用音效庫），在方向鍵移動游標的分支播放；另外 5 筆的音效庫不是共用庫，列在個別決定 |
| I:00031ad2:0 | COMMON_SFX_CURSOR_MOVE | 35 筆的第 1 個參數都是 [0x53EEC]（共用音效庫），在方向鍵移動游標的分支播放；另外 5 筆的音效庫不是共用庫，列在個別決定 |
| I:00031af8:0 | COMMON_SFX_CURSOR_MOVE | 35 筆的第 1 個參數都是 [0x53EEC]（共用音效庫），在方向鍵移動游標的分支播放；另外 5 筆的音效庫不是共用庫，列在個別決定 |
| I:00031b6e:0 | COMMON_SFX_PANEL_SLIDE_OUT | 3 筆都是共用庫，在面板滑出畫面的迴圈之前或之中播放 |
| I:00032bc9:0 | 0 | 保留字面：音效庫是區域變數 [ESP+8]（0x32BCB 推入）的出場特效專用庫 |
| I:000339e3:0 | 1 | 保留字面：17 筆的音效庫是用完就釋放的專用庫（召喚庫 [0x5411F] 11 筆、[0x53B13] 5 筆、標題庫 1 筆），索引只在該庫內有意義；共用庫的 1 筆列在個別決定 |
| I:00033a0c:0 | 1 | 保留字面：17 筆的音效庫是用完就釋放的專用庫（召喚庫 [0x5411F] 11 筆、[0x53B13] 5 筆、標題庫 1 筆），索引只在該庫內有意義；共用庫的 1 筆列在個別決定 |
| I:00033a35:0 | 1 | 保留字面：17 筆的音效庫是用完就釋放的專用庫（召喚庫 [0x5411F] 11 筆、[0x53B13] 5 筆、標題庫 1 筆），索引只在該庫內有意義；共用庫的 1 筆列在個別決定 |
| I:00033a5e:0 | 1 | 保留字面：17 筆的音效庫是用完就釋放的專用庫（召喚庫 [0x5411F] 11 筆、[0x53B13] 5 筆、標題庫 1 筆），索引只在該庫內有意義；共用庫的 1 筆列在個別決定 |
