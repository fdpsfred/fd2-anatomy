# tools/code_compare/ -- 兩次重建版建置的逐函式機器碼比對

比對重建版自己的兩次建置（通常是改寫前與改寫後，也可以是任意兩個建置），列出機器碼不同的函式、內容不同的資料區段與受影響的函式。它只回答「這次改動有沒有改變編譯結果」，程式碼不和原版比：與原版行為是否一致由靜態 review 與以原版為正解的差分負責。唯一和原版比的是 `vs-original`：把指定的資料符號對原版逐 byte 比對。第 3 階段依它的結果決定關卡走快速通道還是完整路徑，也用它取得受影響函式名單、區塊涵蓋要查的改變指令，以及合併前判斷主線同期改動有沒有交集。

## 元件

| 檔案 | 用途 |
|---|---|
| `code_compare.py` | 比對工具。`compare OLD NEW` 比兩個建置；`coverage BUILD` 列出走訪與 fixup 位置都沒有比到的程式碼非零 byte；`vs-original BUILD NAME...` 把指定的資料符號對原版逐 byte 比對。建置可以給資料夾（內有 `FD2.EXE` 與 `fd2.map`，或在其 `out/` 底下）、`base`（這個 checkout 所接的主線 commit：`HEAD` 與 `main` 的 merge-base；`base:分支` 換成別的主線分支），或 git commit；commit 的建置經 `tools/shared_cache/` 的 `mainline_build` 取得。`Build.file_offset` 求映像位址在 EXE 檔中的位移（檔案沒有該 byte 時為 None），供改 EXE 檔 byte 的測試使用。LE 映像的讀法與套用內部 fixup 沿用 `tools/asm_align/` 的 `Image`；只接受 32-bit offset 的 fixup（其他種類一律無法判斷），所以每個 fixup 都是 4 byte。 |
| `OrigSymbols.java` | `vs-original` 用的 Ghidra script（唯讀）：列出 FD2.LE 預設位址空間中每個函式與標籤的名稱、位址，以及 Ghidra 在該位址定義的資料項目長度。 |
| `test_code_compare.py` | 測試（見「測試」）。 |

## 方法

**符號**：wlink map（`option map`、`option statics`）的每個符號是一個比對單位；map 的段 N 就是 LE 物件 N，物件 1 是程式碼。物件 1 的符號是函式，其他物件的符號是資料區段。static（map 旗標 `s`）以「名稱@模組」當 key，模組取 map 的 Module 行（`.obj` 取括號中的原始檔路徑、去掉磁碟代號，例如 `life/main.c`：WPP386 記的是完整路徑 `C:\life\main.c`，WCC386 記的是命令列給它的相對路徑，兩者得到同一個 key；程式庫取程式庫檔名加模組，例如 `CLIB3S.LIB(cstart)`），所以不同模組的同名 static 分得開；其他符號以名稱當 key。符號行由共用的讀法 `tools/fd2_build/wlink_map.py` 讀：C++ 編譯器命名的 static 在 map 中寫成整個宣告，名稱取其中的識別字；位址開頭而讀不懂的行使比對停下。

**函式**：從入口沿控制流走訪，只比走得到的指令，函式後面的對齊填充長度改變不會誤報。
- `JMP`、`Jcc`、`CALL` 的相對目標在程式碼物件內、又不是別的符號的入口時就跟過去：分段放置的本體在哪裡都走得到，被呼叫的無名程式碼併入呼叫端。目標是別的入口時只當引用。
- `RET`、間接 `JMP`、`INT3`、`HLT`、`UD2`、遠程 `JMP` 結束該路徑；間接 `CALL` 與 `INT n` 繼續下一條指令。
- 另外的起點：落在函式範圍（入口到下一個程式碼符號）內、本身不是 fixup 位置、不是入口、也不是程式碼物件中的資料（見下）的 fixup 目標（經資料指標進入的程式碼、`switch` 的各個 case）。
- 跳躍表：指令的 fixup 目標若在程式碼物件內、本身又是 fixup 位置，從它起連續的 fixup 位置就是一張表，歸給這條指令。Watcom 把表放在前一個函式的範圍裡，所以不依表所在的範圍歸屬。

