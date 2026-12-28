# tests/asm_align/_index.md

判斷者：agent
commit：6ed2eb56c

## L3-3 1:76431104ed97

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 關卡在正式建置與 replay 建置連結成功後讀三份檔 | repo tools/fd2_build/build_fd2.py:420-428；repo tools/fd2_play/build_replay.py:244-254；repo tools/asm_align/asm_align.py:786-788 | 修改 | 原寫「每次建置都讀」；`--no-gate`、涵蓋率版、C 版與 src 複本的建置不跑關卡，改寫明是哪兩種建置，不跑的建置連到工具的文件 |
| 內容是判斷者的決定，工具不新增或修改 | repo tools/asm_align/asm_align.py:780-851 | 保留 | 工具只寫報告 `gate.txt` |
| UTF-8、TAB 分隔；`#` 行與空行忽略；第一個其他行是表頭 | repo tools/asm_align/asm_align.py:626-645 | 保留 | |
| 任何一列不合格式，整份拒絕、建置失敗 | repo tools/asm_align/asm_align.py:679-680,704-705,722-723,866-870；run 以理由空白的不會返回名單執行 `asm_align.py --noreturn`，回報 rejected、exit 2 | 保留 | |

## L5-9 5:1ce3a0b94d0f

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 函式名單的兩種函式 | repo tools/asm_align/asm_align.py:750-767 | 保留 | |
| 另有四個工具由 `asm` 列得知哪些函式有組語版 | repo tools/func_io/func_io.py:680-692；repo tools/rewrite_run/plan.py:181-187；repo tools/compiler_id/noprobe.py:455-464；repo tools/src_ghidra_refine/proto_asmalign_build.py:358-362 | 修改 | 原來沒有寫還有誰讀這份名單；改名單會影響這些工具，所以補上 |
| 例外紀錄是執行序列相同、版面不同的每一處 | repo tools/asm_align/asm_align.py:515-615,814-817 | 保留 | |
| 逐次呼叫計數也讀 `tailmerge` 列 | repo tools/timing/timing.py:715-741 | 修改 | 原來只寫在後面的條列，檔案表也補上 |
| 不會返回名單使走訪在 `CALL` 結束 | repo tools/asm_align/asm_align.py:591-595 | 保留 | |

## L13-17 4:8c0c6dc18117

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 三個欄位 | repo tools/asm_align/asm_align.py:622 | 保留 | |
| `asm` 是 src/ 預設編譯組語版、要走訪；`not_asm` 是沒有探測、不走訪 | repo tools/asm_align/asm_align.py:621,757-766,796 | 修改 | 原把 `asm` 定義成「整個本體內嵌組語」；名單上的 `fd2_noop_ret_pad` 沒有內嵌組語，改寫成「組語版」並在下面說明例外 |
| `reason` 必填，寫什麼 | repo tools/asm_align/asm_align.py:699-700；run 逐列讀 68 列的理由，每列都寫了檔案與 `#pragma aux` 區段（`fd2_noop_ret_pad` 寫明沒有區段），所列檔案與區段在 src/ 都存在 | 保留 | |
| 同一函式只能出現一次 | repo tools/asm_align/asm_align.py:701-702 | 保留 | |

## L19-19 1:29bcc2e43c6f

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 只有 `asm` 列，沒有 `not_asm` 列 | run 用 `read_functions` 讀名單，68 列全是 `asm`；run 逐列查 src/ 的條件編譯，每個都在沒有定義 `FD2_PORTABLE_C` 的分支 | 保留 | |
| 唯一的例外是 `fd2_noop_ret_pad`，空函式、關掉堆疊探測，編譯成一條 `RET` | src src/util/noop.c:29-39 fd2_noop_ret_pad；run `python tools/asm_align/asm_align.py --exe <FD2.EXE> --map <FD2.MAP>`，這個函式 PASS、只有 1 對指令 | 修改 | 原寫名單全是「預設編譯組語版的函式」，沒有說明這一個沒有內嵌組語 |

