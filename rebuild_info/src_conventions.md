# src/ 寫法慣例

src/ 與 Ghidra 的正式寫作規則：命名、函式標頭與 plate、資料的註解、手寫組語函式的兩份實作、struct 版面、列舉與常數、欄位選擇器、畫面位址、文字 ID、全域型別、唯讀資料的 `const` 與擺放、header 組織、C++ 編譯器接受的寫法，以及 Ghidra 中 src/ 沒有直接對應的資料怎麼對上 src/。新寫或改寫的程式碼都要符合本文；src/ 現有的程式碼還有不符合之處，改寫到時一律改成本文的寫法。

本文只規定「怎麼寫」。某個區塊要拆成哪些欄位、某個值屬於哪個 enum、某個全域是什麼型別、某個常數叫什麼名字，都是語意判斷，由判斷者依 asm 逐筆決定（`GLOSSARY.md`「判斷者」），不由規則或腳本推定。struct、欄位、enum 與常數在資料物件紀錄中設計並經審核（`records/_index.md` 標題以 `data/` 開頭的一節）；逐函式改寫時要新增名稱、欄位、enum 值，或發現既有詞彙與 asm 矛盾，寫詞彙補充請求（同檔標題以 `requests/` 開頭的一節），不自行加進 header。

## 真相來源與語言

- 名稱、型別、註解、struct 與 enum 以 src/ 為準，Ghidra 跟隨；兩邊不同時改 Ghidra。兩邊對同一個欄位的語意有衝突時，以 asm 證據裁決後兩邊一起改。行為以原版執行檔為準，src/ 與 asm 不一致時改 src/。Ghidra 是否已對齊由 `tools/ghidra_align/` 比對。
- src/ 的全部註解、識別字、型別名，以及 Ghidra 的函式名、參數、區域變數、型別、欄位、標籤、plate 與其他註解，一律用英文。唯一例外：註解提到遊戲名詞時寫中文原名，不翻譯；識別字中的專有名詞照 `assets/proper_nouns.md`。檢查工具是 `tools/english_check/`：它列出的中文文字與其他非英文字母由判斷者改成英文，或是對照表漏收的遊戲名詞時，提補充請求加進對照表；拼音這類用英文字母寫的非英文，腳本抓不到，由靜態 review 的判斷者負責。哪些名詞寫中文、哪些統稱留英文，見 [`records/language/non_english_text.md`](records/language/non_english_text.md)。
- 知識庫、`GLOSSARY.md`、`README.md` 用繁體中文。

## 命名

- struct 型別、欄位、函式參數、區域變數一律小寫底線，src/ 與 Ghidra 用同一個名稱。不加匈牙利前綴（`bFlags`、`wHP_current` 這類寫法要改），型別名不加 `_t`，陣列欄位不標 `p`。
- 常數名一律大寫底線。
- 有 ID 的專有名詞，常數名是「類別前綴 + `assets/proper_nouns.md` 的識別字」：角色 `CHAR_`、敵我軍單位 `UNIT_`、種族 `RACE_`、職業 `JOB_`、道具 `ITEM_`、法術 `SPELL_`，例如 `CHAR_HANNO`。章節直接用 `CH01`–`CH30`（`GLOSSARY.md`「章號」）。enum 成員旁的註解寫該名詞的中文原名。
- 遊戲函式與全域的前綴（`fd2_`、`data_fd2_`、`main` 的例外）、vendor 與 CRT 的前綴、8.3 檔名見 `src_map.md`「命名規則」。

## 函式標頭與 plate

- 每個遊戲函式的定義前面有一段英文標頭：位在上一個定義結束之後、內文以函式名稱開頭的區塊註解。同一個函式有兩份實作（手寫組語版與可攜 C 版）時，標頭只寫在第一份定義前面，兩份共用（內容見「手寫組語函式的兩份實作」）。
- 被 C 函式呼叫的手寫組語函式，header 的原型後面加 `#pragma aux <函式> modify [eax ebx ecx edx];`（依據與例外見 `equivalence/rules.md`「手寫組語函式」）；每個 header 在第一個這樣的宣告前寫一段說明，其餘不重複；本體另外改寫暫存器而不保存的函式（含只被組語函式呼叫、原型帶 `modify` 的函式），在它的宣告前註明原因。原版中以 `cdecl` 宣告、由編譯器編譯的函式（`ail/dllload.c`，音效程式庫的支援模組）用同一行宣告，並在宣告前註明它們是編譯出來的函式、不是手寫組語。
- 編譯旗標全專案相同；原版以不同旗標編譯的檔案列在 `tools/fd2_build/build_fd2.py` 的 `FILE_CF`（目前只有 `ail/dllload.c` 的 `-4s`），該檔關掉堆疊探測的那段註解一併註明原因。原版以另一支編譯器編譯的檔案列在同一支 script 的 `FILE_CC`（`ail/dllload.c` 是 C 編譯器 WCC386）。
- Ghidra 的 plate 與 src/ 標頭是同一份文字，src/ 是正本；plate 可以在標頭之後空一行，附上機械產生的 `Callers:` 呼叫者清單。標頭的辨認方式、內文的正規化與 plate 的比對規則見 `tools/ghidra_align/src_side.md`「src/ 這一邊：函式與標頭」與 `tools/ghidra_align/kinds.md`「比對項目：函式」。

