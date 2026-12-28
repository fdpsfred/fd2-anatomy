# tools/func_io/spec.md

判斷者：agent
commit：3d0dad371

## L3-3 1:da9deb2afb42

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 內容的要求與樣板在 `tests/func_io/_index.md`「規格的寫法」 | repo tests/func_io/_index.md | 改成連結 | 原是反引號路徑 |

## L7-7 1:7e6479c68d9c

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 第一個 funcio 區塊、圍欄在行首、每行一項、`#` 之後是註解、空白分隔 | repo tools/func_io/func_io.py:121-131；run `parse_spec` 解析縮排的圍欄，被拒絕，行尾有註解的 `call` 被接受 | 保留 | |
| 章、`vary` 的參數序號、緩衝區編號只能寫十進位，其他可寫十六進位 | repo tools/func_io/func_io.py:118,144,167-169,202,221-225；run `parse_spec` 拒絕 `idle 0x1`、`vary f 0x0 1`、`buf 0x1`、`buf0x1`，接受十六進位的 `vary` 值、`maxsteps`、`ani` 編號與十進位的 `bda` 位址 | 保留 | |
| 「運算式」的寫法在 `tools/timing/spec.md` | repo tools/timing/spec.md | 改成連結 | 原是反引號路徑 |
| 運算式中間不能有空白，解析與計數規格共用同一段程式 | repo tools/func_io/func_io.py:131,151-152,209-211,356；repo tools/timing/timing.py:199-252 | 修改 | 補上這一點；欄位以空白切開 |

## L9-9 1:fdd8b85277ef

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 一個快照、至少一個 `from` 或 `case`、`log` 與 `from` 一起出現 | repo tools/func_io/func_io.py:230-235；run `parse_spec` 拒絕只有 `log`、只有 `from` 的規格 | 保留 | |

## L11-20 9:bc0ce2e9117d

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| `snapshot` 只能有一個，是狀態加一個章，或相對 repo 根目錄的補拍規格 | repo tools/func_io/func_io.py:134-147；repo tools/emu/battlesnap.py；repo tools/state_snap/state_snap.py:93-109,165-171；run `parse_spec` 拒絕第二個 `snapshot` 與不存在的補拍規格 | 保留 | |
| `returns` 的六種寫法、一個函式一行、沒寫的全比 | repo tools/func_io/func_io.py:82,170-173,633-637；repo tools/emu/emu.py:107；run 印出 `RETURN_KINDS`，`parse_spec` 拒絕同一函式的第二行 | 保留 | |
| `global` 在最後一次呼叫之後讀出，比原始 bytes | repo tools/func_io/func_io.py:174-177,535-536,643-644；repo tools/func_io/FuncIo.java:339-344 | 修改 | 原寫「每個案例結束後」，但案例結束後記憶體已還原，讀的時點是最後一次呼叫之後；並補上內容是指標時不換記號，因為 `pointer` 的宣告只作用在讀寫紀錄 |
| `pointer` 的個數、位移不能省略；整個欄位被讀寫時換成記號 | repo tools/func_io/func_io.py:178-184,443-479,492-493；run `parse_spec` 拒絕沒有位移的 `pointer x` | 修改 | 補上兩個條件：只作用於 `data_fd2_` 開頭的全域，而且要讀到或寫入整個 4 bytes，否則仍逐 byte 比 |
| `same` 的欄位順序，每個記號一行 | repo tools/func_io/func_io.py:185-192,428-433；run `parse_spec` 拒絕重複的記號 | 保留 | |
| `maxsteps` 是每次呼叫的上限，預設 20000000 | repo tools/func_io/func_io.py:115,224-225,284-286,513；repo tools/func_io/FuncIo.java:302-318；run 以 FuncIo.java 把上限設為 80，同一案例呼叫三次各 52 步的函式，三次都正常返回，重複 50 次的 `REP STOSB` 函式共 55 步 | 修改 | 補上 `log` 的驅動呼叫也用這個上限，以及 REP 每次重複算一步 |

## L22-28 6:e0bb6198e0a1

