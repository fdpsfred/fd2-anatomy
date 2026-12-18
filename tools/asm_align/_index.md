# asm_align — 組語逐條比對關卡

手寫組語函式的建置關卡：src/ 中寫成整個本體內嵌組語的函式（組語版），沿控制流執行的指令序列必須與原版逐條相同；編譯器造成的版面差異必須與判斷者附 asm 理由的例外紀錄完全吻合。每次建置都跑：`tools/fd2_build/build_fd2.py` 與 `tools/fd2_play/build_replay.py` 連結成功後執行，關卡失敗就是建置失敗。哪些函式是組語版、哪些版面差異可以接受，都是判斷者寫在 `tests/asm_align/` 的紀錄（格式見 [`tests/asm_align/_index.md`](../../tests/asm_align/_index.md)）；工具只比對與點名。寫法規則與依據見 [ADR 0001](../../docs/adr/0001-handwritten-asm-functions-as-inline-asm.md)。

| 檔案 | 內容 |
| --- | --- |
| `asm_align.py` | 關卡本體與命令列；`build_gate()` 供兩支建置腳本呼叫，`asm_functions()` 列出判斷者名單的 `asm` 列（src/ 中有組語版的函式），供試做建置與測試使用 |
| `OrigBodies.java` | 在開著的 Ghidra 裡讀出原版函式本體的每個位址區段（`asm_align.py` 經 `run_ghidra_script` 執行，唯讀） |
| `test_asm_align.py` | 測試（見下） |
| `testdata/flow_exceptions_asm.tsv` | 測試用的例外紀錄：`proto_asmalign_build.py asm` 建置的兩個 ANI RLE 區塊處理函式，各有一個編譯器補上、走不到的 `RET` |
| `testdata/noreturn_crt.tsv` | 測試用的不會返回名單：原版與重建版 CRT 的 `__exit`（結尾 `MOV AH,4Ch; INT 21h`） |
| `testdata/flow_exceptions_merge.tsv` | 測試用的例外紀錄：`proto_asmalign_build.py asm --merge-rle` 建置（ANI RLE 那一對在同一原始檔）的尾段合併 `JMP` 與一個走不到的 `RET` |

## 用法

```
python tools/asm_align/asm_align.py --exe EXE --map MAP [--functions F] [--records R] [--tag T]
```

- 預設紀錄是 `tests/asm_align/functions.tsv`、`tests/asm_align/flow_exceptions.tsv` 與 `tests/asm_align/noreturn.tsv`（`--noreturn`）。結束碼 0 = 通過、1 = 不通過、2 = 輸入無法判定（紀錄檔被拒、map 讀不懂、Ghidra 連不上）。報告寫到 `workspace/asm_align/<tag>/gate.txt`；建置腳本的 tag 是輸出目錄在 `workspace/` 下的路徑（正式建置為 `fd2_build_exe`、replay 建置為 `fd2_play_exe`）。
- 兩支建置腳本的 `build()` 有 `gate` 參數：`True`（預設）用上述三份紀錄、`(函式名單, 例外紀錄)` 或 `(函式名單, 例外紀錄, 不會返回名單)` 用指定的檔（沒給的不會返回名單用預設的）、`False` 不跑。只有程式碼本來就不是比對對象的建置可以關掉，目前有三處：
  - 涵蓋率版（`build_replay.py --cov`）：`-ep` 讓每個函式入口多一個 `CALL __PRO`，組語版也一樣（實測：試做組語版的 replay 涵蓋率版，每個組語版函式都在第一條指令之後就不同）；同一份 src/ 不插樁的建置有跑關卡。
  - 區塊涵蓋率版（`tools/wgd/blockcov.py`）：程式碼頁在執行中被寫過（每個基本區塊開頭在 `main` 之前換成 `INT 3`）；它的 `_TEXT` 改由建置時與同一份 src/ 的正式建置逐 byte 比對（指向資料的 fixup 以所在段與段內位移比）。
  - C 版建置（`tools/timing/`、`tools/func_io/` 的 `c` 邊，加 `-DFD2_PORTABLE_C`）：名單上的組語版在這個建置中是帶探測的可攜 C。
  - `tools/src_ghidra_refine/proto_asmalign_build.py` 建置的 src 複本：它另外包裝的組語版不在 `tests/asm_align/functions.tsv` 裡；測試以自己的名單與紀錄對這些建置跑關卡。
