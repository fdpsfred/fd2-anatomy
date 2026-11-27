# rest_battle_btl_aitg
判斷者：agent-design
審核者：agent-review
審核結果：通過

## 設計

本單位是 src/battle/btl_aitg.c 中其他單位沒有列為候選的 26 筆必要紀錄（24 筆 `named_const`、2 筆 `struct_field`）。逐一讀過的函式：`fd2_find_tile_with_attribute_match`（0x15DF3）、`fd2_collect_unmarked_tile_positions`（0x14B16）、`fd2_mark_char_occupant_tiles_for_team`（0x146D1）、`fd2_scan_chars_within_manhattan_range`（0x14742）、`fd2_scan_chars_along_line_with_team_filter`（0x149F8）、`fd2_mark_aoe_plus_pattern_at`（0x14625）、`fd2_set_tile_overlay_bit_80`（0x146A7）、`fd2_paint_threat_overlay_for_team`（0x145CD，呼叫者）、`fd2_ai_walk_to_target_tile`（0x14B78）、`fd2_compute_aoe_targets`（0x14818）、`fd2_ai_seek_optimal_position`（0x14121）、`fd2_ai_advance_to_nearest_team_target`（0x13E9C），以及 callee `fd2_read_tile_attribute_at_pos`（0x12E38）。分成十類：