commit：371b556d4

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| `log` 是原版快照上的驅動呼叫，可寫多行 | repo tools/func_io/func_io.py:148-153,284-302 | 保留 | |
| `from` 的每個不同呼叫是一個案例，一個函式一行，三種參數處理，每個參數都要列 | repo tools/func_io/func_io.py:154-165,320-346；run 以原版 CH02 顯示移動範圍快照跑 `battle_frame_blits.md` 的 `log`，記到 128 次呼叫，去掉重複並加上變體後是 96 個案例 | 保留 | |
| `vary` 只能用在 `value` 參數，從 0 起算，每個值各跑一次 | repo tools/func_io/func_io.py:166-169,241-246,348-351；run 同上，每個 `fd2_rle_blit_sprite` 案例都多出 `arg5` 的兩個變體 | 保留 | |
| 驅動呼叫一次都沒有呼叫到的 `from` 函式被拒絕 | repo tools/func_io/func_io.py；run `test_func_io.py` 的 SpecTest.test_a_from_function_the_drivers_never_call_is_refused 通過：紀錄中三個函式有兩個沒有呼叫時被拒絕，訊息列出這兩個，三個都有呼叫時照常產生案例 | 修改 | 工具原本不報錯，文件寫的是要從報告確認；改成工具拒絕 |

## L30-43 13:61db2582d62c

commit：61a35d758

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| `case` 的名稱、不能重複、至少一個 `call` 或 `ani` | repo tools/func_io/func_io.py:193-200,243-245；run `parse_spec` 拒絕 `a/b`、重複的名稱與沒有呼叫的案例，接受 `a.b-c_1` | 保留 | |
| `buf N zero` 整塊算輸入，`empty` 不算 | repo tools/func_io/func_io.py:519-522；repo tools/func_io/FuncIo.java:88-101；run 以 FuncIo.java 讀 4 bytes：宣告為輸入的沒有回報，`empty` 的回報 4 個沒有提供的 byte，先由前一個呼叫寫入的沒有回報 | 保留 | |
| `buf N file` 是檔案內容，放不下時拒絕；大檔改用 `dat` | repo tools/func_io/func_io.py:207-208,353-359 | 修改 | 補上大於一個緩衝區的檔案會被拒絕 |
| `buf N snap` 是原版快照中的 bytes | repo tools/func_io/func_io.py:209-211,301-305,355-357 | 保留 | |
| `call` 的參數只能是數字與 `bufN` 相加 | repo tools/func_io/func_io.py:118,214-217,262-264；run `parse_spec` 拒絕 `call f &x` | 保留 | |
| `bda` 的範圍 | repo tools/timing/timing.py:272-291；run `parse_spec` 接受 0x400 與 0x4FF，拒絕 0x3FF 與跨出 0x4FF 的兩個 byte | 保留 | |
| `set` 只接受 `data_fd2_` 開頭，整段在該全域內 | repo tools/timing/timing.py:292-310；run `parse_spec` 拒絕 `set foo 1`，`set_address` 在原版、`rebuild`、`c` 三邊都接受 `data_fd2_shared_rng_seed` 的 2 bytes、拒絕 40 bytes | 保留 | |
| `ani` 逐格寫入原始資料並以（區塊數, 緩衝區）呼叫；沒有原始資料的畫格不寫入，照樣呼叫 | repo tools/func_io/func_io.py:220-223,372-378；repo tools/timing/timing.py:424-441 | 修改 | 補上沒有原始資料的畫格怎麼處理，以及編號從 0 起算（`ani_frames` 讀 編號×4+6 的位移） |
| `dat` 把 DAT 資源檔的一筆寫進緩衝區，與 `fd2_load_dat_resource` 載入的相同，編號從 0 起算；大於一個緩衝區的被拒絕；沒有宣告緩衝區會被拒絕 | repo tools/func_io/func_io.py；repo tools/timing/timing.py:411-421；src src/rsrc/rsrc.c:33 fd2_load_dat_resource；run `test_func_io.py` 的 SpecTest.test_dat 與 test_bad_specs 通過：FIGANI.DAT 連續兩筆的內容等於位移表相鄰兩項之間的 bytes，依寫的順序載入 | 修改 | 新增的寫法，與計數規格的 `dat` 相同 |

## L45-45 1:7090c7737d1d

commit：61a35d758

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 緩衝區先就緒，其餘依序執行，狀態延續，案例後還原 | repo tools/func_io/func_io.py:308-310,360-378；repo tools/func_io/FuncIo.java:165-179,276-345；run 以 FuncIo.java 執行：同一案例的第二個呼叫讀到第一個寫入的值，下一個案例讀到快照的原值；run `test_func_io.py` 的 SpecTest.test_dat 通過，兩次 `dat` 各在它後面的呼叫之前載入 | 修改 | 補上 `dat` |

## L46-46 1:ccf35ce99fb1

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 用到的緩衝區都要宣告；位址與大小 | repo tools/func_io/func_io.py:246-259；run `parse_spec` 拒絕 `ani` 用沒有宣告的緩衝區，印出 RAM_SIZE 0x1000000、BUF_STRIDE 0x100000 | 保留 | |

