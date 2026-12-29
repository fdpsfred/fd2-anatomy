# tools/emu/_index.md

判斷者：agent
commit：611ec9ae1

## L3-3 1:8f59930690e2

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 兩邊各自的快照、同一份符號化規格、在 Ghidra 的模擬器執行 | repo tools/emu/emu.py:1-44,790-832；repo tools/emu/EmuRun.java:1-12 | 修改 | 原寫「各自的戰場起點快照」；規格也可以用補拍的狀態快照，改寫成「各自的快照」 |
| 比對回傳值、遊戲資料的寫入、替身的呼叫順序與讀到的輸入 | repo tools/emu/emu.py:698-759 | 修改 | 補上替身的呼叫順序，比對程式也比這一項 |
| 要跑哪些函式與關卡的規定在 `verification.md`，規格由判斷者依 asm 寫在 `records/emulation/` | repo rebuild_info/verification.md:335-368；repo rebuild_info/records/emulation/_index.md；repo rebuild_info/records/_index.md:477 | 修改 | 原把「哪些函式要做」也指到 `records/emulation/`；要跑哪些函式由函式層級判斷的「計算類函式」與關卡第 4 項決定，`records/emulation/` 只放規格 |

## L7-13 7:c9b53c8fae7d

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 三份同資料夾文件各講什麼 | repo tools/emu/spec.md；repo tools/emu/compare.md；repo tools/emu/original_cache.md | 修改 | 內容不變，純文字路徑改成連結 |
| 戰場快照的內容與狀態檢查在 `snapshots.md`「計時快照」 | repo tools/timing/snapshots.md:5-14 | 修改 | 內容不變，改成連結 |
| 從戰場快照以外的狀態出發時補拍 | repo tools/state_snap/_index.md；repo tools/emu/emu.py:301-306 | 修改 | 原寫「戰場以外的狀態」；補拍的快照也包括戰場中的其他狀態（例如 `tests/timing/snap/battle_field_menu.md`），改成「戰場快照以外」 |

## L17-20 4:70c92cf000d4

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| `snap` 的旗標與預設值 | repo tools/emu/emu.py:851-859；run `python tools/emu/emu.py snap -h`；run `python tools/emu/emu.py snap --chapters 2,5,26`，exit 0，六張快照的重定位驗證通過 | 保留 | |
| `run` 的旗標 | repo tools/emu/emu.py:860-869；run `python tools/emu/emu.py run -h`；run `python tools/emu/emu.py run fd2_calc_magic_damage --spec tests/emu/fd2_calc_magic_damage.md`，exit 0，48384 次執行全部一致 | 保留 | |

## L22-25 4:ee43a913ebfa

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| `snap` 的輸出位置、預設章節、兩邊與 DOSBox-X 數 | repo tools/emu/emu.py:80-81,171-173,854-859 | 修改 | 補上輸出位置與預設值的意思 |
| 重建版預設從 src/ 建置；`--exe` 與 `--map` 要一起給 | repo tools/emu/emu.py:179-188 | 保留 | |
| 同一章兩邊的遊戲狀態必須相同，否則失敗 | repo tools/emu/emu.py:212-219,222-231 | 保留 | |
| EXE 與 map 複製到 `workspace/emu/snap/rebuild/`，換了 EXE 時舊快照整批刪除 | repo tools/emu/battlesnap.py:161-170 | 修改 | 補上刪除之後用到的章都要重拍 |
| 改了 src/ 要重新 `snap`，`run` 不會檢查 src/ | repo tools/emu/emu.py:399-406,790-832；repo tools/emu/battlesnap.py:125-142 | 修改 | 補上原因：`run` 只檢查快照是用保存的那份 EXE 拍的，不看 src/ |
| 只用補拍快照的規格也要先 `snap` | repo tools/emu/emu.py:399-405,800-802 | 修改 | 補上原因：`run` 從這個資料夾取重建版的 EXE 與 map |
| `run` 的 `--spec` 預設、`--chapters` 取代全部起始快照 | repo tools/emu/emu.py:835-845 | 保留 | |
| `--mutate-rebuild` 只寫重建版那邊，可以重複給；`--both` 不讀也不寫快取 | repo tools/emu/emu.py:811-825,840-843,864-867；repo tools/emu/origout.py:89-99 | 修改 | 補上可以重複給 |
| 輸出的位置寫在 `compare.md`「不通過時」 | repo tools/emu/compare.md:29-46；repo tools/emu/emu.py:796-800 | 修改 | 新增指引 |
| 兩個指令都以結束碼 0 為通過、都需要 Ghidra | repo tools/emu/emu.py:112-141,189-190,222-231,803-804,835-848 | 修改 | 原來只寫 `run` 的結束碼 |
| `snap` 另需 DOSBox-X、LLVM，自己建置時還需要 Watcom；需要 `capstone` | repo tools/wgd/dosrun.py:1-11；repo tools/wgd/keyinj.py:115-150；repo tools/emu/emu.py:182-187；repo tools/state_snap/frames.py:28；run 匯入 `emu` 模組後列出已載入的外部套件，只有 `capstone` | 修改 | 新增：`tests/emu/_index.md` 請讀者到這一節查需要的環境，原來只寫了 Ghidra |

