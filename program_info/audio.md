# audio

遊戲自己的音樂與音效函式，都在 `src/audio/audio.c`；各章回合音樂的兩張表在 `src/table/audtab.c`。實際發出聲音的是底層的
Miles 音效程式庫（AIL），它的函式清單與重建方式見 [`rebuild_info/ail/`](../rebuild_info/ail/_index.md)。

| 函式 | 位址 | 作用 |
|---|---|---|
| `fd2_set_bgm_track_with_fade` | 0x25977 | 換背景音樂，或讓它淡出 |
| `fd2_play_sfx_with_handle` | 0x25A96 | 播放音效，用第 1 個播放槽 |
| `fd2_play_sfx_sample_from_bank` | 0x25B45 | 播放音效，用第 2 個播放槽 |
| `fd2_load_spell_sfx_bank` | 0x1D4CB | 載入地圖上法術動畫的音效庫 |
| `fd2_stop_and_free_spell_sfx_bank` | 0x1D4F6 | 停止第 1 個播放槽，並釋放上面那個音效庫 |
| `fd2_load_figani_sfx_bank` | 0x2BC9A | 載入 FIGANI.DAT 姿勢動畫的音效庫 |

## 啟動時的準備

`main`（0x25BF4）依 `MDI.INI` 安裝音樂驅動程式，取得一個播放音樂的 handle；再依 `DIG.INI` 安裝數位音效驅動程式，取得兩個播放音效的
handle，也就是兩個播放槽。安裝成功才把 `data_fd2_audio_bgm_driver_available_flag`（0x53EF0）與
`data_fd2_audio_sfx_driver_available_flag`（0x53EF1）設成 1；安裝失敗時遊戲照常進行，只是沒有音樂或音效。
共用音效庫（`FDOTHER.DAT` 第 0x1F 筆）也在這時載入，整個執行期間都留在記憶體中。

玩家可以在戰場的選項選單開關音樂與音效（`fd2_game_options_menu_loop`，0x1728C），設定存在
`data_fd2_audio_bgm_enabled_flag`（0x51E61）與 `data_fd2_audio_sfx_enabled_flag`（0x51E62），初值都是 1（開啟）。

## FD2 自寫的 BGM 派遣器

`fd2_set_bgm_track_with_fade`（0x25977）有兩個參數：

- `track_id`：曲號，就是 `FDMUS.DAT` 的筆號，中間沒有對照表。−1 不是曲號，意思是淡出。
- `loop_count`：播放次數，原樣交給 `AIL_set_sequence_loop_count`。0 是一直循環，1 是只播一次。

處理的順序：

1. 曲號與 `data_fd2_audio_bgm_last_set_track_id`（0x51A11，上一次要求的曲號）相同時什麼都不做，所以同一首不會從頭重播。
   不同就先記下新的曲號，沒有音樂驅動程式時也會記。
2. 曲號是 −1 時，用 4 秒把音量降到 0 就返回。樂曲並沒有停止，也沒有釋放，只是沒有聲音。
   記錄曲號的變數只有 1 byte，記下的是 0xFF，不會與之後的任何要求相同，所以淡出後再要求原來那一首，會從頭播放。
