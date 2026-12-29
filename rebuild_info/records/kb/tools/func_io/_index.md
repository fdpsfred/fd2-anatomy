# tools/func_io/_index.md

判斷者：agent
commit：0a9b8b1ec

## L3-3 1:57890af8868b

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 手寫組語函式的可攜 C 版指令數與原版不同，改比可觀察的結果 | repo docs/adr/0001-handwritten-asm-functions-as-inline-asm.md；repo tools/func_io/func_io.py:2-10；run `python tools/func_io/func_io.py run tests/func_io/battle_frame_blits.md --sides orig,c`，96 個案例結果全部相同，三個函式的步數都比原版多 | 保留 | ADR 0001 改成連結 |
| 同一份真實輸入放進兩邊相同位址的緩衝區 | repo tools/func_io/func_io.py:15-21,308-310 | 保留 | |
| 兩邊各執行每個案例的呼叫（一次或多次），逐案比對 | repo tools/func_io/func_io.py:193-223,740-795；repo tools/func_io/FuncIo.java:3-8 | 修改 | 原寫「各呼叫一次」；一個案例可以有好幾個 `call` 或 `ani`。標題的「單一函式呼叫」跟著改成「函式呼叫」 |
| 指令數只印不比 | repo tools/func_io/func_io.py:802-817 | 保留 | |
| 指標、複製長度、回傳值的比法由判斷者寫在規格 | repo tools/func_io/func_io.py:154-192；repo tests/func_io/_index.md | 保留 | |
| 關卡的規定在 `verification.md` | repo rebuild_info/verification.md:177,363-373 | 保留 | 改成連結 |

## L7-14 8:9d074b376e7f

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 規格語法在 `spec.md` | repo tools/func_io/spec.md | 保留 | 改成連結 |
| 比對欄位、不通過的處理與輸出的檔案在 `compare.md` | repo tools/func_io/compare.md | 修改 | 補上輸出的檔案也寫在那裡；`run` 的輸出位置原來沒有指引 |
| 規格的內容要求、樣板與現有的規格在 `tests/func_io/_index.md` | repo tests/func_io/_index.md | 保留 | 改成連結 |
| 選邊、快照的內容與檢查在 `snapshots.md` | repo tools/timing/snapshots.md | 保留 | 改成連結 |
| 補拍快照看 `tools/state_snap/_index.md` | repo tools/state_snap/_index.md；repo tools/timing/timing.py:452-463 | 修改 | 新增；從補拍快照出發的規格要先用這個工具拍，原來沒有指引 |
| 原版的快照與輸出何時重新產生在 `original_cache.md` | repo tools/emu/original_cache.md | 保留 | 改成連結 |

