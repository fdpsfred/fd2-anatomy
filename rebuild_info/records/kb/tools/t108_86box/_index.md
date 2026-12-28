# tools/t108_86box/_index.md

判斷者：agent
commit：dcd57424f

## L3-3 1:18a8a118dfa0

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 工具的用途 | repo tools/t108_86box/check.c:1-9；repo tools/t108_86box/build.py:1-8 | 修改 | 原寫「產生白光柱特效當機的檢查檔」；特效的名稱改成與正本相同的「圓形亮光特效」 |
| 當機的說明見 F 類 | repo rebuild_info/build_test/playtest_bugs.md | 改成連結 | 原來只寫路徑，不能點 |
| 輸出到 workspace/t108_86box/ | repo tools/t108_86box/build.py:21-22,117 | 保留 | |

## L5-11 7:a317d2871055

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| build.py 產生全部輸出，約一分鐘 | repo tools/t108_86box/build.py:103-118；run 沒有重跑 `python tools/t108_86box/build.py`：輸出是交給使用者在 86Box 上執行的檔案，不能覆蓋。改看現有輸出的時間，從建立資料夾到 CHECKB.EXE 完成是 56 秒，五個輸出檔都在。之後 build.py 只改過一行註解（commit c72fc2a82） | 保留 | |
| build.py 需要 DOSBox-X、Watcom 與 git 歷史，原始碼取自 395221d7c | repo tools/t108_86box/build.py:23,44,54,92,108-109；commit 395221d7c；commit 15d32073d | 修改 | 原來只在測試那一列寫需要 DOSBox-X 與 Watcom；沒有這個 commit 時 `git archive` 會失敗，所以補上 |
| ftst_fault.py 比較的內容與需要的套件 | repo tools/t108_86box/ftst_fault.py:14-16,68-76,98-119；run `python tools/t108_86box/ftst_fault.py`，exit 0，約 5 秒：三個執行檔各 40007 列都與算式相同，最小 2。`FTST` 錯誤時原版 34，GAMEA 與 GAMEB 都是 0 | 修改 | 原來只寫比較 `FTST` 結果錯誤時的 count；腳本也檢查正確時的長度，並補上需要的套件 |
| check.c 印出並附加到 CHECK.TXT | repo tools/t108_86box/check.c:49-60,140-170 | 修改 | 原來三個 .c 寫在同一列，都說「結果寫進 CHECK.TXT」；寫檔的只有 check.c |
| check_i.c 經過 `IF@DSQRT`，check_n.c 呼叫具名的 `sqrt` | repo tools/t108_86box/check_i.c:1-2；repo tools/t108_86box/check_n.c:1-3；run 反組譯現有的 CHECKA.EXE 與 CHECKB.EXE：`t_intrinsic` 呼叫 `IF@DSQRT` 的位址，`t_named` 呼叫 `sqrt` | 修改 | 原來沒有說明兩個檔的差別 |
| test_build.py 是兩支腳本的測試，會重新執行 build.py | repo tools/t108_86box/test_build.py:24-28,30-71 | 修改 | 補上會覆蓋輸出；需要 DOSBox-X 與 Watcom 改寫在 build.py 那一列 |

## L13-17 5:970212ef6033

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 三個指令 | repo tools/t108_86box/build.py:7,121-122；repo tools/t108_86box/ftst_fault.py:6,122-123；repo tools/t108_86box/test_build.py:2,74-75；run `python tools/t108_86box/ftst_fault.py`，exit 0。另外兩個會覆蓋使用者還要用的輸出，沒有重跑 | 修改 | 原來沒有列出指令 |

