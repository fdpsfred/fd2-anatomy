# params_audio_audio
判斷者：agent-design
審核者：agent-review
審核結果：通過

## 設計

本單位的必要候選是 `src/audio/audio.c` 兩個函式的第 2 個參數：`fd2_set_bgm_track_with_fade`（0x25977）的樂曲播放次數 `loop_count`，與 `fd2_play_sfx_sample_from_bank`（0x25B45）的音效索引 `sfx_id`。

**樂曲播放次數：新增 `enum bgm_loop_count`，只有一個常數 `BGM_LOOP_FOREVER = 0`。**

- `fd2_set_bgm_track_with_fade` 在 0x25A82 `PUSH dword ptr [ESP+0xC]`（第 2 個參數）、0x25A86 推入樂曲 handle [0x53ED0]，0x25A8C 呼叫 AIL_set_sequence_loop_count（0x3AE56），後者在 0x3AEC2 呼叫 0x44610，0x4461C 把次數存進 sequence 的 +0x28。
- 讀這個欄位的是 AIL 的計時中斷（AIL_internal_sequence_timer_isr）：0x430E6 `CMP EAX,0x2F`（MIDI 的曲終 meta event）之後，0x430FE 讀出 +0x28，0x43101 `TEST EDX,EDX`／0x43103 `JZ 0x4310F` 是 0 就不遞減、直接到 0x4310F 起把播放位置重設（+0x58 清 0、+0x5C 設 −1、+0x68 清 0）從頭再播；非 0 時 0x43105-0x43108 減 1 存回，0x4310B-0x4310D 減到 0 就跳到 0x43145 結束。所以 0 是「一直循環到被停止」的哨兵值，1 是只播一次，其他正數是播放次數。
- 0 是唯一有特殊意義的值，寫成具名常數；播放次數 1（升職、復活、遊戲結束等只播一次的樂曲，0x31540、0x30FF1、0x31002、0x2C1A8 等）是普通的次數，保留字面，不在本單位的候選中。
- 樂曲編號是 `BGM_TRACK_STOP`（−1）時，函式在 0x2599C `CMP dword ptr [ESP+0x8],-0x1`、0x259A1 `JNZ` 不成立就走 0x259A3-0x259B9 淡出後返回，根本不讀第 2 個參數；這些呼叫處的 0 或 1（0x1A245、0x1A519、0x1A5C3、0x26124、0x323DD、0x327B7、0x22E67、0x25E12 等，第 1 階段都歸為 plain_value 並註明「停止時不使用」）沒有意義，保留字面。
- 本單位 16 筆必要候選逐一核對了呼叫處：每一處都是 0 先推入（第 2 個參數）、樂曲編號後推入，樂曲編號是實際樂曲（立即數 0x0A、0x0B、0x0D、0x0E、0x0F、0x12，或從 0x51E63／0x51E81 的每章樂曲表、除錯選曲變數讀出），都不是 −1。另有 `fd2_play_final_chapter_30_ending` 的 0x2C5CB（`PUSH 0x0`，0x2C5CD 推入樂曲 4、0x2C5CF 呼叫）不在候選中（第 1 階段歸為 plain_value「BGM 的播放次數 0」），但同樣是實際樂曲的無限循環，由本物件一併認領，寫在「個別決定」。
- src/ 中第 2 個引數寫成字面值 0、但原版以暫存器推入的 3 處（`main` 0x25E41 `PUSH ESI`、`fd2_main_menu_dispatcher` 0x260FC `PUSH ESI`，樂曲都是每章我方回合樂曲）沒有立即數紀錄；它們的 0 意義相同，src/ 一併改寫成常數（enum 常數 0 與字面值 0 的 codegen 相同，暫存器的重用不受影響）。`fd2_chapter_transition_with_intro` 0x2D0B9 `PUSH EBP` 那一處的樂曲是 −1，不改。
- 參數 `loop_count` 不加 `/* enum bgm_loop_count */` 註解：它的取值是任意的播放次數，`BGM_LOOP_FOREVER` 只是其中一個哨兵值；若註明 enum，Ghidra 會想把次數 1 也當成 enum 成員顯示。這與 `param_fd2_play_sfx_with_handle` 的 `enum sfx_index` 不註明在參數上的做法一致。