## 資料的註解

- 每個有定義的 `data_fd2_` 全域，定義前面有自己的一段區塊註解，稱為全域的標頭。第一行是「`<名稱> @ 0x<位址>`」（大寫十六進位，這一行不寫別的），空一行之後是說明。並排的幾張表（例如同一個場景的 X、Y、面向）各有自己的標頭；共同的說明寫在第一張，其餘寫一句自己是什麼，並指到第一張的名稱。
- 標頭寫讀程式碼的人需要而宣告沒有說的事：這個值代表什麼、單位與值域、特殊值、誰在什麼時候寫入、索引是什麼、宣告成這個型別或不加 `const` 的理由。依據是 asm 時附位址。不寫逐條的引用清單、初始值是 0、位元組的逐項抄錄這類從宣告或 Ghidra 直接看得到的內容。
- header 的 `extern` 宣告旁只寫位址，最多加一句短說明，內容不能與標頭抵觸。
- Ghidra 資料位址上的註解只有 PLATE 一種，寫在資料的起點，第一行同樣是「`<標籤> @ 0x<位址>`」：
  - src/ 有定義的全域：與標頭是同一份文字，src/ 是正本。
  - src/ 有對應、寫法不同的資料（函式中區域陣列的初值、某個陣列的一段）：寫對應的函式與區域變數，或陣列與索引；其餘說明寫在 src/ 的那個函式。名稱已說明一切的不寫。
  - 外部函式庫的資料與 src/ 沒有對應的遊戲資料：只在名稱、型別與引用看不出它是什麼時寫，內容是依 asm 與資料 byte 確認的事實；推論寫明是推論。
  - 字串字面值（標籤名含 `string_`、src/ 沒有同名全域）與對齊空白（`data_align_`）、沒有標籤的資料：不寫。
- 標頭的行長以 90 字元為準，不超過 100。
- 所有註解都不寫分析或產出的流程（處置代號、來源 pipeline、驗證方法、以前叫什麼、以前的註解錯在哪裡）。
- 檢查工具是 `tools/ghidra_align/ghidra_align.py --data`，每一項條件見 `tools/ghidra_align/kinds.md`「比對項目：資料的註解」。

## 手寫組語函式的兩份實作

每個手寫組語函式有組語版與可攜 C 版（規則、宣告的依據與驗收見 `equivalence/rules.md`「手寫組語函式」，內嵌組譯器的限制、拆段與 `db` 跳躍見 [ADR 0001](../docs/adr/0001-handwritten-asm-functions-as-inline-asm.md)）。這一節規定兩份實作在 src/ 怎麼排、怎麼寫。實例：單一區段的 `src/save/save.c`；拆成多段、經暫存器傳遞的一組是 `src/util/pathfnd.c` 的移動範圍洪水填充三個函式；組語函式呼叫組語函式是 `src/gfx/blitspr.c` 的對話像素串流四個函式。

- **排列**：標頭、`#ifdef FD2_PORTABLE_C` 的可攜 C 版、`#else` 的組語版、`#endif`。組語版依序是各區段的原型（`extern <回傳型別> <區段>(void);`）、各區段的 `#pragma aux`、夾在 `#pragma off (check_stack)` 與 `#pragma on (check_stack)` 之間的函式定義。函式定義的原型與 C 版相同，本體只依序呼叫各區段、不使用參數；有回傳值時 `return` 最後一個區段。區段的 `#pragma aux` 必須排在它呼叫的函式之後時（「C++ 編譯器接受的寫法」），放在那個函式組語版的 `#else` 區塊結尾，並在區段的原型前以註解說明它們寫在哪裡。
- **標頭**依序寫：
  1. 函式做什麼、資料的格式；
  2. 原版在極端輸入下的行為，附位址：迴圈在尾端判斷、計數暫存器的寬度與計數為 0 時跑幾次、沒有檢查的範圍；
  3. 以 `Hand-written assembly in the original (no __CHK stack probe)` 開頭的一段（函式連堆疊框架也沒有時，括號內接著寫 `and no stack frame`）：判定為手寫的寫法（字串指令、`LOOP`、`PUSHAD`、把 EBP 改作資料暫存器等），預設建置是逐條相同的內嵌組語、可攜 C 版只在 `FD2_PORTABLE_C` 下編譯，原版改寫而不保存的暫存器與 header 的 `modify` 宣告，結尾的 POPAD 之後沒有再設定 EAX 時沒有回傳值；
  4. 經暫存器傳遞參數或以旗標回傳的函式另寫介面：進入與返回時每個暫存器與旗標的意義、預設建置中它讀暫存器而不讀堆疊參數、只有哪些組語版呼叫它、C 版中各暫存器對應哪個參數與回傳值；
  5. `Args` 與 `Returns`；經暫存器傳遞的函式寫成 `Args (portable C version)`。

  一組函式共同的說明寫在入口函式的標頭，其他成員的標頭引用它。
