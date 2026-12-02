# fd2_check_char_is_flying

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 0001f183-0001f188 | src/battle/battle.c:284-285 | 行為相同 | `PUSH 0x4`、`CALL __CHK`（0x36CD7）是編譯器的堆疊探測序言，`__CHK` 以 `RET 4` 收掉推入的 4，回來時 ESP 等於入口值；重建版同樣以預設的堆疊探測編譯，序言相同（fixup 指向 `__CHK`） |
| 0001f18d-0001f1a1 | src/battle/battle.c:288 | 行為相同 | `[ESP+4]` 是 `-3s` 堆疊呼叫的第 1 個參數 char_idx，整個 dword 讀入、不做擴展；`SHL 2`、`ADD`、`SHL 4` 得 char_idx×0x50（`sizeof(runtime_char)`，無號 32 位元乘法，溢位照樣截斷），加上 0x53A45 的 dword（fixup 指向 `data_fd2_battle_runtime_char_array_ptr`）得單位指標，對應 `&data_fd2_battle_runtime_char_array_ptr[char_idx]`。重建版把乘積放在 EDX、指標放在 EAX，算出的值相同；沒有範圍檢查，兩邊都沒有 |
| 0001f1a3-0001f1aa | src/battle/battle.c:289 | 行為相同 | `MOVZX` 讀 byte +0x07（`form_id`，uint8）與 0x1C（`CHAR_DAKSE`）比較，相等就跳到 0x1F1C9 回 0，先於職業與種族的判斷；對應 `unit->form_id != CHAR_DAKSE &&` 的短路。重建版以 `CMP byte ptr [EAX+7],0x1C` 直接比 byte，零擴展後比 dword 與直接比 byte 的相等判斷相同 |
| 0001f1ac-0001f1b3 | src/battle/battle.c:290 | 行為相同 | `MOVZX` 讀 byte +0x20（`job_id`，uint8）與 0x13（`JOB_DRAGON_KNIGHT`）比較，相等就跳到 0x1F1C3 回 1；對應 `\|\|` 的第一項，成立後不再讀種族 |
| 0001f1b5-0001f1c1 | src/battle/battle.c:291-292 | 行為相同 | `MOVZX` 讀 byte +0x1F（`race_id`，uint8）到 EAX，等於 4（`RACE_DRAGONKIN`）跳到 0x1F1C3，等於 5（`RACE_DEMON`）落到 0x1F1C3，都不是才跳到 0x1F1C9；對應 `\|\|` 的後兩項，都是相等比較、沒有號性問題。原版只讀一次這個 byte，重建版為兩個比較各讀一次（`CMP byte ptr [EAX+0x1F],4`、`CMP byte ptr [EAX+0x1F],5`）：讀的是同一個一般記憶體 byte，兩次讀取之間沒有寫入、沒有呼叫，讀取本身沒有副作用，結果相同 |
| 0001f1c3-0001f1c8 | src/battle/battle.c:293 | 行為相同 | `MOV EAX,1`、`RET`：回傳值 1 在 EAX；`RET` 不清除參數，由呼叫者清除（`-3s` 堆疊呼叫，`watcom_abi.md`）。到這裡為止沒有任何全域寫入、I/O 或亂數抽取 |
| 0001f1c9-0001f1cb | src/battle/battle.c:295-296 | 行為相同 | `XOR EAX,EAX`、`RET`：`form_id` 是 0x1C，或職業與種族三個條件都不成立時回傳 0。函式沒有迴圈、沒有呼叫（序言的 `__CHK` 除外）、沒有寫入 |
