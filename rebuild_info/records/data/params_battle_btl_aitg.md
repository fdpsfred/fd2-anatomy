# params_battle_btl_aitg
判斷者：agent-design
審核者：agent-review
審核結果：通過

## 設計

本單位的 23 筆候選是傳給 src/battle/btl_aitg.c 四個函式的參數立即數，以及這些函式內與參數比較的立即數，分成四種意義，各自設計：

1. **隊伍篩選值（新增 `enum team_filter`，放在 `src/include/common.h`，Ghidra `/fd2/common`）。** `fd2_compute_aoe_targets`（0x14818）的第 6 個參數與 `fd2_scan_chars_within_manhattan_range`（0x14742）的第 5 個參數是同一種編碼：0x14992-0x149D2 與 0x147BC-0x147F3 都以 dword 依序與 0、1、2、3 比較，0 只收 `team` 為 0 的單位（0x14999-0x1499F、0x147C0-0x147C6），1 收 `team` 非 0 的單位（0x149A8-0x149AE、0x147CD-0x147D3），2 只收 `team` 為 1 的單位（0x149B7-0x149BE、0x147DA-0x147E1），3 只收 `team` 為 2 的單位（0x149CB-0x149D2、0x147EC-0x147F3），其他值一律不符合（0x149C5、0x147E6 的 JNZ 回到迴圈遞增點）。這是「以 `runtime_char.team` 篩選目標」的一組值，與 `enum team`（隊伍本身）不同，所以另訂 enum：`TEAM_FILTER_ENEMY = 0`、`TEAM_FILTER_NOT_ENEMY = 1`、`TEAM_FILTER_NPC = 2`、`TEAM_FILTER_PLAYER = 3`。呼叫者推入的值逐筆讀過（見「## 決定」），都是這個參數位置：
   - 0：`fd2_ai_score_item_use` 0x15746（只為了標出可達格，回傳值丟棄）、`fd2_player_inline_action_menu_dispatch` 0x18E13、0x18F4D（武器範圍內的敵人）、`fd2_spell_selection_menu_main` 0x1D378（單一目標法術，0x1D38E 呼叫）。
   - 1：`fd2_execute_ai_item_use` 0x150AA、`fd2_execute_ai_offensive_spell` 0x15340、`fd2_ai_score_item_use` 0x15860、`fd2_ai_score_offensive_spell` 0x15B57。四處都是同一個寫法：行動方隊伍參數為 0（敵方）時把道具或法術的 `target_side` 反轉，`target_side` 為 0 得 1、非 0 得 0（另一分支 0x150B1、0x15347、0x15787、0x15A8D 以 XOR 得 0），再當第 6 個參數推入（0x150FB、0x15368、0x157BF、0x15A95）。所以 1 是 `TEAM_FILTER_NOT_ENEMY`，反轉的另一個值 0 是 `TEAM_FILTER_ENEMY`；src/ 在 `fd2_execute_ai_item_use` 寫成 `(x == TEAM_FILTER_ENEMY) ? TEAM_FILTER_NOT_ENEMY : TEAM_FILTER_ENEMY`，在 `fd2_execute_ai_offensive_spell`、`fd2_ai_score_item_use`、`fd2_ai_score_offensive_spell` 寫成同義的 if／else（`fd2_execute_ai_offensive_spell` 的原版在 0x15340、0x15347 是 `MOV EDI,1`／`XOR EDI,EDI` 兩個常數載入，`?:` 會編成 `SETE`）（`target_side == TEAM_FILTER_ENEMY` 時 `team_filter = TEAM_FILTER_NOT_ENEMY`，否則 `TEAM_FILTER_ENEMY`）；`target_side` 存的就是篩選值，`== 0` 也是同一個 enum 的值。
   - 3：`fd2_item_command_menu_dispatch` 0x1BC28、0x1BEBC（給予道具的對象只能是我方）。
   `fd2_scan_chars_within_manhattan_range` 的第 5 個參數只有一個呼叫者：`fd2_wait_for_action_target_input`（0x115B6）在 0x115C7 從 [ESP+0x28] 把自己的第 1 個參數載入 EDI，0x1174C `PUSH EDI` 原樣轉傳。這個模式值為 6 時 0x11637 `CMP EDI,0x6`／`JNZ` 分出另一條路，為 5 時 0x11719 `CMP EDI,0x5`／`JZ 0x117A9` 分走，為 4 時 0x11747 `CMP EDI,0x4`／`JZ 0x1170F` 分走，所以只有 0～3 會到達篩選比較 0x147BC-0x147F3。呼叫 0x115B6 的 0x18F74 `PUSH 0x0`（`fd2_player_inline_action_menu_dispatch`）與 0x1BED9 `PUSH 0x3`（`fd2_item_command_menu_dispatch`）就是 `TEAM_FILTER_ENEMY`、`TEAM_FILTER_PLAYER`；4～6 是另外的目標選取模式，不併進本 enum（編排者定案，交給 params_input_input，見「## 交出的事項」）。
   `fd2_scan_chars_along_line_with_team_filter`（0x149F8）的篩選參數是另一種兩值編碼（src/ 第 276、277 行：0 收非 0 隊伍、非 0 收隊伍 0），不屬於這個 enum，不改。