走訪的程式（`Build.walk_from`：從指定的起點依上面的規則走訪）也是 `tools/wgd/blockcov.py` 求區塊起點用的那一份；它只從入口出發，另把走到的指令所引用的跳躍表目標當起點，不用範圍內其餘的 fixup 目標。

每條走到的指令以「fixup 欄位與相對跳躍欄位清成 0 的 bytes」加上這些欄位的目標比對，依走訪順序逐條比。目標落在本函式的範圍內時寫成相對入口的位移；其他目標（包括走訪跟進別的函式範圍裡的共用尾段：它隨那個範圍移動，只有那個函式改變時符號寫法不變）同時記成「下方最近符號＋位移」與「上方最近符號－位移」（物件內在那一側沒有符號時，以 `obj<N>.head`——與物件開頭那段資料區段同名，所以引用它的函式也找得到——或 `obj<N>.end` 代替），任一種相同就算同一目標：COMDEF 位移時兩種寫法至少一種不變，折疊基底（`table[i - 1]` 指進前一個符號體內，見 `rebuild_info/equivalence/rules.md`「跨符號讀取不變式」）也比得到。相對跳躍的目標落在所有物件以外時（CRT 中解碼出來的假指令），保留原始 bytes。

**資料區段**：每個符號到下一個符號（最後一個到物件結尾），加上物件開頭到第一個符號的一段（名為 `obj<N>.head`）；同一位址的多個名稱各自得到同一段。

**模組的範圍**：map 以 wlink 的 `option verbose` 寫出時有「Module Segments」一節，列出每個模組在每個 linker 區段佔的位址與大小（程式庫的模組也有）。兩邊的 map 都有這一節時，資料依它再切一次：
- 模組的一塊開頭沒有符號時，那裡另起一個資料區段，名為「`<模組>:<區段名>`」（例如 `anim/anicombt.c:_DATA`；模組取原始檔路徑、去掉磁碟代號，程式庫模組取成員名；同名的第二塊起加 `#2`…）。沒有名稱的資料（區域陣列的初值、字串字面值）因此屬於自己模組的區段，不會併進排在它前面的別的模組的符號。
- 目標多一種寫法：「所在資料區段的起點＋位移」。這種起點比下方最近符號更近時用它，否則就是第一種寫法。三種寫法任一種相同就算同一目標；原本的兩種寫法不變（函式指紋只用第一種，所以也不變）。函式「引用到哪些資料區段」取的是這第三種寫法與上方最近符號的名稱：目標落在某個模組沒有名稱的資料中時，下方最近符號是別的模組的，不算它引用的區段。
- 資料區段到它所在那一塊的結尾為止：那一塊的結尾到下一個符號之間是 linker 在兩個模組之間的對齊填充，全部是 0 而且沒有 fixup 時不算進區段；不是這樣就照舊算進去。
- 任何一邊的 map 沒有這一節（加上這個選項之前的建置）時，兩邊都只依符號切，結果的 `module_segments` 是 `false`。
區段中的 fixup 位置以同樣的兩種寫法比目標，其餘逐 byte 比，BSS 也照映像（全 0）比。以任一種寫法引用到不同資料區段的函式，列為受資料影響。

