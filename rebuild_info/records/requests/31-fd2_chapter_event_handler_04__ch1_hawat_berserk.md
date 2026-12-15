# 31：fd2_chapter_event_handler_04__ch1_hawate_berserk 改名 fd2_chapter_event_handler_04__ch1_hawat_berserk

## 提議寫法

- 函式 `fd2_chapter_event_handler_04__ch1_hawate_berserk`（0x343E2）改成 `fd2_chapter_event_handler_04__ch1_hawat_berserk`，原型不變：`void fd2_chapter_event_handler_04__ch1_hawat_berserk(uint32 event_arg);`（宣告在 src/include/field.h，定義在 src/field/chevt1.c，分派表項在 src/table/btltab.c）。
- 以 `tools/rewrite_run/rename.py` 轉錄到 src/、紀錄（functions/、classify/ 的檔名與 data/ 的說明文字）、改名紀錄，以及 Ghidra 0x343E2 的函式名。
- 知識庫 `chapters/chapter_01.md`、`program_info/field.md` 是否一併改，由審核者決定。
- `assets/proper_nouns.md` 0x03 這一列的「既有寫法」欄改完後沒有待修正的寫法，透過 `tools/proper_noun_inventory/data/proper_nouns.tsv` 重新產生。
- `tools/proper_noun_occurrences/test_proper_noun_occurrences.py` 中的 `hawate` 是否要動，由審核者決定。

## 理由與 asm 位址（提出者）

- `assets/proper_nouns.md` 0x03 哈瓦特的識別字是 `HAWAT`，「既有寫法」欄點名的正是這個函式的 hawate；src/ 已有 `CHAR_HAWAT`（common.h）。識別字中的專有名詞照對照表寫，與第 28 則（wode 改成 ward）同類。
- 被改的是哈瓦特：0x343EC `MOV EAX,[0x53A45]`（`data_fd2_battle_runtime_char_array_ptr`）、0x343F1 `ADD EAX,0x410`（槽 0xD × 0x50）、0x343F6 `MOV byte ptr [EAX+6],1`（`team = TEAM_NPC`）。槽 0xD 由第 1 章的放置順序推得是哈瓦特；觸發來源是 record[9] 哈諾的死亡 drop（kind 2，param 4 = 分派表 0x51B91 第 4 項 0x51BA1）。
- 名稱中 04、ch1、berserk 都已核對，沿用不改。

## 相關的 key

- `classify/fd2_chapter_event_handler_04__ch1_hawate_berserk.tsv` 的 I:000343f1:1（`data_fd2_battle_runtime_char_array_ptr[0xD]`）、M:000343f6:W（`runtime_char.team`）、I:000343f6:1（`TEAM_NPC`）。

## 提出者

單位 fd2_chapter_event_handler_04__ch1_hawate_berserk 的改寫者（第 36 張）。單位內的可讀性改寫、標頭與註解、review 紀錄與關卡在改名之後由該單位處理，不在請求範圍內。

## 狀態

通過，採用提議的名稱 `fd2_chapter_event_handler_04__ch1_hawat_berserk`。審核者：詞彙補充請求審核 agent（Ghidra 對齊佇列）。

## 審核結果

審核者獨立讀了 0x343E2-0x34421 的全部指令、0x343E2 的引用，以及決定槽 0xD 是誰的放置路徑。

| 位址 | 內容 |
| --- | --- |
| 0x343E2-0x343E7 | `__CHK(0x28)` |
| 0x343EC-0x343F6 | 戰鬥角色陣列（[0x53A45]）+0x410 即第 0xD 項，+6（`runtime_char.team`）寫成 1（`TEAM_NPC`） |
| 0x343FA-0x34421 | `fd2_display_dialog_scene`（0x15F84）顯示目前章節文字第 7 頁，其餘參數與同檔其他 handler 相同 |