- **區段的名稱**：只有一段時是 `<函式>_body`；拆成多段時每段是 `<函式>_<用途>`（例如 `fd2_init_movement_range_floodfill_store_args`、`_locate_start`、`_fill`）。
- **組語字串**：助記碼與暫存器小寫，十六進位寫成 `0ch`、`0a5h`；全域與被呼叫的函式寫名稱；常數只能寫字面值，它對應的 enum 常數寫在標頭與 C 版。運算元是記憶體而且沒有暫存器決定寬度時寫出寬度（`dec word ptr data_fd2_graphics_blit_row_count`）：不寫時內嵌組譯器當成 32 位元。同一個區段內往前的無條件 `JMP` 以助記碼寫會編成 rel32；原版是短跳（`EB`）時以 `db` 寫出原版的編碼，註解的寫法與跨段的 `db` 跳躍相同。基底加索引的記憶體運算元，兩個暫存器的先後決定編碼：原版以 EBP 為基底、帶 0 位移的 4 byte 形式（`8A 44 05 00`）寫 `[ebp+eax]`，EAX 為基底的 3 byte 形式寫 `[eax+ebp]`，每一處依原版的 bytes 選。`lea` 取 byte 陣列全域的位址時寫 `lea edx,dword ptr <全域>`，不寫寬度報 E605。原版本體以 `PUSH EBP`／`MOV EBP,ESP` 建框架再讀堆疊參數時，框架的指令照樣寫進區段（例如 `fd2_ani_decoder_set_target_buffer`）。
- **標籤**是一個大寫字母加數字：同一個區段用同一個字母、數字依位址遞增，同一個函式的各區段用不同的字母。標籤與它後面的助記碼指令寫在同一個字串（`"T1: push edi"`）；後面是 `db`，或標籤在區段的最後、指的是編譯器補上的 `RET` 時，標籤單獨一個字串。
- **返回**：中途的返回寫 `ret`；本體最後一條 `RET` 不寫，由編譯器在函式定義的結尾補上。本體必須以自己的 `ret` 結尾時，編譯器補的那一條是走不到的 byte，記進 `tests/asm_align/flow_exceptions.tsv`。
- **跳進另一個函式本體的跳躍**（`fd2_pathfind_neighbor_step_with_tiebreak` 在 0x4E34D、0x4E39C 以 rel32 的條件跳躍進入 `fd2_flood_fill_neighbor_step` 結尾 0x4E1A4 的 `STC`／`RET`）：以 `db` 寫出原版的編碼與位移，註解寫助記碼與「函式+位移」（`/* JC fd2_flood_fill_neighbor_step+36h */`）。位移照原版，所以這兩個函式與位址夾在中間的函式都要是組語版，並依原版的位址順序定義在同一個檔；跳到的是不是同一條指令由組語逐條比對的配對確認。不改成跳到自己本體內相同的指令：那個位置會同時配到原版的兩個位址，依 `tools/asm_align/_index.md` 的走訪規則是序列不同。
- **區段的 `modify` 與 `value`**：每個區段的 `modify` 都寫整個函式返回時留下改變的暫存器（本體自己保存還原的不列；PUSHAD／POPAD 包住整個本體的寫 `modify []`），同一個函式的各區段寫同一組。這一組必須在原型的可改寫集合之內（header 沒有 `modify` 宣告時是 EAX、ECX、EDX）：超出時編譯器會在函式定義中補上保存與還原的指令，組語逐條比對不通過。EBP 是例外：編譯器不接受 `modify` 中的 `ebp`，本體改寫 EBP 而不保存的函式在區段與 header 的 `modify` 都不列它，改在共用的標頭寫明（`equivalence/rules.md`「手寫組語函式」）。以 EAX 回傳的函式，最後一個區段的原型寫回傳型別、`#pragma aux` 寫 `value [eax]`（16 位元是 `value [ax]`，8 位元是 `value [al]`）。
- **位址被放進函式指標表的函式**（`src/anim/anidec.c` 的 10 個區塊處理函式）：header 的原型不帶 `modify`，與表的元素型別相同。組語版需要的 `#pragma aux <函式> modify [...];` 寫在 `.c` 開頭的 `#ifndef FD2_PORTABLE_C` 區塊，前面以註解說明原因；可攜 C 版用預設的呼叫慣例；原型由表的元素型別決定、不能加參數，所以組語版留在暫存器中跨越各次呼叫的狀態（ESI 的串流游標），在 C 版是同一個檔的 `static` 變數。
- **經暫存器傳遞的函式的原型**：兩份實作共用一個 C 原型，就是 C 版的介面：傳入的暫存器是參數，以旗標傳回的結果是回傳值，傳入又傳回的暫存器是指標參數或回傳值（例如 `uint16 fd2_decode_dialog_pixel_byte(uint16 state, uint8 **stream)`、`int fd2_flood_fill_neighbor_step(uint8 remaining_steps, uint8 *tile_mark, const uint8 *move_cost_row, uint8 *steps_after)`）。組語版不讀這些堆疊參數，組語版的呼叫者以 `call <函式>` 呼叫、不推參數。
- **可攜 C 版**照 src/ 一般函式的寫法（struct、enum 常數、具名的區域變數，名稱依「命名」）。迴圈的形式、計數的寬度與原版沒有檢查的輸入怎麼處理，依 `equivalence/rules.md`「手寫組語函式」的邊界行為規則。

