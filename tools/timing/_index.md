# timing — 逐次呼叫計數與計時快照

手寫組語函式與時序敏感函式的計數驗收：同一組驅動呼叫在原版與重建版各自的計時快照上執行，逐指令計數，被追蹤函式的每次呼叫都記下輸入指紋與計數；同一函式、同一指紋的呼叫，指令數與字串重複次數都必須等於原版。另提供靜態證據：一個函式在原版的哪些等待 BIOS tick 的畫格迴圈中被呼叫。哪些函式是時序敏感、指紋取哪些輸入，由判斷者依 asm 決定；工具只執行、計數與比對。

| 檔案 | 內容 |
| --- | --- |
| `timing.py` | 命令列：`snap` 拍計時快照並檢查狀態，`count` 依規格在兩邊以上執行並比對計數，`loops` 列出畫格迴圈證據 |
| `CallCount.java` | Ghidra script：計數模擬器，從一份 RAM 依序執行驅動呼叫，逐函式、逐畫格計數並記錄被追蹤函式的每次呼叫，只讀 |
| `FrameLoops.java` | Ghidra script：在原版 FD2.LE 上找出讀時間的函式、忙等函式與每個函式所在的畫格迴圈，只讀 |
| `test_timing.py` | 測試（見下） |

## 計時快照

`timing.py snap [--sides orig,rebuild] [--chapters 1-30] [--jobs 4]`

- 拍攝與狀態檢查在 `tools/emu/battlesnap.py`，與 `tools/emu`、`tools/func_io` 共用。原版的快照取自共用快取，快取沒有或已失效時才拍並存入，三個工具用同一組（保存的內容、指紋與失效見 `tools/emu/_index.md`「原版那一邊的共用快取」）；取自快取的章另有 `cached_chNN.json` 記下出處。
- 每章每邊執行一次：`tests/saves/battle/chNN.sav` 以 `tools/wgd/dosrun.py`（固定 cycles、送鍵 TSR）執行 `tools/wgd/macro.py` 的讀檔序列 `LOAD`，靜置 500 tick，按 `Esc`（選下一個單位）、靜置，按 `Enter`（顯示它的移動範圍）、靜置。取其中兩個檢查點（必須判定穩定）：
  - `idle`：`LOAD` 之後，戰場第一次等待指令，與 `tools/emu` 的快照是同一個檢查點；涵蓋一般畫格（`fd2_tile_blit_24x24_passthrough`、精靈、游標與調色盤動畫）。
  - `range`：`Enter` 之後，移動範圍顯示中；另外涵蓋 `fd2_tile_blit_24x24_remap`（`fd2_composite_battle_tile_map` 依每格 byte +3 選繪製函式，`0xFF` 以外是顯示中的移動範圍）。
- 每張快照以 `tools/emu/layout.py` 驗證重定位後，讀出並檢查狀態：章節（從 0 起算）、第 1 回合、play-active 為 1、已讀鍵數等於該檢查點、戰場地圖與圖塊圖形指標在 RAM 內、地圖中帶 marker（byte +3 不是 `0xFF`）的格數待命時為 0、顯示範圍時大於 0；BIOS tick（`0x46C`）一併記錄。不符就失敗，不寫入快照。
- 同一檢查會在每次使用前重做（`count` 開快照時），並要求讀出的狀態與拍攝時記錄的完全相同、快照的 EXE SHA-1 等於該邊現在的 EXE。停在錯誤畫面的快照（例如片頭）不會被拿來計數。
- 兩種計時快照都呼叫不到的函式，以 `tools/state_snap/` 補拍狀態快照（規格在 `tests/timing/snap/`），規格以 `snapshot 規格.md` 引用；補拍快照從 `tools/state_snap/` 的目錄讀，開啟時改以它自己規格中的狀態檢查與這一邊的 EXE 驗證（`state_snap.verify`），原版那一張取自它自己的共用快取。
- 邊：`orig`（原版）、`rebuild`（目前 src/ 的正式建置，附 map；手寫組語函式是組語版，跑組語逐條比對關卡）、`c`（同一份 src/ 加 `-DFD2_PORTABLE_C` 的建置：手寫組語函式是可攜 C 版，不跑關卡）、或 `名稱=EXE,MAP`。兩個建置的輸出在 `workspace/timing/snap/build/` 與 `build_c/`。EXE 與 map 複製到 `workspace/timing/snap/<邊>/`；同名的邊換了 EXE 再拍時，舊快照整批刪除。`count` 用的就是這裡的 EXE 與 map，所以只用補拍快照的規格也要先 `snap` 一次（章任給一個）。
- 輸出：`workspace/timing/snap/<邊>/<狀態>_chNN.ram.gz`（客體 RAM）與 `.json`（物件配置、重定位檢查、EXE SHA-1、檢查點的 tick、狀態事實、`tools/wgd` 讀出的遊戲狀態）。兩種狀態都通過檢查才寫出。

