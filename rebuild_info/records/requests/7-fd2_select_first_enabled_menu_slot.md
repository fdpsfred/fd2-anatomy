# 7：fd2_count_active_menu_items_until_zero 改名 fd2_select_first_enabled_menu_slot

## 提議寫法

- 函式 `fd2_count_active_menu_items_until_zero`（0x173E7）改成 `fd2_select_first_enabled_menu_slot`，原型的型別不變：`void fd2_select_first_enabled_menu_slot(int32 *slot_disabled);`（宣告在 src/include/ui_menu.h，定義在 src/ui_menu/menucfg.c；參數名由改寫者在改寫時處理）。
- 備案：審核者認為不必改名時維持原名，改寫者只改標頭註解與參數名。

## 理由與 asm 位址（提出者）

- 函式本體 0x173E7-0x1741B：0x173E7 `PUSH 0x4`、0x173EC `CALL __CHK`；0x173F1 `MOV EDX,[ESP+4]` 取唯一的堆疊參數；0x173F5 把 `data_fd2_ui_menu_cursor_idx`（[0x53C57]）寫成 0；0x17407 `CMP dword ptr [0x53C57],4`／0x1740E `JGE 0x1741B`；0x17410 `MOV EAX,[0x53C57]`、0x17415 `CMP dword ptr [EDX+EAX*4],0`／0x17419 `JNZ 0x17401`（元素非 0 就 `INC dword ptr [0x53C57]` 再檢查）；0x1741B `RET`。游標停在第一個值為 0 的元素，四個都非 0 時停在 4（`MENU_SLOT_COUNT`）；沒有回傳值，唯一的輸出是游標全域。
- 元素非 0 的意思是「選項停用」，不是「作用中」：呼叫者 fd2_player_inline_action_menu_dispatch 在 0x18DD9 `CMP EAX,-1`（沒有裝備武器）後於 0x18DE5 `MOV dword ptr [EAX],1`，在 0x18E2D `TEST EAX,EAX`（武器範圍內沒有目標）後於 0x18E38 `MOV dword ptr [EAX],1`，都寫進它稍後在 0x18E4C／0x18E53 傳入的同一個陣列；0x18EC8 `MOV dword ptr [EAX+4],1`（0x18EB9 讀 [ESI+0x27] 非 0 時）之後於 0x18ED6 再呼叫一次。fd2_item_command_menu_dispatch 在 0x1BC54 `TEST ESI,ESI` 後於 0x1BC58 `MOV dword ptr [ESP+0x48],1`（區域陣列的第 1 個元素），0x1BC60 `LEA EAX,[ESP+0x44]`／0x1BC65 `CALL 0x173E7`。三個呼叫點（0x18E53、0x18ED6、0x1BC65）之後都只有 `ADD ESP,4`，不讀 EAX。
- 同一個陣列接著交給 fd2_open_settings_dialog_with_slide（0x1741C）與 fd2_settings_menu_input_step（0x177FC）；依 src/ui_menu/menucfg.c 的現有寫法，後者只在元素等於 0 時才讓方向鍵把游標移到該槽（這兩個函式的 asm 提出者沒有讀，只引用 src/）。
- 現名的「count」（結果是游標位置而不是數量）與「active」（走過的元素是停用的選項）都與 asm 不符；src/ 的標頭註解寫成「把游標放在最後一個作用中項目之後的第一個空格」同樣是反的。第 1 階段後續事項第 483 則也要求修正函式名、參數名與註解的語意。新名用 header 已有的詞彙：`enum menu_slot`（`MENU_SLOT_UP/LEFT/RIGHT/DOWN`、`MENU_SLOT_COUNT`）的「slot」，以及呼叫者參數 `pSlot_disable_arr` 的「disabled」。

## 相關的 key

- 函式 fd2_count_active_menu_items_until_zero @ 0x173E7。
- S:000173f1:R（停用旗標陣列指標）、I:000173f5:1、I:00017407:1（`MENU_SLOT_COUNT`，由 rebuild_info/records/data/object2_00053a81.md 認領）、M:00017415:R、I:00017415:1（改名後的 classify/fd2_select_first_enabled_menu_slot.tsv）。

## 提出者

單位 fd2_count_active_menu_items_until_zero 的改寫者（第 36 張）。

## 狀態

通過。審核者：詞彙補充請求審核 agent（Ghidra 對齊佇列）。

## 審核結果

審核者獨立讀了 0x173E7-0x1741B、兩個呼叫者 fd2_player_inline_action_menu_dispatch（0x18D8C-0x190AB）與 fd2_item_command_menu_dispatch（0x1BBDC-0x1BFFD）的全部指令，以及讀取同一個陣列的 fd2_settings_menu_input_step（0x177FC-0x17897）的全部指令。對 0x173E7 的呼叫只有 0x18E53、0x18ED6、0x1BC65 三處，分屬這兩個呼叫者。

函式本體：

