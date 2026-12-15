# emu — 函式級模擬差分

第 2 層驗證：原版與重建版的同一個函式，各自從載入同一份戰場起點存檔後的快照出發，以同一份符號化的輸入規格在 Ghidra 的模擬器中大量執行，比對回傳值、遊戲資料的寫入與讀到的輸入。哪些函式要做這一層、輸入怎麼取，由判斷者依 asm 決定（`rebuild_info/records/emulation/`）；工具只執行與比對。

| 檔案 | 內容 |
| --- | --- |
| `emu.py` | 命令列：`snap` 拍戰場起點快照並轉成模擬器輸入，`run` 依規格在兩邊模擬一個函式並比對 |
| `battlesnap.py` | 戰場起點快照（待命、顯示移動範圍兩種狀態）的拍攝與狀態檢查，`emu`、`timing`、`func_io` 共用；原版的快照只拍一次存進共用快取（見「原版那一邊的共用快取」） |
| `origout.py` | 原版那一邊的模擬輸出（`EmuRun.java`、`CallCount.java`、`FuncIo.java`）存進共用快取與讀回，三個工具共用（見「原版那一邊的共用快取」） |
| `layout.py` | 定出跑的那支 EXE 的每個 LE 物件在快照 RAM 中的執行時基底，並把整個 code 物件重定位後與 RAM 逐 byte 比對 |
| `symbols.py` | 一邊的符號表（函式入口、有範圍的資料項目）：原版取自 Ghidra，重建版取自 wlink map；把位址命名成「名稱 + 位移」，也把名稱解析成位址 |
| `EmuSymbols.java` | Ghidra script：匯出 FD2.LE 的函式、已定義資料與標籤，只讀 |
| `EmuRun.java` | Ghidra script：通用模擬器，依工作檔從一份 RAM 執行同一個函式多次，記錄每次的寫入、live-in 與替身的呼叫順序，只讀 |
| `test_emu.py` | 測試（見下） |
| `test_original_cache.py` | `battlesnap.py` 與 `origout.py` 的測試（見下） |

## 快照

`emu.py snap [--chapters 1-30] [--sides orig,rebuild] [--exe E --map M] [--jobs 4]`

- 快照由 `battlesnap.py` 拍，與 `tools/timing`、`tools/func_io` 共用同一套（拍法與狀態檢查見 `tools/timing/_index.md`「計時快照」）：每章每邊執行一次 `tools/wgd/macro.py` 的讀檔序列 `LOAD`、`Esc`、`Enter`，留下「待命」與「顯示移動範圍」兩張。`emu` 只用待命那張（戰場第一次等待指令，已讀鍵數 = `LOAD` 的鍵數）。
- 輸出在 `workspace/emu/snap/<side>/`：`idle_chNN.ram.gz` 是客體 RAM（位移 = 線性位址），`idle_chNN.json` 是物件配置、重定位檢查、跑的 EXE 的 SHA-1、狀態事實，以及 `tools/wgd/snapshot.py` 在同一刻讀出的遊戲狀態（`game_state`）。原始快照轉換後刪除。
- 原版的快照取自共用快取，快取沒有或已失效時才拍並存入（見「原版那一邊的共用快取」）；取自快取的章另有 `cached_chNN.json` 記下出處。
- 重建版預設從目前的 src/ 建置（附 map），EXE 與 map 複製到 `workspace/emu/snap/rebuild/`；快照只對這支 EXE 有效，換了重建版再拍時舊的重建版快照整批刪除。`run` 會確認每張快照的 SHA-1 與現在的 EXE 相同。
- 同一章兩邊的遊戲狀態必須完全相同，否則 `snap` 失敗。目前的 src/ 建置出的重建版與原版，30 章都通過重定位驗證與兩邊狀態相同的檢查。輸入是否真的相同，另由比對時的 live-in 一致性逐次檢查。

### 重定位驗證（`layout.py`）

