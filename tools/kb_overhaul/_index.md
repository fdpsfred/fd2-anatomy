# tools/kb_overhaul/

KB 全面翻新（依 `src/` ground truth 徹底重寫知識庫）過程用的產生器。名稱一律取自遊戲檔 FDTXT.DAT 的名稱頁、不硬編；tile_pickup / 資料表語意皆對照 Ghidra + `src/` 已驗證結論。

| Script | 用途 |
|---|---|
| `gen_ch_encounters.py` | 從 FDFIELD.DAT 解出一章的出場紀錄、掉落與放在地圖上的寶物；建於 `tools/decoders/` 的解碼器，由 `gen_ch_section3.py` 使用，也可以寫成 JSON |
| `gen_ch_section3.py` | 產生各章「敵人配置」與「寶物」段的表格，依出場群組分列；名稱取自 FDTXT.DAT 的名稱頁。哪個函式在什麼時候放哪個群組不在資料裡，由寫章節文件的人補上 |
| `test_gen_ch_section3.py` | 名稱來源的測試；表格內容的測試在 `tools/decoders/test_fdfield_char_spawn_decoder.py` |
| `gen_ch_shops.py` | 由原版 FD2.LE 的 `data_fd2_chapter_town_metadata_table` 產各章「商店」段的 markdown；章與筆的對應見 `assets/tables/chapter_town_metadata.md` |
| `test_gen_ch_shops.py` | `gen_ch_shops.py` 的測試 |
| `rebase_row_addr.py` | 一次性：把 `assets/characters.md` / `assets/enemies.md` 逐列位址從跨版本 FD2.EXE 空間（Ghidra VA + 0x19014）rebase 回正典 Ghidra VA |

輸出目的地：`chapters/`（成品）與 `workspace/kb_overhaul/`（中繼 JSON / 證據；KB 不引用此 path）。
