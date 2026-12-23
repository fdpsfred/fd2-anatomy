# 等價鐵則與分類參考

`src/` 是已可用 Watcom C/C++ 9.5a 編譯、通過遊玩測試的重建成品，是本專案的 ground
truth。本檔記錄 `src/` 已滿足、且維護時必須繼續守住的**等價鐵則**，以及從 Ghidra
把 FD2.LE 對映回 C source 時需要的**結構分類知識**（fall-through 模式、字串 / 資料 emit
規則）。與 pool 分類、Watcom ABI 相關的細節分別以單向引用指向 `pool_classification.md`
與 `watcom_abi.md`，本檔不重述。

## 等價層級

重建後 re-link 出的 binary 依三層 invariant 判定等價，每層適用範圍與驗證手段不同。

### Layer 1：specification-exact（最低保證，全範圍）

re-link 出的 .EXE 在 DOSBox-X 內的外顯行為必須與原 FD2.LE 完全一致：

- 30 章劇情的對話 / 過場 / 戰鬥流程
- FD2.SAV byte-level 兼容（讀原版存檔可繼續、新存的存檔原版可讀）
- BGM / SFX 觸發時機與曲目選擇
- 螢幕 pixel output（同一 input scancode 序列下，每一 frame 的 mode13h buffer 內容相同）

### Layer 2：functionally-exact（所有以 C source 重建的 function）

以 C source 重建的 function 分兩類：game-logic 的 `fd2_*`，以及行為等價於 Watcom CRT
但 byte 不 match 任一 lib obj 的 `crt_equivalent_*`（具名清單見 `../crt/symbol_inventory.md`；
各類的即時數量以 Ghidra `list_functions` / `get_function_count` 取得，本檔不硬編）。每個這類
function 在「相同 input register / stack / memory state」下執行完，必須產出「相同的 return
value / register state / 寫入 memory 的 bytes」。

不要求 instruction 級 byte 相同 —— register allocation / instruction selection / scheduling
由 source 結構 + 編譯器旗標決定。重建的 C source 結構與原 1998 年 FD2 source 不同，即使用同版
Watcom 9.5a，部分 function 也會 emit 出不同的 instruction sequence，仍屬 Layer 2 等價。
**但下列三種情形是例外，`src/` 必須對齊原版 codegen，見「Layer 2 的三個例外」。**

驗證手段：對 pure-compute leaf function（damage 計算 / softfp / decoder helper / hash /
checksum）跑 emulator 雙邊 trace（原 FD2.LE vs 重建版），對相同 input 比對 final state。

### Layer 3：byte-exact（不追求）

本專案不追求 byte-exact。register allocation、fall-through 的 C 表達方式、function 排列
順序（由 linker 決定）、alignment padding（由 wlink 策略決定）等差異，使 byte-exact 既不
切實際也無必要。對 `link_vendor_lib` pool（ail + crt lookup-resolved），byte-exact 是同版
vendor lib 直接 link 的自然副產物，不需額外努力。

## Layer 2 的三個例外（必須對齊原版 codegen）

以下三類的「功能等價但 codegen 不同」會產生實際可觀察的行為偏差，因此 `src/` 不能為了
簡潔或簡化而偏離原版。

### 時序敏感函式

功能等價的 codegen 簡化（例如有號 `/128` 化簡為算術 `>>7`，因 in-bounds guard 保證
`src >= 0` 時結果相同）會改變指令數。時序敏感函式（定義見 `GLOSSARY.md`，典型是每個畫格都執行、
每 frame 處理數萬像素的縮放 / blit 迴圈）的牆鐘執行時間隨指令數變動，一旦縮短就破壞遊戲隱性的時序平衡。
哪些一般 C 函式是時序敏感，由判斷者讀 asm 逐個認定（函式層級判斷的「時序敏感」一節），證據是
`tools/timing/` 列出的「這個函式在哪些等 BIOS tick 的畫格迴圈中被呼叫」。

實證（商店進入腳步聲被對話音效打斷）：`fd2_blit_scaled_chapter_pose` 的 pose 縮放除法若
emit 成 `>>7`（2 指令）而非原版 `/128`（6 指令），每像素少約 4 指令，過場從約 0.93 秒縮到
約 0.80 秒，短於固定 0.9 秒的商店腳步聲 SFX（AIL DMA real-time、不隨 DOSBox cycles），
導致後續 SFX 的 `AIL_stop_sample` 把腳步聲切掉。`src/gfx/blittile.c` 的
`fd2_blit_scaled_chapter_pose` 因此保留有號除法（`/ SCALED_BLIT_FP_PIXEL`，除數 128）。詳見 `../build_test/playtest_bugs.md` D 類。

