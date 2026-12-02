# fd2_dpmi_lock_region

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 00036284-0003628b | src/util/dpmi.c:103-107 | 行為相同 | `SUB ESP,0x38` 配置兩個 0x1C byte 的 union REGS（輸入在框架 −0x38、輸出在 −0x1C），沒有 `CALL __CHK`，與 src/ 的 `#pragma off (check_stack)` 相符；cdecl 從入口 +4、+8 取 region_start（EDX）與 region_end（EBX），呼叫者以 `ADD ESP,0x8` 清除（`watcom_abi.md`）。原版把 EBX 當暫存用而不保存，重建版多一對 `PUSH EBX`／`POP EBX`，保存的暫存器只多不少，呼叫者看到的結果相同 |
| 0003628f-00036297 | src/util/dpmi.c:109 | 行為相同 | `CMP EDX,EBX`、`JNC` 是無號比較：region_start < region_end 時基底（EAX）取 region_start，否則（含相等）取 region_end；src/ 兩個參數都是 uint32，`<` 為無號，相等時同樣取 region_end |
| 00036299-0003629b | src/util/dpmi.c:110 | 行為相同 | 第二個 `JNC` 沿用 0x3628F 的旗標（中間的 MOV、JMP 不改旗標）：region_start >= region_end 時較大端（EDX）保留 region_start，否則改成 region_end；與 src/ 的 `>=` 無號比較相同 |
| 0003629d-0003629f | src/util/dpmi.c:110-111 | 行為相同 | 長度 = 較大端 − 基底 + 1，32 位元無號運算，兩端都含在區域內；兩端為 0 與 0xFFFFFFFF 時兩邊同樣繞回 0 |
| 000362a0-000362a0 | src/util/dpmi.c:112 | 原本不同、已由行為修正 commit「src/util/dpmi.c: 行為修正——fd2_dpmi_lock_region、fd2_dpmi_unlock_region 不再清零輸入 union REGS（第 36 張）」修正 | 輸入區塊 +0x0（x.eax）寫入功能號 0x600＝`DPMI_LOCK_LINEAR_REGION`。原版在這之前沒有清零輸入區塊，+0xC（edx）與 +0x18（cflag）保持堆疊殘值；src/ 原本先 `memset` 整個區塊，已刪除，現在兩邊都只寫 eax、ebx、ecx、esi、edi 五欄 |
| 000362a7-000362ac | src/util/dpmi.c:113 | 行為相同 | 基底邏輯右移 16（`SHR`，uint32 的 `>>` 為無號移位）寫進輸入區塊 +0x4（x.ebx）；0x362A7 是 fd2_dpmi_unlock_region 由 0x36314 跳入的共用尾段起點，重建版的編譯結果同樣在這一句合併 |
| 000362b0-000362b5 | src/util/dpmi.c:114 | 行為相同 | 基底 `AND 0xFFFF` 取低 16 bit 寫進輸入區塊 +0x8（x.ecx） |
| 000362b9-000362be | src/util/dpmi.c:115 | 行為相同 | 長度邏輯右移 16 寫進輸入區塊 +0x10（x.esi） |
| 000362c2-000362c8 | src/util/dpmi.c:116 | 行為相同 | 長度 `AND 0xFFFF` 取低 16 bit 寫進輸入區塊 +0x14（x.edi） |
| 000362cc-000362dd | src/util/dpmi.c:117 | 行為相同 | 依序推入輸出區塊位址（框架 −0x1C）、輸入區塊位址（推入一個值後 `[ESP+0x4]` 即框架 −0x38）、0x31＝`INT_DPMI`，呼叫 int386（0x36D98，cdecl `int386(int_no, in_regs, out_regs)`），`ADD ESP,0xC` 由呼叫者清除；回傳值不用。副作用只有這一次 INT 31h |
| 000362e0-000362e8 | src/util/dpmi.c:118 | 行為相同 | 讀輸出區塊 +0x18（x.cflag，`[ESP+0x34]` 即框架 −0x4）與 0 比較，`SETZ AL` 後 `AND EAX,0xFF` 擴成 int：cflag 為 0 回傳 1，否則 0；重建版以 `MOVZX EAX,AL` 擴展，結果相同 |
| 000362ed-000362f0 | src/util/dpmi.c:119 | 行為相同 | 釋放 0x38 byte 的框架後 `RET`，不清除參數（cdecl） |
