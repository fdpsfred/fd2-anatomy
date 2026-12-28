# 轉換規則與依據

位址是 FD2.LE 的位址。

## 圖像

### 編碼

RLE 4-op、dialog-pixel、raw 三種編碼的內容見 [`resource_info/codecs.md`](../../resource_info/codecs.md)。資源檔沒有記載一張圖用哪一種，遊戲由繪圖函式決定；工具取「剛好在資料結尾畫完」的那一種，依 RLE、dialog-pixel、raw 的順序找。RLE 另外要求每一列都剛好結束在指令的邊界。

- 遊戲檔的每一張圖都至少有一種編碼符合。
- RLE 與 raw 都符合的只有 `FDOTHER.DAT` 第 0x05 條第 0x25、0x28、0x30、0x33、0x7D、0x80 格與第 0x0E 條第 0x1E、0x1F 格，它們由 `fd2_blit_indexed_sprite_rle` 畫，所以是 RLE。
- dialog-pixel 與 raw 都符合時，兩者解出的像素相同。
- 遊戲不會畫出來的圖（例如第 0x05 條第 0x3A 格、第 0x06 條第 0x7D 格、第 0x62 條），編碼與透明只有這裡的規則可以依據，是推論。第 0x60、0x61 條有看來是畫它們的程式（`fd2_render_password_screen` 0x34010 用 24×24 的 RLE 畫圖塊，數字取第 0x40～0x49 個，與第 0x60 條的排列吻合；底圖是 64,000 byte，與解碼後的第 0x61 條一樣大），但沒有程式呼叫它，所以這兩條是它的素材也是推論。

| 圖 | 資料的開頭 |
| --- | --- |
| `FDOTHER.DAT` 的單張圖與圖集、`DATO.DAT`、`BG.DAT`、`TAI.DAT`、`TITLE.DAT` | 寬、高各 2 byte |
| `FDOTHER.DAT` 的動畫（`anim_sheet`）、`FIGANI.DAT` | 9 byte 的 `anim_frame`，再接寬、高 |
| `FDSHAP.DAT`、`FDICON.B24`、`FDOTHER.DAT` 第 0x01 與 0x60 條 | 沒有寬高，固定 24×24 的 RLE（`fd2_tile_blit_24x24_passthrough` 0x4DEDA） |

`anim_frame` 裡的繪製位置（`draw_x`、`draw_y`）在單張的 PNG 裡看不到，圖就是那一格自己的大小；合成一張時會用到。

### 透明

- RLE：跳過的像素與間隔填色的空隙是透明。
- dialog-pixel 與 raw：值 0 是透明。這兩種編碼各有透明與不透明的繪圖函式，但以不透明方式畫的圖都沒有值 0 的像素，所以一律當透明不會有差別。

### 字模

