# tools/kb_overhaul/

從原版遊戲檔產生各章文件（`chapters/chapter_NN.md`）「敵人配置」、「寶物」、「商店」三段的 markdown，寫章節文件時當底稿，或用來核對文件裡的表格。角色、單位與道具的名稱取自 FDTXT.DAT 的名稱表。只讀遊戲檔與 repo 的檔案，不需要 Ghidra，也不會改章節文件。

| 檔案 | 用途 |
|---|---|
| `gen_ch_section3.py` | 產生「敵人配置」與「寶物」兩段，單位依陣營與出場群組分列 |
| `gen_ch_encounters.py` | 解出一章的出場紀錄、擊倒單位的掉落與地圖上的寶物，供 `gen_ch_section3.py` 使用，也可以寫成 JSON。解碼用 [`tools/decoders/`](../decoders/_index.md)，地圖上的寶物位置用 `tools/chevt_audit/enum_live_consequence.py` |
| `gen_ch_shops.py` | 產生「商店」段。章與城鎮資料的對應見 [`chapter_town_metadata.md`](../../assets/tables/chapter_town_metadata.md) |
| `test_gen_ch_section3.py` | `gen_ch_section3.py` 讀取名稱的測試。出場紀錄、掉落與寶物的測試在 `tools/decoders/test_fdfield_char_spawn_decoder.py` |
| `test_gen_ch_shops.py` | `gen_ch_shops.py` 的測試 |

## 用法

```
python tools/kb_overhaul/gen_ch_section3.py --chapter 5
python tools/kb_overhaul/gen_ch_shops.py --chapter 5
python tools/kb_overhaul/gen_ch_encounters.py --chapter 5 --write-json
python tools/kb_overhaul/test_gen_ch_section3.py
python tools/kb_overhaul/test_gen_ch_shops.py
```

- 章號從 1 起算。`gen_ch_section3.py` 與 `gen_ch_shops.py` 不加 `--chapter` 就是全部 30 章；`gen_ch_encounters.py` 要全部時加 `--all`。
- `gen_ch_section3.py` 與 `gen_ch_shops.py` 預設印在畫面上。加 `--write` 改成寫到 `workspace/kb_overhaul/section3/chNN.md` 與 `workspace/kb_overhaul/shops/chNN.md`，每章一個檔；加 `--check` 只確認每一章都產生得出來。
- `gen_ch_encounters.py` 加 `--write-json` 才輸出，寫到 `workspace/kb_overhaul/encounters/chNN.json`；不加時只檢查紀錄的筆數。
- 出場群組在什麼時候由哪個函式放到戰場上，遊戲資料裡沒有，要由寫章節文件的人讀該章的程式補上。
