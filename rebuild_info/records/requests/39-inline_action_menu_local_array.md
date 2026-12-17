# 39：0x51ED5 的行動選單範本改成 fd2_player_inline_action_menu_dispatch 的區域陣列初值，參數改名 slot_disabled

## 提議寫法

1. 刪除全域 `data_fd2_ui_inline_action_menu_template`（0x51ED5，`const int32[4]`）：刪掉 `src/include/ui_menu.h` 第 334 行的 extern，以及 `src/table/uitab.c` 第 27～38 行的定義與它的區塊註解；原位置留一段簡短註解，說明這 16 byte 是 `fd2_player_inline_action_menu_dispatch` 區域陣列的初值（做法同第 22 則）。uitab.c 第 214、223 行提到這個名稱與 `pSlot_disable_arr` 的註解一併改寫。
2. `fd2_player_inline_action_menu_dispatch`（`src/ui_menu/menu.c`）改用帶初值的區域陣列 `int32 sprite_groups[MENU_SLOT_COUNT] = { 0, 1, 2, 3 };`，刪掉四個逐項指定。初值依位址順序是四個角落（上、左、右、下）的精靈組編號；提出者沒有核對這四個精靈組各畫什麼，初值先寫成字面值，要不要另訂 enum 由審核者決定。
3. 原型的第 2 個參數 `pSlot_disable_arr` 改名 `slot_disabled`（`ui_menu.h` 第 405～406 行與定義），與 `fd2_game_options_menu_loop` 的區域陣列同名。它是 int32[MENU_SLOT_COUNT] 停用旗標，以 `enum menu_slot` 為索引。

## 理由與 asm 位址（提出者）

- 0x18DA7-0x18DB5 依序是 `MOV ECX,4`、`LEA EDI,[ESP+0x64]`、`MOV ESI,0x51ED5`、`REP MOVSD`，在任何呼叫之前就把範本整段複製到框架 −0x30。之後只把這份副本的位址當第 1 個參數，傳給 0x1741C、0x177FC、0x176B4（0x18E62、0x18EE5、0x18EFF）。依 `src_conventions.md`「唯讀資料的 const 與擺放」表的第二列，這種讀法要寫成帶初值的區域陣列。
- get_xrefs_to 0x51ED5 只有 0x18DB0（DATA）與 0x18DB5（READ），都在本函式內。read_memory 0x51ED5 起的 16 byte 是 `00000000 01000000 02000000 03000000`。
- worktree 試做（fndiff，原版 225 條）：區域陣列加上其餘可讀性改寫，225 條全部相同。保留全域、以四個逐項指定複製時是 224 條，差 56；以 memcpy 複製時編譯失敗（沒有宣告）；現行 src/ 是 230 條，差 74。
- 參數改名：現名帶匈牙利式前綴 `p`，`_arr` 沒有說出內容；asm 中這個參數是停用旗標的指標（0x18DBE、0x18DE5、0x18E38、0x18E83、0x18EA0、0x18EC8 的寫入，以及以第 2 個參數傳給 0x1741C、0x177FC、0x176B4）。

## 相關的 key

- `rebuild_info/records/classify/fd2_player_inline_action_menu_dispatch.tsv`：I:00018da7:1（target 改為 `MENU_SLOT_COUNT`）、M:00018db5:R、M:00018db5:W。
- `rebuild_info/records/data/object2_000514ca.md` 第 88、167、368、378、446、548 行。
- `program_info/spell.md` 第 212 行提到 `pSlot_disable_arr`。
- Ghidra 的標籤與型別照舊，比照第 22 則。

## 提出者

單位 fd2_player_inline_action_menu_dispatch 的改寫者（第 36 張，順序 486/496）。

## 狀態

通過。審核者：詞彙補充請求審核 agent（Ghidra 對齊佇列）。

## 審核結果

審核者獨立讀了 `fd2_player_inline_action_menu_dispatch`（0x18D8C-0x190AB）的全部指令，以及 0x51ED5 的引用與內容。

- get_xrefs_to 0x51ED5：0x18DB0（DATA）、0x18DB5（READ），全程式沒有別的引用。read_memory 0x51ED5 起 16 byte 是 `00 00 00 00 01 00 00 00 02 00 00 00 03 00 00 00`。

