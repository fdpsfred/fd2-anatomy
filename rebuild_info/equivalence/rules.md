# 等價鐵則與分類參考

`src/` 是以 Watcom C/C++ 9.5a 編譯的重建版原始碼，行為以原版執行檔為正解。本檔記錄維護 `src/` 時必須守住的**等價鐵則**，
以及從 Ghidra 把 FD2.LE 對映回 C 原始碼時需要的**結構分類知識**（函式之間的順序落入、字串與資料的寫法）。
pool 分類見 `pool_classification.md`，呼叫慣例見 `watcom_abi.md`。

## 等價層級

重建後連結出的執行檔依三個層級判定等價，每層的適用範圍與驗證手段不同。

### Layer 1：specification-exact（最低保證，全範圍）

重建版的外顯行為必須與原版執行檔一致（「行為一致」的定義見 `GLOSSARY.md`）：

- 30 章劇情的對話、過場與戰鬥流程
- `FD2.SAV` 逐 byte 相容：讀原版的存檔可以繼續玩，重建版的存檔原版也能讀
- 音樂與音效的觸發時機與曲目選擇
- 畫面輸出：相同的起始狀態與輸入畫出相同的畫面

各項由哪一種驗證手段負責、涵蓋到哪裡，見 [`verification.md`](../verification.md#各手段的分工)「各手段的分工」。

### Layer 2：functionally-exact（所有以 C source 重建的 function）

`src/` 重建的函式有三類：遊戲函式（`fd2_*` 與 `main`）；四個 `crt_equivalent_*`，它們在原版中也是 Watcom 程式庫的內容
（清單見 [`symbol_inventory.md`](../crt/symbol_inventory.md)）；音效程式庫隨附的 `DLLLOAD.C` 模組（`src/ail/dllload.c`）。
每個函式在相同的輸入（暫存器、堆疊、記憶體）下執行完，回傳值與寫入記憶體的內容必須相同；呼叫者看得到的暫存器依函式的呼叫慣例。

不要求指令逐 byte 相同：暫存器配置、指令選擇與排列由原始碼的寫法與編譯選項決定，而重建的 C 寫法不會與原本的原始碼完全相同，
所以用同一套編譯器仍有部分函式編出不同的指令，這仍屬 Layer 2 等價。
**下列三種情形是例外，`src/` 必須對齊原版的指令，見「Layer 2 的三個例外」。**

驗證手段是靜態 review 與函式級模擬差分，哪些函式要做哪一種見 [`verification.md`](../verification.md#改動-src-後的驗證關卡)「改動 src/ 後的驗證關卡」。

### Layer 3：byte-exact（不追求）

本專案不追求整支執行檔逐 byte 相同：暫存器配置、共用結尾在 C 的表達方式、函式與資料的排列、對齊填充都會不同。
直接從 9.5a 程式庫連結的 CRT 函式與原版相同是連結的自然結果，不需要另外處理；音效程式庫 `ailv3.lib` 是從原版抽出重組的，
它與原版相同由 `tools/ail_extract/verify_lib.py` 檢查。

## Layer 2 的三個例外（必須對齊原版 codegen）

以下三類的「功能等價但 codegen 不同」會產生實際可觀察的行為偏差，因此 `src/` 不能為了
簡潔或簡化而偏離原版。

### 時序敏感函式

功能等價的 codegen 簡化（例如有號 `/128` 化簡為算術 `>>7`，因 in-bounds guard 保證
`src >= 0` 時結果相同）會改變指令數。時序敏感函式（定義見 `GLOSSARY.md`，典型是每個畫格都執行、
每格處理數萬像素的縮放與繪圖迴圈）的執行時間隨指令數變動，一旦縮短就破壞遊戲隱性的時序平衡。
哪些一般 C 函式是時序敏感，由判斷者讀 asm 逐個認定（函式層級判斷的「時序敏感」一節），證據是
`tools/timing/` 列出的「這個函式在哪些等 BIOS tick 或 DOS 時間（CRT 的 `delay()`）的畫格迴圈中被呼叫」。

實證（進入商店的腳步聲被對話音效打斷）：`fd2_blit_scaled_town_picture` 的縮放除法若編成 `>>7`（2 條指令）而不是原版的有號
`/128`（6 條指令，0x2FC67～0x2FC73），每個像素少約 4 條指令，實測過場從約 0.93 秒縮到約 0.80 秒，短於固定約 0.9 秒的
腳步聲（由音效卡 DMA 依真實時間播放，不隨 DOSBox 的 cycles 改變），下一個音效的 `AIL_stop_sample` 就把腳步聲切掉。`src/gfx/blittile.c` 的
`fd2_blit_scaled_town_picture` 因此保留有號除法（`/ SCALED_BLIT_FP_PIXEL`，除數 128）。詳見 `../build_test/playtest_bugs.md` D 類。

時序敏感函式以逐次呼叫計數驗收：同一組驅動呼叫在原版與重建版各自的計時快照上逐指令模擬，同一函式、
同一輸入指紋的每次呼叫，指令數與字串重複次數都必須分別等於原版；指紋取哪些輸入由判斷者附 asm 理由寫在
規格中。只在一邊出現的指紋代表兩邊輸入不同，不判定。其他一般 C 函式不要求計數相同。計數方法、REP 的計法與
快照的狀態檢查見 `tools/timing/output.md`、`tools/timing/snapshots.md`，關卡指令見 `../verification.md`「改動 src/ 後的驗證關卡」。

### math intrinsic 呼叫形式

原版遊戲碼一律呼叫 CRT 具名的 `sqrt`（0x3C6FC）、`sin`（0x3C898）、`cos`（0x3C885），重建版必須相同。

`math.h` 預設把這些函式標成 compiler intrinsic，兩個編譯器的反應不同：

| 編譯器 | 呼叫 |
|---|---|
| C++ 編譯器 WPP386（原版與重建版的遊戲函式） | 具名的 `sqrt`、`sin`、`cos`，定不定義 `__NO_MATH_OPS` 都一樣 |
| C 編譯器 WCC386 | `IF@DSQRT`、`IF@DSIN`、`IF@DCOS`；在 `#include <math.h>` 之前定義 `__NO_MATH_OPS` 時才呼叫具名函式 |

所以 src/ 不定義 `__NO_MATH_OPS`。用到 `<math.h>` 的檔（`src/anim/anisummn.c`、`src/gfx/rndscene.c`、`src/spell/spellcin.c`）若要交給 WCC386 編譯，必須先定義它。
兩個編譯器的實測是 `tools/compiler_id/micro/mathi.c`、`mathn.c`，由 `tools/compiler_id/test_compiler_id.py` 的 `Dosbox` 測試固定。

差別不只是形式：`IF@DSQRT`（0x3C736）以 `FTST` 檢查正負，原版沒有任何程式引用它，模擬器的 `FTST` 有缺陷時可能當機（`../build_test/playtest_bugs.md` F 類）。
`sin`、`cos` 沒有這個差別：具名函式本身就呼叫 `IF@SIN`（0x3C7CF）與 `IF@COS`（0x3C7B6），它們與 `IF@DSIN`、`IF@DCOS` 是同一個位址的兩個名稱。

### 手寫組語函式

原版有少數遊戲函式不是編譯器產生的（定義見 `GLOSSARY.md`）。辨識起點是沒有 `PUSH n / CALL __CHK`
堆疊探測開頭（編譯器產生的遊戲函式都有，例外見下面的 23 個；原版的編譯器見 `../original_compiler.md`），再由判斷者逐一讀 asm 確認不是編譯器產生的，寫在函式層級判斷的
「手寫組語函式」一節；不要求字串指令等特徵。沒有堆疊探測的遊戲函式有 91 個，其中 68 個是手寫組語，其餘 23 個是編譯器的輸出：15 個是合併相同結尾留下的片段，8 個與另一個函式內容相同，被編成 `PUSH n` 加 `JMP` 到那個函式的 `CALL __CHK`；逐一的判定、以及「編譯器產不出」的每一條依據對 WPP386 與 WCC386 的驗證（暫存器間指令的編碼、
`LODS`／`STOS`／`LOOP`／`PUSHAD`／`ROL` 等指令形式、與關掉探測的可攜 C 的距離）見 `../original_compiler.md`「沒有堆疊探測的函式」。
手寫組語函式全部位於兩段連續的位址：ANI 解碼段（`0x36AE7`～`0x36CCE`），以及從 `0x4DB84` 到程式碼結尾的最末段（該段每個函式都沒有 `__CHK`）。

規則（`../../docs/adr/0001-handwritten-asm-functions-as-inline-asm.md`）：

- 每個手寫組語函式有兩份實作。預設編譯的是整個本體寫成 `#pragma aux` 的組語版，執行的指令序列與原版逐條相同、
  沒有 `__CHK` 開頭（本體只有一條 `RET` 的 `fd2_noop_ret_pad` 沒有區段：關掉堆疊探測的空本體編譯出來就是那一條 `RET`）；加 `FD2_PORTABLE_C` 才編譯的是可攜 C 版，用來閱讀。正式建置與 replay 建置的巨集設定必須相同。
  組語版照原版以絕對位址讀寫 BIOS 資料區，replay 建置也是同一段指令：`BIOS_TICK_WORD` 的虛擬時鐘只換得掉 C 的讀取。
  讀 BIOS tick（`0x46C`）的手寫組語函式只有 `fd2_read_bios_midnight_tick`，唯一的呼叫者是色盤循環 `fd2_update_palette_cycle_anim`，
  所以 replay 建置中色盤循環的相位跟著真實時鐘走、這兩次讀取也不推進虛擬時鐘；受影響的只有 VGA DAC 的循環色與色盤循環自己的
  兩個全域（畫格索引與上次的 tick），都不在 golden 比對的內容裡（`../verification.md`「playthrough golden」）。可攜 C 版經
  `BIOS_TICK_WORD` 讀取。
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
加 `FD2_PORTABLE_C` 才是 C 版，正式建置與 replay 建置都不定義這個巨集；
定義它的是 replay 的涵蓋率版，以及 `tools/timing/`、`tools/func_io/` 驗證用的 C 版建置。

**為什麼不能只用可攜 C。** 可攜 C 版不滿足上面「時序敏感函式」的要求：原版以一條 `REP STOSB` / `REP MOVSB`
處理一整段像素，可攜 C 版逐像素 4～6 條指令，另加 `__CHK` 開頭。以下的數字量自手寫組語函式還只有可攜 C 版時的 `src/`
（commit `77e0fc1c2`，片頭動畫是 `d2dcdfcb6`），不是目前的 `src/`。以第 1 章戰場待命的快照逐指令計數，與原版相比：`fd2_composite_battle_frame(0)`（待命時每個 BIOS tick 一次）原版 123722 條指令 + 81346 次字串重複，
可攜 C 的建置 521149 條 + 14976 次，其中 `fd2_tile_blit_24x24_passthrough` 從 103938 + 63824 變成 484146 + 0，
`fd2_rle_blit_sprite` 從 4280 + 2546 變成 20535 + 0；走路動畫每格同比例變慢。畫格以 BIOS tick 為節拍，
重繪變慢會延後畫格相位、超過一個 tick 的預算時每格多佔一個 tick：同一串輸入在固定 20000 cycles 下
整段慢約 1.5%，7800 cycles 下慢約 7.4%（走路一步 19 → 25 tick），兩邊比對的亂數種子與全部 runtime_char 仍逐 byte 相同。
片頭 ANI 動畫也較晚結束：可攜 C 版的解碼函式改用 CRT `memcpy`／`memset` 與逐 byte 迴圈，
以真實 `ANI.DAT` 的片頭 51 格逐格模擬解碼，原版 1,381,903 條指令 + 441,897 次字串重複，可攜 C 版 6,459,514 條
+ 146,667 次，兩者輸出逐格相同。

## 字串與位址引用鐵則

### E-2：字串常數的份數

兩個編譯器對重複的字串常數處理不同（`../original_compiler.md`「一、字串常數的份數」，小型測試由 `tools/compiler_id/test_compiler_id.py` 固定）：

- **WPP386**（原版與重建版遊戲檔的編譯器）不合併：同一個模組、甚至同一個函式裡，同一個字串每用一次就存一份。
- **WCC386**（`ail/dllload.c`）在同一個 `.obj` 內只存一份，但**不跨 `.obj` 去重**。

所以原版的資料區有多份相同的字串。`src/` 對應做法：原版有幾份就寫幾份，不把重複的字串併成共用的一份。多數在使用處寫字串 literal；
`src/table/strtab.c` 的錯誤訊息（0x50004、0x50023、0x50037、0x50064、0x50086）是每一份各定義一個具名的 `const` 陣列；音效程式庫內重複的字串隨 `ailv3.lib` 連結進來，`src/` 不另外宣告。

FD2.LE 中重複的字串：

| 字串 | 位址 | 使用者 |
| --- | --- | --- |
| `"Out of timer handles\n"` | 0x5128C、0x51580 | `AIL_internal_install_driver_inner`、`AIL_internal_mdi_driver_setup_full` |
| `"Unrecognized digital audio file type\n"` | 0x51428、0x5146D | `AIL_internal_allocate_file_sample_inner`、`AIL_internal_set_sample_file_inner` |
| `" Out of Memory !!!\n"` | 0x50004、0x50023、0x50037、0x50064 | 前三份是 `fd2_load_save_and_init_engine` 的三處使用（0x10051、0x101B9、0x102E9），第四份是 `fd2_load_chapter_battle_data`（0x10A01） |
| `"rb"`、`"FD2.SAV"`、`"FDICON.B24"` 等 | 份數見 `../original_compiler.md` | 遊戲函式每次 `fopen` 各一份 |

### E-3：相鄰的字串常數各寫各的

原版的字串常數一個接一個排列，例如 0x5026C 起是 `"rb"`、`"FD2.SAV"`、`"wb"`、`"FD2.SAV"`。指令引用的位址即使緊接在另一個字串
之後，它也是自己的字串常數，不是前一個字串的一部分；`src/` 替它寫自己的字串，不以前一個字串的位址加位移取得。

### E-3b：絕對位址引用一律改 symbol（禁 hardcoded immediate）

原版的指令以絕對位址引用字串與資料（例如 0x1F84D 的 `PUSH 0x51A4D` 推入檔名字串的位址），載入時由 fixup 重定位。Layer 2 不追求 byte-exact、linker 會自由擺放資料，所以**任何寫死的
絕對位址在 rebuild 都會指錯**。`src/` 必須把這類引用改成 **symbol 引用**，讓 linker 自己
填正確位址。

實證（"File not found" 開場退出）：呼叫 `fd2_load_dat_resource` 時若把原版檔名字串的位址寫死成常數，
連結器把字串擺到別處，`fopen` 就拿到空檔名而失敗，開場就退出；修法是把寫死的字串
位址全部改成 symbol。這條與 E-2 / E-3 的 string-pool 處理同源 —— 字串一律以 source-level literal /
named symbol 引用，絕不以絕對位址 immediate 引用。詳見 `../build_test/playtest_bugs.md` E 類。

## 資料相鄰性與 layout 鐵則

遊戲檔的編譯器 WPP386 把同一個檔定義的全域依定義的先後連續排列，不插對齊填充。x86 允許不對齊的存取，所以 4-byte global 落在非 4-byte-aligned 位址（例如
`data_fd2_animation_ani_decoder_dst_buf @ 0x52762`，`0x52762 % 4 = 2`）runtime 正常。`src/`
對這類全域直接寫一般的型別宣告，不需要 `#pragma pack` 或 wlink 的排列指示。

### 相鄰性不變式（必守）

**凡 reader 把多個相鄰 global 當 array 索引（`(&g0)[i]`）、或對相鄰 global 做 struct
punning，一律 emit 成單一的真 array / struct，不可拆成多個 scalar。** 原因：各自獨立的 global 彼此相鄰，
靠的是編譯器擺放未初始化全域的方式，語言不保證。兩個編譯器都把未初始化的全域定義在目的檔的 `_BSS`（不是交給 linker
合併的 communal 變數），但順序不同：WPP386 依定義的先後排列，前面有什麼宣告都不影響；WCC386 不照定義的先後，
而且順序隨前面的宣告改變（同樣五個全域，先以相反的順序宣告成 `extern` 就排成另一種順序）。實測是
`tools/compiler_id/micro/bss.c`、`bssdecl.c`，由 `tools/compiler_id/test_compiler_id.py` 的 `Dosbox` 測試固定。
以 WCC386 編譯的檔（`ail/dllload.c`）因此不能假設相鄰；遊戲檔以 WPP386 編譯，相鄰性取決於定義的順序，
把被當成一體存取的資料宣告成一個 array / struct，才不會因為搬動定義而讓 reader 的 `[1]` / `[2]` 讀到鄰居 global。

實證（熾炎刀施法平移時當機）：`fd2_animate_bg_scroll_right_transition` 以畫格編號除以 3 的餘數索引
0x5410B 起的三個背景圖層指標（0x29CB4～0x29CC2）。寫成三個獨立的全域、以 WCC386 編譯時被反序擺放，
讀到的是鄰居的指標 → 餵 `fd2_rle_blit_sprite` wild read → protected-mode fault。
`src/` 因此把它定義成一個陣列 `data_fd2_battle_special_cinematic_bg_layers[CINEMATIC_BG_LAYER_COUNT]`
（`src/anim/anicine.c`）。同理，INT 呼叫共用的 28 byte `union REGS`（`data_fd2_input_int16_regs`，0x53A8D）必須是單一的 union，不可
拆成獨立的 `uint8` 全域。Ghidra 端同步成對應的陣列或結構型別，並用 wlink map
（`tools/fd2_build/build_fd2.py` 每次建置輸出的 `out/fd2.map`）驗證實際 layout。詳見 `../build_test/playtest_bugs.md` B 類。

### Boundary-merge 不變式

當多個鄰接的 Ghidra-auto-split data items 實際是 caller 以 copy loop / array 索引取用的
**單一** struct / array 時，Ghidra 端須用 `apply_data_type(clear_existing=true)` 把 boundary
合併為單一 semantic item，`src/` 端定義成單一的陣列或結構，不為被合併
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

實證（教會復活收費）：`fd2_run_revive_menu_main`（0x30EE1）的確認與扣款價若照字面抄成
`data_fd2_dialog_shop_inventory_full_dialog_text_id_table[job_id + 5]`（該表只有 6 個元素），
症狀是清單顯示的價格正確、確認對白與實際扣款卻是另一個金額 —— 原版這裡與清單渲染
`fd2_render_revive_members_grid`（0x30B5A）讀同一個位址，所以兩者必定一致；重建版的兩個符號不相鄰，就改讀到鄰居的 dialog-id 表。正解是與清單端同表同索引的
`data_fd2_ui_per_job_revive_cost_table[job_id - 1]`。

**(b) 宣告元素數短於索引定義域。** 表的宣告長度必須涵蓋 reader 索引變數的完整值域，不能只
取 Ghidra 依「下一個符號起點」推出的 extent。實證：`data_fd2_battle_job_crit_rate_table` 由
傷害計算以 `table[job_id - 1]` 讀取（0x1EE0C、0x2A0E5）。職業編號最大是 0x1C，沼澤怪物與達克塞兩個不同的單位都用它，需要索引
27，宣告成 `[27]` 就會讀到鄰居；正解是 `[28]`，最後一筆的值是 0（0x523B6）。平行的
職業魔法抗性表（0x51F96，28 項）在索引 27 的值是 7，佐證定義域就是 28。

(a) 可用 `tools/oob_index_audit/scan_oob_index.py` 對整個 `src/` 做靜態掃描；找不到宣告或算不出元素數的陣列列在 `UNKNOWN_SIZE`，要自己核對；它掃不到的寫法見[限制](../../tools/oob_index_audit/_index.md#限制)。(b) 需要 reader
索引變數的值域知識，掃描器無法判定，只能逐一從 disasm 與平行表確認。

兩者都**不能靠 eqcheck 把關**：改動落在 fixup site 與其 fixup record 上，而 eqcheck 的 RELOC
層在比對前正好會把這兩處塗白，換掉 fixup 指向的符號會被判成 PASS[RELOC]。這類修正要在 DOSBox-X 內用
WDISASM 反組譯 `.obj`、直接讀出 fixup 的符號名來驗證（做法見 `../build_test/workflow.md`）。

## 函式之間的順序落入（fall-through）

Ghidra 把每段程式碼當成獨立的 Function，但原版有多處「前一個函式結尾沒有 `RET` 或 `JMP`，直接接著執行下一個函式」的結構。
遊戲函式中的這種結構是編譯器合併相同程式碼的結果（`../original_compiler.md`「編譯單位」）。重建時不能把 Ghidra 的每個 Function
直接當成一個 C 函式逐一輸出，否則會破壞這種關係。依成因分成下列模式。

### 模式 A：共用結尾

前一個函式落入一段以 `RET` 結束的共用結尾，其他函式也以 `JMP` 進入同一段。結尾有的只清理堆疊與還原暫存器（例如
`fd2_noop_stub_b43`，0x10B43），有的另含一兩個動作：`fd2_chapter_event_handler_34__ch23_spawn_cutscene` 落入 0x35318 的最後一次呼叫，
`fd2_chapter_event_handler_36__ch24_reinforcement` 落入 `fd2_delay_400ms`（0x353CC）的最後一次等待。`src/` 在每個函式的結尾各自寫出那段結尾的效果，
沒有別的效果時就是函式返回。這些片段的清單見 `watcom_abi.md`「合併的共同結尾」。

### 模式 B：最後一個呼叫變成落入

函式的最後一個動作是呼叫另一個函式，編譯器省去 `CALL` 與 `RET`，直接接著執行它。實例是 `fd2_load_and_fade_in_cinematic_image`
在 0x1F87F 之後落入 `fd2_play_palette_fade_to_black`（0x1F882）；後者另有許多 `CALL` 進入，是完整的函式。它的迴圈排在入口之前的
0x1F503～0x1F524，入口把計數歸零後跳進迴圈的判斷（0x1F88D、0x1F88F）。Ghidra 把這段迴圈算進前一個函式的本體。
`src/` 把兩者各寫成完整的函式（`src/gfx/palette.c`）。

### 模式 C：只有開頭的入口

前一個函式只有堆疊探測開頭的一部分，接著落入真正的本體：

| 入口 | 它自己的指令 | 落入 |
| --- | --- | --- |
| `fd2_check_battle_end_default_handler`（0x205B4） | `PUSH 4`、`CALL __CHK` | `fd2_check_battle_end_condition` |
| `fd2_chapter_event_handler_18__ch7_captain_defeat`（0x348FC） | `PUSH 0x28`、`CALL __CHK` | `fd2_show_dialog_page_3` |
| `fd2_chapter_event_handler_20__ch10_ally_spawn`（0x34BE2） | `PUSH 0x28` | `fd2_spawn_group_1_and_show_dialog_page_1`（第一條指令是 `CALL __CHK`） |

`src/` 把每個入口寫成完整的 C 函式，呼叫本體或重寫相同的動作（`src/battle/btl_turn.c`、`src/field/chevt1.c`）；編譯器會替每個函式產生自己的堆疊探測。

### 模式 D：走不到的落入

前一個函式的最後一條指令不會返回，後面只是剛好接著另一個函式。實例都在 CRT：`_cstart_` 以呼叫 `__CMain` 結束，
`_exit` 以呼叫 `__exit` 結束，`__exit_with_msg` 以 `INT 21h`（`AH=4Ch`，結束程式）結束。這些函式從 Watcom 的程式庫連結，`src/` 不寫。

### 模式 E：程式碼之間的資料

程式碼段中夾有跳躍表、常數與對齊填充，它們在 Ghidra 是資料，不是 Function。跳躍表只出現在程式庫：全部 69 條間接 `JMP` 中
CRT 有 63 條（`__int7` 62 條、`IF@SIN` 1 條），AIL 有 6 條（其中 0x3EDA5 的 `JMP EDX` 與 0x3EDC1 的 `JMP ECX` 不經過表），遊戲函式是 0 條，
所以遊戲的 `switch` 沒有任何一個編成跳躍表；遊戲程式的函式指標表一律以間接 `CALL` 呼叫
（見 `watcom_abi.md`「函式指標表中函式的原型」）。程式碼段中不屬於任何函式的範圍見 [`code_coverage.md`](../link/code_coverage.md#不屬於任何函式的範圍)。

## 結構性不變式

重建出的原始碼還必須滿足：

1. **沒有 `vendor_*`、`FUN_*` 這種自動或暫時的名稱**，每個函式都有依用途取的名稱。
2. **順序落入全部以明確的 C 控制流表達**，不靠原始檔中函式的先後。唯一依賴先後的是跳進另一個函式本體的手寫組語跳躍
   （寫法見 `../src_conventions.md`「手寫組語函式的兩份實作」）。

## 引用

- pool 分類（四 pool、`binary_artifact` NOP 與連結器的對齊填充）：`pool_classification.md`
- Watcom ABI（三種 cc、`__CHK`、dispatch 簽名、共用 epilogue fragment 清單）：`watcom_abi.md`
- `crt_equivalent_*` 具名清單：`../crt/symbol_inventory.md`
- 驗證手段與改動 `src/` 後的關卡：`../verification.md`
- 各實證 bug（音效的暫存器破壞、相鄰性、資料號性、時序、寫死的位址、math intrinsic、
  堆疊探測、折疊基底）：`../build_test/playtest_bugs.md`
