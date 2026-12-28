# tests/play/harness.md

判斷者：agent
commit：392888303

## L3-3 1:69eef4873856

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 場景的 `script` 寫成 `SCRIPT.TXT`，由 `replay.c` 逐行執行 | repo tools/fd2_play/run_play.py:86-88；repo tests/play/replay.c:315-427 | 保留 | |

## L7-11 4:5ae6be3a6ec2

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 緩衝區是空的才執行腳本，直到放進一個鍵 | src src/input/input.c:25-39 fd2_check_keyboard_buffer_nonempty；repo tests/play/replay.c:315-427 | 保留 | |
| 按鍵直接寫進 BIOS 鍵盤緩衝區 | repo tests/play/replay.c:96-119 | 保留 | |
| 擷取的時機可能在對話文字顯示途中 | repo tests/play/replay.c:355-361；run 以 `fb2png.py` 看 `ch01_intro` 與 `combat_attack` 的畫面，對話框只有第一個字 | 修改 | 原文沒有說明，還把擷取點稱為「穩定輸入等待點」 |

## L13-20 7:002b5eda166d

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| `src/life/main.c` 開啟腳本並固定亂數暖機 | src src/life/main.c:125-138 main | 保留 | |
| `src/input/input.c` 先執行腳本 | src src/input/input.c:25-39 fd2_check_keyboard_buffer_nonempty | 保留 | |
| 標題選單與存檔欄位選擇在讀鍵前執行腳本 | src src/anim/aniend.c:268-278 fd2_title_attract_and_main_menu；src src/save/save.c:670-679 fd2_save_slot_selector_ui；run 搜尋 src/ 中所有以 INT 16h 讀鍵的地方，其餘都在輪詢之後 | 保留 | |
| `BIOS_TICK_WORD` 改讀虛擬時鐘 | src src/include/common.h:789-801；repo tests/play/replay.c:86-94 | 修改 | 原列的 hook 漏了這一處 |

## L24-36 12:223641bcb3ce

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 註解、檔案結束、不認得的指令、十六進位 | repo tests/play/replay.c:333-426 | 保留 | |
| `KEY`、`CAP`、`SEED`、`END` | repo tests/play/replay.c:345-361,407-414；run `python tools/fd2_play/run_all.py --cov --build`，用到這四個指令的場景全部通過 | 保留 | |
| 標題選單以 ascii 判斷 Enter 與空白鍵 | src src/anim/aniend.c:300-306 fd2_title_attract_and_main_menu | 保留 | |
| `UNTILMAIN` | repo tests/play/replay.c:202-215,395-406；repo tools/fd2_play/gen_battle_saves.py:170-179 | 保留 | |
| `TOEMPTY` | repo tests/play/replay.c:235-256；src src/ui_menu/menu.c:246-262 fd2_game_main_loop | 修改 | 原寫「撞到地圖邊就轉向」；程式判斷的是游標沒有移動 |
| `WAITTURN` | repo tests/play/replay.c:216-234,415-424 | 保留 | |
| `DUMPMEM` | repo tests/play/replay.c:286-305 | 保留 | |
| `INITCH` | repo tests/play/replay.c:375-390 | 保留 | |

## L38-49 11:2abbf95cfa5f

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 各送 400 個鍵為上限 | repo tests/play/replay.c:55,202-256 | 修改 | 補上 `WAITTURN` 失敗前會先擷取 |
| 戰場等待指令的判斷在標題選單也成立 | repo tests/play/replay.c:191-195；src src/life/main.c:776-776；src src/anim/aniend.c:139-142 fd2_title_attract_and_main_menu；ghidra 0x51AAC data_fd2_ui_play_active_flag | 修改 | 原寫「runtime_char 陣列已配置」就代表在戰場；片頭也會配置這個陣列，旗標初值又是 1 |
| `G` 在戰場沒有作用、可以翻頁、不能回答是／否 | src src/ui_menu/menu.c:308-311 fd2_game_main_loop；src src/input/input.c:617-721 fd2_wait_for_input_dialog_with_blink；repo src/dialog/dialog.c | 修改 | 原寫「在任何對話都能翻頁」；是／否提示只接受 Enter、空白、Esc 等鍵 |
| `HB.TXT` 只在送鍵時更新，`run_play.py` 預設 20 秒判定停住 | repo tests/play/replay.c:121-128；repo tools/fd2_play/run_play.py:143-144 | 修改 | 原寫「每注入一鍵都更新」，補上使用時的後果 |
| `INITCH` 的限制 | repo tests/play/replay.c:362-390；src src/rsrc/rsrc.c:335-420 fd2_load_chapter_battle_data；commit b87093165 | 修改 | 原寫 handler「自足」；它沒有載入隊伍，第 2 章以後我方角色不正確 |

## L53-65 12:3b392f1e1395

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| `FBnn`、`PALnn`、`STnn` 的格式 | repo tests/play/capture.c:16-87；run 解出全部 golden 狀態檔，長度是 64 加單位數乘 80 | 修改 | 原寫 `party_count × 0x50`；最多只寫 64 筆，表頭最後一個是保留的 0 |
| `PALnn` 不比對 | repo tools/fd2_play/compare.py:39 | 保留 | |
| `KEYLOG.TXT`、`PARAM.TXT`、`HB.TXT`、`DONE.TXT`、`FAIL.TXT` | repo tests/play/replay.c:72-84,104-128,151-181 | 保留 | |
| `COV.BIN` | repo tests/play/replay.c:130-149；repo tools/fd2_play/golden_cov.py | 保留 | |

## L67-75 8:f95c9beb2305

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| `MEM.BIN` 各區塊的名稱、內容與長度 | repo tests/play/replay.c:260-305；ghidra 0x10186-0x10328 fd2_load_save_and_init_engine | 保留 | |

## L79-83 4:dfd55e20be3c

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 跳章存檔只換掉 chapter_id | repo tools/fd2_play/gen_scenario.py:79-88 | 保留 | |
| 載入時依 chapter_id 選地圖、依章節戰場設定的第一個 byte 選圖塊集 | ghidra 0x101FB-0x10263 fd2_load_save_and_init_engine；src src/life/main.c:377-560 fd2_load_save_and_init_engine | 保留 | |
| 第 1 章的圖塊集有 288 個圖塊，只有四章用到更大的編號 | data FDSHAP.DAT[0]+0x4；run 解出 FDFIELD.DAT 30 章的地圖，逐格取編號的低 10 位元與 288 比較，只有第 8、18、23、29 章超出 | 保留 | |
