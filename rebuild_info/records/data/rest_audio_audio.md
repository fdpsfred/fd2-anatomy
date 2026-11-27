# rest_audio_audio
判斷者：agent-design
審核者：agent-review
審核結果：通過

## 設計

本單位的種子是 `src/audio/audio.c` 中沒有其他單位認領的紀錄。這個檔的六個函式（`fd2_load_figani_sfx_bank`、`fd2_load_status_effect_sfx`、`fd2_play_sfx_sample_from_bank`、`fd2_play_sfx_with_handle`、`fd2_set_bgm_track_with_fade`、`fd2_stop_and_free_status_effect_sfx`）的必要紀錄，在本次規劃（`plan.py`）時都已被已 commit 的單位認領，不再是本單位的候選：

- 背景音樂樂曲編號 −1、0x10、0x11（I:0002599c:1、I:000259e0:1、I:00025a43:1、I:00025a4a:1，`fd2_set_bgm_track_with_fade`）由 `consts_bgm_track` 認領。
- MIDI 最大音量 0x7F（I:00025a68:0，0x25A68）由 `params_library` 認領，寫成 `BGM_VOLUME_FULL`。
- 音效索引哨兵 −1（I:00025ad5:1、I:00025b84:1、I:0001d502:0）由 `param_fd2_play_sfx_with_handle` 認領，寫成 `SFX_STOP`。
- FDOTHER.DAT 資源編號 0x50（I:0001d4df:0，`fd2_load_status_effect_sfx`）由 `param_fd2_load_dat_resource` 認領。
- FIGANI 動畫資料 +4 的音效庫編號（M:0002bcbd:R、M:0002bcc3:R，`fd2_load_figani_sfx_bank`）由 `consts_figani_resource` 認領，寫成 `anim_sheet.sfx_bank_id`。

其餘紀錄（與 0 比較、音量變化時間、位移表步距、堆疊參數與區域變數、0x525D6 對照表的區塊複製）都是 required=no，不需要資料物件認領；0x525D6 對照表本身由 `object2_00052539` 定義。本單位沒有要設計的 struct、陣列、列舉、常數或全域。本單位的候選紀錄、Ghidra 項目與後續事項都是 0 筆。

## 型別、長度、邊界與依據

不新增任何型別。上述紀錄的型別與依據見各認領單位的紀錄（`consts_bgm_track.md`、`params_library.md`、`param_fd2_play_sfx_with_handle.md`、`param_fd2_load_dat_resource.md`、`consts_figani_resource.md`）。

## 後續事項

無。followups.tsv 沒有分派給本單位的後續事項；已 commit 的設計紀錄的「## 交出的事項」中也沒有交給 rest_audio_audio 的項目。

## 重大翻案

無

## 交出的事項

無

## 套用

無。本單位不改 src/。

### 手動

## Ghidra 標籤

| 位址 | 標籤 | 處置 | src/ 寫法 | 依據 |
| --- | --- | --- | --- | --- |

## 決定

| 位置 | 值 | 筆數 | src/ 寫法 | 依據 | 說明 |
| --- | --- | --- | --- | --- | --- |

## 個別決定

| key | src/ 寫法 | 說明 |
| --- | --- | --- |

## 紀錄對應

| key | src/ 寫法 | 說明 |
| --- | --- | --- |