遊戲在 DOS/4GW 下是平面、無分頁，線性位址就是實體位址。code 物件裡每筆 fixup 在執行時的值都是「目標物件的執行時基底 + 目標位移」，由此替每個物件投票出基底，必須全票一致，而且要與 `tools/wgd/snapshot.py` 以內容簽章找到的位置相同。接著把整個 code 物件從 EXE 自己的 byte 重定位到這些基底，與 RAM 逐 byte 比對。唯一允許不同的是 Watcom CRT 啟動時存進 code 物件的資料段選擇子 word：`_cstart_` 寫入、`__GETDS` 以 `MOV DS,CS:[addr]` 讀回；它的位址從 `__GETDS` 的指令與 fixup 解出，不寫死。原版有三個物件（code、DGROUP、FAR_DATA），重建版兩個（FAR_DATA 併入 DGROUP），所以同名全域兩邊位址不同，一律以名稱對應。

## 模擬

`emu.py run 函式 [--spec 檔案.md] [--chapters 2,5] [--mutate-rebuild 名稱+位移=HEX] [--both]`

- 兩邊都以 `EmuRun.java` 在 FD2.LE program 上執行。原版那一邊的輸出取自共用快取（namespace `emu_original`），快取沒有或已失效時才執行並存入；`--both` 改成原版也執行、不讀也不寫快取。報告的 `original` 記下原版輸出的來源：`cached`、`produced`、`produced unsaved`（Ghidra 有未存修改，沒有存入）或 `run`（`--both`）。program 只提供語言（`x86:LE:32:watcom`）：整份 16 MB RAM 先寫進模擬器，所以執行的指令與讀到的資料都來自該邊的快照。重建版不必匯入 Ghidra。
- 名稱在 Python 端逐邊解析：原版的符號由 `EmuSymbols.java` 每次重新匯出，重建版取自快照目錄裡那份 map（`symbols.py`）。原版的已定義資料命名其中每個 byte（資料內部的舊標籤不算）；重建版 map 的資料符號延伸到下一個符號為止，但不超過原版同名資料的長度，因為檔案層級的 static 不進 map。
- 兩個 CRT 全域兩邊名稱不同（堆疊下限：原版 `data_crt_stk_check_stack_limit`、重建版 `_STACKLOW`；堆疊上限：原版 `data_crt_bootstrap_esp_at_entry`、重建版 `_STACKTOP`），`emu.py` 的 `CRT_ALIAS` 是對照表。進入時 ESP 在堆疊上限下 0x100、16 byte 對齊，`[ESP]` 是返回哨兵 0xFFFFFFF0，參數依 cdecl 放在 `[ESP+4]` 起；返回到哨兵就結束。
- 每次執行記錄每個被寫過的 byte 的最終值（不只記「有改變」的），以及 live-in：在這次執行中先讀後寫的 byte 與讀到的值。堆疊與 code 物件不記錄。每次執行後把寫過的 byte 還原，各次互不影響。
- `__CHK` 的 `XCHG [ESP+4],EAX` 帶 `LOCK`／`UNLOCK` 特殊 p-code，註冊成空操作。軟體中斷、I/O 埠等模擬器做不到的指令以 `fault` 結束，不會誤判為通過。
- 輸出在 `workspace/emu/out/<函式>/`：每章每邊的工作檔（`.job`）、模擬輸出（`.tsv`）與比對報告（`chNN.report.json`）；原版輸出這次產生時，另有實際執行的 `.canonical.job` 與它的輸出 `.canonical.tsv`。

### 分類與比對

每個記錄到的 byte 分成：

| 類別 | 內容 | 比對 |
| --- | --- | --- |
| 遊戲資料 | `data_fd2_` 全域（`名稱+位移`）、判斷者指定的堆積擁有者所指的區塊（`*擁有者+位移`，區塊範圍取自 Watcom near heap 區塊前 4 byte 的大小欄位）、測試提供的緩衝區參數（`bufN+位移`）、`alloc` 與 `dat` 替身的配置區（`arena+位移`） | 比 |
| 其他 | CRT／AIL 全域、沒有名稱的 static、其他堆積、快照 RAM 之外而不屬於這份規格的緩衝區參數或配置區的位址（野位址） | 只計數 |