時序敏感函式以逐次呼叫計數驗收：同一組驅動呼叫在原版與重建版各自的計時快照上逐指令模擬，同一函式、
同一輸入指紋的每次呼叫，指令數與字串重複次數都必須分別等於原版；指紋取哪些輸入由判斷者附 asm 理由寫在
規格中。只在一邊出現的指紋代表兩邊輸入不同，不判定。其他一般 C 函式不要求計數相同。計數方法、REP 的計法與
快照的狀態檢查見 `tools/timing/output.md`、`tools/timing/snapshots.md`，關卡指令見 `../verification.md`「改動 src/ 後的驗證關卡」。

### math intrinsic 呼叫形式

原版遊戲碼一律呼叫 CRT `sqrt` / `sin` / `cos` 的 named 真函數（`sqrt @ 0x3c6fc`、
`sin @ 0x3c898`、`cos @ 0x3c885`，皆被遊戲碼呼叫）。危險的是 `sqrt` 的 compiler-intrinsic
變體 `__@DSQRT @ 0x3c738`：它在原 binary 零 xref、從未執行，其負數 domain 檢查走
FTST/FSTSW/SAHF，而 named `sqrt` 改用整數 sign-bit 檢查 + `FSQRT`、不走這條。`math.h` 預設會把
`sqrt` 標成 compiler intrinsic。兩個編譯器對它的反應不同：C++ 編譯器 WPP386（原版與重建版遊戲檔的編譯器）
照樣呼叫具名的 `sqrt` / `sin` / `cos`，定不定義 `__NO_MATH_OPS` 都一樣；C 編譯器 WCC386 則改 emit
`IF@D*` helper 的呼叫（`sqrt` 是 `CALL IF@DSQRT`，也就是 Ghidra 中的 `__@DSQRT`）—— ST(0) 跨 call 邊界、
且走原版從未執行的 FTST/FSTSW/SAHF 路徑；86Box-macOS 的 dynarec 會誤執行這條死路徑，令
`sqrt` 回傳 0.0、進而 `count=0` 觸發白光柱特效的 runaway page fault crash。（`sin` / `cos` 的
named wrapper 內部本就 `CALL IF@SIN` / `IF@COS`，故那兩個 stub 有 xref、會執行，不同於零 xref
的 `__@DSQRT`；`__NO_MATH_OPS` 讓 WCC386 對三者一併走 named call form。）兩個編譯器的實測是
`tools/compiler_id/micro/mathi.c`、`mathn.c`，由 `tools/compiler_id/test_compiler_id.py` 的 `Dosbox` 測試固定。

`src/` 在每個用到 math 的 .c 於 `#include <math.h>` 前 `#define __NO_MATH_OPS`：以 WPP386 編譯時它不改變輸出，
但這些檔交給 WCC386（`tools/compiler_id/` 的對照建置）時也不會編出 intrinsic 呼叫。實作見 `src/anim/anisummn.c`、`src/gfx/rndscene.c`、`src/spell/spellcin.c`。
旗標設定見 `../link/wlink_settings.md`，根因與診斷見 `../build_test/playtest_bugs.md` F 類。

### 手寫組語函式

原版有少數遊戲函式不是編譯器產生的（定義見 `GLOSSARY.md`）。辨識起點是沒有 `PUSH n / CALL __CHK`
堆疊探測開頭（編譯器產生的 FD2 函式必有；原版的編譯器見 `rebuild_info/original_compiler.md`），再由判斷者逐一讀 asm 確認不是編譯器產生的，寫在函式層級判斷的
「手寫組語函式」一節；不要求字串指令等特徵。沒有堆疊探測的遊戲函式有 91 個，其中 68 個是手寫組語，其餘是編譯器合併相同結尾留下的片段；逐一的判定、以及「編譯器產不出」的每一條依據對 WPP386 與 WCC386 的驗證（暫存器間指令的編碼、
`LODS`／`STOS`／`LOOP`／`PUSHAD`／`ROL` 等指令形式、與關掉探測的可攜 C 的距離）見 `../original_compiler.md`「沒有堆疊探測的函式」。
手寫組語函式全部位於兩段連續的位址：ANI 解碼段（`0x36AE7`～`0x36CCE`），以及從 `0x4DB84` 到程式碼結尾的最末段（該段每個函式都沒有 `__CHK`）。

