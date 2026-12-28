# tools/wgd/schedules.md

判斷者：agent
commit：90e028f01

## L5-14 9:542cf494cb03

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 排程的寫法：`gap=`、`rest=`、`+N`、十一個鍵名、`sc_XX`、`鍵*K`、註解、不分大小寫 | repo tools/wgd/keyinj.py；run 用 python 以 `keyinj.parse` 解析各種寫法：缺 `gap=`、缺 `rest=`、`gap=` 在鍵之後、`+1 +2`、結尾的 `+2`、`sc_100`、`g*0` 都報錯，`GAP=0x1 REST=2 +0x10 SC_3b*2 G # x` 得到延遲 16、1、1 的三個鍵 | 保留 | |

## L16-19 4:d9bb2df58888

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| N 與 K 是 0～65535，可用十六進位；至少一個鍵 | repo tools/wgd/keyinj.py；run `keyinj.parse`：`g*65536` 與沒有鍵的排程都報錯 | 保留 | |
| 整份約一萬鍵以內 | repo tools/wgd/keyinj.py；run 用 python 以 `keyinj.build_com` 二分搜尋，最多 10150 鍵 | 保留 | |
| 延遲從前一鍵被讀走的 tick 算第 1 個，0 與 1 相同；第一個鍵從安裝起算 | repo tools/wgd/keyinj.S | 保留 | |
| 一次一鍵，緩衝區空了才送；被清掉的鍵在下一個 tick 重送 | repo tools/wgd/keyinj.S；ghidra 0x4E031 fd2_clear_keyboard_buffer | 保留 | |
| 檢查點的定義 | repo tools/wgd/keyinj.py | 保留 | |

## L20-21 2:1f467e5d539f

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 四種等待不抽亂數 | ghidra 0x11AA8-0x11B47 fd2_wait_for_input_with_idle；ghidra 0x2CDB9-0x2CE2A fd2_chapter_transition_menu；ghidra 0x32004-0x320CD fd2_wait_input_with_recruitment_repaint；ghidra 0x1FE2C-0x1FE63 fd2_title_attract_and_main_menu；run Ghidra 查 `fd2_advance_rng_state` 的呼叫者，四個等待所在的函式都不在其中 | 保留 | |
| 對話、是／否確認框與城鎮設施的等待依時間抽亂數，原因連到正本 | ghidra 0x16D69 fd2_wait_for_input_dialog_with_blink；ghidra 0x19BE0 fd2_dialog_yes_no_prompt_loop；ghidra 0x2D95D fd2_wait_input_with_town_menu_blink；repo rebuild_info/verification.md | 改成連結 | 原寫「其他等待依時間抽亂數」；有些選單的等待其實不抽，改成列出會抽的三種，原因改用連結 |
| 工具不檢查檢查點設在哪裡 | repo tools/wgd/keyinj.py | 保留 | |
| 案例的 `rest` 與靜置都是 500 tick | repo tools/wgd/macro.py；run 用 python 解析 `tests/wgd/` 的 85 份排程，`rest` 都是 500 | 保留 | |

## L23-23 1:cf16f8ab99b6

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 排程與案例表的位置與格式 | repo tests/wgd/cases.tsv；repo tools/wgd/cases.py | 保留 | |
| 取值依據在 case_values.md | repo tests/wgd/case_values.md | 修改 | 新增連結；取值依據已集中在那份文件 |
| 產生器不看遊戲狀態 | repo tools/wgd/macro.py；repo tools/wgd/endturn.py；repo tools/wgd/town.py；repo tools/wgd/newgame.py；repo tools/wgd/townmenu.py | 保留 | |

## L27-27 1:67a41c9697e2

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 每章三個案例，存檔是 `chNN.sav` | repo tests/wgd/cases.tsv | 保留 | |
| 開頭的鍵讀取戰場存檔 | repo tools/wgd/macro.py；ghidra 0x1FE6F-0x1FE8A fd2_title_attract_and_main_menu | 修改 | 新增；原來沒有說明排程的開頭 |