- 快照 RAM 之外的位址只有工具為這份規格放了東西的範圍算遊戲資料：`buf` 參數各自的緩衝區，以及規格有 `alloc` 或 `dat` 替身時的配置區（上限同 `EmuRun.java` 一次執行可配置的量）。其餘是野位址：原版自己的溢出會寫到那裡（例如堆積區塊標頭被蓋掉之後 `free` 依錯誤的鏈結寫出堆積區塊位址），寫進去的值隨佈局而定，與其他堆積一樣只計數。這是比對的盲點：只有一邊寫野位址時，只看得到兩邊「其他」的計數不同。
- 只有判斷者列出的指標欄位會把 4 byte 改寫成與佈局無關的記號（`&名稱+位移`、`&*擁有者+位移`、`&函式+位移`），其餘一律原值比對；不憑數值猜指標。
- 每次執行：兩邊的狀態都要是 `ok`；回傳值依規格比對 EAX 的低位元（`void` 不比）；遊戲資料的寫入要相等，扣掉例外紀錄 `## 函式級模擬差分` 表列出的全域；遊戲資料的 live-in 要一致：兩邊都讀的位置值相同，只有一邊讀的位置要在另一邊有同樣的起始值（快照的值，或該次執行開始前 `patch` 與種子寫入的值；編譯結果本來就會讀得不一樣多）。另一邊沒有這個名稱的位置只計數、不檢查，這是比對的盲點：原版有、src/ 沒有對應的資料，以及重建版檔案層級的 static（不進 map），都落在這裡。
- 替身：每次執行中呼叫替身的順序兩邊要相同（不比參數）。配置區的區塊依呼叫順序排列，所以兩邊配置與載入的順序相同時，同一個區塊在兩邊的位址相同，寫進區塊的內容與存進遊戲資料的區塊位址都照原值比對；順序不同時這些比對會失敗。`dat` 替身放進區塊的資源內容不算寫入，函式讀到時是 live-in；只有一邊讀的配置區 byte 無法檢查（區塊的內容不在快照中），只計數。
- 報告另列兩邊各自的狀態計數、相異結果數（不含亂數種子的寫入）與兩邊的步數範圍。全部執行都通過，結束碼才是 0。
- `--mutate-rebuild` 只在重建版那邊額外寫入，用來確認比對真的抓得到差異。

## 原版那一邊的共用快取

原版那一邊（快照與模擬輸出）只依賴原版與輸入，與重建版無關，所以只產生一次，存在 `tools/shared_cache/` 的共用快取（所有 worktree 共用、不進 git），之後每次只跑重建版那一邊。依共用快取的規則，任何一項指紋輸入改變就等於沒有，工具重新產生後存入；工具不假設快取已經存在。

**原版快照**（`battlesnap.original`，namespace `battle_snap_original`，key `chNN`）：

- 內容是該章兩種狀態的 `.ram.gz` 與 `.json` 四個檔，`emu`、`timing`、`func_io` 都從這裡取，所以三個工具用的是同一組原版快照。
- 重拍不會逐 byte 相同（BIOS tick、堆疊、畫面緩衝、動畫計數不同），遊戲狀態相同，所以保存的是固定的一份；指紋改變後重拍得到的是等效但不同的一份，之後就用新的那份。
- 拍到的快照要先通過 `battlesnap.take` 的穩定判定、重定位驗證與狀態檢查（兩種狀態都通過）才寫出與存入；拍攝期間指紋輸入改變了就不存入。
- 只在 DOSBox-X 名額上限不超過 4 時拍（`tools/wgd/origcache.py` 的 `MAX_SLOTS`，理由同整局差分的原版結果快取），否則報錯。
- 指紋：`tools/wgd/origcache.py` 的 `inputs`（原版 EXE、遊戲檔、存檔、排程、送鍵 TSR 與工具鏈、`dosrun.py` 與 DOSBox-X、cycles 與 turbo、解碼程式與它從 src/ 取的符號配置，見 `tools/wgd/_index.md`「原版結果快取」），另加拍攝與檢查快照的程式：`battlesnap.py`（取執行的部分，去掉只負責快取的頂層定義 `NOT_RUN`）、`layout.py` 與它用的 `tools/program_analysis/data_audit/parse_le_fixup.py`；以及狀態事實讀的五個全域在原版符號中的位址與 `src/include/` 宣告的寬度、`__GETDS` 的位址。