## 計數

`timing.py count 規格.md [--sides orig,rebuild] [--chapters 2] [--both]`

- 每張快照每邊執行一次 `CallCount.java`。原版那一邊的輸出取自共用快取（`tools/emu/origout.py`，namespace `timing_original`），快取沒有或已失效時才執行並存入；`--both` 改成原版也執行、不讀也不寫快取。報告的 `original` 記下每張快照原版輸出的來源（`cached`、`produced`、`produced unsaved`、`run`）。
- 原版輸出以位址保存：工作檔的 `fn`、`stub`、`track` 行帶有原版每個函式的 Ghidra 名稱，指紋與保存的輸出都把名稱換成種類加入口位址（`@f`、`@s`、`@t` 加位址；`write_job` 依名稱排列 `fn` 行，改名會改變順序，所以實際執行的工作檔中 `fn` 行改依位址排列、同一位址只留一行），讀出時換成這次工作檔的名稱，並依新名稱重排 `CallCount.java` 依名稱排序寫出的 `F`（每個畫格）與 `S`（每個驅動呼叫）行，得到的就是以新名稱執行會寫出的輸出。所以在 Ghidra 改名不會讓保存的結果失效。同一位址有兩個名稱時取工作檔中最後一個，與 `CallCount.java` 相同。它在 FD2.LE program 上執行（只用它的語言），整份快照 RAM 先寫進模擬器，名稱由 Python 逐邊解析（原版取自 `tools/emu/EmuSymbols.java`、其他邊取自 map，`tools/emu/symbols.py`）。
- 驅動呼叫依規格順序執行，狀態從一個呼叫延續到下一個（快照只載入一次）。每個呼叫從快照的堆疊上限下 0x100 開始，參數依 cdecl 放在 `[ESP+4]` 起，暫存器為 0、DF 為 0。
- 計數：每執行一條指令 `ins` 加 1；REP 字串指令第一步算 `ins`，之後停在同一指令的每一步算 `rep`（前綴從模擬器記憶體中的 bytes 解出）。Ghidra 的 x86 語意每步執行一次反覆並跳回同一指令，`ECX` 為 0 時那一步只結束指令，所以 `ECX = n` 的 `REP MOVSB` 是 1 條加 n 次重複，`rep` 等於反覆次數。每條指令依「入口在它之下最近的函式」歸到函式（原版取 Ghidra 的函式、其他邊取 map 的 code 符號），並依畫格分開。
- 被追蹤函式的每次呼叫，從進入它的入口到返回呼叫端（PC 等於返回位址且 ESP 已回到呼叫前）為止，計入其間所有指令（含它呼叫的函式）。
- `marker` 函式（等待 BIOS tick 的函式）與 `stub` 函式不執行：在入口直接返回呼叫端，並依它自己的 `RET n` 彈出參數；`marker` 另外切分畫格。`RET n` 由 `ret_pop` 從快照中的程式碼以 capstone 沿控制流找出（不進入 `CALL`、跟著跳出函式範圍的 `JMP` 走到共用的 epilogue），所有 `RET` 必須一致，碰到間接跳躍就拒絕。
- `in` 讀回 0、`out` 不做事（次數記錄）；`INT` 無法模擬，驅動呼叫停在那裡（`swi`）。一個驅動呼叫不是 `ok`（`maxsteps`、`swi`、`fault`、`error`）時，之後的驅動呼叫不執行。
- 比對：每張快照中，以第一邊為基準，每個被追蹤函式、每個兩邊都出現的指紋，兩邊各自的呼叫都必須只有一組（指令數、重複次數），而且相同。只在一邊出現的指紋列出但不判定（兩邊輸入不同，例如 tick 推進的動畫相位）。
- 結果為通過的條件：每邊每個驅動呼叫都是 `ok` 且都執行到、沒有未返回的被追蹤呼叫、沒有不相等的指紋，而且每個被追蹤函式在全部快照中至少有一個兩邊共同的指紋（什麼都沒比到不算通過）。
- 輸出在 `workspace/timing/out/<規格檔名>/`：每張快照每邊的工作檔（`.job`）與模擬輸出（`.tsv`；原版這次產生時另有實際執行的 `.canonical.job` 與 `.canonical.tsv`），以及 `report.json`：每張快照的狀態事實與 BIOS tick、每邊的驅動呼叫總數與狀態、每個執行到的函式的計數（涵蓋確認的證據）、逐函式比對結果。

