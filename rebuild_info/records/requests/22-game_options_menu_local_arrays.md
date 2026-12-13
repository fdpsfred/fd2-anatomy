# 22：0x51EAF、0x53F02 兩張遊戲選項選單範本改成 fd2_game_options_menu_loop 的區域陣列初值

## 提議寫法

刪除兩個全域：`data_fd2_ui_game_options_menu_slots_template`（0x51EAF，`const int32[4]`）與 `data_fd2_ui_game_options_menu_state_template`（0x53F02，`const int32[MENU_SLOT_COUNT]`），改成 `fd2_game_options_menu_loop`（`src/ui_menu/menucfg.c`）中兩個帶初值的區域陣列：

```c
int32 sprite_groups[MENU_SLOT_COUNT] = {
    OPTIONS_SPRITE_GROUP_BGM_ON, OPTIONS_SPRITE_GROUP_SFX_ON,
    OPTIONS_SPRITE_GROUP_SPEED_NORMAL, OPTIONS_SPRITE_GROUP_TERRAIN_HUD_ON
};
int32 slot_disabled[MENU_SLOT_COUNT] = { 0, 0, 0, 0 };
```

1. 刪除 `src/include/ui_menu.h` 中兩個 extern 宣告（第 335、336 行）。
2. 刪除 `src/table/uitab.c` 中兩個定義與它們前面的區塊註解，原位置各留一段簡短註解，說明這 16 byte 是 `fd2_game_options_menu_loop` 區域陣列的初值（與第 10、12 則同一種做法）。0x51EAF 原註解中「text-token」一類的錯誤說法（後續事項第 537 則）隨刪除消失；仍然有效的內容（每個角落一個精靈組，精靈編號是組編號 × 3 + 停用旗標 × 2）搬到函式標頭。
3. 函式本體改用這兩個區域陣列，刪掉八個逐項指定。

區域陣列的名稱由單位的靜態 review 把關，本請求不裁決。

## 理由與 asm 位址（提出者）

- 0x1729C-0x172AA `MOV ECX,4`／`LEA EDI,[ESP+0x10]`／`MOV ESI,0x51EAF`／`REP MOVSD`，0x172AC-0x172B8 `MOV ECX,4`／`MOV EDI,ESP`／`MOV ESI,0x53F02`／`REP MOVSD`，都在第一個呼叫之前；之後只用框架上的副本（傳給 0x17324、0x17334、0x1734A 三個 callee）。
- get_xrefs_to 0x51EAF 只有 0x172A5（DATA）與 0x172AA（READ），0x53F02 只有 0x172B3（DATA），都在本函式。0x51EAF 是 0x12、0x14、0x16、0x18 四個 int32；0x53EF2～0x53F31 全部是 0。
- 旁證：0x53EF2、0x53F02、0x53F12、0x53F22、0x53F32 五張全 0 的狀態範本相鄰排列，與 WPP386 把零初值區域陣列放進 `_BSS`（`original_compiler.md`「記憶體模型」）相符。
- 現行八個逐項指定編成八組 `MOV EAX,[全域]`／`MOV [ESP+n],EAX`，堆疊探測值是 0x34（原版 0x3C），而且沒有保存 ESI、EDI。
- worktree 試做：改成兩個區域陣列（加上上槽經暫存變數、音效與 BGM 開關的寫法調整）後，與 menu.c 同一個編譯單位編譯時指令距離 0（93 對 93）；正式建置單獨編譯時距離 5，只差原版 0x17355 跳進 `fd2_field_command_menu_loop` 共用尾段 0x16FDD 那一處。

## 相關的 key

- `rebuild_info/records/classify/fd2_game_options_menu_loop.tsv`：I:0001729c:1、M:000172aa:R、M:000172b8:R（審核者補：I:000172ac:1 的 note）。
- `rebuild_info/records/data/object2_000514ca.md` 第 88、166、366、446 行（審核者補：第 545 行）。
- `rebuild_info/records/data/object2_00053a81.md` 第 183、383 行（第 452 行已是 `MENU_SLOT_COUNT`）。
- Ghidra 的兩個標籤與型別照舊，比照第 12 則。

## 提出者

單位 fd2_game_options_menu_loop 的改寫者（第 36 張，順序 282/496）。

## 狀態

