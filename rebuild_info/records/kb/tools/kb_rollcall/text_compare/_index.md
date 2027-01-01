# tools/kb_rollcall/text_compare/_index.md

判斷者：agent
commit：2bd9a0c0d

## L3-3 1:eda427bef448

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 對象是兩個資料夾中由 FDTXT.DAT 解出的程式碼區塊 | run 對紀錄中有文字規則的 32 份文件（30 章、endgame_text.md、global_text.md）逐份執行 `text_compare.py`：全部零差異、exit 0 | 保留 | |
| 判斷者指定哪一筆與標題中的頁碼，腳本重新解碼逐行比對 | repo tools/kb_rollcall/text_compare/text_compare.py:29-44,79-126 | 修改 | 原寫判斷者寫「每個區塊對到哪一筆的哪一頁」；規則只寫筆號與標題樣式，頁碼由腳本從標題取出 |

## L5-7 3:04fdc9fa8821

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 資料夾只有 `text_compare.py`，點名的 `check` 也對每個規則執行它 | repo tools/kb_rollcall/text_compare/text_compare.py；repo tools/kb_rollcall/kb_rollcall.py:238；repo tools/kb_rollcall/compare_cli.py:18-31 | 保留 | |

## L9-15 5:c34f46c425f7

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 指令與 `--name` | run `text_compare.py chapters/chapter_04.md`，以及加上 `--name 對話`：都是零差異、exit 0；run `text_compare.py assets/text/endgame_text.md` 不加 `--name`：三條規則都執行 | 保留 | |
| 文件路徑的起點、`--docs`、`--records` | repo tools/kb_rollcall/compare_cli.py:42-49；run `text_compare.py --help` 列出這些選項 | 修改 | 原文沒有提這兩個選項與路徑的起點 |
| 不需要 Ghidra | repo tools/kb_rollcall/facts.py:131-142,164-167,219-221；run 執行多條規則後，`Facts` 的 Ghidra 匯出從未被取用 | 保留 | |
| 結束碼 | repo tools/kb_rollcall/compare_cli.py:50-69；repo tools/kb_rollcall/text_compare/text_compare.py:101-128；run 在記憶體中的第 4 章複本刪一頁、重複一頁、改一個字、縮短 `pages`，以及改錯 endgame_text.md 標題的 offset 與大小：逐項列出不同；run 對沒有紀錄的 README.md 與不存在的比對名稱執行：exit 1；run 紀錄複本加一個讀不出來的 toml 區塊：列出「紀錄格式」、exit 1 | 修改 | 原文漏了清單以外的頁、標題的 offset 與大小、沒有紀錄、沒有符合的規則、紀錄格式錯這幾種 exit 1 的情形 |
| 行數不同時只列第一個不同的行 | repo tools/kb_rollcall/text_compare/text_compare.py:118-126；run 刪掉一行說話者標記：列出一個不同的行與兩邊的行數 | 修改 | 原文沒有寫；不知道的話會以為整頁只有一處不同 |

## L19-28 9:6760c55ee767

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 規則寫在 `## 比對 <名稱>`，一個 `toml` 區塊，名稱不含空白也不重複 | repo tools/kb_rollcall/kb_doc.py:259-270 | 修改 | 補上名稱不能重複 |
| 範例規則（L21-28）能套用在第 4 章 | run 取出本檔的範例，以 `run_rule` 對 `chapters/chapter_04.md` 執行：7 頁 90 行零差異 | 修改 | 原文沒有說範例是哪一份文件的規則 |
| 範例的 `basis`：載入第 chapter_id + 1 筆，第 4 章的 chapter_id 是 3 | ghidra 0x1088D-0x108C4 fd2_load_chapter_battle_data；ghidra 0x51A43；src src/rsrc/rsrc.c:335-353 fd2_load_chapter_battle_data；data FDTXT.DAT[4] | 修改 | 原寫「本章 chapter_id = 3」，單看範例不知道是第幾章；asm 把參數加 1 當筆號，檔名字串是 FDTXT.DAT |

