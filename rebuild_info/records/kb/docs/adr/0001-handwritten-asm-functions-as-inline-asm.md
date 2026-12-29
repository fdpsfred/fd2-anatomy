# docs/adr/0001-handwritten-asm-functions-as-inline-asm.md

判斷者：agent
commit：0ebf56284

## L3-3 1:ea0680aac8f4

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 可攜 C 的指令數是原版的數倍，影響重繪、走路、按鍵與片頭 | repo rebuild_info/equivalence/rules.md:134-141；repo .scratch/src-ghidra-refine/issues/19-handwritten-asm-timing-alignment.md | 保留 | 決定仍成立 |
| 每個手寫組語函式兩份實作，預設是 `#pragma aux`，加 `FD2_PORTABLE_C` 才編譯 C 版 | repo tests/asm_align/functions.tsv；src src/battle/battle.c:77-105 fd2_advance_rng_state；run 列出 functions.tsv 的 68 個 `asm` 列，每一列都是 `#ifdef FD2_PORTABLE_C` 的 `#else` 分支 | 保留 | 唯一不是 `#pragma aux` 的 `fd2_noop_ret_pad` 在加註寫明 |
| 組語版以逐條比對與逐次計數驗收，C 版以輸入輸出差分驗證 | repo rebuild_info/verification.md；repo tools/asm_align/_index.md；repo tools/timing/exceptions.md；repo tools/func_io/_index.md | 保留 |  |

## L7-10 4:60100ea32136

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 兩個編譯器從可攜 C 都產不出逐像素迴圈的 `LODSB`／`STOSB`／`LOOP` | run `python tools/src_ghidra_refine/proto_asmalign_probe.py`，exit 0：`pal_c`、`save_c`（C 版）的列表沒有 `lodsb`、`stosb`、`loop`；repo rebuild_info/equivalence/rules.md:84；repo rebuild_info/original_compiler.md | 保留 |  |
| `memset`／`memcpy` 展開的條件與指令 | run `python tools/src_ghidra_refine/proto_asmalign_probe.py`，exit 0：`mem_prag`、`mem_oip` 兩個都展開，`mem_oi`、`mem_ox` 只有 `memcpy` 展開，展開後是 `F2 66 AB`、`ADC ECX,ECX`、`F2 AA` 與 `F2 A5`、`F2 A4`，前後有 `PUSH EDI`／`POP EDI` | 保留 |  |
| 9.5 系列四個版本都沒有組譯器 | ext Watcom 9.5、9.5a、9.5b、9.5c 的安裝資料夾：檔名含 asm 的只有反組譯器 WDISASM、它的附屬檔與 `.ASM` 原始碼 | 保留 |  |
| 腳本產生 aux 沒有實證，手寫可行 | repo .scratch/src-ghidra-refine/issues/21-long-asm-body-encoding.md；repo tests/asm_align/functions.tsv | 保留 |  |

## L14-17 4:bbe297c1f36b

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 範圍由判斷者逐一讀 asm 確認 | repo rebuild_info/original_compiler.md；repo tests/asm_align/functions.tsv | 保留 |  |
| reg,reg 的編碼不同，只差方向位元 | run `python tools/src_ghidra_refine/proto_asmalign_probe.py`，exit 0：WDISASM 列出內嵌組譯器把 `mov ebp,esp` 編成 `89 E5`；ghidra 0x4DDD7 fd2_tile_blit_24x24_solid_color；run auxsyntax 的 solid 案例，原版在這裡是 `8B EC`；repo tools/asm_align/rules.md | 保留 |  |
| 被 C 呼叫的函式宣告 `modify [eax ebx ecx edx]`，EBP 不能列；只列 `[ebx]` 時編譯器保存 ECX／EDX | run `python tools/src_ghidra_refine/proto_asmalign_probe.py`，exit 0：`chkmodb` 的函式多出 `PUSH ECX`／`PUSH EDX`，`chkmoda` 沒有；repo rebuild_info/original_compiler.md:461-502；repo rebuild_info/equivalence/rules.md:97-108；src src/include/gfx.h:689-694 | 保留 |  |
| ANI 解碼共用 ESI 游標，整組改寫 | src src/anim/anidec.c:6-7,175-180；ghidra 0x36CAF-0x36CB2 fd2_ani_decoder_decode_frame_bytes；repo rebuild_info/equivalence/rules.md:119 | 保留 |  |