1. **`battle_tile.range_mark` 的「不在範圍內」值 0xFF：battle.h 新增 `enum battle_tile_range_mark` 的 `BATTLE_TILE_NOT_IN_RANGE`。** `battle_tile.range_mark` 的欄位註解已說明 0xFF = not in range（object2_00053a4d 依 `fd2_battle_reset_tile_transient_state` 0x4DC13-0x4DC15 把每格清成 0xFF 而訂）。本單位的 5 筆都是這個值：0x14733 `MOV byte ptr [EDX],0xff` 把有角色的格排除在移動範圍外（0x14727-0x1473E 依隊伍篩選，兩個分支都跳到這一條，src/ 的兩行 `= 0xFF` 由編譯器併成這一條指令）；0x148C2 把距離中心小於 `aoe_radius` 的格設成 0xFF（0x148BC `JGE` 跳過不設）；0x1498A `CMP ESI,0xff`／`JZ` 跳過站在 0xFF 格上的角色；0x14B5A `CMP ECX,0xff`／`JZ` 不收 0xFF 的格；0x14D12 `CMP EAX,0xff`／`JZ` 只記下不是 0xFF 的路徑格。全部都是「這一格不在範圍內」，與路徑搜尋回傳的 0xFF（`PATHFIND_UNREACHABLE`，意義是回傳值）不同，所以另訂常數，不沿用 `PATHFIND_UNREACHABLE`。同一個值也出現在其他單位（見「## 交出的事項」），整段定義在每份用到它的紀錄中逐字相同。
2. **`battle_tile.flags` 的位元 0x40、0x80：同一段新增 `enum battle_tile_flag` 的 `BATTLE_TILE_FLAG_UNIT`、`BATTLE_TILE_FLAG_UNIT_ADJACENT`。** `fd2_paint_threat_overlay_for_team` 對每個存活、隊伍符合篩選的角色（0x145FB `TEST [EBX+5],1`、0x14601-0x14617 依參數選隊伍 0 或非 0）以角色座標呼叫 `fd2_mark_aoe_plus_pattern_at`（0x145F4、0x145F7、0x1461B）；該函式對上下左右在地圖內的鄰格呼叫 `fd2_set_tile_overlay_bit_80`（0x14642、0x14653、0x1466A、0x14681），後者 0x146CD `OR byte ptr [EAX],0x80`，最後在角色所在格 0x146A1 `OR byte ptr [EAX],0x40`（位址都是 tile map + 格序 × 4 + 6，即 `tiles[].flags`）。讀取端在路徑搜尋（已審核的 object2_00053a5d 與 params_battle_btl_aitg 讀過）：0x4E39A `TEST AL,0x40`／`JNZ` 拒絕進入，0x4E3A2 `TEST AL,0x80`／`JZ`、0x4E3A6 `XOR CL,CL` 讓剩餘步數歸 0（進得去但不能再走），0x4E3B6 在 `PATHFIND_MODE_LOCATE` 下找 0x40 的格（`fd2_ai_seek_optimal_position` 以此找最近的對手，0x1419D `PUSH 0x2`）。所以 0x40 是「格上有（被標出的）角色」、0x80 是「與這種角色相鄰，進入後停止移動」。依 object2_00053a5d 的交出事項，名稱不用 AoE 的說法。`battle_tile.flags` 同時存低 5 bit 的格事件編號，所以欄位不加 `/* enum battle_tile_flag */`（一個欄位只有部分 bit 屬於這個 enum）。rest_battle_btl_init 的 I:00010cf7:1（0x10CF7 `TEST byte ptr [EDI+EAX*1+0x6],0x40`）也是這個位元，該紀錄沿用本單位的成員名，區塊註解與成員註解和「## 套用」第 2 步逐字相同。這一段與 `enum battle_tile_range_mark` 是「## 套用」中各自獨立檢查的兩步（第 2、3 步），用到其中一段的單位只照抄那一段。
3. **圖塊屬性的寶物種類欄：沿用 rest_anim_aniwalk 的 `enum tile_attribute_pickup`（`TILE_ATTR_PICKUP_MASK`、`TILE_ATTR_PICKUP_CHEST`）。** `fd2_find_tile_with_attribute_match` 對每格呼叫 `fd2_read_tile_attribute_at_pos`，輸出區塊 +2 word 是格事件編號（callee 0x12E6D-0x12E79：`battle_tile.flags & 0x1F`），+4 是 `tile_attribute.flags`（0x12E8E-0x12E90）；0x15E47 讀 +4、0x15E4B `AND DL,0x60`、0x15E4E `CMP DL,0x20`／`JNZ`，再以 0x15E53 `CMP EAX,ESI` 比格事件編號。0x60 是 rest_anim_aniwalk 依 `fd2_handle_tile_event_interaction`（0x190E6-0x19161）訂的寶物種類欄遮罩，0x20 是寶箱；這裡的用法（找寶箱格）與 `fd2_tick_tile_event_animations` 0x122A2-0x122A6 相同。rest_anim_aniwalk 尚未審核，本紀錄逐字照抄它「## 套用」第 1 步的整段與錨點。
4. **路徑方向碼：沿用 `enum facing`。** `fd2_ai_walk_to_target_tile` 逐 byte 讀 `fd2_pathfind_to_destination` 寫出的路徑（0x14D2C `MOVZX`）：0 時 0x14D34 `INC EBX`（y + 1），1 時 0x14CF1 `CMP EAX,0x1`、0x14CF6 `SUB ESI,EAX`（x − 1），2 時 0x14CFA `CMP EAX,0x2`、0x14CFF `DEC EBX`（y − 1），其他 0x14D02 `INC ESI`（x + 1）。與 `fd2_walk_path_animation_loop` 的方向碼相同（rest_anim_aniwalk 設計第 3 項，0x134B3-0x134DC），object3_00060000 已把路徑搜尋的方向碼定成 `enum facing`（0x4E437）。1 寫 `FACING_LEFT`、2 寫 `FACING_UP`；0 的比較是 `TEST EAX,EAX`（沒有紀錄），src/ 一併寫成 `FACING_DOWN` 讓分支一致（值相同、與 0 比較的指令不變）。
5. **角色編號 0x1C：沿用 `CHAR_DAKSE`。** 0x14170 與 0x14BD0 `CMP EAX,0x1c` 比的是 `runtime_char` +0x08 `char_id`（0x1416C、0x14BCC `MOVZX EAX,byte ptr [EBX+0x8]`），相等時移動消耗表改用職業 1（0x14175、0x14BD5）；common.h `enum char_id` 已有 `CHAR_DAKSE = 0x1C`（達克塞）。
6. **路徑搜尋的「找不到」回傳：沿用 `PATHFIND_UNREACHABLE`。** 0x141B8、0x14C42、0x14C89 都在 `CALL 0x4E1A6`（`fd2_pathfind_to_destination`）之後比較 EAX 與 0xFF；util.h `enum pathfind_result` 已有 `PATHFIND_UNREACHABLE = 0xFF`，object3_00060000 的交出事項也指定這三處的前兩處用它（第三處 0x14C89 是同一個回傳值，0x14C7D 呼叫後 0x14C85 存起、0x14C89 比較）。
7. **隊伍值 1、2：沿用 `TEAM_NPC`、`TEAM_PLAYER`。** `fd2_scan_chars_within_manhattan_range` 0x147DA `MOVZX EAX,byte ptr [EBX+0x6]` 讀 `team`，0x147DE `CMP EAX,0x1`、0x147F0 `CMP EAX,0x2`（params_battle_btl_aitg 交給本單位的兩筆）。
8. **格座標輸出區塊：沿用 params_battle_btl_aitg 的 `tile_pos`。** `fd2_find_tile_with_attribute_match` 的第 2 個參數（0x15E07 載入 EDI）指向 2 byte：0x15E57 `MOV [EDI],BL` 寫格 x（內層迴圈計數，0x15E25、0x15E29），0x15E5D `MOV [EDI+1],AL` 寫格 y（0x15E59 從外層計數 [ESP+8] 取低 byte）。唯一呼叫者 `fd2_enemy_turn_action_dispatcher` 0x13C53 `LEA EAX,[ESP+8]` 傳入堆疊上的區塊，呼叫後 0x13C6B、0x13C71 以 MOVZX byte 讀回 +1、+0 推給 `fd2_ai_walk_to_target_tile` 當 y、x。版面與 `tile_pos { uint8 x; uint8 y; }` 相同，兩筆寫成 `tile_pos.x`、`tile_pos.y`。參數維持 `uint32`（改型別要改 battle.h 原型與呼叫者，呼叫者屬於 btl_ai.c），函式內以 `((tile_pos *)out_pos)->x` 存取。
9. **只在函式內使用的初值與哨兵：保留字面。**
   - `fd2_ai_advance_to_nearest_team_target` 的最近距離初值 0xFFFF（0x13EAD 寫入 [ESP+0x14]，只在 0x13F53 `CMP`／`JGE` 當上限比較，從不與 0xFFFF 比較相等）與 `fd2_ai_walk_to_target_tile` 的兩個最小值初值 0xFF（0x14DB5 寫入 [ESP+0x30]、0x14DBD 寫入 [ESP+0x20]，只在 0x14E38、0x14E40 的有號上限比較中使用）：只是「比任何可能的距離大」的初值，兩個函式取的值也不同，不是有意義的規則值，保留字面。
   - 目標 x 的「還沒找到」值 −1（0x13EB5 寫入 [ESP+0x10]，0x13F67 `CMP dword ptr [ESP+0x10],-0x1`／`JNZ`，相等時 0x13F6E 回傳 0）：只是同一個函式中一個區域變數的初值與檢查，不經過參數、回傳或全域，保留字面 `0xFFFFFFFF`（src/ 的 `best_x` 是 `uint32`）。
