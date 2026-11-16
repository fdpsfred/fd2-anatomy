# consts_bgm_track
判斷者：agent-design
審核者：agent-review
審核結果：通過

## 設計

新增一組列舉常數 `enum bgm_track`，放在 `src/include/audio.h`（src/audio/ 子系統，`fd2_set_bgm_track_with_fade` 定義在 src/audio/audio.c），值是 FDMUS.DAT 的樂曲編號，也就是 `fd2_set_bgm_track_with_fade` 第 1 個參數的取值集合。這個函式以參數直接當 FDMUS.DAT 的資源編號載入（0x259EB 推入、0x259F5 推入檔名 0x51A79、0x259FA 呼叫 `fd2_load_dat_resource`），沒有查表，所以樂曲編號就是遊戲資源 ID，依 `src_conventions.md` 寫成 enum 常數。

只為程式碼中以字面值傳入或比較的編號具名；每章兩張樂曲表（`data_fd2_audio_per_chapter_player_turn_bgm_track`、`data_fd2_audio_per_chapter_enemy_turn_bgm_track`）裡另有 0x01、0x03、0x06、0x08、0x0C、0x13 等編號，它們是資料、程式碼沒有以字面值使用，本設計不為它們命名。

| 常數 | 值 | 意義與依據 |
| --- | --- | --- |
| BGM_TRACK_STOP | -1 | 不是樂曲：哨兵值。0x2599C 與 −1 比較，相等時 0x259A3-0x259B0 以 AIL_set_sequence_volume(音量 0、4000 毫秒) 淡出後在 0x259B9 返回，不載入任何資源 |
| BGM_TRACK_FINAL_ENDING | 0x04 | 第 30 章結局的隊伍逐一登場段落（`fd2_play_final_chapter_30_ending` 0x2C5CD）；同一編號也出現在每章樂曲表（第 10、17、23、27 章玩家回合與第 10 章敵方回合），常數名依程式碼中以字面值使用的唯一位置取 |
| BGM_TRACK_CHAPTER_INTRO | 0x0A | 章節交接的 intro 選單（`fd2_chapter_transition_menu` 0x2CD32，進入五選項 radio 選單前），以及任一服務選單返回後（`fd2_chapter_transition_with_intro` 0x2D2F7） |
| BGM_TRACK_TOWN | 0x0B | 城鎮服務選單 typeC（cursor_state 4，0x2D2B4 後 0x2D2BF 呼叫 `fd2_run_chapter_intro_menu_typeC`）；轉職動畫與復活音樂結束後切回（0x3155B、0x31004，兩者都只由 typeC 呼叫）；第 1 章序章的城鎮場景（`fd2_chapter_01_init` 0x32415） |
| BGM_TRACK_BATTLE_PREP | 0x0D | cursor_state 0 的 typeB 選單（狀態／存檔／讀檔／開戰），0x2D297 後 0x2D2A2 呼叫 `fd2_run_chapter_intro_menu_typeB` |
| BGM_TRACK_SHOP | 0x0E | 商店選單 main，cursor_state 不是 0、2、3、4 時（0x2D2C6、0x2D2CF 的比較之後落到 0x2D2DA）：即 cursor_state 1（武器，`fd2_load_chapter_shop_item_ids` 取 metadata +0x03）與 5（metadata +0x17 的第三種商品）共用 |
| BGM_TRACK_ITEM_SHOP | 0x0F | 商店選單 main，cursor_state 3（0x2D2CF 比較 3、0x2D2D6 跳到 0x2D2E0；道具，metadata +0x0F） |
| BGM_TRACK_PROMOTION | 0x10 | 轉職動畫的樂曲（`fd2_run_class_promotion_menu_main` 0x31542，播放次數 1）；`fd2_set_bgm_track_with_fade` 在 0x25A43 對它不做淡入、以 0x7F 音量立即播放 |
| BGM_TRACK_REVIVE | 0x11 | 教會復活成功的樂曲（`fd2_run_revive_menu_main` 0x30FF3，播放次數 1）；0x25A4A 同樣不做淡入 |
| BGM_TRACK_TITLE | 0x12 | 主選單（`main` 0x25DB3，外層迴圈每次回到主選單都播）與片尾後的標題畫面（`fd2_play_game_ending_cinematic` 0x2C1F3，載入 FDOTHER.DAT 0x3C 畫面淡入後） |

