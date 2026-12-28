# tools/emu/spec.md

判斷者：agent
commit：195bd1721

## L5-5 1:c28e3013b665

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 規格是第一個 ` ```emu ` 區塊，圍欄寫在行首 | repo tools/emu/emu.py:278-281；run 以 `emu.parse_spec` 解析縮排的圍欄與有兩個區塊的文字：前者回報沒有區塊，後者取第一個 | 保留 | |
| 每行一項，`#` 到行尾是註解；數字可寫十進位或 `0x` 十六進位，章與 `maxsteps` 只能寫十進位 | repo tools/emu/emu.py:141-149,253-275,283-288,335-336；run 以 `emu.parse_spec` 解析 `arg 0x10,3 # c` 成功，`maxsteps 0x10`、`snapshots 0x2` 被拒絕 | 保留 | |
| `HEX` 是逐 byte 的十六進位字串，不加 `0x` | repo tools/emu/emu.py:310-313；run 以 `emu.parse_spec` 解析 `patch a+0=0x12` 被拒絕，`patch a+4=C3c3` 成功 | 修改 | 新增：原本只說數字可寫 `0x`，照著寫 `patch` 的值會被拒絕 |
| 必須有 `function` 與至少一個起始快照 | repo tools/emu/emu.py:341-342；run 以 `emu.parse_spec` 解析沒有快照的規格被拒絕 | 保留 | |

## L7-20 14:f00a9f16e127

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| `function` 必須是第一行 | repo tools/emu/emu.py:290-294；run 以 `emu.parse_spec` 解析 `snapshots` 在前的規格被拒絕 | 保留 | |
| `returns` 的各種值比對的位元數，預設 `value` | repo tools/emu/emu.py:106-107,242,728-731 | 保留 | |
| `snapshots` 是待命快照的章，後一行取代前一行 | repo tools/emu/emu.py:141-158,299-300；run 以 `emu.parse_spec` 解析 `1-3` 與 `5` 兩行，結果只有第 5 章 | 保留 | |
| `snapshot` 是補拍的狀態快照，路徑相對 repo 根目錄，可寫多行，可與 `snapshots` 並列 | repo tools/emu/emu.py:301-305；repo tools/state_snap/state_snap.py:165-171；run 以 `emu.parse_spec` 解析 `snapshot`、`snapshots` 混合的規格，都保留 | 修改 | 補上補拍規格寫法的連結 |
| `arg 值`：依序每個參數一行，取每個值，不能重複、不超過 32 位元，負值寫成 uint32 | repo tools/emu/emu.py:253-268,306-307；run 以 `emu.parse_spec` 解析 `1,1`、`0x100000000`、`-1` 都被拒絕 | 保留 | |
| `arg buf`：初值為 0、0x100000 bytes，從 0 起算稱為 `bufN` | repo tools/emu/emu.py:90,561-567；repo tools/emu/EmuRun.java:7-9,114 | 保留 | |
| `seed` 每次執行前設定亂數種子，不超過 16 位元，不寫就不改 | repo tools/emu/emu.py:91,308-309,664-669；src src/include/battle.h:333 data_fd2_shared_rng_seed；run 以 `emu.parse_spec` 解析 `seed 0x10000` 被拒絕 | 保留 | |
| `patch` 每次執行前在兩邊寫入全域、函式、指標全域所指的位址或參數的緩衝區 | repo tools/emu/emu.py:310-313,353-360,419-421,502-517,659-660；repo tools/emu/symbols.py:40-46；repo tools/emu/EmuRun.java:235-243；run 以 `emu.parse_spec` 解析超出緩衝區的 `patch buf0+0xfffff=0102` 被拒絕 | 修改 | 補上不能寫到緩衝區之外，工具會拒絕 |
| `owner` 的值必須指向使用中的堆積區塊，一個區塊只能有一個擁有者，區塊算遊戲資料 | repo tools/emu/emu.py:407-413,460-462；repo tools/wgd/snapshot.py:287-297 | 保留 | |
| `pointer` 欄位換成與佈局無關的記號，`*` 後面必須是 `owner` 列出的名稱 | repo tools/emu/emu.py:332-334,350-352,465-480,549-555；run 以 `emu.parse_spec` 解析沒有 `owner` 的 `pointer *a+0` 被拒絕，`pointer buf0+4` 成功 | 保留 | |
| `stub` 一個函式一行，不能是受測函式 | repo tools/emu/emu.py:314-329；run 以 `emu.parse_spec` 解析重複的與受測函式自己的 `stub`，都被拒絕 | 保留 | |
| `maxsteps` 預設 2000000 | repo tools/emu/emu.py:250,335-336；repo tools/emu/EmuRun.java:309 | 保留 | |

## L22-22 1:5dfa1c1e1baa

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 位移不能省略 | repo tools/emu/emu.py:236,271-275；run 以 `emu.parse_spec` 解析 `patch a=00` 與 `pointer a` 都被拒絕 | 保留 | |

## L24-24 1:0a76fcca6f88

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 執行所有組合，種子在最內層；鍵的寫法 | repo tools/emu/emu.py:561-570；run `emu.run_keys` 對參數 10～11、一個緩衝區、種子 0 與 17 產生 `a,buf1,0`、`a,buf1,11`、`b,buf1,0`、`b,buf1,11`，沒有種子時結尾是 `-` | 保留 | |
| 每次執行互不影響 | repo tools/emu/EmuRun.java:43-44,232-256,325-327 | 保留 | |

## L26-26 1:af60e466974b

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| `patch` 可把函式入口改成直接返回，自己清堆疊的函式要用對應的 `RET n` | repo rebuild_info/records/emulation/fd2_init_runtime_char_for_battle.md；ghidra 0x11019-0x111B9 fd2_load_map_sprites_to_cache；repo tools/emu/emu.py:502-517 | 保留 | |

