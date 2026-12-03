# fd2_dpmi_unlock_region

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 000362f1-000362f8 | src/util/dpmi.c:150-154 | 行為相同 | `SUB ESP,0x38` 配置兩個 0x1C byte 的 union REGS（輸入在框架 −0x38、輸出在 −0x1C），沒有 `CALL __CHK`，與 src/ 的 `#pragma off (check_stack)` 相符；cdecl 從入口 +4、+8 取 region_start（EDX）與 region_end（EBX），呼叫者（如 0x3C6E7 之後的 `ADD ESP,0x8`）清除堆疊（`watcom_abi.md`）。原版把 EBX 當暫存用而不保存，與原型的 `modify [eax ebx ecx edx]` 相符；重建版的指令與原版逐條相同 |
| 000362fc-00036304 | src/util/dpmi.c:156 | 行為相同 | `CMP EDX,EBX`、`JNC` 是無號比較：region_start < region_end 時基底（EAX）取 region_start，否則（含相等）取 region_end；src/ 兩個參數都是 uint32，`<` 為無號 |
| 00036306-00036308 | src/util/dpmi.c:157 | 行為相同 | 第二個 `JNC` 沿用 0x362FC 的旗標：region_start >= region_end 時較大端（EDX）保留 region_start，否則改成 region_end |
| 0003630a-0003630c | src/util/dpmi.c:157-158 | 行為相同 | 長度 = 較大端 − 基底 + 1，32 位元無號運算，兩端都含在區域內 |
| 0003630d-0003630d | src/util/dpmi.c:159 | 原本不同、已由行為修正 commit「src/util/dpmi.c: 行為修正——fd2_dpmi_lock_region、fd2_dpmi_unlock_region 不再清零輸入 union REGS（第 36 張）」修正 | 輸入區塊 +0x0（x.eax）寫入功能號 0x601＝`DPMI_UNLOCK_LINEAR_REGION`。原版在這之前沒有清零輸入區塊，+0xC（edx）與 +0x18（cflag）保持堆疊殘值；src/ 原本先 `memset` 整個區塊，已刪除 |
| 00036314-00036314 | src/util/dpmi.c:160-166 | 行為相同 | `JMP 0x362A7` 跳進 fd2_dpmi_lock_region 的共用尾段，此時 ESP 為入口 −0x38、EAX 是基底、EDX 是長度，與 lock 走到 0x362A7 時的狀態只差輸入區塊 +0x0 的功能號。尾段把基底拆成 x.ebx（高 16 bit）與 x.ecx（低 16 bit）、長度拆成 x.esi 與 x.edi，以 `int386(INT_DPMI, &in_r, &out_r)` 呼叫 INT 31h，回傳 `out_r.x.cflag == 0`，逐段對照見 `fd2_dpmi_lock_region.md` 的 0x362A7 起各段；src/ 把這幾句照寫一次，重建版的編譯結果同樣以 `JMP` 併進 fd2_dpmi_lock_region 的同一處 |
