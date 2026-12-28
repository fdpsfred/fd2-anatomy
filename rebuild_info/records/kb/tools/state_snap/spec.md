# tools/state_snap/spec.md

判斷者：agent
commit：599bd9d4c

## L1-17 12:334ffadd1425

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 規格是第一個 statesnap 區塊、圍欄在行首；`#` 到行尾是註解；數字可寫十進位或 0x | repo tools/state_snap/state_snap.py:112-151 | 保留 | |
| 規格放在 `tests/timing/snap/`，並列進該資料夾 `_index.md` 的表 | repo tools/state_snap/test_state_snap.py:200-212；repo tests/timing/snap/_index.md | 保留 | |
| `save`：相對 repo 根目錄、必填、一行、當 `FD2.SAV` 用 | repo tools/state_snap/state_snap.py:125-130,154-155；repo tools/wgd/dosrun.py | 保留 | |
| `keys`：必填、可多行依序接起來；文法與整局差分相同 | repo tools/wgd/schedules.md；run 對照 `state_snap.py` 的 `parse_spec`（各行 keys 接起來後交給 `keyinj.parse`）與 `keyinj.py` 的 `parse`，寫法與 schedules.md「排程」相同 | 改成連結 | 原來列出一部分寫法並指向 keyinj.py 開頭的註解；完整文法（含 N 的範圍、鍵名）已寫在 `tools/wgd/schedules.md`「排程」，所以改成連結 |
| `at`：K 必填、一行、必須是檢查點，不是時錯誤訊息列出全部檢查點 | repo tools/state_snap/state_snap.py:133-137,158-161；repo tools/wgd/keyinj.py:52-54 | 保留 | |
| `unsettled` 也接受不穩定的檢查點，拍哪一張 | repo tools/state_snap/state_snap.py:253-261；repo tools/wgd/decode.py:85-107,156-168 | 修改 | 原來只寫「取下一鍵送出前的最後一張」；送出前沒有任何快照時，`decode` 會退而取送出後、該鍵還沒被讀走時的最後一張，補上這個情形 |
| `stack`：函式必須在呼叫鏈上，可多行 | repo tools/state_snap/state_snap.py:138-141,210-214 | 保留 | |
| `expect` 的寬度、little-endian、無號、運算子、兩側空白、可多行 | repo tools/state_snap/state_snap.py:64-66,142-148,192-194,215-218 | 保留 | |
| `stack` 與 `expect` 合計至少一項 | repo tools/state_snap/state_snap.py:156-157 | 保留 | |
| 名稱依各邊的符號解析，原版取自 Ghidra、重建版取自 map，兩邊都要有 | repo tools/emu/symbols.py:49-55,75-142；repo tools/timing/timing.py:152-157；repo tools/state_snap/state_snap.py:211-212 | 保留 | |
| 快照名稱的組法；規格必須在 repo 內 | repo tools/state_snap/state_snap.py:99-109；repo tools/state_snap/test_state_snap.py:211,220-221 | 保留 | |

