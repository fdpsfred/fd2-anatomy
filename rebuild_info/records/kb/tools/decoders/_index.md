# tools/decoders/_index.md

判斷者：agent
commit：268fe462c

## L3-3 1:3ae188af0d06

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 解成清單、文字、JSON 或未壓縮的圖，其他工具也匯入這裡的模組 | repo tools/decoders/dat_header_parser.py；repo tools/kb_overhaul/gen_ch_encounters.py；repo tools/dialog_speakers/speakers.py；run 十二支解碼器各執行一次以上，都 exit 0 | 修改 | 原寫「archive parser 加各遊戲資源檔解碼器」，補上輸出是什麼 |
| 只用 Python 標準庫，不需要 Ghidra | run 匯入全部解碼器後列出載入的模組，標準庫以外只有 repo 內的 `shared_cache`、`expect`、`speakers` 與解碼器自己 | 修改 | 新增；原來沒有寫需求 |
| 遊戲檔的位置由 shared_cache 決定 | repo tools/shared_cache/shared_cache.py:104-108；repo tools/decoders/rle_decoder.py | 修改 | 新增；原來沒有寫遊戲檔從哪裡讀 |
| 要 PNG、MIDI 時用 media_convert | repo tools/media_convert/convert.py | 修改 | 新增；兩個資料夾都能輸出圖與樂曲，指引要用哪一個 |

## L7-20 14:1eccade44cc9

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| `dat_header_parser.py` 列出筆數、位移與大小，提供兩個函式 | repo tools/decoders/dat_header_parser.py；repo resource_info/overview.md；run `python tools/decoders/dat_header_parser.py --list`，11 個檔都讀得出來 | 保留 | |
| `rle_decoder.py` 解兩種像素編碼 | ghidra 0x4E68C-0x4E6F4 fd2_rle_blit_sprite；ghidra 0x4E916-0x4E92B fd2_decode_dialog_pixel_byte；repo resource_info/codecs.md；run `python tools/decoders/rle_decoder.py --self-test` 通過 | 改成連結 | 原來在這裡重複寫 command byte 的四種操作與適用資源，正本是 `resource_info/codecs.md`；命令列只能輸出 RLE 圖，也寫明 |
| 攤平成一個游標的解法適用於真實資料 | run 用 python 逐列檢查 BG.DAT 46 張、TAI.DAT 40 張、FDICON.B24 1680 張、FDSHAP.DAT 8256 塊與 FIGANI.DAT 264 筆的第一格，每列都恰好在寬度處結束，DATO.DAT 544 個畫格都解出 6400 個像素 | 保留 | |
| `fdtxt_parser.py` 列出各筆與各頁，拆成控制碼與字模編號 | repo tools/decoders/fdtxt_parser.py；run `fdtxt_parser.py` 的 `--info`、`--header`、`--dump-entry 1`、`--pages 1`、`--tokenize 1 0`，都 exit 0 | 保留 | |
| `fdtxt_dialog_decoder.py` 輸出全文、檢查或改寫各章文件與結局文字，人名取自紀錄 | repo tools/decoders/fdtxt_dialog_decoder.py；repo tools/dialog_speakers/speakers.py；run `python tools/decoders/fdtxt_dialog_decoder.py --check --all`，31 份都相同 | 保留 | |
| `fdfield_event_decoder.py` 列出回合事件與事件函式位址 | ghidra 0x51B91 data_fd2_chapter_event_handler_table；run 以 Ghidra 的 360 bytes 比對程式中的 90 個位址，全部相同；run `--chapter 1`、`--all`、`--dump-opcodes` 都 exit 0 | 保留 | |
| `fdfield_char_spawn_decoder.py` 列出踩格事件、寶物與出場紀錄 | ghidra 0x10D6C-0x10FCB fd2_init_runtime_char_for_battle；src src/include/field.h:118 chapter_battle_setup；run `--chapter 1`、`--all`、`--no-pickup --chapter 5` 都 exit 0 | 修改 | 原來只寫出場紀錄，沒有寫也列出踩格事件與寶物 |
| `fdfield_layout_inspector.py` 檢查 33 份設定的長度並統計項數 | repo tools/decoders/fdfield_layout_inspector.py；run `--all` 列出 33 份，`--chapter 5` 印出 JSON | 修改 | 原寫「各章」，實際還包括結局與兩張序章地圖 |
| `fdshap_decoder.py` 拼成一張圖、屬性表輸出成 JSON | repo resource_info/fdshap.md；run `--list` 與 `--shap-id 0`，寫出 PGM、PPM 與 JSON | 改成連結 | 原來在這裡重複寫圖磚檔的位元組版面，正本是 `resource_info/fdshap.md` |
| `dato_decoder.py` 把 4 個畫格並排 | repo resource_info/dato.md；run `--list` 與 `--samples 0,1,2,50,100`，輸出 320×80 的圖 | 改成連結 | 原來在這裡重複寫畫格的格式，正本是 `resource_info/dato.md` |
| `fdicon_decoder.py` 顯示檔頭與統計，把小圖並排輸出 | repo tools/decoders/fdicon_decoder.py；run `--info` 與 `--samples 0,840,1679` | 修改 | 原來只寫是解碼器與張數，補上輸出；張數見 `resource_info/fdicon.md` |
| `bg_tai_decoder.py` 列出兩個檔的大小，只能解 BG.DAT | repo tools/decoders/bg_tai_decoder.py；run `--list`、`--decode-bg 0`、`--tai-summary` 都 exit 0 | 修改 | 原寫背景都是 320×100；實際有 2 筆是 320×101、1 筆是 318×100、10 筆是 10×3 的空白圖，尺寸交給 `resource_info/bg.md` |
| `fdmus_xmi_extractor.py` 取出樂曲、列出各章回合曲目 | ghidra 0x51E63 data_fd2_audio_per_chapter_player_turn_bgm_track；ghidra 0x51E81 data_fd2_audio_per_chapter_enemy_turn_bgm_track；run `--list`、`--extract`（取出 15 首）、`--bgm-table` 都 exit 0 | 修改 | 補上回合曲目表 |