通過。審核者：詞彙補充請求審核 agent（Ghidra 對齊佇列）。

## 審核結果

審核者獨立讀了 `fd2_game_options_menu_loop`（0x1728C-0x173E5，93 條指令）的全部指令，以及兩個位址的引用與內容。

- get_xrefs_to 0x51EAF：0x172A5（DATA）、0x172AA（READ）；get_xrefs_to 0x53F02：0x172B3（DATA）。全程式沒有別的引用。
- read_memory 0x51EAF 起 16 byte 是 `12 00 00 00 14 00 00 00 16 00 00 00 18 00 00 00`，即 `OPTIONS_SPRITE_GROUP_BGM_ON`、`_SFX_ON`、`_SPEED_NORMAL`、`_TERRAIN_HUD_ON`（`ui_menu.h` 第 72～75 行）；0x53EF2 起 80 byte 全部是 0。

| 位址 | 內容 |
| --- | --- |
| 0x1728C-0x17291 | 堆疊探測 `PUSH 0x3C`／`CALL 0x36CD7` |
| 0x17296-0x17299 | 保存 EBX、ESI、EDI，`SUB ESP,0x20`：框架 32 byte，正好是兩個 16 byte 陣列 |
| 0x1729C-0x172AA | `MOV ECX,4`、`LEA EDI,[ESP+0x10]`、`MOV ESI,0x51EAF`、`REP MOVSD`：精靈組範本複製到 [ESP+0x10]～[ESP+0x1F] |
| 0x172AC-0x172B8 | `MOV ECX,4`、`MOV EDI,ESP`、`MOV ESI,0x53F02`、`REP MOVSD`：停用旗標範本複製到 [ESP+0]～[ESP+0xF] |
| 0x172BA | 第一個寫入全域的動作；複製都在任何呼叫之前 |
| 0x172C4-0x17318 | 迴圈開頭依四個開關重算 [ESP+0x10]、[ESP+0x14]、[ESP+0x18]、[ESP+0x1C]（基底 0x12、0x14、0x16、0x18 加 0 或 1） |
| 0x1731C-0x17324、0x1732C-0x17334、0x17342-0x1734A | 以 ESP（停用旗標陣列）與 ESP+0x10（精靈組陣列）兩個位址呼叫 0x1741C、0x177FC、0x176B4 |
| 0x17355 | `JZ 0x16FDD`：跳進 `fd2_field_command_menu_loop` 的共用尾段返回 |

判斷：

- 兩張表各自只有開頭的一次整段複製（`MOV ESI,<表>`／`REP MOVSD`），之後只以框架上的副本運作；資料區的表沒有被直接以索引讀取。這是 `src_conventions.md`「唯讀資料的 const 與擺放」所列「函式開頭把它整段複製到框架，之後只讀副本」中「更長的是 `REP MOVSD`」的情形，規定寫成帶初值的區域陣列。複製排在第一個呼叫之前，與「宣告時帶初值」相符。框架大小 0x20 正好容納兩個 16 byte 陣列，沒有多餘空間。
- 本函式沒有寫 [ESP+0]～[ESP+0xF]：停用旗標只在 callee 讀。精靈組陣列在迴圈中被重算覆寫，但初值仍來自整段複製，寫成帶初值的區域陣列與 asm 一致。陣列長度 4 用 `MENU_SLOT_COUNT`（`ui_menu.h` 第 49 行，值 4）表示：兩個陣列都是四個角落各一項，與同族其他選單的寫法一致。
- 這與第 10、11、12 則是同一種做法。兩個全域是重建時為放資料而造的，改寫後沒有引用，不保留。表的內容、長度、元素型別與唯讀的認定都不變。
- Ghidra 的標籤 `data_fd2_ui_game_options_menu_slots_template`、`data_fd2_ui_game_options_menu_state_template` 與型別照舊：這兩段在原版確實是資料區的獨立項目，比照第 12 則保留標籤、紀錄的處置寫「對應」。審核者沒有改 Ghidra，快照不變。
- 區域陣列的名稱（提議 `sprite_groups`、`slot_disabled`）由單位的靜態 review 把關，本請求不裁決；它們與上表的用法沒有矛盾。
- 提出者所說的建置結果（同一編譯單位時距離 0、單獨編譯時距離 5）以及上槽暫存變數與開關寫法的調整，是單位本身的改寫內容，審核者沒有重做；由單位自己的完整路徑關卡把關。

