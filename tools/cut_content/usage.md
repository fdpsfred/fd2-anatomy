# cut_content 的用法

`survey.py`、`clue_list.py`（`passed-over` 除外）與 `entries.py` 需要 Ghidra 開著 FD2.LE（127.0.0.1:8089），只讀取，不改 Ghidra。`media.py` 不需要 Ghidra。參數寫錯時，四支工具都以結束碼 2 結束。

## survey.py：資料面的線索

```
python tools/cut_content/survey.py clues          # 重新產生線索清單與統計
python tools/cut_content/survey.py refs 道具       # 一種資源的每個項目與引用；省略名稱就是全部
```

`clues` 寫 `.scratch/src-ghidra-refine-run/cut_content_clues.tsv`（進版控）與 `workspace/cut_content/totals.tsv`（各種資源的項目數與線索數）；`refs` 寫 `workspace/cut_content/references.tsv`。`refs` 的資源名稱寫錯時會列出全部可用的名稱。

線索清單是 UTF-8、以 tab 分隔、第一列是欄名，可用 `csv.DictReader(f, delimiter="\t")` 讀。一列是一則線索；同一組、同一狀態的項目合併成一列。

| 欄 | 內容 |
| --- | --- |
| 來源 | 固定的字串 `第 69 張`，表示來自這項調查 |
| 函式或資料 | 項目所在的資料表（Ghidra 名稱）、遊戲檔或資料種類 |
| 位址 | Ghidra 位址 `0x...`，或 `檔名+0x檔案位移`；合併的列是第一個項目的位置 |
| 原文 | 哪些項目、為什麼認為沒有用到、項目的內容 |
| 資源種類 | 與 `totals.tsv` 的第一欄相同 |
| 狀態 | 見下表 |

| 狀態 | 意思 |
| --- | --- |
| 零引用 | 沒有任何引用 |
| 只被走不到的程式引用 | 引用它的函式或資料都不能從程式進入點走到；原文寫出函式名與指令位址，最多三處 |
| 玩家接觸不到 | 道具只有出場單位帶著而玩家沒有取得途徑，或法術只有電腦操作的單位使用 |
| 內容沒有被使用 | 程式會寫入或複製它，但從來不讀它的內容 |
| 內容是空的 | 沒有引用，也沒有內容 |
| 有引用但內容是空的 | 程式會讀到它，但內容是空的 |
| 判斷不出來 | 從 FD2.LE 與遊戲檔無法決定 |

## clue_list.py：合併的線索

```
python tools/cut_content/clue_list.py clues        # 每一則線索與它的桶，寫 workspace/cut_content/clues.tsv，印各來源的則數
python tools/cut_content/clue_list.py passed-over  # 設計紀錄「交出的事項」中字面上不像線索的，寫 workspace/cut_content/passed_over.md，要由人讀過
python tools/cut_content/clue_list.py batches      # 還沒有初判的線索分批寫成工作單 workspace/cut_content/batches/*.md，先刪除舊的工作單
python tools/cut_content/clue_list.py check        # 每則線索都有初判、候選條目與初判一致
python tools/cut_content/clue_list.py entries      # 做一次 check，沒有問題才填候選條目的「來源」與「初判者」欄
```

`check` 與 `entries` 列出問題，有問題就以結束碼 1 結束。分桶、編號與判斷的標準見 [`clue_rules.md`](clue_rules.md)。

線索的來源都在執行時讀取：

- `rebuild_info/records/functions/` 每份函式層級判斷的「痕跡候選」；
- `rebuild_info/records/data/` 設計紀錄的「交出的事項」中，字面上像線索的；
- 從程式進入點走不到的 `fd2_` 函式；
- `.scratch/src-ghidra-refine-run/` 的 `cut_content_clues.tsv`、`cut_content_added_clues.tsv`、`phase1_followups.tsv`（`tickets` 欄含 43 的列），以及 `issues/68-*.md` 的 Comments 中的交接事項。

