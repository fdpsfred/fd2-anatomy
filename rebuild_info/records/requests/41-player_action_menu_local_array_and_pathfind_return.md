# 41：0x53F12 改成 fd2_player_action_menu_loop 的區域陣列初值；fd2_pathfind_to_destination 回傳 uint32

## 提議寫法

### A：0x53F12 的範本改成區域陣列初值

刪除全域 `data_fd2_ui_player_action_menu_state_template`（0x53F12，`const int32[MENU_SLOT_COUNT]`，全為 0），在 `fd2_player_action_menu_loop`（`src/ui_menu/menu.c`）寫成帶初值的區域陣列，取代現在的四個逐項指定：

```c
int32 slot_disabled[MENU_SLOT_COUNT] = { 0, 0, 0, 0 };
```

1. `src/include/ui_menu.h` 第 333 行：刪除 extern。
2. `src/table/uitab.c` 第 209～229 行：刪除定義與它前面的區塊註解，原位置留一段簡短註解（寫法比照 0x53F02 那一段），說明這 16 byte 是 `fd2_player_action_menu_loop` 的區域陣列 slot_disabled 的初值。
3. `rebuild_info/records/classify/fd2_player_action_menu_loop.tsv`：I:000188a5:1 的 target 維持 `MENU_SLOT_COUNT`，note 中「src/ 寫成四個逐項指定」改成區域陣列的初值；M:000188b1:R 的 target 改成「資料區 0x53F12 的 16 byte 範本（區域陣列 slot_disabled 的初值）」。
4. `rebuild_info/records/data/object2_00053a81.md`：第 183 行從全域型別表移除；第 383 行處置改「對應」，src/ 寫法填 `fd2_player_action_menu_loop` 的區域陣列 slot_disabled 的初值；第 392 行（ref）不動。
5. Ghidra 的標籤與型別照舊（比照第 22、40 則）。

### B：fd2_pathfind_to_destination 回傳 uint32

`src/include/util.h` 第 131 行的原型與 `src/util/pathfnd.c` 第 1114 行的定義，回傳型別從 `uint8` 改成 `uint32`，其他不變。

## 理由與 asm 位址（提出者）

- A：0x188A5-0x188B1 `MOV ECX,4`、`MOV EDI,ESP`、`MOV ESI,0x53F12`、`REP MOVSD`，在第一個呼叫之前把範本整段複製到框架 −0x3C；之後只在 0x18A72 寫副本的第 1 項，並在 0x18A7C、0x18B2D 以 `LEA EAX,[ESP+4]` 把副本位址傳給 0x18D8C。get_xrefs_to 0x53F12 只有 0x188AC（DATA）。0x53F02 起 48 byte 全 0，0x53F12 夾在 0x53F02（第 22 則已改成區域陣列初值）與 0x53F22 之間。worktree 實測：改成區域陣列後這段與原版逐條相同。
- B：callee 在 0x4E273-0x4E275 以 `XOR EAX,EAX`、`MOV AL,[0x60078]` 回傳，整個 EAX 有定義；四個呼叫者直接用整個 EAX（0x189FD、0x18A02、0x14C42、0x14C85／0x14C89、0x14EA4、0x141B8），沒有零擴展。重建版回傳 `uint8`，每個呼叫者多一條 `MOVZX EAX,AL`。worktree 實測：改成 `uint32` 後三個呼叫者的 `MOVZX EAX,AL` 都消失，callee 結尾變成 `MOVZX EAX,byte [0x60078]`，值與原版相同；A、B 與本單位的改寫一起套用後，fd2_player_action_menu_loop 原版 217 條、重建版 217 條、差異 0。

## 相關的 key

- fd2_player_action_menu_loop 的 I:000188a5:1、M:000188b1:R、M:000188b1:W、S:00018a02:W。
- rest_battle_btl_aitg 的 ret:fd2_pathfind_to_destination 列（000141b8、00014c42、00014c89）。
- `rebuild_info/records/data/object2_00053a81.md` 第 183、383、392 行。

## 提出者

單位 fd2_player_action_menu_loop 的改寫者（第 36 張，順序 489/496），worktree 分支 rewrite/fd2_player_action_menu_loop，接在主線 eb0f0bdf 上。

## 狀態

通過（A、B 兩項）。審核者：詞彙補充請求審核 agent（Ghidra 對齊佇列）。header 與 src/ 的改動都由單位 fd2_player_action_menu_loop 在它的 worktree 中做，不在主線先改（理由見「套用的分工」）。

## 審核結果

審核者獨立讀了 `fd2_player_action_menu_loop`（0x18890-0x18B83）的全部指令、`fd2_pathfind_to_destination`（0x4E1A6-0x4E27B）的全部指令，以及 0x4E1A6 的四個其他呼叫點前後的指令。

### A

- get_xrefs_to 0x53F12：只有 0x188AC（DATA），全程式沒有別的引用。read_memory 0x53F02 起 48 byte 全為 0。