## L24-39 16:626a42ff8c04

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 十四個指令 | run 十四個指令都 exit 0（寫檔的以 `--out`／`--out-dir` 改到暫存資料夾） | 修改 | 新增；原來只叫人看 `--help`，沒有任何範例 |

## L41-47 6:59858c08d07e

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 其他旗標見 `--help` | run 十二支解碼器各加 `--help`，都 exit 0 | 保留 | |
| 編號從 0、章號從 1 起算；`--file` 的相對路徑從 repo 根目錄算起 | repo tools/decoders/dat_header_parser.py；repo tools/decoders/fdfield_event_decoder.py；run `--file FDOTHER.DAT` 找不到檔案而失敗，`--file fd2_game_files/FDOTHER.DAT` 成功，`fdfield_event_decoder.py --chapter 31` exit 1 | 修改 | 新增；程式開頭的範例原來少了資料夾，照著跑會失敗 |
| 預設寫到 `workspace/decoders/` 下各自的子資料夾，可以改 | run 印出七支工具的預設輸出路徑，都在這個資料夾之下；repo tools/decoders/rle_decoder.py；repo tools/decoders/fdfield_layout_inspector.py | 修改 | 原寫「所有檔案輸出」，但對話全文只寫到 `--out` 指定的檔案；補上改路徑的旗標與 `--json` 才寫檔 |
| PGM 是灰階，兩支工具也輸出 PPM，用 FDOTHER.DAT 第 0 筆的調色盤 | repo tools/decoders/fdshap_decoder.py；repo tools/decoders/rle_decoder.py；run 兩支工具都寫出 `.pgm` 與 `.ppm` | 修改 | 原來只在個別工具提到，合成一句 |
| `--idx` 印在畫面上；`--check` 不同時 exit 1；`--update` 改寫文件 | repo tools/decoders/fdtxt_dialog_decoder.py | 修改 | 新增結束碼與預設輸出 |
| dato_decoder.py 與 fdicon_decoder.py 遇到檔案中沒有的編號時 exit 1，不寫檔 | repo tools/decoders/dato_decoder.py；repo tools/decoders/fdicon_decoder.py；run `python tools/decoders/test_index_range.py`，2 項 OK | 修改 | 原來印出訊息後仍是 exit 0，fdicon_decoder.py 還會寫出全黑的圖；已修正 |

## L51-58 8:afe8085faf69

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 六列函式的參數、回傳值與用途 | repo tools/decoders/rle_decoder.py；run `--self-test` 涵蓋三個解碼函式，`--decode-fdother 0x36 --sized --palette` 用到調色盤與兩個寫檔函式，另以 python 呼叫 `palette_to_color_ppm()`，得到 256×256 的色票 | 保留 | 由檔案清單移到自己的一節 |

## L62-71 9:4ee93923ae66

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 讀真實遊戲檔或專案中的檔案，執行方式在各檔開頭 | repo tools/decoders/test_fdfield_char_spawn_decoder.py；repo tools/decoders/test_fdtxt_parser.py；repo tools/decoders/test_fdshap_decoder.py | 修改 | 新增 |
| 各測試檔的對象 | repo tools/decoders/test_index_range.py；repo tools/decoders/test_fdfield_char_spawn_decoder.py；repo tools/decoders/test_fdfield_layout.py；repo tools/decoders/test_fdtxt_parser.py；repo tools/decoders/test_fdshap_decoder.py；repo tools/decoders/test_fdmus_xmi_extractor.py | 保留 | |

## 刪除

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| rle_blit 適用的資源「皆 round-trip render 驗證」 | repo tools/decoders/rle_decoder.py | 刪除 | 專案中沒有把圖重新編碼的程式，這個驗證無法重現；真實資料改以逐列檢查確認 |