**程式碼物件中的資料**：C 編譯器以 flat 記憶體模型編譯時，把區域陣列的初值放在模組第一個函式之前（`rebuild_info/original_compiler.md`「記憶體模型」）；CRT 的程式庫模組也有（啟動碼自己跳過的一個變數、三角函式的常數、`itoa`／`ltoa` 的字元表）。程式碼物件內不是入口也不是 fixup 位置的 fixup 目標，同時符合下列兩項時是資料，不當起點：
- 指向它的每個 fixup 都是某條被走訪指令（`LEA` 除外）的記憶體運算元位移。這種指令在原地讀寫那裡的 byte，不產生它的位址；而程式碼只能經由順序落入、跳躍或呼叫（走訪已涵蓋）進入，或經由一個位址值進入，位址值必然是另一種 fixup（立即數、`LEA`、資料中的指標、跳躍表的表項）。
- 沒有被走訪的指令蓋住它。

判定用的走訪從每個入口與每個「依這條規則不是資料」的 fixup 目標出發，所以只有把判定為資料的 byte 當指令解碼才走得到的指令不算數（沒判定為資料的目標仍然是起點，照程式碼走訪）。每個這樣的目標是一個資料區段，到下一個同類目標、下一個程式碼符號、下一個起點或下一條被走訪的指令為止，key 是「下一個程式碼符號的 key`.pre-`到它的距離（十六進位）」（例如 `DLL_read@ail/dllload.c.pre-8`；最後一個符號之後以 `obj1.end` 代替），和其他資料區段一樣比內容、一樣當目標的名稱；所在範圍的函式引用它時也寫成這個名稱，所以內容不同時找得到受影響的函式。函式範圍不因此改變：CRT 的啟動碼跳過自己的資料，資料之後還有它的程式碼。

**改名**：只有一邊有的名稱，以「不含任何符號名稱的內容雜湊」在兩邊的單邊名稱中都唯一時配成改名對；函式與資料分開配對。比對每個目標時都套用改名。沒配到的算新增或刪除，屬於不同。

**LE 標頭**：DOS stub、模組旗標與固定欄位（格式、CPU、OS、頁大小、模組版本、物件數、自動資料物件、heap 大小）、入口與初始 ESP（以目標的寫法比）、每個物件的旗標。由內容決定的大小、位移、頁數、checksum 不比。

**資料符號對原版（`vs-original`）**：唯一和原版比的功能，只比指定的資料符號，用來確認一次改動碰到的資料（例如改了初值或型別的表）仍與原版逐 byte 相同。比對範圍是 Ghidra 在同名標籤定義的資料項目長度（重建版的區段比它短就判定不同）；兩邊的 fixup 位置要相同，指標目標以兩種寫法任一相同為準，重建版名稱去掉 `@模組` 再和 Ghidra 的名稱比；其餘 byte 逐一比。原版的名稱與資料長度取自執行中的 Ghidra（`OrigSymbols.java`），Ghidra 的預設名稱（`LAB_`、`DAT_` 等，同 `tools/asm_align/` 的 `AUTO_NAME`）不當名稱。不提供「比全部資料」：重建版與 Ghidra 切符號的粒度不同（Ghidra 在表中段有標籤、重建版一張表一個符號），逐一比全部只會得到大量不是問題的不同。結果為 `same`、`different`（附第一個不同的位移或不同的指標）、`missing`（Ghidra 沒有這個名稱或同名在兩個位址）、`no-item`（該位址沒有定義的資料項目）；全部 `same` 時結束碼 0，否則 1，指定的名稱不在建置中結束碼 2。

## 輸出

`workspace/code_compare/<tag>/compare.json`（與同名 `.txt` 摘要）：

