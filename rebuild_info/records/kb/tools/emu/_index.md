# tools/emu/_index.md

判斷者：agent
commit：9f7671644

## L3-3 1:8f59930690e2

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 兩邊各自的快照、同一份符號化規格、在 Ghidra 的模擬器執行 | repo tools/emu/emu.py:1-52,790-834；repo tools/emu/EmuRun.java:1-12 | 修改 | 原寫「各自的戰場起點快照」；規格也可以用補拍的狀態快照，改寫成「各自的快照」 |
| 比對回傳值、遊戲資料的寫入、替身的呼叫順序與讀到的輸入 | repo tools/emu/emu.py:698-770 | 修改 | 補上替身的呼叫順序，比對程式也比這一項 |
| 要跑哪些函式與關卡的規定在 `verification.md`，規格由判斷者依 asm 寫在 `records/emulation/` | repo rebuild_info/verification.md:328-361；repo rebuild_info/records/emulation/_index.md；repo rebuild_info/records/_index.md:477 | 修改 | 原把「哪些函式要做」也指到 `records/emulation/`；要跑哪些函式由函式層級判斷的「計算類函式」與關卡第 4 項決定，`records/emulation/` 只放規格 |

## L7-13 7:c9b53c8fae7d

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 三份同資料夾文件各講什麼 | repo tools/emu/spec.md；repo tools/emu/compare.md；repo tools/emu/original_cache.md | 修改 | 內容不變，純文字路徑改成連結 |
| 戰場快照的內容與狀態檢查在 `snapshots.md`「計時快照」 | repo tools/timing/snapshots.md:5-14 | 修改 | 內容不變，改成連結 |
| 從戰場快照以外的狀態出發時補拍 | repo tools/state_snap/_index.md；repo tools/emu/emu.py:301-306 | 修改 | 原寫「戰場以外的狀態」；補拍的快照也包括戰場中的其他狀態（例如 `tests/timing/snap/battle_field_menu.md`），改成「戰場快照以外」 |

## L17-20 4:70c92cf000d4

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| `snap` 的旗標與預設值 | repo tools/emu/emu.py:853-861；run `python tools/emu/emu.py snap -h`；run `python tools/emu/emu.py snap --chapters 2,5,26`，exit 0，六張快照的重定位驗證通過 | 保留 | |
| `run` 的旗標 | repo tools/emu/emu.py:862-871；run `python tools/emu/emu.py run -h`；run `python tools/emu/emu.py run fd2_calc_magic_damage --spec tests/emu/fd2_calc_magic_damage.md`，exit 0，48384 次執行全部一致 | 保留 | |

## L22-25 4:ee43a913ebfa

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| `snap` 的輸出位置、預設章節、兩邊與 DOSBox-X 數 | repo tools/emu/emu.py:80-81,171-173,856-861 | 修改 | 補上輸出位置與預設值的意思 |
| 重建版預設從 src/ 建置；`--exe` 與 `--map` 要一起給 | repo tools/emu/emu.py:179-188 | 保留 | |
| 同一章兩邊的遊戲狀態必須相同，否則失敗 | repo tools/emu/emu.py:212-219,222-231 | 保留 | |
| EXE 與 map 複製到 `workspace/emu/snap/rebuild/`，換了 EXE 時舊快照整批刪除 | repo tools/emu/battlesnap.py:141-150 | 修改 | 補上刪除之後用到的章都要重拍 |
| 改了 src/ 要重新 `snap`，`run` 不會檢查 src/ | repo tools/emu/emu.py:790-822 | 修改 | 補上原因：`run` 只核對快照與保存的那份 EXE 相同 |
| 只用補拍快照的規格也要先 `snap` | repo tools/emu/emu.py:399-403,801-803 | 修改 | 補上原因：`run` 從這個資料夾取重建版的 EXE 與 map |
| `run` 的 `--spec` 預設、`--chapters` 取代全部起始快照 | repo tools/emu/emu.py:837-849 | 保留 | |
| `--mutate-rebuild` 只寫重建版那邊，可以重複給；`--both` 不讀也不寫快取 | repo tools/emu/emu.py:811-824,866-870；repo tools/emu/origout.py:89-99 | 修改 | 補上可以重複給 |
| 輸出的位置寫在 `compare.md`「不通過時」 | repo tools/emu/compare.md:28-40；repo tools/emu/emu.py:796-800 | 修改 | 新增指引 |
| 兩個指令都以結束碼 0 為通過、都需要 Ghidra | repo tools/emu/emu.py:112-141,189-190,222-231,803-804,837-850 | 修改 | 原來只寫 `run` 的結束碼 |
| `snap` 另需 DOSBox-X、LLVM，自己建置時還需要 Watcom；需要 `capstone` | repo tools/wgd/dosrun.py:1-11；repo tools/wgd/keyinj.py:115-150；repo tools/emu/emu.py:182-187；repo tools/state_snap/frames.py:27；run 匯入 `emu` 模組後列出已載入的外部套件，只有 `capstone` | 修改 | 新增：`tests/emu/_index.md` 請讀者到這一節查需要的環境，原來只寫了 Ghidra |

## L29-40 12:fe4d7b8ce01f

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| `emu.py` 含命令列、規格解析、工作檔與比對 | repo tools/emu/emu.py | 保留 | |
| `EmuRun.java` 只讀，格式寫在開頭 | repo tools/emu/EmuRun.java:1-52 | 保留 | |
| `EmuSymbols.java` 只讀，匯出函式、已定義資料與標籤 | repo tools/emu/EmuSymbols.java | 保留 | |
| `symbols.py` 兩邊符號表的來源 | repo tools/emu/symbols.py:1-13,84-142 | 保留 | |
| `layout.py` 的執行時基底與重定位驗證 | repo tools/emu/layout.py:1-15,88-132 | 保留 | |
| `battlesnap.py`、`origout.py` 由三個工具共用 | repo tools/emu/battlesnap.py:1-29；repo tools/emu/origout.py:1-32；repo tools/timing/timing.py:59,63；repo tools/func_io/func_io.py:56,60 | 保留 | |
| 三支測試各測什麼；檔案清單與資料夾現況相同 | repo tools/emu/test_emu.py:89-592；repo tools/emu/test_original_cache.py；repo tools/emu/test_battlesnap.py；repo tests/emu/_index.md；run `git ls-files tools/emu`，14 個檔都在這個表或「要做某件事時讀哪一份」的表中 | 修改 | 原來三支擠在一列、以「第二個」「第三個」指稱，拆成一支一列 |