常數名依「程式在哪裡播它」命名（推論：名稱描述的是播放時機，樂曲本身的內容沒有實際聆聽核對）。BGM_TRACK_SHOP 與 BGM_TRACK_ITEM_SHOP 的區分只依 0x2D2CF 的比較：cursor_state 3 走 0xF，其餘商店狀態走 0xE。

`fd2_set_bgm_track_with_fade` 的第 1 個參數宣告成 `uint32 /* enum bgm_track */ track_id`。

不加 enum 註解的相關資料：

- `data_fd2_audio_bgm_last_set_track_id`（0x51A11，uint8）：0x25993-0x25997 只存參數的低 8 bit，參數 −1 時存的是 0xFF，0x25982 以 MOVZX 零擴展後和 32 bit 參數比較，所以存的不是 bgm_track 的值（0xFF ≠ −1）；而且 Ghidra 端一個 enum 名稱只能有一種大小，參數已用 4 byte 的 bgm_track，1 byte 的全域無法對應同一個 enum。維持 uint8、不加註解。
- 每章兩張樂曲表（uint8[30]）：同樣因為元素是 1 byte、而 bgm_track 在 Ghidra 是 4 byte enum，不加註解。

## 型別、長度、邊界與依據

- 參數寬度 4 byte：0x25989 `CMP EAX, dword ptr [ESP+8]`、0x2599C 與 0x259E0 `CMP dword ptr [ESP+8], -1`、0x25A43／0x25A4A `CMP dword ptr [ESP+8], 0x10／0x11`，全部是 dword 比較；呼叫端以 `PUSH imm8`（符號擴展成 dword）傳入，例如 0x25E14 `PUSH -0x1`、0x25DB3 `PUSH 0x12`。號性：只做相等比較，沒有有號或無號的大小比較，維持現有的 uint32。
- BGM_TRACK_STOP 寫成 −1 而不是 0xFFFFFFFF：C 的 enum 常數必須能以 int 表示；呼叫時依原型轉成 uint32 得 0xFFFFFFFF，與 `uint32` 參數比較時 −1 也轉成 0xFFFFFFFF，產生的 `PUSH -1`、`CMP dword ptr [..], -1` 與原版相同，FD2.EXE 不變。
- Watcom 9.5a 依值域把這個 enum 的大小定成 1 byte 有號（−1..0x12），但本設計沒有任何宣告成 enum 型別的儲存，不影響版面。Ghidra 端建立大小 4 的 enum，−1 在 4 byte 下是 0xFFFFFFFF，與 src/ 的值相同。
- 值的範圍：FDMUS.DAT 的編號由呼叫者決定，函式本身不檢查邊界（0x259EB 直接當資源編號）。

## 後續事項

本單位沒有分派的後續事項。

## 套用

src/ 修改（只換常數名與加註解，FD2.EXE 應逐 byte 不變）：

1. `src/include/audio.h`：在 `/* Types, constants, globals and prototypes of the src/audio/ subsystem. */` 之後、`/* ---- globals ---- */` 之前加入：

```c
/* FDMUS.DAT background-music track ids: the track_id argument of
 * fd2_set_bgm_track_with_fade, which loads FDMUS.DAT[track_id] directly.
 * Only the ids the code passes or compares as literals are named; the
 * per-chapter turn tables (data_fd2_audio_per_chapter_*_bgm_track) hold
 * further ids as data. */
enum bgm_track {
    BGM_TRACK_STOP          = -1,   /* not a track: fade the current one out over 4000 ms */
    BGM_TRACK_FINAL_ENDING  = 0x04, /* chapter-30 ending party roll call; also a battle track in the per-chapter tables */
    BGM_TRACK_CHAPTER_INTRO = 0x0A, /* between-chapter intro menu, and after every service menu */
    BGM_TRACK_TOWN          = 0x0B, /* town services menu (typeC), chapter-1 prologue town scene, after promotion / revive */
    BGM_TRACK_BATTLE_PREP   = 0x0D, /* intro menu typeB: status / save / load / begin battle */
    BGM_TRACK_SHOP          = 0x0E, /* shop menu for intro states 1 (weapons) and 5 */
    BGM_TRACK_ITEM_SHOP     = 0x0F, /* shop menu for intro state 3 (items) */
    BGM_TRACK_PROMOTION     = 0x10, /* class-promotion fanfare; starts at full volume, no fade-in */
    BGM_TRACK_REVIVE        = 0x11, /* church revive jingle; starts at full volume, no fade-in */
    BGM_TRACK_TITLE         = 0x12  /* main menu and post-ending title screen */
};
```