規則（`../../docs/adr/0001-handwritten-asm-functions-as-inline-asm.md`）：

- 每個手寫組語函式有兩份實作。預設編譯的是整個本體寫成 `#pragma aux` 的組語版，執行的指令序列與原版逐條相同、
  沒有 `__CHK` 開頭（本體只有一條 `RET` 的 `fd2_noop_ret_pad` 沒有區段：關掉堆疊探測的空本體編譯出來就是那一條 `RET`）；加 `FD2_PORTABLE_C` 才編譯的是可攜 C 版，用來閱讀。正式建置與 replay 建置的巨集設定必須相同。
  組語版照原版以絕對位址讀寫 BIOS 資料區，replay 建置也是同一段指令：`BIOS_TICK_WORD` 的虛擬時鐘只換得掉 C 的讀取。
  讀 tick（`0x46C`）的手寫組語函式只有 `fd2_read_bios_midnight_tick`，唯一的呼叫者是色盤循環 `fd2_update_palette_cycle_anim`，
  所以 replay 建置中色盤循環的相位跟著真實時鐘走、這兩次讀取也不推進虛擬時鐘；受影響的只有 VGA DAC 的循環色與色盤循環自己的
  兩個全域（畫格索引與上次的 tick），都不在 golden 比對的內容裡（`../verification.md`「playthrough golden」）。可攜 C 版寫
  `BIOS_TICK_WORD`。
- 兩份實作共用一份英文標頭與所屬子系統 header 中的原型宣告。被 C 函式呼叫的手寫組語函式，宣告一律加
  `#pragma aux <函式> modify [eax ebx ecx edx];`：原版的呼叫者從不把值留在 EBX 跨越這些呼叫，原始碼的宣告就是如此
  （`../original_compiler.md`「手寫組語函式在 C 這一邊的宣告」）；不用 `cdecl` 關鍵字，它會改變連結用的符號名稱。
  原版本體另外改寫 ESI 或 EDI 而不保存時，把它加進同一行，不在本體補 PUSH／POP；`modify` 取代預設的可改寫集合，
  所以 EAX、ECX、EDX 也要列出（理由見 ADR 0001）。只被組語函式呼叫、只經派送表進入或沒有呼叫者的函式沒有 C 呼叫端可以佐證，不加 EBX：
  它返回時留下改變的暫存器都在預設的可改寫集合（EAX、ECX、EDX）內時不寫宣告（例如 `fd2_flood_fill_neighbor_step`），超出時寫預設集合加上超出的暫存器
  （例如 `fd2_decode_dialog_pixel_byte` 的 `modify [eax ecx edx esi]`）。EBP 不能列進 `modify`：WPP386 報 E098、WCC386 報 E1122（illegal register modified），
  header 的宣告與組語區段的 `modify` 都一樣；原版本體改寫 EBP 而不保存的函式（例如 `fd2_blit_sprite_with_stride_loop` 在 `0x4EA01` 的 `MOV BP,AX`）兩處都不列 EBP、也不在本體補 PUSH／POP，
  在共用的標頭寫明返回時 EBP 已被改寫，以及依 asm 查到的每個呼叫者怎麼還原它（例如外層的 PUSHAD／POPAD）；可攜 C 版不改寫 EBP。被 C 函式呼叫的 43 個函式逐一的決定與依據的數字在 `tools/compiler_id/data/asm_decl.tsv`。
  位址被放進函式指標表的函式（ANI 解碼的 10 個區塊處理函式，表是 `data_fd2_animation_ani_decoder_frame_dispatch_table`）例外：header 的原型不帶 `modify`，
  宣告寫在定義所在的 `.c`、只給組語版（寫法見 `../src_conventions.md`「手寫組語函式的兩份實作」）。帶 `modify` 的原型與表的元素型別（普通函式指標）不相容，WPP386 在表的初值報 E400；
  可攜 C 版經表以預設的呼叫慣例被呼叫，本來就要保存 EBX、ESI、EDI。