**原版模擬輸出**（`origout.run`；namespace `emu_original`、`timing_original`、`funcio_original`，key 是快照名稱，例如 `idle_ch02`）：

- 同一份快照上，`EmuRun.java` 與 `FuncIo.java` 的輸出逐 byte 相同，`CallCount.java` 除了每個驅動呼叫的牆鐘毫秒欄以外逐字相同；輸出完全由快照 RAM、工作檔與 Ghidra script 決定，計算它的是 Ghidra 的模擬器。
- 指紋：快照 RAM（解壓後）的 sha256、工作檔去掉 `ram` 與 `out` 兩行（這個工作目錄的路徑）後的內容（`emu` 的工作檔中 `dat` 替身用的 DAT 檔那幾行，路徑換成檔案內容的 sha256）、Ghidra script 檔（CRLF 視同 LF：worktree 的 checkout 可能是 CRLF）、GhidraMCP `/get_version` 回報的 Ghidra 與 Java 版本。牆鐘毫秒欄不參與比對，也不在指紋中。
- 工作檔中只當標籤、會原樣寫進輸出的名稱，在指紋與保存的輸出中換成與名稱無關的記號，讀出時再換成這次工作檔的名稱：`timing` 的函式名稱（`fn`、`stub`、`track` 行）換成種類加入口位址（`@f`、`@s`、`@t` 加位址），讀出後依新名稱重排 `CallCount.java` 依名稱排序寫出的 `F`、`S` 行，所以 Ghidra 改名後保存的結果仍有效、讀出時顯示新名稱；`func_io` 的案例名稱換成順序（`c0`、`c1`…）、指定全域的名稱換成第一次出現的順序（`@g0`、`@g1`…，同一位址的兩個名稱也分得開），輸入檔在指紋中是內容的 sha256。`emu` 的工作檔本來就只有位址，替身以它在規格中的順序編號。
- 產生時只在 Ghidra 執行前後都沒有未存修改、而且前後狀態相同時存入（`tools/data_design/GhidraState.java`）：模擬器在開著的 program 上執行，別的工作寫到一半的修改不能存成原版的輸出。沒存入時照樣用這次的輸出比對。
- 重建版（或 C 版）那一邊不變：每次照常以改寫後的建置重拍與執行。

## 規格

規格是 markdown 檔中的第一個 ` ```emu ` 區塊，預設讀 `rebuild_info/records/emulation/<函式>.md`。每行一項，`#` 到行尾是註解；數字可寫十進位或 `0x` 十六進位：