2. **範圍代碼的直線基底（新增 `enum range_code`，放在 `src/include/common.h`）。** `fd2_compute_aoe_targets` 第 4 個參數是範圍代碼：0x14834 `CMP EBX,0x10` 有號比較，小於時把代碼當洪水填充的步數上限（0x14849 推給 0x4E040），否則 0x148C9 `SUB EBX,0x10` 得十字的半長，0x148E6、0x14920 距離大於它（JG）就不標。兩處是同一個基底，命名 `RANGE_CODE_STRAIGHT_BASE = 0x10`。同一個基底也出現在 AI 的直線掃描（`fd2_execute_ai_item_use` 0x150CC-0x150D3：代碼大於 0xF 時減 0x10 當步數推給 0x149F8），那些紀錄屬於別的單位（見「## 交出的事項」）。範圍代碼存在 `item_effect`／`spell_effect` 的 `cast_range`、`area`，由戰鬥、法術選單與道具選單共用，所以放在 common.h；table.h 描述這兩個欄位的註解改成引用常數名。
3. **AI 法術計分權重（加進 battle.h 既有的 `enum ai_action_score`）。** `fd2_score_spell_candidate` 把每個目標的分數交給 `fd2_tally_chars_with_zero_at_field`（0x15DA2）的第 4 個參數（每個欄位為 0 的目標所加的分數）：增益法術 0x11～0x13（0x15C21 下界、0x15CB0 上界夾出，魔刃術、魔鎧術、風行術）推 3（0x15CB7，欄位是 `status_turns[法術編號 − 0x11]`，0x15CB9-0x15CC0）；毒擊術 0x1A（0x15D71）推 4（0x15D78，欄位 0x25）、麻庳術 0x1B（0x15D7E）推 4（0x15D85，欄位 0x26），三處都在 0x15D89-0x15D8E 呼叫。總分與 `AI_SCORE_ACTION_THRESHOLD` 比較，是同一套 AI 行動分數，所以加進 `enum ai_action_score`：`AI_SCORE_SPELL_BUFF_TARGET = 3`、`AI_SCORE_SPELL_AILMENT_TARGET = 4`。毒擊術與麻庳術的 4 是同一個規則（每個尚未有該異常狀態的目標加 4），共用一個名稱。回復法術在 0x15C41 也用 3，但那是「HP 介於最大值 1/3 與 1/2 之間」的分數，意義不同，不在本單位。
4. **格座標緩衝區的項（新增 struct `tile_pos`，放在 `src/include/battle.h`）。** `fd2_collect_unmarked_tile_positions` 寫 x（0x14B62 `MOV [EAX],BL`）、y（0x14B67 `MOV [EAX+1],CL`）後 0x14B6A `ADD EAX,0x2` 前進一項；呼叫者以「項索引 × 2」與「項索引 × 2 + 1」讀回同一個緩衝區的 x、y（src/battle/btl_aisc.c 的 `cast_tiles[tile_idx].x`、`cast_tiles[tile_idx].y` 與 `aim_tiles[tile_idx].x`、`aim_tiles[tile_idx].y`）。每項是一筆兩欄位記錄，宣告成 `tile_pos { uint8 x; uint8 y; }`，0x2 寫成 `sizeof(tile_pos)`。

## 型別、長度、邊界與依據

- `enum team_filter` 的使用處都是 4 byte 參數：`fd2_compute_aoe_targets` 第 6 個參數以 `CMP dword ptr [ESP+0x2C],imm`（0x14992、0x149A1、0x149B0、0x149C0）比較，`fd2_scan_chars_within_manhattan_range` 第 5 個參數在 0x14753 以 dword 載入 ESI 後比較（0x147BC、0x147C8、0x147D5、0x147E3）；只有相等比較（JZ／JNZ），號性無從區分，維持 src/ 現在的 `uint32`（compute）與 `int`（scan），加 `/* enum team_filter */`。值域 0～3；其他值（道具表中沒有使用效果的道具存 5）不符合任何單位。存放篩選值的表欄位 `item_effect.target_side`、`player_target_side`、`spell_effect.target_side` 是 1 byte（0x1534B、0x15A91、0x1BD24、0x1BD76 以 MOVZX byte 讀取），同一個 enum 不能註明在兩種寬度上；本單位選擇註明在參數上，因為 0、1、2、3 的意義是在參數的 dword 比較（0x14992-0x149C0、0x147BC-0x147E3）中定義的，候選的呼叫點立即數也都是 4 byte 的推入值，表欄位只是原樣搬運這個值。
- `RANGE_CODE_STRAIGHT_BASE`：0x14834 的比較是有號（JGE），`uint32` 參數 `range_code` 要轉成 `int` 才是有號比較，src/ 寫成 `(int)range_code < (int)RANGE_CODE_STRAIGHT_BASE`；與有號數比較時常數的 `(int)` 不影響指令（`src_conventions.md`「enum 常數在三種用法要寫成 `(int)常數`」）。0x148C9 的減法寫成 `range_code -= RANGE_CODE_STRAIGHT_BASE`。
- `AI_SCORE_SPELL_BUFF_TARGET`、`AI_SCORE_SPELL_AILMENT_TARGET`：`PUSH imm8` 當 `int weight` 參數，只參與加法，值不變。
- `tile_pos`：2 byte，`#pragma pack(1)` 下 x 在 +0、y 在 +1（0x14B62、0x14B67），大小 2（0x14B6A）。
- 本單位沒有全域，「## 全域型別」一節省略。

## 後續事項

