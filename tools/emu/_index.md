# emu — 函式級模擬差分

第 2 層驗證：原版與重建版的同一個函式，各自從載入同一份戰場起點存檔後的快照出發，以同一份符號化的輸入規格在 Ghidra 的模擬器中大量執行，比對回傳值、遊戲資料的寫入與讀到的輸入。哪些函式要做這一層、輸入怎麼取，由判斷者依 asm 決定（`rebuild_info/records/emulation/`）；工具只執行與比對。

| 檔案 | 內容 |
| --- | --- |
| `emu.py` | 命令列：`snap` 拍戰場起點快照並轉成模擬器輸入，`run` 依規格在兩邊模擬一個函式並比對 |
| `layout.py` | 定出跑的那支 EXE 的每個 LE 物件在快照 RAM 中的執行時基底，並把整個 code 物件重定位後與 RAM 逐 byte 比對 |
| `symbols.py` | 一邊的符號表（函式入口、有範圍的資料項目）：原版取自 Ghidra，重建版取自 wlink map；把位址命名成「名稱 + 位移」，也把名稱解析成位址 |
| `EmuSymbols.java` | Ghidra script：匯出 FD2.LE 的函式、已定義資料與標籤，只讀 |
| `EmuRun.java` | Ghidra script：通用模擬器，依工作檔從一份 RAM 執行同一個函式多次，記錄每次的寫入與 live-in，只讀 |
| `test_emu.py` | 測試（見下） |

## 快照

`emu.py snap [--chapters 1-30] [--sides orig,rebuild] [--exe E --map M] [--jobs 4]`

- 每章一張：`tests/saves/battle/chNN.sav` 以 `tools/wgd/dosrun.py`（固定 cycles、送鍵 TSR）執行 `tools/wgd/macro.py` 的讀檔序列 `LOAD`，再靜置 500 tick；取這個靜置檢查點（戰場第一次等待指令，已讀鍵數 = `LOAD` 的鍵數）判定穩定的那張快照。快照必須在該章（章節 id 從 0 起算，CH01 = 0）的第 1 回合、play-active 為 1。
- 輸出在 `workspace/emu/snap/<side>/`：`chNN.ram.gz` 是客體 RAM（位移 = 線性位址），`chNN.json` 是物件配置、重定位檢查、跑的 EXE 的 SHA-1，以及 `tools/wgd/snapshot.py` 在同一刻讀出的遊戲狀態。原始快照轉換後刪除。
- 重建版預設從目前的 src/ 建置（附 map），EXE 與 map 複製到 `workspace/emu/snap/rebuild/`；快照只對這支 EXE 有效，換了重建版再拍時舊的重建版快照整批刪除。`run` 會確認每張快照的 SHA-1 與現在的 EXE 相同。
- 同一章兩邊的遊戲狀態必須完全相同，否則 `snap` 失敗。目前的 src/ 建置出的重建版與原版，30 章都通過重定位驗證與兩邊狀態相同的檢查。輸入是否真的相同，另由比對時的 live-in 一致性逐次檢查。

### 重定位驗證（`layout.py`）

遊戲在 DOS/4GW 下是平面、無分頁，線性位址就是實體位址。code 物件裡每筆 fixup 在執行時的值都是「目標物件的執行時基底 + 目標位移」，由此替每個物件投票出基底，必須全票一致，而且要與 `tools/wgd/snapshot.py` 以內容簽章找到的位置相同。接著把整個 code 物件從 EXE 自己的 byte 重定位到這些基底，與 RAM 逐 byte 比對。唯一允許不同的是 Watcom CRT 啟動時存進 code 物件的資料段選擇子 word：`_cstart_` 寫入、`__GETDS` 以 `MOV DS,CS:[addr]` 讀回；它的位址從 `__GETDS` 的指令與 fixup 解出，不寫死。原版有三個物件（code、DGROUP、FAR_DATA），重建版兩個（FAR_DATA 併入 DGROUP），所以同名全域兩邊位址不同，一律以名稱對應。

## 模擬

`emu.py run 函式 [--spec 檔案.md] [--chapters 2,5] [--mutate-rebuild 名稱+位移=HEX]`

