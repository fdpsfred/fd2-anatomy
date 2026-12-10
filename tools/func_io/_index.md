# func_io — 單一函式呼叫的輸入輸出差分

手寫組語函式的可攜 C 版（ADR 0001）指令數本來就不同於原版，不能用逐次呼叫計數驗收；這裡改比可觀察的結果：同一份真實輸入放進兩邊相同位址的緩衝區，各呼叫一次，逐案比對狀態、EAX、callee-saved 暫存器、ESP 變化、緩衝區內容、緩衝區以外的寫入與指定全域。指令數只印不比。哪個參數是指標、要複製多少、回傳值比幾個位元，由判斷者寫在規格裡；工具只執行與比對。

| 檔案 | 內容 |
| --- | --- |
| `func_io.py` | 命令列：`snap` 拍快照，`run` 依規格產生案例、在各邊執行並比對 |
| `FuncIo.java` | Ghidra script：逐案執行的模擬器，每個案例從快照狀態開始、結束後還原，只讀 |
| `test_func_io.py` | 測試（見下） |

## 快照

`func_io.py snap [--sides orig,rebuild] [--chapters 2] [--jobs 3]` 就是 `tools/timing` 的計時快照（兩種狀態、拍攝時與每次使用前的狀態檢查，見 `tools/timing/_index.md`），存在 `workspace/func_io/snap/`。原版的快照取自共用快取，與 `tools/emu`、`tools/timing` 用同一組（見 `tools/emu/_index.md`「原版那一邊的共用快取」）。邊與 `tools/timing` 相同：`orig`、`rebuild`（目前 src/ 的正式建置，src/ 已有組語版的手寫組語函式是組語版，其餘是可攜 C 版）、`c`（同一份 src/ 加 `-DFD2_PORTABLE_C`，手寫組語函式是可攜 C 版）、`名稱=EXE,MAP`。

## 執行

`func_io.py run 規格.md [--sides orig,c] [--both]`：第一邊必須是 `orig`，案例從它的快照產生。

- **原版那一邊取自共用快取**：產生 `from` 案例用的原版呼叫紀錄（`CallCount.java`）與原版的 `FuncIo.java` 輸出，都依 `tools/emu/origout.py` 取自共用快取，快取沒有或已失效時才執行並存入；呼叫紀錄與 `tools/timing` 共用 namespace `timing_original`（以位址保存），輸出的 namespace 是 `funcio_original`。輸出中的案例名稱帶函式名稱、`G` 行帶指定全域的名稱，所以指紋與保存的輸出把案例名稱換成順序（`c0`、`c1`…）、全域名稱換成第一次出現的順序（`@g0`、`@g1`…），讀出時換回這次的名稱；輸入檔在指紋中是內容的 sha256，不是路徑。`--both` 改成原版也執行、不讀也不寫快取。報告的 `original` 記下原版輸出的來源（`cached`、`produced`、`produced unsaved`、`run`）。

- **案例的產生**：
  - `from` 案例：以 `tools/timing/CallCount.java` 在原版快照上執行 `log` 的驅動呼叫（例如一格畫面），記下 `from` 函式每次呼叫的全部參數值。每個參數依規格處理：`value` 取原值、`zero` 換成清零的緩衝區、`copy:長度` 把指標背後的 bytes 從原版快照複製進緩衝區（到 RAM 結尾為止）。參數與緩衝區內容都相同的呼叫只留一個；`vary` 再把某個取值參數換成指定的值各跑一次。
  - `case` 案例：判斷者寫出的緩衝區與呼叫；緩衝區內容來自檔案、原版快照（以 `tools/timing` 的運算式定位）或清零。