- 454：核對 0x147BC-0x147F3。成立：0x147DE `CMP EAX,0x1` 與 0x147F0 `CMP EAX,0x2` 比的是 `runtime_char` +0x06 `team`，是 `TEAM_NPC`、`TEAM_PLAYER`；這兩筆（I:000147de:1、I:000147f0:1）不在本單位的候選中，是 rest_battle_btl_aitg 的候選，交給它（見「## 交出的事項」）。隊伍篩選值 0～3（0x147BC 的 TEST 與 0x147C8、0x147D5、0x147E3 的比較）由本單位定為 `enum team_filter`，與 `fd2_compute_aoe_targets` 0x14992-0x149C0 是同一個 enum。

已 commit 的設計紀錄中交給本單位的事項有四項，逐項讀 asm 核對：

- object2_00053a5d.md「## 交出的事項」第 5 項（`battle_tile.flags` 的 0x40、0x80；0x146A1、0x146CD、0x4E39A、0x4E3A2-0x4E3A6、0x4E3B6）：成立，但與本單位候選無關。0x14689-0x1469E 以「(y × [0x53AC1] + x) × 4 + [0x53A51] + 6」算出格的旗標 byte，0x146A1 `OR byte ptr [EAX],0x40` 標角色所在的中心格；0x14642、0x14653、0x1466A、0x14681 對上下左右四個鄰格呼叫 0x146A7，該函式以同樣算法在 0x146CD `OR byte ptr [EAX],0x80` 標鄰格。讀取端 0x4E397 `MOV AL,[EBX-0x1]` 後 0x4E39A `TEST AL,0x40`／0x4E39C `JNZ 0x4E1A4`（拒絕進入），0x4E3A2 `TEST AL,0x80`／0x4E3A4 `JZ`／0x4E3A6 `XOR CL,CL`（剩餘步數歸 0，可到達但不再擴展），0x4E3B6 `TEST AL,0x40`／`JZ` 不成立時把座標寫進 0x60073 指向的緩衝區並設 0x60078 = 1（搜尋到有角色的格）。所以 0x40 是「格上有角色」、0x80 是「與角色相鄰，進入後停止移動」，與 object2_00053a5d.md 的說法一致。本單位的 23 筆候選都不是這兩個旗標：I:000146a1:1、I:000146cd:1 是 rest_battle_btl_aitg 的候選，I:0004e39a:1、I:0004e3a2:1 等讀取端是 rest_util_pathfnd 的候選，由它們依此命名；本單位不新增旗標名稱，不改紀錄。

- spell_effect.md「## 交出的事項」第 2 項（1）（0x14834、0x148C9）：成立。0x14829 從第 4 個參數載入 EBX，0x14834 `CMP EBX,0x10`／0x14837 `JGE` 分出洪水填充與十字兩支，0x148C9 `SUB EBX,0x10` 得十字半長；法術選單在 0x1D378 推入的範圍引數就是 `spell_effect.area`（src/spell/spellsel.c 第 435 行），所以 0x10 就是 `spell_effect.cast_range`／`area` 這種範圍代碼的基底，已命名為 `RANGE_CODE_STRAIGHT_BASE`（「## 設計」第 2 項）。table.h 的註解改成引用常數名：`spell_effect` 段首「below 0x10 … 0x10 and above … (code - 0x10)」三處與 `item_effect.cast_range` 欄位註解的兩處 0x10 都由本單位換成 `RANGE_CODE_STRAIGHT_BASE`（「## 套用」第 11 步；Ghidra 的欄位註解列在「### 手動」）。
- spell_effect.md「## 交出的事項」第 2 項（2）（0x14992-0x149D2）：成立。0x14992-0x149C0 依序以 dword 與 0、1、2、3 比較的第 6 個參數，就是 AI 在 0x1534B（`MOVZX EDI,byte ptr [EAX+0x6]`）、0x15A91（`MOVZX EAX,byte ptr [ESI+0x6]`）讀出 `spell_effect.target_side` 後推入的值（0x15A95 `PUSH EAX`），所以這個欄位存的就是 `enum team_filter` 的值（表中 0、1、3）。但欄位是 1 byte（MOVZX byte 讀取），本單位把 enum 註明在 4 byte 參數上，同一個 enum 不能註明在兩種寬度上，所以 `spell_effect.target_side` 不加 `/* enum team_filter */`，與 spell_effect.md 的決定一致；欄位註解已以文字列出 0、1、3 的意義，不改。
- item_effect.md「## 交出的事項」給 params_battle_btl_aitg 的一項（0x150CC、0x150D3、0x1514A、0x151E7、0x15735、0x15795、0x1579C）：成立。道具的 `cast_range` 是 `fd2_get_item_effect_entry` 回傳指標 +0x10（`item_effect` +0x10）：0x150C2 `MOV AL,[ESI+0x10]` 存進 [ESP+0x20] 後 0x150CC `CMP EAX,0xf`／`JLE`、0x150D3 `SUB EAX,0x10` 推給直線掃描；0x1514A `CMP EAX,0x10`／`JGE` 比的是同一個暫存 byte；0x151E7 `SUB byte ptr [ESP+0x20],0x10` 減的也是它；0x1572F `MOV DL,[EAX+0x10]` 後 0x15735 `CMP EAX,0xf`；0x1578F `MOV DL,[ESI+0x10]` 後 0x15795 `CMP EBP,0xf`、0x1579C `SUB EBP,0x10`。`> 0xF` 即 `>= 0x10`，七處都是同一個範圍代碼基底 `RANGE_CODE_STRAIGHT_BASE`。這七筆不是本單位的候選，屬於 rest_battle_btl_ai（0x150CC～0x151E7）與 rest_battle_btl_aisc（0x15735～0x1579C），本單位已在「## 交出的事項」第 2 項交給它們沿用。`item_effect.target_side`（+17，0x150A2、0x150B5、0x1578B 以 `MOVZX byte ptr [..+0x11]` 讀）與 `player_target_side`（+21，0x1BD24、0x1BD76 `MOVZX EAX,byte ptr [ESI+0x15]` 後原樣 `PUSH EAX` 當第 6 個參數）存的也是 `enum team_filter` 的值（表中 0、1，另有不合法的 5）；同樣因為 1 byte 與 4 byte 的寬度衝突，這兩個欄位不加 `/* enum team_filter */`，table.h 段首已以文字說明 0、1 與 5，不改。

