# 8：fd2_count_usable_inventory_slots 改名 fd2_count_occupied_inventory_slots

## 提議寫法

- 函式 `fd2_count_usable_inventory_slots`（0x1B8A6）改成 `fd2_count_occupied_inventory_slots`，原型的型別不變：`int fd2_count_occupied_inventory_slots(uint32 char_idx);`（宣告在 src/include/ui_menu.h，定義在 src/ui_menu/status.c）。新名在 src/、tests/、rebuild_info/、ghidra_snapshot/ 都還沒有出現過；「occupied」是 header 已有的說法（src/include/ui_menu.h「no occupied slot holds it」）。
- 備案：審核者認為不必改名時維持原名，改寫者只改標頭註解（把「active」改寫成「不帶 SLOT_EMPTY 的格，也就是有道具的格」）。

## 理由與 asm 位址（提出者）

- 函式本體 0x1B8A6-0x1B8E6：0x1B8A6 `PUSH 0x8`、0x1B8AB `CALL __CHK`；0x1B8B1 `XOR EBX,EBX`（計數歸零）；0x1B8B3 `MOV EDX,[ESP+8]` 取唯一的堆疊參數（角色索引），0x1B8B7-0x1B8BE 乘 0x50，0x1B8C1 `MOV ECX,[0x53A45]`（`data_fd2_battle_runtime_char_array_ptr`）、0x1B8C7 `ADD ECX,EAX` 得該角色的 `runtime_char`；0x1B8C9 `XOR EAX,EAX`、0x1B8CE `CMP EAX,8`／0x1B8D1 `JGE 0x1B8E3`（8 格，有號比較）；0x1B8D3 `LEA EDX,[EAX+EAX]`、0x1B8D6 `ADD EDX,ECX`、0x1B8D8 `ADD EDX,0xA`（`inventory[格].flags`）；0x1B8DB `TEST byte ptr [EDX],0x80`／0x1B8DE `JNZ 0x1B8CD`：帶 `SLOT_EMPTY`（0x80）的格直接換下一格，不帶的格才到 0x1B8E0 `INC EBX`；0x1B8E3 `MOV EAX,EBX` 回傳。所以回傳值是「不帶 SLOT_EMPTY 的格數」，也就是有道具（被占用）的格數，0～8。
- 10 個呼叫點對回傳值的用法都是「有幾件道具」：0x18E70（fd2_player_inline_action_menu_dispatch）`TEST EAX,EAX`／`JNZ`，等於 0 時於 0x18E83 把選項停用旗標陣列第 2 項寫成 1（沒有道具就停用道具選項）；0x1BC12（fd2_item_command_menu_dispatch）等於 0 時 0x1BC1E 回傳 −1；0x1C04E（fd2_equip_unequip_inventory_menu）`TEST EAX,EAX`／`JZ 0x1C0D9`；0x156E4（fd2_ai_score_item_use）存進 [ESP+0x20] 當道具走訪的上限，等於 0 就跳到 0x15878；0x31877（fd2_find_inventory_slot_with_item）存進 ESI 當走訪上限，等於 0 就離開；0x2F360、0x2FAEF（買、給道具）`CMP EAX,8`／`JNZ`，等於 8 才進入「背包已滿」的分支；0x2F484（fd2_run_buy_item_menu）`SUB EAX,ESI` 後當引數推給 0x1C142；0x34DE2、0x35543（第 13、26 章的拾取事件）`CMP EAX,8`，等於 8 時不能拾取。
- 現名的「usable」最自然的讀法是「還能用的格」，也就是空格，與 asm 相反（空格正是被跳過不計的那種）；src/ui_menu/status.c 標頭註解的「active」同樣沒有說出「有道具」。第 1 階段後續事項第 83 則（回報單位就是這個函式）已指出這一點並建議 occupied。SLOT_EMPTY 在 src/include/common.h 的註解是「the slot holds no item」，與 occupied 正好相對。
- 原型不必改：一個堆疊參數、0x1B8E6 是不帶運算元的 `RET`、回傳值在 EAX，呼叫點之後都是 `ADD ESP,4`。

## 相關的 key

- 函式 fd2_count_usable_inventory_slots @ 0x1B8A6。
- S:0001b8b3:R、I:0001b8b9:1、I:0001b8be:1、I:0001b8ce:1（`INVENTORY_SLOT_COUNT`）、D:0001b8d3:1、I:0001b8d8:1、M:0001b8db:R（`inventory_slot.flags`）、I:0001b8db:1（`SLOT_EMPTY`）（rebuild_info/records/classify/ 中這個函式的逐筆歸類，檔名跟著改）。這些 key 的歸類都不變，這次只改函式名。
- 提到這個函式名的地方：src/battle/btl_aisc.c、src/field/chevt1.c、src/field/chevt2.c、src/include/ui_menu.h、src/ui_menu/menu.c、src/ui_menu/shop.c、src/ui_menu/status.c、tests/testglob.c、tests/timing/status_screens.md、tests/play/functions/ 與 tests/wgd/blocks/ 兩份名單、rebuild_info/records/data/inventory_slot.md 與 rest_ui_menu_status.md。

## 提出者

單位 fd2_count_usable_inventory_slots 的改寫者（第 36 張）。

## 狀態

通過。審核者：詞彙補充請求審核 agent（Ghidra 對齊佇列）。

## 審核結果

審核者獨立讀了 0x1B8A6-0x1B8E6 的全部指令，以及 Ghidra 列出的 9 個呼叫函式中 10 個呼叫點（0x156E4、0x18E70、0x1BC12、0x1C04E、0x2F360、0x2F484、0x2FAEF、0x31877、0x34DE2、0x35543）各自從 `CALL` 到回傳值被使用為止的指令。