| 位址 | 內容 |
| --- | --- |
| 0x18D8C-0x18D91 | 堆疊探測 `PUSH 0xB0`／`CALL 0x36CD7` |
| 0x18D96-0x18D9A | 保存 EBX、ESI、EDI、EBP，`SUB ESP,0x84`：入口 ESP 是 ESP+0x94，參數在 [ESP+0x98]（char_idx）、[ESP+0x9C]（第 2 個參數）、[ESP+0xA0]（have_moved） |
| 0x18DA7-0x18DB5 | `MOV ECX,4`、`LEA EDI,[ESP+0x64]`、`MOV ESI,0x51ED5`、`REP MOVSD`：範本複製到 [ESP+0x64]～[ESP+0x73]，在第一個呼叫（0x18DD1）之前 |
| 0x18DB7-0x18DBE、0x18DDE-0x18DE5、0x18E31-0x18E38 | 第 2 個參數指向的第 0 個 int32 寫 0 或 1 |
| 0x18E7C-0x18E83 | 同一指標 +8（第 2 個 int32）寫 1 |
| 0x18E99-0x18EA0、0x18EC1-0x18EC8 | 同一指標 +4（第 1 個 int32）寫 1 |
| 0x18E4C-0x18E53、0x18ECF-0x18ED6 | 第 2 個參數當唯一參數傳給 0x173E7 |
| 0x18E5B-0x18E67、0x18EDE-0x18EEA、0x18EF8-0x18F04 | `PUSH [ESP+0x9C]`（第 2 個參數）後 `LEA EAX,[ESP+0x68]`（多推了 4 byte，仍是框架副本 [ESP+0x64]）當第 1 個參數，呼叫 0x1741C、0x177FC、0x176B4 |

判斷：

- 0x51ED5 只有開頭這一次整段複製，之後本函式沒有再讀資料區，也沒有寫 [ESP+0x64]～[ESP+0x73]，框架副本只以位址交給三個 callee。這是 `src_conventions.md`「唯讀資料的 const 與擺放」所列「函式開頭把它整段複製到框架，之後只讀副本」中「更長的是 `REP MOVSD`」的情形，規定寫成帶初值的區域陣列。複製排在第一個呼叫之前，與宣告時帶初值相符。陣列長度用 `MENU_SLOT_COUNT`（`ui_menu.h` 第 49 行，值 4）：四個角落各一項，與第 22 則同族選單的寫法一致。
- 這與第 10、11、12、22 則是同一種做法。全域是重建時為放資料而造的，改寫後沒有引用，不保留。表的內容、長度、元素型別與唯讀的認定都不變。
- 初值寫成字面值 `{ 0, 1, 2, 3 }`，不另訂 enum。元素是 callee 用來算精靈編號的精靈組編號（第 22 則與 `fd2_open_settings_dialog_with_slide` 的紀錄），但這四個組在精靈表中各畫什麼，提出者與審核者都沒有核對，沒有依據就不取名；同族的 0x51E9F（`{ 7, 5, 6, 4 }`）也保留字面值。函式現行標頭說這四項是「the four slot ids」，元素其實是精靈組編號，只是數值恰好等於槽號；標頭改由單位自己的改寫修正。
- 第 2 個參數：上表的寫入只有 0 與 1，位移 0、4、8 依序對應 `enum menu_slot` 的 UP、LEFT、RIGHT，並以停用旗標陣列的身分交給 0x173E7（`fd2_select_first_enabled_menu_slot`）與三個 cross menu callee 的第 2 個參數。`slot_disabled` 說出了內容與索引，與 `fd2_game_options_menu_loop` 同一用途的區域陣列同名；現名的 `p` 前綴與 `_arr` 都不符 `src_conventions.md` 的寫法。只是參數改名，意義沒有變。
- 區域陣列的名稱 `sprite_groups` 與用法沒有矛盾；名稱本身由單位的靜態 review 把關。
- Ghidra 的標籤 `data_fd2_ui_inline_action_menu_template` 與型別照舊：這段在原版確實是資料區的獨立項目，比照第 12、22 則保留標籤，紀錄的處置寫「對應」。參數名由單位的 Ghidra 對齊依 src/ 寫入。審核者沒有改 Ghidra，快照不變。
- 提出者所說的 fndiff 結果是單位本身的改寫內容，審核者沒有重做；由單位自己的完整路徑關卡把關。

**通過。**

## 套用的分工

