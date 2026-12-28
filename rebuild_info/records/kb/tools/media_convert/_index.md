# tools/media_convert/_index.md

判斷者：agent
commit：2bd9a0c0d

## L3-3 1:51f03a17674a

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 取出一張圖、一組圖、一首樂曲或一個音效，存成 PNG、標準 MIDI 或 WAV | repo tools/media_convert/convert.py；run `python tools/media_convert/convert.py` 對十個可用的檔案各轉一項，都成功 | 保留 | |
| 只用標準庫，不需要 Ghidra | run 載入 convert.py 並轉檔後列出載入的模組，convert.py 匯入的都是標準庫與 repo 內的工具，而且沒有觸發 Ghidra 匯出；repo tools/kb_rollcall/facts.py | 保留 | |

## L5-10 6:d3084717c1e0

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| `convert()` 的參數、回傳值與兩種例外 | repo tools/media_convert/convert.py；repo tools/media_convert/pictures.py；repo tools/media_convert/midi.py；run 呼叫 `convert('FDMUS.DAT', 1)`，回傳含副檔名與內容的 `Media` | 保留 | |
| `from_words`、`items`、`blank` 供素材檢查使用 | repo tools/cut_content/media.py | 修改 | 新增；原來只列出 `convert()`，但改動另外三個函式也會影響 `tools/cut_content/` |
| 其他檔案的用途；測試需要 Pillow | repo tools/media_convert/rules.md；repo tools/media_convert/pictures.py；repo tools/media_convert/midi.py；repo tools/media_convert/wav.py；repo tools/media_convert/png.py；repo tools/media_convert/test_media_convert.py | 保留 | |

## L14-23 8:9749bfdd2a8e

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 三個轉檔指令 | run 三個指令都 exit 0（只把 `--out` 改到暫存資料夾），看圖分別是動畫的一格、標題底圖、拼好的火球 | 保留 | |
| 測試指令 | run `python tools/media_convert/test_media_convert.py`，exit 0，25 項全部通過 | 保留 | |
| 十進位與 0x 都可以，從 0 起算 | run `convert.py FDOTHER.DAT 30 3` 與 `0x1e 3` 輸出相同；repo tools/media_convert/convert.py | 保留 | |
| 預設寫到 workspace/media_convert/ | repo tools/media_convert/convert.py；run 印出 `convert.OUT`，並把它改指到暫存資料夾後執行 `main()`，檔名由遊戲檔名與編號組成 | 保留 | |
| `--palette` 是 FDOTHER.DAT 的條目編號，不給就用 rules.md 所列的；音效、樂曲與圖示檔不能指定 | repo tools/media_convert/convert.py；run 對 `FDOTHER.DAT 0x1f 0`、`FDMUS.DAT 1`、`FLAME.ICO` 指定 `--palette 0`，都拒絕並 exit 1 | 修改 | 補上不能指定調色盤的三種項目 |
| 結束碼 1 與 2 | run 空的曲目、沒有的編號 exit 1，編號 `abc`、`1-0` exit 2，`convert.py BG.DAT 1,2` 沒有 `--out` 也是 exit 2；repo tools/media_convert/convert.py | 修改 | 新增；原來沒有寫結束碼 |
| 範圍與清單合成一張，要指定 `--out`，只有圖可以合成 | run `convert.py FDSHAP.DAT 9 0x60-0x6F,0x72` 沒有 `--out` 時 exit 2，加上後成功，`FDOTHER.DAT 0x1f 0,1`（音效）exit 1；repo tools/media_convert/rules.md | 修改 | 補上音效與樂曲不能合成；排列規則改成連結 |

