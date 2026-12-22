# rollcall — 判斷者紀錄的點名

點名檢查 `rebuild_info/records/` 的判斷者紀錄：全集每一筆不是封閉事實的 key 是否都有逐筆歸類、每個函式是否都有函式層級判斷、每條把堆疊位址複製到其他暫存器的指令是否被引用、靜態 review 對照紀錄是否涵蓋函式本體的每條指令。點名只回答「每一筆都有判斷者的紀錄嗎、紀錄的格式與依據的指令位址對嗎」，不回答判斷對不對，也不填寫或修改任何紀錄。封閉事實每次執行時從指令事實即時算出，只出現在點名的輸出，永遠不寫進紀錄。紀錄的格式見 `rebuild_info/records/_index.md`。Ghidra 端只讀不改。

| 檔案 | 內容 |
| --- | --- |
| `RollcallFacts.java` | Ghidra script：程式的每個指令起點、每個遊戲函式本體的指令與指令自己的流程、把堆疊位址寫進 ESP 以外一般暫存器的指令（輸出見下） |
| `rollcall.py` | 重新收集 `tools/evidence/`（它自己重新列舉全集）並執行上述 script、即時算出封閉事實、做十項檢查，寫出報告與三個清單並印出；任一檢查失敗就以 exit 1 結束 |
| `test_rollcall.py` | 對執行中的 Ghidra 實跑的測試 |
| `testdata/classify/` | 測試用的逐筆歸類紀錄：判斷者實際寫出的 11 個函式的紀錄，去掉其中屬於封閉事實的 147 列（立即數的封閉事實 105 列、直接位址的封閉事實 42 列），判斷內容一字未改。只當測試資料，不是 `rebuild_info/records/` 的正式紀錄 |

## 執行

需要 Ghidra 開著 FD2.LE，Ghidra MCP 在 127.0.0.1:8089 服務。執行約 25 秒。

```
python tools/rollcall/rollcall.py                              # 點名 rebuild_info/records/，輸出到 workspace/rollcall/
python tools/rollcall/rollcall.py --complete classify,functions # 全集逐筆歸類的完成條件：每個函式都要有紀錄
python tools/rollcall/rollcall.py --complete review             # 逐函式改寫的完成條件：每個函式都要有靜態 review 對照紀錄
python tools/rollcall/rollcall.py --overlap                     # 詞彙設計修正資料定義之後：允許與直接位址封閉事實重疊的紀錄（見下）
python tools/rollcall/rollcall.py --transcribed                 # 詞彙設計結束的轉錄之後：`named_const` 的 `target` 整筆都是 src/ 寫法（見下）
python tools/rollcall/rollcall.py --records DIR --out DIR       # 點名其他紀錄目錄、輸出到 workspace/ 底下的其他目錄
```

- 每次執行先清空輸出目錄，以 `tools/evidence/evidence.py` 把全集與證據重新收集到 `<輸出目錄>/evidence/`、以 `RollcallFacts.java` 收集到 `<輸出目錄>/facts/`，不沿用暫存區任何既有資料。輸出目錄必須在 `workspace/` 底下，否則拋例外。Ghidra 只有一份：在還沒接上主線改名的 worktree 中執行時，收集到的事實檔先依改名紀錄把名稱換回這個 checkout 的寫法（`tools/rewrite_run/problems.md`「改名紀錄」）；主工作目錄不換。
- 沒有 `--complete` 時只檢查已經寫了的紀錄（工作進行中的狀態）；`--complete` 要求所列種類的紀錄每個函式都有。
- `rollcall.py` 經 HTTP 呼叫 `run_ghidra_script`，目標程式放在 query string；回應的 `Program:` 行不是 FD2.LE、腳本沒有完成、或少了任何一個事實檔，都拋例外。也可以從 Ghidra MCP 直接執行 `RollcallFacts.java`，唯一的參數是輸出目錄而且必填。

