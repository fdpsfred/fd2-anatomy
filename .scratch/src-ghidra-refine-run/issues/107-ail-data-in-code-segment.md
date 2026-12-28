# 107: AIL 在程式碼區段的資料放回程式碼區段

Status: resolved
Blocked by: 105, 108

## What to build

原版的 AIL 有一部分資料放在程式碼區段，夾在函式之間；`tools/ail_extract` 產生 `ailv3.lib` 時把全部資料都放進 `_DATA`。`AIL_internal_register_mix_globals`（0x495FF）以「Table A 的起點到它自己」當鎖定範圍（`VMM_lock_range` 取兩個位址之間），原版因此包住兩張表與全部混音函式。重建版的 Table A 在資料物件，第 105 張連入 387 模擬器之後資料物件載入在程式碼物件之後，鎖定的範圍不再包含混音函式（`rebuild_info/ail/inventory.md`「已知差異」）。

使用者決定（2026-12-27）：從根本修正，讓資料在原版位於哪個區段，就放回哪個區段。

目前從 Ghidra 快照看到的程式碼區段 AIL 資料有 6 筆，實作時要從 Ghidra 與原版執行檔重新取得，不寫死：`data_ail_dig_driver_configure_format_swap_jump_table`（0x40334）、`data_ail_dig_driver_configure_channel_init_jump_table`（0x40344）、`data_ail_voc_dispatcher_chunk_type_jump_table`（0x4180C）、`data_ail_dig_pitch_bend_freq_scale_table`（0x45120）、`data_ail_dig_mixer_format_finaliser_dispatch_table_a`（0x47638）、`data_ail_dig_mixer_run_dispatch_table_b`（0x47838）。

## Acceptance criteria

- [x] 產生工具依原版的區段決定每一筆資料放在哪裡，程式碼區段的資料照原版的先後順序夾在函式之間；函式庫由完整流程重新產生，沒有手動修補
- [x] 逐一比對新舊函式庫，也與原版比對：每個函式與每筆資料除了可重定位的位址以外逐 byte 相同；每一個 fixup 的目標（函式、資料、函式中段）都與原版相同。不抽查
- [x] 重建版的鎖定範圍包住兩張表與全部混音函式，與原版的範圍逐項對照；執行時由快照確認實際傳入 `VMM_lock_range` 的兩個位址
- [x] 其他呼叫 `VMM_lock_range`／`VMM_lock` 的地方逐一對照原版的範圍，相同或列出差異與成因
- [x] 音樂與音效實際可播放：`tools/ail_extract` 的測試程式通過，並且用開啟音效卡設定的重建版 `FD2.EXE` 確認驅動程式初始化成功、混音在執行，與原版對照
- [x] `ailv3.h` 不變，或說明為什麼變；`src/` 不需要改，或說明為什麼要改
- [x] 依 `rebuild_info/verification.md` 過完適用的全部關卡，包括完整案例集的整局差分；通過後更新 baseline，記下新舊雜湊。以位址或記憶體殘值解釋的例外紀錄逐則重查
- [x] `rebuild_info/ail/`、`tools/ail_extract/_index.md`、`rebuild_info/link/le_layout.md` 與其他受影響的說明已更新，「已知差異」的段落已刪除

依據：[spec](../spec.md)。

## Comments

- 結論：程式庫的資料依 FD2.LE 的物件旗標決定區段，`_TEXT` 的內容照原版順序排列（`rebuild_info/ail/omf_emit_rules.md`「R-7」）。`ailv3.lib` 由完整流程從空的暫存區重新產生，沒有手動修補；`ailv3.h` 與 `src/` 不變。
- 程式碼區段的資料是 7 筆，比上面列的多一筆：0x41548 的跳躍表。
- 逐一比對（`tools/ail_extract/verify_lib.py`，程式庫與連結後的 `FD2.EXE` 各一次）：421 段函式、274 筆資料、66623 byte、3485 個參照，與原版 0 差異，順序、區段、對齊 0 差異。舊程式庫的內容也是 0 差異，差別只在排列。
- 鎖定範圍：mixer 的範圍從 Table A 到 `AIL_internal_register_mix_globals`，內容與原版相同；執行時堆疊上的兩個位址落在這兩處，兩邊都是 8136 byte（舊建置 57867 byte，不含 mixer）。其他呼叫逐一對照，只剩兩種差異，成因見 `rebuild_info/ail/inventory.md`：由 `src/crt/crt.c` 定義的兩個 `crt_equivalent_get_eflags*` 不在鎖定範圍內；mixer 變數之後多鎖的那一個 byte 屬於不同的變數。
- 開音效卡執行（`tools/ail_extract/sound_run.py`）：兩邊的音樂與音效驅動程式都裝好，計時器中斷中執行到同一個 mixer 函式。沒有用耳朵聽。
- 關卡：遊戲函式機器碼全部相同；整局差分正式建置與區塊涵蓋率版各 143/143 一致；golden 5/5；單元測試 30/30；第 1 層點名 failures 0。
- 雜湊：舊 `3c9da15b3afc36946446314d3173ada28983a9bc1c8dc571def2c522d16ebba6`，新 `9421496d9cad5ba6e3ff356f3cf8f69c6a191ddbdb993f00256fffb7067baca8`。
- 例外紀錄全部仍成立，其中四則的數值已更新。走出地圖的案例（`rebuild_info/records/runtime/P1-132.md`）重測，仍與原版停在同一格。重建版的資料物件回到程式碼物件之前。
