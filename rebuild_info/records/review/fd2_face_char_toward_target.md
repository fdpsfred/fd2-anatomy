# fd2_face_char_toward_target

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 0001f04a-0001f056 | src/battle/battle.c:251-257 | 行為相同 | `PUSH 0x14`、`CALL __CHK`（0x36CD7）是編譯器的堆疊探測序言，`__CHK` 以 `RET 4` 收掉推入的值；接著保存 EBX、ESI、EDI（callee 保存，`watcom_abi.md`）。重建版序言與保存的暫存器相同 |
| 0001f057-0001f06a | src/battle/battle.c:258 | 行為相同 | 三個 PUSH 後 `[ESP+0x10]` 是入口 +4，即 `-3s` 堆疊呼叫的第 1 個參數 actor_idx，整個 dword 讀入不擴展；`SHL 2`、`ADD`、`SHL 4` 得 actor_idx×0x50（`sizeof(runtime_char)`，無號 32 位元乘法，溢位截斷），加上 0x53A45 的 dword（fixup 指向 `data_fd2_battle_runtime_char_array_ptr`）得面向者紀錄指標 EBX。沒有範圍檢查，兩邊都沒有 |
| 0001f06c-0001f07a | src/battle/battle.c:259 | 行為相同 | `[ESP+0x14]` 是入口 +8，第 2 個參數 target_idx；同樣 ×0x50 後加上前一段已讀入 EAX 的陣列基底得目標紀錄指標 ESI。陣列基底只讀一次，兩段之間沒有寫入或呼叫，與讀兩次結果相同；重建版同樣只讀一次 |
| 0001f07c-0001f08c | src/battle/battle.c:260 | 行為相同 | `MOVZX` 讀面向者與目標的 byte +0x00（`pos_x`，uint8）零擴展成 32 位元後相減（差在 −255～255，int 減法不溢位），推入堆疊呼叫 0x375E2（fixup 指向 `abs`，cdecl 堆疊呼叫），回傳值存 EDI，`ADD ESP,4` 由呼叫者清除。對應 `abs(actor->pos_x - target->pos_x)`：uint8 依整數提升成 int 再相減 |
| 0001f08f-0001f09f | src/battle/battle.c:261 | 行為相同 | EBX、ESI 在 `abs` 呼叫後仍有效（callee 保存）；`MOVZX` 讀 byte +0x01（`pos_y`，uint8）相減後呼叫 `abs`，回傳值留在 EAX，`ADD ESP,4` 清除。`abs` 共呼叫 2 次，兩邊次數與順序相同，沒有其他副作用 |
| 0001f0a2-0001f0a4 | src/battle/battle.c:263 | 行為相同 | `CMP EDI,EAX`／`JLE 0x1F0C0`：dist_x ≤ dist_y（有號比較；兩個值都在 0～255，號性不影響）走垂直路徑，相等時也走垂直路徑；對應 `if (dist_x > dist_y)` 的 else 分支 |
| 0001f0a6-0001f0b7 | src/battle/battle.c:264-265 | 行為相同 | 水平路徑重新以 `MOVZX` 讀兩邊 byte +0x00（`pos_x`）比較，`CMP EDX,EAX`／`JLE 0x1F0B8`：面向者 pos_x 大於目標（目標嚴格在左側）時寫 byte +0x03（`facing`，uint8）為 1（`FACING_LEFT`），然後 POP EDI、ESI、EBX 並 `RET`（不清除參數，由呼叫者清除）。座標的兩次讀取之間只有 `abs` 呼叫，它不寫 runtime_char，值相同 |
| 0001f0b8-0001f0bf | src/battle/battle.c:266-267 | 行為相同 | 面向者 pos_x ≤ 目標 pos_x 時寫 `facing` 為 3（`FACING_RIGHT`），POP 三個暫存器後 `RET` |
| 0001f0c0-0001f0d3 | src/battle/battle.c:269-271 | 行為相同 | 垂直路徑以 `MOVZX` 讀兩邊 byte +0x01（`pos_y`）比較，`CMP EDX,EAX`／`JLE 0x1F0D4`：面向者 pos_y 大於目標（目標嚴格在上方）時寫 `facing` 為 2（`FACING_UP`），POP 三個暫存器後 `RET` |
| 0001f0d4-0001f0db | src/battle/battle.c:272-273 | 行為相同 | 面向者 pos_y ≤ 目標 pos_y（目標在下方或同格）時寫 `facing` 為 0（`FACING_DOWN`），POP 三個暫存器後 `RET`。全函式只寫面向者的 `facing` 一個 byte，沒有迴圈、全域寫入、I/O 或亂數抽取 |