## 與資料定義修正的重疊（`--overlap`）

詞彙設計修正 Ghidra 的資料定義後，原本交給判斷者的直接位址 key 可能變成 `fact_direct_addr`。加上 `--overlap` 時，這種 key 保留原本的逐筆歸類紀錄，但紀錄的 `target` 要以反引號寫出封閉事實指向的對象，否則失敗（檢查 3）。對象是該 key 每筆存取的位址上存下的標籤、位址上動態符號的名稱（去掉 `[k]`、`+k`、`.欄位`），以及包含它的已定義資料項目的名稱（`tools/evidence/` 的 `labels`、`dynamic`、`item` 欄）。立即數的封閉事實不受資料定義影響，加上 `--overlap` 也不能寫進紀錄。全集逐筆歸類期間 Ghidra 不變，不加 `--overlap`；資料點名（`tools/data_rollcall/`）以 `--overlap` 的規則點名。報告列出重疊的紀錄數與寫出對象的筆數。

## 轉錄之後的 `named_const`（`--transcribed`）

詞彙設計結束時，轉錄把被資料物件認領的紀錄的 `target` 換成 src/ 的正式寫法。加上 `--transcribed` 時，每筆 `named_const` 的 `target` 整筆必須是一段反引號內的 src/ 寫法：開頭與結尾各一個反引號、中間沒有反引號、內容不是空白，前後也沒有其他文字（檢查 4）；決定保留字面值的寫成 `` `8` ``。寫法中的識別字照舊要在 header。轉錄前的紀錄是中性寫法，沒有任何一列符合，所以這個選項在轉錄後才會通過；沒被認領而留著中性寫法的 `named_const` 會在這裡失敗。報告列出受檢查的筆數與符合的筆數。`rollcall()` 的 `transcribed` 參數也可以給一組 key，只檢查這些 key 的 `named_const` 紀錄（`tools/data_design/transcribe.py` 的轉錄乾跑用它檢查被轉錄的列）。

`rollcall.py` 另外提供 `code_identifiers()`：列出 src/ 全部 `.c`、`.h` 程式碼（去掉註解、字串與字元常值）中的識別字，資料點名用它判定標籤在 src/ 有沒有同名識別字；`header_identifiers()` 是 src/ 的 header 加上 `vendor_header_identifiers()`（src/ 以 `<...>` 引入的 Watcom header 與它們再引入的，從 `%WATCOM%\H` 讀取，找法與 `tools/fd2_build/build_fd2.py` 相同；找不到某個 header 時停下），檢查 4 與資料點名檢查 10 以它判定寫法中的識別字存在。

## 封閉事實（每次即時算出）

| 事實 | 來源與條件 |
| --- | --- |
| `fact_fixup`、`fact_stack_adj`、`fact_chk_stack`、`fact_ret_n` | `I:` key，`tools/evidence/` 的 `imm.tsv` 的 `fact` 欄（條件見 `tools/evidence/_index.md`） |
| `fact_direct_addr` | 位址寫在指令裡的 `M:` key（`addr.tsv` 的 `via` 是 `direct`）同時符合三個條件：位址上有標籤（`labels` 不為空，或 `dynamic` 有 `@+0` 的項）；存取範圍內沒有其他符號（`inner` 為空，`dynamic` 沒有 `@+k`、k ≥ 1 的項）；位址不在起點不同的已定義資料項目中段（`item` 的位移是 0 或沒有 `item`）。Ghidra 臨時合成的動態符號也算標籤與「其他符號」，這個定義算出的範圍就是使用者同意的封閉事實清單 |

三個條件逐筆存取判定（`tools/evidence/` 的 `addr_raw.tsv`）。一個直接位址 key 有好幾筆存取、而有的符合有的不符合時，事實沒有定義，算檢查 2 失敗（目前沒有這種 key）。

## 堆疊位址的複製