| 寫法 | 意思 |
| --- | --- |
| `function 名稱` | 必須是第一行 |
| `returns value`、`returns 8`、`returns 16`、`returns void` | 回傳值是 EAX 的低幾個位元：`value`（同 `32`）全比、`8` 只比 AL、`16` 只比 AX、`void` 不比；判斷者依呼叫端怎麼用回傳值決定，預設 `value` |
| `snapshots 2` | 起始快照的章：`1-30`、`1,5` 等 |
| `snapshot 規格.md` | 起始快照是 `tools/state_snap/` 依這份補拍規格（相對 repo 根目錄）拍的狀態快照（`state_snap.py take`，從 `tools/state_snap/` 的目錄讀）；開啟時以它自己規格中的狀態檢查與這一邊的 EXE 驗證；輸出檔以快照名稱代替 `chNN`；可與 `snapshots` 並列 |
| `arg 0-20`、`arg 3`、`arg 0-9,0xFFFFFFF6-0xFFFFFFFF`、`arg buf` | 依序每個參數一行，取範圍內每個值；一行可用逗號列出多個值或範圍，依寫的順序取，同一個值不能出現兩次，值不超過 32 位元；有號參數的負值寫成它的 uint32 值；`buf` 是測試提供的緩衝區（第 i 個參數在 RAM 之後 `0x1000000 + i × 0x100000`，初值為 0） |
| `seed 0-63`、`seed 0,5,0x100-0x103` | 每次執行前把 `data_fd2_shared_rng_seed` 設成範圍內每個值（寫法同 `arg`，16 位元）；不寫就不改種子 |
| `patch 名稱+位移=HEX`、`patch *擁有者+位移=HEX`、`patch bufN+位移=HEX` | 每次執行前寫入；`bufN` 是第 N 個參數（從 0 算，必須是 `arg buf`）的緩衝區，給以位址接收輸入陣列的函式提供內容。名稱可以是函式：受測函式無條件呼叫一個模擬不了的函式（讀檔而走到 `INT 21h` 的）時，把那個函式的入口改成直接返回（例如 `patch fd2_load_portrait_to_cache+0=33c0c3`，`XOR EAX,EAX`／`RET`；自己清堆疊的函式要用對應的 `RET n`），兩邊都改；規格正文要寫明被換掉的函式、它在受測函式中的位址，以及它的結果為什麼不影響要比對的東西 |
| `owner 名稱` | 判斷者指定的堆積擁有者，值必須指向使用中的堆積區塊，一個區塊只能有一個擁有者 |
| `pointer 名稱+位移`、`pointer *擁有者+位移` | 判斷者指定的 32 位元指標欄位 |
| `stub 函式`、`stub 函式 eax=值`、`stub 函式 eax=bufN` | 替身：呼叫到這個函式時不執行、直接返回呼叫者，兩邊都換。自己清堆疊的函式（`RET n`）由工具從它的機器碼算出要清的量；有間接 `JMP` 而算不出來的函式拒絕。不寫 `eax=` 時 EAX 維持呼叫當時的值，所以呼叫者會用回傳值的函式要寫 `eax=`。經函式指標表間接呼叫到的函式一樣會被換掉 |
| `stub 函式 alloc` | 配置記憶體的替身（`malloc`）：每次呼叫回傳一塊新的、內容為 0 的區塊，大小是第 1 個堆疊參數。區塊從配置區（RAM 之後 `0x8000000` 起）依呼叫順序排列，16 byte 對齊，每次執行重新開始 |
| `stub 函式 dat` | 載入 DAT 資源的替身（`fd2_load_dat_resource`）：依第 1 個參數指到的檔名與第 3 個參數的資源編號，從遊戲檔目錄的真實檔案取出資源（目錄取 `tools/shared_cache/` 的 `game_dir()`：主工作目錄的 `fd2_game_files/`，在 linked worktree 中執行也是它）（讀法同 `src/rsrc/rsrc.c`），放進配置區的新區塊並回傳，資源大小寫進 `data_fd2_resource_last_loaded_resource_size`。第 2 個參數（要先釋放的舊緩衝區）不處理 |
| `maxsteps N` | 每次執行的指令上限，預設 2000000 |

過場類的計算類函式（讀檔、配置記憶體、等 BIOS tick、寫 VGA 埠、播音效）以替身執行：等待、畫面、音效與 `free` 換成 `stub`，`malloc` 換成 `alloc`，`fd2_load_dat_resource` 換成 `dat`；計算用到的 callee 照常執行。規格正文要寫明每個替身在受測函式中的呼叫位址，以及它的結果為什麼不影響要比對的東西。用了 `alloc` 或 `dat` 時 `free` 也要換成替身：配置區的區塊不是 Watcom 堆積的區塊。替身只換掉 callee：受測函式本體自己讀 BIOS tick 或 I/O 埠的迴圈換不掉，會以 `maxsteps` 或 `fault` 結束；直接用 `fopen`／`fread` 讀檔的 callee 只能整個換成 `stub`。