## struct 版面

- 意義各不相同的相鄰 byte 拆成各自具名的欄位，不宣告成一個 byte 陣列；例如 `runtime_char` 從 +0x34 起是 `ai_class`、`ai_param1`、`ai_param2`。夾在其中的 16 位元欄位直接宣告成 `uint16` 或 `int16`（例如 +0x37 的 `base_ap`）；`#pragma pack(1)` 下奇數位移的 word 欄位照宣告順序擺放、以 word 存取（`equivalence/watcom_abi.md`「型別版面與常數的 codegen」）。
- 元素意義相同、以索引存取的陣列保留成陣列。元素是一筆多欄位記錄時，宣告成記錄 struct 的陣列，不攤平成 byte 陣列；例如 `runtime_char` 的道具欄是 8 筆「旗標、道具編號」，宣告成 `inventory_slot inventory[INVENTORY_SLOT_COUNT]`。
- 定義 struct 的 header 緊接在 struct 定義之後，為每個欄位寫 `ASSERT_OFFSET(型別, 欄位, 原版位移);`，並為 struct 寫 `ASSERT_SIZE(型別, 原版大小);`。兩個巨集定義在 `common.h`，展開成陣列大小形式的 `typedef`，不符時編譯失敗；不要改寫成檔案範圍的陣列宣告（原因與實測見 `equivalence/watcom_abi.md`「型別版面與常數的 codegen」）。位移與大小的值取自原版的版面（Ghidra 的 struct、知識庫的表格文件、asm 的存取位移），不從 src/ 的宣告抄。

## 列舉、旗標與常數

依據 [ADR 0002](../docs/adr/0002-enum-names-fixed-width-storage.md)。

- **值的集合與位元旗標**（team、AI 模式、狀態機狀態、遊戲 ID 等）寫成具名 `enum` 的常數。一個 enum 常數名只能屬於一個 enum。
- **儲存型別**：struct 欄位、全域、函式參數與回傳值一律宣告成固定寬度整數（`uint8`、`int16` 等），不宣告成 enum 型別，並以 `/* enum <名稱> */` 註明取值的 enum。寬度依原版資料版面；號性由判斷者依 asm（`MOVSX`／`MOVZX`、有號或無號的條件跳躍）決定，與 enum 的值域無關。
- **`/* enum X */` 的位置**：
  - 參數與回傳值寫在宣告之內，例如 `uint8 /* enum team */ team`。
  - struct 欄位與全域寫在宣告之內，或寫在分號之後的同一行，例如 `uint8 team; /* enum team */`；寫在前一行的註解不算。
  - 全域的 `extern` 宣告與定義兩處都要寫。
  - Ghidra 端把同一個欄位、全域或參數宣告成大小與 src/ 整數相同的 enum 型別 X。
- **一個 enum 只註明在一種寬度上**。Ghidra 的 enum 只有一種大小，所以 src/ 中所有 `/* enum X */` 標的整數寬度必須相同：
  - 這組值存在 struct 欄位或全域時，寬度就是那個儲存的寬度（原版資料版面）；取同一組值而寬度不同的參數、回傳值或區域變數不加註解，在函式標頭以文字說明它取 `enum X` 的值。欄位或全域本身有兩種寬度時，由判斷者決定註明哪一種。
  - 這組值只出現在參數與回傳值（例如選單函式的回傳碼）時，寬度是參數或回傳值的寬度；Ghidra 的 enum 大小與它不同（新建 enum 時取的是放得下的最小大小）而且 Ghidra 中沒有別處以原大小使用它時，Ghidra 對齊時把 enum 改成這個大小。
  - 函式的原型與定義，型別連同 `/* enum X */` 必須相同。
  - `tools/ghidra_align/` 以 `enum-width`、`proto-type` 報出違反的地方；`--src-only` 不需要 Ghidra，逐函式改寫送件時由工具執行，有違反就拒收（`verification.md`「改動 src/ 後的驗證關卡」）。
