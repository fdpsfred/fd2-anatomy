# AIL 公開函式的執行行為

使用 AIL 音效程式庫時需要知道的行為，都由原版執行檔的 asm 確認；驅動程式的部分由遊戲附的 `.DIG` 檔反組譯確認。
函式清單見 [`inventory.md`](inventory.md)，呼叫慣例見 [`calling_convention.md`](calling_convention.md)。

## 安裝驅動程式

先呼叫 `AIL_startup`，再用下列兩種方法之一安裝驅動程式。安裝成功時傳回驅動程式的 handle，失敗時傳回 0，
錯誤訊息的文字寫在 `data_ail_diagnostic_message_scratch_buffer`（0x541F4）。

### 路線 A：由 INI 檔安裝（遊戲用的方法）

```c
HMDIDRIVER hmdi = AIL_install_MDI_INI();
HDIGDRIVER hdig = AIL_install_DIG_INI();
```

兩個函式分別讀目前目錄的 `MDI.INI` 與 `DIG.INI`，再安裝檔案中指定的驅動程式。

### 路線 B：自己讀 INI 檔

```c
char buf[280];   /* AIL_API_read_INI 成功時寫入 0x118 = 280 bytes */
HDIGDRIVER hdig = 0;
if (AIL_API_read_INI(buf, "DIG.INI"))
    hdig = AIL_install_DIG_driver_file(buf + 0x80, buf + 0x100);
```

`AIL_install_DIG_INI` 內部做的就是這兩步，所以結果相同；要改用別的檔名，或在安裝前修改設定時才需要路線 B。

### 硬體設定的來源

驅動程式依下面的次序嘗試各組設定，每一組都實際檢查硬體，第一組通過的就採用：

1. 傳入的設定，也就是 INI 檔的內容。
2. 驅動程式指定的環境變數；Sound Blaster 系列的 `.DIG` 驅動程式用的是 `BLASTER`。
3. 驅動程式內建的每一組預設值。偏好設定 16（0x5434C）是 1 時才嘗試，`AIL_startup` 把它設成 1，遊戲沒有更改。

每一組中沒有指定的欄位（數位音效是負值，音樂是小於 1）都換成驅動程式內建的第一組預設值，所以 INI 檔沒有指定的欄位不會換成環境變數的值。

全部不通過就安裝失敗。數位音效的錯誤訊息是「Digital sound hardware not found」，遊戲這時照常進行，只是沒有音效。

本專案使用的 `DIG.INI` 指定 `SB16.DIG`，`IRQ`、`DMA_8_BIT`、`DMA_16_BIT` 都是 −1。這個驅動程式檢查硬體的方式是：

- 重設音效卡，DSP 版本低於 4.00 就不通過；
- 從音效卡的 mixer 暫存器 0x80、0x81 讀出 IRQ 與 DMA，蓋過傳入的值；
- 播放一小段無聲的資料，35 次垂直回掃之內沒有收到中斷就不通過。

所以 `SB16.DIG` 不使用 INI 檔與 `BLASTER` 的 IRQ、DMA，`BLASTER` 中只讀 `A`（I/O 位址）。
`SBPRO.DIG` 與 `SBLASTER.DIG` 也讀 `BLASTER` 的 `I` 與 `D`，但音效卡的 DSP 是 4.00 以上時，同樣以 mixer 暫存器的值為準。

## `AIL_API_read_INI` 寫入的內容

| 位移 | 大小 | 欄位 |
|---|---|---|
| 0x000 | 128 | 裝置名稱（`DEVICE`） |
| 0x080 | 128 | 驅動程式的檔名（`DRIVER`） |
| 0x100 | 2 | I/O 位址（`IO_ADDR`，十六進位） |
| 0x102 | 2 | IRQ（`IRQ`，十進位） |
| 0x104 | 2 | 8 位元 DMA 通道（`DMA_8_bit`，十進位） |
| 0x106 | 2 | 16 位元 DMA 通道（`DMA_16_bit`，十進位） |
| 0x108 | 16 | 這個函式不解析，固定是 0xFF |

共 0x118（280）bytes。從 0x100 起的 24 bytes 是硬體設定，先全部填 0xFF，所以檔案沒寫的欄位是 −1；
它的位址就是 `AIL_install_DIG_driver_file` 與 `AIL_install_MDI_driver_file` 的第二個參數。

