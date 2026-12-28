# replay 建置的腳本與輸出

`run_play.py` 把場景的 `script` 寫成執行目錄中的 `SCRIPT.TXT`，`replay.c` 逐行執行。

## 按鍵與擷取的時機

遊戲檢查鍵盤緩衝區時（`fd2_check_keyboard_buffer_nonempty`），若緩衝區是空的，harness 就往下執行腳本，直到放進一個鍵為止。
按鍵直接寫進 BIOS 的鍵盤緩衝區，遊戲用原有的程式讀取；等待迴圈一開始就有鍵可讀，不會依真實時間空轉。

`CAP` 因此是在「前一個鍵被讀走之後，遊戲下一次檢查鍵盤」的那一刻擷取，不一定是畫面靜止、等待輸入的時候。例如對話文字逐字
顯示時也會檢查鍵盤，擷取到的可能是只印出第一個字的對話框。

`src/` 端的 hook 都在 `#ifdef FD2_REPLAY` 內：

| 檔案 | hook |
| ---- | ---- |
| `src/life/main.c` | 開啟腳本；亂數暖機次數固定為 0 |
| `src/input/input.c` | `fd2_check_keyboard_buffer_nonempty` 先執行腳本 |
| `src/anim/aniend.c`、`src/save/save.c` | 標題選單與存檔欄位選擇不先檢查緩衝區就讀鍵，所以在讀鍵之前執行腳本 |
| `src/include/common.h` | `BIOS_TICK_WORD` 改讀虛擬時鐘，每讀一次加 1 |

## 腳本指令

一行一個指令，`#` 開頭的是註解，檔案結束等同 `END`，不認得的指令略過。數值都是十六進位。一行最多 63 個字元，超過的部分會當成下一行指令。

| 指令 | 作用 |
| ---- | ---- |
| `KEY <scancode> [ascii]` | 送一個鍵。省略 ascii 時為 0；標題選單以 ascii 判斷 Enter 與空白鍵，城鎮選單與出戰編成以 ascii 判斷空白鍵，所以要寫成 `KEY 1C 0D`、`KEY 39 20` |
| `CAP` | 擷取一次，編號從 00 起依序遞增，最多到 99 |
| `SEED <值>` | 設定亂數種子 `data_fd2_shared_rng_seed` |
| `UNTILMAIN` | 連按 Enter，直到回到戰場等待指令。用來跳過開場劇情、確認對話與出戰編成 |
| `TOEMPTY` | 在戰場上用方向鍵把游標移到沒有單位的格子，游標沒有動就換方向。之後按 Enter 會開系統選單 |
| `WAITTURN` | 連按 `G`，直到回合數改變而且回到戰場等待指令。用在「結束回合」之後，讓敵方與友軍行動中的對話自動翻頁 |
| `DUMPMEM` | 把戰鬥載入時還原的記憶體區塊寫成 `MEM.BIN` |
| `INITCH <chapter_id>` | 直接呼叫該章的 init handler，handler 返回後擷取一次並結束 |
| `END` | 寫 `DONE.TXT` 並結束程式 |

注意事項：

- `UNTILMAIN`、`TOEMPTY`、`WAITTURN` 各自最多送 400 個鍵，超過就寫 `FAIL.TXT` 並結束；`WAITTURN` 會先擷取一次。`TOEMPTY` 不在戰場上執行時也這樣結束。
- 「回到戰場等待指令」的判斷是 `data_fd2_ui_play_active_flag` 為 1 而且 `data_fd2_battle_runtime_char_array_ptr` 不是空指標。
  標題選單也符合：這個旗標的初值是 1，片頭（`fd2_title_attract_and_main_menu`）又會先配置一塊單位陣列。所以 `UNTILMAIN` 要放在
  選定標題選單項目的那個 Enter 之後，放在前面會提早結束。
- `G` 在戰場等待指令時沒有作用，在等待按鍵翻頁的對話中與其他鍵一樣會翻頁，但不能回答「是／否」的提示。
- 敵方行動中沒有檢查鍵盤的期間不會更新 `HB.TXT`，`run_play.py` 預設 20 秒沒有更新就判定停住；使用 `WAITTURN` 的場景要以
  `--hang-stall` 加長。