- 兩邊都以 `EmuRun.java` 在 FD2.LE program 上執行。program 只提供語言（`x86:LE:32:watcom`）：整份 16 MB RAM 先寫進模擬器，所以執行的指令與讀到的資料都來自該邊的快照。重建版不必匯入 Ghidra。
- 名稱在 Python 端逐邊解析：原版的符號由 `EmuSymbols.java` 每次重新匯出，重建版取自快照目錄裡那份 map（`symbols.py`）。原版的已定義資料命名其中每個 byte（資料內部的舊標籤不算）；重建版 map 的資料符號延伸到下一個符號為止，但不超過原版同名資料的長度，因為檔案層級的 static 不進 map。
- 兩個 CRT 全域兩邊名稱不同（堆疊下限：原版 `data_crt_stk_check_stack_limit`、重建版 `_STACKLOW`；堆疊上限：原版 `data_crt_bootstrap_esp_at_entry`、重建版 `_STACKTOP`），`emu.py` 的 `CRT_ALIAS` 是對照表。進入時 ESP 在堆疊上限下 0x100、16 byte 對齊，`[ESP]` 是返回哨兵 0xFFFFFFF0，參數依 cdecl 放在 `[ESP+4]` 起；返回到哨兵就結束。
- 每次執行記錄每個被寫過的 byte 的最終值（不只記「有改變」的），以及 live-in：在這次執行中先讀後寫的 byte 與讀到的值。堆疊與 code 物件不記錄。每次執行後把寫過的 byte 還原，各次互不影響。
- `__CHK` 的 `XCHG [ESP+4],EAX` 帶 `LOCK`／`UNLOCK` 特殊 p-code，註冊成空操作。軟體中斷、I/O 埠等模擬器做不到的指令以 `fault` 結束，不會誤判為通過。
- 輸出在 `workspace/emu/out/<函式>/`：每章每邊的工作檔（`.job`）、模擬輸出（`.tsv`）與比對報告（`chNN.report.json`）。

### 分類與比對

每個記錄到的 byte 分成：

| 類別 | 內容 | 比對 |
| --- | --- | --- |
| 遊戲資料 | `data_fd2_` 全域（`名稱+位移`）、判斷者指定的堆積擁有者所指的區塊（`*擁有者+位移`，區塊範圍取自 Watcom near heap 區塊前 4 byte 的大小欄位）、測試提供的緩衝區參數（`bufN+位移`） | 比 |
| 其他 | CRT／AIL 全域、沒有名稱的 static、其他堆積 | 只計數 |

- 只有判斷者列出的指標欄位會把 4 byte 改寫成與佈局無關的記號（`&名稱+位移`、`&*擁有者+位移`、`&函式+位移`），其餘一律原值比對；不憑數值猜指標。
- 每次執行：兩邊的狀態都要是 `ok`；回傳值依規格比對 EAX 的低位元（`void` 不比）；遊戲資料的寫入要相等，扣掉例外紀錄 `## 函式級模擬差分` 表列出的全域；遊戲資料的 live-in 要一致：兩邊都讀的位置值相同，只有一邊讀的位置要在另一邊有同樣的起始值（快照的值，或該次執行開始前 `patch` 與種子寫入的值；編譯結果本來就會讀得不一樣多）。另一邊沒有這個名稱的位置只計數、不檢查，這是比對的盲點：原版有、src/ 沒有對應的資料，以及重建版檔案層級的 static（不進 map），都落在這裡。
- 報告另列兩邊各自的狀態計數、相異結果數（不含亂數種子的寫入）與兩邊的步數範圍。全部執行都通過，結束碼才是 0。
- `--mutate-rebuild` 只在重建版那邊額外寫入，用來確認比對真的抓得到差異。

## 規格

規格是 markdown 檔中的第一個 ` ```emu ` 區塊，預設讀 `rebuild_info/records/emulation/<函式>.md`。每行一項，`#` 到行尾是註解；數字可寫十進位或 `0x` 十六進位：