- 經暫存器傳遞參數或以旗標回傳的函式，兩份實作共用一個 C 原型，組語版不讀堆疊參數、只由組語版呼叫。這個原型、兩份實作的排列、共用的標頭、
  區段與標籤的命名、區段本身的 `modify` 與 `value`，寫法見 `../src_conventions.md`「手寫組語函式的兩份實作」。
- 可攜 C 版的邊界行為：對參數與它讀到的記憶體內容的每一種值，C 版的可觀察結果都與原版相同，包括遊戲不會傳入的值。迴圈照原版在尾端判斷；
  計數變數的寬度照原版的計數暫存器（32 位元的 `LOOP`、16 位元的 `DEC DX` 等），所以計數為 0 時同樣跑 2^32 或 65536 次；運算照原版的寬度與號性；
  `REP MOVS` 寫成由前往後、元素寬度相同的複製迴圈，來源與目的重疊時結果才相同；不補原版沒有的檢查。不重現的只有可攜 C 表達不了的三種：
  取決於緩衝區位址數值的行為（例如 `fd2_flood_fill_movement_range_recursive` 在 0x4E160 以 16 位元的 `SUB DI,7` 彈出框架，框架跨過 64 KB 位址邊界時不借位）、
  進入時暫存器與旗標的殘值（沒有設定就讀取的高位、方向旗標）、留在暫存器中而沒有呼叫者取用的值（例如沒有回傳值的函式結束時的 EAX）；
  每一處在標頭寫明兩份實作在什麼條件下相同。個別函式另有偏離時，在標頭與靜態 review 對照紀錄寫明 asm 理由。
- 同一行宣告也用在另一類函式：原版中以 `cdecl` 宣告、由編譯器編譯的函式（`ail/dllload.c`，音效程式庫支援模組 `DLLLOAD.C` 的 18 個函式）。它們不是手寫組語，本體以可攜 C 寫成；
  宣告的作用是讓編譯器編譯定義時不保存 EBX，與原版相同。這個檔另以 `-4s` 編譯（依據見 `../original_compiler.md`「音效程式庫的 `DLLLOAD.C` 模組」）。
- 共用暫存器狀態的一組函式（例如 ANI 解碼的分派函式與處理函式共用 ESI 游標）只能整組改成組語。哪些函式是一組由判斷者依 asm
  決定，記在 `../records/register_state/functions.tsv`（判準見 `../records/_index.md`）；逐函式改寫把一組當成一個處理單位。
- 不以編譯器內建的 `memset`／`memcpy` 展開替代：展開後的指令數與字串重複次數都不等於原版的單一
  `REP STOSB`／`REP MOVSB`。
- 9.5a inline assembler 的限制（aux 區段長度上限、標籤與跳躍、註解寫法、尾段合併）與長本體的寫法見 ADR 0001。
- 驗收：組語版以組語逐條比對關卡（`tools/asm_align/`，每次建置都跑）證明逐條相同，並以逐次呼叫計數（`tools/timing/`，
  規格在 `tests/timing/`）證明每次呼叫的指令數與字串重複次數等於原版；C 版以真實輸入的輸入輸出差分（`tools/func_io/`，
  規格在 `tests/func_io/`）證明可觀察結果與原版相同。關卡指令與「兩份任一份改動，兩份都要重跑」見
  `../verification.md`「改動 src/ 後的驗證關卡」；兩種規格的寫法與樣板見 `../../tests/timing/_index.md`「手寫組語函式的規格」、
  `../../tests/func_io/_index.md`「規格的寫法」。

src/ 的 68 個手寫組語函式都依這個規則寫成兩份實作，就是 `tests/asm_align/functions.tsv` 的 `asm` 列：預設編譯組語版，
加 `FD2_PORTABLE_C` 才是 C 版，兩支建置腳本都不定義這個巨集。