2. `src/include/audio.h` 原型改成 `void fd2_set_bgm_track_with_fade(uint32 /* enum bgm_track */ track_id, uint32 loop_count);`；`src/audio/audio.c` 的定義改成 `void fd2_set_bgm_track_with_fade(uint32 /* enum bgm_track */ track_id,` 加原本第二行 `uint32 loop_count)`。
3. `src/audio/audio.c`：`if (track_id == 0xFFFFFFFF) {` 改成 `if (track_id == BGM_TRACK_STOP) {`；`} else if (track_id == 0x10 || track_id == 0x11) {` 改成 `} else if (track_id == BGM_TRACK_PROMOTION || track_id == BGM_TRACK_REVIVE) {`；函式標頭註解中 `track_id == 0xFFFFFFFF: stop with a 4s fade-out` 改成 `track_id == BGM_TRACK_STOP: stop with a 4s fade-out`，`track 0x10 or 0x11  -> vol 0x7F, fade 0   (instant cues)` 改成 `PROMOTION / REVIVE -> vol 0x7F, fade 0   (instant cues)`。
4. 呼叫端第 1 個引數的字面值逐一換成常數（第 2 個引數不動）：
   - `src/field/chinit.c`（`fd2_chapter_01_init`）：第 55 行與第 131 行 `0xffffffff` → `BGM_TRACK_STOP`；第 62 行 `0xb` → `BGM_TRACK_TOWN`。
   - `src/field/chtrans.c`：`fd2_chapter_transition_menu` 第 341 行 `10` → `BGM_TRACK_CHAPTER_INTRO`；`fd2_chapter_transition_with_intro` 第 497 行 `0xffffffff` → `BGM_TRACK_STOP`、第 554 行 `0xd` → `BGM_TRACK_BATTLE_PREP`、第 557 行 `0xb` → `BGM_TRACK_TOWN`、第 563 行 `0xf` → `BGM_TRACK_ITEM_SHOP`、第 565 行 `0xe` → `BGM_TRACK_SHOP`、第 569 行 `10` → `BGM_TRACK_CHAPTER_INTRO`。第 382 行的 `(uint32)debug_bgm_idx` 不動。
   - `src/ui_menu/menufld.c`（`fd2_field_menu_status_save_load_quit_dispatch`）：第 367、385 行 `0xFFFFFFFF` → `BGM_TRACK_STOP`。
   - `src/life/main.c`：`main` 第 131 行 `0x12` → `BGM_TRACK_TITLE`、第 144 行 `0xFFFFFFFF` → `BGM_TRACK_STOP`；`fd2_main_menu_dispatcher` 第 297 行 `0xFFFFFFFF` → `BGM_TRACK_STOP`。以表格值傳入的呼叫（第 151、215、285、299、464 行）不動。
   - `src/anim/aniend.c`：`fd2_play_game_over_sequence` 第 355 行 `0xFFFFFFFF` → `BGM_TRACK_STOP`；`fd2_play_game_ending_cinematic` 第 648 行 `0xFFFFFFFF` → `BGM_TRACK_STOP`、第 654 行 `0x12` → `BGM_TRACK_TITLE`；`fd2_play_final_chapter_30_ending` 第 818 行 `4` → `BGM_TRACK_FINAL_ENDING`。
   - `src/battle/btl_turn.c`（`fd2_run_full_turn_cycle`）：第 532、562 行 `0xFFFFFFFF` → `BGM_TRACK_STOP`。以表格值傳入的第 546、570 行不動。
   - `src/ui_menu/promote.c`：`fd2_run_class_promotion_menu_main` 第 616 行 `0x10` → `BGM_TRACK_PROMOTION`、第 618 行 `0xb` → `BGM_TRACK_TOWN`；`fd2_run_revive_menu_main` 第 1043 行 `0x11` → `BGM_TRACK_REVIVE`、第 1045 行 `0xb` → `BGM_TRACK_TOWN`。
   - 行號以本紀錄寫成時的 src/ 為準；若已移動，以「函式內第 1 個引數是該字面值的 `fd2_set_bgm_track_with_fade` 呼叫」定位，上列每個函式內每個字面值的呼叫都要換。