- **緩衝區**：第 N 個緩衝區在 RAM 之後 `0x1000000 + N × 0x100000`（`tools/emu` 的測試緩衝區），所以兩邊的輸入是同樣的 bytes、同樣的位址，與各邊的佈局無關。
- **每一邊**：每個案例在該邊同一狀態、同一章的快照上執行（快照照樣通過狀態檢查）；呼叫前 EAX、ECX、EDX 為 0，EBX、ESI、EDI、EBP 依序為 `0x11111111`～`0x44444444`，DF 為 0，ESP 在堆疊上限下 0x100、16 byte 對齊，`[ESP]` 是返回哨兵，參數依 cdecl 放在 `[ESP+4]` 起。同一案例中的呼叫依序執行、狀態延續；案例結束後把它寫過的每個 byte（含堆疊與緩衝區）還原成快照的值，所以案例之間互不影響。
- **記錄**：每次呼叫的狀態、EAX、四個 callee-saved 暫存器、從入口到返回的 ESP 變化、指令數、每個緩衝區內容的雜湊；每個案例在 RAM 中（堆疊與程式碼除外）寫過的 byte 的最終值、live-in（案例寫入前就讀到的 byte）、讀到的緩衝區中案例沒有提供的 byte，以及結束後的指定全域。緩衝區的雜湊是對每個非零 byte 的（位移、值）做 FNV-1a：緩衝區沒寫過的 byte 一定是 0，所以只需讀寫過的位址，而且雜湊相同就代表內容相同。`INT`、`IN`、`OUT` 讓案例停下（`swi`、`io`；INT 在執行前由指令碼認出）；一次呼叫不是 `ok` 時同一案例後面的呼叫不執行。
- **命名**：RAM 中的位址依該邊的符號命名：原版取自 Ghidra，重建版取自 map（`tools/emu/symbols.py`）；map 中的 static（wlink `option statics`，標記 `s`；由共用的讀法 `tools/fd2_build/wlink_map.py` 讀，C++ 編譯器命名的 static 取宣告中的識別字）只用來替不屬於任何全域的 byte 命名，例如 C 版自己的檔案層級狀態。`data_fd2_` 開頭的是遊戲資料，其他有名稱的（CRT、static）是「其他」，沒有名稱的是無名位址。判斷者宣告的指標欄位（`pointer`）整個 4 byte 讀到或寫到時換成與佈局無關的記號（`&函式+位移`、`&名稱+位移`、`&bufN+位移`）。

## 比對

每個案例以第一邊為基準，與其他每一邊比對：

| 欄位 | 比對 |
| --- | --- |
| 呼叫數、每次呼叫的狀態 | 相等 |
| EAX | 依 `returns` 只比低位元：`value`（32）、`16`、`8`；`void` 不比 |
| EBX、ESI、EDI、EBP | 相等（呼叫前的值記為 `kept`）。例外：被呼叫的函式在比對的一邊是由 C 編譯出來的時候，它的原型以 `#pragma aux … modify [...]` 列出的暫存器不比（取自 `src/include/*.h`）：C 版依這個宣告編譯、不必保存它們，呼叫者也依同一個宣告不把值留在其中。由 C 編譯的是 `c` 邊的每個函式，以及 `rebuild` 邊（正式建置）中 src/ 沒有組語版的函式（不在 `tests/asm_align/functions.tsv` 的 `asm` 列）；組語版照樣全部比對 |
| ESP 變化、每個緩衝區的雜湊 | 相等 |
| 遊戲資料與無名位址的寫入 | 依名稱與位移，值相等，兩邊寫的位置也要相同 |
| 指定全域（`global`） | 相等 |

另有讓案例失敗的輸入檢查，確保兩邊拿到相同的輸入：

- 任一邊有呼叫不是 `ok`，或沒有執行到全部的呼叫；
- 讀到緩衝區中案例沒有提供的 byte（`copy` 的長度不夠時就會發生；`zero` 的緩衝區整塊都算提供）；
- 讀到無名的 RAM 位址；
- 遊戲資料的 live-in 兩邊值不同：兩邊都讀的位置值要相等，只有一邊讀的位置要等於另一邊快照中同名位置的值；另一邊沒有這個名稱時只計數。

「其他」的寫入與讀取只計數，寫在報告裡。所有案例都相同（沒有不同的欄位、沒有輸入問題），結束碼才是 0。輸出在 `workspace/func_io/out/<規格檔名>/`：每邊的工作檔（`.job`）與輸出（`.tsv`）、原版的呼叫紀錄（`log.*`）、輸入檔（`inputs/`）與 `report.json`；原版這次產生時另有實際執行的 `.canonical.job` 與 `.canonical.tsv`。

## 規格

規格是 markdown 檔中的第一個 ` ```funcio ` 區塊，每行一項，`#` 到行尾是註解，數字可寫十進位或 `0x` 十六進位：