函式本體：

- `__CHK(8)` 序言與 0x1B8B0 `PUSH EBX` 之後，EBX 歸零（0x1B8B1）；EDX = [ESP+8]（保存 EBX 之後的唯一參數），0x1B8B7-0x1B8BE 算出參數 × 0x50，加上 [0x53A45] 的指標放在 ECX（0x1B8C1-0x1B8C7）。迴圈變數 EAX 從 0 開始（0x1B8C9），0x1B8CE `CMP EAX,8`／0x1B8D1 `JGE` 離開；每一格的位址是 ECX + EAX×2 + 0xA（0x1B8D3-0x1B8D8），0x1B8DB `TEST byte ptr [EDX],0x80`：位元 0x80 為 1 時 0x1B8DE `JNZ` 直接回到 0x1B8CD `INC EAX`，為 0 時才經 0x1B8E0 `INC EBX` 再回去。0x1B8E3 把 EBX 放進 EAX，0x1B8E5 `POP EBX`，0x1B8E6 不帶運算元的 `RET`。回傳值是 8 格中位元 0x80（`SLOT_EMPTY`）為 0 的格數，範圍 0～8；函式不寫入任何記憶體。提出者的敘述正確。

呼叫點：

- 回傳值等於 0 當成「沒有道具」：0x18E78 `TEST EAX,EAX`／0x18E7A `JNZ 0x18E8A`，等於 0 時 0x18E7C-0x18E83 把 [ESP+0x9C] 所指陣列的 +8 寫成 1；0x1BC1A `TEST`／0x1BC1C `JNZ`，等於 0 時 0x1BC1E `MOV EAX,0xFFFFFFFF` 後跳到 0x1BFF6；0x1C056 `TEST`／0x1C058 `JZ 0x1C0D9`。
- 回傳值當成走訪的格數上限：0x156EC 存進 [ESP+0x20]，0x156F0 `TEST`／0x156F2 `JZ 0x15878`；0x3187F `MOV ESI,EAX`，等於 0 時 0x31883 `JZ 0x318A3`，之後 0x3188A `CMP EBX,ESI`／0x3188C `JGE` 以它為有號上限，逐格呼叫 0x1B722。
- 回傳值等於 8 當成「背包已滿」：0x2F368、0x2FAF7、0x3554B `CMP EAX,8`／`JNZ` 跳過已滿的分支，0x34DEA `CMP EAX,8`／0x34DED `JZ 0x34E3A` 跳過拾取。
- 0x2F48C `SUB EAX,ESI` 後與 EDI 一起推給 0x1C142（格索引 = 格數減去 ESI）。
- 10 個呼叫點之後都是 `ADD ESP,4`。

結論：

- 回傳值數的是有道具的格，空格（帶 `SLOT_EMPTY`）正是被跳過的那一種；10 個呼叫點也都把它當成「持有的道具數」（0 是沒有、8 是已滿、其餘當成走訪上限或最後一格的位置）。「usable」讀起來像「還能放東西的格」或「能使用的道具」，兩種讀法都與 asm 不符（asm 不檢查道具能不能使用）。採用 `fd2_count_occupied_inventory_slots`：「occupied」與 `SLOT_EMPTY` 的註解「the slot holds no item」相對，也是 src/include/ui_menu.h 已有的說法。
- 原型的型別不變（一個堆疊參數、回傳 `int`、`__cdecl`）。

套用：

- 名稱以 `tools/rewrite_run/rename.py` 轉錄到 src/（ui_menu.h、status.c、menu.c、shop.c、btl_aisc.c、chevt1.c、chevt2.c）、tests/（testglob.c 的註解、timing/status_screens.md）、紀錄（這個函式的 classify/ 與 functions/ 檔名一併改；呼叫者的 classify/、functions/、review/、emulation/ 與 data/ 的說明文字）、區塊涵蓋名單與 golden 函式名單、改名紀錄，以及 Ghidra 的函式名（0x1B8A6）。program_info/battle.md 與 program_info/town_menu.md 中的函式名由審核者一併換掉。
- 函式自己的標頭註解（「active」的說法、「(9 callers)」是 9 個呼叫函式 10 個呼叫點、「Used by」一段）、本體的區域變數名與 Ghidra plate，由單位 fd2_count_usable_inventory_slots（單位名稱不跟著改）在改寫與 Ghidra 對齊時處理；呼叫者中以「usable」命名的區域變數（例如 src/field/chevt2.c 的 `usable_slots`）與 plate 中的舊名由各自的單位處理。第 1 階段後續事項第 83 則的函式名部分隨這次改名完成。
- 關卡：建置零警告（含組語逐條比對）；`hash_check.py` 與 `eqcheck.py`（PASS[STRICT]）顯示 FD2.EXE 與 baseline 逐 byte 相同，baseline 不必更新；`rollcall.py --overlap --transcribed`、`data_rollcall.py --complete`、`transcribe.py --complete` 都是 failures 0，`renames.py` exit 0；Ghidra 沒有 error bookmark，快照只有 functions.txt 一列的函式名不同。

## 意義被推翻而受影響的函式

無。回傳值是「非空格數」在呼叫者的紀錄與 src/ 註解中早已如此記載（fd2_ai_score_item_use 的「the number of non-empty slots」、第 13 章事件的「the count of the lord's used slots — 8 means full」），這次只是讓函式名跟上；已改寫的呼叫者（fd2_ai_score_item_use、fd2_equip_unequip_inventory_menu）不必重看。