- **旗標**：用遮罩常數加 `&`、`|`、`&= ~` 表達；多 bit 子欄位用遮罩常數加位移常數。不用 bitfield。唯一例外是時序敏感函式（`GLOSSARY.md`）中、原版指令序列只有 bitfield 產生得出來的存取：判斷者在提出這個寫法的資料物件紀錄或詞彙補充請求中寫明 asm 理由與位址，經審核後才可以用。`tools/ghidra_align/` 不計算含 bitfield 的版面，要用之前得先擴充它的版面計算與 Ghidra 的 bitfield 對應，再改 src/。
- **整數常數一律是 enum 常數**。`#define` 只用於帶參數的巨集與非整數常數（浮點常數寫成 `#define 名稱 字面值`，定義在使用它的子系統 header）；代表記憶體位置或全域別名的巨集（例如 `BIOS_TICK_WORD`）不是常數，不受這條限制。不用 `const` 變數當常數（原因見「唯讀資料的 `const` 與擺放」）。值是整數常數運算式的 object-like `#define` 由 `tools/ghidra_align/` 報 `define-int`。
- **enum 常數在三種用法要寫成 `(int)常數`**。WPP386 給 enum 常數的型別是它所屬的 enum，值都在一個位元組內的 enum 佔一個位元組、都在 16 位元內的佔兩個，所以這三種用法編出的指令與字面常數不同；原版的指令是字面常數的那一種時，常數加上 `(int)` 轉型：
  - **以 enum 常數遮罩一個位元組再測試**（`if (x & FLAG)`，`x` 是 `uint8` 的全域或欄位）：不轉型時位元組先以 `MOVZX` 擴成 32 位元再測試，任何 enum 的常數都一樣；寫成 `if (x & (int)FLAG)` 才是 `TEST byte ptr [x], 遮罩`。
  - **佔不到四個位元組的 enum 的常數當作運算式的值**（`c ? A : B`）：不轉型時值以 enum 的大小產生再擴展（一個位元組的在 `AL` 產生後接 `CBW`、`CWDE`，兩個位元組的多一條 `CWDE`）；寫成 `c ? (int)A : (int)B` 才只有 `MOV EAX, 值`。
  - **32 位元無號值與 enum 常數比大小**（`<`、`<=`、`>`、`>=`，`x` 是 `uint32`、轉成 `uint32` 的指標或其他無號 32 位元運算式；任何 enum 的常數、寫在哪一邊都一樣）：不轉型時條件跳躍是有號的（`JG`、`JLE` 等），字面常數是無號的（`JA`、`JBE` 等）。這不只是指令不同，數值在 0x80000000 以上時結果也不同，所以原版是無號跳躍而 src/ 沒有轉型就是行為差異。原版是無號跳躍時寫成 `x > (int)常數`（`(uint32)常數` 也一樣）；原版是有號跳躍時不轉型。

  其他用法不必轉型，指令與字面常數相同：相等比較、與有號 32 位元的值比大小（條件跳躍的號性不變）、有號的除法與取餘數、`|=`、`&= ~`、指定、乘法、當引數。與有號數比較、相除或取餘數的常數加不加 `(int)` 指令都相同，不必加。不到 32 位元的值比大小前先擴展成 `int`，所以推論也不必加；小型測試沒有涵蓋這一種。其餘的依據是 `tools/compiler_id/micro/enums.c` 的實測，由 `tools/compiler_id/test_compiler_id.py` 的 `Dosbox` 測試固定。
- **指令會隨寫法改變的三種位址與遮罩運算**（WPP386，`fd2_blit_animated_tile_at_pos` 的實例；其他函式要照自己的原版 asm 判斷）。第一、三種會差一條指令，在時序敏感函式中不能忽略，由 `tests/timing/blit_animated_tile_at_pos.md` 的計數固定；第二種只差在加法的先後：
  - **`uint16` 欄位以 enum 常數遮罩後存進 32 位元變數**：`id = tile->tile_word & BATTLE_TILE_ID_MASK` 先 `MOVZX` 再 `AND EAX, 遮罩`（兩條）；原版是 `MOV AX, 欄位`／`AND AH, 3`／`MOVZX EAX, AX`（三條）時寫成 `id = (uint16)(tile->tile_word & BATTLE_TILE_ID_MASK)`。
  - **結構指標加上陣列成員中某一項的位址**：`&p->arr[i]` 先算「指標 + 成員位移」再加索引；原版是指標加上「索引 × 元素大小」、最後才加成員位移時寫成 `(T *)((uint8 *)p + i * sizeof(T) + offsetof(S, arr))`，並以註解寫出它是哪一個成員的第幾項。
  - **「起點加上起點所指表中的位移」的位址**：`(uint32)base + *(int32 *)((uint8 *)base + 位移)` 編成 `MOV ECX, base`／`ADD ECX, [ECX+…]`（兩條）；原版是 `MOV EBX, base`／`MOV ECX, [EBX+…]`／`ADD ECX, EBX`（三條）時把起點寫在加號右邊：`*(int32 *)((uint8 *)base + 位移) + (uint32)base`。