## L30-30 1:aca37a384b5c

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 模擬器不執行軟體中斷與 I/O 埠指令，走到就以 `fault` 結束 | repo tools/emu/EmuRun.java:223-226,310-313；run 以 `emu.run_function` 模擬 CH02 的 `outp` 與 `fd2_load_dat_resource`（不換替身），兩邊都是 `fault`，訊息分別是沒有實作 `out` 與 `swi` | 修改 | 原寫「模擬器做不到 DOS 檔案 I/O 與 I/O 埠」；補上真正的界線與結束狀態 |
| BIOS tick 不會前進 | ghidra 0x13460-0x13487 fd2_wait_one_bios_tick；run 以 `emu.run_function` 模擬 CH02 的 `fd2_wait_n_bios_ticks`，兩邊都以 `maxsteps` 結束 | 保留 | |
| 過場類的計算類函式把讀檔、等 tick、寫 VGA 埠、播音效的 callee 換成替身，兩邊都換，其他 callee 照常執行 | repo rebuild_info/verification.md:338-341；repo tools/emu/emu.py:610-632,647-658；repo tools/emu/EmuRun.java:263-308 | 保留 | |
| `malloc` 在快照的堆積有空間時照常執行，要向 DOS 擴充堆積時才 `fault`，這時換成 `alloc` | ghidra 0x36D26-0x36D97 _nmalloc；ghidra 0x3D58A-0x3D58F；ghidra 0x142F9,0x1430A,0x1437C fd2_ai_score_physical_attack；repo rebuild_info/records/emulation/fd2_ai_score_physical_attack.md:14；run 以 `emu.run_function` 模擬 CH02 的 `malloc`：0x10～0x10000 bytes 兩邊都是 `ok`，0x32A00 以上兩邊都在軟體中斷 `fault` | 修改 | 原本把「配置記憶體」列為一定要換成替身的 callee；實際上小區塊照常執行，AI 評分函式的規格就沒有換 `malloc` |

## L32-37 6:579c441ec790

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| `stub 函式` 直接返回，`EAX` 不變 | repo tools/emu/EmuRun.java:22-25,266-308 | 保留 | |
| `eax=值`、`eax=bufN` 設定 `EAX` | repo tools/emu/emu.py:319-324,345-349,627-628；repo tools/emu/EmuRun.java:271 | 保留 | |
| `alloc` 回傳內容為 0 的新區塊，大小是第 1 個參數，用於 `malloc` | repo tools/emu/EmuRun.java:27,272-287,301,325-327；ghidra 0x36D16-0x36D25 malloc | 保留 | |
| `dat` 依檔名與編號載入真實資源，大小寫進全域，第 2 個參數不處理 | repo tools/emu/EmuRun.java:28-33,120-127,275-301；repo tools/emu/emu.py:616-622,629-630；repo tools/emu/test_emu.py:517-560；ghidra 0x111BA-0x112A4 fd2_load_dat_resource；ghidra 0x53BFF data_fd2_resource_last_loaded_resource_size | 保留 | |

## L39-39 1:47efdc439096

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 要清的堆疊量由機器碼算出，有間接 `JMP` 而算不出來的函式被拒絕 | repo tools/emu/emu.py:573-607,626；run `emu.ret_pop` 對 `RET 8` 得 8，對 `JMP EAX` 與跳躍表的 `JMP` 都拒絕 | 保留 | |
| 經函式指標表呼叫到的函式一樣會被換掉 | repo tools/emu/EmuRun.java:263-267 | 保留 | |

## L40-40 1:f0284020807d

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 用了 `alloc` 或 `dat` 時 `free` 也要換成替身，因為不是 Watcom 堆積的區塊 | repo tools/emu/emu.py:98-99；repo tools/emu/EmuRun.java:285-301；repo tools/wgd/snapshot.py:287-297；ghidra 0x37426-0x3744A；run 以 `emu.run_function` 對配置區的位址模擬 `free`，它讀了區塊前面的 4 bytes | 修改 | 補上真正的 `free` 會讀到什麼，說明為什麼不能照常執行 |

## L41-41 1:3f1ad872571f

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 受測函式本體自己讀 tick 或 I/O 埠的迴圈換不掉 | repo tools/emu/emu.py:327-328；repo tools/emu/EmuRun.java:309-313；run 以 `emu.run_function` 模擬 CH02 的 `fd2_wait_n_bios_ticks` 與 `outp`，分別以 `maxsteps` 與 `fault` 結束 | 修改 | 原寫「會以 `maxsteps` 或 `fault` 結束」，沒有說哪一種對應哪一個 |
| 直接用 `fopen`／`fread` 讀檔的 callee 只能整個換成 `stub` | repo tools/emu/emu.py:104,314-329；repo tools/emu/EmuRun.java:272-300 | 保留 | |

## L42-42 1:5781ec16567e

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 規格正文要寫明每個被換掉的函式的呼叫位址與不影響比對的理由，包括以 `patch` 換掉的 | repo rebuild_info/records/emulation/fd2_execute_combat_hit_cinematic.md；repo rebuild_info/records/emulation/fd2_init_runtime_char_for_battle.md | 保留 | |

## L44-44 1:dcca3f3a31e4

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 三份實例各示範替身、緩衝區參數、擁有者與指標欄位 | repo tests/emu/fd2_execute_special_attack_skill.md；repo tests/emu/fd2_calculate_combat_hit_outcome.md；repo tests/emu/fd2_ai_score_physical_attack.md | 修改 | 純文字路徑改成 Markdown 連結 |