- `__CHK(4)` 序言之後，EDX = [ESP+4]（唯一的參數）；0x173F5 把 [0x53C57] 寫成 0，0x173FF 跳到 0x17407；0x17407 `CMP dword ptr [0x53C57],4`／0x1740E `JGE` 離開；0x17410-0x17419 讀 [EDX + 游標×4]，非 0 就回到 0x17401 `INC dword ptr [0x53C57]`，等於 0 就落到 0x1741B `RET`。EAX 沒有被設成結果（離開時是最後讀到的游標值或呼叫前的值），三個呼叫點之後都是 `ADD ESP,4` 接著覆寫 EAX（0x18E5B `PUSH`／0x18E62 `LEA EAX`、0x18EDE／0x18EE5 `LEA EAX`、0x1BC6D `LEA EAX`），沒有讀回傳值。提出者的敘述正確：這個函式不計數，唯一的作用是把游標全域放到第一個值為 0 的槽，四個都非 0 時留在 4。

陣列元素的意義：

- fd2_player_inline_action_menu_dispatch：0x18DB7-0x18DBE 先把第 0 項清成 0；0x18DD1 的 callee 回傳 −1 時（0x18DD9）於 0x18DE5 把第 0 項寫成 1；0x18E25 的 callee 回傳 0 時（0x18E2D）於 0x18E38 同樣把第 0 項寫成 1；第一次呼叫（0x18E53）之後，0x18E70 的 callee 回傳 0 時於 0x18E83 把第 2 項（+8）寫成 1，0x18E8D 的 callee 回傳 0 時於 0x18EA0、角色 +0x27 非 0 時（0x18EB9-0x18EBF）於 0x18EC8 把第 1 項（+4）寫成 1，然後第二次呼叫（0x18ED6）。選定後 0x18F22、0x19005、0x1904C 依游標值 0、1、2 與其他分派四種動作。寫入 1 的條件都是「這個動作現在做不了」。
- fd2_item_command_menu_dispatch：0x1BC01-0x1BC0F 從 0x53F32 複製 4 個 int32 到框架的 [ESP+0x44]；0x1BC3C 的 callee 回傳 0 時（0x1BC54）於 0x1BC58 把第 1 項（[ESP+0x48]）寫成 1；0x1BC60-0x1BC65 以這個陣列的位址呼叫 0x173E7。
- fd2_settings_menu_input_step：0x17807 把第 2 個參數（同一個陣列）放進 EBX；掃描碼 0x48（上）時 0x1783A `CMP dword ptr [EBX],0`，非 0 就跳到 0x17894 不動游標，等於 0 才於 0x1783F 把游標寫成 0；0x50（下）對 [EBX+0xC]、游標 3（0x17852-0x17858）；0x4B（左）對 [EBX+4]、游標 1（0x1786B-0x17871）；0x4D（右）對 [EBX+8]、游標 2（0x17884-0x1788A）。所以元素非 0 的槽不能被選到，元素等於 0 的槽才能選：非 0 是「停用」。提出者引用 src/ 的這一點，asm 也成立。

結論：

- 現名的「count」與「active」都與 asm 相反：結果是游標位置而不是數量，被跳過的非 0 元素是停用的槽。採用 `fd2_select_first_enabled_menu_slot`：「slot」是 `enum menu_slot` 已有的詞，「enabled」與呼叫者參數 `pSlot_disable_arr`、紀錄中的「選項停用旗標」相對；「select」指的是寫入游標全域 `data_fd2_ui_menu_cursor_idx`。四個槽都停用時游標是 `MENU_SLOT_COUNT`（沒有可選的槽），這一點由改寫者寫在標頭註解中，不必進名稱。
- 原型的型別不變（一個堆疊參數、`void`、`__cdecl`，0x1741B 是不帶運算元的 `RET`）。

套用：

- 名稱以 `tools/rewrite_run/rename.py` 轉錄到 src/（ui_menu.h、menucfg.c、menu.c、status.c、uitab.c 的註解）、紀錄（classify/、functions/ 的檔名一併改；兩個呼叫者的 classify/ 與 functions/、object2_00053a81.md 的說明文字）、區塊涵蓋名單與 golden 函式名單、改名紀錄，以及 Ghidra 的函式名（0x173E7）。
- 函式自己的標頭註解、參數名（`menu_def`）與 Ghidra plate、以及其他 plate 中提到舊名的文字，由單位 fd2_count_active_menu_items_until_zero（單位名稱不跟著改）在改寫與 Ghidra 對齊時處理；兩個呼叫者 plate 中的舊名由各自的單位在對齊時處理。第 1 階段後續事項第 483 則的函式名部分隨這次改名完成，註解與參數名部分留給該單位。
- 關卡：建置零警告；`hash_check.py` 與 `eqcheck.py`（PASS[STRICT]）顯示 FD2.EXE 與 baseline 逐 byte 相同，baseline 不必更新；`rollcall.py --overlap --transcribed`、`data_rollcall.py --complete`、`transcribe.py --complete` 都是 failures 0，`renames.py` exit 0；Ghidra 沒有 error bookmark，快照只有 functions.txt 一列的函式名不同。

## 意義被推翻而受影響的函式

無。陣列元素「非 0 表示停用」在兩個呼叫者的逐筆歸類與函式層級判斷中早已如此記載（「它把游標設成第一個沒停用的選項」），這次只是讓函式名跟上；提到這個函式的單位（它自己與兩個呼叫者）都還沒有改寫。