- **依原版指令選擇的其他寫法**：有號或無號的取餘數與除法、整數乘 double 字面值（`(float)x * 1.5`）、一個和分成兩個敘述、位元組遮罩後才擴展（`(uint8)(byte & MASK)`）、`if`／`else` 哪一邊寫在前面，兩種寫法行為相同而指令不同時，照原版 asm 選；每一種對應的指令與實測的函式列在 `original_compiler.md`「原版的指令對應的寫法」。不照最直接的寫法寫的地方，以註解附上原版的位址。

## 欄位選擇器

以欄位位移當參數傳遞的函式（例如 `fd2_apply_item_stat_modifier_with_anim`），函式內部保留「基底 + 位移」的寫法：要存取哪個欄位由呼叫端在執行時決定，目標角色在函式內才取得。呼叫端的位移寫成 `offsetof(runtime_char, <欄位>)`，不另訂位移常數。

## 畫面位址

- 每個畫面緩衝區有具名的基底常數與 pitch 常數。像素位址（基底 + y × pitch + x）寫成 `PIXEL_ADDR(基底, pitch, x, y)`；拆不出 x、y 時寫成「基底 + 具名位移」。
- 緩衝區大小與 pitch 盡量寫成 `sizeof`，或由寬、高組成的具名常數。

## 文字 ID

FDTXT.DAT 的文字 ID：判斷者能說出內容時，寫成依內容命名的 enum 常數；說不出時保留數字，註解寫明它取自 FDTXT.DAT 的哪一筆資源、第幾頁。

## 全域的型別

- **指標全域**：所有解參考都符合同一種版面時，宣告成該型別的指標；不同時期指向不同用途的緩衝區時宣告成 `void *`，每個使用處依當時的用途轉型；只有 raw byte 緩衝區宣告成 `uint8 *`。
- **整數全域**：寬度依原版資料版面，不能改變相鄰全域的排列（`equivalence/rules.md`「資料相鄰性與 layout 鐵則」）；號性由判斷者依 asm 決定。
- **存指標、但必須宣告成整數的全域**：改成指標後 Watcom 編不回原版指令順序的，維持 `uint32`，宣告旁的註解寫它指向什麼。例如 0x53A4D、0x53A6D：原版先讀全域再讀參數（0x12779、0x1277F；0x2B778、0x2B77E），全域是指標時重建版的順序不同，只有以整數讀取才回到原樣（`records/data/object2_00053a4d.md`、`object2_00053a6d.md` 的建置比對）。
- **「6 byte 檔頭、+6 起位移表」的資源緩衝區**（0x53A4D、0x53A5D、0x53A6D、0x53A81、0x53AD1、0x54147 等）不訂共用 struct：檔頭依資源而異（0x53A4D、0x53A5D 是寬、高、數量的 `tile_sheet_header`，0x139B1-0x139EC；0x53A6D、0x53A81、0x53AD1 是 `LMI1` 簽名加 uint16 數量），位移表項的讀取寬度也依讀者而異（0x12783、0x2B782 讀 dword，0x1664F、0x16C12 以 `MOVSX word` 只讀低 16 位元）。每個讀者照原版的寬度寫，檔頭有讀者的才用對應的 struct。

## 唯讀資料的 `const` 與擺放

- **遊戲端沒有任何寫入的全域一律宣告成 `const`**（原版全程式對它沒有寫入的指令），`extern` 宣告與定義兩處都寫。測試要寫入這種表時改測試，不拿掉 `const`。
- **`const` 全域只能是陣列。** 原版的編譯器（WPP386、flat 記憶體模型）把 `const` 陣列放在資料段 `_DATA`，把不是陣列的 `const` 物件（純量、`double`、結構）放進程式碼段 `_TEXT`；在定義它的模組裡，`const` 純量的值還會被折進指令（與它比較的指令和走不到的分支整個消失），其他模組則從程式碼段讀它。原版的程式碼物件中沒有遊戲模組的資料，所以原始碼沒有這種定義，src/ 也不寫。依據是 `tools/compiler_id/micro/model.c` 的實測（`k_int`、`k_s8`、`k_dbl`、`m_kfold`），由 `tools/compiler_id/test_compiler_id.py` 的 `Dosbox` 測試固定；整理見 `original_compiler.md`「記憶體模型」。
- **原版在資料物件、又不是陣列的唯讀資料**，依原版 asm 的讀法決定寫法；是哪一種由判斷者逐筆決定，依據寫進資料物件紀錄：

  | 原版的讀法 | src/ 的寫法 |
  | --- | --- |
  | x87 指令以 `double ptr [位址]` 讀，資料夾在函式的字串字面值之間（`CONST` 段） | 運算式中的浮點字面值，以 `#define` 具名 |
  | 函式開頭把它整段複製到框架，之後只讀副本：4 byte 是 `MOV EAX,[位址]`／`MOV [ESP+n],EAX`，3 byte 是 `MOV ESI,位址`／`MOVSW`／`MOVSB`，1 byte 是 `MOV AL,[位址]`／`MOV [ESP+n],AL`，更長的是連續的 `MOVSD`（尾數接 `MOVSW`、`MOVSB`）或 `REP MOVSD` | 那個函式中帶初值的區域陣列（一個元素也寫成陣列；純量的初值會編成立即數） |
  | 多個函式以同一個基底位址加索引讀，位址相鄰的幾段各有意義 | 每段一個 `const` 陣列，依位址順序緊接著定義，不包成一個 `const` 結構 |
  | 指令以 `[位址]` 直接讀的純量（沒有索引） | 不帶 `const` 的全域 |

