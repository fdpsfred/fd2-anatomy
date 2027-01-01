# text_compare — 對話全文逐字比對

`chapters/` 與 `assets/text/` 中由 FDTXT.DAT 解出的對話與文字放在程式碼區塊裡。判斷者寫規則，指定這些區塊屬於 FDTXT.DAT 的哪一筆、標題中哪個數字是頁碼；腳本重新解碼那幾頁，逐行逐字比對。

| 檔案 | 內容 |
| --- | --- |
| `text_compare.py` | 比對；也由 `kb_rollcall.py check` 對紀錄中的每個規則執行 |

```
python tools/kb_rollcall/text_compare/text_compare.py <文件> [--name 比對名稱]
```

文件路徑從 repo 根目錄算起。`--name` 只跑一條規則，不寫就跑這份文件全部的文字規則；`--docs`、`--records` 改從別的資料夾讀文件與紀錄。不需要 Ghidra。

零差異 exit 0。有不同的行，有缺少、重複或不在 `pages` 之內的頁，標題的 offset 或大小不對，或規則套用不了時，逐項列出並 exit 1；找不到紀錄或符合的規則、紀錄有不合格式的地方，也是 exit 1。某一頁的行數不同時，只列出第一個不同的行與兩邊的行數。

## 規則

規則寫在該文件核對紀錄的 `## 比對 <名稱>` 一節，內容是一個 `toml` 區塊；名稱不含空白，在同一份紀錄中不重複。以 `chapters/chapter_04.md` 為例：

```toml
kind = "text"
basis = "fd2_load_chapter_battle_data 載入 FDTXT 第 chapter_id + 1 筆；第 4 章的 chapter_id 是 3"
file = "FDTXT.DAT"
entry = 4
heading = "對話"
block = 'Page (?P<page>\d+)'
```

| 欄位 | 內容 |
| --- | --- |
| `kind` | `"text"` |
| `basis` | 為什麼是這一筆 |
| `file`、`entry` | 遊戲檔與第幾筆，從 0 起 |
| `heading`、`nth` | 區塊都在這個標題底下，包括它的下層標題（不含 `#`，全文相同）；同樣的標題有好幾個時一定要以 `nth` 指定第幾個，從 1 起 |
| `block` | 正規表示式，要符合區塊上方最近的標題全文（不含 `#`）；群組 `page` 是頁碼，從 0 起。標題寫了 offset 與大小時加上群組 `offset`、`span`，也會與遊戲檔比對，例如 `'Page (?P<page>\d+)\s+\(offset (?P<offset>0x[0-9a-f]+), span (?P<span>\d+) bytes\)'`；offset 從這一筆的開頭算起，大小包含結尾的 `[END]` |
| `pages` | 應有的頁：`"all"`（預設，這一筆的全部）或頁碼的清單。底下出現清單以外的頁也算不同 |

`nth` 與 `pages` 可以不寫，其他欄位都要寫；寫了表中沒有的欄位會報錯。

標題後面有說明時（例如 `Page 0 (Init 含凱麗)`），`block` 寫成 `'Page (?P<page>\d+)(?: \(.*\))?'`。標題不符合 `block` 的程式碼區塊不比對，由判斷者核對。一份文件有好幾筆時，一筆寫一個比對。

## 比對什麼

- 文字、控制碼（`[LINE_ADVANCE]`、`[PAGE_BREAK]`、`[EMBED_LAST_ACTION_TEXT]`、`[EMBED_DROP_SWAP_TEXT]`、`[EMBED_NUMBER]`、`[END]`）與換行都要相同，全形空格也算。三個 `[EMBED_…]` 寫在文字行之中，其他控制碼各自單獨一行。
- `[LINE_ADVANCE]` 可以整個區塊都不寫（`chapters/` 與 `assets/text/` 的寫法）：文字行之後直接接文字行或說話者標記，就是一次 `LINE_ADVANCE`。出現在其他位置的仍然要寫；同一個區塊只寫一部分算不同。
- 字模對照用 `assets/tables/glyph_id_to_character.csv`；表中沒有的字模寫成 `〈NNNN〉`，NNNN 是四位十六進位大寫的字模編號。
- **說話者標記不比對寫法**：單獨一行、以方括號包住、不是上列控制碼的，就是說話者標記；只確認它出現在遊戲檔設定頭像的位置。標記寫的是頭像編號或人名都一樣。

標記寫的是誰由判斷者核對，所以引用這個比對的段落要另外寫一筆說話者的說法，證據有兩種：

- 說話者的紀錄（`rebuild_info/records/dialog_speakers/`）。
- `python tools/decoders/fdtxt_dialog_decoder.py --check <文件>`，確認文件寫的名稱與紀錄相同。它只接受各章文件與 `assets/text/endgame_text.md`；`assets/text/global_text.md` 的文字沒有說話者標記，不需要這一步。
