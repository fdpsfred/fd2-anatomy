# 42：0x51E9F、0x53EF2、0x51EF5、0x53F22 四張選單範本改成 fd2_field_command_menu_loop／fd2_field_menu_status_save_load_quit_dispatch 的區域陣列初值

## 提議寫法

刪除四個全域，改成單位 fd2_field_command_menu_loop 兩個成員中帶初值的區域陣列：

- `data_fd2_ui_field_command_menu_options_template`（0x51E9F，`const int32[4]` {7,5,6,4}）與 `data_fd2_ui_field_command_menu_state_template`（0x53EF2，`const int32[MENU_SLOT_COUNT]` 全 0）改成 `fd2_field_command_menu_loop`（`src/ui_menu/menu.c`）的：

  ```c
  int32 sprite_groups[MENU_SLOT_COUNT] = { 7, 5, 6, 4 };
  int32 slot_disabled[MENU_SLOT_COUNT] = { 0, 0, 0, 0 };
  ```

- `data_fd2_ui_field_status_save_load_quit_menu_template`（0x51EF5，{12,13,14,15}）與 `data_fd2_ui_save_load_menu_state_template`（0x53F22，全 0）改成 `fd2_field_menu_status_save_load_quit_dispatch`（`src/ui_menu/menufld.c`）的：

  ```c
  int32 sprite_groups[MENU_SLOT_COUNT] = { 12, 13, 14, 15 };
  int32 slot_disabled[MENU_SLOT_COUNT] = { 0, 0, 0, 0 };
  ```

提出者列的改動：刪除 `ui_menu.h` 的 4 個 extern；刪除 `uitab.c` 的 4 個定義與區塊註解，原位置留簡短註解，同檔其他區塊註解中舉這些名稱當同族例子的句子改掉；classify 兩份 tsv 的 I:…:1 改 `MENU_SLOT_COUNT`、M:…:R 改成區域陣列初值的說法；三份資料物件紀錄與兩份函式紀錄改成區域陣列初值的說法；Ghidra 標籤與型別不變。精靈組編號 7～4、12～15 維持字面值。

## 理由與 asm 位址（提出者）

- 0x16F65-0x16F81：`MOV ECX,4`／`MOV EDI,ESP`／`MOV ESI,0x51E9F`／`REP MOVSD`，接著 `MOV ECX,4`／`LEA EDI,[ESP+0x10]`／`MOV ESI,0x53EF2`／`REP MOVSD`。
- 0x19E07-0x19E23：`MOV ECX,4`／`LEA EDI,[ESP+0x10]`／`MOV ESI,0x51EF5`／`REP MOVSD`，接著 `MOV ECX,4`／`MOV EDI,ESP`／`MOV ESI,0x53F22`／`REP MOVSD`。
- 兩段複製都在第一個呼叫之前；之後只把框架副本的位址交給 0x1741C、0x177FC、0x176B4；dispatch 另外只寫副本（0x19E71 `[ESP+8]=1`、0x19EA4 `[ESP+4]=1`）。
- 四個位址的引用都只在這兩段複製；0x51E9F 是 7、5、6、4，0x51EF5 是 12～15，0x53EF2 起 64 byte 全 0。
- `src_conventions.md`「唯讀資料的 const 與擺放」所列「開頭整段複製到框架、之後只用副本」的情形，與第 10、12、22、39、40 則做法相同。
- worktree 實測（HEAD 8ac02107）：兩段 REP MOVSD 與原版逐條相同；fd2_field_command_menu_loop 213 對 213 條，只差共用結尾位置的 10 條；dispatch 只差框架上陣列位置對調的 10 條與跨函式共用的取消區塊與結尾（21 條）。

## 相關的 key

- fd2_field_command_menu_loop：I:00016f65:1、I:00016f73:1、M:00016f71:R、M:00016f81:R
- fd2_field_menu_status_save_load_quit_dispatch：I:00019e07:1、I:00019e17:1、M:00019e15:R、M:00019e23:R
- `rebuild_info/records/data/object2_000514ca.md`、`object2_00051ee5.md`、`object2_00053a81.md`

## 提出者

單位 fd2_field_command_menu_loop（成員 fd2_field_command_menu_loop、fd2_field_menu_status_save_load_quit_dispatch）的改寫者（第 36 張，順序 494/496），worktree 分支 rewrite/fd2_field_command_menu_loop，HEAD 8ac02107。

## 狀態

通過。審核者：詞彙補充請求審核 agent（Ghidra 對齊佇列）。header 與 src/ 的改動都由提出的單位在它的 worktree 做，不在主線先改（理由見「套用的分工」）。

## 審核結果

審核者獨立讀了 `fd2_field_command_menu_loop`（0x16F55-0x1728B，213 條）與 `fd2_field_menu_status_save_load_quit_dispatch`（0x19DF7-0x1A30A，347 條）的全部指令，以及四個位址的引用與內容。