**為什麼不能只用可攜 C。** 可攜 C 版不滿足上面「時序敏感函式」的要求：原版以一條 `REP STOSB` / `REP MOVSB`
處理一整段像素，可攜 C 版逐像素 4～6 條指令，另加 `__CHK` 開頭。以第 0 章戰場起點快照逐指令計數，手寫組語函式全部
編譯成可攜 C 版的建置與原版相比：`fd2_composite_battle_frame(0)`（待命時每個 BIOS tick 一次）原版 123722 條指令 + 81346 次字串重複，
可攜 C 的建置 521149 條 + 14976 次，其中 `fd2_tile_blit_24x24_passthrough` 從 103938 + 63824 變成 484146 + 0，
`fd2_rle_blit_sprite` 從 4280 + 2546 變成 20535 + 0；走路動畫每格同比例變慢。畫格以 BIOS tick 為節拍，
重繪變慢會延後畫格相位、超過一個 tick 的預算時每格多佔一個 tick：同一串輸入在固定 20000 cycles 下
整段慢約 1.5%，7800 cycles 下慢約 7.4%（走路一步 19 → 25 tick），遊戲狀態仍與原版逐 byte 相同。
片頭 ANI 動畫也較晚結束：可攜 C 版的解碼函式改用 CRT `memcpy`／`memset` 與逐 byte 迴圈，
以真實 `ANI.DAT` 的片頭 51 格逐格模擬解碼，原版 1,381,903 條指令 + 441,897 次字串重複，可攜 C 版 6,459,514 條
+ 146,667 次，兩者輸出逐格相同。

## 字串與位址引用鐵則

### E-2：字串常數的份數

兩個編譯器對重複的字串常數處理不同（`../original_compiler.md`「字串常數的份數」，小型測試由 `tools/compiler_id/test_compiler_id.py` 固定）：

- **WPP386**（原版與重建版遊戲檔的編譯器）不合併：同一個模組、甚至同一個函式裡，同一個字串每用一次就存一份。
- **WCC386**（`ail/dllload.c`）在同一個 `.obj` 內只存一份，但**不跨 `.obj` 去重**。

所以原版的資料區有多份相同的字串。`src/` 對應做法：每個使用處各寫自己的字串 literal，不做整個 source-tree 的全域字串 pool，
也不為了省空間把重複的 literal 改成共用的具名全域；vendor `.obj` 的多 copy 字串由 `link_vendor` 自動帶入，FD2 source 不重新 declare。

FD2.LE 觀察到的多 copy 字串：

| 字串                                         | 位址                        | 來源                                           |
| -------------------------------------------- | --------------------------- | ---------------------------------------------- |
| `"Out of timer handles\n"`                   | 0x5128c + 0x51580           | install_driver.OBJ + mdi_driver_setup.OBJ      |
| `"Unrecognized digital audio file type\n"`   | 0x51428 + 0x5146d           | allocate_file_sample.OBJ + set_sample_file.OBJ |
| `" Out of Memory !!!\n"`                     | 0x50004 + 0x50023 + 0x50037 | 同一個遊戲函式 `fd2_load_save_and_init_engine` 的三處使用（0x10051、0x101B9、0x102E9） |
| `"rb"`、`"FD2.SAV"`、`"FDICON.B24"` 等      | 見 `../original_compiler.md` | 遊戲函式每次 `fopen` 各一份                    |

### E-3：Sub-string anchor（指向字串內部 offset 的指標）

Ghidra 的一個 string item 有時涵蓋相鄰的幾個字串常數，caller 的引用就落在 item 內部的 offset（非 item start），典型例：

- `"FD2.SAV\0rb\0"` 的 `"rb\0"` 部分（fopen mode）被另外當 mode 字串 PUSH：它們是相鄰的兩個 literal
- `"IO_ADDR\0IRQ\0"` 的 `"IRQ\0"` 部分被 strnicmp 取來當 INI key 比對（AIL 的 vendor 模組）

`src/` 直接寫該子字串自己的 literal，不為子字串另 emit 獨立的 named global。

### E-3b：絕對位址引用一律改 symbol（禁 hardcoded immediate）

原版 code 常以絕對位址 immediate 常數引用字串 / 資料（例如把某 `.DAT` 檔名字串的位址直接
寫死成 `push 0x51a4d`）。Layer 2 不追求 byte-exact、linker 會自由擺放資料，所以**任何寫死的
絕對位址在 rebuild 都會指錯**。`src/` 必須把這類引用改成 **symbol 引用**，讓 linker 自己
填正確位址。

實證（"File not found" 開場退出）：`fd2_load_dat_resource` 若把原版字串位址寫死成 immediate，
rebuild linker 把字串擺到別處 → `fopen` 拿到空檔名失敗、開場就退出；修法是把 hardcoded 字串
位址全改 symbol。這條與 E-2 / E-3 的 string-pool 處理同源 —— 字串一律以 source-level literal /
named symbol 引用，絕不以絕對位址 immediate 引用。詳見 `../build_test/playtest_bugs.md` E 類。

