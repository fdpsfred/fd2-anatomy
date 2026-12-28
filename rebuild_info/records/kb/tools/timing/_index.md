# tools/timing/_index.md

判斷者：agent
commit：7c71ae04d

## L3-3 1:07cd07d27f4e

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 同一組驅動呼叫從兩邊各自的快照執行，每次被追蹤的呼叫都記下指紋與計數 | repo tools/timing/timing.py:814-918,1020-1057；repo tools/timing/CallCount.java:9-55 | 保留 | |
| 同一函式、同一指紋的指令數與字串重複次數必須相等 | repo tools/timing/timing.py:993-1017；run `python tools/timing/timing.py count tests/timing/advance_rng_state.md --sides orig,rebuild`，印出 OK、exit 0；run `python tools/timing/timing.py count tests/timing/blit_animated_tile_at_pos.md --sides orig,rebuild`，30 章兩種狀態兩邊各 11560 次呼叫，10430 個共同指紋全部相等，exit 0 | 保留 | |
| 只有判斷者記錄過的一條指令差別可以排除 | repo tools/timing/timing.py:838-844；repo tools/timing/exceptions.md | 修改 | 原來寫必須等於原版而沒有提例外，與同一份文件表中的 `exceptions.md` 不一致 |
| 要做哪些函式與指紋由判斷者決定，關卡在 `verification.md` | repo rebuild_info/verification.md:370-426；repo tests/timing/_index.md | 保留 | 路徑改成連結 |

## L7-14 8:fed359c046bc

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 計數規格的語法在 `spec.md` | repo tools/timing/spec.md | 保留 | 改成連結 |
| 三種容許的差別在 `exceptions.md` | repo tools/timing/exceptions.md | 保留 | 改成連結 |
| 結果、不通過的處理、畫格迴圈證據在 `output.md` | repo tools/timing/output.md | 保留 | 改成連結 |
| 計時快照、選邊、快照被拒絕在 `snapshots.md` | repo tools/timing/snapshots.md | 保留 | 改成連結 |
| 規格的內容要求、樣板與清單在 `tests/timing/_index.md` | repo tests/timing/_index.md | 保留 | 改成連結 |
| 補拍快照看 `tools/state_snap/_index.md` | repo tools/state_snap/_index.md | 保留 | 改成連結 |

## L18-22 5:2605b234d087

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| `snap` 的旗標與預設值 | repo tools/timing/timing.py:1168-1172；run `python tools/timing/timing.py snap -h`；run `python tools/timing/timing.py snap --chapters 1,2`，兩邊各兩章都拍成，exit 0；run `python tools/timing/timing.py snap --sides orig,rebuild --chapters 1-30`，60 份都拍成，exit 0 | 保留 | |
| `count` 的旗標 | repo tools/timing/timing.py:1173-1178；run `python tools/timing/timing.py count -h`；run `python tools/timing/timing.py count tests/timing/save_crypt_buffer.md --sides orig,rebuild`，60 次呼叫的計數全部相等，exit 0 | 保留 | |
| `loops` 可以給好幾個函式 | repo tools/timing/timing.py:1179-1180；run `python tools/timing/timing.py loops fd2_wait_for_input_with_idle`，列出 1 個畫格迴圈，exit 0 | 保留 | |

## L24-27 4:b04bbf900fdb

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 三個指令各做什麼，`snap` 與 `count` 的結束碼 | repo tools/timing/timing.py:101-146,171-196,1181-1213 | 修改 | 原來只寫 `count` 的結束碼，也沒有說三個指令各做什麼 |
| 章的寫法、`--jobs`、預設值、`--both` | repo tools/emu/emu.py:141-149；repo tools/timing/timing.py:182-183,981-990,1168-1178,1187-1198 | 修改 | 新增；指令區塊中的值有的是預設值、有的只是例子，原來分不出來 |
| `count` 用快照目錄中的 EXE 與 map，改了 src/ 要重新 `snap` | repo tools/timing/timing.py:129-158,473；repo tools/emu/battlesnap.py:125-142 | 保留 | |
| 只用補拍快照的規格也要先 `snap` 一次 | repo tools/timing/timing.py:149-158,455-472,1028-1029 | 保留 | |
| 三個指令都需要 Ghidra 與 `capstone` | repo tools/timing/timing.py:51,161-176,981-990,1136-1148；repo tools/emu/emu.py:112-136 | 修改 | 原來只寫 `count` 需要 Ghidra；`snap` 要從 Ghidra 取原版的符號，`loops` 執行 Ghidra script |
| `snap` 另外需要 DOSBox-X、Watcom 與 LLVM | repo tools/timing/timing.py:101-114；repo tools/wgd/keyinj.py:115-150；repo tools/emu/battlesnap.py:173-214 | 修改 | 新增；原來只有測試一節寫了需要的環境 |

## L31-36 6:a1e8b2fae8f8

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| `timing.py` 的內容，另外兩個工具也使用它 | repo tools/timing/timing.py:1-37；repo tools/func_io/func_io.py:57；repo tools/state_snap/state_snap.py:365,390,409；repo tools/state_snap/reach.py:36 | 保留 | |
| 兩支 Ghidra script 只讀，格式寫在開頭 | repo tools/timing/CallCount.java:1-55；repo tools/timing/FrameLoops.java:1-36；run 在兩個檔中搜尋開始 transaction 與建立、修改程式內容的呼叫，沒有 | 保留 | |
| 檔案清單與資料夾現況相同 | run `git ls-files tools/timing`，9 個檔：這四個、上表的四份說明與本文件 | 保留 | |

## L40-47 6:d3012c201871

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 測試的指令與需要的環境 | repo tools/timing/test_timing.py:1-22,1196-1197；run `python tools/timing/test_timing.py`，45 項全部通過，exit 0 | 保留 | |
| 每次先清空、建置兩種版本並拍好需要的章，只跑一個類別也一樣 | repo tools/timing/test_timing.py:56-87,103-127,991-997 | 修改 | 原來把可攜 C 版也列為每次都建置，它只在 `test_portable_c_differs` 中建置；補上只跑一個類別也一樣，因為準備工作在整個模組開始時就做 |
| 全部約 2 小時 10 分；同時有其他工作時更久，實測過 3 小時 49 分 | commit 6d02879bd；run `python tools/timing/test_timing.py`，13720 秒，當時同時有很多其他工作在跑 | 修改 | 原來只寫 2 小時 10 分；補上同時有其他工作時的實測 |
| 不能同時跑兩份，第二份報錯結束；與另外兩支測試共用建置目錄，一次只有一支使用，其他的等它結束 | repo tools/src_ghidra_refine/proto_asmalign_build.py:56-84；repo tools/timing/test_timing.py:103-118；repo tools/func_io/test_func_io.py:69-71；repo tools/asm_align/test_asm_align.py:118-121；run `test_proto_asmalign_build.py`，3 項通過：占用時另一個行程的建置會等待，占用者結束後才開始，三支測試都在清空自己的資料夾之前先占用 | 修改 | 原寫也不能與另外兩支同時跑；現在由建置目錄的鎖排隊 |
| 從補拍快照出發的規格不在這裡執行 | repo tools/timing/test_timing.py:54-57,714-740；repo tests/timing/dialog_pixel_blits.md:24 | 修改 | 新增；測試通過不代表這種規格跑過 |

## 刪除

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| `tests/timing/` 的規格沒有列在它的表中時測試失敗 | repo tools/timing/test_timing.py:300-307；repo tests/timing/_index.md | 刪除 | 與 `tests/timing/_index.md` 重複，新增規格的人讀的是那一份 |
