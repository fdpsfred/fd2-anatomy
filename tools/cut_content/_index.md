# cut_content — 刪減與未用的線索

[`GLOSSARY.md`](../../GLOSSARY.md#刪減與未用)「刪減與未用」條目的工具，有四部分：調查遊戲檔與執行檔的資料中有哪些內容沒有任何遊戲路徑會用到（`survey.py`）、合併各種來源的線索（`clue_list.py`）、點名條目的紀錄（`entries.py`）、產生與檢查條目的素材（`media.py`）。工具只產生線索與素材、檢查有沒有漏，不判斷線索成不成立，也不判斷它屬於哪一類。

條目本身在 [`cut_content/`](../../cut_content/_index.md)，驗證條目的紀錄在 `rebuild_info/records/cut_content/`。

## 平常要用的

改了 `cut_content/` 的主題檔、總表、素材，或 `rebuild_info/records/cut_content/` 的紀錄之後，下面兩個指令都要以結束碼 0 結束：

```
python tools/cut_content/entries.py check
python tools/cut_content/media.py check
```

前者需要 Ghidra 開著 FD2.LE，後者不需要。各指令的輸入、輸出、檢查的項目與結束碼見 [`usage.md`](usage.md)。

| 檔案 | 內容 |
| --- | --- |
| [`usage.md`](usage.md) | 四支命令列工具的用法，以及它們讀寫的檔案的格式 |
| [`reference_rules.md`](reference_rules.md) | 每種資源怎樣才算「被引用」，與它的 asm 依據 |
| [`clue_rules.md`](clue_rules.md) | 合併的線索怎麼分桶與編號，判成候選或排除的標準 |
| `survey.py` | 命令列：資料面的線索清單、各種資源的統計、逐項的引用 |
| `clue_list.py` | 命令列：收集各來源的線索、分桶、產生判斷用的工作單、核對初判與候選條目 |
| `entries.py` | 命令列：產生驗證一條候選用的工作單、點名條目紀錄，並核對 `cut_content/` 的主題檔與索引 |
| `media.py` | 命令列：從遊戲檔產生 `cut_content/media/` 的素材，並檢查清單、素材與條目一致 |
| `rules_graphics.py`、`rules_text.py`、`rules_units.py`、`rules_sound.py` | 各種資源的引用規則 |
| `story.py`、`units.py` | 每張地圖會放置的出場組與會觸發的事件；會上場的形態與它們的道具、法術 |
| `program.py`、`game_data.py` | FD2.LE 的指令、呼叫引數、可到達的函式與資料表；遊戲檔的解析 |
| `kinds.py` | 項目、引用與狀態的記帳 |
| `test_cut_content.py`、`test_clue_list.py`、`test_entries.py`、`test_media.py` | 測試，依序對應 `survey.py`、`clue_list.py`、`entries.py`、`media.py` |