| 欄位 | 內容 |
|---|---|
| `old` / `new` | 兩邊建置的 EXE 與 map 路徑、標籤，以及比對時 EXE 內容的 sha256（`tools/wgd/blockcov.py` 以它確認比對結果的新建置就是區塊涵蓋率版的參考建置）。 |
| `module_segments` | 資料有沒有依模組的範圍切（兩邊的 map 都有「Module Segments」一節）。 |
| `identical` | 機器碼、資料與 LE 標頭全部相同。此時印出 `ALL SAME`，結束碼 0；有任何不同結束碼 1；輸入無法判斷（檔案讀不到、LE 損壞或有 32-bit offset 以外的 fixup、map 有不認得的符號行或位移超出物件的符號、同一 key 出現在兩個位址）結束碼 2。 |
| `functions.different` / `only_old` / `only_new` / `renamed` / `affected_by_data` | 機器碼不同的函式、只有一邊有的函式、改名對、引用不同資料區段的函式（後者以新建置的名稱列出，不含已列在 `different` 的）。 |
| `data.different` / `only_old` / `only_new` / `renamed` | 資料區段的同類結果。 |
| `header` | 不同的標頭欄位與兩邊的值。 |
| `fingerprints.old` / `.new` | 每個函式的指紋：正規化後指令序列的 sha256，目標只用「下方最近符號＋位移」的寫法。指紋相同保證比對判定相同，反之不保證（例如只有上方寫法相同的全域位移），所以拿指紋判斷過期的一方只會偏保守。 |
| `changed_instructions` | 兩邊都有、機器碼不同的每個函式，在新建置中被序列差分標為改變的指令位址：`replace`、`insert`；`delete` 記在刪除點之後的那條新建置指令（`delete-at-end` 記在最後一條）。兩邊的指令序列依走訪順序以 `difflib` 對齊，長度相同的取代段再以兩種寫法的目標規則逐條確認。 |

「受影響的函式」＝`different`、`only_new`、`affected_by_data` 三者的聯集，由 `code_compare.affected_functions(compare.json 的內容)` 求出；`tools/wgd/cases.py`（挑整局差分案例）、`tools/fd2_play/golden_cov.py`（挑 golden 場景）、`tools/code_emit/unit_scope.py`（單元測試要不要跑）都用它。

`coverage` 的輸出是 `workspace/code_compare/<tag>/coverage.json` 與 `.txt`：每段沒被比到的非零 byte 的位址、長度、所在符號與內容。`vs-original` 的輸出是 `workspace/code_compare/<tag>/vs_original.json` 與 `.txt`：每個指定符號的結果與說明。

## 已知誤報的方向

誤報都在保守方向（判定不同、實際上沒有改變行為），沒有已知的漏報：
- 沒有名字的資料在同一個模組之內從一個符號的尾巴搬到另一個符號的尾巴，或在模組之內新增、刪除：它前面那個符號的區段判定不同，引用那個符號的函式列為受影響。跨模組的不會（見「模組的範圍」）；map 沒有模組範圍的建置則不分模組，全部照這一條。
- 目標落在一個模組那一塊的結尾附近時，「上方最近符號」是下一個模組的區段；下一個模組的那個區段不同時，這個函式也列為受影響。
- 兩個名稱互換（兩張表的名字對調）：兩個區段與引用它們的函式判定不同；讀緊鄰在前的另一張表、只以「上方最近符號」寫法碰到互換的表的函式也列為受影響。
- 函式內只有區塊的擺放位置改變（每條指令相同、相對入口的位移或落下的下一條不同）也判定不同。

## 機器碼相同仍不代表行為相同的情況

依賴相鄰符號的執行期越界讀取：資料版面因全域的位置移動或改名而改變，但程式碼與資料內容都不變時，本工具判定相同，越界讀到的鄰居卻已經不同。這類讀取違反「跨符號讀取不變式」，由 `tools/oob_index_audit/` 與第 3 階段「找差異」的步驟負責，不在本工具的判定範圍內。

## 測試

`python tools/code_compare/test_code_compare.py [-k Unit|Head|StaticModules|CodeData|VsOriginal|History|ModuleSegments]`（以 WMI 開獨立的 process 執行；快取沒有的建置要 DOSBox-X 與 Watcom，`VsOriginal` 要執行中的 Ghidra 開著 FD2.LE）：

