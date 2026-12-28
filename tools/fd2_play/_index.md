# tools/fd2_play — 以腳本按鍵驅動重建版的測試工具

建置 replay 版（`FD2RP.EXE`）、在 DOSBox-X 中跑場景、把擷取的畫面與狀態跟凍結的結果（golden）或傷害公式比對，也用來產生戰場起點存檔。

| 想做的事 | 去處 |
| --- | --- |
| 旗標、輸出、結束碼與各工具的限制 | [`usage.md`](usage.md) |
| 場景清單，新增場景 | [`tests/play/_index.md`](../../tests/play/_index.md) |
| 腳本指令、擷取檔的格式、跳章存檔的限制 | [`tests/play/harness.md`](../../tests/play/harness.md) |
| 這個關卡能證明什麼、什麼時候要跑、什麼時候可以重新凍結 | [`rebuild_info/verification.md`](../../rebuild_info/verification.md) |

## 檔案

| 檔案 | 用途 |
| --- | --- |
| `build_replay.py` | 建置 `FD2RP.EXE`；`--cov` 建涵蓋率版 |
| `run_play.py` | 跑一個場景，收集擷取檔 |
| `compare.py` | 擷取檔與 golden 或另一次執行比對；`--bless` 凍結成 golden |
| `expect.py` | 以遊戲的公式預算物理攻擊的傷害，與擷取的 HP 減少量比對 |
| `run_all.py` | 跑多個 golden 場景並逐一比對，可依改動挑場景 |
| `golden_cov.py` | golden 函式名單：查詢、挑場景、寫入、改名 |
| `fb2png.py` | 把擷取的畫面轉成 PNG，寫場景與除錯時用來看畫面 |
| `st_dump.py` | 把擷取的狀態印成可讀的欄位 |
| `gen_scenario.py` | 遊戲存檔的加解密與檢查碼，合成跳章存檔；其他工具也匯入它解讀存檔 |
| `gen_battle_saves.py` | 產生 30 章的戰場起點存檔 |
| `sweep_chapters.py` | 逐章載入跳章存檔，檢查會不會停住或當掉 |
| `test_golden_cov.py` | `golden_cov.py` 與 `run_all.py` 挑場景的測試 |
| `usage.md` | 各工具的用法細節與 golden 函式名單的規則 |

## 常用指令

```
python tools/fd2_play/build_replay.py                          # 改 src/ 或 tests/play/ 的程式後重建
python tools/fd2_play/run_play.py --scenario boot              # 跑一個場景
python tools/fd2_play/fb2png.py   --scenario boot              # 轉成 PNG 看畫面
python tools/fd2_play/st_dump.py  workspace/fd2_play/run/boot/ST00.BIN   # 看狀態欄位
python tools/fd2_play/compare.py  --scenario boot --bless      # 凍結成 golden
python tools/fd2_play/expect.py   --scenario combat_attack     # 比對傷害公式
python tools/fd2_play/run_all.py                               # 跑全部 golden 場景
python tools/fd2_play/run_all.py boot combat_move              # 只跑指定的場景
python tools/fd2_play/run_all.py --changes <compare.json> --build      # 只跑進入受影響函式的場景（compare.json 是 tools/code_compare/ 的輸出）
python tools/fd2_play/golden_cov.py select fd2_calculate_combat_hit_outcome            # 查函式被哪些場景進入
```

建置與執行的輸出都在 `workspace/fd2_play/`。

## golden 函式名單

每個 golden 場景有一份 `tests/play/functions/<場景>.txt`，列出它進入過的遊戲函式，用來依改動挑選要跑的場景。
格式、挑選與寫入的規則見 [`usage.md`](usage.md#golden-函式名單)。