## L19-23 4:c8183a1e7529

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 是／否確認框、對話、商店、教會、酒店的選單等待時會抽亂數，要寫 `unsettled` | ghidra 0x1997C, 0x19BE0 fd2_dialog_yes_no_prompt_loop；ghidra 0x16C99, 0x16D69 fd2_wait_for_input_dialog_with_blink；ghidra 0x2D88F, 0x2D95D fd2_wait_input_with_town_menu_blink；ghidra 0x2D7CC fd2_town_facility_menu_input_loop；ghidra 0x4E893 fd2_advance_rng_state | 修改 | 原來漏了酒店：`fd2_town_facility_menu_input_loop` 的呼叫者有商店、教會與酒店三個選單。「不會判定為穩定」改成「通常不會」：亂數要等眨眼倒數歸零才再抽，判定只看快照是否相同，不是絕對保證 |
| 兩邊的亂數種子與動畫相位可能不同，計數只比指紋相同的呼叫 | repo tools/timing/timing.py:995-1018 | 修改 | 補上這是 `tools/timing` 的做法；`tools/emu`、`tools/func_io` 不是以呼叫指紋配對 |
| 戰場待命可以穩定 | ghidra 0x11AA8-0x11B47 fd2_wait_for_input_with_idle；repo tools/emu/battlesnap.py:155-172 | 保留 | |
| 顯示移動範圍可以穩定 | ghidra 0x18B84-0x18C6C fd2_wait_input_with_status_panel_repaint；ghidra 0x18D7F fd2_render_mini_char_status_panel；repo tools/emu/battlesnap.py:155-172 | 保留 | |
| 戰場指令選單可以穩定 | ghidra 0x17898-0x179D4 fd2_wait_input_with_dialog_repaint；ghidra 0x177FC fd2_settings_menu_input_step；run `python tools/state_snap/state_snap.py check tests/timing/snap/battle_field_menu.md`，兩邊 ok，兩邊的拍攝紀錄都寫檢查點是 settled | 保留 | |
| 城鎮地點選單可以穩定 | ghidra 0x2CDC6-0x2CE10 fd2_chapter_transition_menu；run 讀共用快取中原版 CH02～CH12 的 town 與 town_menu 案例的檢查點，第一個（地點選單）都是 settled | 保留 | |
| 出戰編成畫面可以穩定 | ghidra 0x32004-0x320CD fd2_wait_input_with_recruitment_repaint；ghidra 0x181DA, 0x1820B, 0x1823C fd2_render_full_char_stat_panel | 保留 | |
| 標題選單可以穩定 | ghidra 0x1FE2C-0x1FEEB fd2_title_attract_and_main_menu；run 讀共用快取中原版 ch01_new_game 案例的檢查點，標題選單（k=6）是 settled | 保留 | |
| 驅動呼叫停在 DOS 檔案 I/O、`INT 16h` 讀鍵與 `delay` | repo tools/timing/CallCount.java:20-21,97-105；repo tools/func_io/FuncIo.java:18-21；ghidra 0x36D98, 0x1FE5B；ghidra 0x3DCCD-0x3DD07 __delay；ghidra 0x111BA fd2_load_dat_resource | 修改 | 原來只列檔案 I/O 與讀鍵；`delay` 以 `INT 21h` 取時間，同樣會停，補上並寫明原因是模擬器執行不了 `INT` |
| 戰鬥過場以 `fd2_load_dat_resource` 載入 BG.DAT、FIGANI.DAT | src src/anim/anicine.c:221-233,443-452；ghidra 0x111BA fd2_load_dat_resource | 保留 | |
| BIOS tick 不前進，讀 tick 的忙等空轉到步數上限 | repo tools/timing/CallCount.java:180-338；ghidra 0x18BAB-0x18BC3 fd2_wait_input_with_status_panel_repaint | 保留 | |
| 避不開的函式要換掉，各工具的寫法 | repo tools/timing/timing.py:352-354；repo tools/emu/emu.py:314-329；repo tools/emu/spec.md；repo tools/func_io/func_io.py:120-245 | 修改 | 原來籠統寫「列為 marker、stub」；`tools/emu` 只有 `stub`（`dat` 替身可以代替載入資源），`tools/func_io` 兩種都沒有，分開寫明 |

## L25-33 6:118e56fdfc93

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 三個工具每次開快照時重做檢查 | repo tools/timing/timing.py:446-467；repo tools/emu/emu.py:398-404；repo tools/func_io/func_io.py | 修改 | 只把「三個工具」改成寫出工具名稱，這份文件前面沒有交代是哪三個 |
| `taken with another EXE`、`taken with another spec`、`does not hold its state` 三種拒絕的意思 | repo tools/state_snap/state_snap.py:222-240；repo tools/state_snap/test_state_snap.py:302-331 | 修改 | 補上區塊內的註解也算：比對的是整個區塊的原文，改註解也要重拍 |
| 拍攝時條件不符或檢查點不穩定會失敗、不寫出快照 | repo tools/state_snap/state_snap.py:245-278 | 保留 | |

## L35-42 6:46ef6741839b

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 呼叫鏈由 `frames.py` 從堆疊的返回位址還原，用在 `stack` 與 `frame:` | repo tools/state_snap/frames.py:61-121；repo tools/timing/timing.py:492-507；repo tools/func_io/func_io.py:356 | 修改 | 原來寫「其他規格的 frame:」；`tools/emu` 的規格沒有 `frame:`，改成列出有的兩個工具 |
| 遇到間接呼叫就結束 | repo tools/state_snap/frames.py:86-97 | 保留 | |
| 最深的幾層可能是殘留 | repo tools/state_snap/frames.py:13-16；repo tools/state_snap/test_state_snap.py:181-194 | 保留 | |
| 從最外層到遊戲停著等待的迴圈通常是活的 | infer 還原時取呼叫者框架以下最高的一個返回位址，活著的框架在殘留的上面，快照沒有 ESP 可以對照；run 對現有的 3 張原版補拍快照還原呼叫鏈，從 main 到等待迴圈的順序都與按鍵走到的情境相符 | 修改 | 原來寫「都是活的」；還原的方法證明不了，框架中沒有初始化的區域變數可能留著同一函式的舊返回位址，所以改成「通常」並標明是推論 |
| `frame:` 取到堆疊格目前的值，函式可能改寫過參數 | repo tools/state_snap/frames.py:119-121 | 保留 | |
| 驅動呼叫的 `ESP` 在堆疊上限下 0x100，更深的框架可能被蓋過 | repo tools/emu/emu.py:97,649-652；repo tools/timing/timing.py:818-821；repo tools/func_io/func_io.py:507-510 | 修改 | 補上對齊到 16 bytes（程式是 `(hi - 0x100) & ~0xF`） |