## L47-47 1:95b0c6c5d71f

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 路徑相對 repo 根目錄，遊戲檔取自主工作目錄或 `FD2_GAME_DIR` | repo tools/shared_cache/shared_cache.py:99-118；repo tools/func_io/func_io.py:354,374 | 修改 | 原來沒寫這個環境變數 |

## L48-48 1:d0426a041075

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 案例名稱與去除重複 | repo tools/func_io/func_io.py:313-347；run 產生的名稱是 `fd2_rle_blit_sprite#0:arg5=45`、`fd2_rle_blit_sprite#0:arg5=312`，規格寫的是 0x45、0x312 | 修改 | 補上 k 從 0 起算、值是不帶 `0x` 的十六進位；去除重複也包括變體，比的是參數與緩衝區內容；`build_cases` 不去除 `case` 案例的重複 |

## L52-52 1:29f05d0d0598

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| `0x41A`、`0x41C` 是鍵盤緩衝區指標，`0x46C` 是 tick | ghidra 0x10620-0x10651 fd2_check_keyboard_buffer_nonempty；src src/input/input.c:98-108 | 保留 | |
| 不屬於任何符號，不保證兩邊相同 | repo tools/func_io/func_io.py:443-457；run 對三邊的 CH01 待命快照取 0x46C 與 0x41A，都沒有名稱，tick 三邊都不同，兩個鍵盤指標三邊相同 | 修改 | 原寫兩邊不會相同；實際的快照中鍵盤指標就相同 |
| 沒有寫就讀到會失敗；兩次呼叫之間可以換值；寫入以位址與值比對 | repo tools/func_io/func_io.py:366-369,463-471,709-724；run 以 FuncIo.java 執行：沒寫時 4 bytes 列為讀入，寫了就沒有，兩次呼叫各讀到各自的值，函式寫入 0x41C 的 bytes 有紀錄 | 保留 | |

## L56-56 1:1ada73881b12

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 每一邊寫在自己的位址，函式的寫入照遊戲資料比對 | repo tools/func_io/func_io.py:463-471,524-530；run `set_address` 對三邊給出三個不同的位址 | 保留 | |
| 例子：計時器推進的畫格計數與上一次的 tick | repo tests/func_io/palette_cycle_anim.md；src src/gfx/palette.c:222-240 | 保留 | |
| 兩個呼叫之間以 `set` 改掉前一個呼叫已寫好的全域 | repo tests/func_io/_index.md | 改成連結 | 補上這個用途，細節在正本 |
| 什麼時候該用、值怎麼選 | repo tests/func_io/_index.md | 改成連結 | 原來在這裡重述值要是遊戲會出現的、要附 asm 理由；正本已有完整規定 |

## L60-60 1:533b5198637c

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 過場腳本在原版逐段有標籤，在 src/ 是一個 static 陣列 | ghidra 0x62980 data_fd2_chapter_cutscene_event_script_000；ghidra 0x6299B data_fd2_chapter_cutscene_event_script_001；src src/table/chtab3.c:101 cutscene_event_script_data | 保留 | |
| 指進這段的回傳值與 `pointer` 欄位換成 `&same:記號+位移` | repo tools/func_io/func_io.py:435-441,478,634-635；run 對三邊的 CH01 待命快照把指標表 106 個元素換成記號，三邊完全相同（例如 `&same:script+1b`），不用 `same` 時三邊各不相同 | 保留 | |

## L62-64 3:56cae970aa09

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 原版名稱要是全域，重建版可以是全域或唯一同名的 static | repo tools/func_io/func_io.py:385-433 | 修改 | 補上原版這一邊沒有 static 可用 |
| 執行前逐 byte 核對，不同就拒絕 | repo tools/func_io/func_io.py:602-619,759；run 在三邊的快照上核對 `cutscene_event_script.md` 的宣告，通過，重建版位移改成 +1 時被拒絕，指出第一個不同的位移 | 保留 | |
| 只改指標的記號，讀寫資料本身照各邊的名稱歸類 | repo tools/func_io/func_io.py:443-471；run 同一段資料的第 27 個 byte，原版歸為 `data_fd2_chapter_cutscene_event_script_001`，`c` 邊歸為檔案層級的 static | 保留 | |

## L66-66 1:14f3761441d5

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 實例 | repo tests/func_io/cutscene_event_script.md:17-32 | 保留 | |