10. **`fd2_find_char_at_cursor_pos` 回傳的「沒有角色」−1（I:00014acb:1）：沿用 rest_battle_btl_ai 的 `enum char_idx_sentinel` 的 `CHAR_IDX_NONE`。** `fd2_scan_chars_along_line_with_team_filter` 在 0x14AC2 `CALL 0x12C0D` 後 0x14ACB `CMP EAX,-0x1`／0x14ACE `JZ 0x14A81` 跳過這一格，不是 −1 時 0x14AD0 起把 EAX 當槽索引乘上 `runtime_char` 大小。−1 是 callee 走完所有槽沒找到時 0x12C58 `MOV EAX,0xffffffff` 回傳的值（找到時 0x12C53 `MOV EAX,ESI` 回傳槽索引）。已審核通過的 rest_battle_btl_ai 把它定成 `CHAR_IDX_NONE = -1`（「## 套用」第 1 步，HEAD 的 battle.h 已有這一段），rest_battle_btl_turn 也以同一名稱命名 0x12C58 的回傳；本單位照抄該段與錨點，只把第 274 行的比較換成這個常數。

## 型別、長度、邊界與依據

- 不新增 struct、陣列或全域；本單位沒有全域，「## 全域型別」一節省略。
- `enum battle_tile_range_mark`、`enum battle_tile_flag`：新的 enum，最大值 0xFF、0x80，Ghidra 端新建時取 1 byte 放得下；沒有任何參數、回傳或欄位以 `/* enum */` 註明它們。使用處都是 byte 的寫入（0x14733、0x148C2 `MOV byte ptr`、0x146A1、0x146CD `OR byte ptr`）或 MOVZX 後的等值比較（0x1498A、0x14B5A、0x14D12 `JZ`），號性不影響指令。
- `TILE_ATTR_PICKUP_*`：byte 的 `AND`／`CMP`／`JNZ`（0x15E4B-0x15E51），等值比較。
- `FACING_LEFT`、`FACING_UP`、`FACING_DOWN`：`stepd` 是 `uint8`，等值比較（0x14CF4、0x14CFD `JNZ`、0x14D32 `JNZ`）。
- `CHAR_DAKSE`：MOVZX byte 後等值比較（0x14173、0x14BD3 `JNZ`）。
- `PATHFIND_UNREACHABLE`：dword 等值比較（0x141BD、0x14C47 `JNZ`、0x14C8E `JZ`）。
- `TEAM_NPC`、`TEAM_PLAYER`：MOVZX byte 後等值比較（0x147E1 `JZ`、0x147F3 `JNZ`），`team` 是 `uint8`。
- `CHAR_IDX_NONE`：enum 有負值成員，9.5a 當有號 `int`；`char_idx` 與它做相等比較（0x14ACB `CMP EAX,-0x1`／0x14ACE `JZ`），沒有號性問題，不必轉型。
- `tile_pos`：2 byte，x 在 +0（0x15E57）、y 在 +1（0x15E5D），與 battle.h 已有的 `ASSERT_OFFSET(tile_pos, x, 0)`、`ASSERT_OFFSET(tile_pos, y, 1)` 一致。
- 預期 FD2.EXE 逐 byte 不變：所有替換都是值相同的常數，`((tile_pos *)out_pos)->x` 與 `*(uint8 *)out_pos` 是同一個位址的 byte 寫入。

## 後續事項

followups.tsv 沒有第 1 階段留給本票的線索。已 commit 的紀錄交給本單位的事項：