`RollcallFacts.java` 只看單一指令的 raw p-code：ESP（含它的部分暫存器）、EBP 框架函式中的 EBP，以及以它們為輸入的運算結果是堆疊位址；`LOAD` 的結果不是（那是從記憶體讀出的值），x XOR x 與 x − x 也不是（永遠是 0，例如 `XOR EBP,EBP`）。指令把堆疊位址寫進 ESP 以外的一般暫存器時列出。EBP 框架函式的定義與 `tools/universe/` 相同（有把 ESP 原樣複製到 EBP 的指令），所以 `MOV EBP,ESP` 本身也列出；少數手寫風格的 blit 函式之後把 EBP 換成別的值，它們對 BP 的運算依同一條分界也列出，實際是不是堆疊位址由判斷者在紀錄中說明。

引用的定義：函式的逐筆歸類有一筆 key 在這條指令上，或某筆紀錄（逐筆歸類或函式層級判斷）的依據以單一位址寫出它。範圍不算引用，即使起點或終點就是它：否則「`00016f18-00016f4c`」這種整段的依據會讓檢查失去作用。

## 共用尾段

遊戲函式本體中、不是入口、而被另一個遊戲函式本體的指令跳到或落入的每個位置（共用尾段與共用結尾，例如 0x10B46、0x1317D），列出進入它的函式、從它在擁有者本體內沿指令自己的流程走得到的指令、這些指令上的每個 key 與它是否為封閉事實。`only_closed_facts` 為 `yes` 的位置不需要任何判斷者紀錄，擁有者與進入者不必併組；為 `no` 時，編排者以 `tools/worklist/worklist.py --group` 把擁有者與進入者併組。這是給編排者的資訊，不是檢查。

## 檢查

| 編號 | 檢查 |
| --- | --- |
| 1 | `tools/evidence/` 與全集通過自己的檢查；`RollcallFacts.java` 與全集一致：遊戲函式相同、每個函式的入口是自己本體的指令、每個 key 的指令在所屬函式的本體內、每個本體的指令正好是全集運算元普查的指令、每條堆疊位址複製都在所屬函式的本體內；遊戲函式中沒有 computed jump（它的後繼不是指令自己的，`succs` 寫成 `?`） |
| 2 | 每個 key 的封閉事實都能判定：直接位址 key 的每筆存取（`addr_raw.tsv`）都有列，而且對三個條件的判定一致 |
| 3 | 逐筆歸類紀錄格式正確：檔名是遊戲函式、欄名完全相同、每列欄數正確（`range` 空白時可以省略最後一欄）、key 在全集內而且屬於該檔的函式、全部檔案中只出現一次、類別在清單內、`target`／`judge`／`basis` 不為空、`judge` 不是 `script`、`basis` 每個位址都是指令起點且範圍遞增、key 不是封閉事實（`--overlap` 時直接位址的封閉事實例外，見「與資料定義修正的重疊」） |
| 4 | `named_const` 的 `target` 中以反引號標出的每個識別字都出現在 `src/` 的某個 header，或 src/ 以 `#include <...>` 引入的 Watcom header（連同它們再引入的，例如 `<i86.h>` 的 `union REGS` 成員）（去掉註解、字串與字元常值後的程式碼）；C 語言的關鍵字與 `offsetof` 除外；反引號必須成對。`--transcribed` 時每筆 `named_const` 的 `target` 整筆是一段反引號內的 src/ 寫法（見「轉錄之後的 `named_const`」） |
| 5 | 區塊範圍格式正確，長度 key 在全集內、與起點在同一個函式、已記錄且不是待決（或本身是封閉事實） |
| 6 | 有任何逐筆歸類紀錄的函式，每個不是封閉事實的 key 都有紀錄 |
| 7 | 函式層級判斷格式正確：第一行是函式名、第二行是判斷者（不是 `script`）、六節依序都在、每節至少一項、每項結尾都有依據且每個位址是指令起點；三個是／否節正好一項，以「是：」或「否：」加理由開頭 |
| 8 | 有函式層級判斷的函式（`--complete classify` 或 `functions` 時是全部函式），每條堆疊位址的複製都被引用 |
| 9 | 靜態 review 對照紀錄格式正確：第一行是函式名、第二行是判斷者、接著是 `asm src 判斷 理由` 四欄的表格、每格不為空；每段的起訖是本體的指令且遞增、段內沒有本體以外的指令、段落不重疊，本體的每條指令都在某一段內 |
| 10 | `--complete` 所列的每種紀錄，每個函式都有（逐筆歸類只要求有不是封閉事實的 key 的函式） |