## 資料相鄰性與 layout 鐵則

Watcom 對已初始化 / 已定義的 global 按 source declaration order 連續排列，不會自動插
alignment padding；混合 type（byte / word / dword / pointer / array）自然 byte-pack。x86
unaligned MOV 完全合法，所以 4-byte global 落在非 4-byte-aligned 位址（例如
`data_fd2_animation_ani_decoder_dst_buf @ 0x52762`，`0x52762 % 4 = 2`）runtime 正常。`src/`
對這類 global 直接 emit 一般 typed 宣告（`uint32 name;`），不需要 `#pragma pack`、byte-stream
bit-cast 或 wlink ORDER。

### 相鄰性不變式（必守）

**凡 reader 把多個相鄰 global 當 array 索引（`(&g0)[i]`）、或對相鄰 global 做 struct
punning，一律 emit 成單一的真 array / struct，不可拆成多個 scalar。** 原因：各自獨立的 global 彼此相鄰，
靠的是編譯器擺放未初始化全域的方式，語言不保證。兩個編譯器都把未初始化的全域定義在目的檔的 `_BSS`（不是交給 linker
合併的 communal 變數），但順序不同：WPP386 依定義的先後排列，前面有什麼宣告都不影響；WCC386 不照定義的先後，
而且順序隨前面的宣告改變（同樣五個全域，先以相反的順序宣告成 `extern` 就排成另一種順序）。實測是
`tools/compiler_id/micro/bss.c`、`bssdecl.c`，由 `tools/compiler_id/test_compiler_id.py` 的 `Dosbox` 測試固定。
以 WCC386 編譯的檔（`ail/dllload.c`）因此不能假設相鄰；遊戲檔以 WPP386 編譯，相鄰性取決於定義的順序，
把被當成一體存取的資料宣告成一個 array / struct，才不會因為搬動定義而讓 reader 的 `[1]` / `[2]` 讀到鄰居 global。

實證（炙焰刀施法平移 crash）：`fd2_animate_bg_scroll_right_transition` 用 `bg_layer[idx % 3]` 把
三個 BG layer 指標當 `uint32[3]`。emit 成三個獨立 scalar、以 WCC386 編譯時被反序擺放，
reader 讀到鄰居 garbage 指標 → 餵 `fd2_rle_blit_sprite` wild read → protected-mode fault。
`src/` 因此把它 emit 成真 array `uint32 data_fd2_battle_special_cinematic_bg_layers[3];`
（`src/anim/anicine.c`）。同理，28-byte `union REGS` INT scratch 必 emit 成單一 struct，不可
拆成獨立 `uint8` 全域。Ghidra 端同步成 `dword[N]` / 對應 struct 型別，並用 wlink map
（`tools/fd2_build/build_fd2.py` 每次建置輸出的 `out/fd2.map`）驗證實際 layout。詳見 `../build_test/playtest_bugs.md` B 類。

### Boundary-merge 不變式

當多個鄰接的 Ghidra-auto-split data items 實際是 caller 以 copy loop / array 索引取用的
**單一** struct / array 時，Ghidra 端須用 `apply_data_type(clear_existing=true)` 把 boundary
合併為單一 semantic item，`src/` 端 emit 為單一 `static <type> name[N] = {...};`，不為被合併
掉的 sub-items 各自 emit 宣告。此不變式與上面相鄰性不變式同源：C 標準保證 array element /
struct member 升序相鄰，把「被當成連續記憶體取用」的區段 emit 成單一 aggregate 才能保證 layout。
判斷準則是 caller 端的取用形態（copy loop / index / struct punning），不是 Ghidra 的自動切分。

### 跨符號讀取不變式（禁越界索引）

**`src/` 內任何對 global 表的索引都必須落在該表自己的宣告範圍內。** 索引一旦離開宣告邊界，
這個讀取在原版其實是在讀**另一個符號**；原版靠兩者在 image 內相鄰才碰巧正確，rebuild 的
linker 自由擺放後就會讀到不相干的資料。有兩種來源，都必須修到索引回到界內：

**(a) 折疊基底被歸錯符號。** 編譯器常把常數索引調整折進位址位移：`cost_table[job_id - 1]`
（`cost_table @ 0x5266B`）編成 `MOVSX ESI, word ptr [job_id*2 + 0x52669]`。折疊後的基底
`0x52669` 落在**前一個**符號體內，Ghidra 於是把它呈現成 `prev_table[job_id + 5]`，照字面抄成
C 就指向錯誤的符號。判準是：**還原出的索引最大值若超出宣告元素數，基底就是被歸錯了** ——
要沿 `折疊基底 + stride * k == 真表起點` 解出真正的符號與 `- k` 索引再 emit。