| 寫法 | 意思 |
| --- | --- |
| `snapshot 狀態 章`、`snapshot 規格.md` | 唯一的快照：狀態 `idle` 或 `range`、一個章；或 `tools/state_snap/` 依這份補拍規格（相對 repo 根目錄）拍的狀態快照（`state_snap.py take`，從 `tools/state_snap/` 的目錄讀），開啟時以它自己規格中的狀態檢查與這一邊的 EXE 驗證 |
| `log 函式 參數...` | 在原版快照上執行的驅動呼叫，參數是 `tools/timing` 的運算式；可寫多行 |
| `from 函式 參數規格...` | 驅動呼叫中這個函式的每個不同呼叫都是一個案例；每個參數一項：`value`、`zero`、`copy:長度` |
| `vary 函式 第幾個參數 值...` | 這個函式的每個 `from` 案例，另把該取值參數換成每個值各跑一次 |
| `returns 函式 value｜32｜16｜8｜void` | EAX 比幾個位元，預設 `value` |
| `global 名稱 長度` | 每個案例結束後讀出比對 |
| `pointer 名稱+位移 [個數]` | 判斷者指定的 32 位元指標欄位（連續個數個） |
| `case 名稱` | 開始一個案例，下面的 `buf`、`call`、`ani` 屬於它 |
| `buf N zero｜empty｜file 路徑｜snap 長度 運算式` | 案例的第 N 個緩衝區：清零（算輸入）、清零但不算輸入（內容由之後的步驟寫入）、檔案內容、原版快照中運算式位址起的 bytes |
| `call 函式 參數...` | 參數只能是數字與 `bufN` 以 `+` 相接（與佈局無關） |
| `ani 路徑 編號 bufN 函式` | ANI.DAT 第「編號」段動畫的每一格：原始資料寫進緩衝區 N，再呼叫 `函式(解碼區塊數, bufN)`（`tools/timing` 的 `ani_frames`） |
| `maxsteps N` | 每次呼叫的指令上限，預設 20000000 |

`buf … file`、`ani` 的路徑寫在 `fd2_game_files/` 底下時讀遊戲檔資料夾（`tools/shared_cache/` 的 `repo_file`），所以在沒有這個資料夾的 worktree 中也讀得到。

案例名稱：`from` 案例是 `函式#k`（依第一次出現的順序），`vary` 的變體加上 `:argI=值`。

## 驗收

`tests/func_io/` 中用戰場快照的五份規格涵蓋[規劃票 20](../../.scratch/src-ghidra-refine/issues/20-handwritten-asm-alignment-prototype.md)第 5、7 節試做的手寫組語函式與存檔加解密。C 版是 `c` 邊（src/ 的可攜 C 版與原型的改寫集合宣告），組語版是 `tools/src_ghidra_refine/proto_asmalign_build.py asm` 從目前的 src/ 產生的試做組語版（以 `proto_asmalign_build.side_text("asm")` 給出的 `asm=EXE,MAP` 邊傳入），都從 CH02 顯示移動範圍的快照執行。

| 規格 | 案例 | C 版、組語版對原版 |
| --- | --- | --- |
| `battle_frame_blits` | 原版這一格呼叫 `passthrough` 98 次（65 種不同）、`remap` 20 次（16 種）、`rle_blit_sprite` 10 次（5 種，模式都是原樣複製），精靈另跑剪影與半透明，共 96 個 | 全部相同 |
| `ani_decode` | 9 段動畫，每段一個案例，共 289 格，每格比對畫面、調色盤與畫格緩衝區 | 全部相同 |
| `save_compute_checksum` | 31 份真實存檔 | 全部相同，回傳值與改寫後的 EBX 都相同 |
| `save_crypt_buffer` | 31 份真實存檔，各解密一次、再加密解出的明文一次 | 全部相同 |
| `apply_palette_remap_run` | 10 張換色表 | 全部相同 |

- 組語版每個手寫組語呼叫的指令數都等於原版（`fd2_ani_decoder_set_target_buffer` 是一般 C 函式，每次多 9 步）；C 版每個案例是原版的 1.5～4.0 倍。C 版在戰場繪圖的 `void` 函式結束時留下的 EAX 與原版不同，`returns void` 不比。
- C 版唯一的「其他」讀取是 `__CHK` 讀 `_STACKLOW`；ANI 的 C 版以 static `g_ani_cursor` 當串流游標，歸為「其他」的寫入。
- 正式建置（`rebuild`）這五份規格全部相同；存檔校驗的組語版與原版一樣把總和留在 EBX，`save.h` 的原型以 `modify [eax ebx ecx edx]` 讓呼叫端知道，C 版也因這個宣告不保存 EBX。
- 另一份規格從補拍狀態快照出發（`dialog_pixel_blits`，快照 `tests/timing/snap/battle_march_prompt.md`）：對話像素串流的三個繪製函式共 22 個案例，C 版對原版全部相同，每個案例的步數是原版的 4.0～5.6 倍；正式建置（三個繪製函式是組語版）對原版也全部相同，步數等於原版。
- `movement_range_floodfill` 從 CH02 顯示移動範圍的快照執行洪水填充的 9 個案例：C 版對原版全部相同（tile map 的標記、8 個路徑搜尋全域與步驟堆疊中每一層的框架），每個案例的步數是原版的 2.2～2.6 倍；正式建置（組語版）對原版也全部相同，步數等於原版。

