# rest_field_chpost
判斷者：agent-design
審核者：agent-review
審核結果：通過

## 設計

本單位是 src/field/chpost.c 各章回合後處理函式中沒有其他單位認領的 6 個立即數：4 個角色槽迴圈的結束界限與 2 個回合門檻。沒有資料項目、沒有 struct，不新增任何型別或常數，6 筆全部保留字面。

1. **第 13 章角色槽迴圈的結束界限 0xC（I:00020781:1，`fd2_chapter_13_post_action`）保留字面。** 0x2077C `XOR EBX,EBX` 起、0x20780 `INC EBX`、0x20781 `CMP EBX,0xc`／0x20784 `JGE 0x2079c`（有號、不含），每圈 0x20786 `LEA EAX,[EBX + 0xf]`、0x20789 `PUSH EAX` 傳給 0x2078A `CALL 0x3453E`（`fd2_check_char_is_dead`）當角色槽索引，所以受檢查的是第 13 章劇情指定的角色槽 0xF～0x1A。0xC 是這段角色槽的個數，不是任何陣列的長度。runtime_char.md 對章節劇情指定的 runtime_char 角色槽編號一律保留字面（「由出場資料順序決定，沒有可重用的名稱」），rest_field_chevt1（已審核通過）對第 5 章的角色槽範圍 7／0x25、第 9 章的 0x22 也保留字面，本單位沿用。
2. **第 20 章三個角色槽迴圈的結束界限 0x2E、0x25、0x44（I:00020976:1、I:000209fc:1、I:00020a1f:1，`fd2_chapter_20_post_action`）保留字面。** 三個迴圈都以 `LEA EAX,[EBX + 0xf]`（0x2097B、0x20A01、0x20A24）把索引加 0xF 後 `PUSH` 給 `CALL 0x3453E`：
   - 0x2096E `MOV EBX,0x26`、0x20976 `CMP EBX,0x2e`／0x20979 `JGE 0x20991`：角色槽 0x35～0x3C，全部陣亡就在 0x20999 寫 `data_fd2_battle_end_code` 為 1 並顯示第 10 頁。
   - 0x209F4 `MOV EBX,0x15`、0x209FC `CMP EBX,0x25`／0x209FF `JGE 0x20a17`：角色槽 0x24～0x33。
   - 0x20A17 `MOV EBX,0x2e`、0x20A1F `CMP EBX,0x44`／0x20A22 `JGE 0x20a3a`：角色槽 0x3D～0x52；後兩段全部陣亡才在 0x20A42 寫 2（勝利）。
   都是第 20 章劇情指定的角色槽範圍，理由同第 1 項。第三個迴圈的起點 0x2E 與第一個迴圈的界限 0x2E 同值是因為兩段角色槽相鄰（0x3C 之後是 0x3D），仍寫字面，不共用名稱。
3. **第 13 章回合門檻 5（I:000207d5:1）與第 19 章回合門檻 6（I:00020935:1）保留字面。** 0x207D5 `CMP dword ptr [0x53bef],0x5`、0x207DC `JLE 0x2081d`（有號）在回合數 ≤ 5 時略過角色槽 0x3B 的陣亡檢查；0x20935 `CMP dword ptr [0x53bef],0x6`、0x2093C `JLE 0x20956`（有號）在回合數 ≤ 6 時略過角色槽 0x40 的陣亡檢查。0x53BEF 是 `data_fd2_battle_turn_counter`。`data_fd2_battle_turn_counter` 的全域型別是 `int32`（object2_00053a81 定案，src/include/battle.h 已宣告為 `int32`），與這兩處的有號比較一致，所以 src/field/chpost.c 中 `(int32)data_fd2_battle_turn_counter` 的轉型是多餘的，套用時去掉（見「## 套用」）。兩個值都是該章劇情指定的回合數，各只在這裡使用；object2_00053a81 把這兩筆退回本單位（理由「劇情資料」），rest_field_chevt1 對第 6 章同類的回合門檻 0xF 也保留字面，本單位沿用。src/include/field.h 中具名的 `CH16_MITTI_RECRUIT_MAX_TURN` 等是招募條件的一組規則數值，與本處的敗北條件不是同一組，不套用。

## 型別、長度、邊界與依據

- 四個迴圈界限都是有號、不含的比較（`JGE`），src/ 的 `for (i = …; i < 0x…; i++)` 中 `i` 是 `int`，與 asm 一致。
- 兩個回合門檻是有號比較：0x207D5 `CMP dword ptr [0x53bef],0x5`／0x207DC `JLE 0x2081d`，0x20935 `CMP dword ptr [0x53bef],0x6`／0x2093C `JLE 0x20956`，都是 4 byte 存取。`data_fd2_battle_turn_counter` 的全域型別是 `int32`：object2_00053a81.md「## 全域型別」定為 `int32`（依據 0x23A9A、0x207D5、0x3511C），src/include/battle.h 第 277 行也宣告為 `extern int32 data_fd2_battle_turn_counter;`。src/field/chpost.c 第 142 行與第 298 行的 `(int32)data_fd2_battle_turn_counter > 5`、`> 6` 中，`(int32)` 是把 `int32` 轉成同一型別，多餘；去掉後仍是有號比較，產生的程式碼不變，所以套用時去掉。
- 本單位沒有自己的 src/ 全域，也沒有 Ghidra 資料項目，所以沒有「全域型別」一節。