實證（教會復活收費）：`fd2_run_revive_menu_main` 的確認/扣款價若照字面抄成
`data_fd2_dialog_shop_inventory_full_dialog_text_id_table[job_id + 5]`（該表只有 6 個元素），
症狀是清單顯示的價格正確、確認對白與實際扣款卻是另一個金額 —— 原版這裡與清單渲染
`fd2_render_promote_members_grid` 讀同一個位址所以兩者必定一致，rebuild 把兩個符號隔開
0x2E4 bytes 之後就改讀鄰居的 dialog-id 表。正解是與清單端同表同索引的
`data_fd2_ui_per_job_revive_or_promote_cost_table[job_id - 1]`。

**(b) 宣告元素數短於索引定義域。** 表的宣告長度必須涵蓋 reader 索引變數的完整值域，不能只
取 Ghidra 依「下一個符號起點」推出的 extent。實證：`data_fd2_battle_job_crit_rate_table` 由
傷害計算以 `table[job_id - 1]` 讀取，job_id 最大 0x1C（沼澤怪 Dakuse 會物理攻擊）需要索引
27，宣告成 `[27]` 就會讀到鄰居；正解是 `[28]` 並補上該筆值 0 —— 平行的
`job_magic_resist_table[28]` 在索引 27 有實值 7，佐證定義域就是 28。

(a) 可用 `tools/oob_index_audit/scan_oob_index.py` 對整個 `src/` 做靜態掃描。(b) 需要 reader
索引變數的值域知識，掃描器無法判定，只能逐一從 disasm 與平行表確認。

兩者都**不能靠 eqcheck 把關**：改動落在 fixup site 與其 fixup record 上，而 eqcheck 的 RELOC
層在比對前正好會把這兩處塗白，換掉 fixup 指向的符號會被判成 PASS[RELOC]。這類修正要用
WDISASM 反組譯 `.obj`、直接讀出 fixup 的符號名來驗證（見 `../../tools/src_refine/_index.md`）。

## Fall-through 六模式

Ghidra 把每段連續 bytes 當獨立 Function entity，但原 binary 有多處「prev function 末尾
fall-through 進 next function entry」的結構。重建時不能把 Ghidra 的 Function entity 直接當
C function 逐一輸出，否則會破壞 fall-through 語意。這些 fall-through 分六種模式，`src/` 對
每種的處理如下。

### 模式 A：SHARED EPILOGUE STUB

prev function 末尾無 RET，直接 fall-through 進一個 RET-only 的共用 epilogue（純 stack
cleanup + RET），其他 function 也以 tail-JMP 進同一 epilogue；典型是 free-wrapper epilogue
（`CALL free; ADD ESP,4; RET`）。`src/` 不把 epilogue 獨立 emit 成 C function，而是把它的
stack-cleanup / free 效果直接 reproduce 在每個 source function 末尾（多為一句 return，或一個
plain `free()` call）。共用 epilogue fragment 的完整具名清單見 `watcom_abi.md`。實作範例見
`src/anim/anicombt.c` 的 "reproduced here as the return" 與 `src/anim/aniend.c` 的
"the plain call below is the functional equivalent" 註解。

### 模式 B：MULTIPLE ENTRY POINTS / SHARED BODY

兩個 function 共用同一段邏輯主體，以不同 entry 做不同 setup 後 JMP 進共用 body。典型：
`fd2_play_palette_fade_to_black` 在 binary 內是 shared-body wrapper（把 counter XOR 成 0 後
JMP 進 darken loop，而該 loop body 實際 living inside `fd2_load_and_fade_in_cinematic_image`）。
`src/` 把每個 entry 各 emit 成獨立 standalone function，各自 reproduce 共用 body 的行為
（Watcom 重生等價的 standalone loop）。實作見 `src/gfx/palette.c`。

### 模式 C：HEADER-ONLY ENTRY