**音效索引：保留字面值。** 3 筆必要候選的音效庫都是專用庫，依已審核通過的 `param_fd2_play_sfx_with_handle` 的原則（只有共用音效庫 FDOTHER.DAT 第 0x1F 項的索引具名，`enum common_sfx`；其他庫的索引只在該庫內有意義、內容無法由程式碼說出），保留數字：

- I:00026d0e:0（`fd2_tick_summon_anim_variant_b_6slot`）：0x26D0E `PUSH 0x1`、0x26D10 `PUSH dword ptr [0x5411F]`（召喚與施法音效庫 `data_fd2_audio_summon_spell_sfx_bank_buf_ptr`）、0x26D16 呼叫。
- I:00027599:0（`fd2_tick_summon_anim_variant_e_16slot`）：0x27599 `PUSH 0x2`、0x2759B `PUSH dword ptr [0x5411F]`、0x275A1 呼叫。
- I:0001fd1e:0（`fd2_title_attract_and_main_menu`）：0x1FD1E `PUSH 0x3`、0x1FD20 `PUSH dword ptr [ESP+0x5C]`（標題畫面的區域音效庫，與 `param_fd2_play_sfx_with_handle` 個別決定 I:0001fbcb:0 是同一個區域變數）、0x1FD24 呼叫。

候選 I:00025b8f:1（`fd2_play_sfx_sample_from_bank` 0x25B8F `SHL EAX,0x2` 的步距）是 required=no 的 stride_part，本設計沒有改它 target 引用的名稱，不認領。

## 型別、長度、邊界與依據

- `loop_count` 是 dword：0x25A82 以 32 位元推入，AIL 端 0x4461C 以 dword 存、0x430FE 以 dword 讀；0x43101 只做 `TEST` 與相等判斷，0x43105 `LEA EBX,[EDX-1]` 遞減，沒有大小比較，號性無從由 asm 區分，維持 src/ 現有的 `uint32`。
- `enum bgm_loop_count` 沒有負值成員，9.5a 把 `BGM_LOOP_FOREVER` 當無號常數；本設計只把它當引數傳給 `uint32` 參數，沒有任何比較，不涉及有號比較的轉型規則。
- enum 沒有被註明的儲存位置，Ghidra 端由腳本以放得下的最小大小建立在 `/fd2/audio`。
- `sfx_id` 的型別與邊界已由 `param_fd2_play_sfx_with_handle` 說明（0x25B84 與 −1 比較、0x25B8B-0x25B92 乘 4 加音效庫起點，不檢查上限），本設計不變。

## 後續事項

本單位沒有分派的後續事項（followups.tsv 沒有內容）。已 commit 的其他設計紀錄的「交出的事項」中指名本單位的只有一則：

1. `param_fd2_play_sfx_with_handle`「給 `params_audio_audio`」（位址 0x25B84、0x13D0B、0x191A1、0x31A44、0x282B5、0x1FD1E）：成立。0x25B84 的哨兵比較與共用庫的 3 筆已由該物件認領，不在本單位的候選中；其餘候選的音效庫核對如下：0x26D10、0x2759B 推入 [0x5411F]（召喚庫），0x1FD20 推入區域變數 [ESP+0x5C]（標題庫），都是專用庫，依該設計的原則保留字面值。0x282B5 不在本單位的候選中，不處理。依據：00026d0e, 00026d10, 00027599, 0002759b, 0001fd1e, 0001fd20。

## 重大翻案

無

## 交出的事項

無

## 套用

src/ 修改（只加宣告與把字面值換成值相同的常數，FD2.EXE 應逐 byte 不變）：

1. `src/include/audio.h`：檔中還沒有下面這一段就插在 `/* Sample-index sentinel of fd2_play_sfx_with_handle and` 這一行之前（兩段之間留一個空行）；已有就確認逐字相同後跳過，不同就停下回報 blocked：

```c
/* Loop count of fd2_set_bgm_track_with_fade, passed straight to
 * AIL_set_sequence_loop_count: the number of times the track plays. At the
 * end of the track AIL restarts it while the count is 0 and otherwise
 * decrements it and stops on reaching 0, so 0 is the sentinel "loop until
 * stopped"; other counts (1 = play once) stay literal. */
enum bgm_loop_count {
    BGM_LOOP_FOREVER = 0
};
```