1. params_battle_btl_aitg.md「## 交出的事項」第 1 項（I:000147de:1、I:000147f0:1，0x147DE、0x147F0）：成立，採用 `TEAM_NPC`、`TEAM_PLAYER`（設計第 7 項）；src/ 第 198、199 行的 `team == 1`、`team == 2` 換成這兩個常數。依據：000147da, 000147de, 000147ec, 000147f0。
2. object3_00060000.md「## 交出的事項」給 rest_battle_btl_aitg 那一項（I:000141b8:1、I:00014c42:1，0x141B8、0x14C42）：成立，採用 `PATHFIND_UNREACHABLE`；同一個回傳值的第三處 I:00014c89:1（0x14C89）一併採用（設計第 6 項）。menu.c 那一處不在本單位的候選中，不處理。依據：000141b0, 000141b8, 00014c3a, 00014c42, 00014c7d, 00014c89。
3. object2_00053a5d.md「## 交出的事項」給持有 `battle_tile.flags` 位元紀錄的單位那一項（0x146A1、0x146CD、0x4E39A、0x4E3A2-0x4E3A6、0x4E3B6）：成立。I:000146a1:1、I:000146cd:1 是本單位的候選，依該項的意義命名為 `BATTLE_TILE_FLAG_UNIT`、`BATTLE_TILE_FLAG_UNIT_ADJACENT`，不用 AoE 的說法（設計第 2 項）。讀取端 0x4E39A 等是 rest_util_pathfnd 的候選，交給它沿用（見「## 交出的事項」）。依據：000145fb-0001461b, 000146a1, 000146cd。
4. rest_anim_aniwalk.md「## 交出的事項」給 rest_battle_btl_aitg 那一項（`fd2_find_tile_with_attribute_match` 第 74 行的 `(attr_flags & 0x60) == 0x20`）：成立。0x15E47 讀的是 `fd2_read_tile_attribute_at_pos` 輸出 +4 的 `tile_attribute.flags`（0x12E8E-0x12E90），遮罩與比較值和 0x122A2-0x122A6 相同；採用 `TILE_ATTR_PICKUP_MASK`、`TILE_ATTR_PICKUP_CHEST`，逐字照抄該紀錄「## 套用」第 1 步的整段與錨點（設計第 3 項）。該紀錄尚未審核；名稱若在審核中改變，由編排者定案（見「## 交出的事項」）。依據：00015e47-00015e51, 00012e8e-00012e90。
5. rest_battle_btl_ai.md「## 交出的事項」第 3 項（給 `fd2_find_char_at_cursor_pos` 回傳值的各使用單位，點名 `src/battle/btl_aitg.c` 第 274 行）與 rest_battle_btl_turn.md（「## 決定」ret:fd2_find_char_at_cursor_pos、I:00012c58:1）：成立。兩份已審核的紀錄已把 fd2_find_char_at_cursor_pos（0x12C58）與 fd2_find_char_by_id_or_template（0x12CE1）的 `MOV EAX,0xffffffff` 回傳命名為 `CHAR_IDX_NONE`，定義在 rest_battle_btl_ai「## 套用」第 1 步；本單位認領 I:00014acb:1 寫成 `CHAR_IDX_NONE`，並照抄該步（設計第 10 項、「## 套用」第 4 步）。依據：00012c53, 00012c58, 00012ce1, 00014ac2, 00014acb, 00014ace。

## 重大翻案

- src/battle/btl_aitg.c `fd2_find_tile_with_attribute_match` 的函式標頭說輸出 +2 是格的地形類別（terrain_class，當作事件格標籤）、`(attr & 0x60) == 0x20` 是「事件格種類 1」；其實 +2 是格事件編號（`battle_tile.flags` 的低 5 bit，0x12E6D-0x12E79），0x20 是寶箱：這個函式找的是事件編號等於參數的寶箱格（0x15E4B-0x15E55）。
- `battle_tile.flags` 的 0x40、0x80 不是 AoE 的十字標記：0x40 是「格上有被標出的角色」（路徑搜尋不能進入），0x80 是「與這種角色相鄰」（進入後不能再走），由 `fd2_paint_threat_overlay_for_team` 對對手隊伍的每個角色標出（0x145CD-0x1461B、0x146A1、0x146CD、0x4E39A、0x4E3A2-0x4E3A6）。

## 交出的事項