## 重大翻案

- src/battle/btl_aitg.c `fd2_tally_chars_with_zero_at_field` 標頭說法術 0x1A、0x1B 是「summon a／summon b」（召喚），其實是毒擊術與麻庳術：`fd2_score_spell_candidate` 在 0x15D71、0x15D7E 比較法術編號 0x1A、0x1B 後，傳入的欄位是 +0x25（中毒）與 +0x26（麻痺）的狀態回合（0x15D7A、0x15D87），分數只給還沒中毒、還沒麻痺的目標。

## 交出的事項

- 給 rest_battle_btl_aitg：I:000147de:1（0x147DE `CMP EAX,0x1`）與 I:000147f0:1（0x147F0 `CMP EAX,0x2`）是 `team` 值 `TEAM_NPC`、`TEAM_PLAYER`；src/battle/btl_aitg.c `fd2_scan_chars_within_manhattan_range` 第 197、198 行的 `team == 1`、`team == 2` 改寫成這兩個常數（本單位只改同兩行的 `team_filter == 2`、`team_filter == 3`，見「## 套用」）。
- 給 rest_battle_btl_ai、rest_battle_btl_aisc、rest_spell_spellsel：範圍代碼的直線基底 0x10 已由本單位定為 `RANGE_CODE_STRAIGHT_BASE`（common.h `enum range_code`，定義的整段見「## 套用」第 1 步）。這些單位的候選 I:000150cc:1、I:000150d3:1、I:0001514a:1、I:000151e7:1（`fd2_execute_ai_item_use`，0x150CC-0x150D3、0x1514A、0x151E7）、I:00015735:1、I:00015795:1、I:0001579c:1（`fd2_ai_score_item_use`，0x15735、0x15795-0x1579C）、I:0001d33f:1（`fd2_spell_selection_menu_main`，0x1D33F）是同一個基底（`CMP ...,0xf`／`JLE` 即「代碼 < 0x10」），請沿用；寫法若要用到這個常數而本單位尚未 commit，把它列為前置單位，或照第 1 步的條件插入同一段。
- 給 rest_battle_btl_aisc：`fd2_score_spell_candidate` 其他的每目標分數（I:00015baf:1 的 8、I:00015c17:1 的 0x18、I:00015c41:1 的 3、I:00015ca6:1 的 8、I:00015cf4:1、I:00015d2b:1、I:00015d6c:1 的 6；0x15BAF-0x15D6C）與本單位加進 `enum ai_action_score` 的兩個成員是同一套分數，建議也加進這個 enum，插入方式同「## 套用」第 3 步（插在 `AI_SCORE_PHYSICAL_KO` 那一行之前）。src/battle/btl_aisc.c 第 290、291、389、390 行與 btl_aitg.c 第 502 行以 `i * 2` 讀格座標緩衝區，可改用本單位的 `tile_pos`（那些乘數紀錄不在本單位）。
- 給 params_input_input：`fd2_wait_for_action_target_input`（0x115B6）的第 1 個參數（0x115C7 從 [ESP+0x28] 載入 EDI）在 0x1174C `PUSH EDI` 原樣轉傳成 `fd2_scan_chars_within_manhattan_range` 的第 5 個參數；值 6、5、4 先在 0x11637、0x11719、0x11747 分走，只有 0～3 到達 0x147BC-0x147F3 的隊伍篩選比較。依編排者定案：候選 I:00018f74:0（`fd2_player_inline_action_menu_dispatch` 0x18F74 `PUSH 0x0`）寫成 `TEAM_FILTER_ENEMY`、I:0001bed9:0（`fd2_item_command_menu_dispatch` 0x1BED9 `PUSH 0x3`）寫成 `TEAM_FILTER_PLAYER`；params_input_input 的紀錄寫出與本紀錄「## 套用」第 1 步的 `enum team_filter` 段逐字相同的整段（從 `/* Team filter taken by` 到 `};`，不含另一段 `enum range_code`；錨點與條件相同：沒有才插入、已有就確認逐字相同）。4～6 的模式名稱（含同一個參數的 I:00011747:1，值 4）由 params_input_input 依 asm 自行命名，不併進 `enum team_filter`。
- 給編排者（紀錄用，不需動作）：`item_effect.target_side`、`item_effect.player_target_side`、`spell_effect.target_side` 存的值就是 `enum team_filter`（0x1BD24、0x1BD76 原樣推成 `fd2_compute_aoe_targets` 第 6 個參數；0x150B5、0x1578B、0x1534B、0x15A91 在行動方非敵方時原樣使用），但這三個欄位是 1 byte（MOVZX byte 讀取），本單位把 enum 註明在 4 byte 參數上，ghidra_apply 依註明處的寬度決定 enum 大小，同一個 enum 不能有兩種寬度，所以這三個欄位不加 `/* enum team_filter */`（與 spell_effect.md、item_effect.md 的決定一致）。