2. 下列 `fd2_set_bgm_track_with_fade` 呼叫的第 2 個引數 `0` 改成 `BGM_LOOP_FOREVER`（第 1 個引數不動；行號是本紀錄寫成時的 src/，若已移動，以「該函式內、第 1 個引數是下表所列寫法的呼叫」定位）：

| 檔案 | 函式 | 行 | 第 1 個引數 | 原版位址 |
| --- | --- | --- | --- | --- |
| src/life/main.c | main | 131 | `BGM_TRACK_TITLE` | 0x25DB1 |
| src/life/main.c | main | 151-153 | `(uint32)data_fd2_audio_per_chapter_player_turn_bgm_track[...]`（`, 0);` 在第 153 行） | 0x25E41（PUSH ESI） |
| src/life/main.c | fd2_main_menu_dispatcher | 215-217 | `(uint32)data_fd2_audio_per_chapter_player_turn_bgm_track[...]`（`, 0);` 在第 217 行） | 0x25F17 |
| src/life/main.c | fd2_main_menu_dispatcher | 285-288 | `(uint32)data_fd2_audio_per_chapter_player_turn_bgm_track[...]`（`0);` 單獨在第 288 行） | 0x260FC（PUSH ESI） |
| src/life/main.c | fd2_main_menu_dispatcher | 299-301 | `(uint32)data_fd2_audio_per_chapter_player_turn_bgm_track[...]`（`, 0);` 在第 301 行） | 0x26135 |
| src/life/main.c | fd2_load_save_and_init_engine | 465-467 | `(uint32)data_fd2_audio_per_chapter_player_turn_bgm_track[...]`（`, 0);` 在第 467 行） | 0x1046C |
| src/battle/btl_turn.c | fd2_run_full_turn_cycle | 548-550 | `(uint32)data_fd2_audio_per_chapter_enemy_turn_bgm_track[...]`（`, 0);` 在第 550 行） | 0x1A573 |
| src/battle/btl_turn.c | fd2_run_full_turn_cycle | 572-574 | `(uint32)data_fd2_audio_per_chapter_player_turn_bgm_track[...]`（`, 0);` 在第 574 行） | 0x1A609 |
| src/field/chinit.c | fd2_chapter_01_init | 62 | `BGM_TRACK_TOWN` | 0x32413 |
| src/field/chtrans.c | fd2_chapter_transition_menu | 341 | `BGM_TRACK_CHAPTER_INTRO` | 0x2CD30 |
| src/field/chtrans.c | fd2_chapter_transition_menu | 382 | `(uint32)debug_bgm_idx` | 0x2CE65 |
| src/field/chtrans.c | fd2_chapter_transition_with_intro | 556 | `BGM_TRACK_BATTLE_PREP` | 0x2D295 |
| src/field/chtrans.c | fd2_chapter_transition_with_intro | 559 | `BGM_TRACK_TOWN` | 0x2D2B2 |
| src/field/chtrans.c | fd2_chapter_transition_with_intro | 565 | `BGM_TRACK_ITEM_SHOP` | 0x2D2DE |
| src/field/chtrans.c | fd2_chapter_transition_with_intro | 567 | `BGM_TRACK_SHOP` | 0x2D2D8 |
| src/field/chtrans.c | fd2_chapter_transition_with_intro | 571 | `BGM_TRACK_CHAPTER_INTRO` | 0x2D2F5 |
| src/anim/aniend.c | fd2_play_game_ending_cinematic | 654 | `BGM_TRACK_TITLE` | 0x2C1F1 |
| src/anim/aniend.c | fd2_play_final_chapter_30_ending | 818 | `BGM_TRACK_FINAL_ENDING` | 0x2C5CB |
| src/ui_menu/promote.c | fd2_run_class_promotion_menu_main | 622 | `BGM_TRACK_TOWN` | 0x31559 |