- 只有名單上有 `asm` 函式時才連 Ghidra；沒有要走訪的函式時，只做點名。

## 兩邊

- **原版**：`fd2_game_files/FD2.LE`。函式名稱、入口與把位址符號化用的標籤名，執行時從開著的 Ghidra 讀（MCP 外掛的 HTTP，program `FD2.LE`：`list_functions`、`list_globals`）；Ghidra 與 LE loader 自動取的名稱（`FUN_`、`LAB_`、`DAT_`、`fix_off32_` 等）不算符號。函式範圍是 Ghidra 本體的每個位址區段，由 `OrigBodies.java` 讀出：本體可以是好幾段，入口也不一定是最低位址（例如 `fd2_load_and_fade_in_cinematic_image` 的入口在 0x1f81e，本體另有一段位址較低的 0x1f503～0x1f524；`fd2_check_battle_end_condition` 本體的第二段在 `fd2_init_battle_state_for_chapter` 之後）。HTTP 的 `get_function_by_address` 只給本體的最低與最高位址，夾在中間的其他函式會被誤算進來，所以不用它。
- **重建版**：建置出的 EXE 與 wlink map。兩支建置都以 `option map` 加 `option statics` 連結，map 除了公開符號也列出 static 符號（位址後標記 `s`），組語版引用同檔的 static 時，fixup 名稱照樣與原版同名比對。函式範圍是 map 符號到下一個 code 符號，並在所屬模組程式碼段的結尾截斷：map 沒有模組的段長度，所以從 map 旁邊 `obj/` 下該模組的 `.obj` 讀（`tools/compiler_id/omf.py`），以模組的公開符號在 `.obj` 中的位移推出段的起點再加上段長；同一個模組的公開符號推出不同的結尾時無法判定。不截斷的話，模組最後一個函式會把下一個模組第一個符號之前的對齊填充與無名程式碼算成自己的，而那些 bytes 隨前面所有模組的版面改變。程式庫的成員與找不到 `.obj` 的模組不截斷（只會多報、不會少報）；`rebuild_side()` 與 `run_gate()` 的 `objs` 可指定 `.obj` 的目錄。map 的 segment N 是 LE 物件 N，segment 0 是絕對符號（`_fltused_`、`__DOSseg__`），不屬於任何物件，略過。符號行由共用的讀法 `tools/fd2_build/wlink_map.py` 讀：C++ 編譯器命名的 static 在 map 中寫成整個宣告（例如 `char unsigned near * near g_ani_cursor`），取其中的識別字當名稱。位址開頭、但標記不是空白／`*`／`+`／`s` 或符號的寫法讀不懂的行，以及同一個名稱出現在兩個位址（不同模組的同名 static：函式名單與 fixup 名稱都分不出是哪一個），都使 map 無法判定。重建版的函式範圍只有一段：C 版與組語版都各自編成一個連續區塊，跳到別處的程式碼以尾段合併的 `JMP` 出現。
- 兩邊的 LE 物件表、page map 與 fixup 表都從檔案本身讀出（`tools/program_analysis/data_audit/parse_le_fixup.py`），映像依各物件的連結基底排好並套用全部內部 fixup。

## 判定

**一對指令的 bytes 規則**（capstone 只負責切指令邊界、找欄位與產生報告文字）：

- LE fixup 必須正好落在 capstone 的位移或立即數欄位上（否則 `FIXUP-MISALIGNED`），該欄位比「符號＋位移」；
- 相對跳躍的位移欄位遮掉不比，改由走訪配對跳躍目標；
- 其他 bytes 必須逐一相同，只容許 reg,reg 的方向位元對（00～3B 的 ALU 指令與 88～8B 的 `MOV`：opcode 第 1 位元相反、ModRM mod=3、reg 與 r/m 互換，也就是 Watcom inline assembler 的 `89`／`31` 編碼對原版的 `8B`／`33` 編碼）。
- 不比 capstone 的文字：`F2`／`F3`／`2E`／`3E` 前綴在文字上會消失，前綴順序互換時文字也相同。

**走訪**：兩邊從入口成對同步走。