- get_xrefs_to：0x51E9F 只有 0x16F6C（DATA）、0x16F71（READ）；0x53EF2 只有 0x16F7C（DATA）；0x51EF5 只有 0x19E10（DATA）、0x19E15（READ）；0x53F22 只有 0x19E1E（DATA）。全程式沒有別的引用。
- read_memory：0x51E9F 是 `07 00 00 00 05 00 00 00 06 00 00 00 04 00 00 00`；0x51EF5 是 `0c 00 00 00 0d 00 00 00 0e 00 00 00 0f 00 00 00`；0x53EF2 起 64 byte（涵蓋 0x53F22～0x53F31）全 0。

fd2_field_command_menu_loop：

| 位址 | 內容 |
| --- | --- |
| 0x16F55-0x16F62 | 堆疊探測 `PUSH 0x54`／`CALL 0x36CD7`，保存 EBX、ESI、EDI，`SUB ESP,0x20` |
| 0x16F65-0x16F71 | `MOV ECX,4`、`MOV EDI,ESP`、`MOV ESI,0x51E9F`、`REP MOVSD`：精靈組範本複製到 [ESP]～[ESP+0xF] |
| 0x16F73-0x16F81 | `MOV ECX,4`、`LEA EDI,[ESP+0x10]`、`MOV ESI,0x53EF2`、`REP MOVSD`：停用旗標範本複製到 [ESP+0x10]～[ESP+0x1F] |
| 0x16F83 | 游標 0x53C57 歸零（不是呼叫） |
| 0x16F8D-0x16FC1 | 三次 `LEA EAX,[ESP+0x10]`／`PUSH`、`LEA EAX,[ESP+0x4]`（推了 4 byte，仍是 [ESP]）／`PUSH`，呼叫 0x1741C、0x177FC、0x176B4；第一個呼叫 0x16F97 在兩段複製之後 |

其餘指令沒有任何以 ESP 為基底讀寫 [ESP]～[ESP+0x1F] 的存取，也沒有再讀資料區：兩段副本只以位址交給 callee，本函式不寫。

fd2_field_menu_status_save_load_quit_dispatch：

| 位址 | 內容 |
| --- | --- |
| 0x19DF7-0x19E04 | 同上的堆疊探測與 `SUB ESP,0x20` |
| 0x19E07-0x19E15 | `MOV ECX,4`、`LEA EDI,[ESP+0x10]`、`MOV ESI,0x51EF5`、`REP MOVSD`：精靈組範本複製到 [ESP+0x10]～[ESP+0x1F] |
| 0x19E17-0x19E23 | `MOV ECX,4`、`MOV EDI,ESP`、`MOV ESI,0x53F22`、`REP MOVSD`：停用旗標範本複製到 [ESP]～[ESP+0xF] |
| 0x19E2F | 第一個呼叫（0x36FCC），在兩段複製之後 |
| 0x19E71 | `MOV [ESP+0x8],1`：開不了存檔時停用旗標副本第 2 項設 1 |
| 0x19EA4 | `MOV [ESP+0x4],1`：停用旗標副本第 1 項設 1 |
| 0x19EAE-0x19EDC | 三次 `MOV EAX,ESP`／`PUSH`（停用旗標副本）、`LEA EAX,[ESP+0x14]`（推了 4 byte，仍是精靈組副本 [ESP+0x10]）／`PUSH`，呼叫 0x1741C、0x177FC、0x176B4 |

其餘指令（0x19EE4 以後的存檔、讀取、離開分支與共用結尾）沒有讀寫 [ESP]～[ESP+0x1F]，也沒有再讀資料區。

判斷：

- 四個範本都只有函式開頭這一次整段複製，排在第一個呼叫之前；之後只把框架副本的位址交給 callee，dispatch 另有兩次只寫停用旗標副本。這是 `src_conventions.md`「唯讀資料的 const 與擺放」所列「函式開頭把它整段複製到框架，之後只讀副本」中「更長的是 `REP MOVSD`」的情形，規定寫成帶初值的區域陣列。與第 10、11、12、22、39、40 則是同一種做法。四個全域是重建時為放資料而造的，改寫後沒有引用，不保留。表的內容、長度、元素型別都不變。
- 陣列長度用 `MENU_SLOT_COUNT`（`ui_menu.h` 第 49 行，值 4）。I:00016f65:1、I:00019e07:1 原本以 `sizeof(<全域>) / sizeof(int32)` 認領，全域刪除後改用這個 header 常數，與 I:00016f73:1、I:00019e17:1 相同；不指定 `sizeof(<區域陣列>)`。
- 0x51E9F 緊接 0x51EAF（第 22 則已改成區域陣列初值），0x51EF5 緊接 0x51F05（第 40 則）；0x53EF2、0x53F22 與 0x53F02、0x53F12、0x53F32 相鄰，與編譯器依函式順序放區域陣列初值的排列相符。
- 精靈組編號 7、5、6、4 與 12～15 維持字面值，不另訂 enum：同族的 0x51EAF、0x51ED5、0x51F05 都保留字面值。
- 區域陣列名稱 `sprite_groups`、`slot_disabled` 與用法沒有矛盾（同一用途在 `fd2_game_options_menu_loop`、第 39、40 則同名）；名稱本身由單位的靜態 review 把關。
- 提出者說的 fndiff 結果是單位本身的改寫內容，審核者沒有重做；由單位自己的完整路徑關卡把關。
- Ghidra 四個標籤與型別照舊：比照第 12、22、40 則保留標籤，資料物件紀錄的處置寫「對應」。審核者沒有改 Ghidra，快照不變。

