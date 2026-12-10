# tools/compiler_id/ -- 原版的編譯器與原始碼語言的驗證

判定原版遊戲函式是哪一個 Watcom 編譯器（C 編譯器 WCC386 或 C++ 編譯器 WPP386）的輸出、有沒有混用，以及原始碼是不是 C 風格。結論在 `rebuild_info/original_compiler.md`；這裡是產生證據的工具。工具只產生計數與清單，「哪一類差異算什麼」與「某個函式為何偏向某一邊」由判斷者讀 asm 決定，寫在 `signatures.py` 的偵測器與 `data/` 的紀錄。

所有 Watcom 工具（WCC386、WPP386、WCL386）都在 DOSBox-X（`-silent`）內以 `BIN`、`BINB` 目錄的版本執行，經 `tools/dosbox_slots/` 的名額啟動（工具名 `compiler_id`）；主機端只寫批次檔、讀目的檔與原版。原版的函式清單與 `__CHK` 的位址取自 `ghidra_snapshot/functions.txt`，標籤取自 `ghidra_snapshot/labels.txt`，bytes 與 fixup 取自真實的 `FD2.LE`；腳本中沒有寫死的位址或數量。中間產物與輸出都在 `workspace/compiler_id/`。

## 元件

| 檔案 | 用途 |
|---|---|
| `omf.py` | Watcom 目的檔（Easy OMF-386，`rebuild_info/link/omf_386.md`）的讀法：區段與內容（`LEDATA` 與重複資料的 `LIDATA`，後者是編譯器放零初值用的）、公開符號、外部符號、communal 變數、fixup（位置、寬度、目標）、要求的預設程式庫。遇到不認得的紀錄就拋例外，不略過；`LIDATA` 之後緊接的 fixup 也拋例外。`functions`：把程式碼區段依公開符號切成函式，每個 byte 都要有資料紀錄。第一個公開符號之前的 byte（`leading_data`）只在判定為資料時接受：區段的位移 0 有被引用，指向這一段的每個 fixup 都是區段內某個函式中一條指令（`LEA` 除外）的記憶體運算元位移（目標是 fixup 的位移欄加上存在該位置的值），而且區段內沒有相對跳躍或呼叫進入這一段；這種指令在原地讀寫，不取位址，也沒有流程進得去，所以這一段不會是漏在函式之外的程式碼。函式從符號起逐條線性解碼。沒有引用、引用位於立即數、`LEA`、資料區段或這一段自己、自我相對的 fixup、不是 32 位元的 fixup、指向群組的 fixup，都拋例外。 |
| `cid.py` | 共用的事實與量法。`Original`：原版的遊戲函式與其機器碼（範圍取快照的本體大小，本體沒有以 `RET`／`JMP` 結束而下一個函式緊接其後時延伸進去：快照把「另一個函式從第二條指令進入」的編譯函式切成兩個）。`object_functions`：目的檔 `_TEXT` 中每個遊戲函式的機器碼（範圍取自 `omf.functions`，所以接受第一個符號之前的資料）。`Code.norm`：把 fixup 欄位清成 0、跳躍與呼叫只留助記符的指令序列，兩邊以它比較。`distance`：兩個序列之間要刪除加插入的指令數（最長共同子序列，精確值）。`Code.probe`：開頭 `PUSH n`／`CALL __CHK` 的 `n`。`loop_heads`、`loops`、`byte_compares`：迴圈排列與位元組比較的計數（迴圈分成「`L` 與 `T` 之間沒有跳躍與呼叫」的嚴格形狀與不設這個條件的寬鬆形狀：WCC386 加 `-ox` 會產生寬鬆的那一種）。 |
| `compile.py` | 在 DOSBox-X 內編譯。一次建置以 3 個字元的 tag 命名：`C`／`P`（WCC386／WPP386）＋版本（`0`、`A`、`B`、`C` 代表 9.5、9.5a、9.5b、9.5c）＋`S`（src/），例如 `CAS`、`P0S`；`B` 開頭（`compile.py build`，tag `BAS`）是照建置的方式編譯，每個檔用正式建置給它的編譯器（`build_fd2.file_cc()`）；選項組的建置是 `C01`、`P01`…（`OPTSETS` 的索引）。第一個字元另有 `K`／`Q`：WCC386／WPP386 在個別檔案的旗標之後再加 `-ms`（small 記憶體模型），以 `--compilers KQ` 指定（`KAS`、`QAS`、`K01`、`Q01`…）。整份 src/ 比較兩個編譯器時用這兩個：正式建置的旗標是 flat 模型，WCC386 在 flat 模型下把 `const` 資料與區域陣列的初值放進 `_TEXT` 的開頭，而且取它的位址來引用，`omf.functions` 無法判定那一段是資料而拒絕這種目的檔；兩種模型的指令差別只有字串指令之前載入 `ES`（`memmodel.py`）。`copy_src()` 複製一份 src/ 給會改動原始碼的實驗（`asmdecl.py`）。個別檔案另加的旗標取自 `build_fd2.file_cf()`，寫在命令列上、排在選項組之前（`asmdecl.py` 的建置相同）。旗標與正式建置相同（`build_fd2.CC_CF` 給每支編譯器的旗標，各經該編譯器的環境變數傳入；呼叫端指定旗標時兩支都用指定的）。`batch()` 是共用的 DOSBox-X 批次執行（`redirector=True` 時打開 DOSBox-X 的 network redirector，只有 `quirks.py` 用）。 |
| `wppcheck.py` | src/ 與 tests/ 的每個 `.c` 是否都能以 WPP386 編譯而沒有任何錯誤或警告（`rebuild_info/src_conventions.md`「C++ 編譯器接受的寫法」）。把 src/ 與 tests/ 的原始檔複製到暫存區，以正式建置給 WPP386 的旗標（`build_fd2.CC_CF`）去掉記憶體模型選項（flat）編譯，不連結。每個檔照建置的方式編譯一次；內文提到 `FD2_REPLAY`、`FD2_PORTABLE_C` 的檔另外各加定義該巨集再編譯一次；`tests/play/` 一律加 `-DFD2_REPLAY`。不編譯正式建置的表（`build_fd2.FILE_CC`）交給 C 編譯器的檔（`ail/dllload.c`）。全部沒有訊息時結束碼 0。 |
| `survey.py` | 逐函式比較：原版對兩次建置各自的距離、哪一邊近、兩次建置是否相同、堆疊探測數值、兩個特徵在三邊的計數，寫成 `survey_<a>_<b>.tsv` 並印出彙總；`--by-file` 加印逐檔表，`--against TAG` 另比兩次建置的每個函式是否逐 byte 相同。`--table TAG…` 改成每個建置一列（與原版相同的函式數、距離總和、各特徵的計數），用來比版本與選項組。`--runs` 不需要建置：原版的函式依位址排列，帶有 WPP386 那一邊特徵與 WCC386 那一邊特徵的各有幾個，以及沒有特徵的最長連續區段。 |
| `diffcat.py` | `hunks`：兩次建置之間每一段不同的指令，化成樣式（暫存器依寬度、數字一律代換）後依出現次數列出，是判斷者命名差異類別的依據。`count`：每個偵測器在原版與兩次建置的出現次數與函式數，以及有多少段差異含有偵測器命中的指令。`sides`：每一段差異原版與哪一邊相同（那一邊的指令全部對得上原版），依段內命中的偵測器分列，沒有偵測器的再分成「同樣的指令、不同的暫存器或位移」與其他；`--list 偵測器` 加印該類的每一段。 |
| `units.py` | 原版的編譯單位。`clusters`：原版每個遊戲函式離開自己本體的直接跳躍與「不帶 `RET`／`JMP` 接上下一個函式」的地方，把這些連結的位址範圍重疊的併起來，就是曾經一起編譯的程式碼段；另印出離開自己本體的函式數、其中時序敏感的個數，以及目前的建置中與原版只差結尾一條 `JMP` 的函式。`probe 前檔 後檔 函式...`：在 src/ 的副本上把「後檔」單獨編譯、以及排在「前檔」之後合成一個編譯單位編譯（DOSBox-X 內，建置給後檔的編譯器與選項），對照每個函式的指令數、與原版的距離與結尾。 |
| `signedness.py` | 條件跳躍的號性與原版不同的地方：原版的每個遊戲函式與正式建置（`workspace/fd2_build/exe/out/obj`，`--obj` 可改）的同名函式對齊後，列出原版與建置只差在有號／無號條件跳躍（`JA`／`JG`、`JAE`／`JGE`、`JB`／`JL`、`JBE`／`JLE`）的每一處與它前面的比較；可給函式名只看那幾個。數值在 0x80000000 以上時這是行為差異。只列事實，哪一邊對由判斷者讀原版 asm 決定。 |
| `signatures.py` | 判斷者命名的差異類別，寫成偵測器（輸入一個函式的機器碼，輸出命中的指令位置），各附它出現在哪一個編譯器的輸出。 |
| `explain.py`、`data/nearer_wcc.tsv` | 對距離偏向某一邊的函式，列出「原版與贏的一邊相同、輸的一邊不同」的每一段與兩邊的指令。`data/nearer_wcc.tsv` 是判斷者逐一讀過後寫下的成因（`truth_test`、`mask_literal`、`const_width`、`signedness`、`regalloc`、`src_structure`）；`--nearer a --rollcall` 點名紀錄與目前偏向 WCC386 的函式是否一致（每次重新計算，不讀先前的輸出）。 |
| `micro.py`、`micro/*.c` | 小型測試檔在 36 組編譯選項下以兩個編譯器編譯，列出每個偵測器在每個函式命中的選項組數；`--show` 改成印出每個函式在正式建置旗標下兩個編譯器的指令。基礎旗標是正式建置給遊戲檔的旗標（`build_fd2.CC_CF` 中預設編譯器的那一組，去掉 include 路徑），兩個編譯器都用它。`bodies()` 回傳一個目的檔中每個函式的指令；內容與前面某個函式相同而被編成 `PUSH n`／`JMP` 的函式，取跳躍落點所在函式的指令，所以兩個函式不論有沒有被合併都能比（`--show` 也用它）。`loops.c` 是 34 種迴圈寫法，`compare.c` 是 66 種位元組與 word 的比較、零值測試與遮罩寫法，`arith.c` 是字面常數、`#define` 與 enum 常數在除法、擇一與比較中的寫法，`strings.c` 是重複使用的字串常數，`enums.c` 是 enum 常數對同值的字面常數與 `#define`：每種用法（遮罩後測試、擇一當值、比較、設定與清除位元、指定、有號比較、有號除法與取餘數、乘法、當引數）各以一個位元組的 enum、兩個位元組的 enum、含 0x7FFFFFFF 成員的 enum、不具名 enum 與各種轉型寫一次，是 `rebuild_info/src_conventions.md`「enum 常數在三種用法要寫成 `(int)常數`」的依據。`mathi.c`、`mathn.c` 是不定義與定義 `__NO_MATH_OPS` 時呼叫 `sqrt`、`sin`、`cos` 的同一份程式（`rebuild_info/equivalence/rules.md`「math intrinsic 呼叫形式」的依據）；`bss.c`、`bssdecl.c` 是五個未初始化全域，後者先以相反的順序宣告成 `extern`（同檔「相鄰性不變式」的依據）。`layout.c` 是型別版面與常數：各種值域的 enum 的大小與號性、enum 型別的欄位對 `uint8` 欄位（enum 常數與 `#define` 常數）、bitfield 對遮罩寫法、pack(1) 結構中奇數位移的欄位、`offsetof` 當常數運算式（回傳值、引數、`case`、初值、陣列大小形式的斷言）；`anon.c` 是 pack(1) 結構中的匿名 union，`anonst.c` 是匿名 struct（只有 C 編譯器接受）。`dimok.c`、`dimneg.c` 是只有一個陣列大小形式的斷言的檔，條件成立與不成立各一。這五個檔是 `rebuild_info/equivalence/watcom_abi.md`「型別版面與常數的 codegen」的依據。`auxlate.c`、`auxearly.c` 是以名稱呼叫後面函式的 `#pragma aux` 程式碼字串，前者把字串放在被呼叫函式的定義之後、後者放在之前（`rebuild_info/src_conventions.md`「C++ 編譯器接受的寫法」的依據）。 |
| `quirks.py`、`micro/mixdecl.c`、`hello.c`、`dupsym.c`、`args.c`、`flagchk.c` | `rebuild_info/build_test/toolchain_quirks.md` 每一條陷阱的實測，只回報事實（`collect()` 回傳、CLI 印出），預期值在測試。兩次 DOSBox-X 執行，第一次關掉 network redirector（與所有建置相同），第二次打開、只跑被它影響的工具。量的是：區塊中間的宣告在兩個編譯器下能不能編譯（`mixdecl.c`）；主幹超過 8 個字元的原始檔、目的檔在編譯器、WLINK、WLIB 的命令列與指令檔中的結果；批次檔的多行 `if`／`else` 區塊、`rename` 到已存在的檔；`%VAR%` 展開後的行有多少送到程式（內部命令的行、交給 WPP386 的命令列尾端以 `flagchk.c` 檢查最後一個旗標有沒有到、交給 DOS/4G 程式的尾端由 `args.c` 印回來），以及同一組旗標寫在呼叫行上與放在編譯器的環境變數裡的差別；`hello.c` 以 `system dos4g` 連結後在 PATH 與目前目錄有沒有 `DOS4GW.EXE` 時能不能執行；`dupsym.c` 的兩份目的檔連結進同一個程式時 WLINK 的訊息；redirector 打開時 WLINK、WLIB（命令列與 command file）、WPP386 各自的結果。 |
| `datalay.py` | 不靠機器碼的證據。`strings`：每個模組 `CONST` 區段的字串常數序列在兩次建置的差別，哪一邊的序列在原版中連續出現，以及每個字串在原版的份數對兩次建置的總數。`consts`：每個公開資料符號在兩次建置所在的區段，對照它們在原版的位址是否各自成段。`micro`：`strings.c` 在 36 組選項下的份數。 |
| `asmdecl.py` | 手寫組語函式的宣告方式（兩個編譯器都以 small 模型編譯，`compile.py` 的 `K`、`Q`）：從原版找出呼叫它的每個函式，對五種宣告（不加、`#pragma aux … modify [eax ebx ecx edx]`、`cdecl` 關鍵字、`#pragma aux (cdecl)`、`extern "C"`）各建置一次，比較呼叫者對原版的距離。`--each` 改成每個目標各做一次（一個呼叫者呼叫兩個目標時不會算到兩邊）：每個目標有自己的一份 header 副本、只改它的宣告（不加、`modify`、`#pragma aux (cdecl)`；原有的 `modify` 那一行先拿掉，它多列的暫存器保留在 `modify` 那一種），只編譯定義呼叫者的檔。不給目標時取 `data/no_probe.tsv` 判為手寫組語、且被帶堆疊探測的函式呼叫的全部函式。`data/asm_decl.tsv` 是判斷者對這些函式逐一寫下的宣告決定（附寫下時的呼叫點數與兩個編譯器下的距離，`direct` 是自己的建置實驗變近、`uniform` 是依同模組一致歸類）；`--rollcall` 點名它正好涵蓋這些函式、而且 `src/include` 的原型帶著紀錄寫的宣告。 |
| `noprobe.py`、`data/no_probe.tsv`、`micro/noprobe.c` | 原版沒有堆疊探測開頭的遊戲函式逐一判定是手寫組語還是編譯器的輸出。`list`：每個函式怎麼被進入（來自帶探測與不帶探測函式的 `CALL`、別的函式跳進來、前一個函式順序落入、位址存在資料中、`PUSH n` 加 `JMP` 到另一個函式的 `CALL __CHK`）。`forms`：每個函式有哪些指令形式（助記符加運算元種類）在原版帶探測的函式與指定的建置中都不存在；`--micro` 把小型測試的編譯結果也算進去。`dir`：有兩種編碼的暫存器間指令各用哪一種。`dist`：與指定建置中同名函式的距離。`dump`：全部指令與 bytes，給判斷者讀。`live`：帶探測的函式呼叫每個不帶探測的函式時，有幾個呼叫點把值留在 `EBX`／`ESI`／`EDI`／`EBP`／`ECX`／`EDX` 跨越呼叫（暫存器的某一部分在呼叫之後、被寫入之前被讀取；分低位元組、第二個位元組、高半部追蹤），並列出呼叫帶探測函式的同一個計數當基準；加暫存器名稱時列出每個這樣的呼叫點與第一個讀取它的指令。`micro`：`micro/noprobe.c`（把這些函式做的事以 C 寫成的各種寫法，另有一個本體是內嵌組語的函式）在 `micro.py` 的 36 組選項加 `EXTRA_SETS` 的 7 組下編譯，列出編譯出的暫存器間指令編碼、字串指令與 `LOOP` 等形式、`cdecl` 函式與一般函式各保存哪些暫存器。`rollcall`：`data/no_probe.tsv`（判斷者逐一讀過 asm 後寫下的判定 `asm`／`compiler_tail` 與依據）正好涵蓋 `list` 的每個函式。 |
| `dllload.py` | 音效程式庫的支援模組 `DLLLOAD.C`（`src/ail/dllload.c`，vendor 的模組、不是遊戲函式，所以不在 `noprobe.py` 與 `survey.py` 的範圍）：以指定的編譯器（預設是正式建置給這個檔的 `build_fd2.file_cc()`）、版本與選項編譯這個檔，列出每個函式的原版與編譯後 byte 數、與原版同名函式的距離，以及目的檔各區段的大小（看編譯器把模組的資料放在哪裡：照建置的方式是 flat 模型，`_TEXT` 開頭有 8 byte，這一段要通過 `omf.leading_data` 的判定；`--opt=-ms` 時沒有）。全部距離為 0 時結束碼 0。 |
| `memmodel.py`、`micro/model.c` | 記憶體模型（`-ms`／`-mf`）。`micro`：`micro/model.c`（帶初值的區域陣列與結構、各種大小的結構複製、程式庫的字串函式、字串與浮點常數、`switch`、`const` 與 `static` 資料（陣列，以及不是陣列的純量、`double` 與結構）、函式指標表、4／3／1 byte 帶初值的區域陣列、在定義它的模組裡比較 `const` 純量與不帶 `const` 的全域）以兩個編譯器在不給 `-m` 選項、`-ms`、`-mf` 下編譯（不加與加 `-oi`），列出不給選項與 `-mf` 的目的檔是否逐 byte 相同、各區段大小、群組、要求的程式庫、被放進 `_TEXT` 的資料，以及每個函式的字串指令、載入 `ES` 的指令、兩種模型的指令序列距離、資料 fixup 指向的區段。`matrix`：同一個檔在正式建置旗標加 `-ms` 之後再加 `micro.py` 的每一組選項，列出載入 `ES` 的函式數。`orig`：原版不是手寫組語（`data/no_probe.tsv`）的每個遊戲函式的字串指令、載入 `ES` 的指令、指向程式碼物件而不是呼叫或跳躍運算元的 fixup，以及其他函式中載入 `ES` 的指令數。函式的範圍不含排在下一個函式之前的跳躍表（符號範圍結尾連續的、指向同一個程式碼段的 4 byte fixup）。 |
| `driver.py` | 編譯驅動程式 WCL386 對 `.c`、`.cpp`、`.cc`、`.cxx` 各執行哪一個編譯器（編譯器的版權行與目的檔的符號修飾）。 |
| `strings_scan.py` | 執行檔中可能透露原始碼語言的字串：原始檔名、Watcom C++ 修飾名稱、C++ 執行期符號與訊息、斷言文字、編譯器與執行期的版權行。可指定 repo 外的執行檔。 |
| `traces.py` | C++ 可能留下的痕跡。`runtime`：快照與 CRT 對照表中的 C++ 執行期名稱。`init`：啟動程式走訪的初始化表與結束表每一筆指向的函式。`tables`：資料物件中連續兩個以上的函式指標，以及遊戲函式中把這種表的位址經暫存器寫入記憶體的指令（建構子寫入虛擬函式表指標的形狀）。`repeats`：在多個函式中重複出現的指令片段。 |
| `test_compiler_id.py` | 測試（見「測試」）。 |