**通過。**

## 套用的分工

改到 code 與 data（刪除 `_DATA` 的 16 byte 與 `_BSS`／資料段的 16 byte 全域，並改變 `fd2_game_options_menu_loop` 的機器碼），依 `rebuild_info/verification.md`「改到 code 或 data」必須在單位的 worktree 走關卡、由合併佇列寫 baseline。主線的本函式還讀這兩個全域，先在主線刪除會讓主線建置不過。所以審核者在主線只寫這份請求紀錄，沒有改 src/、沒有改 Ghidra、沒有識別字改名（`rename.py` 沒有執行）。

由單位 fd2_game_options_menu_loop 的改寫者在 worktree 放進同一個改寫 commit 的：

1. `src/ui_menu/menucfg.c`：兩個帶初值的區域陣列，刪掉八個逐項指定；函式標頭補上「每個角落一個精靈組，精靈編號是組編號 × 3 + 停用旗標 × 2」，並說明兩個陣列的初值在 0x51EAF、0x53F02。
2. `src/include/ui_menu.h`：刪除兩個 extern 宣告。
3. `src/table/uitab.c`：刪除兩個定義與前面的區塊註解，原位置各留一段簡短註解。另外 `data_fd2_ui_player_action_menu_state_template`（0x53F12）的區塊註解最後一句以「e.g. data_fd2_ui_game_options_menu_state_template @ 0x53F02」舉同族的例子，這個名稱刪除後要改舉仍存在的同族全域（例如 `data_fd2_ui_field_command_menu_state_template @ 0x53EF2`）。
4. `rebuild_info/records/classify/fd2_game_options_menu_loop.tsv`：
   - I:0001729c:1 的 `target` 改成 `` `MENU_SLOT_COUNT` ``，note 的中性寫法中的全域名改成「0x51EAF 的 16 byte 範本（區域陣列的初值）」。
   - I:000172ac:1 的 note 中性寫法同樣把 `data_fd2_ui_game_options_menu_state_template` 改成「0x53F02 的 16 byte 範本（區域陣列的初值）」；「src/ 寫成四個逐項指定」的說法改成區域陣列初值。
   - M:000172aa:R、M:000172b8:R 的 `target` 改成「資料區 0x51EAF／0x53F02 的 16 byte 範本（區域陣列 `<名稱>` 的初值）」，`range` 照舊。
5. `rebuild_info/records/data/object2_000514ca.md`：
   - 第 88 行設計說明：0x51EAF 由 src/ 全域改為 `fd2_game_options_menu_loop` 的區域陣列初值（請求第 22 則），初值寫成四個 enum 成員名的結論照舊；「src/ 以四個逐項指定表達複製」的說法對 0x51EAF 不再成立。
   - 第 166 行：從全域型別表移除。
   - 第 366 行：處置改「對應」，src/ 寫法欄寫「`fd2_game_options_menu_loop` 的區域陣列 `<名稱>` 的初值」；第 375 行 `ref:` 列不動。
   - 第 446 行與第 545 行（紀錄對應的 I:0001729c:1）：寫法改成 `MENU_SLOT_COUNT`，與 classify 的轉錄一致。
   - 第 213、223、226、233 行是當時已執行的套用指示與交出事項，不改。
6. `rebuild_info/records/data/object2_00053a81.md`：第 183 行從全域型別表移除；第 383 行處置改「對應」，src/ 寫法填區域陣列初值；第 391 行 `ref:` 列與第 452 行不動。
7. 改完後跑資料物件與靜態 review 的點名，再走完整路徑的關卡。若點名有檢查因「Ghidra 標籤保留、src/ 刪除全域」而失敗，回報給問題帳本，不要以刪掉紀錄繞過。

不改的：`tools/data_emit/data/data_routing.json`、`tools/src_refine/data/` 下的 json、`.scratch/src-ghidra-refine-run/` 下的清單與議題是先前階段的產出紀錄，與第 11、12 則相同不改。知識庫沒有引用這兩個全域名。

## 意義被推翻而受影響的函式

無。兩張範本的內容、長度與意義都沒有變，只是宣告的位置由全域改成區域陣列；`fd2_game_options_menu_loop` 是唯一的使用者，就是提出者的單位。