`FDOTHER.DAT` 第 0x04 條的字，依 `fd2_blit_glyph_1bpp_with_outline`（0x4EA2A，見 [`program_info/dialog.md`](../../program_info/dialog.md#畫字-fd2_blit_glyph_1bpp_with_outline--0x4ea2a)）畫出本體與陰影，本體蓋過陰影。遊戲遇到第 0x0A 字只填背景、不畫字，工具仍照字模畫出來。陰影會到格子左邊一欄與下面一列，所以輸出是 17×17。顏色是對話文字的 0xCD 與 0x4C（`src/include/dialog.h` 的 `DIALOG_TEXT_FILL_COLOR`、`DIALOG_TEXT_SHADOW_COLOR`），背景透明。

### 調色盤

`FDOTHER.DAT` 的調色盤每色 3 byte，每個 0～63；換成 8-bit 是 `v × 4 ＋ v ÷ 16`，這是工具的選擇，讓 63 成為 255。

| 圖 | 調色盤（`FDOTHER.DAT` 條目） | 依據 |
| --- | --- | --- |
| 下列以外的全部 | 0x00 `FDOTHER_BASE_PALETTE` | `src/life/main.c` 開新遊戲與讀檔時載入，地圖、選單、戰鬥與結局都沿用 |
| 第 0x07 條 | 0x08 | `src/anim/aniend.c` 標題選單 |
| 第 0x45～0x49 條 | 0x65 | 同上，標題的捲動畫面 |
| 第 0x4A、0x4B 條 | 0x4C | 同上，片頭的公司標誌，與捲動快結束時插入的圖（`FDOTHER_ATTRACT_CLOSING_IMAGE`） |
| 第 0x64 條 | 0x63 | 同上，捲動開始不久插入的圖（`FDOTHER_ATTRACT_OPENING_IMAGE`） |
| 第 0x3A 條 | 0x39 | 同上，結局的製作人員名單 |
| `TITLE.DAT` | 0x08 | 沒有程式用它。內容與第 0x07 條相同，所以用同一條；是推論 |
| 第 0x60、0x61、0x62 條 | 0x00 | 沒有程式載入它們。用 0x00 時圖的顏色合理；是推論。第 0x61 條用到的顏色在 0x00、0x63、0x66 裡都相同 |

- 地圖上的 0xE0～0xEF 會循環變色（`src/gfx/palette.c`），PNG 用調色盤裡原本的顏色。
- 第 0x66 條是標題捲動時閃光用的調色盤，可以用 `--palette 0x66` 指定。

### 合成一張

- 圖依編號的順序由左到右、由上到下排列；每一格都一樣大，剛好放得下其中的每一張圖。
- 有 `anim_frame` 的圖依 `draw_x`、`draw_y` 放在格子裡，所以同一段動畫的各格保持在畫面上的相對位置（`src/include/anim.h`）。其他的圖靠左上角。
- `FDSHAP.DAT` 的圖磚相接，拼起來就是地圖上的樣子；其他的圖間隔 4 點，間隔是透明。
- `--over` 把每張圖依 `draw_x`、`draw_y` 畫在同一個條目的底圖上，再排列。
- `--backdrop` 在排好之後，把透明的地方填上指定的顏色，四周再加 4 點寬的同色邊。它不是遊戲的內容，只是讓白色的圖在白底網頁上看得到。
- 只能合成調色盤相同的圖。

### PNG

索引色，像素值就是遊戲的顏色編號，256 色全部寫入。有透明的圖，透明像素用「沒有不透明像素用到的最小編號」。影像資料不壓縮：壓縮結果會隨 zlib 版本不同，不壓縮才能保證每台機器產生相同的檔案。

`FLAME.ICO` 用圖示檔自己的 16 色與遮罩。

## 音效

`FDOTHER.DAT` 的 LLLLLL 子封存檔，除了第 0x07、0x0C、0x3F 條是圖集，其餘是音效庫；一個取樣是相鄰兩個 offset 之間的全部 byte。

`fd2_play_sfx_with_handle`（0x25A96）與 `fd2_play_sfx_sample_from_bank`（0x25B45）只設定取樣的位址、長度與次數，格式與取樣率是 `AIL_init_sample` 的預設值，由 `AIL_internal_init_sample_inner` 寫入：

| 欄位 | 值 | 意思 |
| --- | --- | --- |
| +0x34（0x411F0） | 0 | 8-bit 單聲道 |
| +0x38（0x411F7） | 0 | 無號 |
| +0x3C（0x411FE） | 0x2B11 | 11025 Hz |

8-bit WAV 也是無號，取樣原封不動寫入。長度是奇數時依 RIFF 的規定在後面補一個 0，不算在取樣長度裡。

## 音樂

規則是 AIL 的定時器中斷 `AIL_internal_sequence_timer_isr`（0x42F20）實際播放的行為，輸出是播放一遍的結果。

### 時間

- 中斷每秒 120 次（`AIL_internal_init_runtime_defaults` 0x3F9DF 的預設值，遊戲沒有改）。計時器的週期與除數都取整，實際快不到萬分之一，MIDI 用 120。
- 中斷一次是 XMI 的一個時間單位，也是 MIDI 的一個 tick：每四分音符 60 tick、速度 500000 µs。
- 小於 0x80 的 byte 是等待的單位數，相鄰的相加；0 也會佔一個單位（0x43049）。
- XMI 的速度事件（0x51）只用來算拍子與小節（0x43181），不影響事件的時間，所以不能當成 MIDI 的速度。拍號照抄，但小節長度跟著 MIDI 的固定速度走；原曲速度不是 500000 µs 的曲目，在樂譜軟體裡小節線的位置會不對，播放不受影響。

### 事件

| XMI | MIDI |
| --- | --- |
| note on，後面接長度 | note on，並在「長度」個單位後加 note off（力度 0）；長度 0 當成 1（0x42FDE～0x43008） |
| program change、pitch bend、控制器 | 照抄 |
| 拍號 0x58、調號 0x59 | 照抄 |
| 速度 0x51、port 0x21 | 同一時間的文字事件 `XMIDI tempo: N us per quarter note`、`XMIDI port: N` |
| 結尾 0x2F | 仍在響的音加 note off；延音踏板（控制器 64）還踩著的聲道送 0（`AIL_internal_stop_sequence_inner` 0x44480）；然後是 MIDI 的結尾 |

同一時間裡，先是到期的 note off，再是新的事件，與中斷的處理順序相同。

- 循環播放的曲目在遊戲裡到結尾會立刻從頭開始，MIDI 只有一遍。
- AIL 把控制器 7（音量）乘上曲目音量 ÷ 127（0x42830）；曲目音量在音樂開啟時最後都是 127，所以照抄。
- 除了曲目 16（轉職）與 17（復活）以外，遊戲播放時會花 2 秒淡入（`fd2_set_bgm_track_with_fade` 0x25977），這不寫進 MIDI。
- `TIMB` 區塊列出需要的音色，不是事件，不轉。
- AIL 對控制器 6、0x6C～0x70、0x73～0x77 有特別的處理（0x42630；0x70 是在結尾歸零，0x444F4）。遊戲的曲目沒有這些控制器，也沒有 SysEx、按鍵壓力、聲道壓力或獨立的 note off；工具遇到就報錯。同時發聲的音超過 32 個時 AIL 會停止播放（0x433F0），工具也報錯；遊戲的曲目沒有這種情形。