- 給 rest_battle_btl_init（共用定義的分段；該單位不改時由編排者定案）：`battle.h` 的兩個新 enum 在本紀錄是「## 套用」中各自獨立檢查的兩段：第 2 步 `enum battle_tile_flag`（以「還沒有 `enum battle_tile_flag`」為條件）、第 3 步 `enum battle_tile_range_mark`（以「還沒有 `enum battle_tile_range_mark`」為條件），錨點都是 `/* Values of data_fd2_battle_tile_map_ptr that are not a tile map. */`。兩段必須各自獨立檢查：若任何一份紀錄把兩段當成相接的一整段來核對，當 rest_util_pathfnd、rest_gfx_blittile 或 rest_input_input 先單獨插入 range_mark 那一段、本單位第 2 步再把 flag 段插在錨點前（也就是 range_mark 段之後）時，battle.h 中的順序與相接的整段不同，整段核對會失敗而回報 blocked。本輪重讀 rest_battle_btl_init.md 現在的內容：「## 套用」第 3 項（第 130-144 行）的插入條件是「還沒有 `enum battle_tile_flag`」，程式碼區塊與本紀錄第 2 步逐字相同（以腳本逐行比對兩個區塊，各 11 行、完全相同，不含 range_mark）；設計第 6 部分（第 47 行）與「## 套用」開頭（第 107 行）也寫明不插入、不檢查 range_mark 那一段。所以兩份紀錄現在的分段一致，插入順序不影響結果。請 rest_battle_btl_init 保持這個分段（若之後要用 range_mark，另加一步與本紀錄第 3 步逐字相同、獨立檢查）；若審核者讀到的版本與此不同，請 rest_battle_btl_init 改成上述寫法，該單位不改時由編排者定案。兩段的成員名與意義兩邊一致（0x146A1 `OR byte ptr [EAX],0x40`、0x146CD `OR byte ptr [EAX],0x80`、0x10CF7、0x4E39A、0x4E3A2），沒有名稱衝突。
- 給 rest_util_pathfnd、rest_gfx_blittile、rest_input_input、rest_battle_btl_init（共用定義）：`enum battle_tile_flag` 與 `enum battle_tile_range_mark`（`BATTLE_TILE_NOT_IN_RANGE = 0xFF`）的整段與錨點分別見「## 套用」第 2、3 步，用到的單位只照抄自己用到的那一段（還沒有就插入、已有就核對那一段逐字相同）。各單位的候選：rest_util_pathfnd 的 0x4E39A、0x4E3A2、0x4E3B6（`battle_tile.flags` 位元）與 `fd2_battle_reset_tile_transient_state` 0x4DC13 一帶寫入的 0xFF（`range_mark`）；rest_gfx_blittile 的 I:00012bda:1（0x12BDA，`range_mark` 與 0xFF 比較）；rest_input_input 的 I:0001173f:1（0x1173F，同上）。rest_battle_btl_init 的 I:00010cf7:1 是同一個 0x40（0x10CA3-0x10CAF 出場前呼叫 `fd2_paint_threat_overlay_for_team(0)`、`(1)`，經 0x146A1 標出兩邊角色所在格），寫 `BATTLE_TILE_FLAG_UNIT`。
- 給 rest_input_input（I:0001173f:1 的歸屬；該單位不認領時由編排者決定）：0x1173A `MOVZX EBX,byte ptr [EBX+EAX*4+0x7]`（[0x53A51] 的 tile map，格 +3 即 `range_mark`）、0x1173F `CMP EBX,0xff`／0x11745 `JZ`，是 `range_mark` 的「不在範圍內」，意義正是 `BATTLE_TILE_NOT_IN_RANGE`。`enum battle_tile_range_mark` 是「## 套用」第 3 步獨立的一段，只以「還沒有 `enum battle_tile_range_mark`」為條件，名稱沒有爭議；rest_input_input 照抄第 3 步的整段與錨點後就能自行認領 0x1173F（src/input/input.c 第 639 行 `                       + 7) != 0xff) {` 的 `0xff` 換成 `BATTLE_TILE_NOT_IN_RANGE`）。這一筆不在本單位的候選中，所以本單位不認領；若編排者改指派給本單位，屆時在「## 個別決定」加一列 `I:0001173f:1 | BATTLE_TILE_NOT_IN_RANGE`，套用加上述一步。
- 給編排者：本單位沿用 rest_anim_aniwalk（未審核）新增的 `enum tile_attribute_pickup`，「## 套用」第 1 步逐字照抄它的整段與錨點。rest_battle_btl_turn、rest_ui_menu_menufld 也持有同一欄位的檢查；若各單位的名稱或整段文字最後不同，由編排者定案。
- 給 rest_battle_btl_ai：`fd2_enemy_turn_action_dispatcher` 0x13C53 `LEA EAX,[ESP+8]` 傳給 `fd2_find_tile_with_attribute_match` 的堆疊區塊是一筆 `tile_pos`（0x15E57、0x15E5D 寫 +0 x、+1 y；0x13C71、0x13C6B 讀回），src/ 中的區域變數可宣告成 `tile_pos`，讀回的兩筆 MOVZX 可寫成 `.x`、`.y`。
- 給第 36 張（逐函式改寫）：`src/battle/btl_aitg.c` `fd2_find_tile_with_attribute_match` 的函式標頭與區域變數 `secondary_attr` 把輸出 +2 稱為 terrain_class／event-tile tag、把 0x20 稱為 event tile type 1，應改成「格事件編號」與「寶箱格（`TILE_ATTR_PICKUP_CHEST`）」，依據 0x12E6D-0x12E79、0x15E4B-0x15E55；`fd2_collect_unmarked_tile_positions`、`fd2_mark_char_occupant_tiles_for_team`、`fd2_compute_aoe_targets` 標頭中的「overlay byte +7」是 `battle_tile.range_mark`（tile map + 4 + 格序 × 4 + 3）。標頭要與 Ghidra plate 一起改，本單位不動。

## 套用

**前置單位**：無。用到的既有名稱 `CHAR_DAKSE`、`PATHFIND_UNREACHABLE`、`TEAM_NPC`、`TEAM_PLAYER`、`FACING_*`、`tile_pos` 都已在 HEAD 的 header 中；第 4 步的 `enum char_idx_sentinel` 也已在 HEAD 的 battle.h 中（核對逐字相同後跳過）。第 1 步的 `enum tile_attribute_pickup` 可能已由 rest_anim_aniwalk 等單位先插入，第 2 步的 `enum battle_tile_flag` 與第 3 步的 `enum battle_tile_range_mark` 可能已由 rest_battle_btl_init、rest_util_pathfnd 等單位先插入：檔中還沒有就照步驟插入；已有就確認逐字相同後跳過；已有但文字不同就停下回報 blocked，不自行改寫。第 2、3 步各自只檢查自己的那一段，兩段在檔中的先後不影響判斷。

src/ 修改只是新增 enum 與把字面值換成值相同的常數，FD2.EXE 預期逐 byte 不變，以 `apply.py gate` 判定（應為 identical）；任何一項使 FD2.EXE 改變時，還原那一項並回報 blocked，不自行改寫。行號是 HEAD 的行號，以引號中的原文定位；同一行的其他文字若已被別的單位改寫，只替換本項指名的那個值。

