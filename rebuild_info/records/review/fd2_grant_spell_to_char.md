# fd2_grant_spell_to_char

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 0001d79c-0001d7ac | src/spell/spellsel.c:82-89 | 行為相同 | 入口 `PUSH 0x20`、`CALL __CHK`（0x36CD7）是編譯器的堆疊探測；保存 EBX、ESI、EDI 後 `SUB ESP,0x10`，ESP 為入口 −0x1C；`MOV EBX,[ESP+0x24]` 載入第 2 個堆疊參數 spell_id。兩個參數都是 cdecl 堆疊參數，回傳 void |
| 0001d7b0-0001d7b8 | src/spell/spellsel.c:84-86 | 行為相同 | `MOV EDI,ESP`、`MOV ESI,0x52024`、兩個 `MOVSD`：資料區的 8 byte 整段複製到框架 −0x1C～−0x15，排在讀第 1 個參數之前。src/ 是帶初值的區域陣列 `bit_mask`，重建版同樣在入口以兩個 `MOVSD` 複製（初值在 spellsel.c 的資料段），內容 `01 02 04 08 10 20 40 80` 與 0x52024 逐 byte 相同 |
| 0001d7b9-0001d7cf | src/spell/spellsel.c:91 | 行為相同 | `[ESP+0x20]` 第 1 個參數 char_idx ×0x50（SHL 2、ADD、SHL 4）加上 `[0x53a45]` `data_fd2_battle_runtime_char_array_ptr`，存到框架 −0x14（`unit`）。乘法是 32 位元無號值的乘法，沒有範圍檢查 |
| 0001d7d3-0001d7e2 | src/spell/spellsel.c:94 | 行為相同 | `SAR EDX,0x1F`、`SHL EDX,3`、`SBB EAX,EDX`、`SAR EAX,3`：有號除以 8 向零取整，結果放 ECX 當位元圖的 byte 索引；src/ 的 `(int)spell_id / 8` 是有號除法 |
| 0001d7e4-0001d7f3 | src/spell/spellsel.c:95 | 行為相同 | 8 寫到框架 −0x10，`SAR EDX,0x1F` 後 `IDIV dword [ESP+0xC]`：有號取模，餘數 EDX 當遮罩索引；src/ 的 `(int)spell_id % 8` 是有號取模。spell_id 為負時餘數為負，兩邊同樣以負索引讀框架 |
| 0001d7f7-0001d802 | src/spell/spellsel.c:98-99 | 行為相同 | 讀回 `unit`；`MOV BL,[ECX+EAX+0x1A]`（`spells_known_bitmap[byte_idx]`，byte 運算元）、`OR BL,[ESP+EDX]`（`bit_mask[bit_idx]`）、寫回同一位址。不檢查 byte 索引是否在 5 byte 的位元圖內；只寫這一個 byte，沒有其他副作用 |
| 0001d806-0001d806 | src/spell/spellsel.c:100 | 行為相同 | `JMP 0x114FF` 進入 fd2_set_runtime_char_evade 的共用尾段（`ADD ESP,0x10`、三個 `POP`、`RET`）；重建版是自己的同一組指令。這個函式不是時序敏感函式，多一條 `JMP` 的差別不影響遊戲狀態 |