## 跑法

```bash
python tools/compiler_id/compile.py build               # 照建置的方式編譯 src/（BAS）
python tools/compiler_id/compile.py src                 # 9.5a 兩個編譯器以 small 模型編譯 src/（KAS、QAS；`--compilers` 的預設是 KQ）
python tools/compiler_id/compile.py src --versions 0ABC # 四個版本（K?S、Q?S），約 12 分鐘
python tools/compiler_id/compile.py options --compilers KP  # 9.5a 以各選項組編譯 src/（K01…、P01…）
python tools/compiler_id/wppcheck.py                    # src/ 與 tests/ 以 WPP386 編譯有沒有錯誤或警告
python tools/compiler_id/compile.py status              # 每個 tag 的目的檔數與編不過的檔
python tools/compiler_id/survey.py BAS BAS                 # 重建版實際的建置對原版（同一個 tag 給兩次：只看它與原版的距離）
python tools/compiler_id/survey.py KAS QAS --by-file
python tools/compiler_id/survey.py KAS QAS --against K0S   # 另比 KAS 與 K0S 逐函式是否相同（兩個 tag 都要先建置）
python tools/compiler_id/diffcat.py hunks KAS QAS --min 3
python tools/compiler_id/diffcat.py count KAS QAS
python tools/compiler_id/diffcat.py sides KAS QAS
python tools/compiler_id/survey.py --table BAS KAS P01 K01      # 每個建置一列（P 是 flat、K 是 small 模型）
python tools/compiler_id/survey.py --runs                       # 依原版位址的特徵分布
python tools/compiler_id/explain.py KAS QAS --nearer a  # 加 --rollcall 點名成因紀錄
python tools/compiler_id/micro.py loops                 # 或 compare；arith --show 印出指令（layout、anon 同）
python tools/compiler_id/quirks.py                      # 工具鏈陷阱的實測，約 1 分鐘
python tools/compiler_id/datalay.py strings KAS QAS     # 或 consts KAS QAS、micro
python tools/compiler_id/asmdecl.py fd2_update_palette_cycle_anim fd2_rle_blit_sprite
python tools/compiler_id/asmdecl.py --each              # 每個手寫組語函式各做一次，寫 asmdecl_each.tsv
python tools/compiler_id/asmdecl.py --rollcall          # 宣告紀錄對函式清單與 src/include
python tools/compiler_id/noprobe.py list                # 或 dump、live [ebx]、micro、rollcall
python tools/compiler_id/noprobe.py forms BAS P15 P16 P17 --micro   # dir、dist 同樣給建置的 tag
python tools/compiler_id/dllload.py                      # 或 --versions 0ABC、--opt=-3s、--pp
python tools/compiler_id/memmodel.py micro              # 或 matrix、orig
python tools/compiler_id/driver.py --versions 0ABC
python tools/compiler_id/strings_scan.py                # 或加上其他執行檔的路徑
python tools/compiler_id/traces.py runtime              # 或 init、tables、repeats
```