1. （與 rest_anim_aniwalk 等單位共用的定義）`src/include/battle.h`：檔中還沒有 `enum tile_attribute_pickup` 時，在 `/* Battle tile map: FDFIELD.DAT resource chapter * 3, pointed to by` 這一行之前插入下面這一段（段後空一行）；已有就確認逐字相同後跳過，不同就停下回報 blocked：

```c
/* Pickup class of a tile: bits 5-6 of tile_attribute.flags. A tile with
 * either bit set holds a chapter_battle_setup.pickups[] entry, indexed by
 * its tile event number; the class picks the prompt of
 * fd2_handle_tile_event_interaction, and only chests are redrawn open once
 * taken (fd2_tick_tile_event_animations). */
enum tile_attribute_pickup {
    TILE_ATTR_PICKUP_MASK   = 0x60,
    TILE_ATTR_PICKUP_CHEST  = 0x20,  /* chest: GAME_TEXT_CHEST_OPEN_PROMPT */
    TILE_ATTR_PICKUP_BURIED = 0x40   /* buried treasure: GAME_TEXT_TREASURE_DIG_PROMPT */
};

```

2. （與 rest_battle_btl_init、rest_util_pathfnd 等單位共用的定義）`src/include/battle.h`：檔中還沒有 `enum battle_tile_flag` 時，在 `/* Values of data_fd2_battle_tile_map_ptr that are not a tile map. */` 這一行之前插入下面這一段（段後空一行）；已有就確認逐字相同後跳過，不同就停下回報 blocked：

```c
/* Bits of battle_tile.flags set by fd2_paint_threat_overlay_for_team for
 * every living unit of the side it is given, and read by the path search
 * (fd2_pathfind_neighbor_step_with_tiebreak; PATHFIND_MODE_LOCATE reports
 * a reached BATTLE_TILE_FLAG_UNIT tile in fd2_pathfind_record_destination_xy).
 * Cleared with the other battle marks by
 * fd2_battle_reset_tile_transient_state. */
enum battle_tile_flag {
    BATTLE_TILE_FLAG_UNIT          = 0x40,  /* a marked unit stands here: the path cannot enter */
    BATTLE_TILE_FLAG_UNIT_ADJACENT = 0x80   /* next to a marked unit: entering ends the move */
};

```

3. （與 rest_util_pathfnd、rest_gfx_blittile、rest_input_input 等單位共用的定義）`src/include/battle.h`：檔中還沒有 `enum battle_tile_range_mark` 時，在 `/* Values of data_fd2_battle_tile_map_ptr that are not a tile map. */` 這一行之前插入下面這一段（段後空一行）；已有就確認逐字相同後跳過，不同就停下回報 blocked。這一步與第 2 步各自獨立檢查，兩段的先後依插入順序而定，不影響結果：

```c
/* Value of battle_tile.range_mark outside the marked range, written by
 * fd2_battle_reset_tile_transient_state to every tile. */
enum battle_tile_range_mark {
    BATTLE_TILE_NOT_IN_RANGE = 0xFF
};

```

4. （與 rest_battle_btl_ai、rest_battle_btl_turn 共用的定義，逐字照抄 rest_battle_btl_ai「## 套用」第 1 步）`src/include/battle.h`：檔中還沒有下面這一段就插在 `/* ---- globals ---- */` 這一行之前（前後各留一個空行）；已有就確認逐字相同後跳過，不同就停下回報 blocked。

   ```c
   /* Character slot index that names no unit: fd2_find_char_by_id_or_template
    * and fd2_find_char_at_cursor_pos return it when no living unit matches. */
   enum char_idx_sentinel {
       CHAR_IDX_NONE = -1
   };
   ```

5. `src/battle/btl_aitg.c` `fd2_scan_chars_along_line_with_team_filter` 第 274 行 `            if (char_idx != -1) {` → `            if (char_idx != CHAR_IDX_NONE) {`（0x14ACB）。
6. `src/battle/btl_aitg.c` `fd2_find_tile_with_attribute_match`：
   - 第 74 行 `            if ((attr_flags & 0x60) == 0x20 &&` → `            if ((attr_flags & TILE_ATTR_PICKUP_MASK) == TILE_ATTR_PICKUP_CHEST &&`。
   - 第 76 行 `                *(uint8 *)out_pos = (uint8)x;` → `                ((tile_pos *)out_pos)->x = (uint8)x;`。
   - 第 77 行 `                *(uint8 *)(out_pos + 1) = (uint8)y;` → `                ((tile_pos *)out_pos)->y = (uint8)y;`。
