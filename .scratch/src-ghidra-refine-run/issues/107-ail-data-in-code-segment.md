# 107: AIL 在程式碼區段的資料放回程式碼區段

Status: ready-for-agent
Blocked by: 105, 108

## What to build

原版的 AIL 有一部分資料放在程式碼區段，夾在函式之間；`tools/ail_extract` 產生 `ailv3.lib` 時把全部資料都放進 `_DATA`。`AIL_internal_register_mix_globals`（0x495FF）以「Table A 的起點到它自己」當鎖定範圍（`VMM_lock_range` 取兩個位址之間），原版因此包住兩張表與全部混音函式。重建版的 Table A 在資料物件，第 105 張連入 387 模擬器之後資料物件載入在程式碼物件之後，鎖定的範圍不再包含混音函式（`rebuild_info/ail/inventory.md`「已知差異」）。

使用者決定（2026-12-27）：從根本修正，讓資料在原版位於哪個區段，就放回哪個區段。

目前從 Ghidra 快照看到的程式碼區段 AIL 資料有 6 筆，實作時要從 Ghidra 與原版執行檔重新取得，不寫死：`data_ail_dig_driver_configure_format_swap_jump_table`（0x40334）、`data_ail_dig_driver_configure_channel_init_jump_table`（0x40344）、`data_ail_voc_dispatcher_chunk_type_jump_table`（0x4180C）、`data_ail_dig_pitch_bend_freq_scale_table`（0x45120）、`data_ail_dig_mixer_format_finaliser_dispatch_table_a`（0x47638）、`data_ail_dig_mixer_run_dispatch_table_b`（0x47838）。

## Acceptance criteria

- [ ] 產生工具依原版的區段決定每一筆資料放在哪裡，程式碼區段的資料照原版的先後順序夾在函式之間；函式庫由完整流程重新產生，沒有手動修補
- [ ] 逐一比對新舊函式庫，也與原版比對：每個函式與每筆資料除了可重定位的位址以外逐 byte 相同；每一個 fixup 的目標（函式、資料、函式中段）都與原版相同。不抽查
- [ ] 重建版的鎖定範圍包住兩張表與全部混音函式，與原版的範圍逐項對照；執行時由快照確認實際傳入 `VMM_lock_range` 的兩個位址
- [ ] 其他呼叫 `VMM_lock_range`／`VMM_lock` 的地方逐一對照原版的範圍，相同或列出差異與成因
- [ ] 音樂與音效實際可播放：`tools/ail_extract` 的測試程式通過，並且用開啟音效卡設定的重建版 `FD2.EXE` 確認驅動程式初始化成功、混音在執行，與原版對照
- [ ] `ailv3.h` 不變，或說明為什麼變；`src/` 不需要改，或說明為什麼要改
- [ ] 依 `rebuild_info/verification.md` 過完適用的全部關卡，包括完整案例集的整局差分；通過後更新 baseline，記下新舊雜湊。以位址或記憶體殘值解釋的例外紀錄逐則重查
- [ ] `rebuild_info/ail/`、`tools/ail_extract/_index.md`、`rebuild_info/link/le_layout.md` 與其他受影響的說明已更新，「已知差異」的段落已刪除

依據：[spec](../spec.md)。

## Comments