- 條件跳躍、`LOOP`、`JECXZ`：兩個後繼都成對走；相對 `JMP`：跟到目標，跨函式也跟；`CALL`：不進入，只走下一條，兩邊目標必須是同名函式；間接 `CALL`：走下一條。
- 結束該路徑：`RET`、經暫存器或記憶體的間接 `JMP`（近或遠）、`INT3`、`HLT`、`UD2`、遠跳躍（`EA`），以及呼叫判斷者不會返回名單（`tests/asm_align/noreturn.tsv`）上的函式的 `CALL`（兩邊目標同名，所以兩邊一起結束；之後的 bytes 不會執行，例如原版 `_exit` 的 `CALL __exit` 之後直接是另一個函式的入口）。哪些函式不會返回是判斷者讀 asm 的決定，不取 Ghidra 的 no-return 屬性：那是 Ghidra 分析時推得的，標錯會讓 `CALL` 之後的差異不被比對。`INT n`（`CD`）會回到下一條，照常往下走。
- 尾呼叫（兩邊的目標都在走訪函式自己的範圍之外，而且任一邊的目標是函式入口）兩邊必須是同名函式的入口：只靠配對會接受別處相同的程式碼。跳回自己範圍內的分支只由配對決定，即使目標在一邊是函式入口：原版跳回自己入口、重建版入口卻是尾段合併的 `JMP`；原版往下落進另一個函式入口再跳回那裡、重建版把那段放在自己範圍內。
- 走過的位址對不重走；同一位址配到另一邊兩個不同位址，算序列不同。
- 序列不同（bytes 不合、控制種類不同、跳躍或呼叫目標不同名、解碼錯誤、配對衝突）一律失敗，不能以紀錄豁免。

**版面差異**：序列相同但版面不同的兩種情況，每一筆都必須對上一列例外紀錄，沒記錄的與過期的紀錄都失敗：

- `tailmerge`：一邊是無條件 `JMP`、另一邊不是；走訪在 `JMP` 目標處以另一邊原本的指令繼續配對（連續最多 8 個）。兩邊對稱：原版那一邊也會有，例如原版 `fd2_play_palette_fade_to_black` 結尾跳出本體到迴圈的條件判斷。
- `unreached`：一邊函式範圍內（重建版是 map 範圍、原版是 Ghidra 本體的每個區段）沒有任何被走到的指令涵蓋的 bytes；位移從入口算，在入口之前的 bytes 是負的（`-31b`）。

**點名**（重建版的封閉事實，不看判斷內容）：

- 每個遊戲函式（code 物件中的 `fd2_*` 與 `main`）如果入口不是堆疊探測，就必須在函式名單上。堆疊探測是 `PUSH imm` 接 `CALL __CHK`，中間跟著無條件 `JMP` 走：編譯器會把相同的 C 函式開頭合併成 `PUSH imm; JMP <另一個函式>+5`，跳到的正是那個 `CALL __CHK`。
- 名單上每個函式都必須在 map 裡，而且入口不是堆疊探測：`asm` 列的函式若有探測，代表 src/ 編的是 C 版（`COMPILED-C`）；`not_asm` 列的函式若有探測，那一列已過期（`STALE`）。

結果為通過的條件：點名沒有問題、每個 `asm` 函式沒有序列差異也沒有未記錄的版面差異、沒有過期的例外紀錄。

## 關卡失敗時

報告逐筆列出位置後停下（`ROLLCALL`、`SEQUENCE`、`UNRECORDED`、`STALE`）。不會返回名單上的函式不在 map（或有函式要走訪時不在原版）也是 `ROLLCALL`（`NORETURN-MISSING`）。判斷者（讀過該處 asm 的使用者或 agent）決定：

- 序列不同：src/ 的錯，改 src/。
- 版面差異：讀 asm 確認執行序列與行為都相同後，在 `tests/asm_align/flow_exceptions.tsv` 新增一列並寫明 asm 理由；agent 可以自行新增，紀錄隨 commit 留存供使用者審查。紀錄只描述版面，序列不同無法用紀錄放行。
- 點名問題：新的組語版加 `asm` 列；不是組語版、但重建版刻意不帶探測的函式加 `not_asm` 列並寫明理由。