## L29-34 5:f85127dc5b9c

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 每回合推到角落、開指令選單結束回合、確認、60 個 `g` | repo tools/wgd/endturn.py；ghidra 0x118BC-0x118C1 fd2_game_main_loop；ghidra 0x171C3-0x17272 fd2_field_command_menu_loop | 修改 | 原寫「開系統選單選結束回合」；空格上開的是指令選單，系統選單是它「上」那一項的子選單 |
| 角落上有單位時會開行動選單或狀態畫面 | ghidra 0x11912-0x11943 fd2_game_main_loop | 修改 | 原寫「開那個單位的選單」；敵方、已行動或麻痺的單位開的是狀態畫面 |
| 角落與回合數由判斷者依 `probe` 決定 | repo tests/wgd/end_turn.tsv；repo tools/wgd/endturn.py | 保留 | |
| `endturn.py probe` | repo tools/wgd/endturn.py；run `python tools/wgd/endturn.py probe --chapter 1 --corner nw --turns 20`，exit 0，逐一列出檢查點的判定、回合、旗標與種子 | 保留 | |
| `endturn.py write` | repo tools/wgd/endturn.py；run 用 python 呼叫它的 `generate`，30 章的內容與 `tests/wgd/end_turn/` 的檔案相同 | 保留 | |

## L36-43 6:ae757775b1c8

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 兩份排程由 `macro.py --keys 2000` 產生，所有章共用 | repo tests/wgd/cases.tsv；run `python tools/wgd/macro.py --seed 1 --keys 2000 -o 檔案`，與 `battle_macro_1.sched` 相同，種子 2 以 python 產生的內容也相同 | 保留 | |
| 行動的組成、角與權重 | repo tools/wgd/macro.py | 保留 | |
| 四個角是攻擊、法術、道具、待機 | ghidra 0x18F22-0x19094 fd2_player_inline_action_menu_dispatch；ghidra 0x17835-0x1788A fd2_settings_menu_input_step | 修改 | 原來只寫「第 4 項」，改成「待機」 |
| 選法術或道具的那一段只在 `left`、`right` 時才有 | repo tools/wgd/macro.py | 修改 | 新增；原來只用中括號表示，沒有說明條件 |

## L45-45 1:aae1df9d6fa9

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| `esc` 移到下一個還能行動的我方單位 | ghidra 0x1180B-0x1187A fd2_game_main_loop | 修改 | 原寫「未行動的」；陣亡與不能行動的單位也會跳過 |
| `g` 在待命時無作用、在對話中翻頁 | ghidra 0x119B5-0x119B8 fd2_game_main_loop；ghidra 0x16DAB-0x16E1F fd2_wait_for_input_dialog_with_blink | 保留 | |
| 戰敗後從標題繼續 | src src/life/main.c:142-151 main；repo tests/wgd/case_values.md | 保留 | |

## L49-58 9:0656102a1762

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| CH02～CH30 各一個案例 | repo tests/wgd/cases.tsv | 保留 | |
| 讀城鎮欄位 S 的鍵 | repo tools/wgd/town.py；ghidra 0x1FE8F-0x1FEAD fd2_title_attract_and_main_menu | 保留 | |
| 有城鎮時走到出口並回答是 | repo tools/wgd/town.py；ghidra 0x2CEAC-0x2CED2 fd2_chapter_transition_menu；ghidra 0x2D0C4-0x2D13B fd2_enter_town_facility | 修改 | 「劇情章」是舊稱，改成「有城鎮的章」 |
| 沒有城鎮時以 `esc` 取消存檔 | repo tools/wgd/town.py；ghidra 0x2CC71-0x2CCE7 fd2_chapter_transition_menu | 修改 | 「戰鬥章」是舊稱，改成「沒有城鎮的章」 |
| 編成畫面靜置、右移 J 格，J 為 0 時靜置在第一個 `enter` | repo tools/wgd/town.py；repo tests/wgd/town/ch17.sched；repo tests/wgd/town/ch23.sched | 保留 | |
| `enter*K` 之前是 `+18` | repo tools/wgd/town.py | 修改 | 原來漏寫這個延遲 |

