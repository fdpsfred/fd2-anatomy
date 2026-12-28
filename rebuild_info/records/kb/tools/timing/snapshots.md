# tools/timing/snapshots.md

判斷者：agent
commit：cf616e4d9

## L3-3 1:c5de567aa756

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 三個工具共用 `battlesnap.py` 拍的戰場快照 | repo tools/timing/timing.py:59,162-172；repo tools/func_io/func_io.py:835-836；repo tools/emu/emu.py:67,197-199 | 保留 | |

## L7-10 3:94951c8ce353

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 每章每邊執行一次 `chNN.sav`，留下兩張 | repo tools/emu/battlesnap.py:56-63,127-131,153-192；run 列出 `tests/saves/battle/`，30 章的 `.sav` 都在 | 保留 | |
| `idle` 是讀檔之後第一次等待指令，沒有移動範圍 | repo tools/wgd/macro.py:47-50；ghidra 0x117F3 fd2_game_main_loop；run 以唯讀腳本開啟原版 30 章與重建版第 1、2 章的 `idle` 快照：讀過的鍵都只有載入用的鍵，帶標記的格數都是 0，呼叫鏈都在 fd2_game_main_loop 的 fd2_wait_for_input_with_idle | 修改 | 原以「一般畫格」說明，看不出指什麼；改成畫面上沒有移動範圍 |
| `tools/emu` 的規格只用 `idle` | repo tools/emu/emu.py:155-168 | 修改 | 原寫「`tools/emu` 只用這一張」；它的 `snap` 兩張都拍，只有規格用不到 `range` |
| `Esc` 移到下一個可行動的我方單位，`Enter` 顯示移動範圍 | ghidra 0x1180B-0x1187A, 0x11942-0x11943 fd2_game_main_loop；ghidra 0x1894D-0x18973 fd2_player_action_menu_loop；src src/ui_menu/menu.c:384-425 fd2_player_action_menu_loop；run 同上的腳本：原版 30 章與重建版第 1、2 章的 `range` 快照帶標記的格數都大於 0 | 修改 | 原寫「選下一個單位」；補明是移動游標到還能行動的我方單位 |
| 範圍內的地圖圖塊改由 `fd2_tile_blit_24x24_remap` 繪製 | ghidra 0x12220 fd2_composite_battle_tile_map；ghidra 0x18BEF fd2_wait_input_with_status_panel_repaint；src src/gfx/rndscene.c:1530-1534 fd2_composite_battle_tile_map | 保留 | |

## L12-12 1:87f22f1adda2

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 判定為穩定、通過重定位驗證與狀態檢查才寫出，兩張缺一不可 | repo tools/emu/battlesnap.py:153-192；repo tools/wgd/decode.py:81-115；repo tools/emu/layout.py:87-132 | 保留 | 改成連結 |
| 狀態檢查的項目 | repo tools/emu/battlesnap.py:81-122 | 修改 | 「帶 marker 的格數」改成「帶移動範圍標記的格數」 |

## L14-14 1:a35157402c6d

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| `count` 與 `func_io.py run` 使用前重做狀態檢查，並核對紀錄的狀態與 EXE | repo tools/timing/timing.py:446-477；repo tools/func_io/func_io.py:755-757；run 以改過的快照副本開啟：EXE 的 SHA-1 不同、紀錄的狀態不同、把 `idle` 當成 `range` 三種都被拒絕，沒有改的副本接受 | 修改 | 原寫三個工具都這樣檢查 |
| 重定位驗證只在拍攝時做 | repo tools/emu/battlesnap.py:176；repo tools/timing/timing.py:469 | 修改 | 原寫「重做同一個檢查」，會以為連重定位驗證也重做；使用時直接採用紀錄中的物件配置 |
| `emu.py run` 對戰場快照只核對 EXE | repo tools/emu/emu.py:390-406,808-816；run 紀錄的狀態被改過的副本，`emu.py` 的 `Side` 照樣開啟 | 修改 | 新增；原寫每次使用前都重做檢查，`tools/emu` 沒有做 |
| 被拒絕的兩種訊息，要重新 `snap` | repo tools/timing/timing.py:467-477；repo tools/emu/emu.py:814-816 | 修改 | 補上用同一個工具重拍；三個工具的快照目錄不同 |