7. `src/battle/btl_aitg.c` `fd2_collect_unmarked_tile_positions` 第 106 行 `            if (*tile_ptr != 0xFF) {` → `            if (*tile_ptr != BATTLE_TILE_NOT_IN_RANGE) {`。
8. `src/battle/btl_aitg.c` `fd2_mark_char_occupant_tiles_for_team` 第 140 行與第 147 行（兩行原文相同）：`                         (uint32)pChar[0]) * 4 + 7) = 0xFF;` → `                         (uint32)pChar[0]) * 4 + 7) = BATTLE_TILE_NOT_IN_RANGE;`（兩處都換）。
9. `src/battle/btl_aitg.c` `fd2_scan_chars_within_manhattan_range`：第 198 行 `        if (team_filter == TEAM_FILTER_NPC && team == 1) matches = 1;` 中的 `team == 1` → `team == TEAM_NPC`；第 199 行 `        if (team_filter == TEAM_FILTER_PLAYER && team == 2) matches = 1;` 中的 `team == 2` → `team == TEAM_PLAYER`。
10. `src/battle/btl_aitg.c` `fd2_set_tile_overlay_bit_80` 第 306 行 `        (y * data_fd2_battle_map_width_tiles + x) * 4 + 6) |= 0x80;` → `        (y * data_fd2_battle_map_width_tiles + x) * 4 + 6) |= BATTLE_TILE_FLAG_UNIT_ADJACENT;`。
11. `src/battle/btl_aitg.c` `fd2_mark_aoe_plus_pattern_at` 第 326 行 `        (y * data_fd2_battle_map_width_tiles + x) * 4 + 6) |= 0x40;` → `        (y * data_fd2_battle_map_width_tiles + x) * 4 + 6) |= BATTLE_TILE_FLAG_UNIT;`。
12. `src/battle/btl_aitg.c` `fd2_ai_walk_to_target_tile`：
   - 第 436 行 `    if (pChar[8] == 0x1C) mvclass = JOB_SWORDSMAN;` → `    if (pChar[8] == CHAR_DAKSE) mvclass = JOB_SWORDSMAN;`。
   - 第 449 行 `    if (pf_result == 0xFF) {` → `    if (pf_result == PATHFIND_UNREACHABLE) {`。
   - 第 457 行 `        if (step_count != 0xFF) {` → `        if (step_count != PATHFIND_UNREACHABLE) {`。
   - 第 471 行 `                if (stepd == 0) walk_y++;` → `                if (stepd == FACING_DOWN) walk_y++;`；第 472 行 `                else if (stepd == 1) walk_x--;` → `                else if (stepd == FACING_LEFT) walk_x--;`；第 473 行 `                else if (stepd == 2) walk_y--;` → `                else if (stepd == FACING_UP) walk_y--;`。
   - 第 478 行 `                    != 0xFF) {` → `                    != BATTLE_TILE_NOT_IN_RANGE) {`。
   - 第 500、501 行的 `0xFF` 不改。
13. `src/battle/btl_aitg.c` `fd2_compute_aoe_targets`：第 604 行 `                        *pTile = 0xFF;` → `                        *pTile = BATTLE_TILE_NOT_IN_RANGE;`；第 642 行 `            tile_off) == 0xFF)` → `            tile_off) == BATTLE_TILE_NOT_IN_RANGE)`。
14. `src/battle/btl_aitg.c` `fd2_ai_seek_optimal_position`：第 698 行 `    if (pChar[8] == 0x1C)` → `    if (pChar[8] == CHAR_DAKSE)`；第 711 行 `    if (pathfind_result == 0xFF) return 0;` → `    if (pathfind_result == PATHFIND_UNREACHABLE) return 0;`。
15. `src/battle/btl_aitg.c` `fd2_ai_advance_to_nearest_team_target` 第 746、747、771 行的 `0xFFFF`、`0xFFFFFFFF` 不改。
16. tests/：沒有識別字改名，不需修改。

### 手動

- 無。新增的兩個 enum 由 `ghidra_apply.py` 依 header 建立在 `/fd2/battle`（`enum char_idx_sentinel` 由 rest_battle_btl_ai 建立，本單位沿用）；沒有參數、回傳或欄位改型別。

## Ghidra 標籤

| 位址 | 標籤 | 處置 | src/ 寫法 | 依據 |
| --- | --- | --- | --- | --- |

## 決定