## L29-40 12:2a70880ac526

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| `emu.py` 含命令列、規格解析、工作檔與比對 | repo tools/emu/emu.py | 保留 | |
| `EmuRun.java` 只讀，格式寫在開頭 | repo tools/emu/EmuRun.java:1-44 | 保留 | |
| `EmuSymbols.java` 只讀，匯出函式、已定義資料與標籤 | repo tools/emu/EmuSymbols.java | 保留 | |
| `symbols.py` 兩邊符號表的來源 | repo tools/emu/symbols.py:1-13,73-143 | 保留 | |
| `layout.py` 的執行時基底與重定位驗證 | repo tools/emu/layout.py:1-14,87-132 | 保留 | |
| `battlesnap.py`、`origout.py` 由三個工具共用 | repo tools/emu/battlesnap.py:1-29；repo tools/emu/origout.py:1-32；repo tools/timing/timing.py:58,62；repo tools/func_io/func_io.py:57,61 | 保留 | |
| 三支測試各測什麼；檔案清單與資料夾現況相同 | repo tools/emu/test_emu.py:89-619；repo tools/emu/test_original_cache.py；repo tools/emu/test_battlesnap.py；repo tests/emu/_index.md；run `git ls-files tools/emu`，14 個檔都在這個表或「要做某件事時讀哪一份」的表中 | 修改 | 原來三支擠在一列、以「第二個」「第三個」指稱，拆成一支一列；`test_emu.py` 補上快照使用前的檢查（`SideTest`） |

## L44-54 9:38cbc66d4e4c

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 三支測試的輸出各在自己的資料夾，開始時先清空，同一支不要同時跑兩份 | repo tools/emu/test_emu.py:34,52-54；repo tools/emu/test_original_cache.py:39,43-51,327-333；repo tools/emu/test_battlesnap.py:22,41-47 | 修改 | 原來只寫 `test_emu.py` 的輸出位置 |
| 三支測試的指令 | run `python tools/emu/test_emu.py`，exit 0，23 項 OK（這次之後 `emu.py` 與它引用的工具又改過，並新增 `SideTest`，整支沒有再重跑）；run `python tools/emu/test_original_cache.py`，exit 0，13 項 OK；run `python tools/emu/test_original_cache.py -k Unit`，exit 0，11 項 OK；run `python tools/emu/test_battlesnap.py`，exit 0，1 項 OK | 修改 | 補上 `test_battlesnap.py` 的指令 |
| `test_emu.py` 每次都建置並拍 CH02，加 `-k` 也一樣；需要的工具 | repo tools/emu/test_emu.py:1-15,52-63；repo tools/emu/emu.py:171-190 | 修改 | 補上 `-k` 省不掉建置：它在 `setUpModule` |
| `test_emu.py` 全部約 30 分鐘 | run `python tools/emu/test_emu.py`，1827 秒 | 修改 | 原寫約 26 分鐘 |
| `-k Unit` 不執行 DOSBox-X、不需要 Ghidra，但要裝有 DOSBox-X 與 LLVM，約 10 秒 | repo tools/emu/test_original_cache.py:1-24,110-323；repo tools/wgd/origcache.py:152-164；repo tools/wgd/keyinj.py:115-133；repo tools/dosbox_slots/dosbox_slots.py:118-125；run `python tools/emu/test_original_cache.py -k Unit`，只跑兩個 Unit 類別，11.4 秒 | 修改 | 原寫不需要 DOSBox-X；快取的指紋要讀 DOSBox-X 執行檔的雜湊與 `clang`、`ld.lld` 的版本 |
| 不加 `-k Unit` 時另外實際拍一次原版，需要 Ghidra，約 2 分鐘 | repo tools/emu/test_original_cache.py:327-363；run `python tools/emu/test_original_cache.py`，115 秒 | 保留 | |
| `test_battlesnap.py` 不需要外部工具，幾秒 | repo tools/emu/test_battlesnap.py:1-68；run `python tools/emu/test_battlesnap.py`，1 秒 | 保留 | |
