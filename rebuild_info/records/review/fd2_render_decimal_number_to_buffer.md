# fd2_render_decimal_number_to_buffer

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 000187d6-000187e4 | src/gfx/rndstat.c:561-569 | 行為相同 | 入口 `PUSH 0x40`、`CALL __CHK` 是編譯器的堆疊探測；保存 EBX、ESI、EDI、EBP 後 `SUB ESP,0x1c` 配置框架：−0x18 起 8 byte 是 6 byte 的 `format`，−0x2C 起 0x14 byte 是 `digits[20]`。cdecl、五個堆疊參數在入口 +4～+0x14，函式不清除參數、`RET` 不帶位元組數（`watcom_abi.md`）；重建版的探測量、保存的暫存器與框架相同 |
| 000187e7-000187f9 | src/gfx/rndstat.c:571 | 行為相同 | `MOV EBP,[入口+8]` 把 dst_pitch 留在 EBP、`MOV EAX,[入口+0xC]` 把 value 載入 EAX；`LEA EDI,[框架−0x18]`、`MOV ESI,0x51ebf`、`MOVSD`、`MOVSW` 把 `data_fd2_string_ui_render_decimal_format_template`（fixup 指向它）的 6 byte 整段複製到 `format`。src/ 以 6 byte 的區域 struct 整個指定，產生同樣的 `MOVSD`／`MOVSW`；兩條載入在複製之前，src/ 的參數用法相同 |
| 000187fb-000187ff | src/gfx/rndstat.c:572-574 | 行為相同 | `TEST EAX,EAX`／`JGE` 有號判斷，負值以 `XOR EAX,EAX` 清為 0；src/ 的 value 是 int32，`value < 0` 同樣是有號比較 |
| 00018801-0001882a | src/gfx/rndstat.c:576-580 | 行為相同 | `CMP [入口+0x14],3`／`JNZ` 比位數（相等比較，號性無關），`CMP EAX,0x3e7`／`JLE` 有號比 999，都成立時推入 `[入口+0x10]+0xA`（digit_set + `UI_DIGIT_SET_OVERFLOW`）、`[0x53A81]`（`data_fd2_ui_anim_sprite_sheet_ptr`）、EBP（dst_pitch）、`[入口+4]`（dst），呼叫 `fd2_blit_indexed_sprite_rle`（0x16886，cdecl 四個參數）、`ADD ESP,0x10` 後跳到結尾返回。src/ 的 `digit_count == 3 && value > 999`（int32，有號）與引數順序、值相同 |
| 0001882c-0001883a | src/gfx/rndstat.c:581-585 | 行為相同 | `CMP [入口+0x14],2`／`JNZ`，`CMP EAX,0x63`／`JLE` 有號比 99；都成立時 `PUSH 0x5d`（`UI_SPRITE_TWO_DIGIT_OVERFLOW`）後 `JMP 0x18817` 接上一段推入精靈表、dst_pitch、dst 的同一段呼叫與返回（編譯器合併兩個呼叫的相同尾段）。src/ 寫成 `value > 99`，與原版同樣比較常數 0x63 |
| 0001883c-00018843 | src/gfx/rndstat.c:587 | 行為相同 | `MOV BL,[入口+0x14]`、`ADD BL,0x30`、`MOV [框架−0x15],BL`：位數的低 byte 加 '0' 寫進 `format` 的 byte 3（範本 "%0.5d" 的精確度 '5'）。src/ 的 `(char)('0' + digit_count)` 只取低 8 位元，結果相同 |
| 00018847-00018857 | src/gfx/rndstat.c:588 | 行為相同 | 由右到左推入 EAX（歸零後的 value）、`format` 的位址（框架 −0x18）、`digits` 的位址（框架 −0x2C），呼叫 sprintf（0x377D9，cdecl），`ADD ESP,0xc`；src/ 的引數順序與值相同 |
| 0001885a-0001885c | src/gfx/rndstat.c:590 | 行為相同 | `XOR EBX,EBX` 把 i 設為 0 後 `JMP` 到迴圈測試；位數 ≤ 0 時一次都不執行，src/ 的 `for` 同樣先測試 |
| 0001885e-00018881 | src/gfx/rndstat.c:591-593 | 行為相同 | `MOVZX EAX,byte [ESP+EBX]` 零擴展讀 `digits[i]`，加 `[入口+0x10]`（digit_set）再 `SUB EAX,0x30`（'0'）推入當精靈索引；推入 `[0x53A81]`、EBP（dst_pitch）；`IMUL EAX,EBX,6`（i × `DECIMAL_DIGIT_ADVANCE`）加 `[入口+4]`（dst）推入，呼叫 `fd2_blit_indexed_sprite_rle`（0x16886）、`ADD ESP,0x10`，`INC EBX`。src/ 的 `(uint8)digits[i] + digit_set - '0'` 是零擴展後的 32 位元加減，`dst + i * 6` 是 32 位元乘加，引數順序與值相同 |
| 00018882-00018886 | src/gfx/rndstat.c:590 | 行為相同 | `CMP EBX,[入口+0x14]`／`JL` 有號比較，i 小於位數時繼續；src/ 的 i 與 digit_count 都是 int32，同樣是有號比較 |
| 00018888-0001888f | src/gfx/rndstat.c:595 | 行為相同 | `ADD ESP,0x1c` 釋放框架、依序還原 EBP、EDI、ESI、EBX 後 `RET`；沒有回傳值，src/ 是 void |