## 測試

`python tools/func_io/test_func_io.py`：需要 DOSBox-X、Watcom、LLVM（送鍵 TSR）與開著 FD2.LE 的 Ghidra。每次從 src/ 建置重建版與 C 版，並以 `proto_asmalign_build.py asm` 建置試做組語版（以 `asm=EXE,MAP` 邊傳入），在清空的 `workspace/func_io/test/` 拍 CH02 原版（取自共用快取，沒有時拍並存入）與這三邊的快照，不假設暫存區已有資料。以工具沒用到的資料交叉檢查：

- 模擬器：手寫機器碼在零 RAM 上的已知結果：`REP MOVSB` 複製後緩衝區的雜湊（測試自己由整塊內容算）、EAX、被改寫的 EBX／ESI／EDI 與保留的 EBP、`RET` 與 `RET 8` 的 ESP 變化、步數；讀過複製內容的 byte 數與第一個位址、清零輸入不算；RAM 的 live-in 與寫入、同一案例後一次呼叫看得到前一次的寫入、指定全域；前一個案例寫過的 RAM 與堆疊被還原；`INT 21h` 停下且同一案例後面的呼叫不執行、`maxsteps`。
- 規格：`tests/func_io/` 的規格都能解析（含用補拍快照的規格；它們需要每一邊各自的補拍快照，下面的實跑不含它們）；25 種寫錯的規格被拒絕；呼叫參數與指標宣告。
- 案例：原版一格中每個記下的指標，複製的前 0x400 bytes 與計數模擬器在模擬中自己對同一指標算的雜湊相同；每個案例的來源緩衝區是某個指標背後的複本、名稱不重複、每個精靈正好有三種模式。
- static 命名：從 map 讀到的每個 static 都是 `tools/asm_align` 讀 map 時同一位址的名稱之一，`g_ani_cursor` 在快照中歸為「其他」；map 的 static 行改寫成 C++ 的寫法後讀到的 static 相同。
- 比對規則：指令數不比、各欄位不同時列出的欄位、`void`、遊戲資料寫入依名稱、狀態不是 ok、少執行呼叫、讀到未提供的 byte、無名 RAM；遊戲資料 live-in 兩邊都讀時要相等、只有一邊讀時與另一邊快照比，CRT 全域不算；兩邊讀各自的 ANI 分派表時，沒宣告指標就不一致、宣告後換成相同的函式記號。
- 實跑：每份用戰場快照的規格 C 版與組語版對原版全部相同；只呼叫 src/ 已有組語版函式的規格（存檔校驗、加解密、換色），重建版對原版全部相同，EBX 也相同；組語版手寫組語呼叫的步數等於原版、C 版在戰場繪圖中不等；C 版在 `void` 函式留下的 EAX 確實與原版不同；原型以 `modify` 列出的暫存器在 C 版不比（正式建置中沒有組語版的函式在 `rebuild` 邊也不比）、在組語版照樣比、不在清單中的暫存器照樣比；把一個圖塊串流改掉一個 byte 時被比出輸出緩衝區不同；單獨跑一個案例與在整批中跑的紀錄相同。
- 原版的快取：每份用戰場快照的規格以「兩邊都跑」（`--both`）、預設（第一次可能產生並存入）、預設（必定取自快取）各跑一次（原版對重建版），後兩次的報告（`original` 欄以外）與原版輸出檔都和兩邊都跑時逐 byte 相同。手寫的工作檔上，案例與全域名稱換成順序記號（同一位址的兩個全域各自還原），輸入檔在指紋中是內容的 sha256：換成另一個位置的同內容檔、另一組案例與全域名稱時指紋相同，檔案內容改變時不同；輸出讀出時換回這次的名稱。