| 位址 | 內容 |
| --- | --- |
| 0x18890-0x1889E | 堆疊探測 `PUSH 0x68`／`CALL 0x36CD7`，保存 EBX、ESI、EDI、EBP，`SUB ESP,0x2C`：入口後堆疊深 0x3C |
| 0x188A5-0x188B1 | `MOV ECX,4`、`MOV EDI,ESP`、`MOV ESI,0x53F12`、`REP MOVSD`：範本複製到 [ESP+0x0]～[ESP+0xF]（框架 −0x3C），在第一個呼叫（0x188E6）之前 |
| 0x18A5F-0x18A72 | 角色 +7 不是 0x12、0x13、0x22 時 `MOV [ESP+4],1`：只寫副本的第 1 項 |
| 0x18A7A-0x18A82 | `PUSH 1` 後 `LEA EAX,[ESP+4]`（推了 4 byte，即副本起點）當第 2 個參數傳給 0x18D8C |
| 0x18B2B-0x18B33 | `PUSH 0` 後同樣以 `LEA EAX,[ESP+4]` 傳副本起點給 0x18D8C |

其餘框架存取（未推參數時的 [ESP+0x10]～[ESP+0x28]，以及推了參數之後 0x1893C、0x189E7～0x189F3、0x18A1E、0x18A95 等處，換算後都落在框架 −0x2C 以上）都不落在 [ESP+0x0]～[ESP+0xF]；本函式沒有再讀副本內容，也沒有再讀資料區。

判斷：範本只有開頭這一次整段複製，排在第一個呼叫之前；之後只寫副本一項、把副本位址交給 callee。這是 `src_conventions.md`「唯讀資料的 const 與擺放」所列「函式開頭整段複製到框架，之後只讀副本」中「更長的是 `REP MOVSD`」的情形，規定寫成帶初值的區域陣列；與第 10、12、22、40 則同一種做法。0x53F12 接在 0x53F02（第 22 則）之後、0x53F22 之前，符合編譯器依函式順序放區域陣列初值的排列。陣列長度用 `MENU_SLOT_COUNT`（`ui_menu.h`，值 4），I:000188a5:1 原本就以它認領，不變。區域陣列名稱 slot_disabled 與第 22、39、40 則同一用途同名，名稱本身由單位的靜態 review 把關。Ghidra 標籤與型別照舊，資料物件紀錄處置寫「對應」。

### B

| 位址 | 內容 |
| --- | --- |
| 0x4E261 | `MOV byte [0x60078],0xFF`：最佳長度設成哨兵 |
| 0x4E272-0x4E27B | `POPAD`、`XOR EAX,EAX`、`MOV AL,[0x60078]`、`POP EBP`、`RET`：回傳值是 0x60078 零擴展成 32 位元，整個 EAX 有定義（0～0xFF） |
| 0x189F8-0x18A02 | `CALL 0x4E1A6`、`MOV EDI,EAX`、`ADD ESP,0x28`、`MOV [ESP+0x14],EAX`：整個 EAX 存進 EDI 與框架；0x18A38 `TEST EDI,EDI`、0x18A40 `CMP EDI,0xFF`，0x18A4C 把 EDI 當步數推給 0x13488，0x18B24 `CMP dword [ESP+0x14],0` |
| 0x141B0-0x141B8 | `CALL`、`ADD ESP,0x28`、`CMP EAX,0xFF` |
| 0x14C3A-0x14C42 | `CALL`、`ADD ESP,0x28`、`CMP EAX,0xFF` |
| 0x14C7D-0x14C89 | `CALL`、`ADD ESP,0x28`、`MOV [ESP+0x24],EAX`、`CMP EAX,0xFF` |
| 0x14E9F-0x14EA4 | `CALL`、`MOV EBP,EAX` |

get_xrefs_to 0x4E1A6 只有上列五個呼叫點（fd2_ai_seek_optimal_position 一處、fd2_ai_walk_to_target_tile 三處、fd2_player_action_menu_loop 一處）。

判斷：五個呼叫點都把整個 EAX 當值用，沒有一處零擴展 AL，表示原版呼叫者看到的原型回傳 32 位元值；callee 的 `XOR EAX,EAX`／`MOV AL` 正是產生零擴展的 32 位元回傳值。依 `original_compiler.md`，行為相同的寫法照原版 asm 選，回傳型別改成 32 位元。所有用途只有與 0、0xFF 的相等比較與當步數傳出，看不出號性；值由零擴展產生，取 `uint32`。值域、意義（最佳路徑步數，`PATHFIND_UNREACHABLE` 表示找不到）都不變，`util.h` 中 `enum pathfind_result` 的說明與 `object3_00060000.md` 第 27、272 行、`rest_battle_btl_aitg.md` 第 15、155 行不受影響。這不是推翻先前的說法：`rebuild_info/records/` 中沒有任何紀錄陳述回傳型別是 uint8；兩份靜態 review 對照紀錄只把「重建版多一條 `MOVZX`」記為行為相同的差異，改了之後這個差異消失。