3. 沒有音樂驅動程式時返回。
4. 停止原來的樂曲，以 `fd2_load_dat_resource`（0x111BA）釋放舊的內容並載入新的一筆，用 `VMM_lock` 鎖住它的記憶體分頁
   （理由見 [`ail.md`](ail.md#誰在使用)），然後開始播放。
5. 設定音量（最大是 0x7F）：

| 情況 | 音量 |
|---|---|
| 玩家關閉了音樂 | 0；樂曲照樣載入並播放，只是沒有聲音 |
| 曲號是 0x10（轉職）或 0x11（復活） | 立刻是最大音量，不淡入 |
| 其他曲號 | 從 0 開始，用 2 秒淡入到最大音量 |

因為關閉音樂時樂曲仍在進行，玩家從選項選單重新開啟音樂時，只要用 1 秒把音量升回最大；關閉時同樣用 1 秒降到 0。

### 各章的回合音樂

`data_fd2_audio_per_chapter_player_turn_bgm_track`（0x51E63）與 `data_fd2_audio_per_chapter_enemy_turn_bgm_track`（0x51E81）
各有 30 個 byte，以 chapter_id（章號 − 1）為索引，內容是曲號。各章的值與全部曲目的用途見
[`fdmus.md`](../resource_info/fdmus.md#各章的回合音樂)。

`fd2_run_full_turn_cycle`（0x1A30B）在玩家的回合結束後依下面的順序換曲：

1. 友軍先行動，這時不換曲，繼續播玩家回合的音樂。
2. 兩張表中這一章的曲號不同時，先淡出，再顯示敵方回合的字樣，然後播放敵方回合的音樂。
3. 敵方行動完後，同樣在曲號不同時先淡出，再播放玩家回合的音樂。

兩個曲號相同時不淡出，換曲的要求也因為曲號相同而不做任何事，音樂不會中斷。

城鎮選單有一個沒有提示的 G 鍵，每按一次換一首音樂，見 [`fdmus.md`](../resource_info/fdmus.md#曲目與用途)。

## SFX 觸發

`fd2_play_sfx_with_handle`（0x25A96）與 `fd2_play_sfx_sample_from_bank`（0x25B45）的內容相同，只差在使用哪一個播放槽。
參數都是音效庫的位址、音效在庫中的索引、播放次數（0 是一直循環）。有下列任一種情形就直接返回，連正在播的音效也不停止：

- 沒有數位音效驅動程式；
- 玩家關閉了音效；
- `data_fd2_battle_scripted_cinematic_mode_or_terrain_idx`（0x540FF）不是 0。只有結局製作人員名單中的對戰演出會設定它，那段演出因此沒有音效。

否則先停止自己的播放槽。索引是 −1 時到此為止，用來單純停止音效；其他索引就從音效庫取出那一段取樣開始播放。索引不檢查範圍。
音效庫的格式見 [`fdother.md`](../resource_info/fdother.md#音效庫)。

同一個播放槽的新音效會切斷前一個，兩個播放槽之間互不影響。大部分音效用第 1 個播放槽，用第 2 個的只有這些地方：

- 天火術、落雷術、轟雷術、神雷術、聖光彈、咒殺術的施法演出，以及熾天使與暗邪鬼的召喚演出；
- 單位取得寶箱或埋藏的寶物，玩家與電腦操作的單位都是；
- 選擇出戰隊員的畫面中，選取或取消一名隊員；
- 標題選單出現的動畫播完時。

### 音效庫的載入

- **共用音效庫**：游標、選單、對話、腳步等音效，索引的名稱是 `src/include/audio.h` 的 `enum common_sfx`。
- **地圖上的法術動畫**：`fd2_load_spell_sfx_bank` 載入 `FDOTHER.DAT` 第 0x50 筆，位址放在
  `data_fd2_audio_spell_sfx_bank_buf_ptr`（0x53B13），用完由 `fd2_stop_and_free_spell_sfx_bank` 釋放。
  載入時不會釋放還留著的舊音效庫，章節過場的光柱
  （`fd2_cast_screen_wide_spell_with_fade`，0x24618）載入兩次又不釋放，每次播放漏掉兩份，見 [known_bugs.md](known_bugs.md)。第 25 章開場的地震也借用這個變數，放的是第 0x58 筆。
- **FIGANI.DAT 姿勢動畫**：`fd2_load_figani_sfx_bank` 依姿勢表的 `sfx_bank_id` 載入，0 表示沒有音效庫；
  編號與 `FDOTHER.DAT` 筆號的對照見 [`fdother.md`](../resource_info/fdother.md#音效庫)。

其他演出各自載入自己的音效庫，全部的清單也在 [`fdother.md`](../resource_info/fdother.md)。

## 隨片附的 AIL driver / patch 檔

遊戲目錄中附有程式庫的驅動程式：`.MDI` 播放音樂，`.DIG` 播放數位音效。設定程式、兩個 INI 檔與音色庫的說明見
[`resource_info/overview.md`](../resource_info/overview.md#miles-音效程式庫的檔案)。下表的用途取自驅動程式檔內的裝置名稱與
`AILDRVR.LST` 的說明。

| 音樂驅動程式 | 用途 |
|---|---|
| `ADLIB.MDI` | Ad Lib 與相容的音效卡 |
| `ADLIBG.MDI` | Ad Lib Gold |
| `MPU401.MDI` | 經 Roland MPU-401 介面的 General MIDI 音源 |
| `MT32MPU.MDI` | 經 MPU-401 介面的 Roland MT-32 |
| `OPL3.MDI` | 一般的 Yamaha OPL3 音效卡，也用於 ESS ES688 |
| `PAS.MDI` | Media Vision Pro Audio Spectrum（舊版） |
| `PASPLUS.MDI` | Media Vision Pro Audio Spectrum Plus 與 16 |
| `PCSPKR.MDI` | PC 喇叭 |
| `SBAWE32.MDI` | Sound Blaster AWE32 的 General MIDI |
| `SBLASTER.MDI` | Sound Blaster 與相容的音效卡 |
| `SBPRO1.MDI` | Sound Blaster Pro（舊版） |
| `SBPRO2.MDI` | Sound Blaster Pro（新版）與 Sound Blaster 16 |
| `SNDSCAPE.MDI` | Ensoniq SoundScape 的 General MIDI |
| `TANDY.MDI` | Tandy 內建的 3 音音源 |
| `ULTRA.MDI` | Gravis UltraSound |
| `NULL.MDI` | 沒有音樂；`AILDRVR.LST` 沒有列出它 |

| 數位音效驅動程式 | 用途 |
|---|---|
| `ADRV688.DIG` | ESS ES688 |
| `JAMMER.DIG` | New Media WaveJammer（PCMCIA 音效卡） |
| `PROAUDIO.DIG` | Media Vision Pro Audio Spectrum 全系列 |
| `RAP10.DIG` | Roland RAP-10 |
| `SB16.DIG` | Sound Blaster 16 與 AWE32 |
| `SBLASTER.DIG` | Sound Blaster 與相容的音效卡 |
| `SBPRO.DIG` | Sound Blaster Pro 與相容的音效卡 |
| `SNDSCAPE.DIG` | Ensoniq SoundScape |
| `ULTRA.DIG` | Gravis UltraSound |