## 規格

規格是 markdown 檔中的第一個 ` ```timing ` 區塊。每行一項，`#` 到行尾是註解；數字可寫十進位或 `0x` 十六進位：

| 寫法 | 意思 |
| --- | --- |
| `snapshots 狀態 章` | 起始快照，狀態 `idle` 或 `range`，章如 `1-30`、`2,5`；可寫多行 |
| `snapshot 規格.md` | 起始快照是 `tools/state_snap/` 依這份補拍規格（相對 repo 根目錄）拍的狀態快照；可與 `snapshots` 並列 |
| `call 函式 參數...` | 驅動呼叫；每個參數是一個運算式 |
| `load bufN 路徑` | 把檔案（相對 repo 根目錄）的 bytes 寫進測試緩衝區 N |
| `dat 路徑 編號 bufN` | 把 DAT 資源檔第「編號」筆資源的 bytes 寫進測試緩衝區 N；讀法依 `src/rsrc/rsrc.c` 的 `fd2_load_dat_resource`（位移表在檔案位移 6，第「編號」項與下一項是資源的起訖），所以緩衝區的內容等於遊戲載入的那一塊。整個檔案大於一個緩衝區的資源檔（FIGANI.DAT、FDOTHER.DAT）用它取單筆資源 |
| `ani 路徑 編號 bufN 函式` | ANI.DAT 第「編號」段動畫的每一格：原始資料寫進緩衝區 N，再呼叫 `函式(解碼區塊數, bufN)`；格式依 `src/anim/anispell.c` 的讀法 |
| `bda 位址 byte...` | 把這些 bytes 寫在 BIOS 資料區的這個線性位址（整段必須在 `0x400`～`0x4FF` 內，例如計時器 tick `0x46C`）：每一邊都是同一個位址 |
| `set 名稱[+位移] byte...` | 把這些 bytes 寫進這個遊戲全域（`data_fd2_` 開頭）：每一邊寫在自己那個全域的位址，整段必須落在該邊這個全域之內，否則拒絕 |
| `marker 函式`、`stub 函式 [效果...]` | 不執行的函式；`marker` 切分畫格。`stub` 可以帶效果，代替被跳過的函式對呼叫者做的事，每次被呼叫時依寫的順序套用：`eax=運算式` 設定回傳值，`位址運算式=HEX` 把 bytes 寫進該位址（運算式的寫法同驅動呼叫的參數，執行前從快照算出）。只能經由讀鍵離開的函式用它驅動：例如把 `int386` 設成 stub 並把掃描碼寫進它的輸出暫存器結構、把 `fd2_check_keyboard_buffer_nonempty` 設成回傳 1，函式就會走完並返回。效果要寫遊戲中真的會出現的值，並在規格正文附 asm 理由 |
| `track 函式 指紋項...` | 記錄這個函式的每次呼叫 |
| `epilogue 函式` | 套用共用結尾紀錄（見「與別的函式共用的結尾」）中這個函式的每一列：紀錄上只有一邊才有的那條 `JMP` 照常執行但不計入任何計數 |
| `allocation 函式` | 套用暫存器搬移紀錄（見「多一條暫存器搬移」）中這個函式的每一列：紀錄上只有一邊才有的那條 `MOV` 照常執行但不計入任何計數 |
| `tailmerge 函式` | 套用組語逐條比對關卡的例外紀錄（見「組語版的尾段合併」）中這個函式的每一列 `tailmerge`：紀錄上只有一邊才有的那條 `JMP` 照常執行但不計入任何計數 |
| `maxsteps N` | 每個驅動呼叫的指令上限，預設 20000000 |