## 套用

src/ 的修改只是新增 enum、enum 成員與一個 struct，並把字面值換成值相同的常數、加 `/* enum team_filter */` 註解，預期 FD2.EXE 逐 byte 不變（`apply.py gate` 應為 identical）；任何一項使 FD2.EXE 改變時，還原那一項並回報 blocked，不自行改寫。行號以本紀錄寫成時的 HEAD 為準，已移動時以引號中的原文定位；同一行的其他文字若已被別的單位改寫，只替換本項指名的那個值。

1. `src/include/common.h`：下面兩段各自獨立處理（兩段可能分別由不同單位先插入）。每一段在檔中還沒有時就插在 `/* inventory_slot.flags bits. The game stores the byte whole: SLOT_EMPTY,` 那一行之前（段後空一行）；已有就確認逐字相同後跳過，不同就停下回報 blocked。先處理 `enum team_filter` 段，再處理 `enum range_code` 段。

   `enum team_filter` 段（params_input_input 也寫出逐字相同的這一段）：

```c
/* Team filter taken by fd2_compute_aoe_targets (6th argument) and
 * fd2_scan_chars_within_manhattan_range (5th argument): which units count,
 * by runtime_char.team. Any other value (an item without a use effect stores
 * 5) matches no unit. The AI inverts an item's or spell's target_side for an
 * enemy actor: TEAM_FILTER_ENEMY becomes TEAM_FILTER_NOT_ENEMY, any other
 * value TEAM_FILTER_ENEMY. fd2_scan_chars_along_line_with_team_filter takes a
 * different, two-valued filter. */
enum team_filter {
    TEAM_FILTER_ENEMY     = 0, /* team == TEAM_ENEMY */
    TEAM_FILTER_NOT_ENEMY = 1, /* team != TEAM_ENEMY: NPC allies and the player's units */
    TEAM_FILTER_NPC       = 2, /* team == TEAM_NPC */
    TEAM_FILTER_PLAYER    = 3  /* team == TEAM_PLAYER */
};
```

   `enum range_code` 段：

```c
/* Range code: the reach value held in the cast_range and area fields of
 * item_effect and spell_effect, the 4th argument of fd2_compute_aoe_targets.
 * A code below RANGE_CODE_STRAIGHT_BASE is a flood-fill step limit; a code at
 * or above it reaches (code - RANGE_CODE_STRAIGHT_BASE) tiles in straight
 * lines: fd2_compute_aoe_targets marks the centre row and column to that
 * half-length, and the AI line scans walk that many steps. */
enum range_code {
    RANGE_CODE_STRAIGHT_BASE = 0x10
};
```

2. `src/include/battle.h`：檔中還沒有下面這一段就插在 `/* ---- globals ---- */` 那一行之前（段後空一行）；已有就確認逐字相同後跳過，不同就停下回報 blocked：

```c
#pragma pack(1)

/* One entry of the tile position buffers that
 * fd2_collect_unmarked_tile_positions fills, one per tile the range fill left
 * marked. */
typedef struct {
    uint8 x;    /* +0  tile x */
    uint8 y;    /* +1  tile y */
} tile_pos;

ASSERT_OFFSET(tile_pos, x, 0);
ASSERT_OFFSET(tile_pos, y, 1);
ASSERT_SIZE(tile_pos, 2);

#pragma pack()
```

3. `src/include/battle.h` 的 `enum ai_action_score`：檔中還沒有這兩行就插在 `    AI_SCORE_PHYSICAL_KO      = 0x12  /* physical attack: estimated damage defeats the target */` 那一行之前；已有就確認逐字相同後跳過，不同就停下回報 blocked（該行本身不改）：

```c
    AI_SCORE_SPELL_BUFF_TARGET    = 3,    /* buff spell (魔刃術, 魔鎧術, 風行術): each target without that buff */
    AI_SCORE_SPELL_AILMENT_TARGET = 4,    /* 毒擊術 / 麻庳術: each target not yet poisoned / paralysed */
```

4. `src/include/battle.h` 的原型（第 214～216 行）：
   - `    uint32 range, uint32 aoe_r, uint32 team_f);` 改成 `    uint32 range, uint32 aoe_r, uint32 /* enum team_filter */ team_filter);`
   - `int fd2_scan_chars_within_manhattan_range(uint32 x, uint32 y, uint32 range, uint32 flag, int mode);` 中的 `int mode);` 改成 `int /* enum team_filter */ team_filter);`
