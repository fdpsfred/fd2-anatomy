# FD2.TMP — 地圖小圖快取的暫存檔

FD2.TMP 是記憶體中地圖小圖快取（指標 `data_fd2_map_sprite_cache @ 0x53A61`）的完整複本，固定 0x32A00（207,360）bytes。
它是遊戲執行時自己產生的暫存檔，不是隨遊戲提供的資源：每場戰鬥載入時都會先重寫，之後才會讀取，所以上次執行留在磁碟上的內容不會被用到。

## 何時寫入

下列兩個函式在小圖載入快取之後，以 `fopen("FD2.TMP", "wb")` 清空舊檔，再把整塊快取寫進去。寫入的長度固定，與快取用了多少無關。

| 函式 | 時機 |
| --- | --- |
| `fd2_place_spawn_group_and_dump_tmp @ 0x10B4E` | 每次讓一個出場群組進場之後。章節的戰場載入時以出場群組 0 呼叫一次，之後由各章的開場、事件與結束劇情呼叫 |
| `fd2_load_save_and_init_engine @ 0x10010` | 讀取戰場存檔，依存檔中的單位重建快取之後 |

城鎮、轉職、選擇出戰隊員等處也會重建快取，但不寫 FD2.TMP。

## 何時讀回

`fd2_restore_map_sprite_cache_from_tmp @ 0x29117` 重新配置 0x32A00 bytes，把整個檔案讀進去。
它由三個演出函式在結尾呼叫：`fd2_play_full_combat_cinematic @ 0x28A6C`、`fd2_play_spell_cast_sequence @ 0x2A6BD` 與 `fd2_execute_special_attack_skill @ 0x276EC`。
這些演出開始時會釋放地圖小圖快取，結束後直接讀回 FD2.TMP，不必再從 FDICON.B24 逐一載入。
結局的劇情對戰也用 `fd2_play_full_combat_cinematic`，但不釋放快取，也不讀回。

寫入與讀回都不檢查檔案是否開啟成功。

## 內容佈局

| 位移 | 內容 |
| --- | --- |
| 0x000–0x77F | 位移表：40 格 × 12 張 × 4 byte（int32） |
| 0x780 起 | 各格的小圖資料，依載入順序緊接排列 |

- 一格放一個形態（`form_id`）的 12 張小圖，也就是 4 個面向各 3 張。格號是載入的順序，不是 `form_id`；每一格是哪個形態只記在記憶體的 `data_fd2_resource_map_sprite_cache_form_id_list @ 0x53B17`，檔案裡沒有。
- 位移從檔案開頭（也就是快取開頭）算起。第 `slot` 格第 `n` 張的位移在 `(slot × 12 + n) × 4`。
- 小圖資料與 FDICON.B24 中的相同，編碼見 [codecs.md 的「24×24 圖塊」](codecs.md#2424-圖塊)。
- 還沒用到的格與最後一筆資料之後的空間沒有意義：配置快取時不清為 0，內容是記憶體中原有的值。

## 相關

- FDICON.B24 的格式見 [fdicon.md](fdicon.md)。
- 快取的載入流程見 [program_info/rsrc.md](../program_info/rsrc.md)。