## L60-68 7:56ab7617630b

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 沒有城鎮的章是 CH23～CH25、CH28～CH30 | ghidra 0x526B9 data_fd2_chapter_no_town_flag_table | 修改 | 新增，取代「劇情章／戰鬥章」的說法 |
| `story` 與 `battle` 的意思 | repo tools/wgd/town.py；repo tests/wgd/town.tsv；repo tests/wgd/town/ch17.sched | 修改 | 新增；工具的輸出仍用這兩個代號 |
| 三個值由判斷者寫在 `town.tsv` | repo tests/wgd/town.tsv | 保留 | |
| 三個值的依據在 case_values.md | repo tests/wgd/case_values.md | 改成連結 | 原來指到 `tests/wgd/_index.md` 的一節，那一節已搬到 case_values.md |
| `town.py info` | run `python tools/wgd/town.py info`，印出 29 章的存檔、欄位、類別、人數與編成的排列 | 保留 | |
| `town.py probe` | repo tools/wgd/town.py；run `python tools/wgd/town.py probe --chapter 2`，exit 0，報告 K = 25，與 `town.tsv` 相同 | 保留 | |
| `town.py write` | repo tools/wgd/town.py；run 用 python 呼叫它的 `generate`，29 章的內容與 `tests/wgd/town/` 的檔案相同 | 保留 | |

## L70-72 3:9b06d593eae2

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| K 必須剛好，多送或少送都可能使檢查點判定不出來 | run `python tools/wgd/town.py probe --chapter 2`：抵達戰場後繼續送 `enter`，種子一直變，排程結尾的檢查點是 unsettled；ghidra 0x16D69 fd2_wait_for_input_dialog_with_blink | 修改 | 原來只說多送的情形，而且說一定停在對話；改成包含少送，並寫成「可能」 |
| `probe` 每 150 tick 送一個 `enter`，對話會多抽亂數 | repo tools/wgd/town.py；ghidra 0x16D56-0x16D95 fd2_wait_for_input_dialog_with_blink | 保留 | |
| `town.py probe` 只跑原版 | repo tools/wgd/town.py | 修改 | 原寫「K 只在原版探測」；`newgame.py probe` 可以跑重建版，所以寫明是 `town.py` |
| 重建版由整局差分驗證 | commit 57c44b3fd | 保留 | |

## L76-88 11:8e55e6652994

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 四段鍵的作用；標題主選單不理會 `esc`，游標起始在 START | repo tests/wgd/ch01_new_game.sched；ghidra 0x1F8B5, 0x1FE63-0x1FECD fd2_title_attract_and_main_menu | 保留 | |
| `enter*K` 翻過序章與 CH01 的開場 | run `python tools/wgd/newgame.py probe`，第 7 個鍵之後到第 124 個鍵之間都還沒抵達戰場；repo tests/wgd/case_values.md | 修改 | 原寫「翻過序章」；CH01 的開場對話也包含在 K 之內 |
| `newgame.py probe` | repo tools/wgd/newgame.py；run `python tools/wgd/newgame.py probe`，exit 0，已讀 124 鍵時抵達，K = 117 | 保留 | |
| `newgame.py write` | repo tools/wgd/newgame.py；run 用 python 呼叫它的 `generate(117)`，內容與 `ch01_new_game.sched` 相同 | 保留 | |