## 測試

`python tools/asm_align/test_asm_align.py`（55 項）。需要 DOSBox-X、Watcom 與開著 FD2.LE 的 Ghidra。每次在清空的 `workspace/asm_align/test/` 從目前的 src/ 建置：

- 正式建置（跑關卡）、同一建置但函式名單少了 `not_asm` 列（建置必須失敗）、replay 建置（跑關卡）；
- 以 `proto_asmalign_build.py` 產生的組語版（src/ 還沒有組語版的函式由它包裝，已有的沿用 src/ 自己的；`fd2_ani_decoder_chunk_pixels_decode_rle` 的組語版在複本中搬到獨立的原始檔，所以沒有尾段合併）、ANI RLE 那一對留在同一原始檔的組語版（`--merge-rle`，與 src/ 相同）、可攜 C 版（輸出在 `workspace/src_ghidra_refine/asmalign/`，每次重建），以及 replay 建置編組語版的 src 複本；
- static 版：組語版 src 的複本中，把只有 `gfx/blitspr.c` 用到的 `data_fd2_graphics_rle_blit_cur_width`／`remaining_rows` 改成 `gfx/blitspr.c` 的 static（定義加 `static`、`gfx.h` 拿掉 extern 宣告；測試先確認 src 中沒有其他檔案用到它們）。

這些建置的函式名單是判斷者名單（已含 src/ 自己的組語版）加上試做建置另外包裝的每個函式各一列 `asm`。驗收的事實：