## L30-41 10:61b889960a79

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| `kind`、`basis`、`file`、`entry` | repo tools/kb_rollcall/compare_cli.py:20-22；repo tools/kb_rollcall/text_compare/text_compare.py:71-82；run `entry = 34`：報錯沒有第 34 筆 | 修改 | 補上筆號從 0 起 |
| `heading`、`nth` | repo tools/kb_rollcall/kb_doc.py:91-92,112-122；repo tools/kb_rollcall/text_compare/text_compare.py:90-97；run 複本有兩個「對話」標題：不寫 `nth` 就報錯，`nth = 1` 零差異 | 修改 | 補上下層標題也算在內、標題重複時一定要寫 `nth`、從 1 起 |
| `block` 要符合最近標題的全文，群組 `page` 是頁碼 | repo tools/kb_rollcall/text_compare/text_compare.py:84-102；repo tools/kb_rollcall/kb_doc.py:124-126；run `block` 沒有 `page` 群組：報錯 | 修改 | 補上頁碼從 0 起 |
| `offset`、`span` 與遊戲檔比對，範例樣式可用 | repo tools/kb_rollcall/text_compare/text_compare.py:111-114；repo tools/decoders/fdtxt_parser.py:158-191；run 以這個樣式比對 endgame_text.md 第 31 筆：46 頁零差異，改錯數字就列出不同 | 修改 | 補上 offset 從這一筆的開頭算起、大小包含結尾的 `[END]` |
| `pages` | repo tools/kb_rollcall/text_compare/text_compare.py:53-58,83,108-110,127-128；run `pages = [0, 1]`：其他 5 頁各列為一筆不同 | 修改 | 補上清單以外的頁也算不同 |
| 哪些欄位必寫、不認得的欄位報錯 | repo tools/kb_rollcall/text_compare/text_compare.py:26,71-76；run 少寫 `basis`、多寫一個欄位：都報錯 | 修改 | 原文沒有寫 |
| 標題後面有說明時的樣式 | run 對第 15 章執行：範例的簡單樣式缺 8 頁，這個樣式 14 頁零差異；repo chapters/chapter_15.md:188 | 保留 | |
| 不符合 `block` 的區塊不比對；好幾筆寫好幾個比對 | repo tools/kb_rollcall/text_compare/text_compare.py:95-101；run endgame_text.md 的三筆各有一條規則，零差異 | 保留 | |

## L45-48 4:d457966b3979

commit：7aec995ee

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 六個控制碼的名稱，文字、控制碼、換行與全形空格都要相同 | repo tools/kb_rollcall/text_compare/text_compare.py:23,128-138；repo tools/decoders/fdtxt_parser.py:197-208；ghidra 0x15FC4, 0x16050, 0x16086, 0x160A5, 0x16310, 0x16319 fd2_display_dialog_scene；run 行尾多一個全形空格、改一個字、`[LINE_ADVANCE]` 改成 `[PAGE_BREAK]`：各列出一筆不同 | 保留 | |
| 三個 `[EMBED_…]` 在文字行之中，其他控制碼單獨一行 | repo tools/kb_rollcall/text_compare/text_compare.py:33-44 | 修改 | 原文沒有寫各控制碼該寫在哪裡 |
| 字模對照表與 `〈NNNN〉` | repo tools/kb_rollcall/text_compare/text_compare.py:35-36；repo tools/decoders/fdtxt_parser.py:80-84；repo assets/tables/glyph_id_to_character.csv | 修改 | 補上 NNNN 是四位十六進位大寫的字模編號 |
| 說話者標記只確認位置，寫編號或人名都一樣 | repo tools/kb_rollcall/text_compare/text_compare.py:43,60-63；src src/dialog/dialog.c:175-280 fd2_display_dialog_scene；ghidra 0x16140, 0x1622A, 0x16367, 0x163E3 fd2_display_dialog_scene；run 把一個標記改成 `[0x27]`：零差異，拿掉方括號、刪掉標記、換成 `[END]`：都列出不同 | 保留 | |
| `[LINE_ADVANCE]` 可以整個區塊都不寫；其他位置的仍要寫，只寫一部分算不同 | repo tools/kb_rollcall/text_compare/text_compare.py:47-57,129-130；run `python tools/kb_rollcall/test_kb_rollcall.py Dialogue`，全部不寫時零差異、只寫一個時列出不同 | 修改 | 新增，`chapters/` 與 `assets/text/` 採用這個寫法 |

## L50-53 3:732e3d90a15d

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 引用這個比對的段落要另寫說話者的說法與證據 | repo tools/kb_rollcall/text_compare/text_compare.py:129-131；repo tools/kb_rollcall/kb_rollcall.py:170-181 | 保留 | |
| 說話者的紀錄 | repo rebuild_info/records/dialog_speakers/_index.md；repo rebuild_info/records/dialog_speakers/characters.tsv | 保留 | |
| `--check` 確認名稱與紀錄相同，只接受各章與 endgame_text.md | repo tools/decoders/fdtxt_dialog_decoder.py:33-34,66-107,110-124；run `fdtxt_dialog_decoder.py --check` 對 chapter_04.md 與 endgame_text.md：相同、exit 0，對 global_text.md：「不是有對話全文的文件」、exit 1；run `text_compare.py assets/text/global_text.md`：0 個說話者標記 | 修改 | 原寫可以用在任何 `<文件>`；`assets/text/global_text.md` 會失敗，而它本來就沒有說話者標記 |