審核者補上提出者漏列的一處：`tools/state_snap/test_state_snap.py` 的實跑測試（第 629～635 行）以 `sn[s].lin("data_fd2_ui_field_command_menu_options_template")` 在兩邊各取範本位址；重建版的符號來自 wlink map（`tools/timing/timing.py` 的 `side_symbols` → `tools/emu/symbols.py` 的 `from_map`），全域刪除後重建版沒有這個名稱，`Symbols.addr` 會丟 `KeyError`，測試失敗。原版的符號來自 Ghidra，標籤保留，所以改成兩邊的框架參數都與原版這 16 byte 比對，測試的意義不變（見「套用的分工」第 7 項）。

另外，提出者列的資料物件紀錄行號是 worktree 上的；主線 HEAD 6eee36a6 上 `object2_00051ee5.md` 與 `object2_00053a81.md` 的對應行少 1，下面一律以主線行號與內容指明。

**通過。**

## 套用的分工

刪除全域會改到 data 與兩個成員的機器碼，依 `rebuild_info/verification.md`「改到 code 或 data」必須在單位的 worktree 走關卡、由合併佇列寫 baseline；主線的兩個成員（`src/ui_menu/menu.c` 第 58～66 行、`src/ui_menu/menufld.c` 第 249～257 行）還讀這四個全域，先在主線刪除 extern 會讓主線建置不過。所以審核者在主線只寫這份請求紀錄，沒有改 src/、沒有改 Ghidra，沒有遊戲函式改名（`rename.py` 沒有執行）。

由單位 fd2_field_command_menu_loop 的改寫者在 worktree 放進同一個改寫 commit 的：

1. `src/ui_menu/menu.c`、`src/ui_menu/menufld.c`：上面兩組帶初值的區域陣列，刪掉逐項指定；函式標頭說明兩份初值分別在哪個位址（menufld.c 第 202、203 行現在寫的是全域名，改成 0x51EF5／0x53F22 的初值）。
2. `src/include/ui_menu.h`：刪除 `data_fd2_ui_field_command_menu_options_template`、`data_fd2_ui_field_command_menu_state_template`、`data_fd2_ui_field_status_save_load_quit_menu_template`、`data_fd2_ui_save_load_menu_state_template` 四個 extern（主線第 331、332、334、335 行）。
3. `src/table/uitab.c`：
   - 刪除四個定義與前面的區塊註解（主線第 11～22、30～42、164～180、208～226 行），原位置各留一段簡短註解（寫法同 0x51EAF、0x53F02 那幾段），說明這 16 byte 是 `fd2_field_command_menu_loop` 或 `fd2_field_menu_status_save_load_quit_dispatch` 的區域陣列 sprite_groups／slot_disabled 的初值。
   - 其他區塊註解中舉這些全域當同族例子或配對對象的句子（主線第 204 行 `data_fd2_ui_player_action_menu_state_template` 區塊中的 `data_fd2_ui_field_command_menu_state_template @ 0x53EF2`）改成初值的說法，或改舉合併時仍存在的全域。第 41 則同樣要刪掉 0x53F12 那一段；哪一則先合併，後合併的一方依當時的檔案內容處理，不留下指向已刪除全域的句子。
4. `rebuild_info/records/classify/fd2_field_command_menu_loop.tsv`：
   - I:00016f65:1：`target` 改成 `` `MENU_SLOT_COUNT` ``；note 的中性寫法把全域名改成「0x51E9F 的 16 byte 範本（區域陣列 sprite_groups 的初值）的元素數 4」，「src/ 沒有具名常數」改成區域陣列初值、長度寫成 `MENU_SLOT_COUNT`。
   - I:00016f73:1：`target` 不變；note 的中性寫法同樣把 `` `data_fd2_ui_field_command_menu_state_template` `` 改成「0x53EF2 的 16 byte 範本（區域陣列 slot_disabled 的初值）」，並改掉「src/ 沒有具名常數」。
   - M:00016f71:R 的 `target` 改成「資料區 0x51E9F 起整段 16 byte 範本：4 個 int32 角落精靈組編號（值 7、5、6、4），是區域陣列 sprite_groups 的初值」；M:00016f81:R 改成「資料區 0x53EF2 起整段 16 byte 範本：4 個 int32 方向槽停用旗標（全部為 0），是區域陣列 slot_disabled 的初值」。區域陣列名不放進反引號；`range` 照舊。
