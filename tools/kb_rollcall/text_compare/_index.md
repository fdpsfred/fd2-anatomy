# text_compare — 對話全文逐字比對

`chapters/` 與 `assets/text/` 的程式碼區塊中，由 FDTXT.DAT 解出的對話與文字，由判斷者寫每個區塊對到哪一筆的哪一頁，腳本重新解碼並逐行逐字比對。

| 檔案 | 內容 |
| --- | --- |
| `text_compare.py` | 比對；也由 `kb_rollcall.py check` 對紀錄中的每個規則執行 |

```
python tools/kb_rollcall/text_compare/text_compare.py <文件> [--name 比對名稱]
```

零差異 exit 0；有不同的行、缺頁、重複的頁、規則套用不了就列出並 exit 1。不需要 Ghidra。

## 規則

規則寫在該文件核對紀錄的 `## 比對 <名稱>` 一節，內容是一個 `toml` 區塊；名稱不含空白：

```toml
kind = "text"
basis = "fd2_load_chapter_battle_data 載入 FDTXT 第 chapter_id + 1 筆；本章 chapter_id = 3"
file = "FDTXT.DAT"
entry = 4
heading = "對話"
block = 'Page (?P<page>\d+)'
```

| 欄位 | 內容 |
| --- | --- |
| `kind` | `"text"` |
| `basis` | 為什麼是這一筆 |
| `file`、`entry` | 遊戲檔與第幾筆 |
| `heading`、`nth` | 區塊都在這個標題底下（不含 `#`，全文相同）；同樣的標題有好幾個時以 `nth` 指定第幾個 |
| `block` | 正規表示式，要符合區塊上方最近的標題全文；群組 `page` 是頁碼。標題寫了 offset 與大小時加上群組 `offset`、`span`，也會與遊戲檔比對，例如 `'Page (?P<page>\d+)\s+\(offset (?P<offset>0x[0-9a-f]+), span (?P<span>\d+) bytes\)'` |
| `pages` | 應有的頁：`"all"`（預設，這一筆的全部）或頁碼的清單 |

標題後面有說明時（例如 `Page 0 (Init 含凱麗)`），`block` 寫成 `'Page (?P<page>\d+)(?: \(.*\))?'`。標題不符合 `block` 的程式碼區塊不比對，由判斷者核對。一份文件有好幾筆時，一筆寫一個比對。

## 比對什麼

- 文字、控制碼（`[LINE_ADVANCE]`、`[PAGE_BREAK]`、`[EMBED_LAST_ACTION_TEXT]`、`[EMBED_DROP_SWAP_TEXT]`、`[EMBED_NUMBER]`、`[END]`）與換行都要相同，全形空格也算。沒有對應字元的字模寫成 `〈NNNN〉`。字模對照用 `assets/tables/glyph_id_to_character.csv`。
- **說話者標記不比對寫法**：單獨一行、以方括號包住、不是上列控制碼的，就是說話者標記；只確認它出現在遊戲檔設定頭像的位置。標記寫的是頭像編號或人名都一樣。標記寫的是誰由判斷者核對，所以引用這個比對的段落要另外寫一筆說話者的說法與證據：說話者的紀錄（`rebuild_info/records/dialog_speakers/`），以及 `python tools/decoders/fdtxt_dialog_decoder.py --check <文件>` 確認文件寫的名稱與紀錄相同。