5. `src/battle/btl_aitg.c`：
   - `fd2_tally_chars_with_zero_at_field` 標頭第 17～19 行，把
     ```
      * to score status-effect spells (17..19), summon a (0x1A) and summon b
      * (0x1B): a clear status byte means the effect is not yet applied, so
      * that target is worth scoring.
     ```
     改成
     ```
      * to score the buff spells 0x11..0x13 (魔刃術, 魔鎧術, 風行術; weight
      * AI_SCORE_SPELL_BUFF_TARGET), 毒擊術 (0x1A) and 麻庳術 (0x1B) (weight
      * AI_SCORE_SPELL_AILMENT_TARGET): a clear status byte means the effect
      * is not yet applied, so that target is worth scoring.
     ```
   - 第 108 行 `                out_buf += 2;` 改成 `                out_buf += sizeof(tile_pos);`（0x14B6A）。
   - 第 173 行 `                                          uint32 out_buf, int team_filter)` 改成 `                                          uint32 out_buf, int /* enum team_filter */ team_filter)`。
   - 第 195～198 行（`fd2_scan_chars_within_manhattan_range`）只換 `team_filter == N`：`team_filter == 0 && team == 0` 的 `team_filter == 0` 改成 `team_filter == TEAM_FILTER_ENEMY`；`team_filter == 1` 改成 `team_filter == TEAM_FILTER_NOT_ENEMY`；`team_filter == 2` 改成 `team_filter == TEAM_FILTER_NPC`；`team_filter == 3` 改成 `team_filter == TEAM_FILTER_PLAYER`（0x147BC、0x147C8、0x147D5、0x147E3）。同兩行的 `team == 1`、`team == 2` 不動（交給 rest_battle_btl_aitg）。第 276、277 行（`fd2_scan_chars_along_line_with_team_filter`）的 `team_filter == 0`／`!= 0` 不動。
   - 第 569 行 `                             uint32 aoe_radius, uint32 team_filter)` 改成 `                             uint32 aoe_radius, uint32 /* enum team_filter */ team_filter)`。
   - 第 586 行 `    if ((int)spell_range < 0x10) {` 改成 `    if ((int)spell_range < (int)RANGE_CODE_STRAIGHT_BASE) {`（0x14834）。
   - 第 609 行 `        extent = spell_range - 0x10;` 改成 `        extent = spell_range - RANGE_CODE_STRAIGHT_BASE;`（0x148C9）。
   - 第 644～647 行（`fd2_compute_aoe_targets`）同樣只換 `team_filter == N`：0 → `TEAM_FILTER_ENEMY`、1 → `TEAM_FILTER_NOT_ENEMY`、2 → `TEAM_FILTER_NPC`、3 → `TEAM_FILTER_PLAYER`（0x14992、0x149A1、0x149B0、0x149C0）。
6. `src/battle/btl_ai.c`：
   - `fd2_execute_ai_offensive_spell` 第 258 行 `        aoe_flag = (pSpell->target_side == 0) ? 1 : 0;` 中的 `== 0) ? 1 : 0;` 改成 `== TEAM_FILTER_ENEMY) ? TEAM_FILTER_NOT_ENEMY : TEAM_FILTER_ENEMY;`（0x15340、0x15347）。
   - `fd2_execute_ai_item_use` 第 349 行 `        tmp_u = (pItem[0x11] == 0) ? 1 : 0;` 中的 `== 0) ? 1 : 0;` 改成 `== TEAM_FILTER_ENEMY) ? TEAM_FILTER_NOT_ENEMY : TEAM_FILTER_ENEMY;`（0x150AA、0x150B1）。
7. `src/battle/btl_aisc.c`：
   - `fd2_score_spell_candidate` 第 82 行結尾的 `), 3);` 改成 `), AI_SCORE_SPELL_BUFF_TARGET);`（0x15CB7；同一行的 `- 0x11` 不動）。
   - 第 114 行 `status_turns[STATUS_POISON]), 4);` 改成 `status_turns[STATUS_POISON]), AI_SCORE_SPELL_AILMENT_TARGET);`（0x15D78）。
   - 第 117 行 `status_turns[STATUS_PARALYSIS]), 4);` 改成 `status_turns[STATUS_PARALYSIS]), AI_SCORE_SPELL_AILMENT_TARGET);`（0x15D85）。
   - `fd2_ai_score_offensive_spell` 第 294 行 `                aoe_arg = (pSpell->target_side == 0) ? 1 : 0;` 中的 `== 0) ? 1 : 0;` 改成 `== TEAM_FILTER_ENEMY) ? TEAM_FILTER_NOT_ENEMY : TEAM_FILTER_ENEMY;`（0x15B57）。
   - `fd2_ai_score_item_use` 第 382 行 `            (uint32)(range_class > 0x0F), 0);` 的最後一個 `0` 改成 `TEAM_FILTER_ENEMY`，即 `            (uint32)(range_class > 0x0F), TEAM_FILTER_ENEMY);`（0x15746；`0x0F` 不動）。
   - 第 393 行 `                aoe_arg = (pItem[0x11] == 0) ? 1 : 0;` 中的 `== 0) ? 1 : 0;` 改成 `== TEAM_FILTER_ENEMY) ? TEAM_FILTER_NOT_ENEMY : TEAM_FILTER_ENEMY;`（0x15860）。第 392 行的 `if (ctx_flag == 0) {` 不動（params_battle_btl_aisc 的範圍）。
8. `src/spell/spellsel.c` `fd2_spell_selection_menu_main` 第 435 行 `            (uint32)target_buf, (uint32)pSpell->area, 0, 0);` 的最後一個 `0` 改成 `TEAM_FILTER_ENEMY`（0x1D378）。
9. `src/ui_menu/menu.c` `fd2_player_inline_action_menu_dispatch`：
   - 第 529 行 `                weapon_aoe_x, 0) == 0) {` 改成 `                weapon_aoe_x, TEAM_FILTER_ENEMY) == 0) {`（0x18E13；`== 0` 是回傳值的比較，不動）。
   - 第 569 行 `            weapon_aoe_x, 0);` 改成 `            weapon_aoe_x, TEAM_FILTER_ENEMY);`（0x18F4D）。
