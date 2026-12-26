# cut_content — 刪減與未用的線索

`GLOSSARY.md`「刪減與未用」條目的線索工具，有四部分：資料面的調查（`survey.py`，遊戲檔與執行檔資料表中沒有任何遊戲路徑會用到的內容）、合併各種來源的線索清單（`clue_list.py`），條目紀錄的點名（`entries.py`），以及條目素材的產生與檢查（`media.py`）。工具只產生線索與素材、核對有沒有漏，不判斷線索成不成立、屬於哪一類。

| 檔案 | 內容 |
| --- | --- |
| `clue_list.py` | 命令列：收集各來源的線索、分桶、產生判斷用的工作單、核對初判與候選條目 |
| `entries.py` | 命令列：產生驗證一條候選用的工作單、點名條目紀錄，並核對 `cut_content/` 的主題檔與索引 |
| `media.py` | 命令列：從遊戲檔產生 `cut_content/media/` 的素材，並檢查清單、素材與條目一致 |
| `survey.py` | 命令列：線索清單、各種資源的統計、逐項的引用 |
| [`reference_rules.md`](reference_rules.md) | 每種資源怎樣才算「被引用」，與它的 asm 依據 |
| [`clue_rules.md`](clue_rules.md) | 合併的線索怎麼分桶與編號，判成候選或排除的標準 |
| `rules_graphics.py`、`rules_text.py`、`rules_units.py`、`rules_sound.py` | 各種資源的規則 |
| `story.py`、`units.py` | 每張地圖會放置的出場組與會觸發的事件；會上場的形態與它們的道具、法術 |
| `program.py`、`game_data.py` | FD2.LE 的指令、呼叫引數、可到達的函式與資料表；遊戲檔的解析 |
| `kinds.py` | 項目、引用與狀態的記帳 |
| `test_cut_content.py` | 資料面調查的測試，讀真實的遊戲檔 |
| `test_clue_list.py` | 線索清單的測試 |
| `test_entries.py` | 條目紀錄點名的測試 |
| `test_media.py` | 素材檢查的測試，讀真實的遊戲檔 |

## 用法

需要 Ghidra 開著 FD2.LE（127.0.0.1:8089）。不改 Ghidra 與知識庫。

```
python tools/cut_content/survey.py clues          # 重新產生線索清單
python tools/cut_content/survey.py refs 道具       # 一種資源的每個項目與引用；省略名稱就是全部
python tools/cut_content/test_cut_content.py
```

`clues` 寫 `.scratch/src-ghidra-refine-run/cut_content_clues.tsv`（進版控）與 `workspace/cut_content/totals.tsv`；`refs` 寫 `workspace/cut_content/references.tsv`。

## 資料面線索的格式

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

## 合併的線索清單

```
python tools/cut_content/clue_list.py clues        # 每一則線索與它的桶，寫 workspace/cut_content/clues.tsv，印各來源的則數
python tools/cut_content/clue_list.py passed-over  # 設計紀錄「交出的事項」中字面上不像線索的，要由人讀過
python tools/cut_content/clue_list.py batches      # 還沒有初判的線索分批寫成工作單
python tools/cut_content/clue_list.py check        # 每則線索都有初判、候選條目與初判一致
python tools/cut_content/clue_list.py entries      # 通過 check 後，填候選條目的「來源」與「初判者」欄
python tools/cut_content/test_clue_list.py
```

來源都在執行時讀取：函式層級判斷的「痕跡候選」、`phase1_followups.tsv` 分給第 43 張的事項、設計紀錄的「交出的事項」、第 68 張 Comments 的交接、`cut_content_clues.tsv`、`cut_content_added_clues.tsv`（判斷時另外發現的線索），以及從程式進入點走不到的 `fd2_` 函式。

來源改了，線索編號就跟著變，`check` 會列出要重判的線索。分桶、編號與判斷的標準見 [`clue_rules.md`](clue_rules.md)。

以下檔案在 `.scratch/src-ghidra-refine-run/`，都是 UTF-8、tab 分隔、第一列欄名：

| 檔案 | 一列 | 欄 |
| --- | --- | --- |
| `cut_content_judged/*.tsv` | 一則線索的初判；排除的桶與理由也在這裡 | 線索、結論（候選或排除）、條目、初步分類、說明、依據、判斷者 |
| `cut_content_added_clues.tsv` | 判斷時另外發現的線索 | 來源、函式或資料、位址、原文 |
| `cut_content_fdps.tsv` | fdps-anatomy（另一個遊戲，只當檢查表）的一條，與 fd2 有沒有對應的線索 | 編號、fdps 的內容、對照（有線索、新線索、fd2 沒有）、線索、結論、依據 |
| `cut_content_candidates.tsv` | 一條候選條目 | 編號、初步分類、描述、起點、線索（以「、」分隔）、來源、初判者 |

## 條目的紀錄

每一條候選由判斷者驗證，紀錄在 `rebuild_info/records/cut_content/`，格式見 [`rebuild_info/records/_index.md`](../../rebuild_info/records/_index.md) 的 `cut_content/` 一節。

```
python tools/cut_content/entries.py dossier [C001 ...]   # 候選的描述、全部線索原文與初判，寫 workspace/cut_content/dossier/
python tools/cut_content/entries.py check [C001 ...]     # 點名紀錄；省略編號就是全部，並核對候選清單與 cut_content/
python tools/cut_content/test_entries.py
```

`cut_content/` 的核對：成立的條目在主題檔中恰好有一個 `### <編號> <名稱>` 標題，標題之後的第一行是 `分類：<分類>`，後面可以接 `｜` 與位置；名稱與分類同紀錄。索引的「總表」列出每一條成立的條目並連到它的主題檔，「排除清單」列出每一條不成立的條目與理由。

## 條目的素材

```
python tools/cut_content/media.py make [units/c003-dato-0x4a.png ...]   # 依清單產生素材；省略檔名就是全部
python tools/cut_content/media.py check
python tools/cut_content/test_media.py
```

不需要 Ghidra。清單是 [`cut_content/media/_index.md`](../../cut_content/media/_index.md) 的表，一列是一個檔與產生它的 `tools/media_convert/convert.py` 參數。`make` 只寫清單上的檔，不刪除多出來的檔。

`check` 在下列情形列出問題並 exit 1：

- 清單與資料夾裡的檔不同，或重新產生的內容與檔案不是逐 byte 相同；
- 檔名開頭的條目沒有引用這個檔，或文件引用了清單上沒有的檔；
- 條目「素材」那一行寫到的圖或音效，條目沒有附上。整筆是空的、全部透明的與調色盤不必附；
- 「素材」那一行寫到的 `FDTXT.DAT` 的頁，全文不在條目裡，也不在條目連到的文件裡。

只讀「素材」那一行，寫法見 [`cut_content/_index.md`](../../cut_content/_index.md#條目的寫法)；括號裡的字與後面的表格不讀。圖的內容與說明相不相符，要由人看過。