- **紀錄檔**：理由空白、表頭不符、種類不合、位移或長度格式錯、重複、欄數不符、沒有表頭都整檔拒絕；不會返回名單的函式空白、理由空白、重複、表頭不符、欄數不符也整檔拒絕。
- **bytes 規則**：方向位元對的正反例（只翻方向位元、記憶體運算元、前綴不同、長度不同、非方向位元家族）。
- **映像與 map**：`Image` 排出的每個物件與 `tools/wgd/snapshot.le_objects`（另一套表頭讀法）在 fixup 欄位以外逐 byte 相同；map 的絕對符號不進符號表；標記不認得的位址行、寫法讀不懂的多字符號行、同一名稱在兩個位址（code 與資料各一例）都使 map 被拒；每個由 `.obj` 編成的模組，最後一個函式的範圍結束在 `.obj` 的段長度所定的位置、其餘函式的範圍不變，程式庫成員不截斷，正式建置中確實有被截短的函式。
- **static 符號**：正式建置與 replay 建置的 map 都列出 src/ 的 static，每個都以自己的名稱進符號表；static 版的 map 與組語版相比只差那兩個名稱從公開行移到 static 行；static 版 `fd2_rle_blit_sprite` 的 fixup 欄位寫的是這兩個 static，關卡（組語版紀錄）通過；同一建置的 map 拿掉 static 行（等於沒有 `option statics`）時，失敗的正好是 fixup 讀到這兩個 static 的函式（`fd2_rle_blit_sprite` 與同檔其他讀它們的組語版），差異都是讀 static 的指令上 fixup 名稱成了「鄰近符號＋位移」；把 static 版 map 的每一行 static 改寫成 C++ 的寫法（宣告）後，符號表、函式表與關卡結果都與原來的 map 相同。
- **原版本體**：每個原版遊戲函式，`OrigBodies.java` 的入口、最低與最高位址與 `get_function_by_address` 相同，區段由低到高不重疊；不存在的名稱回報錯誤。原版有本體多段的函式，也有入口不是最低位址的函式；每個這樣的函式拿原版對自己走訪，所有區段的每個 byte 都走到、沒有任何差異；重建版那邊改用最低到最高的單一範圍時，報出的走不到 bytes 正好是區段之間的空隙（位移從入口算）；入口不是最低位址的函式，把最低那個 byte 改掉，報出的序列差異位移是負的；正式建置把這些函式與判斷者名單的 `asm` 列一起跑完整關卡，每個都有走訪，原版那邊報出的走不到 bytes 都在它的本體區段內，判斷者名單的組語版照樣通過。
- **控制流**（手工排的小映像，跟在結束指令之後的 bytes 兩邊不同）：`INT3`、`HLT`、`UD2`、遠跳躍之後不比對，`CD 03` 照常往下比；呼叫名單上的函式之後不比對，呼叫名單外的函式則照常比對。用測試名單 `testdata/noreturn_crt.tsv`，原版每個「單一區段本體以呼叫名單上函式結尾」的函式（例如 `_exit`），重建側改掉 `CALL` 之後那個 byte 時對自己走訪沒有差異，不給名單時就在那個 byte 不同。跳回入口：原版跳回自己入口、重建版入口是尾段合併的 `JMP` 時只有那一筆合併；原版落進另一個函式入口再跳回、重建版放在自己範圍內時沒有差異。尾呼叫：兩邊跳到同名函式入口通過，名稱不同時即使程式碼相同也在 `JMP` 上失敗；一邊尾呼叫、另一邊跳回自己範圍內的相同程式碼通過。
- **原版那一邊的尾段合併**：合併版當原版、組語版當重建版走訪試做的每個函式，沒有序列差異，版面差異正好是合併版的紀錄換到 `orig` 一側加上組語版的紀錄；原版 `fd2_play_palette_fade_to_black` 對一個由原版做出、把迴圈放回自己範圍內的重建側（`JMP` 的位置改放條件判斷與其後到 `RET`，接著迴圈本體，再一個 `JMP` 跳回條件判斷），兩邊各一筆合併、沒有其他差異，改掉搬過去的迴圈本體一個 byte 就是序列不同。把走訪中原版一邊的合併分支拿掉時，這兩個測試都失敗。
- **點名**：判斷者名單在正式建置上沒有問題；每個被合併成 `PUSH imm; JMP` 的開頭都跳到 `CALL __CHK`；拿掉 `not_asm` 列、把有探測的函式列成 `asm` 或 `not_asm`、列不存在的函式，分別得到 `UNLISTED`、`COMPILED-C`、`STALE`、`MISSING`；正式建置的組語版都改列 `not_asm`、沒有要走訪的函式時，Ghidra 連不上也照樣判定，有要走訪的 `asm` 函式時則無法判定。不會返回名單列 map 沒有的函式得到 `NORETURN-MISSING`；關卡把名單交給走訪：把一個開頭 `PUSH imm` 兩邊相同的 C 遊戲函式列成 `asm`、名單列 `__CHK` 時，走訪在 `CALL __CHK` 結束（2 對、1 個不會返回的呼叫），沒有名單時繼續往下。
- **例外紀錄案例**：組語版沒有紀錄時正好點出兩個走不到的 `RET`、加紀錄後通過、位移錯 1 時同時報未記錄與過期、多一筆不存在的紀錄報過期；合併版沒有紀錄時點出合併 `JMP` 與 `RET`、用合併版紀錄通過、用組語版紀錄時合併 `JMP` 未記錄且 `+45` 的 `RET` 過期、合併紀錄位移錯 1 失敗；C 版 17 個函式全部 `COMPILED-C` 且全部序列不同。
- **注入錯誤**（patch 組語版建置的複本）：rel8 位移、截斷、全域引用指錯符號、fixup 錯位、尾端多一條（不給 `.obj` 時：下一個函式的入口因此晚一條指令，它是走訪的組語版時也失敗，是 C 遊戲函式時入口不再是探測而被點名，各模組最後一個組語版另外多報尾端的 bytes；給 `.obj` 時挪過的符號與 `.obj` 推出的段結尾矛盾，無法判定）、reg,reg 只翻方向位元、前綴順序互換（capstone 文字相同）、自造的尾段合併 `JMP`，全部失敗且位置正確；組語版全部 reg,reg 指令換成另一種方向位元編碼（目前 146 條）與未修改的對照組都通過；合併版的共用尾段改一個 byte（有合併紀錄仍失敗，兩個函式都失敗）、有紀錄的 `JMP` 跳到程式碼不同的地方（仍失敗）。
- **建置接線**：正式建置與 replay 建置通過關卡，正式建置走訪的正好是判斷者名單的 `asm` 列；名單錯誤時建置回傳失敗；replay 建置（`-DFD2_REPLAY`、連結 harness）編組語版時 17 個函式全部通過；試做建置若跑正式名單，它另外包裝的函式會被點名（所以它們關掉關卡）。
