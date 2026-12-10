# fd2_init_runtime_char_from_base_growth

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 000112a5-000112b3 | src/battle/btl_init.c:287-298 | 行為相同 | 入口 `PUSH 0x40`、`CALL __CHK` 是編譯器的堆疊探測；保存 EBX、ESI、EDI、EBP 後 `SUB ESP,0x20` 配置區域變數。cdecl、一個堆疊參數在入口 +4，呼叫者清除。重建版的框架大小相同，區域變數在框架中的位移不同 |
| 000112b6-000112cc | src/battle/btl_init.c:300-301 | 行為相同 | 0x53BFB `data_fd2_shared_menu_party_member_count` 以 `SHL 2`、`ADD`、`SHL 4` 乘 0x50（`RUNTIME_CHAR_SIZE`），加上 0x53BF7 `data_fd2_shared_menu_party_roster_buffer_ptr` 的值放 ESI：名冊最後一人之後的那一筆。不檢查容量 |
| 000112ce-000112dc | src/battle/btl_init.c:303 | 行為相同 | 以參數（`[ESP+0x34]`）呼叫 fd2_get_char_base_entry（0x4E4E8，cdecl 一個參數），回傳的 `character_base` 位址同時放 EBP 與 EDI（src/ 只有一個變數 `base`，之後兩個暫存器都當它用） |
| 000112de-000112ea | src/battle/btl_init.c:304 | 行為相同 | 以參數呼叫 fd2_get_char_growth_entry（0x4E4D1，cdecl 一個參數），回傳的 `character_growth` 位址存框架 −0x14 |
| 000112ee-000112f2 | src/battle/btl_init.c:306 | 行為相同 | `MOVZX EDX,byte [EBP+2]`：`level` 零延伸，存框架 −0x1C。src/ 的 uint8 欄位指定給 int，同為零延伸 |
| 000112f6-0001130a | src/battle/btl_init.c:307 | 行為相同 | `MOVZX EBX,byte [EAX+6]`（成長表的 `hp.min`）、`DEC EDX`、`IMUL EBX,EDX`：成長值 ×（等級 − 1），有號 32 位元（等級 0 時乘 −1）；`MOVZX EBX,word [EBP+3]`（`hp`）相加，存框架 −0x2C。乘積先存一次框架 −0x30 再讀回，重建版同樣有這兩條 |
| 0001130e-0001131b | src/battle/btl_init.c:308 | 行為相同 | `MOVZX EAX,byte [EAX+8]`（`mp.min`）、`IMUL EDX,EAX`（EDX 仍是等級 − 1）、`MOVZX EAX,word [EBP+5]`（`mp`）、`ADD`，存框架 −0x18。重建版只有 `ADD` 的兩個運算元對調，和相同 |
| 0001131f-00011333 | src/battle/btl_init.c:309-311 | 行為相同 | `MOVZX word [EBP+0x12]`（`ap`）、`[EBP+0x14]`（`dp`）、`[EBP+0x16]`（`dx`）零延伸存框架 −0x28、−0x20、−0x24 |
| 00011337-00011349 | src/battle/btl_init.c:313-317 | 行為相同 | `[ESI+5]`（`flags`）= 0、`[ESI+6]`（`team`）= 2（`TEAM_PLAYER`）；`MOV AL,[ESP+0x34]`：參數的低 byte 寫入 `[ESI+7]`（`form_id`）與 `[ESI+8]`（`char_id`）；`[ESI+9]`（`reserved_09`）= 0 |
| 0001134d-0001135e | src/battle/btl_init.c:318-321 | 行為相同 | `[ESI+0xA]` = 0x40（`SLOT_EQUIPPED`）、`[ESI+0xB]` = `[EBP+0xC]`（`equipped_items[0]`）；`[ESI+0xC]` = 0x40、`[ESI+0xD]` = `[EBP+0xD]`（`equipped_items[1]`）。不檢查 0xFF，src/ 也不檢查 |
| 00011361-0001138f | src/battle/btl_init.c:323-330 | 行為相同 | `XOR EAX,EAX` 後 `JMP 0x11374` 先到測試；`CMP EAX,4`（`CHARACTER_BASE_CARRIED_SLOTS`）、`JGE`：有號，4 次。本體：`MOVZX EBX,byte [EDI+EAX+0xE]`（`carried_items[i]`）、`CMP EBX,0xFF`（`ITEM_ID_EMPTY`）、`JE 0x11365`：相等時 `[ESI+EAX*2+0xE]`（`inventory[i + 2].flags`）= 0x80（`SLOT_EMPTY`），否則 = 0；兩條路徑都接 0x11369：`inventory[i + 2].item_id`（`[ESI+EDX*2+0xF]`）= `carried_items[i]`，`INC EAX`。src/ 的 uint8 與 enum 常數相等比較同為零延伸後比較；不等於的一邊寫在前面，跳走的是空格那一邊，與原版相同 |
| 00011391-00011395 | src/battle/btl_init.c:332-333 | 行為相同 | `[ESI+0x16]`（`inventory[6].flags`）、`[ESI+0x18]`（`inventory[7].flags`）= 0x80；兩格的 `item_id`（+0x17、+0x19）不寫 |
| 00011399-000113ab | src/battle/btl_init.c:334-336 | 行為相同 | 推入 4（`CHARACTER_BASE_SPELL_BITMAP_SIZE`）、`LEA EAX,[EDI+8]`（`initial_spell_bitmap`）、`LEA EAX,[ESI+0x1A]`（`spells_known_bitmap`）呼叫 memmove（0x373C4）；`[ESI+0x1E]`（位元圖第 5 個 byte）= 0 |
| 000113af-000113be | src/battle/btl_init.c:337-339 | 行為相同 | `[ESI+0x1F]`（`race_id`）= `[EDI]`、`[ESI+0x20]`（`job_id`）= `[EDI+1]`、`[ESI+0x21]`（`level`）= 等級的低 byte |
| 000113c1-000113d1 | src/battle/btl_init.c:340-341 | 行為相同 | 推入 6、0、`LEA EAX,[ESI+0x22]` 呼叫 memset（0x375C0）：`status_turns` 的 6 項清 0；`[ESI+0x31]`（`drop.kind`）= 0xFF（`DROP_NONE`） |
| 000113d5-000113e8 | src/battle/btl_init.c:342 | 行為相同 | `MOVZX AX,byte [EAX]`（成長表的 `ap.min`，16 位元的零延伸，EAX 的高 16 位元留著指標的值）、`IMUL EAX,[ESP+0x14]`（等級）、加上 AP 基值，`MOV word [ESI+0x37],DX`：只存低 16 位元，高位元的內容不影響結果。src/ 的 `(uint16)growth->ap.min * level` 編出同樣的 16 位元零延伸，結果轉成 int16 存入 `base_ap` |
| 000113ec-00011400 | src/battle/btl_init.c:343 | 行為相同 | 同樣以 `[EAX+2]`（`dp.min`）× 等級加 DP 基值，低 16 位元存 `[ESI+0x39]`（`base_dp`） |
| 00011404-0001140a | src/battle/btl_init.c:344-345 | 行為相同 | `[ESI+0x3B]`（`move_range`）= `[EDI+7]`；`[ESI+0x3C]`（`exp`）= 0 |
| 0001140e-00011422 | src/battle/btl_init.c:346 | 行為相同 | `[EAX+4]`（`dx.min`）× 等級加 DX 基值，低 16 位元存 `[ESI+0x3E]`（`base_dx`） |
| 00011426-0001143a | src/battle/btl_init.c:347-350 | 行為相同 | HP 的低 16 位元存 `[ESI+0x40]`（`hp_current`）與 `[ESI+0x42]`（`hp_max`）；MP 的低 16 位元存 `[ESI+0x44]`（`mp_current`）與 `[ESI+0x46]`（`mp_max`） |
| 0001143e-0001144c | src/battle/btl_init.c:352-354 | 行為相同 | 以 0x53BFB 的值（新成員的索引）呼叫 fd2_recompute_runtime_char_total_stats（0x1145A，cdecl 一個參數）；`INC dword [0x53BFB]` 名冊人數加 1。之後落入共用結尾 fd2_noop_stub_1452（0x11452）。重建版與原版同為 132 條指令，差別只有區域變數在框架中的位移與 0x11319 一條 `ADD` 的運算元順序 |