## L18-23 6:625934d74664

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| `orig` 取自共用快取，沒有才拍 | repo tools/emu/battlesnap.py:228-254；run `python tools/timing/timing.py snap --chapters 1,2`，原版兩章都印 `cached`，exit 0 | 保留 | 改成連結 |
| `rebuild` 是正式建置，跑組語逐條比對關卡 | repo tools/timing/timing.py:102-115；run 同一次 `snap`，建置後印出關卡 68 個函式 fail=0 | 保留 | |
| `c` 加 `-DFD2_PORTABLE_C`，不跑關卡 | repo tools/timing/timing.py:77,109-110；src src/gfx/blittile.c:851-918 fd2_tile_blit_24x24_remap | 保留 | |
| `名稱=EXE,MAP` 是自己給的建置 | repo tools/timing/timing.py:131-138 | 保留 | 寫法的說明移到表後 |

## L25-27 3:8e8f8d4edfbe

commit：dba895bd1

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 各邊改以 `;` 分隔；`timing.py` 與 `state_snap.py` 至少要寫兩邊，`func_io.py` 可以只寫這一邊 | repo tools/timing/timing.py:1185；repo tools/state_snap/state_snap.py:418；repo tools/func_io/func_io.py；run `timing.py snap --sides old=EXE,MAP` 只寫一邊時被逗號切開，以 `ValueError` 結束，`orig` 與 `old=EXE,MAP` 兩邊以分號分隔時都備妥；run `test_func_io.py` 的 SnapSidesTest 通過，`func_io.py snap` 只寫 `old=EXE,MAP` 時當成一邊 | 修改 | 補上至少兩邊與哪個工具可以只寫一邊；沒有 `;` 時前兩個工具以逗號切開 |
| `count`、`run` 只寫名稱 | repo tools/timing/timing.py:142-149,1196；repo tools/func_io/func_io.py:857；repo tools/state_snap/state_snap.py:408-424；run `count` 指定 `orig` 與 `old=EXE,MAP` 兩邊時以 `RuntimeError` 結束 | 修改 | 新增；這兩個指令只認名稱 |
| `tools/emu` 只有兩邊，自己的建置用 `--exe`、`--map` | repo tools/emu/emu.py:176-188,855-861 | 修改 | 新增；原來把四種邊寫成三個工具都能用 |
| 寫了 `rebuild` 或 `c` 時每次重新建置 | repo tools/timing/timing.py:122-139 | 修改 | 補明只建置寫在 `--sides` 的邊 |
| EXE 與 map 複製到快照目錄，之後的 `count`、`run` 使用它們 | repo tools/emu/battlesnap.py:141-150；repo tools/timing/timing.py:142-149 | 修改 | 補明原版不複製，用的是遊戲檔資料夾的執行檔 |
| 換了 EXE 再拍時舊快照整批刪除 | repo tools/emu/battlesnap.py:141-150；run 以同名的邊換成另一支 EXE，目錄中原有的快照被刪除，只剩新的 EXE 與 map | 修改 | 補上用到的章都要重拍 |

## L31-33 3:2f11bc78c1dc

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 輸出的位置與內容 | repo tools/emu/battlesnap.py:176-192；repo tools/timing/timing.py:74-75；run 讀出一份 `.json` 的欄位，RAM 是 16 MB | 修改 | 補上重定位驗證的結果與狀態檢查讀出的值 |
| `tools/func_io` 與 `tools/emu` 各有自己的快照目錄 | repo tools/func_io/func_io.py:63,836；repo tools/emu/emu.py:81 | 保留 | 補上路徑 |
| 補拍快照的 EXE 必須與使用它的工具相同，改了 src/ 後兩者都要重做 | repo tools/state_snap/state_snap.py:222-242,362-385；repo tools/timing/timing.py:453-463；repo tools/emu/emu.py:400-402；repo tools/func_io/func_io.py:755-757 | 修改 | 原寫與「這裡」相同；`tools/func_io` 與 `tools/emu` 比對的是自己目錄中的 EXE |
