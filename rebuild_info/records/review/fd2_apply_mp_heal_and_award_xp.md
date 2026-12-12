# fd2_apply_mp_heal_and_award_xp

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 0001c9dd-0001c9eb | src/battle/battle.c:597-607 | 行為相同 | 編譯器序言 `PUSH 0x18`、`CALL __CHK`（0x36CD7）的堆疊探測；`PUSH EBX`、`PUSH ESI`、`PUSH EDI`、`PUSH EBP` 保存被呼叫者保存的暫存器，`SUB ESP,0x4` 配置唯一的堆疊槽（src/ 的 `mp_max`），框架與 HP 版相同，所以能共用 HP 版的尾段。其餘區域變數在暫存器：`target`（ESI）、`mp`（EDI）、`base_amount`（EBP）、`random_amount`（EBX）、`mp_restored`（EDX）、`exp_gain`（EAX） |
| 0001c9ee-0001ca02 | src/battle/battle.c:609 | 行為相同 | `MOV EAX,[ESP+0x18]` 以 32 位元讀第 1 個堆疊參數 `target_idx`（入口 ESP+4，cdecl）；`SHL 2`、`ADD`、`SHL 4` 乘 0x50（`sizeof(runtime_char)`），src/ 的 `uint32` 索引相同；`MOV ESI,[0x53A45]` 讀 data_fd2_battle_runtime_char_array_ptr（fixup 指向 0x53A45），`ADD ESI,EAX` 得到 `target`。不檢查索引範圍與指標 |
| 0001ca04-0001ca0c | src/battle/battle.c:610-611 | 行為相同 | `MOVZX EDI,word [ESI+0x44]` 零擴展讀 `mp_current` 成 `mp`；`MOVZX EAX,word [ESI+0x46]` 零擴展讀 `mp_max` 存進 [ESP]；src/ 的 `uint16` 欄位指定給 `int` 同為零擴展，都在亂數呼叫之前讀 |
| 0001ca0f-0001ca26 | src/battle/battle.c:612 | 行為相同 | `MOV EAX,[ESP+0x1C]` 讀第 2 個堆疊參數 `base_heal`（入口 ESP+8）；`SHL 3` 加回自己得 ×9；`MOV EBX,0xA`、`SAR EDX,0x1F`、`IDIV EBX` 有號除以 10，商放 EBP；src/ 的 `int base_heal * 9 / 10` 相同 |
| 0001ca28-0001ca37 | src/battle/battle.c:613-615 | 行為相同 | `CALL 0x4E893`（fd2_advance_rng_state，`#pragma aux` modify EAX、EBX、ECX、EDX）抽一次亂數；`MOV EDX,EAX`、`MOV EBX,0x64`、`SAR`、`IDIV EBX` 有號除以 100 取餘數；src/ 轉成 `int roll` 再 `% 100`，同為有號 |
| 0001ca39-0001ca4a | src/battle/battle.c:615 | 行為相同 | `IMUL EDX,[ESP+0x1C]` 餘數乘 `base_heal`；`MOV EBX,0x3E8`、`SAR`、`IDIV EBX` 有號除以 1000，商移到 EBX 成為 `random_amount`；src/ 同順序、同為 `int` |
| 0001ca4c-0001ca55 | src/battle/battle.c:616-619 | 行為相同 | `ADD EDI,EBP`、`ADD EDI,EAX` 是 `mp + base_amount + random_amount`；`CMP EDI,[ESP]`、`JLE` 有號比較，大於 `mp_max` 時 `MOV EDI,[ESP]` 截成 `mp_max`；src/ 兩邊都是 `int`，同為有號 |
| 0001ca58-0001ca62 | src/battle/battle.c:620-622 | 行為相同 | `MOVZX EDX,word [ESI+0x44]` 在亂數呼叫之後再讀一次 `mp_current`；`MOV EAX,EDI`、`SUB EAX,EDX`、`MOV EDX,EAX` 得 `mp_restored`（可為負）；`MOV word [ESI+0x44],DI` 以 word 寫回 `(uint16)mp`。重建版以 `MOV EDX,EDI`、`SUB EDX,EAX` 兩條算出同一個值放 EDX，差一條暫存器搬移，結果相同 |
| 0001ca66-0001ca6d | src/battle/battle.c:624 | 行為相同 | `MOVZX EAX,byte [ESI+0x7]` 零擴展讀 `form_id`，`CMP EAX,0x4B`、`JGE 0x1C9D5` 有號比較，不小於 `UNIT_ALLY_END` 就跳到 HP 版的回傳段；src/ 以 `(int)UNIT_ALLY_END` 比較，同為有號。重建版同樣跳到 HP 版的 `LEA EAX,[EBX+EBP]` |
| 0001ca73-0001ca84 | src/battle/battle.c:625-632 | 行為相同 | 只在編號小於 0x4B 時 `MOVZX EAX,byte [ESI+0x21]` 零擴展讀 `level`（沒有職業判斷、沒有 `ADVANCED_JOB_LEVEL_BONUS`），`SHL 2`、`ADD`、`SHL 3` 是 ×40；`IMUL EDX,EAX` 乘 `mp_restored`；`JMP 0x1C9C7` 進入 HP 版本體：`SAR`、`IDIV dword [ESP]` 有號除以同一個堆疊槽中的 `mp_max`（為 0 時除以零，唯一呼叫者事先檢查 `mp_max`），`ADD [0x53EC8],EAX` 加到 data_fd2_battle_pending_xp_credit，再 `LEA EAX,[EBX+EBP]` 回傳 `random_amount + base_amount` 並經 0x22BBE 的共用結尾返回（cdecl）。src/ 的 `exp_gain = level * 40; exp_gain = exp_gain * mp_restored / mp_max;` 同順序、全為 `int`；分成兩個敘述讓 `mp_max` 留在堆疊槽，重建版的跳躍落點與原版相同（HP 版的除法與回傳段）。全函式只寫 `mp_current` 與（編號小於 0x4B 時）data_fd2_battle_pending_xp_credit，抽一次亂數 |