`call`、`load`、`dat`、`ani`、`bda`、`set` 依寫的順序執行，寫入的內容延續到之後的驅動呼叫。`bda` 與 `set` 用在函式的執行路徑取決於兩邊快照不會相同的狀態時（BIOS tick、由計時器推進的全域），把它在兩邊寫成同一組值，讓兩邊走同一條路徑、得到共同的指紋；值要寫遊戲中真的會出現的，並在規格正文附 asm 理由。`load`、`dat`、`ani` 的路徑寫在 `fd2_game_files/` 底下時讀遊戲檔資料夾（`tools/shared_cache/` 的 `repo_file`），所以在沒有這個資料夾的 worktree 中也讀得到。測試緩衝區 N 在 RAM 之後 `0x1000000 + N × 0x100000`，初值為 0；`load` 的檔案與 `dat` 的資源大於一個緩衝區（0x100000 bytes）時拒絕。

參數運算式是以 `+` 相加的項：數字、`bufN`（緩衝區位址）、`&名稱`（全域的位址）、`*名稱`（全域的 32 位元值）、`[運算式]`（該位址的 32 位元值）、`frame:函式:I`（快照呼叫鏈上這個函式最內層一次被呼叫時的第 I 個堆疊參數，從 0 起算；呼叫鏈的還原與限制見 `tools/state_snap/_index.md`；函式不在鏈上就拒絕）。運算式在驅動呼叫執行前從快照讀值。

指紋項：

| 寫法 | 意思 |
| --- | --- |
| `argI:v`、`argI:a`、`argI:x` | 第 I 個堆疊參數：取值、取與佈局無關的位址記號（`&名稱+位移`、`&bufN+位移`、其他位址 `lin:`）、不列入 |
| `argI:hLEN` | 第 I 個參數指向的 LEN bytes 的 FNV-1a 雜湊 |
| `reg:暫存器:v`、`reg:暫存器:a`、`reg:暫存器:hLEN` | 入口時的暫存器，同上 |
| `mem:名稱+位移:LEN` | 入口時該全域 LEN bytes 的雜湊 |
| `seq`、`drv` | 這個函式在本次驅動呼叫中的第幾次呼叫、第幾個驅動呼叫 |

## 畫格迴圈證據

`timing.py loops 函式...`（結果也寫到 `workspace/timing/loops.tsv`）

- 讀時間的函式：有指令從 BIOS tick（`0x46C`）讀取（直接定址，或經由同一段直線程式中載入了這個常數的暫存器，原版的寫法是 `MOV EAX,0x46c; MOVSX EAX,word ptr [EAX]`），或以 `AH = 2Ch` 呼叫 `INT 21h`（DOS 取系統時間，Watcom CRT 的 `delay()` 數的是它）。
- 忙等函式：讀時間的指令落在迴圈裡。只讀一次的不算等待（例如 `fd2_composite_battle_tile_map` 以 tick 決定動畫相位）。
- 迴圈是函式基本區塊圖的強連通分量（巢狀迴圈併入最外層）。畫格迴圈是迴圈本身讀時間，或其中有呼叫會（經直接呼叫、跳到其他函式入口的 `JMP`，或呼叫表）走到忙等函式的迴圈。
- 對每個目標函式列出它所在的每個畫格迴圈：迴圈所屬的函式與位址範圍、從迴圈到目標與到忙等函式的最短呼叫鏈、迴圈中 Ghidra 沒有解析的間接呼叫數。`direct` 表示迴圈中有呼叫不經過其他擁有畫格迴圈的函式就到得了目標，`nested` 表示只能從另一個畫格迴圈裡到達；`direct` 排在前面。
- 經由呼叫表的間接呼叫（`CALL [暫存器+表]`，指令帶有指向表的資料引用，例如 ANI 分派函式在 0x36CBC 的 `CALL [EBX+0x5276a]`）展開成表中每個函式：從表的位址起依序讀 dword，是函式入口就收，第一個不是就停。這些是候選而不是證明，鏈中經過表的那一步標成 `~>`（迴圈自己的呼叫點是表呼叫時標成 `@位址~`）。其他間接呼叫不追，每個畫格迴圈列出它們的個數；不在任何畫格迴圈的函式附上直接呼叫者數。

## 驗收

`tests/timing/` 中用戰場快照的五份規格涵蓋[規劃票 20](../../.scratch/src-ghidra-refine/issues/20-handwritten-asm-alignment-prototype.md)試做的手寫組語函式與存檔加解密。手寫組語函式在組語版上，相同輸入的每次呼叫計數等於原版：src/ 已有組語版的函式（`tests/asm_align/functions.tsv` 的 `asm` 列）以正式建置（`rebuild` 邊）比對，其餘以 `tools/src_ghidra_refine/proto_asmalign_build.py asm` 從目前的 src/ 產生的試做組語版（以 `asm=EXE,MAP` 邊傳入）比對。30 章兩邊共 120 張計時快照都通過狀態檢查（待命時 marker 為 0；顯示範圍時每章 19～76 格）。