- **最後一列是第一條的唯一例外**：原版沒有寫入、但確定是純量的全域，不加 `const`。每一個都在資料物件紀錄寫明 asm 依據，定義旁的註解寫明它沒有寫入、為什麼不是 `const`。目前有三個：`data_fd2_battle_view_window_width_tiles`、`data_fd2_battle_view_window_height_tiles`、`data_fd2_graphics_forced_tile_anim_frame`（`records/data/object2_000514ca.md`）。
- **建置檢查**：正式建置與 replay 建置在連結後檢查 map，程式碼物件中由 src/ 編譯的模組只能有函式（`fd2_*`、`main`、`crt_equivalent_*`；音效程式庫的 `ail/dllload.c` 是 vendor 模組，不檢查），有其他符號就是建置失敗（`tools/fd2_build/wlink_map.py` 的 `code_object_data_problems`）。

## header 組織

- 型別、常數、全域與原型依子系統拆分，對應 src/ 的子系統資料夾：每個子系統一份 header，檔名就是子系統資料夾名，放該子系統的型別、常數、全域與原型。基本整數型別與跨子系統共用的型別放在共用 header `common.h`。所有 header 都放在建置的 include 目錄 `src/include/`。
- 函式原型放在函式定義所在資料夾的 header。全域依「它是什麼資料、哪個子系統的程式在讀寫它」決定歸屬，不看定義所在的檔案：全域的定義常為了重現原版的資料版面而放在別的子系統（例如許多未初始化全域定義在 `life/main.c`、資料表定義在 `src/table/`）。分派表跟著它所分派的函式所在的子系統。共用 header 不放全域與原型；唯一的例外是只在 `FD2_REPLAY` 下宣告的 `fd2_replay_tick`，它由 replay harness 定義，`BIOS_TICK_WORD` 展開時要用。
- 子系統 header 依序放：子系統用到的外部 header（如 `ailv3.h`、`<i86.h>`）、型別與常數、`/* ---- globals ---- */` 一段全域，再依定義檔分段放原型，每段以 `/* ---- src/<子系統>/<檔名>.c ---- */` 開頭。每個 header 只用自己與 `common.h` 定義的型別；用到其他子系統 header 的型別時，要自己 include 那個 header。
- 總 header `fd2.h` include 全部子系統 header，每個 `.c` 只 include `fd2.h` 這一份專案 header，另外 include 自己用到的標準 header。
- Ghidra 的型別放在 `/fd2/<子系統>` category，與 header 一對一對應；category 名稱就是 header 檔名的主幹，共用 header 也一樣。因此不同位置不能有同名而都定義型別的檔案。
- 定義 struct 的 header 自己以 `#pragma pack(1)`／`#pragma pack()` 包住 struct 定義，不依賴 include 它的檔案設定 packing。
- 每個型別、全域、函式屬於哪個子系統，由判斷者決定。

## C++ 編譯器接受的寫法

原版的遊戲函式是 C++ 編譯器 WPP386 編譯 C 風格原始碼的輸出（`original_compiler.md`）。src/ 與 tests/ 維持 C 風格、檔名維持 `.c`，但每個 `.c` 都要能以 WPP386 編譯，零錯誤、零警告；只保證 WPP386 可編譯，不為 C 編譯器另外維持寫法。唯一的例外是 `ail/dllload.c`：它是音效程式庫以 C 編譯器編譯的模組。檢查工具是 `tools/compiler_id/wppcheck.py`。