- get_xrefs_to 0x343E2 只有 0x51BA1（DATA），即分派表 0x51B91 的第 4 項；名稱中的 04 成立。
- 槽 0xD 是哈瓦特，依放置順序逐步核對：
  - `fd2_load_chapter_battle_data`（src/rsrc/rsrc.c）把 `data_fd2_battle_runtime_char_count` 設成 `party_slot_count`；FDFIELD.DAT 第 1 章戰場設定（resource 1）的 `party_slot_count` 是 4，`spawn_group` 為 0 的 record 一筆也沒有（`tools/decoders/fdfield_char_spawn_decoder.py --chapter 1` 解出 30 筆，+0x15 依序是 1×4、2×4、7、3、4×4、5×5、6×4、11×3、10×4）。
  - `fd2_chapter_01_init` 第 1 章正式戰鬥段以 `fd2_animate_party_addition_with_appear_effect(1)`、`(2)` 放入第 1、2 組各 4 名（record[0..7]），佔槽 4～0xB；序章的兩張地圖各自重新初始化戰場，不影響這裡的槽號。
  - 第 1 章的 turn event 只有 4 筆，第一筆是第 3 回合的 handler_00（0x341DB）。它先 `fd2_init_runtime_char_from_base_growth(1)`（加入隊伍名冊，不佔戰鬥槽），再 0x341F2 `fd2_load_chapter_portraits_and_dump_tmp(3)` 放入第 3 組（只有 record[9]，char 0x01 哈諾）到槽 0xC，0x3425C `fd2_load_chapter_portraits_and_dump_tmp(7)` 放入第 7 組（只有 record[8]，char 0x03 哈瓦特，team 2）到槽 0xD。
  - record[9] 的 drop 是 kind 2、param 4，哈諾陣亡時分派第 4 項，也就是本函式；此時哈諾已在場，槽 0xD 一定已是哈瓦特。
- `assets/proper_nouns.md` 0x03 哈瓦特的識別字是 `HAWAT`，src/ 的 `CHAR_HAWAT` 已照它寫；函式名的 hawate 是那張表「既有寫法」欄列出的待修正寫法。berserk（哈瓦特由玩家操控翻成 NPC 自走）與 asm 相符，不在改名範圍內，沿用。

判斷：函式名中的人名依專有名詞對照表改成 hawat，其餘部分不變。改名通過，原型不變（`void __cdecl(uint)`）。

套用：

- 名稱以 `tools/rewrite_run/rename.py` 轉錄到 src/（chevt1.c、field.h、btltab.c）、紀錄（本函式的 classify/、functions/ 檔名一併改；`functions/fd2_enemy_turn_phase_team0.md` 的說明文字）、改名紀錄，以及 Ghidra 的函式名（0x343E2）。
- rename.py 不處理而由審核者改的：
  - `assets/proper_nouns.md`：0x03 的「既有寫法」欄已沒有待修正的寫法，改 `tools/proper_noun_inventory/data/proper_nouns.tsv` 清空該欄後以該工具重新產生（`compare_kb.py --enemy-base` 取 Ghidra 的 `data_fd2_battle_enemy_data_table` 0x61AF9；機械點名通過，只有這一列不同）。
  - 知識庫：`chapters/chapter_01.md`、`program_info/field.md` 改成新名。
- 不改的：
  - `tools/proper_noun_occurrences/test_proper_noun_occurrences.py` 中的 `F("hawate", "fd2_x__ch1_hawate_berserk")` 是測試搜尋函式的虛構輸入，不依賴 src/ 或對照表的內容，不改。
  - `tools/code_emit/data/`、`tools/src_refine/data/` 下的 json、`.scratch/` 下的清單與草稿是先前階段的產出紀錄，與第 28 則相同不改。`ghidra_snapshot/` 由匯出更新。
- 關卡：建置零警告（含組語逐條比對）；`hash_check.py`（byte-identical）與 `eqcheck.py`（PASS[STRICT]）顯示 FD2.EXE 與 baseline 逐 byte 相同，baseline 不必更新；`tools/proper_noun_occurrences` 的測試通過；`rollcall.py --overlap --transcribed`、`data_rollcall.py --complete` 都是 failures 0；Ghidra 沒有 error bookmark，0x343E2 的原型不變，快照只有 functions.txt 一列的函式名不同。

## 意義被推翻而受影響的函式

無。只是人名的拼法跟上專有名詞對照表，行為的理解沒有改變；`fd2_enemy_turn_phase_team0` 的紀錄只以函式名提到本函式，由改名轉錄跟上。
