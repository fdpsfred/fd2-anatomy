# decoders — 遊戲資源檔的解碼器

把遊戲的資源檔解成可以讀的清單、文字、JSON 或未壓縮的圖。其他工具也匯入這裡的模組。只用 Python 標準庫，不需要 Ghidra；遊戲檔的位置由 [`tools/shared_cache/`](../shared_cache/_index.md) 決定。要把圖或樂曲轉成 PNG、MIDI 等通用格式，用 [`tools/media_convert/`](../media_convert/_index.md)。

## 解碼器

| 檔案 | 用途 | 資源格式 |
| --- | --- | --- |
| `dat_header_parser.py` | 列出以 `LLLLLL` 開頭的 `.DAT` 檔有幾筆、各筆的位移與大小。模組提供 `parse_dat_header()` 與 `read_dat_entry()` | [`overview.md`](../../resource_info/overview.md) |
| `rle_decoder.py` | 解 RLE 4-op 與 dialog-pixel 兩種像素編碼，把 FDOTHER.DAT 的一筆 RLE 圖輸出成圖檔。模組的函式見下節 | [`codecs.md`](../../resource_info/codecs.md) |
| `fdtxt_parser.py` | 列出 FDTXT.DAT 的各筆與各頁，把一頁拆成控制碼與字模編號 | [`fdtxt.md`](../../resource_info/fdtxt.md) |
| `fdtxt_dialog_decoder.py` | 輸出 FDTXT.DAT 一筆的對話全文，也能檢查或改寫各章文件與結局文字中的全文區塊。說話者的人名取自 `rebuild_info/records/dialog_speakers/` 的紀錄 | [`fdtxt.md`](../../resource_info/fdtxt.md) |
| `fdfield_event_decoder.py` | 列出 FDFIELD.DAT 各章的回合事件與對應的事件函式位址 | [`fdfield.md`](../../resource_info/fdfield.md) |
| `fdfield_char_spawn_decoder.py` | 列出各章的踩格事件、寶物與出場紀錄 | [`fdfield.md`](../../resource_info/fdfield.md) |
| `fdfield_layout_inspector.py` | 檢查 33 份戰場設定（`chapter_battle_setup`）的長度，統計各表用了幾項 | [`fdfield.md`](../../resource_info/fdfield.md) |
| `fdshap_decoder.py` | 把 FDSHAP.DAT 一組地形圖磚拼成一張圖，屬性表輸出成 JSON | [`fdshap.md`](../../resource_info/fdshap.md) |
| `dato_decoder.py` | 把 DATO.DAT 一個頭像的 4 個畫格並排輸出成一張圖 | [`dato.md`](../../resource_info/dato.md) |
| `fdicon_decoder.py` | 顯示 FDICON.B24 的檔頭與大小統計，把指定的小圖並排輸出成一張圖 | [`fdicon.md`](../../resource_info/fdicon.md) |
| `bg_tai_decoder.py` | 列出 BG.DAT 與 TAI.DAT 各筆的大小，把 BG.DAT 的一筆解成圖。不能解 TAI.DAT 的圖 | [`bg.md`](../../resource_info/bg.md)、[`tai.md`](../../resource_info/tai.md) |
| `fdmus_xmi_extractor.py` | 取出 FDMUS.DAT 的 XMI 樂曲，列出各章我方與敵方回合的曲目 | [`fdmus.md`](../../resource_info/fdmus.md) |

## 用法

```
python tools/decoders/dat_header_parser.py --list
python tools/decoders/dat_header_parser.py --file fd2_game_files/FDFIELD.DAT --entries
python tools/decoders/rle_decoder.py --decode-fdother 0x36 --sized --palette
python tools/decoders/fdtxt_parser.py --tokenize 1 0
python tools/decoders/fdtxt_dialog_decoder.py --idx 1
python tools/decoders/fdtxt_dialog_decoder.py --check --all
python tools/decoders/fdfield_event_decoder.py --chapter 1
python tools/decoders/fdfield_char_spawn_decoder.py --chapter 1
python tools/decoders/fdfield_layout_inspector.py --all
python tools/decoders/fdshap_decoder.py --shap-id 0
python tools/decoders/dato_decoder.py --samples 0,1,2
python tools/decoders/fdicon_decoder.py --samples 0,840,1679
python tools/decoders/bg_tai_decoder.py --decode-bg 0
python tools/decoders/fdmus_xmi_extractor.py --extract
```

其他旗標見各程式的 `--help`。

- 條目、頁、圖塊與頭像的編號從 0 起算，`--chapter` 的章號從 1 起算。`dat_header_parser.py --file` 的相對路徑從 repo 根目錄算起。
- 圖檔、樂曲與 JSON 預設寫到 `workspace/decoders/` 下各工具自己的子資料夾，可用 `--out-dir` 改（`rle_decoder.py` 與 `fdfield_layout_inspector.py` 是 `--out`）。`fdfield_layout_inspector.py` 加 `--json` 才寫檔。
- 圖檔是以顏色編號當灰階的 PGM。`fdshap_decoder.py` 另外輸出彩色的 PPM，`rle_decoder.py` 加 `--palette` 也會，兩者都用 FDOTHER.DAT 第 0 筆的調色盤。
- `fdtxt_dialog_decoder.py --idx` 沒有 `--out` 時印在畫面上。`--check` 有不同的區塊時 exit 1；`--update` 直接改寫文件。
- `dato_decoder.py` 與 `fdicon_decoder.py` 遇到檔案中沒有的編號時 exit 1，不寫檔。

## `rle_decoder.py` 的函式

| 函式 | 用途 |
| --- | --- |
| `rle_decode(src, max_pixels)` | 解沒有寬高檔頭的 RLE 4-op 資料 |
| `rle_decode_sized(stream)` | 解有寬高檔頭的 RLE 4-op 圖，回傳寬、高、像素與遮罩；遮罩為 0 的像素是透明的 |
| `dialog_pixel_decode(stream, num_pixels)` | 解 dialog-pixel 資料，不含寬高檔頭 |
| `load_vga_palette_6bit(raw768)` | 把 768 bytes 的 6-bit 調色盤換成 256 組 8-bit RGB |
| `write_pgm_indexed()`、`write_ppm_color()` | 寫出灰階 PGM、套用調色盤的彩色 PPM |
| `palette_to_color_ppm()` | 把一份調色盤畫成 16×16 格的色票 PPM |

## 測試

都讀真實的遊戲檔或專案中的檔案，執行方式寫在各檔開頭。

| 檔案 | 對象 |
| --- | --- |
| `test_fdfield_char_spawn_decoder.py` | `fdfield_char_spawn_decoder.py`，以及使用它的 `tools/kb_overhaul/` 與 `tools/chevt_audit/` 的工具 |
| `test_fdfield_layout.py` | `fdfield_event_decoder.py` 與 `fdfield_layout_inspector.py` |
| `test_fdtxt_parser.py` | `fdtxt_parser.py` 與它讀的字模清單 |
| `test_fdshap_decoder.py` | `fdshap_decoder.py` 的屬性位元名稱 |
| `test_fdmus_xmi_extractor.py` | `fdmus_xmi_extractor.py` 的回合曲目表 |
| `test_index_range.py` | `dato_decoder.py` 與 `fdicon_decoder.py` 遇到檔案中沒有的編號 |