10. `src/ui_menu/status.c` `fd2_item_command_menu_dispatch`：
    - 第 688 行 `            data_fd2_battle_cursor_world_y, 0, 1, 1, 3) == 0) {` 的引數 `3` 改成 `TEAM_FILTER_PLAYER`，即 `..., 0, 1, 1, TEAM_FILTER_PLAYER) == 0) {`（0x1BC28）。
    - 第 789 行 `                data_fd2_battle_cursor_world_y, give_buf, 1, 1, 3),` 的引數 `3` 改成 `TEAM_FILTER_PLAYER`（0x1BEBC）。
11. `src/include/table.h`（只換 0x10，其他文字不動；註解不需 include common.h）：
    - `spell_effect` 段首註解的兩行
      ```
       * as its 4th argument: below 0x10 a flood-fill step limit, 0x10 and above a
       * cross (centre row and centre column) of half-length (code - 0x10).
      ```
      改成
      ```
       * as its 4th argument: below RANGE_CODE_STRAIGHT_BASE a flood-fill step
       * limit, RANGE_CODE_STRAIGHT_BASE and above a cross (centre row and centre
       * column) of half-length (code - RANGE_CODE_STRAIGHT_BASE).
      ```
      （0x14834、0x148C9）。
    - `item_effect` 的 `cast_range` 欄位註解中的 `(code - 0x10) steps for a code of 0x10 and above */` 改成 `(code - RANGE_CODE_STRAIGHT_BASE) steps for a code of RANGE_CODE_STRAIGHT_BASE and above */`（0x150CC-0x150D3、0x15795-0x1579C）。
    - `item_effect.target_side`、`item_effect.player_target_side`、`spell_effect.target_side` 不加 `/* enum team_filter */`（1 byte 欄位與 4 byte 參數的寬度衝突，見「## 後續事項」）。
12. tests/ 沒有引用要改的識別字；不改。函式標頭除第 5 步的 `fd2_tally_chars_with_zero_at_field` 外不動（該函式的 Ghidra plate 目前本來就與 src/ 標頭不同，不在本單位對齊）。

### 手動

- Ghidra `fd2_compute_aoe_targets`（0x14818）：第 6 個參數（ordinal 5，Stack[0x18]，現名 `pOut_ids`）改名為 `team_filter`。
- Ghidra `fd2_scan_chars_within_manhattan_range`（0x14742）：第 5 個參數（ordinal 4，Stack[0x14]，現名 `center_y`）改名為 `team_filter`。
- Ghidra `/fd2/table/item_effect` 的 `cast_range` 欄位（+16）：欄位註解設成「## 套用」第 11 步改寫後 src/include/table.h 該欄位的註解全文（`/* */` 內的文字）。

## Ghidra 標籤

| 位址 | 標籤 | 處置 | src/ 寫法 | 依據 |
| --- | --- | --- | --- | --- |

## 決定

| 位置 | 值 | 筆數 | src/ 寫法 | 依據 | 說明 |
| --- | --- | --- | --- | --- | --- |
| param:fd2_compute_aoe_targets#5 | 0x0 | 5 | TEAM_FILTER_ENEMY | 00014992-0001499f, 00015746, 0001575a, 00018e13, 00018e25, 00018f4d, 00018f6a, 0001d378, 0001d38e | 隊伍篩選值 0：只收 `team` 為 `TEAM_ENEMY` 的單位 |
| param:fd2_compute_aoe_targets#5 | 0x1 | 5 | TEAM_FILTER_NOT_ENEMY | 000149a1-000149ae, 000150aa, 000150fb, 00015340, 00015368, 000157bf, 00015860, 00015a95, 00015b57 | 隊伍篩選值 1：收 `team` 不是 `TEAM_ENEMY` 的單位；AI 在行動方為敵方時把 `target_side` 0 反轉成這個值 |
| param:fd2_compute_aoe_targets#5 | 0x3 | 3 | TEAM_FILTER_PLAYER | 000149c0-000149d2, 0001bc28, 0001bc3c, 0001bebc, 0001becf | 隊伍篩選值 3：只收 `team` 為 `TEAM_PLAYER` 的單位 |
| param:fd2_compute_aoe_targets#3 | 0x10 | 2 | RANGE_CODE_STRAIGHT_BASE | 00014834, 00014837, 000148c7, 000148c9, 000148e6, 00014920 | 範圍代碼的直線基底：小於它是洪水填充步數，否則減去它得十字半長 |
| param:fd2_tally_chars_with_zero_at_field#3 | 0x4 | 2 | AI_SCORE_SPELL_AILMENT_TARGET | 00015d71, 00015d78, 00015d7e, 00015d85, 00015d89 | 毒擊術、麻庳術對每個尚未中毒／麻痺的目標所加的分數 |
| local:fd2_collect_unmarked_tile_positions:out_buf\|param:fd2_collect_unmarked_tile_positions#0 | 0x2 | 1 | sizeof(tile_pos) | 00014b62, 00014b67, 00014b6a | 格座標緩衝區每項 2 byte（x、y） |
| param:fd2_compute_aoe_targets#5 | 0x2 | 1 | TEAM_FILTER_NPC | 000149b0-000149be | 隊伍篩選值 2：只收 `team` 為 `TEAM_NPC` 的單位 |
| param:fd2_scan_chars_within_manhattan_range#4 | 0x1 | 1 | TEAM_FILTER_NOT_ENEMY | 000147c8-000147d3 | 與 fd2_compute_aoe_targets 同一種隊伍篩選值 1 |
| param:fd2_scan_chars_within_manhattan_range#4 | 0x2 | 1 | TEAM_FILTER_NPC | 000147d5-000147e1 | 與 fd2_compute_aoe_targets 同一種隊伍篩選值 2 |
| param:fd2_scan_chars_within_manhattan_range#4 | 0x3 | 1 | TEAM_FILTER_PLAYER | 000147e3-000147f3 | 與 fd2_compute_aoe_targets 同一種隊伍篩選值 3 |
| param:fd2_tally_chars_with_zero_at_field#3 | 0x3 | 1 | AI_SCORE_SPELL_BUFF_TARGET | 00015c21, 00015cb0, 00015cb7, 00015cb9-00015cc0 | 增益法術 0x11～0x13 對每個尚未有該增益的目標所加的分數 |