`survey.py`、`diffcat.py`、`explain.py`、`datalay.py strings|consts` 讀 `compile.py` 已經產生的建置，沒有就報錯，不假設 `workspace/` 有任何資料。

## 判讀時要知道的事

- 整份 src/ 比較兩個編譯器時用 `K`、`Q`（兩邊都加 `-ms`），重建版自己與原版的距離用 `BAS`（照建置的方式，flat 模型）；`C` 開頭的 flat 建置只有不含 `const` 資料與帶初值區域陣列的檔讀得了。
- `ail/dllload.c` 以 WPP386 編不過（`build_fd2.FILE_CC` 把它交給 C 編譯器），`P`、`Q` 的建置少這一個目的檔；它沒有遊戲函式，`survey.py` 把它列在「編不過的檔」，`asmdecl.py --each` 與 `noprobe.py` 讀建置時略過它（`compile.not_its_compiler`），其他的檔編不過就停下。
- 逐函式的數字隨 src/ 改變：距離量的是「src/ 以某個編譯器編譯」與原版的差，src/ 的寫法（型別、迴圈形式、常數以 enum 或字面值寫）本身就會讓它偏向某一邊。`data/nearer_wcc.tsv` 是寫下它時的 src/ 的紀錄，`--rollcall` 列出之後多出或消失的函式。
- 沒有堆疊探測開頭的函式不是一般編譯出來的完整函式（手寫組語、編譯器合併出來的尾段，逐一的判定在 `data/no_probe.tsv`），兩個編譯器的距離對它們沒有意義；彙總把有與沒有分開列。
- `noprobe.py live` 的存活分析把 `CALL` 當成只寫入 `EAX`、其他暫存器原樣通過，所以「留在某個暫存器跨越呼叫」是呼叫者的行為，不預設被呼叫者的慣例。以 32 位元指令運算 16 位元的值時，高半部的讀取會被算成存活（結果只取低 16 位元時是假的），`ECX`／`EDX` 在基準列的少數幾筆就是這種；加暫存器名稱可以逐筆看到是哪一條指令。
- `compile.py` 的選項組 16 以後加了 `-DFD2_PORTABLE_C`：手寫組語函式編的是可攜 C 版，用來看「同一件事以 C 寫、關掉堆疊探測」離原版多遠。
- 偵測器的「哪一邊」是在這份原始碼上的觀察。`micro.py` 才回答「另一個編譯器在任何寫法與選項下產不產生得出」。