| 寫法 | 意思 |
| --- | --- |
| `function 名稱` | 必須是第一行 |
| `returns value`、`returns 8`、`returns 16`、`returns void` | 回傳值是 EAX 的低幾個位元：`value`（同 `32`）全比、`8` 只比 AL、`16` 只比 AX、`void` 不比；判斷者依呼叫端怎麼用回傳值決定，預設 `value` |
| `snapshots 2` | 起始快照的章：`1-30`、`1,5` 等 |
| `arg 0-20`、`arg 3`、`arg buf` | 依序每個參數一行，取範圍內每個值；`buf` 是測試提供的輸出緩衝區（第 i 個參數在 RAM 之後 `0x1000000 + i × 0x100000`，初值為 0） |
| `seed 0-63` | 每次執行前把 `data_fd2_shared_rng_seed` 設成範圍內每個值；不寫就不改種子 |
| `patch 名稱+位移=HEX`、`patch *擁有者+位移=HEX` | 每次執行前寫入 |
| `owner 名稱` | 判斷者指定的堆積擁有者，值必須指向使用中的堆積區塊，一個區塊只能有一個擁有者 |
| `pointer 名稱+位移`、`pointer *擁有者+位移` | 判斷者指定的 32 位元指標欄位 |
| `maxsteps N` | 每次執行的指令上限，預設 2000000 |

執行順序是各參數值的所有組合，最後一層是種子；執行的鍵是各參數值（十六進位或 `bufN`）與種子以逗號相接，沒有種子時是 `-`。

`tests/emu/` 的三份規格重現試做的三個函式（[規劃票 05](../../.scratch/src-ghidra-refine/issues/05-function-emulation-differential-prototype.md)），都從 CH02 快照出發：

| 規格 | 執行數 | 結果 |
| --- | --- | --- |
| `fd2_calc_magic_damage` | 21 目標 × 36 法術 × 64 種子 = 48384 | 全部一致，4460 種相異結果 |
| `fd2_calculate_combat_hit_outcome` | 21 × 21 × 64 = 28224 | 全部一致（含 24 byte 輸出緩衝區），108 種相異結果 |
| `fd2_ai_score_physical_attack` | 21 單位 × 3 陣營 = 63 | 排除 `data_fd2_battle_pathfind_step_stack`（例外紀錄 `pathfind-step-stack-scratch.md`）後全部一致，29 種相異結果；不排除時 45 組不一致，全部只差在這張表 |

## 測試

`python tools/emu/test_emu.py`：需要 DOSBox-X、Watcom、LLVM（送鍵 TSR）與開著 FD2.LE 的 Ghidra。每次從 src/ 建置重建版、在清空的 `workspace/emu/test/` 拍 CH02 兩邊的快照，不假設暫存區已有資料。以工具沒用到的資料交叉檢查：

- 符號：`src/include/globals.h` 每個宣告的位址註解等於原版符號表的位址，兩邊都把該位址命名成它自己、位移 0，重建版涵蓋整個宣告寬度；另以手造的符號表檢查資料優先於內部標籤、範圍延伸與上限、同址兩名的取捨、絕對符號略過。
- 重定位：快照的配置與 `snap` 記下的相同，code 物件只有 `__GETDS` 那個 word 不同；經此配置讀到的亂數種子等於 `tools/wgd` 從同一張快照讀到的值；改掉一個指令 byte、改掉一筆重定位後的指標、拿另一支 EXE 對快照，都會被拒絕。
- 規格：`tests/emu/` 的規格都能解析；各種寫錯的規格被拒絕；執行順序與緩衝區位址；例外紀錄的表格解析與錯誤格式。
- 比對：在真實快照上以手造的執行紀錄檢查分類（遊戲資料、緩衝區、擁有者區塊、CRT、code、無名位址）、指標記號兩邊相同、部分讀取的指標保留原值、指向區塊尾端的指標記號，只有一邊讀到種子或 `patch` 寫過的 byte 時以該次執行設定的值判斷，以及每條比對規則（寫入不同、EAX 不同、`void`、例外、live-in 一致與不一致、狀態不是 ok、少一邊）。
- 實跑：魔法傷害 4 × 4 × 2 組兩邊一致；每個 live-in byte 都等於快照 RAM 的原值（種子等於該次設定的值）；單獨跑一組與在整批中跑的紀錄相同；只改重建版魔法抗性表的一個 byte 後，有差異的執行全部是讀過該 byte 的執行，而且至少有一組。