## L25-29 5:c56f31667e69

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| `--columns` 是每列幾張，不給就排成一列 | repo tools/media_convert/convert.py；repo tools/media_convert/pictures.py；run 火球以 4 欄輸出 4×4，不給時排成一列 | 保留 | |
| `--over` 把每張圖畫在同一個條目的這一張上；只有一個編號的檔案是同一個檔的這一條 | repo tools/media_convert/convert.py；run `convert.py FDOTHER.DAT 0x25 0,1 --over 1` 與 `convert.py BG.DAT 1,2 --over 0` 都成功，單張圖用 `--over` 時 exit 1 | 修改 | 原來只寫「同一個條目」，不適用於 `BG.DAT` 這類一條就是一張圖的檔案 |
| `--backdrop` 填沒有畫到的地方與 4 點寬的邊，單張圖也可以用 | repo tools/media_convert/pictures.py；run `convert.py FDOTHER.DAT 6 0x7d --backdrop 8`，看圖 | 保留 | |

## L31-40 10:b5874f8e03e7

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| FDOTHER.DAT 的編號與輸出 | repo tools/media_convert/convert.py；repo tools/cut_content/game_data.py；run 單張圖、動畫的格、字模、取樣各轉一項，單張圖多給格號、字模不給格號都拒絕 | 修改 | 輸出一欄原來漏了單張的圖 |
| DATO.DAT 是頭像與表情 0～3 | ghidra 0x1656F-0x1657C fd2_paint_portrait_to_dialog_area；run 用 python 解 DATO.DAT，每一筆都是 4 個畫格，`convert.py DATO.DAT 0 4` 拒絕 | 保留 | |
| FIGANI.DAT 的條目是形態 × 3，＋0 待機、＋1 攻擊、＋2 施法 | ghidra 0x2884C-0x28876 fd2_play_figani_char_intro_animation；ghidra 0x279DC-0x27A14 fd2_execute_special_attack_skill；src src/include/anim.h:38-41 | 保留 | |
| FDICON.B24 是形態與圖示 0～0xB | ghidra 0x1106A-0x1107A fd2_load_map_sprites_to_cache；run `convert.py FDICON.B24 0 0xb` 成功，`0 0xc` 拒絕 | 保留 | |
| FDSHAP.DAT 是圖磚組與圖磚 | ghidra 0x289E5-0x289FC fd2_play_figani_char_intro_animation；repo tools/cut_content/game_data.py；run `convert.py FDSHAP.DAT 0x09 0x60-0x6F --columns 4`，看圖 | 保留 | |
| BG.DAT、TAI.DAT、TITLE.DAT 給條目，輸出 PNG；FLAME.ICO 不給編號，輸出 PNG；FDMUS.DAT 給曲目，輸出 MIDI | run 各轉一項，都成功而且副檔名相符；repo tools/media_convert/convert.py | 保留 | |

## L42-42 1:f0b6f668c953

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 調色盤、換色表與空的條目不轉換 | run `convert.py FDOTHER.DAT 0`、`FDOTHER.DAT 3`、`FDMUS.DAT 0`、`FIGANI.DAT 2 0`，都說明原因並 exit 1；src src/include/rsrc.h:41 FDOTHER_PALETTE_REMAP_TABLES | 保留 | |
| 音色庫與音效驅動程式不轉換 | data SAMPLE.BNK+0x0-0x3F；data SAMPLE.AD+0x0-0x1F；data SB16.DIG+0x0-0xF；data OPL3.MDI+0x0-0xF；run `convert.py SAMPLE.BNK` 與 `SB16.DIG`，都 exit 1，用 md5 比對，SAMPLE.AD 與 SAMPLE.OPL 相同 | 修改 | 原來的音色庫只寫 `SAMPLE.BNK`，漏了 `SAMPLE.AD` 與 `SAMPLE.OPL`；驅動程式補上副檔名 |
| ANI.DAT 不支援，格式見 ani.md | run `convert.py ANI.DAT 0`，exit 1；src src/anim/aniend.c:120,241,413,527；repo resource_info/ani.md | 修改 | 原來稱為片頭與結局動畫，但它也有標題與第 21 章隱藏關解鎖的動畫，改稱全螢幕動畫；路徑改成連結 |
