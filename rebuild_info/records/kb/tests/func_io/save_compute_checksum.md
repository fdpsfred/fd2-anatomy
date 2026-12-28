# tests/func_io/save_compute_checksum.md

判斷者：agent
commit：90211c479

## L3-3 1:9136144b2b48

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 函式在 `src/save/save.c`，把前 `size` − 4 個 byte 逐一加總，回傳 32 位元的和，最後 4 bytes 不列入 | ghidra 0x4DBB9-0x4DBD7 fd2_save_compute_checksum；src src/save/save.c:106-121 fd2_save_compute_checksum | 修改 | 原寫「對整個存檔緩衝區計算校驗」；0x4DBC6 先把長度減 4，檢查碼欄位沒有加進去，也補上運算是逐 byte 加總 |
| 四個呼叫者傳入的都是整個存檔緩衝區，0x59CB bytes | ghidra 0x1A0F4-0x1A0FA, 0x100A7-0x100AD, 0x1FDDE-0x1FDE4, 0x3012D-0x30133；src src/include/save.h:15 | 保留 | |
| 兩個存檔的呼叫者在加密前寫進檢查碼欄位；兩個讀檔的呼叫者在解密後拿來比較 | ghidra 0x1A0FA-0x1A10E fd2_field_menu_status_save_load_quit_dispatch；ghidra 0x30133-0x30147 fd2_save_current_state_to_slot；ghidra 0x10099-0x100BB fd2_load_save_and_init_engine；ghidra 0x1FDD0-0x1FDF2 fd2_title_attract_and_main_menu | 修改 | 原來只寫「在讀檔、存檔時」；補上回傳值的用途與加解密的先後 |
| 只讀緩衝區與兩個參數，快照不影響結果 | ghidra 0x4DBB9-0x4DBD7 fd2_save_compute_checksum | 修改 | 原寫「輸入只有緩衝區內容與長度」與「快照只提供程式本身」；兩句合成一句並寫出理由 |

## L5-5 1:593e614f86b6

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 31 份真實存檔，每份 0x59CB bytes：30 份戰場起點存檔與 `fd2_game_files/FD2.SAV` | run 自寫腳本讀 31 個檔並解密：長度都是 0x59CB、內容互不相同，解密後檢查碼都正確，`chNN.sav` 的回合數都是 1、`chapter_id` 是章號減 1；data FD2.SAV+0x0-0x59CA | 保留 | |
| 案例直接使用加密的檔案內容，算出的和不等於檔案的檢查碼，不影響比較 | run 自寫腳本對 31 個檔的原始內容加總前 0x59C7 bytes，都不等於最後 4 bytes；ghidra 0x4DBCD-0x4DBD0 fd2_save_compute_checksum | 修改 | 新增：遊戲中這個函式處理的是明文，規格放進去的是磁碟上的加密形式，不說明會誤以為算出的是存檔的檢查碼 |
| 只有一個逐 byte 的迴圈，沒有其他分支，每個案例走完全部的路徑 | ghidra 0x4DBCD-0x4DBD0 fd2_save_compute_checksum | 修改 | 新增：規格要寫明案例涵蓋哪些路徑，原來沒有寫 |

## L7-7 1:e8c03e20468b

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| `returns` 寫 `value`，比對整個 EAX | ghidra 0x4DBD2 fd2_save_compute_checksum；repo tools/func_io/func_io.py:619-639 | 修改 | 新增：說明規格的寫法 |
| 原版把和累加在 EBX 而不還原，原型以 `modify [eax ebx ecx edx]` 宣告 | ghidra 0x4DBC9-0x4DBD7 fd2_save_compute_checksum；src src/include/save.h:137-140 | 修改 | 原寫「宣告的改寫集合是預設集合加上 EBX」並引用 ADR 0001；改成直接寫出 `save.h` 的宣告 |
| C 版不比對 EBX，組語版要與原版相同；ESI、EDI、EBP 兩邊都比對 | repo tools/func_io/func_io.py:671-692；repo tools/func_io/func_io.py:706-717；repo tests/asm_align/functions.tsv:57 | 修改 | 原寫「callee-saved 暫存器照樣逐一比對，C 版結束時的 EBX 也要與原版相同」；工具對 C 編譯的函式略過 `modify` 列出的暫存器，只有組語版會比 EBX |

## L9-105 97:884980481913

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 規格區塊：第 2 章的顯示移動範圍快照、比對 32 位元回傳值；31 個案例各把自己的存檔放進緩衝區 0，再以長度 0x59CB 呼叫一次 | repo tools/func_io/func_io.py:121-255；run 自寫腳本逐行對照規格區塊：31 個案例的名稱、檔案與呼叫都正確，檔案都存在 | 保留 | |