## L18-22 5:30e57d166c88

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 三支量測腳本 | repo tools/src_ghidra_refine/proto_asmalign_probe.py；repo tools/src_ghidra_refine/proto_asmalign_tailmerge_probe.py；repo tools/src_ghidra_refine/proto_asmalign_auxsyntax_probe.py | 保留 | 三支都還在，而且能執行 |
| L 的算法與上限 127 | run `python tools/src_ghidra_refine/proto_asmalign_auxsyntax_probe.py --orig 0x4DDD7:127 --limits 1 --range 119:124` 與 `--limits 2 --range 113:118`，都 exit 0：一個 fixup 時 121 byte 正常、122 byte 變成空的、123 byte 起報 E447，指令含 0xFF byte 時各早 1 byte，兩個 fixup 時上限再少 6 | 保留 |  |
| 沒有 fixup 時 128 是空的、129 個 `NOP` 剩 1 byte、255 個時編譯器當掉 | run `python tools/src_ghidra_refine/proto_asmalign_probe.py`，exit 0：`nop127` 的碼長 138、`nop128` 11、`nop129` 12，`nop255` 是 Page fault | 保留 |  |
| 標籤與 `db` 不能寫在同一個字串；往前的條件跳躍一律是短跳 | run `python tools/src_ghidra_refine/proto_asmalign_auxsyntax_probe.py --orig 0x4DDD7:127 --limits 1 --range 119:124` 與 `--limits 2 --range 113:118`，都 exit 0：`clabdb` 報 E605；run `python tools/src_ghidra_refine/proto_asmalign_probe.py`，exit 0：`nj1`～`nj3` 報 Jump out of range | 保留 |  |
| 跨段與 rel32 的跳躍以 `db` 寫 | repo rebuild_info/src_conventions.md；src src/util/pathfnd.c:530,534 | 保留 |  |
| aux 字串呼叫的函式要先定義，否則報 E229 | repo tools/compiler_id/micro/auxlate.c；repo tools/compiler_id/micro/auxearly.c；repo rebuild_info/src_conventions.md | 保留 |  |
| 註解的位置；`//` 加反斜線吃掉後面整段；`;` 編不過 | run `python tools/src_ghidra_refine/proto_asmalign_auxsyntax_probe.py --orig 0x4DDD7:127 --limits 1 --range 119:124` 與 `--limits 2 --range 113:118`，都 exit 0：`cinl`、`cown`、`cspan`、`clabown` 與無註解相同，`cafterbs`、`cownnb` 編不過，`ccppb` 編過但只剩 4 byte，`csemi` 等七個案例報 E605 | 保留 |  |

## L23-25 3:de72df16ca6c

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 尾段合併的條件是至少 6 byte、在最後一個 fixup 或區段邊界之後 | run `python tools/src_ghidra_refine/proto_asmalign_tailmerge_probe.py`，exit 0：`fix05`、`burst05` 不合併，`fix06`、`burst06` 起合併，fixup 之後不完全相同的 `fixl08`、結尾的 `RET` 寫在 aux 中而編譯器沒有補的 `abort08` 不合併 | 保留 |  |
| 沒有只關掉它的選項 | run `python tools/src_ghidra_refine/proto_asmalign_tailmerge_probe.py`，exit 0：`-ou`、`-oc`、`-os`、`-ol`、`-or`、`-oa`、`-oi`、`-ox` 都照樣合併，只有改變整個最佳化的 `-od`、`-ot` 不合併 | 保留 |  |
| src/ 不為此改檔案組織 | repo tests/asm_align/flow_exceptions.tsv | 保留 |  |
| 關卡的判定、例外紀錄與計數的關係 | repo tools/asm_align/rules.md；repo tests/asm_align/_index.md；repo tools/timing/exceptions.md；repo tools/fd2_build/build_fd2.py | 保留 |  |
| 兩份共用英文標頭，改動要重跑兩份的驗證 | repo rebuild_info/src_conventions.md；repo rebuild_info/verification.md | 保留 |  |

## L29-29 1:1156eed84778

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| `fd2_noop_ret_pad` 是空函式 | src src/util/noop.c:30-37 fd2_noop_ret_pad；ghidra 0x4E915 fd2_noop_ret_pad；repo tests/asm_align/_index.md | 修改 | 新增加註 |
