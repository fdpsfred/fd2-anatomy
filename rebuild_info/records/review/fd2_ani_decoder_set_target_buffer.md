# fd2_ani_decoder_set_target_buffer

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 00036c7d-00036c7f | src/anim/anidec.c:108-111、122-128（組語版）、100-102（可攜 C 版） | 行為相同 | 手寫組語：沒有 `__CHK`，`PUSH EBP`／`MOV EBP,ESP` 建框架，不保存其他暫存器（本體只改 EAX；anim.h 的 `modify [eax ebx ecx edx]` 是 C 呼叫端的宣告，區段寫 `modify [eax]`）。組語版的外層函式在 `#pragma off (check_stack)` 下只展開本體，建置的組語逐條比對 11 條全部相同；本體以 `[ebp+8]`、`[ebp+0ch]`、`[ebp+10h]` 讀三個 cdecl 堆疊參數，外層函式的具名參數只是原型。可攜 C 版是一般 C 函式，參數 `size`（uint16）、`dst_buf` 與 `palette_buf`（uint32），沒有回傳值。唯一的呼叫點 0x2048A 在畫格迴圈 0x204FF-0x20566 之前，每次播放呼叫一次 |
| 00036c80-00036c89 | src/anim/anidec.c:112-113（組語版）、103（可攜 C 版） | 行為相同 | `MOV AX,word ptr [EBP+8]`／`MOV [0x52760],AX`：第 1 個參數只讀低 16 位元，原樣存成 word，fixup 指向 `data_fd2_animation_ani_decoder_target_size`；組語版寫出 `word ptr`。C 版 uint16 參數指定給 uint16 全域，不檢查範圍 |
| 00036c8a-00036c91 | src/anim/anidec.c:114-115（組語版）、104（可攜 C 版） | 行為相同 | `MOV EAX,[EBP+0xC]`／`MOV [0x52762],EAX`：第 2 個參數原樣存成 dword，fixup 指向 `data_fd2_animation_ani_decoder_dst_buf`。C 版 uint32 轉成 `uint8 *` 指定，32 位元值不變 |
| 00036c92-00036c99 | src/anim/anidec.c:116-117（組語版）、105（可攜 C 版） | 行為相同 | `MOV EAX,[EBP+0x10]`／`MOV [0x52766],EAX`：第 3 個參數原樣存成 dword，fixup 指向 `data_fd2_animation_ani_decoder_palette_buf`。C 版 uint32 轉成 `uint8 *` 指定 |
| 00036c9a-00036c9d | src/anim/anidec.c:118-120、127（組語版）、106（可攜 C 版） | 行為相同 | `MOV ESP,EBP`／`POP EBP` 還原後 `RET`（不帶運算元，cdecl 由呼叫者清堆疊，呼叫者 0x2048F `ADD ESP,0xC`）。組語版兩條逐條相同，`RET` 由編譯器在外層函式結尾補上；沒有回傳值，EAX 留下第 3 個參數，呼叫者 `fd2_play_ani_file_animation_sequence` 不讀。C 版直接返回 |