## 輸出（`workspace/rollcall/`）

全部是 UTF-8、LF、tab 分隔，第一行是欄名；位址是 8 位小寫十六進位（與 `tools/universe/` 相同）。

| 檔案 | 內容 |
| --- | --- |
| `report.txt` | 紀錄數、封閉事實筆數、每種 key 的全集／封閉事實／已記錄／已決定／待決／未記錄筆數、待決清單、每個區塊範圍算出的長度、堆疊位址複製的引用情形、每個共用尾段是否只有封閉事實，最後是失敗清單 |
| `closed_facts.tsv` | `key func fact` |
| `stack_copies.tsv` | `func instr regs checked cited text`：`checked` 是這次是否檢查（檢查 8 的範圍），`cited` 是引用它的紀錄 |
| `shared_tails.tsv` | `target owner entrants only_closed_facts instrs keys`：`keys` 是 `key=事實`，不是封閉事實的寫成 `key=open` |
| `facts/instrs.tsv` | `instr len func succs text`：程式的每條指令；`func` 是本體含它的遊戲函式（其他指令為空），`succs` 是遊戲函式指令自己的後繼（fall-through 與跳躍目標，不採用 flow override，`CALL` 之後接 fall-through，`RET` 沒有） |
| `facts/stackcopy.tsv` | `func instr regs text`：把堆疊位址寫進 ESP 以外一般暫存器的指令 |
| `evidence/` | 這次重新收集的 `tools/evidence/` 輸出（含全集） |

同一個 Ghidra 狀態、同一份紀錄重複執行，全部輸出逐 byte 相同。

## 測試

```
python tools/rollcall/test_rollcall.py
```

需要 Ghidra 開著 FD2.LE，以及 Python 套件 `capstone`。測試的輸出寫到 `workspace/rollcall/test/`，每次先清空，只讀自己剛寫入的資料：