刪除全域會改到 data 與 `fd2_player_inline_action_menu_dispatch` 的機器碼，依 `rebuild_info/verification.md`「改到 code 或 data」必須在單位的 worktree 走關卡、由合併佇列寫 baseline；主線的本函式還讀這個全域，先在主線刪除會讓主線建置不過。參數改名要與定義一起改才一致。所以審核者在主線只寫這份請求紀錄，沒有改 src/、沒有改 Ghidra，沒有遊戲函式改名（`rename.py` 沒有執行）。

由單位 fd2_player_inline_action_menu_dispatch 的改寫者在 worktree 放進同一個改寫 commit 的：

1. `src/ui_menu/menu.c`：帶初值的區域陣列 `int32 sprite_groups[MENU_SLOT_COUNT] = { 0, 1, 2, 3 };`，刪掉四個逐項指定；參數 `pSlot_disable_arr` 改名 `slot_disabled`；函式標頭說明初值在 0x51ED5、是四個角落的精靈組編號，並改掉「the four slot ids」的說法。
2. `src/include/ui_menu.h`：刪除第 334 行的 extern；第 405～406 行原型的參數改名 `slot_disabled`。
3. `src/table/uitab.c`：刪除第 27～38 行的定義與區塊註解，原位置留一段簡短註解（寫法同 0x51EAF 那一段）。`data_fd2_ui_player_action_menu_state_template`（0x53F12）的區塊註解中，第 214 行的「paired with data_fd2_ui_inline_action_menu_template @ 0x51ED5」改成與 `fd2_player_inline_action_menu_dispatch` 的區域陣列初值（0x51ED5）配對，第 223 行的 `pSlot_disable_arr[0..3]` 改成 `slot_disabled[0..3]`。
4. `rebuild_info/records/classify/fd2_player_inline_action_menu_dispatch.tsv`：
   - I:00018da7:1 的 `target` 改成 `` `MENU_SLOT_COUNT` ``；note 的中性寫法把全域名改成「0x51ED5 的 16 byte 範本（區域陣列的初值）」，「src/ 寫成四個逐項指定」改成區域陣列初值。
   - M:00018db5:R 的 `target` 改成「資料區 0x51ED5 起整段 16 byte 範本：4 個 int32 選項精靈組編號（值 0、1、2、3），是區域陣列 sprite_groups 的初值」，區域陣列名不放進反引號；`range` 照舊。
   - M:00018db5:W 的 `target` 可補上「區域陣列 sprite_groups」（不放進反引號），`range` 照舊。
5. `rebuild_info/records/data/object2_000514ca.md`：
   - 第 88 行設計說明：0x51ED5 與 0x51EAF 一樣，在 src/ 不是全域而是 `fd2_player_inline_action_menu_dispatch` 的區域陣列初值（請求第 39 則），4 寫成 `MENU_SLOT_COUNT`；只剩 0x51E9F 是全域、寫成 `sizeof(範本) / sizeof(int32)`。
   - 第 167 行：從全域型別表移除。
   - 第 368 行：處置改「對應」，src/ 寫法欄寫「`fd2_player_inline_action_menu_dispatch` 的區域陣列 `sprite_groups` 的初值」（與第 366 行同一種寫法）；第 378、379 行 `ref:` 列不動。
   - 第 446 行與第 548 行（紀錄對應的 I:00018da7:1）：寫法改成 `MENU_SLOT_COUNT`，與 classify 的轉錄一致。
6. `program_info/spell.md` 第 212 行：`pSlot_disable_arr[1]` 改成 `slot_disabled[1]`（說的正是本函式的參數，意義不變）。
7. 改完後跑資料物件與靜態 review 的點名，再走完整路徑的關卡。若點名有檢查因「Ghidra 標籤保留、src/ 刪除全域」而失敗，回報給問題帳本，不要以刪掉紀錄繞過。

不改的：`rebuild_info/records/data/rest_ui_menu_menucfg.md` 第 143 行與請求第 7 則提到 `pSlot_disable_arr` 的句子，是當時已執行的套用指示與審核紀錄；`tools/data_emit/data/data_routing.json`、`tools/src_refine/data/` 下的 json、`.scratch/src-ghidra-refine-run/` 下的清單與議題是先前階段的產出紀錄，與第 11、12、22 則相同不改。

## 意義被推翻而受影響的函式

無。範本的內容、長度與意義都沒有變，只是宣告的位置由全域改成區域陣列；參數只改名，意義沒有變。`fd2_player_inline_action_menu_dispatch` 是範本唯一的使用者，就是提出者的單位。