| 規格 | 比到的呼叫（原版 / 組語版） | 結果 |
| --- | --- | --- |
| `composite_battle_frame` | `passthrough` 5742 次（2223 種指紋）、`remap` 888 次（351 種，只在顯示範圍時）、`rle_blit_sprite` 494 次（293 種） | 全部相等 |
| `ani_decode` | 分派函式 289 格；區塊處理函式 `palette_load_literal` 9、`pixels_fill_byte` 1、`pixels_decode_rle` 63、`sparse_set_byte` 155、`sparse_set_run_byte` 162、`sparse_copy_literal` 176 次 | 全部相等 |
| `save_compute_checksum` | 30 份存檔各 1 次 | 全部相等 |
| `save_crypt_buffer` | 30 份存檔各 2 次（解密，再加密解出的明文）= 60 次 | 全部相等 |
| `apply_palette_remap_run` | 30 章 × 10 張表 = 300 次 | 全部相等 |

- `passthrough` 共 6284 次呼叫中有 542 次的指紋只出現在一邊，也就是兩邊傳入的圖塊串流不同。`fd2_composite_battle_tile_map` 依 `data_fd2_graphics_bg_anim_flip_flag` 與 `data_fd2_graphics_chapter_ambient_palette_anim_idx`（隨 tick 推進的動畫狀態）改變帶動畫旗標的圖塊編號；出現這種指紋的 39 張快照，兩邊這兩個值都不同（另有 13 張值不同但指紋全部相同）。兩邊快照停在不同的動畫狀態，不是計數差異。
- `remap` 的換色表依動畫相位選出、兩邊常常不同；判斷者依原版 asm 確認它的執行路徑只取決於串流與行寬，所以指紋不含換色表（理由寫在規格中）。
- 17 個手寫組語函式中有 13 個以真實輸入比到計數。其餘 4 個是 ANI 的區塊處理函式（`palette_fill_byte`、`palette_load_rle`、`palette_load_run_pairs`、`pixels_copy_literal`）：它們只能經由解碼器的分派表進入，解碼器唯一的輸入是 ANI.DAT，而 ANI.DAT 的 289 格在兩邊都沒有用到這 4 種區塊，所以遊戲中不會執行它們、不影響可觀察的時序，也沒有真實輸入可比對（引用鏈的 asm 位址見規格）。
- 正式建置在 `save_compute_checksum`、`save_crypt_buffer`、`apply_palette_remap_run` 三份規格上全部相等；仍只有可攜 C 的 `passthrough` 與 `remap` 計數與原版不相等，比對會回報不一致（測試確認）。
- 另三份規格從補拍狀態快照出發（`close_settings_dialog_with_slide`、`animate_dialog_page_advance_collapse`、`animate_chapter_intro_dialog_wings`），驅動呼叫在兩邊都執行完、目標函式在兩邊都被呼叫並比對。
- `dialog_yes_no_prompt_loop` 從補拍狀態快照出發，以 `stub` 的效果代替鍵盤（有鍵、掃描碼 Enter）呼叫一次 `fd2_dialog_yes_no_prompt_loop`：兩邊都走完初始化與 4 格展開後返回，計數相等。
- `dialog_pixel_blits` 也從補拍狀態快照出發，直接呼叫對話像素串流的三個繪製函式共 22 次：正式建置（組語版）與原版的每次呼叫計數全部相等，`fd2_decode_dialog_pixel_byte` 123165 次呼叫、18031 種指紋也全部相等。
- `movement_range_floodfill` 從 5 章（2、9、16、23、30）的待命快照出發，每章 6 次填充：正式建置（組語版）與原版的每次呼叫計數全部相等，`fd2_init_movement_range_floodfill` 30 次、`fd2_flood_fill_movement_range_recursive` 4877 次、`fd2_flood_fill_neighbor_step` 19304 次。
- `pathfind_to_destination` 從 5 章（2、9、16、23、30）的待命快照出發，每章 7 次搜尋：正式建置（組語版）與原版的每次呼叫計數全部相等，`fd2_pathfind_to_destination` 35 次、`fd2_pathfind_recursive_with_direction` 41732 次、`fd2_pathfind_neighbor_step_with_tiebreak` 164895 次、`fd2_pathfind_record_destination_xy` 13560 次、`fd2_pathfind_count_unique_directions` 63407 次、`fd2_pathfind_check_destination_save_path` 28172 次。