- `Unit`：map 的「Module Segments」一節的讀法（接續行沿用上一行的模組、下一節的標題為止、沒有這一節回傳 None、第一行沒有模組名被拒）、第三種寫法（模組的起點比下方符號近時取它、同樣近時取它、沒有模組範圍時等於第一種；只有第三種相同也算同一目標、套用改名、一邊沒有第三種時不比；引用的區段取第三種與上方符號）、受影響函式的聯集（`affected_functions`）、兩種寫法的目標規則、物件開頭區段的目標名稱與區段 key 相同、模組 key（相對路徑與帶磁碟代號的完整路徑得到同一個 key）、改名只配唯一者、改變指令位址的四種標記（取代、插入、刪除、刪除在結尾）與「另一種寫法相同就不算改變」。
- `Head`：HEAD 的主線建置（`shared_cache.mainline_build`）。自己比自己全部相同，結果記下的兩邊 sha256 等於 EXE 檔的 sha256；突變測試：每個函式走到的每個非 fixup byte 逐一改掉、每個 fixup 改指向同物件的另一個符號、每個資料區段的每個非 fixup byte 逐一改掉、每個比對的標頭欄位改掉，全部要判定不同（標頭改壞到讀不出 LE 時判定無法判斷，也不會說相同），沒有漏報；不在任何函式走訪與資料區段內的 fixup 不得位於遊戲函式；CLI 對改過一個程式碼 byte 或資料 byte 的 EXE 檔回傳 1、相同回傳 0、讀不到回傳 2；涵蓋檢查：遊戲函式（`fd2_*` 與 `main`）中沒被比到的非零 byte 必須是 `RET`／`JMP` 之後的 Watcom 對齊填充編碼，其餘必須在程式庫模組（CRT）裡，或是程式碼物件開頭第一個符號之前的一段（CRT 啟動碼的 `BEGTEXT`）。
- `Head`（模組的範圍）：HEAD 的 map 有模組範圍；每一塊都在資料區段之內、都有區段在它的結尾結束、開頭沒有符號的那一塊以「模組:區段名」起一段；沒有進任何區段的 byte 都是 0、沒有 fixup，把其中一個改成非 0 後它回到前一個區段、比對判定不同；拿掉 map 的這一節當成另一邊時，兩邊都只依符號切、判定相同、`module_segments` 為 false。
- `ModuleSegments`：一次真實的改動（`c0d8f3c1`，8 byte 的全域表改成 `fd2_grant_spell_to_char` 區域陣列的初值，位址與內容都沒變）與它的父 commit，各以本 checkout 的建置 script 建置（共用快取的 `code_compare_modseg` namespace）。依模組切：只有這個函式不同，舊的符號區段與新的「模組:區段名」區段是同一個範圍、同一份內容、同一個模組，沒有資料區段不同、沒有受資料影響的函式。不依模組切（`compare(..., modules=False)`）：排在表前面、屬於別的模組的符號區段判定不同，被列為受影響的函式都引用那個符號。
- `StaticModules`：在 HEAD 匯出的 src/ 中，兩個不同資料夾各自的第一個 `.c` 加上同名的 static 變數與讀它的函式後建置（存在共用快取的 `code_compare_variant` namespace）：兩個 static 以「名稱@模組」分開、模組正確，每個讀取函式只引用自己模組的那一個，比對結果列為新增；把這份 map 的 static 行改寫成 C++ 的寫法後，讀出的符號、模組、函式與資料區段都相同、兩者比對為相同，寫法讀不懂的行被拒。
- `CodeData`：HEAD 匯出的 src/ 建置兩次，`ail/dllload.c` 分別加 `-ms` 與 `-mf`（存在 `code_compare_variant` namespace，另存 `dllload.obj`）。flat 那一份：目的檔 `_TEXT` 第一個符號之前的 8 byte（直接從目的檔讀）就是 EXE 中模組第一個函式之前的 8 byte，成為兩個各 4 byte 的資料區段、不是起點；前一個遊戲函式的範圍不變、沒有任何指令落在這 8 byte 內、指令序列與指紋和 small 那一份相同，涵蓋檢查不列這 8 byte。兩份建置其餘的這類資料都在程式庫模組、也只被程式庫的函式引用，兩份相同。small 對 flat：不同的函式正好是 fixup 指向這兩個值的兩個函式，各只有讀取的那一條指令改變，新增的資料區段正好是這兩個。改掉其中一個值的一個 byte：沒有函式不同，該資料區段不同，受影響的函式包含讀它的函式、不含只讀另一個值的函式，其餘的都是引用前一個函式的函式（第一個值是那個函式內每個位址的「上方最近符號」）。對第一個值多加一個引用：立即數、`LEA` 的位移、資料物件中的指標、跳躍表的表項，每一種都讓它變回起點（照舊被當成前一個函式的指令走訪，一路走過第二個值，所以第二個值也不再是資料）；多一條在原地讀它的指令則仍是資料。讀取指令改成讀某條被走訪指令的中段：那個位址不是資料。把第一個值的 byte 改成一條讀另一處的指令：那一處不是資料，因為判定用的走訪不從資料出發（從全部目標出發時這條指令才算數）。
- `VsOriginal`：已知與原版相同的 4 個資料符號（`data_fd2_battle_item_effect_table`、`data_fd2_orphan_packed3_table`、`data_fd2_battle_teleport_dest_world_x`／`_y`）判定相同，沒有指標的另以兩邊映像的原始 bytes 交叉比對；第一個符號的每個非 fixup byte 改掉都判定不同；第一個有指標且判定相同的資料符號，指標改指向下一個符號後判定不同；CLI 的結束碼。
- `History`：git 歷史中的 commit 與它的第一個父 commit 各建置一次（以本 checkout 的 `tools/fd2_build/build_fd2.py` 建置匯出的 `src/`、`libs/`，因為這些 commit 早於 `shared_cache` 需要的建置選項；它們的 src/ 是 C++ 編譯器不接受的 C，所以照當時的方式全部以 C 編譯器 WCC386 加 `-ms` 編譯；建置存在共用快取的 `code_compare_history` namespace，輸入是 commit、建置 script 與編譯器設定）。改名、參數改名、struct 欄位改名、protos 去重、移除除錯碼各類共 9 筆全部相同，且單邊名稱全部自動配成改名對；修折疊基底 bug（`68bddc10`）只有 `fd2_run_revive_menu_main` 不同，改變指令位址與兩邊範圍逐條線性反組譯的差異相同（1 條）；關掉數學 intrinsic（`15d32073`）只有 3 個函式不同、正好在加上 `__NO_MATH_OPS` 的 3 個 `.c` 各一個；加 const（`b6a9b9cb`，兩張表連同內容從 `_DATA` 搬到 `CONST2`）依模組切時全部相同，不依模組切時程式碼全部相同、2 個資料區段不同（原本跟在一張表後面的無名資料改跟在另一張後面），受影響的 5 個函式正好是兩邊引用這兩個區段的函式；成對互換兩張表的名稱（`12b906f0`）5 個函式與 2 個資料區段不同，兩個區段的內容正好互換，不同的函式都以「下方最近符號」引用其中一張，受影響的函式只以「上方最近符號」碰到它們。

## 跑法

```bash
python tools/code_compare/code_compare.py compare <改寫前建置或 commit> <改寫後建置或 commit> [--tag T]
python tools/code_compare/code_compare.py compare base workspace/fd2_build/exe      # 所接的主線 commit vs 這個 checkout 的建置
python tools/code_compare/code_compare.py compare base main                        # 合併前：所接的 commit 之後主線改了哪些函式
python tools/code_compare/code_compare.py coverage workspace/fd2_build/exe
python tools/code_compare/code_compare.py vs-original workspace/fd2_build/exe data_fd2_battle_item_effect_table
```