執行順序是各參數值的所有組合，最後一層是種子；執行的鍵是各參數值（十六進位或 `bufN`）與種子以逗號相接，沒有種子時是 `-`。

`tests/emu/` 的前三份規格重現試做的三個函式（[規劃票 05](../../.scratch/src-ghidra-refine/issues/05-function-emulation-differential-prototype.md)），都從 CH02 快照出發：

| 規格 | 執行數 | 結果 |
| --- | --- | --- |
| `fd2_calc_magic_damage` | 21 目標 × 36 法術 × 64 種子 = 48384 | 全部一致，4460 種相異結果 |
| `fd2_calculate_combat_hit_outcome` | 21 × 21 × 64 = 28224 | 全部一致（含 24 byte 輸出緩衝區），108 種相異結果 |
| `fd2_ai_score_physical_attack` | 21 單位 × 3 陣營 = 63 | 排除 `data_fd2_battle_pathfind_step_stack`（例外紀錄 `pathfind-step-stack-scratch.md`）後全部一致，29 種相異結果；不排除時 45 組不一致，全部只差在這張表 |
| `fd2_execute_special_attack_skill` | 2 施法者 × 2 必殺技 = 4 | 以替身執行的過場類函式：全部一致，兩邊都跑到返回（每次約 11 萬步） |

## 測試

`python tools/emu/test_emu.py`：需要 DOSBox-X、Watcom、LLVM（送鍵 TSR）與開著 FD2.LE 的 Ghidra。每次從 src/ 建置重建版、在清空的 `workspace/emu/test/` 拍 CH02 兩邊的快照（原版取自共用快取，沒有時拍並存入），不假設暫存區已有資料。以工具沒用到的資料交叉檢查：

- 符號：`src/include/` 每個全域宣告的位址註解等於原版符號表的位址，兩邊都把該位址命名成它自己、位移 0，重建版涵蓋整個宣告寬度；另以手造的符號表檢查資料優先於內部標籤、範圍延伸與上限、同址兩名的取捨、絕對符號略過。
- 重定位：快照的配置與 `snap` 記下的相同，code 物件只有 `__GETDS` 那個 word 不同；經此配置讀到的亂數種子等於 `tools/wgd` 從同一張快照讀到的值；改掉一個指令 byte、改掉一筆重定位後的指標、拿另一支 EXE 對快照，都會被拒絕。
- 規格：`tests/emu/` 的規格都能解析；替身的四種寫法與寫錯的寫法；DAT 檔在指紋中以內容辨識（換目錄不變、內容改變就變，沒有替身的工作檔不變）；一行多個範圍依寫的順序展開；各種寫錯的規格被拒絕（含同一行重複的值、超過 32 位元的值、超過 16 位元的種子）；執行順序與緩衝區位址；例外紀錄的表格解析與錯誤格式。
- 比對：在真實快照上以手造的執行紀錄檢查分類（遊戲資料、緩衝區、擁有者區塊、CRT、code、無名位址）、指標記號兩邊相同、部分讀取的指標保留原值、指向區塊尾端的指標記號，只有一邊讀到種子或 `patch` 寫過的 byte 時以該次執行設定的值判斷，以及每條比對規則（寫入不同、EAX 不同、`void`、例外、live-in 一致與不一致、狀態不是 ok、少一邊、替身的呼叫少一次或順序不同、配置區的寫入不同、只有一邊讀的配置區 byte）；快照 RAM 之外的位址只有規格宣告為 `buf` 的參數的緩衝區、以及有配置替身的規格的配置區（到 `EmuRun.java` 的上限為止）算遊戲資料，其餘是野位址，兩邊寫入不同的值時只計數、不算不一致，同一次執行中遊戲資料的差異照樣報出。
- 實跑：魔法傷害 4 × 4 × 2 組兩邊一致；每個 live-in byte 都等於快照 RAM 的原值（種子等於該次設定的值）；單獨跑一組與在整批中跑的紀錄相同；只改重建版魔法抗性表的一個 byte 後，有差異的執行全部是讀過該 byte 的執行，而且至少有一組。
- 緩衝區的 `patch`：fd2_score_spell_candidate 的目標陣列以 `patch buf2+位移` 寫入，兩邊從緩衝區讀到的 live-in 就是寫入的值，不寫時讀到 0；指到不是 `arg buf` 的參數、加 `*`、超出緩衝區的寫法被拒絕。
- 替身實跑：fd2_load_chapter_background_layers 把章節改成 CH18 後，以 `malloc` 的 `alloc`、`free` 的 `stub`、`fd2_load_dat_resource` 的 `dat` 在兩邊跑到返回、比對一致；函式（真的執行的 fd2_rle_blit_sprite）從兩個載入區塊讀到的每個 byte 等於測試自己從 FDOTHER.DAT 取出的資源內容，資源大小寫進了 `data_fd2_resource_last_loaded_resource_size`；拿掉載入的替身後兩邊都跑不到返回。
- 原版輸出的快取：`tests/emu/` 每份規格在 CH02 依序以「兩邊都跑」（`--both`）、預設（第一次可能產生並存入）、預設（必定取自快取）各跑一次，後兩次的報告（`original` 欄以外）與原版輸出檔都和兩邊都跑時逐 byte 相同。