## 後續事項

followups.tsv 沒有任何一則。

別的單位交給本單位的事項：已 commit 的設計紀錄中，object2_00053a81.md 的「## 決定」與「## 紀錄對應」把 I:000207d5:1（0x207D5）與 I:00020935:1（0x20935）退回本單位，已在「設計」第 3 項處理（保留字面）。其他紀錄的「## 交出的事項」沒有指名本單位的項目；object2_00053a79.md 的交出事項提到 src/field/chpost.c 的標頭註解，是交給第 36 張的，與本單位無關。

## 重大翻案

無。

## 交出的事項

- **第 36 張（逐函式改寫）**：src/field/chpost.c 各函式的標頭註解把 0x53ECC 稱為 `game_event_flag`，該全域在 src/ 的名稱是 `data_fd2_battle_end_code`（例如 0x207A4、0x2094C、0x20A42 的 `MOV dword ptr [0x53ecc],…`）；改寫標頭註解時改用現在的名稱。

## 套用

本單位 6 筆全部保留字面，不新增型別或常數；src/ 只去掉兩處多餘的轉型，tests/ 不需修改。

1. src/field/chpost.c（`fd2_chapter_13_post_action`）：把 `    if ((int32)data_fd2_battle_turn_counter > 5) {` 改成 `    if (data_fd2_battle_turn_counter > 5) {`。
2. src/field/chpost.c（`fd2_chapter_19_post_action`）：把 `    if ((int32)data_fd2_battle_turn_counter > 6) {` 改成 `    if (data_fd2_battle_turn_counter > 6) {`。
3. build 後確認 FD2.EXE identical（`data_fd2_battle_turn_counter` 本來就是 `int32`，比較仍是有號 `JLE`）。

### 手動

- 無：本單位沒有 Ghidra 修改。

## Ghidra 標籤

| 位址 | 標籤 | 處置 | src/ 寫法 | 依據 |
| --- | --- | --- | --- | --- |

## 決定

| 位置 | 值 | 筆數 | src/ 寫法 | 依據 | 說明 |
| --- | --- | --- | --- | --- | --- |
| local:fd2_chapter_13_post_action:iVar3 | 0xc | 1 | 0xC | 0002077c, 00020781, 00020784, 00020786, 0002078a | 保留字面：第 13 章劇情指定的角色槽 0xF～0x1A 的個數（有號 JGE、不含）；沿用 runtime_char.md 對角色槽的決定 |
| local:fd2_chapter_20_post_action:iVar3 | 0x25 | 1 | 0x25 | 000209f4, 000209fc, 000209ff, 00020a01, 00020a05 | 保留字面：第 20 章劇情指定的角色槽 0x24～0x33 的迴圈結束界限（有號 JGE、不含） |
| local:fd2_chapter_20_post_action:iVar3 | 0x2e | 1 | 0x2E | 0002096e, 00020976, 00020979, 0002097b, 0002097f | 保留字面：第 20 章劇情指定的角色槽 0x35～0x3C 的迴圈結束界限（有號 JGE、不含） |
| local:fd2_chapter_20_post_action:iVar3 | 0x44 | 1 | 0x44 | 00020a17, 00020a1f, 00020a22, 00020a24, 00020a28 | 保留字面：第 20 章劇情指定的角色槽 0x3D～0x52 的迴圈結束界限（有號 JGE、不含） |
| m:g:data_fd2_battle_turn_counter | 0x5 | 1 | 5 | 000207d5, 000207dc, 0002081d | 保留字面：第 13 章劇情指定的回合門檻，回合數大於 5 才檢查角色槽 0x3B（有號 JLE） |
| m:g:data_fd2_battle_turn_counter | 0x6 | 1 | 6 | 00020935, 0002093c, 00020956 | 保留字面：第 19 章劇情指定的回合門檻，回合數大於 6 才檢查角色槽 0x40（有號 JLE） |

## 個別決定

| key | src/ 寫法 | 說明 |
| --- | --- | --- |

## 紀錄對應

| key | src/ 寫法 | 說明 |
| --- | --- | --- |
| I:00020781:1 | 0xC | 保留字面：第 13 章劇情指定的角色槽 0xF～0x1A 的個數（有號 JGE、不含）；沿用 runtime_char.md 對角色槽的決定 |
| I:000207d5:1 | 5 | 保留字面：第 13 章劇情指定的回合門檻，回合數大於 5 才檢查角色槽 0x3B（有號 JLE） |
| I:00020935:1 | 6 | 保留字面：第 19 章劇情指定的回合門檻，回合數大於 6 才檢查角色槽 0x40（有號 JLE） |
| I:00020976:1 | 0x2E | 保留字面：第 20 章劇情指定的角色槽 0x35～0x3C 的迴圈結束界限（有號 JGE、不含） |
| I:000209fc:1 | 0x25 | 保留字面：第 20 章劇情指定的角色槽 0x24～0x33 的迴圈結束界限（有號 JGE、不含） |
| I:00020a1f:1 | 0x44 | 保留字面：第 20 章劇情指定的角色槽 0x3D～0x52 的迴圈結束界限（有號 JGE、不含） |