## L23-32 9:1248b4aa4acf

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 七個欄位、兩種 `kind`、`side` 兩值 | repo tools/asm_align/asm_align.py:619-620,663-666 | 保留 | |
| `offset` 從該邊入口算、帶正負號小寫十六進位；`length` 十進位 | repo tools/asm_align/asm_align.py:353-354,528,611,667-670 | 保留 | |
| `tailmerge` 的 `detail` 是 `<符號>+<十六進位位移>`，在符號上時只寫符號 | repo tools/asm_align/asm_align.py:178-186,529；repo tools/timing/timing.py:716 | 修改 | 原來沒有寫位移為 0 時不帶 `+0`；寫成 `+0` 會對不上 |
| `unreached` 的 `detail` 是那些 bytes，小寫、不加空格 | repo tools/asm_align/asm_align.py:611-612 | 修改 | 原來沒有寫大小寫與空格；比對是逐字相同 |
| `reason` 必填 | repo tools/asm_align/asm_align.py:673-674 | 保留 | |

## L34-39 6:236c812d62a8

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| `UNRECORDED` 行的六個 TAB 分隔欄位就是前六欄 | repo tools/asm_align/asm_align.py:831-832；run 以少了 `tailmerge` 列的紀錄執行 `asm_align.py --records`，exit 1，那一行是 `UNRECORDED`、六欄、括號說明 | 修改 | 原只寫「前六欄」；整行開頭有 `UNRECORDED`、行末有括號說明，照抄會多出文字，補上界線 |
| 前六欄完全相同的列只能出現一次 | repo tools/asm_align/asm_align.py:675-677 | 修改 | 原來沒有寫這個格式要求 |
| 過期的列使建置失敗 | repo tools/asm_align/asm_align.py:837-841；run 以紀錄中多一列不存在的差異執行，報 `STALE`、exit 1 | 保留 | |
| `tailmerge` 列也供逐次呼叫計數套用，那條 `JMP` 不計入 | repo tools/timing/timing.py:744-780,843-844；repo tools/timing/exceptions.md:29-35 | 保留 | 路徑改成連結 |
| `unreached` 的範圍在模組程式碼段結尾截斷，填充不必記錄 | repo tools/asm_align/_index.md | 改成連結 | 原寫「走訪的範圍到下一個符號為止」；受範圍限制的是走不到 bytes 的檢查，走訪本身會跟著 `JMP` 走到範圍外。範圍的決定方式只留工具文件一份（已對照 `asm_align.py` 的 `walk()` 與 `rebuild_side()`） |
| 寫法範例是試做組語版建置的兩份紀錄 | repo tools/asm_align/testdata/flow_exceptions_asm.tsv；repo tools/asm_align/testdata/flow_exceptions_merge.tsv | 修改 | 原只寫資料夾，那裡還有不會返回名單的範例，改寫出兩個檔名 |

## L43-47 4:10147a341273

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 兩個欄位；`CALL` 目標同名才套用 | repo tools/asm_align/asm_align.py:581-595,623 | 保留 | |
| 要在重建版 map；有走訪時也要是原版的函式，否則 `NORETURN-MISSING` | repo tools/asm_align/asm_align.py:793-803；run 以列了不存在函式的名單執行，兩種 `NORETURN-MISSING` 都出現、exit 1 | 保留 | |
| 理由的例子：以 `MOV AH,4Ch; INT 21h` 結束、沒有 `RET` | ghidra 0x3CB91 __exit；ghidra 0x3CBB6-0x3CBC0 | 保留 | `__exit` 跳到 0x3CBB6 的 `PUSH EAX`，接著 `CALL __FiniRtns`、`POP EAX`、`MOV AH,4Ch`、`INT 21h` |
| 列錯會漏比 `CALL` 之後；不取 Ghidra 的屬性 | repo tools/asm_align/asm_align.py:591-595,709-724 | 保留 | |
| 同一函式只能出現一次 | repo tools/asm_align/asm_align.py:719-720 | 保留 | |
| 沒有組語版呼叫不會返回的函式，名單是空的 | repo tests/asm_align/noreturn.tsv；run 逐條解碼 68 個函式的原版本體：直接 `CALL` 的目標全是名單上的函式，間接 `CALL` 只有 `fd2_ani_decoder_decode_frame_bytes` 經分派表呼叫區塊處理函式，68 個本體都有 `RET` | 保留 | |
| 範例檔 | repo tools/asm_align/testdata/noreturn_crt.tsv | 保留 | |