欄位名稱不分大小寫，以 `;` 開頭的行是註解。檔案打不開，或沒有 `DEVICE` 或 `DRIVER` 時傳回 0，而且不寫入緩衝區；成功時傳回 1。

## `AIL_delay` 的單位是垂直回掃

`AIL_delay(n)` 等待 n 次螢幕的垂直回掃結束，n 是 0 時立刻返回。它的單位不是毫秒，實際時間依顯示模式的更新率而定：
標準 VGA 的文字模式與遊戲用的 320×200 模式約 70 Hz，一次約 14.3 ms，1 秒約是 `AIL_delay(70)`；640×480 模式約 60 Hz。

遊戲自己的程式不呼叫它，只有程式庫內部使用。

## `AIL_sequence_status` 的傳回值

| 值 | 意義 |
|---|---|
| 1 | 沒有配置出去 |
| 2 | 已配置而沒有在播放：剛配置、剛初始化、播完，或被 `AIL_end_sequence` 結束 |
| 4 | 播放中 |
| 8 | 被 `AIL_stop_sequence` 停止，可以用 `AIL_resume_sequence` 繼續 |

handle 是 0 時傳回 0。`AIL_sample_status` 的四個值意義相同。遊戲不呼叫這兩個函式。

## `AIL_set_sequence_loop_count` 的次數

次數是總共播放幾次：1 是播一次，n 是播 n 次，0 是一直循環。`AIL_start_sequence` 會把次數設回 1，
所以要在它之後呼叫。

遊戲大多傳 0。轉職、復活，以及復活之後換回的教會音樂傳 1，只播一次，見
[`fdmus.md`](../../resource_info/fdmus.md#曲目與用途)。

## 播放音效取樣

`AIL_init_sample` 把取樣設成下列的值，遊戲的音效就是這種格式，所以遊戲不呼叫 `AIL_set_sample_type`、
`AIL_set_sample_playback_rate` 與 `AIL_set_sample_volume`：

| 項目 | 值 |
|---|---|
| 格式 | 8 位元無號、單聲道 |
| 播放速率 | 11025 Hz |
| 音量 | 100（最大 127；取自程式庫的偏好設定，`AIL_startup` 設成 100） |
| 左右位置 | 64（中央） |
| 播放次數 | 1 |

播放一個音效的次序是 `AIL_stop_sample`、`AIL_init_sample`、`AIL_set_sample_address`、`AIL_set_sample_loop_count`、
`AIL_start_sample`。次數 0 是一直循環；`AIL_init_sample` 會把次數設回 1，所以次數要在它之後設定。
傳給 `AIL_set_sample_address` 的是音效庫中一個取樣的原始資料，沒有檔頭；音效庫的格式見
[`fdother.md`](../../resource_info/fdother.md#音效庫)。

## 遊戲使用的公開函式

遊戲只有下列函式呼叫程式庫的公開函式：

| 呼叫者 | 公開函式 |
|---|---|
| `main`（0x25BF4） | `AIL_startup`、`AIL_install_MDI_INI`、`AIL_allocate_sequence_handle`、`AIL_install_DIG_INI`、`AIL_allocate_sample_handle`（兩次）、`AIL_shutdown` |
| `fd2_play_sfx_with_handle`（0x25A96） | `AIL_stop_sample`、`AIL_init_sample`、`AIL_set_sample_address`、`AIL_set_sample_loop_count`、`AIL_start_sample` |
| `fd2_play_sfx_sample_from_bank`（0x25B45） | 同上，用第二個 sample handle |
| `fd2_set_bgm_track_with_fade`（0x25977） | `AIL_set_sequence_volume`、`AIL_stop_sequence`、`AIL_init_sequence`、`AIL_start_sequence`、`AIL_set_sequence_loop_count` |
| `fd2_game_options_menu_loop`（0x1728C） | `AIL_set_sequence_volume`（開關音樂，用 1 秒改變音量） |

`main` 結束時只呼叫 `AIL_shutdown`，不必先解除安裝驅動程式：`AIL_shutdown` 會解除所有已安裝的驅動程式，並釋放計時器。
這些函式的遊戲行為見 [`program_info/audio.md`](../../program_info/audio.md)。
