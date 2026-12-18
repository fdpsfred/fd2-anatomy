# params_battle_btl_ai
判斷者：agent-design
審核者：agent-review
審核結果：通過

## 設計

本單位唯一的候選 I:0001d93f:0 是 `fd2_enemy_turn_phase_team0`（0x1D8BA）第 1 輪呼叫 `fd2_enemy_turn_action_dispatcher`（0x13A9F）時 0x1D93F `PUSH 0x0` 推入的第 2 個參數，緊接 0x1D941 `PUSH ESI`（角色索引）、0x1D942 `CALL 0x13A9F`、0x1D947 `ADD ESP,0x8`。

這個參數的值是行動角色的隊伍編號（`enum team`，common.h），由兩個呼叫者的 asm 確定：

- 同一函式第 2 輪：0x1D9BA `MOVZX EDX,byte ptr [EAX+0x6]` 讀出第 ESI 個 `runtime_char` 的 `team`，0x1D9BE `TEST EDX,EDX`／0x1D9C0 `JNZ` 只讓 `team` 為 0 的角色往下走，0x1D9D0 `PUSH EDX` 把這個 `team` 原樣推成第 2 個參數。第 1 輪的篩選相同（0x1D902-0x1D908），0x1D918 也以 `PUSH EDX` 把同一個 `team` 推給 `fd2_ai_score_offensive_spell`；0x1D93F 推的字面 0 與這些 `PUSH EDX` 是同一個值。
- `fd2_npc_turn_phase_team1`（0x1D80B）：0x1D85D 讀 `runtime_char.team`、0x1D861 與 1 比較，相等時 0x1D874 以 `PUSH EDX`（仍是 1，`TEAM_NPC`）推成第 2 個參數。

所以第 2 個參數就是「行動方的隊伍」，0x1D93F 的 0 是 `TEAM_ENEMY`。

**決定：I:0001d93f:0 寫成既有的 `TEAM_ENEMY`，不新增定義。** 同一函式第 2 輪（src/ 第 121 行）與 `fd2_npc_turn_phase_team1`（src/ 第 48 行）的同一個參數在 asm 中是 `PUSH EDX`（不是立即數，所以不是候選），src/ 卻寫成字面 0 與 1；為了同一個參數在三處寫法一致，一併改成 `TEAM_ENEMY`、`TEAM_NPC`。三處的值都不變（0、1），9.5a 產生的程式碼不受影響。

參數 `team` 的宣告（`uint32 team`）不加 `/* enum team */`：`enum team` 已註明在 1 byte 的 `runtime_char.team`（common.h 第 329 行）與 `field.h` 第 51 行，Ghidra 的 `enum team` 是 1 byte；同一個 enum 不能註明在 4 byte 的參數上（`src_conventions.md`「`/* enum X */` 的位置」要求 Ghidra 端宣告成大小相同的 enum 型別）。

## 型別、長度、邊界與依據

- 參數寬度：0x1D93F `PUSH 0x0`（imm8 符號擴展成 dword）、0x1D9D0／0x1D874 `PUSH EDX`（EDX 是 0x1D9BA／0x1D85D 以 `MOVZX` 讀出的 byte），都是 4 byte；callee 只原樣轉傳。號性沒有 asm 證據，維持 src/ 現有的 `uint32`。
- 值域：呼叫端推入的只有 0（`TEAM_ENEMY`）與 1（`TEAM_NPC`）；`TEAM_PLAYER` 2 的角色由玩家操作，不經這個分派函式。
- 本單位沒有全域、沒有 struct，「## 全域型別」一節省略。

## 後續事項

followups.tsv 沒有任何一則。已 commit 的設計紀錄的「## 交出的事項」中沒有指名本單位（params_battle_btl_ai）或 I:0001d93f:0、0x1D93F 的項目（搜尋到的 `params_battle_btl_aitg`、`rest_battle_btl_ai` 是別的單位）。

## 重大翻案

無

## 交出的事項

無

## 套用

src/battle/btl_ai.c 三處 `fd2_enemy_turn_action_dispatcher` 呼叫的第 2 個引數換成 `enum team` 常數（`TEAM_ENEMY`／`TEAM_NPC` 已在 src/include/common.h 定義，btl_ai.c 經 fd2.h 已可使用），不新增 header 宣告。FD2.EXE 不變。

1. `fd2_npc_turn_phase_team1` 內（HEAD 第 48 行，前一行是 `            pChar[0x26] == 0) {`、所在 `if` 的第一行是 `        if (pChar[6] == TEAM_NPC &&`）：`            fd2_enemy_turn_action_dispatcher(i, 1);` → `            fd2_enemy_turn_action_dispatcher(i, TEAM_NPC);`（12 個空白縮排）。
2. `fd2_enemy_turn_phase_team0` 第 1 輪（HEAD 第 101 行，前兩行是 `            if ((int)data_fd2_battle_ai_best_spell_score >= 6 ||` 與 `                (int)data_fd2_battle_ai_best_item_score >= 6) {`）：`                fd2_enemy_turn_action_dispatcher(i, 0);`（16 個空白縮排）→ `                fd2_enemy_turn_action_dispatcher(i, TEAM_ENEMY);`。這是 I:0001d93f:0。
3. `fd2_enemy_turn_phase_team0` 第 2 輪（HEAD 第 121 行，在第 2 個 `for` 迴圈內，前一行是 `            pChar[0x26] == 0) {`）：`            fd2_enemy_turn_action_dispatcher(i, 0);`（12 個空白縮排）→ `            fd2_enemy_turn_action_dispatcher(i, TEAM_ENEMY);`。

### 手動

無

## Ghidra 標籤

| 位址 | 標籤 | 處置 | src/ 寫法 | 依據 |
| --- | --- | --- | --- | --- |

## 決定

| 位置 | 值 | 筆數 | src/ 寫法 | 依據 | 說明 |
| --- | --- | --- | --- | --- | --- |
| param:fd2_enemy_turn_action_dispatcher#1 | 0x0 | 1 | TEAM_ENEMY | 0001d902-0001d908, 0001d93f, 0001d9ba-0001d9c0, 0001d9d0, 0001d85d, 0001d861, 0001d874 | 行動方的隊伍編號；第 2 輪 0x1D9D0 推的是 `runtime_char.team`（已確認為 0），NPC 迴圈 0x1D874 推 1 |

## 個別決定

| key | src/ 寫法 | 說明 |
| --- | --- | --- |

## 紀錄對應

| key | src/ 寫法 | 說明 |
| --- | --- | --- |
| I:0001d93f:0 | TEAM_ENEMY | 行動方的隊伍編號；第 2 輪 0x1D9D0 推的是 `runtime_char.team`（已確認為 0），NPC 迴圈 0x1D874 推 1 |
| I:00015331:1 | TEAM_ENEMY | `fd2_execute_ai_offensive_spell` 的 0x15331 `CMP dword ptr [ESP+0x44],0x0` 比較的是第 2 個參數（行動方的隊伍值，進入後推了 EBX、ESI、EDI 並 `SUB ESP,0x30`），0 與 0x1D93F 推入的是同一個 `TEAM_ENEMY`；src/ 寫成 `team == TEAM_ENEMY`（不在候選中，逐筆歸類後來改成 `named_const`） |
