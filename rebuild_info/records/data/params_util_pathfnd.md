# params_util_pathfnd
判斷者：agent-design
審核者：agent-review
審核結果：通過

## 設計

本單位的 7 筆必要候選都是 `fd2_pathfind_to_destination`（0x4E1A6）呼叫點推入的立即數，分成兩種參數：

1. **第 8 個參數（鄰格步驟模式）的 0、1、2，共 5 筆：沿用 HEAD 中 `src/include/util.h` 已有的 `enum pathfind_mode`（object3_00060000 定義並已審核通過），不另取名稱。** callee 在 0x4E1E3 `MOV EAX,[EBP+0x24]`、0x4E1E6 `MOV [0x6017A],AL` 把這個參數的低 byte 存進 `data_fd2_battle_pathfind_mode_flags`，該全域已註明 `/* enum pathfind_mode */`，只做相等比較（0x4E35B 與 1、0x4E385 與 2）。各呼叫點（引數由右往左推入，第 8 個參數是緊接在 `[0x53A69]`、`[0x53A51]` 兩個 dword 之後推入的那一個）：
   - 0x14C22 `PUSH 0x0`（fd2_ai_walk_to_target_tile 第一次直接尋路，可用步數是角色的剩餘移動力）、0x14E81 `PUSH 0x0`（同函式最後走向選定格的尋路）、0x189D9 `PUSH 0x0`（fd2_player_action_menu_loop 玩家移動）：`PATHFIND_MODE_PATH`。
   - 0x14C67 `PUSH 0x1`（fd2_ai_walk_to_target_tile 第一次回傳 0xFF 後的長距離重試，0x14C42 `CMP EAX,0xff`／0x14C47 JNZ）：`PATHFIND_MODE_PATH_TIEBREAK`。
   - 0x1419D `PUSH 0x2`（fd2_ai_seek_optimal_position，目的地引數是 0x1419F、0x141A1 的兩個 0，輸出緩衝區是 0x141A3 `LEA EAX,[ESP+0x18]` 的 2 byte 區域變數 `dst_xy`，0x141E2、0x141E7 讀回 x、y）：`PATHFIND_MODE_LOCATE`。
   參數本身不加 `/* enum pathfind_mode */`：這個 enum 已以 1 byte 註明在全域 0x6017A，`md` 參數是 4 byte（0x4E1E3 以 dword 讀出），同一個 enum 不能有兩種寬度（與 object3_00060000 交給本單位的指示相同）。

2. **第 4 個參數（可用步數）的 0x1C，共 2 筆：新增 `enum ai_pathfind_budget` 的 `AI_PATHFIND_EXTENDED_STEPS = 0x1C`，放在 `src/include/battle.h`。** callee 在 0x4E1C3 `MOV EAX,[EBP+0x14]`、0x4E1C6 `MOV [0x60070],AL` 把它存成步數上限，0x4E24C-0x4E258 寫進起點格的 `range_mark` 當起始殘餘步數。兩個呼叫點都在 AI（`src/battle/btl_aitg.c`），都以這個固定值取代角色本身的剩餘移動力：
   - 0x141A8 `PUSH 0x1c`：fd2_ai_seek_optimal_position 以模式 2 在 28 步內搜尋一個格旗標 0x40 的格（`fd2_paint_threat_overlay_for_team` 在 0x14189 剛標過的角色所在格），找到就在 0x14215 呼叫 fd2_ai_walk_to_target_tile 往該格走。
   - 0x14C72 `PUSH 0x1c`：fd2_ai_walk_to_target_tile 以角色剩餘移動力（0x14C2D 推入的區域變數）尋路失敗後，以 28 步重試，再沿得到的路徑找最遠的可停格當新目標（0x14C85-0x14C8E 以後）。
   兩處的值相同、用途相同（AI 讓尋路看得比自己的移動力遠），所以用同一個常數。它是 AI 的決策參數，不是尋路模組的性質（尋路函式對步數上限沒有任何特殊處理），所以放在 AI 所屬的 `battle.h`，不放 `util.h`。
   推論（沒有 asm 證據）：28 這個值可能是配合固定大小的緩衝區選的。方向路徑搜尋每深一層在 256 byte 的 `data_fd2_battle_pathfind_step_stack` 推入 8 byte 框架（0x4E27E-0x4E288），沒有深度檢查，深度只受殘餘步數限制；fd2_ai_walk_to_target_tile 的路徑輸出緩衝區是 `malloc(0x20)`。28 步加起點最多 29 層框架（232 byte），在兩者之內。asm 中沒有任何指令把 0x1C 與這兩個大小關聯，所以常數的值不寫成由它們算出的運算式，這個推論也不寫進註解。