fd2_pathfind_to_destination 是手寫組語群組 pathfind 的成員（`register_state/functions.tsv` 第 32 行；`functions/fd2_pathfind_to_destination.md`「手寫組語函式：是」、「時序敏感：否」），它的單位還沒改寫。改原型只改 C 寫法的回傳寬度，不影響日後整組改成組語：組語版的回傳本來就是整個 EAX。

**A、B 都通過。**

## 套用的分工

A 會改到 data 與本函式的機器碼；B 改 util.h 而不改 pathfnd.c 的定義會與原型衝突、建置失敗，兩行一起改則改到 fd2_pathfind_to_destination、fd2_ai_walk_to_target_tile、fd2_ai_seek_optimal_position 的機器碼，都要走完整路徑的關卡，只能經 worktree 與合併佇列。主線的 `menu.c` 也還讀 0x53F12 的全域。所以審核者在主線只寫這份請求紀錄，沒有改 src/、header、資料物件紀錄或 Ghidra，沒有遊戲函式改名（`rename.py` 沒有執行）。

授權單位 fd2_player_action_menu_loop 的改寫者在 worktree 放進同一次送件的：

1. `src/ui_menu/menu.c`：帶初值的區域陣列 `int32 slot_disabled[MENU_SLOT_COUNT] = { 0, 0, 0, 0 };`，刪掉四個逐項指定；函式標頭說明初值在 0x53F12。
2. `src/include/ui_menu.h`：刪除第 333 行的 extern。
3. `src/table/uitab.c`：刪除第 209～229 行的定義與區塊註解，原位置留一段簡短註解（寫法同 0x53F02 那一段），說明這 16 byte 是 `fd2_player_action_menu_loop` 的區域陣列 slot_disabled 的初值。
4. `rebuild_info/records/classify/fd2_player_action_menu_loop.tsv`：I:000188a5:1 的 target 維持 `` `MENU_SLOT_COUNT` ``，note 的中性寫法把全域名改成「0x53F12 的 16 byte 範本（區域陣列的初值）」，「src/ 寫成四個逐項指定，沒有具名常數」改成區域陣列的初值、長度寫成 `MENU_SLOT_COUNT`；M:000188b1:R 的 target 改成「資料區 0x53F12 起整段 16 byte 範本：4 個 int32 選項停用旗標（全為 0），是區域陣列 slot_disabled 的初值」（區域陣列名不放進反引號），`range` 照舊；M:000188b1:W 的 target 可補上區域陣列名（不放進反引號）。
5. `rebuild_info/records/data/object2_00053a81.md`：第 183 行從全域型別表移除；第 383 行處置改「對應」，src/ 寫法欄寫「`fd2_player_action_menu_loop` 的區域陣列 slot_disabled 的初值」（區域陣列名不放進反引號）；第 392、393 行 `ref:` 列不動。
6. `rebuild_info/records/functions/fd2_player_action_menu_loop.md` 第 25 行：把「從 `data_fd2_ui_player_action_menu_state_template` 複製」的說法改成 0x53F12 的初值（區域陣列）。
7. `src/include/util.h` 第 131 行與 `src/util/pathfnd.c` 第 1114 行：回傳型別 `uint8` 改成 `uint32`，其他不變；pathfnd.c 中這個函式的標頭若提到回傳寬度，依新寫法核對。
8. 連帶受影響的函式（fd2_pathfind_to_destination、fd2_ai_walk_to_target_tile、fd2_ai_seek_optimal_position）依 `rebuild_info/verification.md` 一起走完整路徑的關卡（計算類的第 2 層規格與「待補第 2 層」依該文件的規則處理）。已有靜態 review 對照紀錄的兩個要更新：`review/fd2_ai_seek_optimal_position.md` 第 12 行、`review/fd2_ai_walk_to_target_tile.md` 第 16、18、38 行等提到「重建版多一條 `MOVZX EAX,AL`／`MOVZX EBP,AL`、util.h 宣告成回傳 uint8」的列，依改後的機器碼重寫。fd2_pathfind_to_destination 還沒有靜態 review 對照紀錄，由它自己的單位改寫時寫出；本單位只確認它的機器碼除了結尾的回傳以外不變。
9. Ghidra：合併後本單位在對齊佇列執行 `ghidra_sync.py apply` 時，把 fd2_pathfind_to_destination 一起放進 `--members`，讓它的回傳型別依 src/ 寫成 `uint32`；`finish` 會再比對改動前沒有差異的呼叫者（fd2_ai_walk_to_target_tile、fd2_ai_seek_optimal_position），反編譯結果因此改變而出現的差異由對齊的改寫者一併處理（問題帳本第 18 則所述的機制）。0x53F12 的 Ghidra 標籤與型別照舊。

不改的：`tools/data_emit/data/data_routing.json`、`tools/src_refine/data/` 下的 json、`.scratch/src-ghidra-refine-run/` 下的清單是先前階段的產出紀錄，與第 11、12、22、39、40 則相同不改。

## 意義被推翻而受影響的函式

無。A 只是宣告位置由全域改成區域陣列，內容、長度、意義不變，唯一使用者就是提出者的單位。B 只改回傳寬度，值與意義不變，沒有任何紀錄或標頭陳述過它回傳 uint8 這件事有別的意義。