## L90-90 1:79ea8d0a1945

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 標題主選單讀 `FD2.SAV` 決定選項數，新遊戲不讀取存檔的進度 | ghidra 0x1FD81-0x1FE0F fd2_title_attract_and_main_menu；src src/life/main.c:232-250 fd2_main_menu_dispatcher | 修改 | 原寫「新遊戲路徑不讀 `FD2.SAV`」；標題主選單其實會讀它來決定選項數 |
| 案例帶固定的 `ch01.sav` | repo tests/wgd/cases.tsv；repo tools/wgd/newgame.py | 保留 | |
| K 的值見 case_values.md | repo tests/wgd/case_values.md | 改成連結 | 原來指到 `tests/wgd/_index.md` 的一節，那一節已搬走 |
| `--exe` 與 `--map` 要一起給 | repo tools/wgd/newgame.py | 修改 | 新增；原來只列旗標，沒有說明用途 |

## L94-105 10:3d4166159ec3

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 有城鎮的 23 章各一個案例 | run `python tools/wgd/townmenu.py list`，列出 CH02～CH22、CH26、CH27；repo tests/wgd/cases.tsv | 修改 | 「劇情章」是舊稱，改成「有城鎮的 23 章」 |
| 18 種「地點 × 服務」各走一次，每次 30 個隨機鍵 | repo tools/wgd/townmenu.py；run `python tools/wgd/townmenu.py list`，每章 18 個動作 | 修改 | 補上 18 種的組成 |
| 排程的三段 | repo tools/wgd/townmenu.py；repo tests/wgd/town_menu/ch04.sched | 保留 | |
| `townmenu.py list`、`write` | run `python tools/wgd/townmenu.py list`，exit 0；run 用 python 呼叫 `generate`，23 章的內容與 `tests/wgd/town_menu/` 的檔案相同 | 保留 | |

## L107-111 4:eb467301dc5f

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 規則寫在 `townmenu.py` 開頭 | repo tools/wgd/townmenu.py | 保留 | |
| 酒店若送左右鍵會選到「讀檔」或「離開遊戲」 | ghidra 0x2FD77-0x2FE4D fd2_run_town_tavern_menu；ghidra 0x2D7D4-0x2D836 fd2_town_facility_menu_input_loop | 修改 | 原寫「讀檔或出發」；第 4 項答「是」會結束遊戲，不是出發到戰場。`townmenu.py` 開頭的說明也一併改正 |
| 不是 `enter` 的鍵最多連續 2 個 | repo tools/wgd/townmenu.py | 保留 | |
| 確認框跨過方向鍵累積眨眼時間 | ghidra 0x19B19-0x19B51, 0x19DCB-0x19DF2 fd2_dialog_yes_no_prompt_loop | 保留 | |
| 熱鍵等於 `esc` 或 `enter` 的章會被拒絕 | repo tools/wgd/townmenu.py；ghidra 0x2CEDE-0x2CF0B fd2_chapter_transition_menu | 保留 | |
| 目前沒有這樣的章 | run `python tools/wgd/townmenu.py list`，23 章的熱鍵掃描碼都在 0x54 以上 | 修改 | 新增 |

## L113-117 4:1bad531bb593

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 存檔欄的寫法，欄位與隊員都從 0 起算 | repo tools/wgd/deadsave.py | 修改 | 原來只說隊員從 0 起算，欄位也是 |
| CH07 用它；執行前寫到 `derived.sav` | repo tests/wgd/cases.tsv；repo tools/wgd/cases.py | 保留 | |
| 遊戲不把主角的陣亡寫進名單，指定主角會被拒絕 | ghidra 0x11561-0x11570 fd2_save_runtime_char_to_template；run 用 python 以 `#dead=1:0` 呼叫 `deadsave.derive`，報錯拒絕 | 保留 | |
| `deadsave.py` 的指令 | run `python tools/wgd/deadsave.py "tests/saves/town/ch06-09.sav#dead=1:3,8" -o OUT.SAV`，exit 0 並寫出檔案 | 保留 | |