3. 不改的呼叫：第 1 個引數是 `BGM_TRACK_STOP` 的全部呼叫（第 2 個引數 0 或 1 都不動）、第 2 個引數是 1 的全部呼叫（`src/ui_menu/promote.c` 第 620、1051、1053 行等）。函式標頭註解（例如 `src/ui_menu/promote.c` 第 509-511 行的 `(0x10,1)`、`(0xB,0)`）不動，Ghidra 的 plate 因此不變。
4. `fd2_play_sfx_sample_from_bank` 的 3 處呼叫（`fd2_tick_summon_anim_variant_b_6slot` 的索引 1、`fd2_tick_summon_anim_variant_e_16slot` 的索引 2、`fd2_title_attract_and_main_menu` 的索引 3）保留字面，不改。
5. `src/include/audio.h` 的原型不動（`fd2_set_bgm_track_with_fade(uint32 /* enum bgm_track */ track_id, uint32 loop_count)`）。tests/ 沒有引用這些呼叫，不需修改。
6. 建置後 FD2.EXE 應與套用前逐 byte 相同（關卡應為 identical）。

Ghidra：`ghidra_apply.py` 依 header 在 `/fd2/audio` 建立 `bgm_loop_count` enum；沒有標籤、全域或函式簽章要改。

### 手動

無

## Ghidra 標籤

| 位址 | 標籤 | 處置 | src/ 寫法 | 依據 |
| --- | --- | --- | --- | --- |

## 決定

| 位置 | 值 | 筆數 | src/ 寫法 | 依據 | 說明 |
| --- | --- | --- | --- | --- | --- |
| param:fd2_set_bgm_track_with_fade#1 | 0x0 | 16 | BGM_LOOP_FOREVER | 00025a82, 00025a8c, 000430e6, 000430fe, 00043101, 00043103, 0004310f, 00043105, 0004310d, 0001046c, 0001a573, 0001a609, 00025db1, 00025f17, 00026135, 0002c1f1, 0002cd30, 0002ce65, 0002d295, 0002d2b2, 0002d2d8, 0002d2de, 0002d2f5, 00031559, 00032413 | AIL 在曲終（meta event 0x2F）時次數為 0 就不遞減、從頭再播，所以 0 是無限循環的哨兵值；16 處的樂曲都是實際樂曲，不是 −1 |
| param:fd2_play_sfx_sample_from_bank#1 | 0x1 | 1 | 1 | 00026d0e, 00026d10, 00026d16 | 保留字面：音效庫是召喚與施法專用庫 [0x5411F]，索引只在該庫內有意義 |
| param:fd2_play_sfx_sample_from_bank#1 | 0x2 | 1 | 2 | 00027599, 0002759b, 000275a1 | 保留字面：音效庫是召喚與施法專用庫 [0x5411F]，索引只在該庫內有意義 |
| param:fd2_play_sfx_sample_from_bank#1 | 0x3 | 1 | 3 | 0001fd1e, 0001fd20, 0001fd24 | 保留字面：音效庫是標題畫面的區域專用庫 [ESP+0x5C]，索引只在該庫內有意義 |

## 個別決定

| key | src/ 寫法 | 說明 |
| --- | --- | --- |
| I:0002c5cb:0 | BGM_LOOP_FOREVER | 不在候選中：fd2_play_final_chapter_30_ending 0x2C5CB 推入 0、0x2C5CD 推入樂曲 4（BGM_TRACK_FINAL_ENDING）、0x2C5CF 呼叫 fd2_set_bgm_track_with_fade，是實際樂曲的無限循環 |

## 紀錄對應

