# fd2_load_dat_resource

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 000111ba-000111c6 | src/rsrc/rsrc.c:34-37 | 行為相同 | 入口 `PUSH 0x20`、`CALL __CHK` 是編譯器的堆疊探測；保存 EBX、ESI、EDI，沒有區域變數的框架。cdecl、三個堆疊參數在入口 +4～+0xC，呼叫者清除（`watcom_abi.md`）。重建版的序言逐條相同 |
| 000111c7-000111d5 | src/rsrc/rsrc.c:39-41 | 行為相同 | 第 2 個參數（`[ESP+0x14]`，入口 +8）讀進 EBX，`TEST EBX,EBX`、`JZ`：不是 0 時以它呼叫 free（0x37416，cdecl 一個參數）。src/ 的 `buf != 0` 對 32 位元值同為 `TEST`；參數之後被重新指定，所以編譯器在這裡就把它放進 EBX |
| 000111d8-000111ed | src/rsrc/rsrc.c:43-44 | 行為相同 | 推入 0x500DE（字串 "rb"）與第 1 個參數（`[ESP+0x14]`，前一個 PUSH 之後是入口 +4），呼叫 fopen（0x36FCC），回傳的 FILE * 放 ESI；`TEST EAX,EAX`、`JNZ 0x11205`。src/ 的字串字面值由編譯器放進同一個常數段，內容相同 |
| 000111ef-00011200 | src/rsrc/rsrc.c:45-46 | 行為相同 | 開檔失敗：推入第 1 個參數與 0x500E1（"\n\n File not found %s!!! \n\n"）呼叫 printf（0x36DC1），`ADD ESP,8` 後 `JMP 0x1005E`：fd2_load_save_and_init_engine 結尾的 `PUSH 1`、`JMP exit`（0x36DE4），以 1 結束程式、不返回。src/ 直接寫 `exit(1)`；重建版是自己的 `PUSH 1`、`CALL exit`，同樣不返回 |
| 00011205-0001120e | src/rsrc/rsrc.c:52 | 行為相同 | `PUSH 8`、`CALL malloc`（0x36D16），結果放 EBX（與第 2 個參數同一個暫存器，src/ 是同一個變數 `buf`）；不檢查是否為 0，src/ 也不檢查。`2 * sizeof(uint32)` 是 8 |
| 00011211-00011224 | src/rsrc/rsrc.c:53 | 行為相同 | 由右到左推入 0（`SEEK_SET`）、第 3 個參數（`[ESP+0x1C]`，入口 +0xC）`SHL 2` 再 `ADD 6`（`DAT_OFFSET_TABLE_POS`）、ESI，呼叫 fseek（0x375F0，cdecl 三個參數）。乘 4 與加 6 都是 32 位元無號運算，溢位時回捲，src/ 的 `index * 4 + DAT_OFFSET_TABLE_POS` 相同 |
| 00011227-00011232 | src/rsrc/rsrc.c:54 | 行為相同 | 推入 ESI、8、1、EBX，呼叫 fread（0x37072，cdecl 四個參數）：從檔案讀 8 個 1 byte 的元素到緩衝區；不檢查讀到的數量 |
| 00011235-0001123c | src/rsrc/rsrc.c:55-57 | 行為相同 | `MOV EDI,[EBX]`：第 index 項（資源起點）放 EDI；`MOV EAX,[EBX+4]`、`SUB EAX,EDI`：下一項減起點，結果寫入 0x53BFF `data_fd2_resource_last_loaded_resource_size`。32 位元減法，號性不影響結果 |
| 00011241-00011247 | src/rsrc/rsrc.c:58 | 行為相同 | 以 EBX 呼叫 free，釋放 8 byte 的緩衝區 |
| 0001124a-0001125c | src/rsrc/rsrc.c:60-61 | 行為相同 | 推入 0x53BFF 的值呼叫 malloc，結果放 EBX；`TEST EAX,EAX`、`JNZ 0x11278` |
| 0001125e-00011273 | src/rsrc/rsrc.c:62-63 | 行為相同 | 配置失敗：推入第 3 個參數（`[ESP+0x18]`）、第 1 個參數（`[ESP+0x14]`，前一個 PUSH 之後）與 0x500FC（"Out of Memory at Load %s Number:%d!!\n"）呼叫 printf，`ADD ESP,0xC` 後 `JMP 0x1005E` 以 1 結束程式。src/ 的 printf 引數順序相同，之後 `exit(1)` |
| 00011278-00011281 | src/rsrc/rsrc.c:66 | 行為相同 | 推入 0（`SEEK_SET`）、EDI（資源起點）、ESI 呼叫 fseek |
| 00011284-00011293 | src/rsrc/rsrc.c:67 | 行為相同 | 推入 ESI、0x53BFF 的值、1、EBX 呼叫 fread：讀整個資源；不檢查讀到的數量 |
| 00011296-0001129c | src/rsrc/rsrc.c:68 | 行為相同 | 以 ESI 呼叫 fclose（0x37244，cdecl 一個參數） |
| 0001129f-000112a4 | src/rsrc/rsrc.c:69-70 | 行為相同 | `MOV EAX,EBX`：回傳新緩衝區的位址；`POP EDI`、`POP ESI`、`POP EBX`、`RET` 不清除參數（cdecl）。重建版與原版 79 條指令逐條相同 |
