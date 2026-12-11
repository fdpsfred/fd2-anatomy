# fd2_build_usable_spell_list

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 0001c269-0001c277 | src/spell/spellsel.c:35-41 | 行為相同 | 編譯器序言 `PUSH 0x18`、`CALL __CHK`（0x36CD7）的堆疊探測，由建置選項產生；`PUSH EBX`、`PUSH ESI`、`PUSH EDI`、`PUSH EBP` 保存被呼叫者保存的暫存器，`SUB ESP,0x4` 配置唯一的堆疊區域變數（框架 −0x14 的 dword，src/ 的 `byte_idx`）。其餘區域變數都在暫存器：`spell_count`（EBX）、`unit`（EBP）、`known_bits`（EDI）、`bit_idx`（EAX），參數 `out_buf` 在 ESI。重建版的序言與框架逐條相同 |
| 0001c27a-0001c27e | src/spell/spellsel.c:35,43 | 行為相同 | `MOV ESI,[ESP+0x1c]` 以 32 位元讀第 2 個堆疊參數（四次 PUSH 加 SUB ESP,4 後的 +0x1C 即入口 ESP+8，cdecl，由呼叫者清除），是 `out_buf`，整個函式不改它；`XOR EBX,EBX` 是 `spell_count = 0` |
| 0001c280-0001c294 | src/spell/spellsel.c:44 | 行為相同 | `MOV EDX,[ESP+0x18]` 以 32 位元讀第 1 個堆疊參數 `char_idx`（入口 ESP+4）；`MOV EAX,EDX`、`SHL EAX,0x2`、`ADD EAX,EDX`、`SHL EAX,0x4` 把它乘上 0x50（`sizeof(runtime_char)`，`ASSERT_SIZE` 固定）；`MOV EBP,[0x53A45]` 以 32 位元讀 data_fd2_battle_runtime_char_array_ptr 一次（fixup 指向 0x53A45），`ADD EBP,EAX` 得該角色的位址，是 `unit = &data_fd2_battle_runtime_char_array_ptr[char_idx]`。不檢查索引範圍也不檢查指標是不是 0，src/ 也不檢查；指標只在迴圈前讀一次，src/ 同樣先存進 `unit` |
| 0001c296-0001c299 | src/spell/spellsel.c:46 | 行為相同 | `MOV [ESP],EBX` 以此時為 0 的 EBX 寫入框架 −0x14，是 `byte_idx = 0`；`JMP 0x1C29E` 直接到外層迴圈條件，第一次進入不經過遞增 |
| 0001c29b-0001c29b | src/spell/spellsel.c:46 | 行為相同 | `INC dword ptr [ESP]` 是 `byte_idx++`（32 位元）；內層迴圈結束時（0x1C2B4）跳來這裡 |
| 0001c29e-0001c2a2 | src/spell/spellsel.c:46,59,61 | 行為相同 | `CMP dword ptr [ESP],0x5`、`JGE 0x1C2D3`：有號比較，`byte_idx` 不小於 `SPELLS_KNOWN_BITMAP_SIZE`（5，`runtime_char.spells_known_bitmap` 的陣列長度）就離開；src/ 的 `byte_idx` 是 int，與 enum 常數比大小同為有號的 `JGE`（比較的常數就是寫的 5）。外層固定執行 5 次 |
| 0001c2a4-0001c2a7 | src/spell/spellsel.c:47 | 行為相同 | `MOV EDI,[ESP]` 取 `byte_idx`，`MOVZX EDI,byte ptr [EDI+EBP+0x1a]` 以零擴展讀 `unit->spells_known_bitmap[byte_idx]`（`runtime_char` +0x1A 起的 uint8 陣列）到 32 位元，是 `known_bits = unit->spells_known_bitmap[byte_idx]`；`known_bits` 宣告成 int，才是直接 `MOVZX` 到暫存器而不經 `MOV AL`／`MOVZX EAX,AL`。只讀不寫 |
| 0001c2ac-0001c2ae | src/spell/spellsel.c:48 | 行為相同 | `XOR EAX,EAX` 是 `bit_idx = 0`；`JMP 0x1C2B1` 直接到內層迴圈條件 |
| 0001c2b0-0001c2b0 | src/spell/spellsel.c:48 | 行為相同 | `INC EAX` 是 `bit_idx++`；位元未設的跳過（0x1C2BF）與計數之後（0x1C2D1）都跳來這裡，每個位元索引只前進一次。遞增排在條件之前、本體之後無條件跳回遞增，是本體有 `continue` 的 `for` 的排列（`original_compiler.md`「比較、遮罩、常數與迴圈」） |
| 0001c2b1-0001c2b4 | src/spell/spellsel.c:48,58 | 行為相同 | `CMP EAX,0x8`、`JGE 0x1C29B`：有號比較，`bit_idx` 不小於 8（每個位元圖 byte 的位元數）就回到外層的遞增；src/ 的 `bit_idx` 是 int、字面 8，同為有號。內層固定執行 8 次，所以全函式固定測試 40 個位元，不論法術 ID 是否超過最後一個真實法術 0x23 |
| 0001c2b6-0001c2bf | src/spell/spellsel.c:49-51 | 行為相同 | `MOV CL,AL`、`MOV EDX,EDI`、`SAR EDX,CL` 把 `known_bits` 以有號右移 `bit_idx` 位（移位量 0～7；值是零擴展的 byte，高位為 0，算術右移與邏輯右移結果相同）；`TEST DL,0x1`、`JZ 0x1C2B0`：第 0 位是 0 就跳過這個位元。src/ 的 `known_bits` 是 int，`>>` 才是 `SAR`；`!((known_bits >> bit_idx) & 1)` 加 `continue`。`known_bits` 本身不被改寫（先複製到 EDX） |
| 0001c2c1-0001c2c3 | src/spell/spellsel.c:52 | 行為相同 | `TEST ESI,ESI`、`JZ 0x1C2D0`：`out_buf` 是 0 就跳過寫入、仍然計數；相等比較不分號性 |
| 0001c2c5-0001c2cd | src/spell/spellsel.c:53-55 | 行為相同 | `MOV CL,byte ptr [ESP]` 取 `byte_idx` 的低 byte，`SHL CL,0x3` 乘 8，`ADD CL,AL` 加上 `bit_idx` 的低 byte，都在 8 位元內運算，是 `(uint8)(byte_idx * 8 + bit_idx)`（最大 4×8+7 = 0x27，不會溢出 8 位元）；`MOV byte ptr [ESI+EBX],CL` 以 1 byte 寫入 `out_buf` 所指區塊的第 `spell_count` 個位置，是 `((uint8 *)out_buf)[spell_count] = …`。不檢查緩衝區大小，src/ 也不檢查 |
| 0001c2d0-0001c2d1 | src/spell/spellsel.c:57 | 行為相同 | `INC EBX` 是 `spell_count++`，不論有沒有寫入都遞增；`JMP 0x1C2B0` 回到內層的遞增 |
| 0001c2d3-0001c2d5 | src/spell/spellsel.c:61-62 | 行為相同 | `MOV EAX,EBX` 以 EAX 回傳 `spell_count`（int，0～40）；`JMP 0x22BBE` 進入 fd2_composite_battle_frame_zero 本體內的結尾（`ADD ESP,0x4`、`POP EBP`、`POP EDI`、`POP ESI`、`POP EBX`、`RET` 不帶清除量，cdecl，`watcom_abi.md`），是編譯器合併相同結尾的結果。重建版中那個函式不在同一個檔，本函式有自己的同樣六條指令，只差這一條 `JMP`；本函式不是時序敏感函式。全函式的副作用只有對 `out_buf` 的至多 40 byte 寫入，不寫全域、沒有呼叫（除 `__CHK`）、沒有 I/O 與亂數抽取 |
