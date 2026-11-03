# tests/wgd — 整局差分的案例

整局差分（`tools/wgd/`）長期留存的輸入：案例表與按鍵排程，以及案例集執行後留下的涵蓋名單。存檔在 `tests/saves/`。排程寫法見 `tools/wgd/_index.md`「排程」，戰場案例與城鎮到戰場案例的組成見同文件「戰場案例」、「城鎮到戰場案例」。

| 檔案 | 內容 |
| --- | --- |
| `cases.tsv` | 案例表（案例名、存檔、排程）：30 章各三個戰場案例，`chNN_end_turn`、`chNN_macro_1`、`chNN_macro_2`，都從 `tests/saves/battle/chNN.sav` 出發；CH02～CH30 各一個城鎮到戰場案例 `chNN_town`，從 `tests/saves/town/` 中持有該章的城鎮存檔出發；CH01 新遊戲案例 `ch01_new_game`，帶 `tests/saves/battle/ch01.sav`（新遊戲路徑不讀它） |
| `battle_macro_1.sched`、`battle_macro_2.sched` | 戰場隨機選單巨集，種子 1 與 2，`tools/wgd/macro.py --seed N --keys 2000` 的輸出（2015 鍵 39 個行動、2047 鍵 40 個行動）；所有章共用 |
| `end_turn.tsv` | 「只按結束回合」每章的角落與回合數，附理由 |
| `end_turn/chNN.sched` | `tools/wgd/endturn.py write` 依 `end_turn.tsv` 寫出的 30 份排程 |
| `town.tsv` | 城鎮到戰場每章是否有出戰編成畫面、編成畫面的右移次數與開場的 Enter 數，附理由 |
| `town/chNN.sched` | `tools/wgd/town.py write` 依 `town.tsv` 寫出的 29 份排程 |
| `ch01_new_game.sched` | CH01 新遊戲排程，`tools/wgd/newgame.py write --enters 117` 的輸出（125 鍵） |
| `coverage/<案例>.txt` | 涵蓋名單：`tools/wgd/cases.py run --cov` 寫出，原版讀完全部鍵、涵蓋率版每個檢查點都與原版一致的案例才有；內容是排程摘要與鍵數、案例長度（原版讀完全部鍵時的 BIOS tick，見 `tools/wgd/_index.md`「輸出」的 `done_tick`），以及涵蓋率版進入過的遊戲函式 |

## 只按結束回合的回合數

每章以原版跑一次 20 回合（`endturn.py probe`，左上角，`fixed 20000` turbo）決定：30 章在戰敗前的每一次結束回合都讓回合數加一，沒有角落被單位擋住的情況。我方在敵方回合全滅的 14 章，回合數取「之後的檢查點是標題主選單」的那一次結束回合（以 runtime_char 指標指向標題 attract 的 0xA0 區塊確認），排程到戰敗後的標題為止；其餘 16 章跑滿 20 回合戰鬥仍在進行，回合數取上限 20，讓每個案例的執行時間有上限。標題主選單上的 play-active 旗標與回合數是戰敗前的舊值。

各章的值與理由在 `end_turn.tsv`。

## 戰場案例的驗收結果

CH01 的三個案例以 `cases.py run --cov`（`fixed 20000` turbo）跑原版、重建版與涵蓋率版，兩份巨集另以原版 `fixed 50000` turbo 再跑：

| 案例 | 鍵數 | 長度（tick） | 檢查點（判定／全部） | 涵蓋名單 |
| --- | --- | --- | --- | --- |
| `ch01_end_turn` | 559 | 6353 | 7／7 | 198 個函式 |
| `ch01_macro_1` | 2015 | 25271 | 39／41 | 250 個函式 |
| `ch01_macro_2` | 2047 | 24291 | 42／42 | 233 個函式 |