線索編號由內容算出，所以來源的文字一改，編號就跟著變：`check` 會同時列出「沒有這則線索」的舊編號與「沒有結論」的新編號。判斷者重讀改過的線索，再更新初判的「線索」欄；判成候選的，候選條目的「線索」欄也要更新。

判斷的結果由判斷者寫在 `.scratch/src-ghidra-refine-run/`，都是 UTF-8、以 tab 分隔、第一列是欄名：

| 檔案 | 一列 | 欄 |
| --- | --- | --- |
| `cut_content_judged/*.tsv` | 一則線索的初判；一則線索講到幾件事時可以有幾列 | 線索、結論（候選或排除）、條目、初步分類、說明、依據、判斷者 |
| `cut_content_added_clues.tsv` | 判斷時另外發現的線索 | 來源、函式或資料、位址、原文 |
| `cut_content_candidates.tsv` | 一條候選條目 | 編號、初步分類、描述、起點、線索（以「、」分隔）、來源、初判者 |
| `cut_content_fdps.tsv` | 另一個遊戲的逆向專案 fdps-anatomy 的一條刪減內容，在本作有沒有對應的線索；只當檢查表，沒有工具讀它 | 編號、fdps 的內容、對照（有線索、新線索、fd2 沒有）、線索、結論、依據 |

## entries.py：條目的紀錄

每一條候選由判斷者驗證，紀錄在 `rebuild_info/records/cut_content/`，格式見 [`rebuild_info/records/_index.md`](../../rebuild_info/records/_index.md#cut_content條目編號md刪減與未用的條目)。

```
python tools/cut_content/entries.py dossier [C001 ...]   # 候選的描述、全部線索原文與初判，寫 workspace/cut_content/dossier/<編號>.md
python tools/cut_content/entries.py check [C001 ...]     # 點名紀錄；有問題就列出並以結束碼 1 結束
```

編號是候選清單的編號，不接受拆開後的 `C001a`；省略就是全部。`check` 指定編號時只檢查那幾份紀錄，省略時還會核對：

- 每一條候選都有紀錄，每份紀錄都在候選清單中；
- 結論是「成立」或「判斷不出來」的條目，在主題檔中恰好有一個 `### <編號> <名稱>` 標題，標題之後的第一行是 `分類：<分類>`，後面可以接 `｜` 與位置；名稱與分類同紀錄；
- `cut_content/_index.md` 的「總表」列出主題檔的每一條，連到它的主題檔，說明與紀錄的「白話」相同；
- 「排除清單」列出每一條不成立的條目，並附理由。

## media.py：條目的素材

```
python tools/cut_content/media.py make [units/c003-dato-0x4a.png ...]   # 依清單產生素材；省略檔名就是全部
python tools/cut_content/media.py check
```

清單是 [`cut_content/media/_index.md`](../../cut_content/media/_index.md#清單) 的表，一列是一個檔與產生它的 `tools/media_convert/convert.py` 參數。`make` 只寫清單上的檔，不刪除多出來的檔。`--root <資料夾>` 改用另一個含有 `cut_content/` 的資料夾，供測試使用。

`check` 核對清單、資料夾裡的檔（重新產生要逐 byte 相同）與各條目「素材」那一行，有不一致就列出並以結束碼 1 結束。那一行的寫法見 [`cut_content/_index.md`](../../cut_content/_index.md#條目的寫法)。

以下要由人核對：圖與說明是否相符、表格中列的項目，以及文字的說話者、換行與頁碼（`check` 只確認那一頁的字出現在條目或它連到的文件裡）。

## 測試

```
python tools/cut_content/test_cut_content.py   # 需要 Ghidra
python tools/cut_content/test_clue_list.py     # 需要 Ghidra
python tools/cut_content/test_entries.py       # 需要 Ghidra
python tools/cut_content/test_media.py         # 不需要 Ghidra
```

加 `-k 名稱` 只跑名稱相符的測試。`test_cut_content.py` 也要求 `cut_content_clues.tsv` 與重新產生的結果相同。