- `INITCH` 的 handler 執行時會繼續讀後面的 `KEY`；腳本在 handler 返回前用完，就直接結束而沒有最後那次擷取。chapter_id 要小於 1E，
  已經在執行 `INITCH` 時再遇到的 `INITCH` 不執行。
- `INITCH` 不載入隊伍。第 1 章的 handler 會自己加入四名隊員；其餘各章若沒有先載入存檔，我方的位置都是空的，handler 可能不會返回：
  第 2 章的過場把空的第一個單位移到地圖外，handler 最後要把游標移到它的位置（`fd2_pan_cursor_to_char`），永遠到不了，
  加長 `--hang-stall` 也沒有用。要從各章的戰場開始時，用 `tests/saves/` 的存檔。

## 輸出的檔案

都寫在執行目錄。

| 檔案 | 內容 |
| ---- | ---- |
| `FBnn.BIN` | 0xA0000 的畫面，64000 bytes，內容是調色盤索引 |
| `PALnn.BIN` | 調色盤，256 色各 3 bytes，每個分量 6 bits。只供 `fb2png.py` 轉成圖檔，不比對 |
| `STnn.BIN` | 16 個 int32（15 個狀態全域與一個保留的 0，順序見 `capture.c`），接著是各單位的 `runtime_char`，每筆 0x50 bytes，最多 64 筆 |
| `MEM.BIN` | `DUMPMEM` 的輸出，每塊依序是 8 bytes 的名稱（不足補空白）、uint32 長度、資料 |
| `KEYLOG.TXT` | 實際送出的每個鍵，格式與 `KEY` 指令相同，可以直接當腳本 |
| `PARAM.TXT` | `data_fd2_dialog_last_action_text_id_param`（代入對話文字的數值）每次改變後的值，在檢查鍵盤時記錄 |
| `HB.TXT` | 遞增的序號與目前的指令，`run_play.py` 用來判斷程式是否停住 |
| `DONE.TXT`、`FAIL.TXT` | 結束的記號；失敗時兩個都有，`FAIL.TXT` 寫原因 |
| `COV.BIN` | 只有涵蓋率版（`build_replay.py --cov`）會寫，格式見 [`tools/fd2_play/usage.md`](../../tools/fd2_play/usage.md#golden-函式名單) |

`MEM.BIN` 的區塊：

| 名稱 | 內容 | 長度 |
| ---- | ---- | ---- |
| `TILEEVT` | 章節戰場設定（`data_fd2_chapter_battle_setup_ptr`） | 0x8A3 |
| `ROSTER` | 隊伍名冊 | 0xA00 |
| `RUNCHAR` | 全部單位的 `runtime_char` | 單位數 × 0x50 |
| `CONSUMED` | 章節事件狀態（`data_fd2_chapter_event_state_ptr`） | 0x20 |
| `TILEMAP` | 地圖格資料 | 4 + 寬 × 高 × 4 |

## 跳章存檔的限制

`gen_scenario.py --chapter` 與場景的 `jump_chapter` 只把內建存檔的 chapter_id 換掉，單位、視窗位置與章節戰場設定仍是第 1 章的。
`fd2_load_save_and_init_engine`（0x10010）依 chapter_id 載入地圖，卻依章節戰場設定的第一個 byte 選圖塊集，所以畫面是該章的地圖
配上第 1 章的圖塊，圖塊錯亂是正常的。

第 1 章的圖塊集有 288 個圖塊，下列四章的地圖用到更大的編號：

| 章 | 超出範圍的格數 | 其中在載入時的視窗內 | 載入結果 |
| -- | -------------- | -------------------- | -------- |
| 8 | 337 | 39 | 停住 |
| 18 | 190 | 0 | 進到戰場 |
| 23 | 72 | 2 | 停住 |
| 29 | 48 | 0 | 進到戰場 |

第 8、23 章停住的原因是 `fd2_composite_battle_tile_map`（0x11EEE）不檢查圖塊編號，以超出範圍的編號讀位移表，再把取得的位置當成
圖塊影像交給 `fd2_tile_blit_24x24_passthrough`（0x4DEDA）解碼。這個函式要每一列剛好湊滿 24 個像素才會往下，資料不對就一直
解不完。原版載入同樣的存檔也停在這個函式裡，畫面全黑，所以這不是重建版的錯誤。需要各章正確的戰場起點時，用 `tests/saves/battle/` 的存檔。