## 與別的函式共用的結尾

原版把整個遊戲的 C 程式當成一個編譯單位編譯（依據見 `rebuild_info/original_compiler.md`「編譯單位」），編譯器把不同函式相同的結尾合併成一份：函式以一條 `JMP` 進入另一個函式本體內的結尾，或不帶 `RET` 直接接上下一個函式。src/ 分成許多檔，合併的對象不在同一個檔時重建版只能產生自己的結尾，於是只有一個出口的函式每次呼叫比原版少執行那條 `JMP`，接上下一個函式的則是重建版多一條 `JMP`，其餘指令逐條相同。計數關卡容許這一條，條件是要有判斷者的紀錄：

- **紀錄** `tests/timing/shared_epilogue.tsv`（`func kind addr target judge note`，判斷者不能是 `script`，`note` 寫 asm 依據）：
  - `jmp`：原版的 `func` 在 `addr` 有一條無條件 `JMP` 跳到 `target`（函式本體以外的位址），重建版是自己的結尾；
  - `fall`：原版的 `func` 在 `addr` 結束而沒有 `RET` 或 `JMP`，`addr` 就是函式 `target` 的入口，重建版以 `JMP target` 結束。
- **規格**以 `epilogue 函式` 指名要套用哪些函式的列（被追蹤的函式自己，或它呼叫到的函式）。沒有指名的函式每一條指令都計數。
- **檢查**：每一列先對這一邊的程式碼核對（原版那條 `JMP` 確實在那裡、目的確實在函式之外；`fall` 的函式確實不帶 `RET`／`JMP` 接上 `target`；重建版的函式正好有一條跳到 `target` 入口的 `JMP`），不符就拒絕執行。核對過的那條指令在它所在的那一邊標成不計數，執行次數另外回報（`not counted … ran N times`）。扣掉之後，兩邊同一指紋的指令數與字串重複次數仍然必須完全相等：重建版若也有對應的跳躍，或差的不是這一條，照樣不相等。
- 規格指名的列在所有快照中一次都沒有被執行到時，規格不通過（這一列對這份規格什麼都沒有解釋）。

## 多一條暫存器搬移

同一句 C（例如 `R = A + T`，T 是剛算出的乘積）WPP386 有兩種編法：T 留在 `EAX` 時是 `MOV R,[A]`／`ADD R,EAX`，T 與 R 配到同一個暫存器時只有 `ADD R,[A]`。選哪一種取決於整個函式的暫存器配置狀態，不是這一句怎麼寫（實測與已排除的因素見 `rebuild_info/original_compiler.md`「暫存器配置造成的一條搬移」）。兩邊因此差一條 `MOV`，其餘指令與行為相同。計數關卡容許它，條件是：

- **先試寫法**：判斷者先依 `original_compiler.md`「原版的指令對應的寫法」試過（宣告型別、運算式的寫法、敘述的先後），確認沒有自然的寫法能重現原版；不能為了指令相同寫出不自然或改變行為的程式。
- **紀錄** `tests/timing/register_move.tsv`（`func side at judge note`，判斷者不能是 `script`）：`side` 是 `orig`（原版多那一條，`at` 是它的位址）或 `build`（重建版多那一條，`at` 是 `K:指令文字`，函式中依位址順序第 K 個文字相同的指令）；`note` 寫明兩邊各是哪幾條指令（原版附位址）與試過的寫法。只有 `MOV` 可以記。
- **規格**以 `allocation 函式` 套用；工具核對那條指令確實是該函式的 `MOV`，把它標成不計數並回報執行次數，其餘仍須完全相等；指名的列一次都沒有被執行到時規格不通過。重建版的 `at` 依指令文字與次序指認，函式之後再改寫而對不上時工具會拒絕，判斷者重新確認後更新。

## 組語版的尾段合併

同一原始檔裡兩個函式的最後一段 bytes 相同時，WPP386 把後者那一段換成跳進前者本體的 `JMP`（[ADR 0001](../../docs/adr/0001-handwritten-asm-functions-as-inline-asm.md)）。組語版因此在一邊多執行一條 `JMP`，跳過去之後執行的就是另一邊自己的那些指令。這是組語逐條比對關卡的版面差異 `tailmerge`，判斷者已記在 `tests/asm_align/flow_exceptions.tsv`、關卡每次建置核對；計數關卡讀同一份紀錄，不另外記：