| key | src/ 寫法 | 說明 |
| --- | --- | --- |
| I:0001046c:0 | BGM_LOOP_FOREVER | AIL 在曲終（meta event 0x2F）時次數為 0 就不遞減、從頭再播，所以 0 是無限循環的哨兵值；16 處的樂曲都是實際樂曲，不是 −1 |
| I:0001a573:0 | BGM_LOOP_FOREVER | AIL 在曲終（meta event 0x2F）時次數為 0 就不遞減、從頭再播，所以 0 是無限循環的哨兵值；16 處的樂曲都是實際樂曲，不是 −1 |
| I:0001a609:0 | BGM_LOOP_FOREVER | AIL 在曲終（meta event 0x2F）時次數為 0 就不遞減、從頭再播，所以 0 是無限循環的哨兵值；16 處的樂曲都是實際樂曲，不是 −1 |
| I:0001fd1e:0 | 3 | 保留字面：音效庫是標題畫面的區域專用庫 [ESP+0x5C]，索引只在該庫內有意義 |
| I:00025db1:0 | BGM_LOOP_FOREVER | AIL 在曲終（meta event 0x2F）時次數為 0 就不遞減、從頭再播，所以 0 是無限循環的哨兵值；16 處的樂曲都是實際樂曲，不是 −1 |
| I:00025f17:0 | BGM_LOOP_FOREVER | AIL 在曲終（meta event 0x2F）時次數為 0 就不遞減、從頭再播，所以 0 是無限循環的哨兵值；16 處的樂曲都是實際樂曲，不是 −1 |
| I:00026135:0 | BGM_LOOP_FOREVER | AIL 在曲終（meta event 0x2F）時次數為 0 就不遞減、從頭再播，所以 0 是無限循環的哨兵值；16 處的樂曲都是實際樂曲，不是 −1 |
| I:00026d0e:0 | 1 | 保留字面：音效庫是召喚與施法專用庫 [0x5411F]，索引只在該庫內有意義 |
| I:00027599:0 | 2 | 保留字面：音效庫是召喚與施法專用庫 [0x5411F]，索引只在該庫內有意義 |
| I:0002c1f1:0 | BGM_LOOP_FOREVER | AIL 在曲終（meta event 0x2F）時次數為 0 就不遞減、從頭再播，所以 0 是無限循環的哨兵值；16 處的樂曲都是實際樂曲，不是 −1 |
| I:0002c5cb:0 | BGM_LOOP_FOREVER | 不在候選中：fd2_play_final_chapter_30_ending 0x2C5CB 推入 0、0x2C5CD 推入樂曲 4（BGM_TRACK_FINAL_ENDING）、0x2C5CF 呼叫 fd2_set_bgm_track_with_fade，是實際樂曲的無限循環 |
| I:0002cd30:0 | BGM_LOOP_FOREVER | AIL 在曲終（meta event 0x2F）時次數為 0 就不遞減、從頭再播，所以 0 是無限循環的哨兵值；16 處的樂曲都是實際樂曲，不是 −1 |
| I:0002ce65:0 | BGM_LOOP_FOREVER | AIL 在曲終（meta event 0x2F）時次數為 0 就不遞減、從頭再播，所以 0 是無限循環的哨兵值；16 處的樂曲都是實際樂曲，不是 −1 |
| I:0002d295:0 | BGM_LOOP_FOREVER | AIL 在曲終（meta event 0x2F）時次數為 0 就不遞減、從頭再播，所以 0 是無限循環的哨兵值；16 處的樂曲都是實際樂曲，不是 −1 |
| I:0002d2b2:0 | BGM_LOOP_FOREVER | AIL 在曲終（meta event 0x2F）時次數為 0 就不遞減、從頭再播，所以 0 是無限循環的哨兵值；16 處的樂曲都是實際樂曲，不是 −1 |
| I:0002d2d8:0 | BGM_LOOP_FOREVER | AIL 在曲終（meta event 0x2F）時次數為 0 就不遞減、從頭再播，所以 0 是無限循環的哨兵值；16 處的樂曲都是實際樂曲，不是 −1 |
| I:0002d2de:0 | BGM_LOOP_FOREVER | AIL 在曲終（meta event 0x2F）時次數為 0 就不遞減、從頭再播，所以 0 是無限循環的哨兵值；16 處的樂曲都是實際樂曲，不是 −1 |
| I:0002d2f5:0 | BGM_LOOP_FOREVER | AIL 在曲終（meta event 0x2F）時次數為 0 就不遞減、從頭再播，所以 0 是無限循環的哨兵值；16 處的樂曲都是實際樂曲，不是 −1 |
| I:00031559:0 | BGM_LOOP_FOREVER | AIL 在曲終（meta event 0x2F）時次數為 0 就不遞減、從頭再播，所以 0 是無限循環的哨兵值；16 處的樂曲都是實際樂曲，不是 −1 |
| I:00032413:0 | BGM_LOOP_FOREVER | AIL 在曲終（meta event 0x2F）時次數為 0 就不遞減、從頭再播，所以 0 是無限循環的哨兵值；16 處的樂曲都是實際樂曲，不是 −1 |