- 對真實紀錄（`rebuild_info/records/`）以 `--overlap` 執行兩次（詞彙設計之後真實紀錄的點名方式），全部通過且輸出逐 byte 相同；檔案是 UTF-8、只有 LF、結尾有換行；輸出檔的欄名與本文件「輸出」一節相同。真實的葉函式紀錄完整，它的堆疊位址複製都被檢查而且被引用，本體沒有呼叫遊戲函式。
- 與工具不使用的資料交叉比對：封閉事實與 `imm.tsv` 的 `fact` 欄相同，直接位址的事實以 `addr_raw.tsv`（每筆存取一列）用另一份寫法重新判定三個條件後相同；以 capstone 反組譯 `fd2_game_files/FD2.LE` 中每個遊戲函式本體（範圍由 `tools/worklist/BodyRanges.java` 讀出），指令位址、所屬函式、長度與 `instrs.tsv` 相同，依運算元重新判定的堆疊位址複製與 `stackcopy.tsv` 相同；`tools/frame/` 走訪到的每個跳進其他遊戲函式中段的目標都在共用尾段清單中，清單的每個目標都在擁有者本體內、不是入口、每個進入者的本體確實有指令流到它。
- 試做紀錄加真實紀錄（拿掉真實紀錄中 key 已因資料定義修正而成為直接位址封閉事實的列，讓複本不加 `--overlap` 也通過）時通過；在複本上注入試做的 19 種錯誤，每種都被擋下且沒有其他失敗（只允許注入必然造成的連帶失敗）：空依據、依據不是指令起點、依據不是位址、範圍遞減、空對象、空判斷者、未知類別、`script` 判斷、過時 key、重複 key、函式缺 key、封閉事實（堆疊調整）寫進紀錄、fixup 寫進紀錄、沒有事實卻用事實類別、事實類別用在記憶體 key、區塊範圍格式錯、長度 key 不在全集、長度 key 待決、長度 key 在別的函式。
- `--overlap`：重疊的紀錄寫出對象時通過，對象與 `tools/evidence/` 的欄位重新算出的相同；寫別的對象時失敗；不加 `--overlap` 時照舊是封閉事實寫進紀錄；立即數的封閉事實加上 `--overlap` 仍然失敗；命令列的 `--overlap` 寫進報告，報告的重疊紀錄數等於真實紀錄中這種列的數目而且每筆都寫出對象，不加選項時真實紀錄正好有這麼多筆「封閉事實寫進紀錄」。`code_identifiers()` 涵蓋 src/ 全部 header 識別字，只看 header 時加上 `vendor_header_identifiers()` 與 `header_identifiers()` 相同，並含只出現在 `.c` 的識別字；`vendor_header_identifiers()` 在自建的 src/ 上正好是被引入的 Watcom header 與它們再引入的 header 的識別字（`<dos.h>` 帶入 `<i86.h>`，`"..."` 引入與沒被引入的不算），引入不存在的 header 時停下。
- `--transcribed`：真實紀錄已經轉錄，每一筆 `named_const` 都符合、零失敗；試做紀錄是中性寫法，複本中不符合的正好是試做紀錄的每一筆 `named_const`（筆數在執行時算出），而且不加選項時的失敗一筆不多一筆不少；把一個試做函式的 `named_const` 改成整筆反引號寫法（運算式與保留的字面值）後，只檢查這些 key 時通過、檢查全部時只有其餘試做紀錄的失敗，其他類別的 key 不受檢查；兩段反引號、反引號外有文字或空白、空的或只有空白的反引號、沒有反引號、多一個反引號各自失敗；命令列的 `--transcribed` 寫進報告，不加選項的報告沒有這一行。
- 新增的注入：直接位址的封閉事實寫進紀錄、key 寫在別的函式的檔、檔名不是遊戲函式、欄名錯、欄數錯、`target` 的識別字不在 header、反引號不成對；`target` 的識別字在 header 時通過；長度 key 是封閉事實時通過；拿掉一個函式的逐筆歸類後，不加 `--complete` 仍通過、`--complete classify` 正好點名它。函式層級判斷：空判斷者、`script` 判斷者、標題錯、缺一節、節的順序錯、項目沒有依據、依據不是指令起點、是／否節沒有答案、是／否節有兩項、空的節、節中有不是項目的文字、檔名不是遊戲函式、拿掉堆疊位址複製的唯一引用（整段範圍仍蓋過它）、以它為起點的範圍不算引用；拿掉一個函式的函式層級判斷後（它有一條只被該判斷引用的堆疊位址複製），不加 `--complete` 時不檢查它的引用，`--complete functions` 時檢查並點名缺判斷的函式。靜態 review（測試自己產生的對照紀錄，只測涵蓋）：完整涵蓋時通過、漏一條指令、段落重疊、起訖不是本體的指令、範圍遞減、空格子、表頭錯、段內有其他函式的指令、`--complete review`。事實面：本體的指令缺漏、上游檢查失敗、堆疊位址複製不在所屬函式、直接位址 key 的多筆存取對三個條件的判定不一致、遊戲函式中出現 computed jump。
- 輸出目錄不在 `workspace/` 底下時拋例外；沒給參數時 script 不會完成；未知的 `--complete` 種類被拒。