- **紀錄**是該檔的 `tailmerge` 列（欄位見 `tests/asm_align/_index.md`），以關卡自己的讀法讀入；`unreached` 列不會被執行，與計數無關。`side` 為 `rebuild` 的列套用在原版以外的每一邊，`orig` 的列套用在原版。
- **規格**以 `tailmerge 函式` 指名要套用哪些函式的列（`func` 欄，也就是帶有那條 `JMP` 的函式：被追蹤的函式自己，或它呼叫到的函式）。與另外兩種紀錄一樣要明寫：沒有指名的函式每一條指令都計數，規格因此列得出它容許的每一處差別，指名的列沒被執行到也查得出來。
- **檢查**：每一列先對這一邊的程式碼核對，在函式入口加 `offset` 的位置必須是一條無條件的直接 `JMP`、長度等於 `length`、目標等於 `detail`（這一邊的符號加位移）；不符、函式沒有 `tailmerge` 列、或這一邊沒有這個函式都拒絕執行。核對過的那條 `JMP` 標成不計數並回報執行次數，被追蹤的呼叫者的計數裡同一條 `JMP` 也不計。扣掉之後兩邊仍須完全相等：紀錄指到兩邊都有的 `JMP` 時，計數會差它的執行次數。指名的列一次都沒有被執行到時規格不通過。
- 換了建置而紀錄對不上（合併消失、位移或目標改變）時工具拒絕執行；紀錄本身過期由組語逐條比對關卡判定為建置失敗。

三種紀錄的核對都沿函式本體的直接控制流程走訪指令，範圍是函式入口到下一個函式入口，遇到間接 `JMP`（跳躍表）就停：只能經由跳躍表到達的指令、以及入口之前或本體其他區段的指令（原版的 `tailmerge` 列可能指到那裡）不在走訪結果裡，指到那裡的列會被拒絕（不會誤放行）。

## 測試

`python tools/timing/test_timing.py`：需要 DOSBox-X、Watcom、LLVM（送鍵 TSR）與開著 FD2.LE 的 Ghidra。每次從 src/ 建置重建版，並以 `proto_asmalign_build.py asm` 建置試做組語版（以 `asm=EXE,MAP` 邊傳入）與它的合併版（`asm --merge-rle`，ANI RLE 那一對在同一原始檔，`asm_merge` 邊），在清空的 `workspace/timing/test/` 拍 CH02 四邊的兩種快照（原版取自共用快取，沒有時拍並存入），不假設暫存區已有資料。以工具沒用到的資料交叉檢查：

