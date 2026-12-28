# media_convert — 遊戲檔的圖像、樂曲、音效轉成通用格式

從原版遊戲檔取出一張圖、一組圖、一首樂曲或一個音效，存成 PNG、標準 MIDI 或 WAV。知識庫要附素材時用。只用 Python 標準庫，不需要 Ghidra。

| 檔案 | 內容 |
| --- | --- |
| `convert.py` | 命令列，以及給其他程式用的 `convert(檔名, *編號, palette=None, columns=None, over=None, backdrop=None)`（回傳副檔名與檔案內容；不能轉就丟 `CannotConvert`，遊戲檔的內容不合規則就丟 `ValueError`）；`from_words`、`items`、`blank` 供 `tools/cut_content/` 的素材檢查使用 |
| [`rules.md`](rules.md) | 圖像編碼、調色盤、取樣率與樂曲時間換算的規則與 asm 依據 |
| `pictures.py`、`midi.py`、`wav.py`、`png.py` | 圖像解碼；XMI 轉 MIDI；WAV 與 PNG 的寫檔 |
| `test_media_convert.py` | 測試，讀真實的遊戲檔，需要 Pillow |

## 用法

```
python tools/media_convert/convert.py FDOTHER.DAT 0x1e 3
python tools/media_convert/convert.py FDOTHER.DAT 0x61 --palette 0x63 --out title.png
python tools/media_convert/convert.py FDSHAP.DAT 0x09 0x60-0x6F --columns 4 --out fireball.png
python tools/media_convert/test_media_convert.py
```

編號可以是十進位或 `0x` 開頭的十六進位，從 0 起算。沒有 `--out` 時寫到 `workspace/media_convert/`。`--palette` 是 `FDOTHER.DAT` 的條目編號，不給就用 `rules.md` 所列的調色盤；音效、樂曲與 `FLAME.ICO` 不能指定。不能轉換或不能寫檔時 exit 1，編號或參數寫錯格式，或合成一張時沒有給 `--out`，都是 exit 2。

編號寫成 `0x60-0x6F,0x72` 就把這些圖合成一張，要以 `--out` 指定輸出檔。只有圖可以合成。排列的規則見 [`rules.md`](rules.md#合成一張)。

| 參數 | 意思 |
| --- | --- |
| `--columns` | 合成一張時每列幾張；不給就全部排成一列 |
| `--over` | 合成一張時，每張圖都畫在同一個條目的這一張上（只有一個編號的檔案，是畫在同一個檔的這一條上） |
| `--backdrop` | 沒有畫到的地方與四周 4 點寬的邊填調色盤的這一色；單張圖也可以用 |

| 檔案 | 編號 | 輸出 |
| --- | --- | --- |
| `FDOTHER.DAT` | 條目、條目裡的第幾項（只有一張圖的條目不給） | 單張的圖、圖集與動畫的格、字模（第 0x04 條）是 PNG；音效庫的取樣是 WAV |
| `DATO.DAT` | 頭像、表情（0～3） | PNG |
| `FIGANI.DAT` | 條目（形態 × 3 ＋ 0 待機、1 攻擊、2 施法）、畫格 | PNG |
| `FDICON.B24` | 形態、圖示（0～0xB） | PNG |
| `FDSHAP.DAT` | 圖磚組、圖磚 | PNG |
| `BG.DAT`、`TAI.DAT`、`TITLE.DAT` | 條目 | PNG |
| `FLAME.ICO` | 不給 | PNG |
| `FDMUS.DAT` | 曲目 | MIDI |

不轉換的：調色盤與換色表（`FDOTHER.DAT` 第 0x03 條）、空的條目、音色庫（`SAMPLE.AD`、`SAMPLE.OPL`、`SAMPLE.BNK`）與音效驅動程式（`*.DIG`、`*.MDI`）。全螢幕動畫 `ANI.DAT` 也不支援（格式見 [`resource_info/ani.md`](../../resource_info/ani.md)）。
