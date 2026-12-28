# tests/play — playthrough 整合測試的程式與資料

以腳本按鍵驅動重建版、在檢查點擷取畫面與狀態的測試，這裡放編進 replay 建置（`FD2RP.EXE`）的程式、場景與凍結的結果。
建置、執行、比對與挑選場景的工具及指令見 [`tools/fd2_play/_index.md`](../../tools/fd2_play/_index.md)；這個關卡能證明什麼、
與正式建置有什麼差別，見 [`rebuild_info/verification.md`](../../rebuild_info/verification.md)。

| 路徑 | 內容 |
| ---- | ---- |
| [`harness.md`](harness.md) | 腳本指令、輸出的檔案、`src/` 端的 hook、跳章存檔的限制。寫場景之前先讀 |
| `playharn.h` | `replay.c` 與 `capture.c` 共用的宣告 |
| `replay.c` | 讀腳本、注入按鍵、執行腳本指令 |
| `capture.c` | 在檢查點寫出畫面、調色盤與狀態 |
| `scenarios/*.json` | 場景定義：`script` 是腳本的各行；`sav`（起始存檔）與 `jump_chapter`（以這個 chapter_id 合成跳章存檔）可省略；帶 `oracle` 的另外比對傷害公式 |
| `golden/<場景>/` | 凍結的 `FBnn.BIN` 與 `STnn.BIN` |
| `functions/<場景>.txt` | 每個 golden 場景進入過的遊戲函式，依改動挑場景時使用。不要手動修改，寫入的時機與規則見 [`tools/fd2_play/usage.md`](../../tools/fd2_play/usage.md#golden-函式名單) |

三個程式檔只進 replay 建置，不進正式的 `FD2.EXE`。

## 場景

`run_all.py` 只跑有 golden 的場景。

| 名稱 | golden | 用途 |
| ---- | ------ | ---- |
| `boot` | 有 | 開機後第一次檢查鍵盤時（片頭動畫）擷取一次 |
| `ch01_intro` | 有 | 新遊戲：跳過片頭、選 START，擷取序章開場的三個畫面 |
| `continue_load` | 有 | 標題選單的三個選項，再以 CONTINUE 載入內建存檔（第 1 章戰場）並開系統選單 |
| `combat_move` | 有 | 載入內建存檔後移動游標，在空地上開系統選單 |
| `combat_attack` | 有，另有 `oracle` | 我方單位攻擊敵人，擷取攻擊前後；亂數種子由腳本固定 |
| `bootdown` | 無 | 確認比對器會報出差異：先送一個「下」再擷取，畫面應與 `boot` 的 golden 不同 |
| `atk_probe` | 無 | 逐步擷取選單位、移動、選攻擊到選目標的畫面，寫戰鬥場景時參考 |
| `ch05_jump` | 無 | 以跳章存檔載入第 5 章的戰場，是 `jump_chapter` 的範例 |

新增場景時以 `ch01_intro` 為範本：用 `KEY` 推進、用 `CAP` 擷取，以 `fb2png.py` 看過畫面後用 `compare.py --bless` 凍結。
