# tests/timing/save_compute_checksum.md

判斷者：agent
commit：c1b6b0e0b

## L3-3 1:16c21d5bd426

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 函式在 `src/save/save.c`，把前 `size` − 4 個 byte 逐一加總，最後 4 bytes 是檢查碼欄位，不列入 | ghidra 0x4DBB9-0x4DBD7 fd2_save_compute_checksum；src src/save/save.c:106-121 fd2_save_compute_checksum | 修改 | 原寫「對整個存檔緩衝區計算校驗」；0x4DBC6 先把長度減 4，檢查碼欄位沒有加進去 |
| 四個呼叫者傳入的都是整個存檔緩衝區，0x59CB bytes | ghidra 0x100A7-0x100AD, 0x1A0F4-0x1A0FA, 0x1FDDE-0x1FDE4, 0x3012D-0x30133；src src/include/save.h:15 | 修改 | 原來把「`src/save/save.c` 與四個呼叫端」放在長度的括號裡，語意不清；改成直接寫出呼叫者傳入的長度 |
| 兩個在存檔時計算檢查碼，兩個在讀檔後核對檢查碼 | ghidra 0x1A0FA-0x1A107 fd2_field_menu_status_save_load_quit_dispatch；ghidra 0x30133-0x30146 fd2_save_current_state_to_slot；ghidra 0x100AD-0x100BB fd2_load_save_and_init_engine；ghidra 0x1FDE4-0x1FDF2 fd2_title_attract_and_main_menu | 修改 | 原寫「在讀檔、存檔時」；補上各有幾個呼叫者與用途 |
| 只讀緩衝區與兩個參數，不讀遊戲狀態，所以只用一張快照 | ghidra 0x4DBB9-0x4DBD7 fd2_save_compute_checksum | 保留 | |

## L5-5 1:3c6059445b0b

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 30 份真實的戰場起點存檔，每份 0x59CB bytes，逐份載入後呼叫一次 | run 自寫腳本解密 30 個檔：長度都是 0x59CB，檢查碼都正確，`chNN.sav` 的回合數都是 1、`chapter_id` 是章號減 1；repo tools/timing/timing.py:816-886 | 保留 | |
| 檔案是加密形式，規格沒有先解密；遊戲呼叫時緩衝區是明文；內容不影響指令數 | run 自寫腳本：30 個檔的原始內容加總都不等於最後 4 bytes，解密後都相等；ghidra 0x10099-0x100AD fd2_load_save_and_init_engine；ghidra 0x1FDD0-0x1FDE4 fd2_title_attract_and_main_menu；ghidra 0x1A0FA-0x1A10E fd2_field_menu_status_save_load_quit_dispatch；ghidra 0x30133-0x30147 fd2_save_current_state_to_slot；ghidra 0x4DBCD-0x4DBD0 fd2_save_compute_checksum | 修改 | 新增：規格的輸入與遊戲實際處理的明文不同，要說明為什麼不影響計數 |

## L7-7 1:b9247cdd3f61

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 只有一個逐 byte 的迴圈，沒有其他分支與 REP 指令，每次呼叫走完全部的路徑，指令數只取決於 `size` | ghidra 0x4DBC3-0x4DBD0 fd2_save_compute_checksum | 修改 | 新增：計數規格要寫明涵蓋的路徑與決定指令數的輸入，原來沒有寫 |

## L9-9 1:593793aed129

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 指紋是緩衝區 0x59CB bytes 的雜湊與長度，長度決定迴圈次數 | ghidra 0x4DBC3-0x4DBD0 fd2_save_compute_checksum；repo tools/timing/spec.md | 修改 | 原來只列出指紋項；補上規格要求的理由 |
| 內容不影響路徑，用來分辨 30 次呼叫，只在輸入相同時比對 | ghidra 0x4DBCD-0x4DBD0 fd2_save_compute_checksum；run 自寫腳本：30 份檔案內容互不相同；repo tools/timing/timing.py:995-1019 | 修改 | 新增：內容不影響指令數卻列入指紋，要說明用途 |
| 加總的結果由 `tests/func_io/save_compute_checksum.md` 比對 | repo tests/func_io/save_compute_checksum.md:9-11 | 修改 | 新增：計數不檢查回傳值，指出由哪一份規格檢查 |

## L11-74 64:aa13f0baf2dc

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 規格區塊：CH01 待命快照；30 份存檔各載入緩衝區 0，再以長度 0x59CB 呼叫一次；追蹤一個函式，指紋是參數 0 所指 0x59CB bytes 的雜湊與參數 1 的值 | repo tools/timing/spec.md；repo tools/timing/timing.py:313-407；run 自寫腳本逐行對照規格區塊：62 行都符合，30 個存檔都存在 | 保留 | |