- 計數模擬器：手寫機器碼的已知計數（`ECX` 為 0、1、2、5、300 的 `REP MOVSB`、前綴在 REP 之前、`REP MOVSD`、沒有 REP 的字串指令、`F3 90` 不是字串指令）；追蹤的參數、序號、驅動序號、自己彈出參數的 `RET 4`、`stub` 不執行並切分畫格、`stub` 的效果（回傳值與寫入都給了，等它們的迴圈才離開；少一個或值不對就跑到指令上限）、`mark` 的指令照常執行但不進任何計數並逐驅動呼叫回報次數、逐函式歸屬的總和；三種雜湊與手算的 FNV-1a 相同；`maxsteps`、`INT 21h` 停下且之後的驅動呼叫不執行；未返回的被追蹤呼叫被回報。
- 規格：`tests/timing/` 的規格都能解析（補拍快照的 `snapshot` 與 `frame:` 的解析與運算由 `tools/state_snap/test_state_snap.py` 測）；各種寫錯的規格被拒絕；`bda` 與 `set` 的寫法與各種寫錯的被拒絕，`set` 的位址是該邊這個全域自己的位址、超出全域與找不到的名稱被拒絕；運算式；ANI 每段動畫逐格走完正好停在檔案目錄表的下一段起點；`dat` 逐筆取出 FIGANI.DAT、FDOTHER.DAT、BG.DAT 的每筆資源，首尾相接正好到檔案結尾，位移表以外的編號被拒絕。
- 快照：四邊兩種狀態的事實與 `tools/wgd` 的狀態讀取（原版依 `src/include/` 的宣告、建置依 map，另一條路徑讀同一份 RAM）相同；狀態檢查的每條規則；放錯狀態或章節的快照、拍攝後被改過的紀錄、別的 EXE 的快照都被拒絕；排程的兩個檢查點落在 `Esc` 與 `Enter` 前。
- `ret_pop`：手造的兩條路徑、不一致、沒有 RET、共用 epilogue、間接跳躍、跳出 code 物件；原版每個函式與 Ghidra 的反組譯對照，Ghidra 列出一致 RET 的函式不會給出不同的值。
- 共用結尾：`epilogue` 的解析與紀錄檔的每一種格式錯誤；控制流程的走訪；真實的兩列（一列 `jmp`、一列 `fall`）在原版與重建版的 CH02 快照上核對通過並標出正確的指令，五種寫錯的列與沒有列的函式被拒絕；`fd2_stop_and_free_status_effect_sfx` 不套用紀錄時兩邊正好差 1 條指令、套用後相等並回報那條 `JMP` 執行 1 次，指名一個驅動呼叫到不了的函式時規格不通過。
- 暫存器搬移：`allocation` 的解析與紀錄檔的每一種格式錯誤（不是 `MOV` 的指令不能記）；真實快照上原版以位址、重建版以文字與次序指認的 `MOV` 核對通過，不是 `MOV` 的位址、指令中間的位址、次序超出、不存在的文字與沒有列的函式被拒絕；把兩邊都有的一條 `MOV` 只在原版排除時，原本相等的規格變成不相等（紀錄不能讓不該過的通過）。
- 尾段合併：`tailmerge` 的解析；紀錄以關卡的讀法讀入，格式錯誤與寫不成「符號＋位移」的目標被拒絕；合併版的紀錄（`tools/asm_align/testdata/flow_exceptions_merge.tsv`）在合併版快照上核對通過，標出的正是跳進另一個函式本體的那條 `JMP`，位移差 1、長度不符、目標位移或符號不符、不存在的符號、不是 `JMP` 的指令、條件跳躍、沒有列的函式都被拒絕，同一列在沒有合併的試做組語版上也被拒絕；`ani_decode` 不套用時，被合併的函式每次呼叫與包含它的每一格都正好比原版多 1 條，套用後全部相等，回報的執行次數等於那些呼叫數，兩邊的總指令數只少了這些；指名驅動呼叫到不了的函式時規格不通過；紀錄另外指到兩邊都有的一條迴圈 `JMP` 時，核對通過但規格不相等（紀錄不能讓不該過的通過）。
- 計數：比對規則（相同、不相等、一邊不唯一、只在一邊）；CH02 每份用戰場快照的規格試做組語版與原版全部一致；追蹤的函式在 src/ 都已有組語版的規格，重建版與原版全部一致；可攜 C 的建置（`c` 邊）的圖塊函式被比出不相等，同一次比對中正式建置的圖塊函式全部相等；逐函式歸屬加總等於總數、被追蹤呼叫不超過總數、同一工作重跑結果相同。
- 原版輸出的快取：CH02 每份用戰場快照的規格以「兩邊都跑」（`--both`）、預設（第一次可能產生並存入）、預設（必定取自快取）各跑一次，後兩次的報告（`original` 欄以外）與原版輸出（牆鐘毫秒欄以外）都和兩邊都跑時相同。以位址保存：手寫的工作檔與輸出上，名稱都換成位址記號、改名後記號相同（`fn` 行的順序改變也相同）、換位址則不同，讀出時換回這次的名稱（同址兩名取最後一個）並依名稱重排 `F`、`S` 行；實跑時把命名來源（原版符號表）的每個函式改名，一半改成排在最前、一半排在最後（不改 Ghidra），並在規格中換成新名稱：原版輸出仍取自快取，被追蹤呼叫、逐函式計數與 `stub` 計數顯示新名稱、數值不變，每個畫格的 `F` 行依新名稱排序，整份輸出等於把舊輸出的名稱換成新名稱。
- 畫格迴圈：`src/` 中每個讀 BIOS tick 的函式都被找到，`__delay` 是 DOS 時間的忙等；`fd2_wait_for_input_v2` 的鍵盤等待迴圈是 `fd2_tile_blit_24x24_passthrough` 的 `direct` 畫格迴圈；ANI 播放迴圈經 CRT 的 `delay` 進入點的 `JMP` 走到 `__delay`；只經由呼叫表進入的 `fd2_render_summon_aura_sprite_ring` 與 ANI 區塊處理函式經 `~` 標記的表呼叫出現在畫格迴圈中。