## 測試

`python tools/compiler_id/test_compiler_id.py -k Unit` 不需要 DOSBox-X；`-k JumpsAndUnits` 也不需要（`signedness.py` 的比對規則、`units.py` 的併段規則，以及原版的連結：兩個已知共用結尾的函式確實由記錄的那條 `JMP` 離開本體、每個連結都起於函式內而止於函式外、遊戲的 C 程式串成一段並結束在 `DLLLOAD.C` 模組之前）；不加 `-k` 另跑 `Dosbox`（要 Watcom，數分鐘）。依專案規定以獨立的行程執行整份測試。

- `Unit`：最長共同子序列對動態規劃的暴力解（200 組隨機序列）；手寫機器碼的迴圈排列、位元組比較、遮罩與 fixup 遮蔽、堆疊探測數值；原版每個遊戲函式的堆疊探測數值對 raw bytes 的獨立讀法；遊戲函式清單對快照原文；每個帶堆疊探測的函式都能完整反組譯、fixup 欄位都落在指令內；WPP386 檢查的旗標是建置旗標去掉記憶體模型選項、它的編譯清單對 src/ 與 tests/ 的實際檔案（每個 `.c` 一次、`ail/dllload.c` 除外、有條件區段的檔加編、目的檔名不重複、命令列不超過長度上限）、訊息的判讀、暫存區只複製原始檔；`copy_src` 清掉舊內容並保留換行；成因紀錄的格式；字串掃描的各類樣式與不該命中的檔名；原版字串份數對 raw 檔的計數；樣式化與差異段；C++ 名稱樣式的命中與不該命中；初始化表與結束表每一筆的指標都是快照中的函式入口；`survey.table` 的原版那一列對偵測器的直接計數；每段差異站哪一邊的判定；位址區段統計對偵測器的獨立計數；宣告實驗的五種改法只動目標函式的宣告與定義；原版的呼叫者對 `E8` 編碼的 raw 搜尋；tag 的解析（含 small 模型的 `K`、`Q` 與它們多帶的 `-ms`）；沒有堆疊探測的函式清單對開頭 bytes 的獨立讀法；指令形式與編碼方向對手寫機器碼；跨越呼叫的存活分析對手寫機器碼（讀在寫之前、寫在讀之前、只寫低位元組、分支的其中一條路徑、`XOR r,r`）；進入方式對 raw bytes（`CALL` 的 `E8` 搜尋、`PUSH n` 加 `JMP` 的目標是 `CALL __CHK`、資料中的位址、跳進尾段的 `Jcc rel32`）；存活報告的每個呼叫點都是呼叫者範圍內指向該目標的 `E8`；判定紀錄的點名與格式；逐函式宣告實驗只改一個函式的宣告、保留原有 `modify` 多列的暫存器；宣告紀錄的點名（少一列、多一列、header 沒有那一行都會報）；`LIDATA` 重複資料的展開（巢狀區塊、16 位元的紀錄形式）；字串指令與載入 `ES` 的指令對手寫機器碼（`MOVSX` 與載入 `DS` 不算）；函式範圍結尾的跳躍表由連續的程式碼段 fixup 認出；`LIDATA` 紀錄經 `parse` 寫進區段並標成已填；兩個編譯器的符號取出函式名；原版不是手寫組語的遊戲函式沒有任何一個載入 `ES`（另以 raw bytes 搜尋 `MOV r,DS`／`MOV ES,r`）、有字串指令的函式的 raw bytes 都含 `A4` 或 `A5`、`strlen` 與 `memcpy` 在載入 `ES` 的其他函式之中。
- `LeadingData`（不需要 DOSBox-X）：手寫的目的檔，`_TEXT` 的函式之前有 8 byte。以 `MOV EAX,[moffs]`、`MOV r,[disp32]`、`MOV [disp32],r` 引用位移 0 時判定為資料，`functions` 的函式範圍從第 8 byte 起；指向函式自己的 fixup 不算對這一段的引用。拒絕：`LEA`、`MOV` 與 `PUSH` 的立即數、一個讀取加一個立即數、資料區段中的指標、這一段自己裡面的指標、自我相對的 fixup、完全沒有引用、位移 0 沒有被引用、fixup 不在位移欄、跳躍或呼叫進入這一段、16 位元的 fixup、指向群組的 fixup、區段沒有任何公開符號。
- `Dosbox`：`loops.c` 兩個編譯器的函式名稱與順序對原始檔原文、函式大小總和對區段長度、每個函式以 `RET` 結束且有堆疊探測；WCC386 沒有「遞增在測試之前」的迴圈、WPP386 的 `for` 加 `continue` 有、`-od` 下一般的 `for` 也有、`-s` 拿掉堆疊探測；內容相同的函式編成 `PUSH n`／`JMP`、enum 常數擇一在兩個編譯器的寬度；`compare.c` 的幾種寫法在兩個編譯器的窄寬形式；重複字串 WCC386 存一份、WPP386 每用一次存一份（對原始檔的使用次數）；`math.h` 標成 intrinsic 的 `sqrt`、`sin`、`cos`，WCC386 不定義 `__NO_MATH_OPS` 時呼叫 `IF@D*`、定義時呼叫具名函式，WPP386 兩種情形都呼叫具名函式；未初始化的全域兩個編譯器都定義在 `_BSS`、沒有 communal 變數，WPP386 依定義的先後排列（先以相反順序宣告成 `extern` 也一樣），WCC386 不照定義的先後、而且順序隨前面的宣告改變；src/ 與 tests/ 的每個 `.c` 以 WPP386 編譯都沒有錯誤與警告（`wppcheck.check`）；WCL386 對 `.c` 執行 C 編譯器、對 `.cpp`／`.cc`／`.cxx` 執行 C++ 編譯器；`micro/noprobe.c` 的函式名稱對原始檔原文、`cdecl` 函式不保存 `EBX` 而一般函式保存、內嵌組譯器的暫存器間指令都是 r/m,reg 的編碼、`-s` 拿掉堆疊探測、每一組選項下以 C 寫的迴圈都沒有字串指令、`LOOP`、`PUSHAD`、旋轉指令；`micro/model.c` 的函式名稱對原始檔原文、不給 `-m` 選項的目的檔與 `-mf` 逐 byte 相同、`-ms` 下有字串指令的函式都載入 `ES` 而 `-mf` 下沒有任何函式載入、不載入 `ES` 的函式兩種模型的指令相同、flat 模型下不是陣列的 `const` 物件兩個編譯器都放進 `_TEXT`、`const` 陣列只有 WCC386 放進 `_TEXT`（WPP386 在 `_DATA`），`-ms` 下不是陣列的 `const` 物件都在 `CONST2`、群組與要求的程式庫；帶初值的區域 byte 陣列 4 byte 是一次 dword 搬移、3 byte 是 `MOVSW` 加 `MOVSB`、1 byte 是一次 byte 搬移（兩個編譯器相同，初值 WPP386 在 `_DATA`、WCC386 在 `_TEXT`）；在定義它的模組裡比較 `const` 純量時 WPP386 把值折進指令（沒有比較、沒有指令讀這個物件）而 WCC386 從記憶體讀，不帶 `const` 的全域兩個編譯器都從 `_DATA` 讀；`micro/enums.c` 在正式建置旗標下：WPP386 與字面常數指令不同的只有「遮罩一個位元組後測試」的 enum 常數與「佔一或兩個位元組的 enum 的常數當值」，寫成 `(int)` 轉型後相同，有號的比較、除法與取餘數不受影響；WCC386 則只有成員超過一個位元組的 enum 的常數在有號的比較、除法與取餘數變成無號；`ail/dllload.c` 照建置的方式（flat 模型）編譯時 18 個函式與原版距離都是 0、`_TEXT` 開頭是原版的那 8 byte，改用 `-3s` 時有函式不同，加 `-ms` 時函式相同而 `_TEXT` 開頭沒有資料；`quirks.py` 的每一項事實（`test_toolchain_traps`：WCC386 拒絕區塊中間的宣告而 WPP386 接受、長檔名在各工具的結果、批次檔沒有 `if`／`else` 區塊、內部命令的行不被截斷、WPP386 拿到的命令列尾端在 126 個字元以內完整而 127 個起尾端消失、DOS/4G 程式的路徑加尾端超過 126 個字元時不啟動、旗標放在環境變數時全部生效、`rename` 不覆蓋、`DOS4GW.EXE` 在 PATH 或目前目錄才能執行而 DOSBox-X 自己的那一份排在 Watcom 的之前、符號定義兩次是一個 1027 警告、redirector 只讓 WLINK 失敗）；`micro/layout.c`、`anon.c`、`anonst.c`（`test_type_layout`：enum 的大小兩個編譯器相同、號性不同，`-ei` 只有 WCC386 有，enum 欄位與 `uint8` 欄位的指令相同，bitfield 的版面、單一 bit 的操作與遮罩寫法相同而讀成值與寫入變數不同，奇數位移的欄位直接存取，`offsetof` 是常數，斷言寫成 `typedef` 不定義任何東西、寫成檔案範圍的陣列是 1 byte 的物件，匿名 union 兩個編譯器都接受，匿名 struct WPP386 以 E308 拒絕）；`micro/auxlate.c`、`auxearly.c`（`test_aux_burst_that_calls_a_later_function`：字串放在被呼叫函式的定義之後時兩個編譯器都能編譯、呼叫者排在前面，放在之前時 WPP386 以 E229 拒絕）；`rebuild_info/original_compiler.md` 寫法對照表中其他測試沒有固定的列（`test_phrasings_of_the_rewriters_table`：位元組與 word 的零值測試兩種寫法、經 `uint8` 區域變數、`switch`、函式回傳值、遮罩的幾種寫法、enum 常數當值的擴展、只有本體含 `continue` 的 `for` 才把遞增排在測試之前）；`micro/dimok.c` 的目的檔沒有任何內容、`dimneg.c` 兩個編譯器各報一個陣列大小為負的錯誤（WPP386 E035、WCC386 E1020）。