| 位置 | 值 | 筆數 | src/ 寫法 | 依據 | 說明 |
| --- | --- | --- | --- | --- | --- |
| m:f:battle_tile.range_mark | 0xff | 3 | BATTLE_TILE_NOT_IN_RANGE | 00014733, 0001498a, 00014d12 | range_mark 不在範圍內 |
| ret:fd2_pathfind_to_destination | 0xff | 3 | PATHFIND_UNREACHABLE | 000141b8, 00014c42, 00014c89 | 路徑搜尋找不到的回傳值 |
| m:b:ptr:f:battle_tile.range_mark+0x0 | 0xff | 2 | BATTLE_TILE_NOT_IN_RANGE | 000148c2, 00014b5a | range_mark 不在範圍內 |
| m:b:ptr:f:runtime_char[]+0x8 | 0x1c | 2 | CHAR_DAKSE | 0001416c, 00014170, 00014bcc, 00014bd0 | char_id 達克塞 |
| expr:INT_ADD | 0xff | 1 | 0xFF | 00014db5, 00014e38 | 最小距離的初始上限，保留字面 |
| local:fd2_ai_advance_to_nearest_team_target:best_dist | 0xffff | 1 | 0xFFFF | 00013ead, 00013f53 | 最近距離的初始上限，保留字面 |
| local:fd2_ai_advance_to_nearest_team_target:best_x | 0xffffffff | 1 | 0xFFFFFFFF | 00013eb5, 00013f67 | 區域變數的「還沒找到」初值，保留字面 |
| local:fd2_ai_walk_to_target_tile:best_diag_diff | 0xff | 1 | 0xFF | 00014dbd, 00014e40 | 同距離決勝值的初始上限，保留字面 |
| local:fd2_find_tile_with_attribute_match:tile_attr_byte | 0x20 | 1 | TILE_ATTR_PICKUP_CHEST | 00015e47, 00015e4e | 寶箱格 |
| local:fd2_find_tile_with_attribute_match:tile_attr_byte | 0x60 | 1 | TILE_ATTR_PICKUP_MASK | 00015e47, 00015e4b | 寶物種類欄遮罩 |
| m:b:local:fd2_ai_walk_to_target_tile:iVar8+? | 0x1 | 1 | FACING_LEFT | 00014cf1, 00014cf6 | 路徑方向碼 x − 1 |
| m:b:local:fd2_ai_walk_to_target_tile:iVar8+? | 0x2 | 1 | FACING_UP | 00014cfa, 00014cff | 路徑方向碼 y − 1 |
| m:b:ptr:f:runtime_char[]+0x6 | 0x1 | 1 | TEAM_NPC | 000147da, 000147de | team 值 |
| m:b:ptr:f:runtime_char[]+0x6 | 0x2 | 1 | TEAM_PLAYER | 000147ec, 000147f0 | team 值 |
| m:f:battle_tile.flags | 0x40 | 1 | BATTLE_TILE_FLAG_UNIT | 000146a1, 0004e39a | 格上有被標出的角色 |
| m:f:battle_tile.flags | 0x80 | 1 | BATTLE_TILE_FLAG_UNIT_ADJACENT | 000146cd, 0004e3a2 | 與被標出的角色相鄰 |
| m:f:runtime_char[] | 0xffffffff | 1 | 0xFFFFFFFF | 00013eb5, 00013f67 | 與 best_x 的初值同一個區域哨兵，保留字面 |
| ret:fd2_find_char_at_cursor_pos | 0xffffffff | 1 | CHAR_IDX_NONE | 00012c58, 00014ac2, 00014acb, 00014ace | 游標處沒有角色的回傳值 −1，不是任何槽索引 |

## 個別決定

| key | src/ 寫法 | 說明 |
| --- | --- | --- |
| M:00015e57:W | tile_pos.x | 輸出區塊 +0：格 x |
| M:00015e5d:W | tile_pos.y | 輸出區塊 +1：格 y |

## 紀錄對應

| key | src/ 寫法 | 說明 |
| --- | --- | --- |
| I:00013ead:1 | 0xFFFF | 最近距離的初始上限，保留字面 |
| I:00013eb5:1 | 0xFFFFFFFF | 區域變數的「還沒找到」初值，保留字面 |
| I:00013f67:1 | 0xFFFFFFFF | 與 best_x 的初值同一個區域哨兵，保留字面 |
| I:00014170:1 | CHAR_DAKSE | char_id 達克塞 |
| I:000141b8:1 | PATHFIND_UNREACHABLE | 路徑搜尋找不到的回傳值 |
| I:000146a1:1 | BATTLE_TILE_FLAG_UNIT | 格上有被標出的角色 |
| I:000146cd:1 | BATTLE_TILE_FLAG_UNIT_ADJACENT | 與被標出的角色相鄰 |
| I:00014733:1 | BATTLE_TILE_NOT_IN_RANGE | range_mark 不在範圍內 |
| I:000147de:1 | TEAM_NPC | team 值 |
| I:000147f0:1 | TEAM_PLAYER | team 值 |
| I:000148c2:1 | BATTLE_TILE_NOT_IN_RANGE | range_mark 不在範圍內 |
| I:0001498a:1 | BATTLE_TILE_NOT_IN_RANGE | range_mark 不在範圍內 |
| I:00014acb:1 | CHAR_IDX_NONE | 游標處沒有角色的回傳值 −1，不是任何槽索引 |
| I:00014b5a:1 | BATTLE_TILE_NOT_IN_RANGE | range_mark 不在範圍內 |
| I:00014bd0:1 | CHAR_DAKSE | char_id 達克塞 |
| I:00014c42:1 | PATHFIND_UNREACHABLE | 路徑搜尋找不到的回傳值 |
| I:00014c89:1 | PATHFIND_UNREACHABLE | 路徑搜尋找不到的回傳值 |
| I:00014cf1:1 | FACING_LEFT | 路徑方向碼 x − 1 |
| I:00014cfa:1 | FACING_UP | 路徑方向碼 y − 1 |
| I:00014d12:1 | BATTLE_TILE_NOT_IN_RANGE | range_mark 不在範圍內 |
| I:00014db5:1 | 0xFF | 最小距離的初始上限，保留字面 |
| I:00014dbd:1 | 0xFF | 同距離決勝值的初始上限，保留字面 |
| I:00015e4b:1 | TILE_ATTR_PICKUP_MASK | 寶物種類欄遮罩 |
| I:00015e4e:1 | TILE_ATTR_PICKUP_CHEST | 寶箱格 |
| M:00015e57:W | tile_pos.x | 輸出區塊 +0：格 x |
| M:00015e5d:W | tile_pos.y | 輸出區塊 +1：格 y |
