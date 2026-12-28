# tests/wgd — 整局差分的案例

整局差分（`tools/wgd/`）長期留存的輸入：案例表與按鍵排程，以及案例集執行後留下的區塊涵蓋名單。起始存檔在 `tests/saves/`。

| 要做的事 | 讀 |
| --- | --- |
| 了解各案例的值（回合數、右移次數、Enter 數、陣亡的隊員）為什麼這樣選、哪些檢查點判定不出來 | [`case_values.md`](case_values.md) |
| 看懂、產生或修改排程 | [`tools/wgd/schedules.md`](../../tools/wgd/schedules.md) |
| 跑案例、依改動挑案例、更新涵蓋名單 | [`tools/wgd/cases.md`](../../tools/wgd/cases.md) |

## 檔案

案例表與判斷者填的值：

| 檔案 | 內容 |
| --- | --- |
| `cases.tsv` | 案例表：案例名、存檔、排程 |
| `end_turn.tsv` | 「只按結束回合」每章的角落與回合數，附理由 |
| `town.tsv` | 「城鎮到戰場」每章有沒有出戰編成畫面、在編成畫面右移幾次、按幾次 Enter，附理由 |
| `case_values.md` | 上面兩張表與其他案例的值的取值依據 |

排程與它們的案例。排程都由 `tools/wgd/` 的產生器寫出，要改內容時改上面的值或產生器再重寫，不要手改：

| 排程 | 案例 | 存檔 | 產生器 |
| --- | --- | --- | --- |
| `end_turn/chNN.sched` | `chNN_end_turn`，30 章各一個 | `tests/saves/battle/chNN.sav` | `endturn.py write`，讀 `end_turn.tsv` |
| `battle_macro_1.sched`、`battle_macro_2.sched` | `chNN_macro_1`、`chNN_macro_2`，30 章共用這兩份 | `tests/saves/battle/chNN.sav` | `macro.py --seed 1`（或 `2`）`--keys 2000` |
| `town/chNN.sched` | `chNN_town`，CH02～CH30 各一個 | `tests/saves/town/` 中持有該章的存檔 | `town.py write`，讀 `town.tsv` |
| `ch01_new_game.sched` | `ch01_new_game` | `tests/saves/battle/ch01.sav`（新遊戲路徑不讀它） | `newgame.py write --enters 117` |
| `town_menu/chNN.sched` | `chNN_town_menu`，有城鎮的 23 章（CH02～CH22、CH26、CH27）各一個 | 同 `chNN_town`；CH07 用執行時衍生的陣亡存檔 | `townmenu.py write` |

`blocks/<案例>.txt` 是每個案例的區塊涵蓋名單，`cases.py select` 依它挑案例。開頭的註解行也記著案例的鍵數與長度（BIOS tick）；`cases.py list` 會列出每個案例的長度與進入的函式數。名單由合併佇列與里程碑以 `cases.py merge-lists` 寫入，不要手改；格式、寫入規則與過期記錄的處理見 [`tools/wgd/cases.md`](../../tools/wgd/cases.md)。
