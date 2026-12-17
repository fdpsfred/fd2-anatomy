# 40：0x51F05、0x53F32 兩張道具指令選單範本改成 fd2_item_command_menu_dispatch 的區域陣列初值

## 提議寫法

刪除兩個全域：`data_fd2_ui_item_command_menu_template`（0x51F05，`const int32[4]` {8,9,10,11}）與 `data_fd2_ui_item_command_menu_state_template`（0x53F32，`const int32[MENU_SLOT_COUNT]` 全 0），改成 `fd2_item_command_menu_dispatch`（`src/ui_menu/status.c`）中兩個帶初值的區域陣列：

```c
int32 sprite_groups[MENU_SLOT_COUNT] = { 8, 9, 10, 11 };
int32 slot_disabled[MENU_SLOT_COUNT] = { 0, 0, 0, 0 };
```

1. 刪除 `src/include/ui_menu.h` 第 338、339 行的兩個 extern 宣告。
2. 刪除 `src/table/uitab.c` 中兩個定義（第 69、271 行）與它們前面的區塊註解，原位置各留一段簡短註解，說明這 16 byte 是 `fd2_item_command_menu_dispatch` 區域陣列的初值（比照第 22 則）。
3. `rebuild_info/records/classify/fd2_item_command_menu_dispatch.tsv`：I:0001bbf1:1 的 target 改成 `MENU_SLOT_COUNT`（與 I:0001bc01:1 相同），note 的中性寫法改成「0x51F05 的 16 byte 範本（區域陣列的初值）」；I:0001bc01:1 的 note 同樣改寫 0x53F32 的說法，「src/ 寫成四個逐項指定」改成區域陣列初值；M:0001bbff:R、M:0001bc0f:R 的 target 改成資料區 0x51F05／0x53F32 的 16 byte 範本（區域陣列 sprite_groups／slot_disabled 的初值）。
4. `rebuild_info/records/data/object2_00051ee5.md`：第 15、58 行從全域表移除或改成區域陣列初值的說法，第 43 行的說明改成初值；第 220 行處置改「對應」、src/ 寫法填區域陣列 sprite_groups 的初值；第 267、285 行（I:0001bbf1:1）寫法改成 `MENU_SLOT_COUNT`；第 181、201 行是當時的套用指示不改；第 235、236 行 ref 列不動。
5. `rebuild_info/records/data/object2_00053a81.md`：第 185 行從全域型別表移除；第 385 行處置改「對應」、src/ 寫法填區域陣列 slot_disabled 的初值；第 452、762 行已是 `MENU_SLOT_COUNT` 不動。
6. Ghidra 兩個標籤與型別照舊（比照第 12、22 則）。

區域陣列名稱由單位的靜態 review 把關。精靈組編號 8～11 維持字面值，同族的 0x51EF5（12～15）也沒有具名。

## 理由與 asm 位址（提出者）

- 0x1BBF1-0x1BBFF `MOV ECX,4`／`LEA EDI,[ESP+0x34]`／`MOV ESI,0x51F05`／`REP MOVSD`，0x1BC01-0x1BC0F `MOV ECX,4`／`LEA EDI,[ESP+0x44]`／`MOV ESI,0x53F32`／`REP MOVSD`，都在第一個呼叫（0x1BC12）之前；之後只用框架上的副本：0x1BC58 寫 [ESP+0x48]（停用「給予」），其餘只以位址傳給 0x173E7、0x1741C、0x177FC、0x176B4。
- get_xrefs_to 0x51F05 只有 0x1BBFA（DATA）、0x1BBFF（READ）；0x53F32 只有 0x1BC0A（DATA），都在本函式。read_memory 0x51F05 = `08 00 00 00 09 00 00 00 0a 00 00 00 0b 00 00 00`；0x53F2A 起 32 byte 全 0。
- 0x51F05 夾在 0x51EF5（0x19E07 的範本）與 0x51F15（`fd2_animate_status_effect_overlay_flicker` 的區域陣列初值）之間，0x53F32 與 0x53EF2～0x53F22 的全 0 範本相鄰，符合編譯器依函式順序放區域陣列初值的排列（第 22 則同一論證）。
- 這是 `src_conventions.md`「唯讀資料的 const 與擺放」所列「函式開頭整段複製到框架，之後只讀副本，更長的是 REP MOVSD」的情形，規定寫成帶初值的區域陣列；與第 10、12、22 則是同一種做法。
- worktree 實測：主線的逐項指定編成 8 組 `MOV EAX,[全域]`／`MOV [EBP-n],EAX`；改成區域陣列後，兩段 REP MOVSD 與原版逐條相同，整個函式 309 對 309 條，只差 7 條（暫存器與堆疊位置）。

## 相關的 key

fd2_item_command_menu_dispatch 的 I:0001bbf1:1、I:0001bc01:1、M:0001bbff:R、M:0001bc0f:R；`rebuild_info/records/data/object2_00051ee5.md`、`object2_00053a81.md` 上列各行。