## 型別、長度、邊界與依據

- 第 4、8 個參數在 callee 以 dword 讀出、取低 byte 存成 uint8（0x4E1C3/0x4E1C6、0x4E1E3/0x4E1E6）。呼叫端是 `PUSH imm8` 的 4 byte 推入，src/ 原型是 `uint32 ms`、`uint32 md`；enum 常數傳給 uint32 參數，摺成同一個立即數，沒有比較、不涉及號性，不需要轉型。
- `AI_PATHFIND_EXTENDED_STEPS` 只當引數，沒有任何比較；`PATHFIND_MODE_*` 在呼叫端也只當引數。
- `btl_aitg.c` 與 `menu.c` 只 include `fd2.h`，`fd2.h` 已 include `battle.h` 與 `util.h`，不必加 include。
- 本單位沒有全域、沒有 struct，「## 全域型別」一節省略。

## 後續事項

- followups.tsv 沒有任何一則。
- object3_00060000.md「## 交出的事項」給 `params_util_pathfnd` 的一項（0x14C22、0x14E81、0x189D9 寫 `PATHFIND_MODE_PATH`，0x14C67 寫 `PATHFIND_MODE_PATH_TIEBREAK`，0x1419D 寫 `PATHFIND_MODE_LOCATE`，參數不加 enum 註解）：成立並採用。逐點讀過推入的位置（見「## 設計」第 1 部分）與 callee 的存放（0x4E1E3-0x4E1E6），三種值與 enum 成員的定義一致；參數寬度 4 byte 與全域的 1 byte 不同，不加註解。
- 其他已 commit 的設計紀錄的「## 交出的事項」中，沒有其他項目指名本單位、本單位的候選 key 或位址 0x1419D、0x141A8、0x14C22、0x14C67、0x14C72、0x14E81、0x189D9。

## 重大翻案

- src/battle/btl_aitg.c 說 fd2_ai_seek_optimal_position「尋路到分數最高的可到達格，再走一步」，其實它不計任何分數：它以模式 2 在 28 步內找一個有角色的格（格旗標 0x40），找到後呼叫 fd2_ai_walk_to_target_tile 往那一格走（0x14189、0x1419D-0x141B0、0x141E2-0x14215）。

## 交出的事項

- 給第 36 張（逐函式改寫）：`src/battle/btl_aitg.c` fd2_ai_seek_optimal_position 的函式標頭（第 655～673 行，與 Ghidra plate 同文）寫「pathfinds to the highest-scoring reachable tile for the char's movement-cost class, then walks one step there」，與 asm 不符：0x14189 呼叫 `fd2_paint_threat_overlay_for_team`，0x1419D-0x141B0 以 `PATHFIND_MODE_LOCATE`、步數 `AI_PATHFIND_EXTENDED_STEPS`、目的地 (0, 0) 呼叫 fd2_pathfind_to_destination，取回格旗標 0x40 的格的 x、y（0x141E2、0x141E7），與目前位置不同時在 0x14215 呼叫 fd2_ai_walk_to_target_tile 往該格走；過程中沒有任何分數計算。改寫時更正標頭與 plate。依據 0x14189、0x1419D-0x141B0、0x141E2-0x14215、0x4E3B3-0x4E3C6。

## 套用

不依賴任何未 commit 的單位：`enum pathfind_mode` 在 HEAD 的 `src/include/util.h` 已有。檔案都維持 CRLF。

1. `src/include/battle.h`：檔中還沒有下面這一段就插在 `/* ---- globals ---- */` 這一行之前（前面空一行、與該行之間空一行）；已有就確認逐字相同後跳過，不同就停下回報 blocked。
   ```
   /* Step budget the AI passes to fd2_pathfind_to_destination in place of the
    * unit's own remaining movement: fd2_ai_seek_optimal_position searches with it
    * for a tile flagged 0x40 to head for, and fd2_ai_walk_to_target_tile retries
    * with it when the target is out of the unit's own reach. */
   enum ai_pathfind_budget {
       AI_PATHFIND_EXTENDED_STEPS = 0x1C
   };
   ```