## L18-29 10:570de7b700cc

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| `snap` 的旗標與預設值 | repo tools/func_io/func_io.py:820-827；run `python tools/func_io/func_io.py snap -h`；run `python tools/func_io/func_io.py snap --sides orig,c --chapters 1,2`，exit 0 | 保留 | |
| `run` 的旗標與預設值；驗收 C 版時兩個指令都要寫 `--sides orig,c` | repo tools/func_io/func_io.py:828-832；run `python tools/func_io/func_io.py run -h`；run `python tools/func_io/func_io.py run tests/func_io/clear_keyboard_buffer.md --sides orig,c`，exit 0，3 個案例相同 | 修改 | 指令列中 `snap` 寫的是預設值，`run` 卻寫驗收 C 版的值，改成兩行都寫預設值；原來只說 `run` 要寫 `orig,c`，而 `snap` 不寫就沒有 `c` 邊的快照 |
| 可攜 C 版是 `c` 邊，組語版是 `rebuild` 邊 | repo tools/timing/timing.py:102-115；repo tools/timing/snapshots.md:17-23 | 保留 | |
| `snap` 拍的是計時快照，存在自己的資料夾 | repo tools/func_io/func_io.py:62-63,836-838；repo tools/timing/timing.py:162-192 | 保留 | |
| `--chapters` 的寫法與 `--jobs` 的意思 | repo tools/emu/emu.py:141-149；repo tools/timing/timing.py:177-178 | 修改 | 原來沒有說明，補上 |
| `run` 的第一邊必須是 `orig`，另外命名的邊只寫名稱 | repo tools/func_io/func_io.py:748-749,840-843；repo tools/timing/timing.py:142-149 | 保留 | |
| 改了 src/ 要重新 `snap`；只用補拍快照的規格也要先 `snap` 一次 | repo tools/timing/timing.py:122-149,452-468；repo tools/func_io/func_io.py:755-758 | 修改 | 補上原因：`run` 只核對快照與保存的那份 EXE 相同，不會檢查 src/ |
| `--both` 原版也執行，不讀也不寫快取 | repo tools/emu/origout.py:89-99；repo tools/timing/timing.py:983-991 | 保留 | |
| 兩個指令都以結束碼 0 為通過，都需要 Ghidra | repo tools/func_io/func_io.py:834-846；repo tools/timing/timing.py:152-167；repo tools/emu/emu.py:128-136 | 修改 | 原來只寫 `run` 的結束碼 |
| `snap` 另需 DOSBox-X、LLVM，建置時還需要 Watcom；需要 `capstone` | repo tools/wgd/keyinj.py:115-150；repo tools/timing/timing.py:52,102-115；run 匯入 `func_io` 模組後列出已載入的外部套件，工具用到的只有 `capstone` | 修改 | 新增；原來只有測試一節寫了需要的環境 |

## L33-37 5:85f71009e031

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| `func_io.py`、`FuncIo.java`、`test_func_io.py` 的用途 | repo tools/func_io/func_io.py:1-41；repo tools/func_io/FuncIo.java:1-48；repo tools/func_io/test_func_io.py:1-21 | 保留 | |
| 檔案清單與資料夾現況相同 | run `git ls-files tools/func_io`，6 個檔：這三個、`spec.md`、`compare.md`（在「要做某件事時讀哪一份」）與本文件 | 保留 | |

## L41-48 6:3d4a6c2a1fd0

commit：ff7ee21ca

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 測試的指令與需要的環境 | repo tools/func_io/test_func_io.py:1-23,1005-1006；run `python tools/func_io/test_func_io.py`，35 項全部通過，exit 0（這次之後 `func_io.py` 與它引用的工具又改過，整支沒有再重跑，改到的測試各自跑過） | 保留 | |
| 每次先清空、建置三個版本並拍好各章，只跑一個類別也一樣 | repo tools/func_io/test_func_io.py:56-82；run 同上，拍了第 1、2、8、10、27 章各四邊，原版取自快取 | 修改 | 補上只跑一個類別也一樣，因為準備工作在整個模組開始時就做 |
| 全部約 1.5 小時 | run 同上，5293 秒 | 修改 | 原寫約 40 分鐘；規格增加之後實跑是 88 分鐘（同時有其他工作在跑） |
| 與另外兩支測試共用試做組語版的建置目錄，一次只有一支使用，其他的等它結束 | repo tools/src_ghidra_refine/proto_asmalign_build.py；repo tools/timing/test_timing.py；repo tools/func_io/test_func_io.py；repo tools/asm_align/test_asm_align.py；run `test_proto_asmalign_build.py`，3 項通過：占用時另一個行程的建置會等待，占用者結束後才開始，三支測試都在清空自己的資料夾之前先占用 | 修改 | 原寫不能同時跑；現在由建置目錄的鎖排隊，同一支測試的第二份也會等待 |
| 從補拍快照出發的規格不在這裡執行 | repo tools/func_io/test_func_io.py:44-48,819-826；repo tests/func_io/dialog_pixel_blits.md:18 | 修改 | 新增；測試通過不代表這種規格跑過 |