## 提出者

單位 fd2_item_command_menu_dispatch 的改寫者（第 36 張，順序 482/496），worktree 分支 rewrite/fd2_item_command_menu_dispatch，HEAD e5d02113。

## 狀態

通過。審核者：詞彙補充請求審核 agent（Ghidra 對齊佇列）。

## 審核結果

審核者獨立讀了 `fd2_item_command_menu_dispatch`（0x1BBDC-0x1BFFD）的全部指令，以及 0x51F05、0x53F32 的引用與內容。

- get_xrefs_to 0x51F05：0x1BBFF（READ）、0x1BBFA（DATA）；0x53F32：0x1BC0A（DATA）。全程式沒有別的引用。
- read_memory 0x51EF5 起 48 byte：0x51EF5 是 12～15，0x51F05 是 `08 00 00 00 09 00 00 00 0a 00 00 00 0b 00 00 00`，0x51F15 起是 0xC0。0x53F22 起 48 byte 全 0。

| 位址 | 內容 |
| --- | --- |
| 0x1BBDC-0x1BBEA | 堆疊探測 `PUSH 0x94`／`CALL 0x36CD7`，保存 EBX、ESI、EDI、EBP，`SUB ESP,0x68`：入口 ESP 是 ESP+0x78 |
| 0x1BBF1-0x1BBFF | `MOV ECX,4`、`LEA EDI,[ESP+0x34]`、`MOV ESI,0x51F05`、`REP MOVSD`：範本複製到 [ESP+0x34]～[ESP+0x43]（框架 −0x44） |
| 0x1BC01-0x1BC0F | `MOV ECX,4`、`LEA EDI,[ESP+0x44]`、`MOV ESI,0x53F32`、`REP MOVSD`：範本複製到 [ESP+0x44]～[ESP+0x53]（框架 −0x34） |
| 0x1BC12 | 第一個呼叫（0x1B8A6），在兩段複製之後 |
| 0x1BC58 | `MOV [ESP+0x48],1`：只寫停用旗標副本的第 1 項 |
| 0x1BC60-0x1BC65 | 停用旗標副本的位址當唯一參數傳給 0x173E7 |
| 0x1BC6D-0x1BC77、0x1BC7F-0x1BC89、0x1BC97-0x1BCA1 | `PUSH`（停用旗標副本 [ESP+0x44]）後 `LEA EAX,[ESP+0x38]`（多推了 4 byte，仍是精靈組副本 [ESP+0x34]）當第 1 個參數，呼叫 0x1741C、0x177FC、0x176B4 |

其餘對框架的存取（[ESP+0x54]～[ESP+0x64]，以及推了參數之後的 [ESP+0x4]、[ESP+0xC]、[ESP+0x60]、[ESP+0x68]）都落在 [ESP+0x34]～[ESP+0x53] 之外，本函式沒有再讀兩段副本的內容，也沒有再讀資料區。

判斷：

- 兩個範本都只有開頭這一次整段複製，排在第一個呼叫之前；之後只把框架副本的位址交給 callee，停用旗標副本另有 0x1BC58 一次寫入。這是 `src_conventions.md`「唯讀資料的 const 與擺放」所列「函式開頭把它整段複製到框架，之後只讀副本」中「更長的是 `REP MOVSD`」的情形，規定寫成帶初值的區域陣列。與第 10、11、12、22、39 則是同一種做法。全域是重建時為放資料而造的，改寫後沒有引用，不保留。表的內容、長度、元素型別與唯讀的認定都不變。
- 陣列長度用 `MENU_SLOT_COUNT`（`ui_menu.h` 第 49 行，值 4），與同族選單一致；I:0001bbf1:1 原本以 `sizeof(data_fd2_ui_item_command_menu_template) / sizeof(int32)` 認領，全域刪除後改用這個 header 常數，與 I:0001bc01:1 相同。
- 0x51F05 夾在 0x51EF5 與 0x51F15（第 12 則已改成區域陣列初值）之間，0x53F32 接在 0x53EF2～0x53F22 的全 0 範本之後，與編譯器依函式順序放區域陣列初值的排列相符。
- 精靈組編號 8～11 維持字面值，不另訂 enum：同族的 0x51ED5、0x51E9F、0x51EF5 都保留字面值，沒有核對過各組畫什麼就不取名。
- 區域陣列名稱 `sprite_groups`、`slot_disabled` 與用法沒有矛盾（後者與 `fd2_game_options_menu_loop`、第 39 則同一用途同名）；名稱本身由單位的靜態 review 把關。
- 提出者說的 fndiff 結果是單位本身的改寫內容，審核者沒有重做；由單位自己的完整路徑關卡把關。
- Ghidra 兩個標籤與型別照舊：這兩段在原版確實是資料區的獨立項目，比照第 12、22 則保留標籤，資料物件紀錄的處置寫「對應」。審核者沒有改 Ghidra，快照不變。

