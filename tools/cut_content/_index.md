# cut_content — 刪減與未用的線索

`GLOSSARY.md`「刪減與未用」條目的線索工具。目前有資料面的調查：遊戲檔與執行檔資料表中，沒有任何遊戲路徑會用到的內容。工具只產生線索，不判斷線索成不成立、屬於哪一類。

| 檔案 | 內容 |
| --- | --- |
| `survey.py` | 命令列：線索清單、各種資源的統計、逐項的引用 |
| [`reference_rules.md`](reference_rules.md) | 每種資源怎樣才算「被引用」，與它的 asm 依據 |
| `rules_graphics.py`、`rules_text.py`、`rules_units.py`、`rules_sound.py` | 各種資源的規則 |
| `story.py`、`units.py` | 每張地圖會放置的出場組與會觸發的事件；會上場的形態與它們的道具、法術 |
| `program.py`、`game_data.py` | FD2.LE 的指令、呼叫引數、可到達的函式與資料表；遊戲檔的解析 |
| `kinds.py` | 項目、引用與狀態的記帳 |
| `test_cut_content.py` | 測試，讀真實的遊戲檔 |

## 用法

需要 Ghidra 開著 FD2.LE（127.0.0.1:8089）。不改 Ghidra 與知識庫。

```
python tools/cut_content/survey.py clues          # 重新產生線索清單
python tools/cut_content/survey.py refs 道具       # 一種資源的每個項目與引用；省略名稱就是全部
python tools/cut_content/test_cut_content.py
```

`clues` 寫 `.scratch/src-ghidra-refine-run/cut_content_clues.tsv`（進版控）與 `workspace/cut_content/totals.tsv`；`refs` 寫 `workspace/cut_content/references.tsv`。

## 線索清單的格式

UTF-8、以 tab 分隔、第一列是欄名，可用 `csv.DictReader(f, delimiter="\t")` 讀。一列是一則線索；同一組、同一狀態的項目合併成一列。

| 欄 | 內容 |
| --- | --- |
| 來源 | 固定是「第 69 張」 |
| 函式或資料 | 項目所在的資料物件（Ghidra 名稱）或遊戲檔 |
| 位址 | Ghidra 位址 `0x...`，或 `檔名+0x檔案位移`；合併的列是第一個項目的位置 |
| 原文 | 哪些項目、為什麼認為沒有用到、項目的內容 |
| 資源種類 | 與 `totals.tsv` 的第一欄相同 |
| 狀態 | 見下表 |

「只被走不到的程式引用」的列，原文裡寫有引用它的函式名與位址，可以和同一函式的程式面線索放在一起。

| 狀態 | 意思 |
| --- | --- |
| 零引用 | 沒有任何引用 |
| 只被走不到的程式引用 | 引用它的函式都不能從程式進入點走到 |
| 玩家接觸不到 | 只有電腦操作的單位使用，玩家拿不到、學不到，也沒有交給玩家操作的單位帶著 |
| 內容沒有被使用 | 程式會寫入或複製它，但從來不讀它的內容 |
| 內容是空的 | 沒有引用，也沒有內容 |
| 有引用但內容是空的 | 程式會讀到它，但內容是空的 |
| 判斷不出來 | 從 FD2.LE 與遊戲檔無法決定 |