- **`extern "C"` 的位置**：只有 `fd2.h` 一處，以 `FD2_EXTERN_C_BEGIN`／`FD2_EXTERN_C_END`（定義在 `fd2.h`，C 編譯器下是空的）包住全部子系統 header，子系統 header 自己不寫。header 宣告的函式與全域因此都是 C 連結，目的檔與 wlink map 中的公開符號是 C 的名稱。
- **每個非 `static` 的函式與全域都要在 header 有宣告**，包含沒有任何 C 呼叫者的函式（例如只被 `#pragma aux` 字串引用的 `crt_equivalent_matherr_default_return_zero`）；沒有宣告的定義會得到 C++ 修飾過的名稱。正式建置與 replay 建置在連結後檢查 map：公開符號是 C++ 的名稱就是建置失敗；`static` 的符號不受 `extern "C"` 影響，以 C++ 的名稱出現是正常的。replay harness（`tests/play/`）的公開函式宣告在 `playharn.h` 的 `FD2_EXTERN_C_BEGIN`／`FD2_EXTERN_C_END` 之間；`.c` 檔裡自己寫的 `extern` 宣告（引用別的目的檔以 C 名稱定義的符號）也要用這兩行包住。
- **函式指標表的定義**（型別含函式指標的全域，例如 `data_fd2_chapter_init_handler_table`）前後各加一行 `FD2_EXTERN_C_BEGIN`、`FD2_EXTERN_C_END`：header 宣告的是「指向 C 連結函式的指標」，定義不在 `extern "C"` 內時型別不同，編譯失敗（E042）。
- **`void *` 不隱含轉成其他指標**：`malloc` 等回傳 `void *` 的結果，指定給其他指標型別時加轉型；接 `fopen` 結果的變數宣告成 `FILE *`。
- **呼叫之前要有宣告**：用到 `memset`、`memcpy`、`free` 等程式庫函式的檔自己 include 對應的標準 header。
- **`offsetof` 只接受成員名稱**：陣列元素的位移寫成成員位移加索引，例如 `(offsetof(runtime_char, status_turns) + STATUS_POISON)`。
- **`#pragma aux` 的程式碼字串以名稱呼叫的函式，要在那一行 `#pragma aux` 之前定義**：WPP386 在 `#pragma aux` 那一行就組譯字串，被呼叫的函式還沒定義時，之後定義它會報 E229。使用這段字串的函式不受限制，可以定義在被呼叫的函式之前（先宣告 aux 的原型，字串的 `#pragma aux` 放在被呼叫函式的定義之後）；原版「函式呼叫排在自己後面的常式」的順序要這樣寫才保得住。小型測試 `tools/compiler_id/micro/auxlate.c`、`auxearly.c`。
- **`#pragma aux` 的程式碼字串引用的全域，定義在同一個檔時，也要在那一行 `#pragma aux` 之前定義**：只有 header 的 `extern` 宣告、定義排在後面時，WPP386 在定義那一行報 E042（symbol already defined）；定義在別的檔的全域不受限制。所以本體寫成內嵌組語的函式所在的檔，全域的定義放在函式之前（實例：`src/util/pathfnd.c` 的路徑搜尋全域；洪水填充的組語版引用其中 8 個，定義排在後面時這 8 個都報錯，同一段字串引用的 `data_fd2_battle_pathfind_step_stack` 定義在別的檔，沒有報錯）。整段全域一起搬動不改變它們在 `_BSS` 中的先後（`equivalence/rules.md`「相鄰性不變式」）。
- **不用匿名 struct**：結構中沒有名稱的 `struct { … };` 成員 WPP386 不接受（E308）；匿名 union 可以用（`equivalence/watcom_abi.md`「型別版面與常數的 codegen」）。
- **`libs/ailv3/ailv3.h` 的原型不寫 `__cdecl`**：WPP386 對帶 `__cdecl` 的函式不套用 `#pragma aux`（W211），符號會變成 `_AIL_*` 而連結不到程式庫；呼叫慣例由編譯旗標的堆疊傳遞（`-3s`）決定。這個檔由 `tools/ail_extract/gen_ailv3_h.py` 產生。tests/ 中替代 `AIL_*` 的函式定義同樣不寫 `__cdecl`。

## Ghidra 中寫法不同的資料

Ghidra 的資料標籤在 src/ 沒有同名識別字時，依下列規則對上 src/；每個標籤的處置由判斷者寫在資料物件紀錄的「Ghidra 標籤」一節（`records/_index.md` 標題以 `data/` 開頭的一節），由 `tools/data_rollcall/` 點名：

- src/ 有這筆資料、只是寫法不同（例如函式裡的字串字面值、某個腳本陣列的一段）：src/ 不為了對上 Ghidra 而改寫，Ghidra 的名稱依紀錄取。判斷者認為改成具名宣告比較好讀的，在改寫該函式時處理。
- 只差名稱的（例如缺 `data_fd2_` 前綴）：Ghidra 改名，與 src/ 同名。
- 外部函式庫（AIL、CRT）、對齊空白與 LE 檔頭：只做英文檢查，不要求 src/ 有對應。是否屬於外部函式庫以連結資訊的事實判定。