- 原版對重建版、原版對涵蓋率版、`fixed 20000` 對 `fixed 50000` 的原版，判定的檢查點全部欄位逐 byte 一致。`ch01_macro_1` 沒判定的兩個檢查點（k=1757、1809）落在戰敗後從標題重新進入戰場的過程中（play-active 為 0），狀態在靜置窗口內仍在變化；k=1757 只有 `fixed 20000` 的原版穩定，所以不判定。
- `ch01_end_turn` 第 5 回合的敵方回合中我方全滅，最後兩個檢查點在標題主選單；`ch01_macro_1` 在第 1704 鍵時同樣在戰敗後的標題主選單，之後的鍵從標題重新讀檔。這三個檢查點的 runtime_char 區塊依例外紀錄 `rebuild_info/records/exceptions/title-attract-runtime-char.md` 不比對，其他欄位照常比對。
- 三份涵蓋名單的聯集是 254 個遊戲函式，含讀檔（`fd2_load_save_and_init_engine`）、四角選單（`fd2_settings_menu_input_step`）、目標選擇（`fd2_wait_for_action_target_input`）、魔法與道具選單（`fd2_spell_selection_menu_main`、`fd2_item_command_menu_dispatch`）、敵方回合（`fd2_enemy_turn_action_dispatcher`）與戰敗（`fd2_play_game_over_sequence`）。

## 城鎮到戰場

`town.tsv` 每章三個值由判斷者依 src/ 與 `tools/wgd/town.py info`、`probe` 的結果決定：

- **是否有出戰編成畫面**：戰鬥章一定有（`fd2_chapter_transition_menu` 的戰鬥章分支在取消「存檔嗎」後直接進編成）；劇情章在隊伍超過 0x10 人（chapter_id 0x1B 起超過 0x14 人）時才有（`fd2_chapter_transition_with_intro`）。CH02～CH15 的隊伍 5～16 人，沒有；CH16 起都有。
- **右移次數**：編成畫面列出隊伍第 2 人起的成員，Enter 勾選游標所在的成員並右移（到尾端繞回開頭），勾滿 0x0F 人（chapter_id 0x1A 之後 0x13 人）就確定，所以 Enter 連按選中的是從游標起連續的一段。`fd2_run_recruitment_or_branch_screen` 依章節檢查必帶成員，不在選中的那段裡就拒絕並重來。從第 0 格起的那段不含必帶成員時，先右移到必帶成員的位置：CH17 的 0x12 在第 16 格、CH19 的 0x10 在第 17 格、CH21 的 0x15 在第 18 格、CH22 的 0x18 在第 23 格；CH26 要 0x09（第 0 格）與 0x1D（第 28 格），右移 28 格選中第 28、0～13 格。其餘有必帶成員的章，成員本來就在前 15 格內。
- **開場的 Enter 數 K**：`probe` 以原版（`fixed 20000` turbo）跑一次，抵達點的已讀鍵數減去前段鍵數。29 章都讀完全部按鍵、沒有讀不出的快照；每章抵達點的前一組快照都是 play-active 0、runtime_char 已指向 0x1E00 的戰場陣列（開場劇情在戰場上進行），抵達點上 play-active 變成 1。

### 城鎮到戰場的驗收結果

29 個案例以 `cases.py run --cov`（`fixed 20000` turbo）跑原版、重建版與涵蓋率版，每個檢查點都判定，三邊全部欄位逐 byte 一致：

| 章 | 類別 | 編成畫面 | K | 鍵數 | 長度（tick） | 檢查點（判定／全部） | 涵蓋名單 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| CH02 | 劇情 | 否 | 25 | 39 | 1582 | 3／3 | 117 |
| CH03 | 劇情 | 否 | 15 | 30 | 1522 | 3／3 | 119 |
| CH04 | 劇情 | 否 | 9 | 25 | 1359 | 3／3 | 116 |
| CH05 | 劇情 | 否 | 15 | 32 | 1456 | 3／3 | 118 |
| CH06 | 劇情 | 否 | 21 | 35 | 1421 | 3／3 | 112 |
| CH07 | 劇情 | 否 | 9 | 24 | 1524 | 3／3 | 116 |
| CH08 | 劇情 | 否 | 20 | 36 | 1493 | 3／3 | 119 |
| CH09 | 劇情 | 否 | 11 | 28 | 1351 | 3／3 | 117 |
| CH10 | 劇情 | 否 | 20 | 34 | 1394 | 3／3 | 116 |
| CH11 | 劇情 | 否 | 29 | 44 | 1524 | 3／3 | 119 |
| CH12 | 劇情 | 否 | 13 | 29 | 1508 | 3／3 | 119 |
| CH13 | 劇情 | 否 | 7 | 24 | 1306 | 3／3 | 112 |
| CH14 | 劇情 | 否 | 4 | 18 | 1307 | 3／3 | 112 |
| CH15 | 劇情 | 否 | 16 | 31 | 1446 | 3／3 | 118 |
| CH16 | 劇情 | 是 | 37 | 53 | 1882 | 4／4 | 127 |
| CH17 | 劇情 | 是，右移 16 | 32 | 65 | 1938 | 4／4 | 127 |
| CH18 | 劇情 | 是 | 46 | 60 | 2030 | 4／4 | 133 |
| CH19 | 劇情 | 是，右移 17 | 26 | 58 | 1887 | 4／4 | 126 |
| CH20 | 劇情 | 是 | 35 | 51 | 1914 | 4／4 | 129 |
| CH21 | 劇情 | 是，右移 18 | 37 | 72 | 1969 | 4／4 | 129 |
| CH22 | 劇情 | 是，右移 23 | 31 | 68 | 1943 | 4／4 | 132 |
| CH23 | 戰鬥 | 是 | 57 | 69 | 1511 | 3／3 | 136 |
| CH24 | 戰鬥 | 是 | 34 | 47 | 1371 | 3／3 | 123 |
| CH25 | 戰鬥 | 是 | 41 | 55 | 1501 | 3／3 | 127 |
| CH26 | 劇情 | 是，右移 28 | 27 | 69 | 1939 | 4／4 | 133 |
| CH27 | 劇情 | 是 | 35 | 50 | 2038 | 4／4 | 141 |
| CH28 | 戰鬥 | 是 | 29 | 42 | 1389 | 3／3 | 135 |
| CH29 | 戰鬥 | 是 | 42 | 56 | 1431 | 3／3 | 131 |
| CH30 | 戰鬥 | 是 | 50 | 61 | 1655 | 3／3 | 149 |