## 個別決定

| key | src/ 寫法 | 說明 |
| --- | --- | --- |

## 紀錄對應

| key | src/ 寫法 | 說明 |
| --- | --- | --- |
| I:000147c8:1 | TEAM_FILTER_NOT_ENEMY | 與 fd2_compute_aoe_targets 同一種隊伍篩選值 1 |
| I:000147d5:1 | TEAM_FILTER_NPC | 與 fd2_compute_aoe_targets 同一種隊伍篩選值 2 |
| I:000147e3:1 | TEAM_FILTER_PLAYER | 與 fd2_compute_aoe_targets 同一種隊伍篩選值 3 |
| I:00014834:1 | RANGE_CODE_STRAIGHT_BASE | 範圍代碼的直線基底：小於它是洪水填充步數，否則減去它得十字半長 |
| I:000148c9:1 | RANGE_CODE_STRAIGHT_BASE | 範圍代碼的直線基底：小於它是洪水填充步數，否則減去它得十字半長 |
| I:00014992:1 | TEAM_FILTER_ENEMY | 隊伍篩選值 0：只收 `team` 為 `TEAM_ENEMY` 的單位 |
| I:000149a1:1 | TEAM_FILTER_NOT_ENEMY | 隊伍篩選值 1：收 `team` 不是 `TEAM_ENEMY` 的單位；AI 在行動方為敵方時把 `target_side` 0 反轉成這個值 |
| I:000149b0:1 | TEAM_FILTER_NPC | 隊伍篩選值 2：只收 `team` 為 `TEAM_NPC` 的單位 |
| I:000149c0:1 | TEAM_FILTER_PLAYER | 隊伍篩選值 3：只收 `team` 為 `TEAM_PLAYER` 的單位 |
| I:00014b6a:1 | sizeof(tile_pos) | 格座標緩衝區每項 2 byte（x、y） |
| I:000150aa:1 | TEAM_FILTER_NOT_ENEMY | 隊伍篩選值 1：收 `team` 不是 `TEAM_ENEMY` 的單位；AI 在行動方為敵方時把 `target_side` 0 反轉成這個值 |
| I:00015340:1 | TEAM_FILTER_NOT_ENEMY | 隊伍篩選值 1：收 `team` 不是 `TEAM_ENEMY` 的單位；AI 在行動方為敵方時把 `target_side` 0 反轉成這個值 |
| I:00015746:0 | TEAM_FILTER_ENEMY | 隊伍篩選值 0：只收 `team` 為 `TEAM_ENEMY` 的單位 |
| I:00015860:1 | TEAM_FILTER_NOT_ENEMY | 隊伍篩選值 1：收 `team` 不是 `TEAM_ENEMY` 的單位；AI 在行動方為敵方時把 `target_side` 0 反轉成這個值 |
| I:00015b57:1 | TEAM_FILTER_NOT_ENEMY | 隊伍篩選值 1：收 `team` 不是 `TEAM_ENEMY` 的單位；AI 在行動方為敵方時把 `target_side` 0 反轉成這個值 |
| I:00015cb7:0 | AI_SCORE_SPELL_BUFF_TARGET | 增益法術 0x11～0x13 對每個尚未有該增益的目標所加的分數 |
| I:00015d78:0 | AI_SCORE_SPELL_AILMENT_TARGET | 毒擊術、麻庳術對每個尚未中毒／麻痺的目標所加的分數 |
| I:00015d85:0 | AI_SCORE_SPELL_AILMENT_TARGET | 毒擊術、麻庳術對每個尚未中毒／麻痺的目標所加的分數 |
| I:00018e13:0 | TEAM_FILTER_ENEMY | 隊伍篩選值 0：只收 `team` 為 `TEAM_ENEMY` 的單位 |
| I:00018f4d:0 | TEAM_FILTER_ENEMY | 隊伍篩選值 0：只收 `team` 為 `TEAM_ENEMY` 的單位 |
| I:0001bc28:0 | TEAM_FILTER_PLAYER | 隊伍篩選值 3：只收 `team` 為 `TEAM_PLAYER` 的單位 |
| I:0001bebc:0 | TEAM_FILTER_PLAYER | 隊伍篩選值 3：只收 `team` 為 `TEAM_PLAYER` 的單位 |
| I:0001d378:0 | TEAM_FILTER_ENEMY | 隊伍篩選值 0：只收 `team` 為 `TEAM_ENEMY` 的單位 |