prev function 只做少量 header 工作（pre-PUSH 幾個常數當 args、推 frame_size），fall-through
進真正做事的 next function。典型：四個 chapter event handler
（`fd2_chapter_event_handler_18__ch7_captain_defeat` / `_20__ch10_dialog` /
`_34__ch23_ai_ctrl` / `_36__ch24_cinematic`）。`src/` 把每個 header-only entry 各 emit 成一般
C function；原版「prev 與 next 各自 PUSH 不同 frame_size 給 `__CHK`」的 prologue 差異在
Layer 2 無關緊要 —— 編譯器會為每個 function 各自注入自己的 `__CHK` stack-probe prologue，
功能等價成立。body 內被其他 handler 借用的共用 entry point 一律 reproduce inline 在各
consumer。實作見 `src/field/chevt1.c`（handler 18/20）與 `src/field/chevt2.c`（handler 34/36）。

### 模式 D：DEAD FALL-THROUGH

prev function 末尾的 fall-through 在執行流上死掉（結尾是不返回的指令，或條件分支把控制流
全帶回別處）。典型是 Watcom CRT noreturn 家族：`_exit` / `__exit` / `__exit_with_msg`（結尾
INT 21h AH=4Ch DOS terminate 不返回）+ `_cstart_`（entry 2B JMP，後接 Watcom 版權字串 data，
fall-through 路徑物理不可達）。`src/` 把 prev 與 next 各自 emit 成一般 C function；dead 路徑
就是 dead，行為不變。

### 模式 E：DATA TABLE FRAGMENT

function 之間的 byte 區段其實是 data table（jump table / 常數表 / align fill），被 Ghidra
自動分析誤判 disassemble 成 code。這些區段已全部在 Ghidra mark 成對應 data 型別、不再以
Function entity 存在，重建時 iterate function 自然跳過。switch jump table 由 Watcom 9.5a
自行從 C 的 `switch` 生成、align pad 由 wlink 重新對齊、CRT MATH387S 常數池走 `link_vendor`。
這些 fragment 的具名清單與 data 型別見 `pool_classification.md`。

> **遊戲端 codegen 佐證**：全 binary 僅 63 個 indirect JMP，全部落在 CRT（57，全在 `__int7`）/
> AIL（6，含 dpmi use32 save/restore 兩個 register-indirect `JMP EDX`/`ECX` thunk），
> **遊戲端 0 個**——FD2 的遊戲 `switch` 一律編成 if/else 鏈、不生 compiler jump table；章節與
> 施法的 function-pointer dispatch 表走 indirect CALL（非 JMP，見 `watcom_abi.md` §dispatch callees）。
> 故模式 E 的 jump-table fragment 只出現在 CRT 段。全 binary indirect-JMP / orphan-code audit 工具與
> 結論見 `tools/program_analysis/jump_table_audit/`。

### 模式 F：STATE-MACHINE INIT-ENTRY

prev function 是 state-machine 的「初次進入 setup」（初始化某 reg 為 0），fall-through 進以該
reg 當 state 的 loop body（用完一輪 JMP 回自己）。唯一案例是 AIL voc dispatcher（init EBP=0
→ loop with state in EBP）。此 function 屬 vendor AIL driver，走 `link_vendor_lib` 從靜態 lib
連結，不 emit C source。

## 結構性不變式

重建出的 source 還必須滿足（與 binary 等價無關的結構要求）：

1. **0 個 `vendor_*` / `FUN_*` 殘留名** —— 所有 emit 的 function 都有 best-effort 邏輯名稱。
2. **fall-through chain 全部以 explicit C 控制流表達** —— 不依賴 C 檔內 function 之間的
   declaration 順序（Watcom 不保證 source 順序 = link 順序）。
3. **DATA TABLE FRAGMENT 不 emit 為 function** —— 已全部 mark 為 data，重建時自動跳過（見模式 E）。

## 引用

- pool 分類（四 pool、`binary_artifact` NOP/padding、wlink align fill、data-table fragment
  型別）：`pool_classification.md`
- Watcom ABI（三種 cc、`__CHK`、dispatch 簽名、共用 epilogue fragment 清單）：`watcom_abi.md`
- `crt_equivalent_*` 具名清單：`../crt/symbol_inventory.md`
- 四種驗證手段（eqcheck / FD2_REPLAY / playthrough golden / 原版差分）：`../verification.md`
- 各實證 bug（音效 clobber / 相鄰性 / 型別正確性 / 時序 / 硬編位址 / math intrinsic /
  stack-probe）：`../build_test/playtest_bugs.md`
