# 模擬規格的寫法

## 規格

規格是 markdown 檔中的第一個 ` ```emu ` 區塊（圍欄寫在行首）。每行一項，`#` 到行尾是註解。數字可寫十進位或 `0x` 十六進位；章與 `maxsteps` 只能寫十進位；`HEX` 是逐 byte 的十六進位字串，不加 `0x`。必須有 `function` 與至少一個起始快照。

| 寫法 | 意思 |
| --- | --- |
| `function 名稱` | 受測函式，必須是第一行 |
| `returns value`、`32`、`16`、`8`、`void` | 比對 `EAX` 的低幾個位元：`value` 與 `32` 全比，`16` 只比 `AX`，`8` 只比 `AL`，`void` 不比；預設 `value`。依呼叫端怎麼用回傳值決定 |
| `snapshots 章` | 起始快照（待命）的章，如 `1-30`、`1,5`。只寫一行，後一行取代前一行 |
| `snapshot 規格.md` | 起始快照是 `tools/state_snap/` 依這份補拍規格（相對 repo 根目錄）拍的狀態快照，寫法見 [`tools/state_snap/spec.md`](../state_snap/spec.md)；可寫多行，可與 `snapshots` 並列 |
| `arg 值` | 依序每個參數一行，取列出的每個值：`3`、`0-20`、`0-9,0xFFFFFFF6-0xFFFFFFFF`。同一行的值不能重複、不超過 32 位元；負值寫成 uint32 |
| `arg buf` | 這個參數是測試緩衝區的位址，緩衝區初值為 0、大小 0x100000 bytes。第 N 個參數（從 0 起算）的緩衝區稱為 `bufN` |
| `seed 值` | 每次執行前把 `data_fd2_shared_rng_seed` 設成每個值，寫法同 `arg`，不超過 16 位元；不寫就不改種子 |
| `patch 名稱+位移=HEX`、`patch *名稱+位移=HEX`、`patch bufN+位移=HEX` | 每次執行前在兩邊寫入：全域（或函式）、指標全域所指的位址、第 N 個參數的緩衝區（必須是 `arg buf`，不能寫到緩衝區之外） |
| `owner 名稱` | 堆積擁有者：這個指標全域所指的堆積區塊算遊戲資料。值必須指向使用中的堆積區塊，一個區塊只能有一個擁有者 |
| `pointer 名稱+位移`、`pointer *擁有者+位移`、`pointer bufN+位移` | 32 位元指標欄位，換成與佈局無關的記號再比；`*` 後面必須是 `owner` 列出的名稱 |
| `stub 函式 [eax=值｜eax=bufN｜alloc｜dat]` | 替身，見「替身」；一個函式一行，不能是受測函式 |
| `maxsteps N` | 每次執行的步數上限，預設 2000000 |

位移不能省略，沒有時寫 `+0`。

執行的是各參數值與種子的所有組合，種子在最內層；每次執行互不影響。報告中的鍵是各參數值（十六進位或 `bufN`）與種子以逗號相接，沒有種子時最後是 `-`。

`patch` 也可以把函式的入口改成直接返回（例如 `patch fd2_load_map_sprites_to_cache+0=33c0c3`，自己清堆疊的函式要用對應的 `RET n`）；一般用 `stub` 就好。

## 替身

模擬器不執行軟體中斷（DOS 檔案 I/O、向 DOS 要記憶體）與 I/O 埠指令，走到就以 `fault` 結束；BIOS tick 也不會前進。過場類的計算類函式會呼叫到讀檔、等 tick、寫 VGA 埠、播音效的 callee，要把它們換成替身，兩邊都換，計算用到的 callee 照常執行。`malloc` 只要快照的堆積還有夠大的空間就能照常執行；配置的區塊大到要向 DOS 擴充堆積時才會 `fault`，這時換成 `alloc`。

| 寫法 | 呼叫到時 | 用在 |
| --- | --- | --- |
| `stub 函式` | 直接返回，`EAX` 維持呼叫當時的值 | 等待、畫面、音效、`free` |
| `stub 函式 eax=值`、`eax=bufN` | 直接返回並設定 `EAX` | 呼叫者會用回傳值的函式 |
| `stub 函式 alloc` | 回傳一塊新的、內容為 0 的區塊，大小是第 1 個參數 | `malloc` |
| `stub 函式 dat` | 依第 1 個參數的檔名與第 3 個參數的編號，從真實的遊戲檔載入資源到新區塊並回傳，大小寫進 `data_fd2_resource_last_loaded_resource_size`；第 2 個參數（要先釋放的舊緩衝區）不處理 | `fd2_load_dat_resource` |

- 自己清堆疊的函式由工具從機器碼算出要清的量；有間接 `JMP` 而算不出來的函式會被拒絕。經函式指標表呼叫到的函式一樣會被換掉。
- 用了 `alloc` 或 `dat` 時 `free` 也要換成替身：這些區塊不是 Watcom 堆積的區塊，真正的 `free` 會把區塊前面的 4 bytes 當成大小欄來讀。
- 替身只換掉 callee。受測函式本體自己讀 tick 或 I/O 埠的迴圈換不掉：等 tick 的以 `maxsteps` 結束，碰 I/O 埠的以 `fault` 結束；直接用 `fopen`／`fread` 讀檔的 callee 只能整個換成 `stub`。
- 規格正文要寫明每個被換掉的函式（包括以 `patch` 換掉的）在受測函式中的呼叫位址，以及它的結果為什麼不影響要比對的東西。

實例：[`fd2_execute_special_attack_skill.md`](../../tests/emu/fd2_execute_special_attack_skill.md)（替身）、[`fd2_calculate_combat_hit_outcome.md`](../../tests/emu/fd2_calculate_combat_hit_outcome.md)（緩衝區參數）、[`fd2_ai_score_physical_attack.md`](../../tests/emu/fd2_ai_score_physical_attack.md)（擁有者與指標欄位）。
