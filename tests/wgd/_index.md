# tests/wgd — 整局差分的案例

整局差分（`tools/wgd/`）長期留存的輸入：案例表與按鍵排程，以及案例集執行後留下的涵蓋名單。存檔在 `tests/saves/`。排程寫法見 `tools/wgd/_index.md`「排程」，戰場案例的組成見同文件「戰場案例」。

| 檔案 | 內容 |
| --- | --- |
| `cases.tsv` | 案例表（案例名、存檔、排程）：30 章各三個戰場案例，`chNN_end_turn`、`chNN_macro_1`、`chNN_macro_2`，都從 `tests/saves/battle/chNN.sav` 出發 |
| `battle_macro_1.sched`、`battle_macro_2.sched` | 戰場隨機選單巨集，種子 1 與 2，`tools/wgd/macro.py --seed N --keys 2000` 的輸出（2015 鍵 39 個行動、2047 鍵 40 個行動）；所有章共用 |
| `end_turn.tsv` | 「只按結束回合」每章的角落與回合數，附理由 |
| `end_turn/chNN.sched` | `tools/wgd/endturn.py write` 依 `end_turn.tsv` 寫出的 30 份排程 |
| `coverage/<案例>.txt` | 涵蓋名單：`tools/wgd/cases.py run --cov` 寫出，原版讀完全部鍵、涵蓋率版每個檢查點都與原版一致的案例才有；內容是排程摘要與鍵數、案例長度（原版讀完全部鍵時的 BIOS tick，見 `tools/wgd/_index.md`「輸出」的 `done_tick`），以及涵蓋率版進入過的遊戲函式 |

## 只按結束回合的回合數

每章以原版跑一次 20 回合（`endturn.py probe`，左上角，`fixed 20000` turbo）決定：30 章在戰敗前的每一次結束回合都讓回合數加一，沒有角落被單位擋住的情況。我方在敵方回合全滅的 14 章，回合數取「之後的檢查點是標題主選單」的那一次結束回合（以 runtime_char 指標指向標題 attract 的 0xA0 區塊確認），排程到戰敗後的標題為止；其餘 16 章跑滿 20 回合戰鬥仍在進行，回合數取上限 20，讓每個案例的執行時間有上限。標題主選單上的 play-active 旗標與回合數是戰敗前的舊值。

各章的值與理由在 `end_turn.tsv`。

## 驗收結果

CH01 的三個案例以 `cases.py run --cov`（`fixed 20000` turbo）跑原版、重建版與涵蓋率版，兩份巨集另以原版 `fixed 50000` turbo 再跑：

| 案例 | 鍵數 | 長度（tick） | 檢查點（判定／全部） | 涵蓋名單 |
| --- | --- | --- | --- | --- |
| `ch01_end_turn` | 559 | 6353 | 7／7 | 198 個函式 |
| `ch01_macro_1` | 2015 | 25271 | 39／41 | 250 個函式 |
| `ch01_macro_2` | 2047 | 24291 | 42／42 | 233 個函式 |

- 原版對重建版、原版對涵蓋率版、`fixed 20000` 對 `fixed 50000` 的原版，判定的檢查點全部欄位逐 byte 一致。`ch01_macro_1` 沒判定的兩個檢查點（k=1757、1809）落在戰敗後從標題重新進入戰場的過程中（play-active 為 0），狀態在靜置窗口內仍在變化；k=1757 只有 `fixed 20000` 的原版穩定，所以不判定。
- `ch01_end_turn` 第 5 回合的敵方回合中我方全滅，最後兩個檢查點在標題主選單；`ch01_macro_1` 在第 1704 鍵時同樣在戰敗後的標題主選單，之後的鍵從標題重新讀檔。這三個檢查點的 runtime_char 區塊依例外紀錄 `rebuild_info/records/exceptions/title-attract-runtime-char.md` 不比對，其他欄位照常比對。
- 三份涵蓋名單的聯集是 254 個遊戲函式，含讀檔（`fd2_load_save_and_init_engine`）、四角選單（`fd2_settings_menu_input_step`）、目標選擇（`fd2_wait_for_action_target_input`）、魔法與道具選單（`fd2_spell_selection_menu_main`、`fd2_item_command_menu_dispatch`）、敵方回合（`fd2_enemy_turn_action_dispatcher`）與戰敗（`fd2_play_game_over_sequence`）。

目前只有這三個案例有涵蓋名單；其餘案例的名單由 `python tools/wgd/cases.py run --all --cov` 寫出。