- 每個執行都讀完全部按鍵。地點選單與編成畫面的檢查點上 runtime_char 指標為 0 或指向 roster（可用長度 0xA00），只有事件已觸發旗標區塊依例外紀錄 `rebuild_info/records/exceptions/town-consumed-flags.md` 不比對；兩個戰場檢查點都是 play-active 1、回合 1、章節正確，戰場人數等於 `tests/saves/battle/chNN.sav` 的人數。
- 29 份涵蓋名單的聯集是 195 個遊戲函式，其中 62 個不在 CH01 三個戰場案例的涵蓋名單裡：讀城鎮欄位（`fd2_save_slot_selector_ui`）、章節轉場（`fd2_chapter_transition_menu`、`fd2_chapter_transition_with_intro`）、出戰編成（`fd2_run_recruitment_or_branch_screen`、`fd2_pin_required_char_to_party_slot1` 等）、29 章各自的 `_init`（CH19～CH21 共用一個），以及開場演出用到的傳送、震動、閃白等動畫。

## CH01 新遊戲

序章的 Enter 數 K = 117 由 `newgame.py probe` 決定：原版與重建版（`fixed 20000` turbo）都讀完 167 鍵、沒有讀不出的快照，都在已讀 124 鍵時第一次出現 play-active 1 且 runtime_char 已配置的快照，前段 7 鍵。抵達點之前的序章快照，章節依序是 0x20、0x1F（序章借用的章節號）與 0，play-active 都是 0，戰場陣列已配置。

`cases.py run ch01_new_game --cov`（`fixed 20000` turbo）的結果：125 鍵、長度 2605 tick，三個檢查點都判定，原版、重建版、涵蓋率版全部欄位一致（依例外紀錄不比對的部分除外），戰場上的種子是 0xF13D。

- 標題主選單上 runtime_char 指向標題 attract 的 0xA0 區塊、回合 0、選單隊伍人數 0。名單第 0 筆與事件已觸發旗標區塊三邊不同，依 `rebuild_info/records/exceptions/boot-title-heap-residue.md` 不比對。
- 兩個戰場檢查點的 play-active 1、回合 1、戰場人數 12、選單隊伍人數 4，與 CH01 戰場起點存檔相同。名單只有第 0 筆的 +0～+2 三邊不同，依 `new-game-roster-position-bytes.md` 不比對名單每筆的 +0～+4。
- 涵蓋名單 115 個函式，全部已在其他案例的名單裡：CH01 的戰場案例戰敗回到標題後，剩下的 Enter 會選 START 走進序章。這個案例另外提供開機後標題主選單與序章結束後戰場上判定過的檢查點。

## 涵蓋名單的現況

CH01 的三個戰場案例、CH01 新遊戲案例與 29 個城鎮到戰場案例有涵蓋名單；其餘戰場案例的名單由 `python tools/wgd/cases.py run --all --cov` 寫出。
