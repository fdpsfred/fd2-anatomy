# AIL public API runtime semantics

vendor binary disasm audit 確認的 API 行為，client 必須照辦否則 playback 異常。
Function inventory 見 `inventory.md`，calling convention 見 `calling_convention.md`。

## Driver init 流程

### 路線 A: INI wrapper（推薦）

```c
HMDIDRIVER hmdi = (HMDIDRIVER)AIL_install_MDI_INI();
HDIGDRIVER hdig = (HDIGDRIVER)AIL_install_DIG_INI();
```

內部讀 `MDI.INI` / `DIG.INI`，return driver handle。

### 路線 B: 手動 read_INI

```c
char buf[280];   /* AIL_API_read_INI writes 0x118 = 280 bytes */
AIL_API_read_INI(buf, "DIG.INI");
HDIGDRIVER hdig = (HDIGDRIVER)AIL_install_DIG_driver_file(buf + 0x80, buf + 0x100);
```

### INI IRQ autodetect

INI 內 `IRQ -1` / `DMA_8_BIT -1` / `DMA_16_BIT -1` 觸發 SB-class driver 從
`BLASTER` env var 解析。`BLASTER` 的 `IN` 必須匹配實際 SB IRQ，否則 PCM
playback silent fail（無 error code）。

## AIL_API_read_INI buffer layout

| offset | size | field |
|---|---|---|
| 0x000 | 128 | `char Device[128]` |
| 0x080 | 128 | `char Driver[128]` (driver filename) |
| 0x100 | 2 | `short IO` (I/O base) |
| 0x102 | 2 | `short IRQ` |
| 0x104 | 2 | `short DMA_8` |
| 0x106 | 2 | `short DMA_16` |
| 0x108 | 16 | reserved（`read_INI` 以 `memset(-1)` 填充，未具名）|

Total 280 bytes（`0x118`；`read_INI` 的 memset 與最終 copy loop 均為 0x118）。tail 區
（`0x100..0x117`）24 bytes 中僅前 8 具名，其餘 16 為 reserved。`AIL_install_DIG_driver_file`
第二個參數 = `buf + 0x100`。

## AIL_delay(N) — N 是 VGA vertical retrace count

`AIL_delay` 內部是 VBLANK polling loop。每個 iteration = 一次 VGA vert
retrace ≈ 16.67ms @ 60Hz。

換算：1 秒 ≈ `AIL_delay(60)`，1.5 秒 ≈ `AIL_delay(90)`。

## AIL_sequence_status(handle) — bitflag

| 值 | 意義 |
|---|---|
| 1 | SEQ_FREE |
| 2 | SEQ_DONE |
| 4 | SEQ_PLAYING |
| 8 | SEQ_STOPPED |

注意 4 是 PLAYING，不是 2。

## AIL_set_sequence_loop_count(handle, N)

N > 0 是有限 loop 次數（含第一次）；N = 0 表無限循環（AIL 慣例，wrapper plate 明載
`0=infinite`）。FD2 依樂曲傳 0 或 1：轉職與復活相關的樂曲傳 1，見
`program_info/audio.md`。

## Sample setup — AIL 預設足以播 FDOTHER 8-bit PCM

FD2 的 `fd2_play_sfx_with_handle` 不呼叫 `AIL_set_sample_type` 或
`AIL_set_sample_playback_rate`，只用 stop + init + set_address + set_loop_count +
start_sample（`AIL_stop_sample` 無條件先呼叫，與下方 API 使用模式表一致）。FDOTHER SFX 是 raw 8-bit unsigned mono PCM (~11025 Hz)，
AIL preferences default 已涵蓋此格式。

## FDOTHER SFX bank container

FD2 的 SFX PCM 存在 `FDOTHER[0x1F]` 這個 nested LLLLLL sub-archive，
`fd2_play_sfx_with_handle` 從中取出單一 SFX 的 raw PCM bytes 傳給
`AIL_set_sample_address`。FDOTHER 容器格式與 `0x1F` bank 的 sub-entry 佈局見
`resource_info/fdother.md`。

## FD2 game 的 AIL API 使用模式

| Caller | AIL APIs |
|---|---|
| `main` | startup, shutdown, install_DIG/MDI_INI, allocate_sample_handle ×2, allocate_sequence_handle |
| `fd2_play_sfx_with_handle` | stop_sample, init_sample, set_sample_address, set_sample_loop_count, start_sample |
| `fd2_play_sfx_sample_from_bank` | 同上（使用第二個 sample handle） |
| `fd2_set_bgm_track_with_fade` | stop_sequence, init_sequence, start_sequence, set_sequence_volume (fade-in), set_sequence_loop_count |
| `fd2_game_options_menu_loop` | set_sequence_volume (BGM on/off toggle with 1s fade) |

`main` 在 shutdown 時**只呼叫 `AIL_shutdown()`**，不先 uninstall driver。