**通過。**

## 套用的分工

刪除全域會改到 data 與 `fd2_item_command_menu_dispatch` 的機器碼，依 `rebuild_info/verification.md`「改到 code 或 data」必須在單位的 worktree 走關卡、由合併佇列寫 baseline；主線的本函式（`src/ui_menu/status.c` 第 661～669 行）還讀這兩個全域，先在主線刪除會讓主線建置不過。所以審核者在主線只寫這份請求紀錄，沒有改 src/、沒有改 Ghidra，沒有遊戲函式改名（`rename.py` 沒有執行）。

由單位 fd2_item_command_menu_dispatch 的改寫者在 worktree 放進同一個改寫 commit 的：

1. `src/ui_menu/status.c`：上面兩個帶初值的區域陣列（worktree e5d02113 已這樣寫），刪掉逐項指定；函式標頭說明兩份初值分別在 0x51F05、0x53F32。
2. `src/include/ui_menu.h`：刪除第 338、339 行的兩個 extern。
3. `src/table/uitab.c`：刪除第 54～69 行、第 251～271 行的定義與區塊註解，原位置各留一段簡短註解（寫法同 0x51EAF、0x53F02 那幾段），說明這 16 byte 是 `fd2_item_command_menu_dispatch` 區域陣列的初值。
4. `rebuild_info/records/classify/fd2_item_command_menu_dispatch.tsv`：
   - I:0001bbf1:1 的 `target` 改成 `` `MENU_SLOT_COUNT` ``；note 的中性寫法把全域名改成「0x51F05 的 16 byte 範本（區域陣列的初值）」，「src/ 寫成四個逐項指定，沒有具名常數」改成區域陣列初值、長度寫成 `MENU_SLOT_COUNT`。
   - I:0001bc01:1：`target` 不變；note 同樣把全域名改成「0x53F32 的 16 byte 範本（區域陣列的初值）」，並改掉「src/ 寫成四個逐項指定」。
   - M:0001bbff:R 的 `target` 改成「資料區 0x51F05 起整段 16 byte 範本：4 個 int32 選項精靈組編號（值 8、9、10、11），是區域陣列 sprite_groups 的初值」；M:0001bc0f:R 改成「資料區 0x53F32 起整段 16 byte 範本：4 個 int32 選項停用旗標（全為 0），是區域陣列 slot_disabled 的初值」。區域陣列名不放進反引號；`range` 照舊。
   - M:0001bbff:W、M:0001bc0f:W 的 `target` 可補上區域陣列名（不放進反引號），`range` 照舊。
5. `rebuild_info/records/data/object2_00051ee5.md`：
   - 第 15 行：改成「`fd2_item_command_menu_dispatch` 的區域陣列 sprite_groups 的初值」（寫法同第 16 行的 0x51F15）；第 58 行：從全域型別表移除。
   - 第 43 行：說明改成這 16 byte 是區域陣列的初值。
   - 第 220 行：處置改「對應」，src/ 寫法欄寫「`fd2_item_command_menu_dispatch` 的區域陣列 sprite_groups 的初值」（區域陣列名不放進反引號）；第 235、236 行 `ref:` 列不動。
   - 第 267、285 行（I:0001bbf1:1）：寫法改成 `MENU_SLOT_COUNT`，說明中的「src/ 逐項指定、沒有這段複製，src/ 不必改寫」改成區域陣列初值，與 classify 的轉錄一致。
   - 第 181、201 行是當時已執行的套用指示，不改。
6. `rebuild_info/records/data/object2_00053a81.md`：第 185 行從全域型別表移除；第 385 行處置改「對應」，src/ 寫法欄寫「`fd2_item_command_menu_dispatch` 的區域陣列 slot_disabled 的初值」；第 452、762 行已是 `MENU_SLOT_COUNT`，不動。
7. `rebuild_info/records/functions/fd2_item_command_menu_dispatch.md` 第 25、26 行：把「`data_fd2_ui_item_command_menu_template` 的副本」「`data_fd2_ui_item_command_menu_state_template` 的副本」改成 0x51F05／0x53F32 的初值（區域陣列）。
8. 改完後跑資料物件與靜態 review 的點名，再走完整路徑的關卡。若點名有檢查因「Ghidra 標籤保留、src/ 刪除全域」而失敗（例如 M:0001bbff:R、M:0001bc0f:R 被當成要寫出對象的重疊紀錄），回報給問題帳本，不要以刪掉紀錄繞過。

不改的：`tools/data_emit/data/data_routing.json`、`tools/src_refine/data/` 下的 json、`.scratch/src-ghidra-refine-run/` 下的清單是先前階段的產出紀錄，與第 11、12、22、39 則相同不改。

## 意義被推翻而受影響的函式

無。範本的內容、長度與意義都沒有變，只是宣告的位置由全域改成區域陣列。`fd2_item_command_menu_dispatch` 是兩個範本唯一的使用者，就是提出者的單位。