5. `rebuild_info/records/classify/fd2_field_menu_status_save_load_quit_dispatch.tsv`：I:00019e07:1、I:00019e17:1、M:00019e15:R、M:00019e23:R 比照第 4 項改（0x51EF5 的值 0xC～0xF 是 sprite_groups 的初值，0x53F22 是 slot_disabled 的初值）。
6. 資料物件紀錄（行號是主線的；ref 列、「## 套用」與「## 交出的事項」不改）：
   - `object2_000514ca.md`：第 88 行說明 0x51E9F 是區域陣列初值（0x51EAF、0x51ED5 已是）；第 165 行從全域型別表移除；第 202 行「範本表」的說法改成區域陣列初值；第 363 行處置改「對應」，src/ 寫法欄寫「`fd2_field_command_menu_loop` 的區域陣列 sprite_groups 的初值」；第 443、537 行（I:00016f65:1）寫法改成 `MENU_SLOT_COUNT`，說明中「src/ 目前以四個逐項指定表達」改成區域陣列初值。第 371、372 行 ref 列不動。
   - `object2_00051ee5.md`：第 14 行改成「`fd2_field_menu_status_save_load_quit_dispatch` 的區域陣列 sprite_groups 的初值」（寫法同第 15 行的 0x51F05）；第 42 行說明改成這 16 byte 是區域陣列的初值；第 57 行從全域型別表移除；第 218 行處置改「對應」，src/ 寫法欄寫「`fd2_field_menu_status_save_load_quit_dispatch` 的區域陣列 sprite_groups 的初值」；第 265、283 行（I:00019e07:1）寫法改成 `MENU_SLOT_COUNT`，說明中「src/ 逐項指定、沒有這段複製，src/ 不必改寫」改成區域陣列初值。第 179、198、199 行是當時已執行的套用指示，第 232、233 行是 ref 列，不改。
   - `object2_00053a81.md`：第 182、184 行從全域型別表移除；第 379、383 行處置改「對應」，src/ 寫法欄分別寫「`fd2_field_command_menu_loop` 的區域陣列 slot_disabled 的初值」「`fd2_field_menu_status_save_load_quit_dispatch` 的區域陣列 slot_disabled 的初值」；第 448、449、706、750 行已是 `MENU_SLOT_COUNT` 不動；第 387、393 行 ref 列不動。
7. `tools/state_snap/test_state_snap.py` 第 629～635 行：範本位址只從原版取（`sn["orig"].lin("data_fd2_ui_field_command_menu_options_template")`，原版符號來自 Ghidra，標籤保留），兩邊的 `frame_arg` 所指 16 byte 都與原版這 16 byte 比對；註解改成重建版是 `fd2_field_command_menu_loop` 區域陣列 sprite_groups 的初值。`tools/state_snap/_index.md` 第 85 行對應的句子（「`src/ui_menu/menu.c` 從 `data_fd2_ui_field_command_menu_options_template` 複製」）同步改寫。這個實跑測試要 DOSBox-X 與 Ghidra，改完照該檔 `_index.md` 的方式實跑一次確認通過。
8. `rebuild_info/records/functions/fd2_field_command_menu_loop.md` 第 19、23、24 行與 `functions/fd2_field_menu_status_save_load_quit_dispatch.md` 第 25、26 行：「由 0x… 範本複製」改成區域陣列以 0x… 的 16 byte 為初值。
9. 改完後跑資料物件與靜態 review 的點名，再走完整路徑的關卡。若點名有檢查因「Ghidra 標籤保留、src/ 刪除全域」而失敗，回報給問題帳本，不要以刪掉紀錄繞過。

不改的：`tools/data_emit/data/data_routing.json`、`tools/src_refine/data/` 下的 json、`.scratch/src-ghidra-refine-run/` 下的清單是先前階段的產出紀錄，與第 11、12、22、39、40 則相同不改；`ghidra_snapshot/` 隨 Ghidra 標籤不變。知識庫 `program_info/table.md` 第 39 行以這個全域當 uitab.c 的例子，已記進問題帳本（kb）留給第 4 階段。

## 意義被推翻而受影響的函式

無。範本的內容、長度與意義都沒有變，只是宣告的位置由全域改成區域陣列。兩個成員是四個範本唯一的使用者，都在提出者的單位。