`python tools/emu/test_original_cache.py -k Unit`：不需要 DOSBox-X 與 Ghidra，結果存在暫存的快取目錄（`FD2_CACHE`），約 10 秒。不加 `-k Unit` 另跑實跑（需要 DOSBox-X、LLVM 與開著 FD2.LE 的 Ghidra），約 2 分鐘。

- `origout.run`：以假的 Ghidra（輸出由 RAM、工作檔與 script 的內容算出，並把工作檔中的名稱寫進輸出）檢查：第一次產生並存入、換一個工作目錄（`ram`、`out` 路徑不同）取自快取且輸出相同；RAM、工作檔的一行、script 檔、Ghidra 版本逐項改變都重新產生，script 只把換行改成 CRLF 時仍取自快取；只改名稱仍取自快取、輸出顯示新名稱，保存的輸出中沒有名稱；`both` 執行寫著名稱的工作檔、不讀也不寫快取；Ghidra 執行前就有未存修改、執行中出現未存修改、執行中存過檔，都不存入；工作檔缺 `out` 行被拒。
- `battlesnap.original_inputs`：在程式的複本上逐項修改：`battlesnap.py` 加註解、改動 `original()`（`NOT_RUN`）時指紋不變；`take` 多一行敘述、`check_state` 的字串改變、`layout.py` 多一行敘述、狀態事實讀的全域位址、`__GETDS` 位址、章節不同時指紋改變；指紋包含 `origcache.inputs` 的各項與本工具加的四項。
- `battlesnap.original`（拍攝換成寫檔的假函式）：第一次拍並存入、第二次取自快取不再拍、兩個目錄的檔案逐 byte 相同、取自快取的目錄有出處紀錄；讀符號的位址改變就重拍；拍攝失敗（狀態檢查不符）時不存入；DOSBox-X 名額上限超過 4 時不拍、報錯。
- 實跑：原版 CH02 在測試自己的 namespace（`battle_snap_original_test`，開始與結束時清空）拍一次並存入，再取到另一個目錄，四個檔逐 byte 相同；`tools/timing` 的 `Snap` 對兩種狀態、`emu` 的 `Side` 對待命那張都接受，狀態檢查通過；Ghidra 版本與 `GhidraState.java` 的狀態行讀得到。
