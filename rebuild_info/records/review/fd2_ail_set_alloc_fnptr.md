# fd2_ail_set_alloc_fnptr

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 0003615e-0003615e | src/util/misc.c:44-49 | 原本不同、已在行為修正 commit「fd2_ail_set_alloc_fnptr 行為修正——拿掉原版沒有的堆疊探測」修正 | 入口第一條就是 `MOV EAX,[0x52758]`，沒有 `PUSH n`、`CALL __CHK`（0x36CD7）的堆疊探測；重建版原本多了 `PUSH 4`、`CALL __CHK`，改以 `#pragma off (check_stack)`／`#pragma on (check_stack)` 只對這個函式關掉探測。這條指令把 `data_ail_alloc_fnptr`（0x52758，dword，fixup 指向 `ailv3.lib` 定義的這個全域）的舊值讀進 EAX，對應 `old_fnptr = (uint32)data_ail_alloc_fnptr`，指標轉 uint32 不改變位元 |
| 00036163-00036167 | src/util/misc.c:45, 50 | 行為相同 | 函式沒有調整 ESP，`[ESP+4]` 是 cdecl 的第 1 個堆疊參數 new_fnptr（dword），讀進 EDX 後原樣寫回 0x52758；轉型成 `void *(*)(uint32)` 不改變位元。唯一的副作用是這一筆全域寫入，沒有呼叫、沒有條件分支 |
| 0003616d-0003616d | src/util/misc.c:51-52 | 行為相同 | `RET` 不清除參數（cdecl，`watcom_abi.md`），回傳值是 EAX 中寫入前的舊指標，對應 `return old_fnptr` |