2. `src/battle/btl_aitg.c` fd2_ai_walk_to_target_tile：
   - 第 444 行 `        pPathBuf, target_x, target_y, 0,` → `        pPathBuf, target_x, target_y, PATHFIND_MODE_PATH,`。
   - 第 452 行 `            (uint32)pCostTbl, src_x, src_y, 0x1C,` → `            (uint32)pCostTbl, src_x, src_y, AI_PATHFIND_EXTENDED_STEPS,`。
   - 第 453 行 `            pPathBuf, target_x, target_y, 1,` → `            pPathBuf, target_x, target_y, PATHFIND_MODE_PATH_TIEBREAK,`。
   - 第 523 行 `        pPathBuf, best_x, best_y, 0,` → `        pPathBuf, best_x, best_y, PATHFIND_MODE_PATH,`。
3. `src/battle/btl_aitg.c` fd2_ai_seek_optimal_position：
   - 第 704 行 `        (uint32)pMove_cost_table, src_x, src_y, 0x1C,` → `        (uint32)pMove_cost_table, src_x, src_y, AI_PATHFIND_EXTENDED_STEPS,`。
   - 第 705 行 `        (uint32)dst_xy, 0, 0, 2,` → `        (uint32)dst_xy, 0, 0, PATHFIND_MODE_LOCATE,`（前面兩個 0 是目的地 x、y，不屬於本單位，保留）。
   - 函式標頭不動，交第 36 張。
4. `src/ui_menu/menu.c` fd2_player_action_menu_loop 第 395 行 `        data_fd2_battle_cursor_world_x, data_fd2_battle_cursor_world_y, 0,` → `        data_fd2_battle_cursor_world_x, data_fd2_battle_cursor_world_y, PATHFIND_MODE_PATH,`。
5. 以上行號以 HEAD 為準；行號因其他單位先套用而移動時，以引號內的整行文字定位（每一行在檔中都唯一）。
6. 關卡：只把字面值換成同值的 enum 常數並新增一個 enum，預期 identical；FD2.EXE 不變。

### 手動

無

## Ghidra 標籤

| 位址 | 標籤 | 處置 | src/ 寫法 | 依據 |
| --- | --- | --- | --- | --- |

## 決定

| 位置 | 值 | 筆數 | src/ 寫法 | 依據 | 說明 |
| --- | --- | --- | --- | --- | --- |
| param:fd2_pathfind_to_destination#7 | 0x0 | 3 | PATHFIND_MODE_PATH | 00014c22, 00014e81, 000189d9, 0004e1e3-0004e1e6, 0004e35b | 鄰格步驟模式 0（一般路徑搜尋），沿用 object3_00060000 的 enum pathfind_mode |
| param:fd2_pathfind_to_destination#3 | 0x1c | 2 | AI_PATHFIND_EXTENDED_STEPS | 000141a8, 00014c72, 0004e1c3-0004e1c6, 0004e24c-0004e258 | AI 以固定 28 步取代角色剩餘移動力的尋路步數上限 |
| param:fd2_pathfind_to_destination#7 | 0x1 | 1 | PATHFIND_MODE_PATH_TIEBREAK | 00014c67, 00014c42-00014c47, 0004e35b-0004e371 | 長距離重試用的同分決勝模式 |
| param:fd2_pathfind_to_destination#7 | 0x2 | 1 | PATHFIND_MODE_LOCATE | 0001419d, 0004e385-0004e390, 0004e3b3-0004e3c6 | 回報格旗標 0x40 的格座標的模式 |

## 個別決定

| key | src/ 寫法 | 說明 |
| --- | --- | --- |

## 紀錄對應

| key | src/ 寫法 | 說明 |
| --- | --- | --- |
| I:0001419d:0 | PATHFIND_MODE_LOCATE | 回報格旗標 0x40 的格座標的模式 |
| I:000141a8:0 | AI_PATHFIND_EXTENDED_STEPS | AI 以固定 28 步取代角色剩餘移動力的尋路步數上限 |
| I:00014c22:0 | PATHFIND_MODE_PATH | 鄰格步驟模式 0（一般路徑搜尋），沿用 object3_00060000 的 enum pathfind_mode |
| I:00014c67:0 | PATHFIND_MODE_PATH_TIEBREAK | 長距離重試用的同分決勝模式 |
| I:00014c72:0 | AI_PATHFIND_EXTENDED_STEPS | AI 以固定 28 步取代角色剩餘移動力的尋路步數上限 |
| I:00014e81:0 | PATHFIND_MODE_PATH | 鄰格步驟模式 0（一般路徑搜尋），沿用 object3_00060000 的 enum pathfind_mode |
| I:000189d9:0 | PATHFIND_MODE_PATH | 鄰格步驟模式 0（一般路徑搜尋），沿用 object3_00060000 的 enum pathfind_mode |