5. tests/ 沒有引用這些字面值的原始碼，不需修改。
6. 建置後 FD2.EXE 應與套用前逐 byte 相同（`apply.py gate` 應為 identical）。

Ghidra 修改：

1. 建立 category `/fd2/audio`（若不存在）。
2. 在 `/fd2/audio` 建立 enum `bgm_track`，大小 4，成員：BGM_TRACK_STOP = -1（0xFFFFFFFF）、BGM_TRACK_FINAL_ENDING = 0x4、BGM_TRACK_CHAPTER_INTRO = 0xA、BGM_TRACK_TOWN = 0xB、BGM_TRACK_BATTLE_PREP = 0xD、BGM_TRACK_SHOP = 0xE、BGM_TRACK_ITEM_SHOP = 0xF、BGM_TRACK_PROMOTION = 0x10、BGM_TRACK_REVIVE = 0x11、BGM_TRACK_TITLE = 0x12；enum 描述寫 `FDMUS.DAT background-music track ids (track_id of fd2_set_bgm_track_with_fade)`。
3. `fd2_set_bgm_track_with_fade`（0x25977）的第 1 個參數（目前 `uint param_1`）型別改成 `bgm_track`、名稱改成 `track_id`，與 src/ 一致；第 2 個參數名稱改成 `loop_count`（型別 uint 不變）。呼叫慣例維持 `__cdecl`、兩個堆疊參數，改完對照 `rebuild_info/equivalence/watcom_abi.md` 確認沒變。
4. 不改任何標籤、不刪任何引用（本單位沒有 Ghidra 標籤項目）。

## Ghidra 標籤

| 位址 | 標籤 | 處置 | src/ 寫法 | 依據 |
| --- | --- | --- | --- | --- |

## 紀錄對應

| key | src/ 寫法 | 說明 |
| --- | --- | --- |
| I:000323df:0 | BGM_TRACK_STOP | |
| I:00032415:0 | BGM_TRACK_TOWN | |
| I:000327b9:0 | BGM_TRACK_STOP | |
| I:0002cd32:0 | BGM_TRACK_CHAPTER_INTRO | |
| I:0002d0ba:0 | BGM_TRACK_STOP | |
| I:0002d297:0 | BGM_TRACK_BATTLE_PREP | |
| I:0002d2b4:0 | BGM_TRACK_TOWN | |
| I:0002d2da:0 | BGM_TRACK_SHOP | |
| I:0002d2e0:0 | BGM_TRACK_ITEM_SHOP | |
| I:0002d2f7:0 | BGM_TRACK_CHAPTER_INTRO | |
| I:0001a247:0 | BGM_TRACK_STOP | |
| I:0001a2e5:0 | BGM_TRACK_STOP | |
| I:00026126:0 | BGM_TRACK_STOP | |
| I:0002c5cd:0 | BGM_TRACK_FINAL_ENDING | |
| I:0002c1aa:0 | BGM_TRACK_STOP | |
| I:0002c1f3:0 | BGM_TRACK_TITLE | |
| I:00022e69:0 | BGM_TRACK_STOP | |
| I:00031542:0 | BGM_TRACK_PROMOTION | |
| I:0003155b:0 | BGM_TRACK_TOWN | |
| I:0001a51b:0 | BGM_TRACK_STOP | |
| I:0001a5c5:0 | BGM_TRACK_STOP | |
| I:00030ff3:0 | BGM_TRACK_REVIVE | |
| I:00031004:0 | BGM_TRACK_TOWN | |
| I:0002599c:1 | BGM_TRACK_STOP | |
| I:000259e0:1 | BGM_TRACK_STOP | 第二次與 −1 比較，src/ 沒有對應的比較式（−1 已在 0x259A1 返回），常數仍是 BGM_TRACK_STOP |
| I:00025a43:1 | BGM_TRACK_PROMOTION | |
| I:00025a4a:1 | BGM_TRACK_REVIVE | |
| I:00025db3:0 | BGM_TRACK_TITLE | |
| I:00025e14:0 | BGM_TRACK_STOP | |