## L21-30 8:a12eef01b1b0

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| A 沒有連結 387 模擬器，B 有 | repo tools/t108_86box/build.py:24；run 查現有的 GAMEA.MAP 與 GAMEB.MAP：只有 B 有 `__init_387_emulator` 與 `__sys_init_387_emulator` | 保留 | |
| CHECKA.EXE、CHECKB.EXE 是檢查程式 | repo tools/t108_86box/build.py:65-100 | 保留 | |
| RUN.BAT 先刪 CHECK.TXT 再依序執行兩個 | repo tools/t108_86box/build.py:115-116；run 讀現有的 RUN.BAT，三行與程式寫出的相同 | 保留 | |
| GAMEA.EXE、GAMEB.EXE 畫圓時呼叫 `IF@DSQRT` | repo tools/t108_86box/build.py:40-62；run 反組譯兩個檔的 `fd2_render_circle_anim_row`：呼叫的位址在各自的 map 中是 `IF@DSQRT`（與 `IF@SQRT` 同址） | 保留 | |
| 在有 DOS4GW.EXE 的遊戲資料夾執行，遊戲還會讀資料檔 | repo tools/t108_86box/test_build.py:45-49；run 讀 GAMEA.EXE 與 CHECKB.EXE 開頭的 DOS 載入程式，其中有 `DOS4GPATH`、`dos4gw.exe` 字串；src src/include/rsrc.h:220-223 | 修改 | 原來只寫要與 DOS4GW.EXE 放在同一個資料夾；兩個 GAME 檔是完整的遊戲，還需要資料檔 |
| 第一個當掉時單獨執行 CHECKB.EXE | repo tools/t108_86box/build.py:115-116；repo tools/t108_86box/check.c:58 | 修改 | 新增；重新執行 RUN.BAT 會刪掉當機前的結果，而檢查程式是附加寫入 |

## L34-39 6:43e56ff70f54

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 每一項先以 1.0、再以無限大測試；正確的浮點單元都不會錯 | repo tools/t108_86box/check.c:25-27,68-93,114-137,159-167；run 讀現有的 CHECK.TXT（DOSBox-X 執行的結果）：A、B 的每一項 `wrong` 都是 0 | 修改 | 原寫「每一項」；浮點狀態與 self-check 兩行不分這兩種，改成列出三種項目 |
| `wrong` 不是 0、狀態 4500 表示有缺陷 | repo tools/t108_86box/check.c:30-35,68-78；ext https://raw.githubusercontent.com/86Box/86Box/v6.0/src/codegen_new/codegen_backend_arm64_uops.c 的 `codegen_FTST` 以暫存用的暫存器減自己當 0，比較結果是無法比較時設 C0、C2、C3；ext https://github.com/86Box/86Box/commit/c2d835ede6e5f40591f87362728373eb50d8a8b9 改成 XOR | 修改 | 原來把「接近 20000」當成判斷條件；只要有錯而且狀態是 4500 就成立 |
| `wrong` 預期接近 20000 | infer 檢查的指令把無限大存回記憶體時，`codegen_MEM_STORE_DOUBLE` 會把它放進 `FTST` 使用的暫存器。中間的記憶體存取也可能改掉它，而且沒有在 86Box 上量過 | 修改 | 標明是推論 |
| `IF@DSQRT` 有錯而具名的沒有：只影響修正前的重建版 | ghidra 0x3C6FC sqrt；ghidra 0x21A5E fd2_render_circle_anim_row；ghidra 0x3C736；ghidra 0x3C738；run 查現在重建版的 map：`IF@DSQRT` 與 `__@DSQRT` 都標記為沒有引用，`sqrt` 有 | 修改 | 補上理由：原版與現在的重建版都呼叫具名的 `sqrt`，它以整數指令判斷正負，不執行 `FTST` |
| `sqrt IF@D` 是 0 不代表沒有缺陷 | repo tools/t108_86box/check.c:80-90；ext https://raw.githubusercontent.com/86Box/86Box/v6.0/src/codegen_new/codegen_backend_arm64_defs.h 中 `REG_V_TEMP` 就是 V0，其他浮點操作與函式呼叫也會改寫它 | 保留 | |
| A 與 B 相同表示與模擬器無關 | repo tools/t108_86box/build.py:24,40-62,65-100 | 保留 | |
| 停在 `next:` 是畫圓函式當掉 | repo tools/t108_86box/check.c:58-59,165-168 | 保留 | |
