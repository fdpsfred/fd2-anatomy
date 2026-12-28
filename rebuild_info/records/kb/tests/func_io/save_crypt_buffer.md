# tests/func_io/save_crypt_buffer.md

判斷者：agent
commit：a5515c60d

## L3-3 1:85a2e1cb822d

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 函式在 `src/save/save.c`，就地對 `buf` 起的 `size` bytes 做 XOR，加密與解密是同一個運算 | ghidra 0x4DBD8-0x4DBFB fd2_save_crypt_buffer；src src/save/save.c:193-207 fd2_save_crypt_buffer | 修改 | 原來只寫對整個存檔緩衝區加解密；改成先寫函式本身的作用，補上兩個方向是同一個運算（XOR 的位元組串只由固定的起始值 0xA5 決定） |
| 每個呼叫者傳入的都是整個存檔緩衝區，0x59CB bytes | ghidra 0x10093-0x10099, 0x19FB4-0x19FBA, 0x1A108-0x1A10E, 0x1FDCA-0x1FDD0, 0x25FE0-0x25FE6, 0x3005A-0x30060, 0x30141-0x30147, 0x30169-0x3016F, 0x3023B-0x30241；src src/include/save.h:15 | 保留 | |
| 讀檔後呼叫一次來解密，寫檔前呼叫一次來加密 | ghidra 0x10082-0x10099, 0x19FAC-0x19FBA, 0x1FDB9-0x1FDD0, 0x25FD8-0x25FE6, 0x30052-0x30060, 0x30233-0x30241；ghidra 0x1A102-0x1A11F, 0x3013B-0x30158 | 保留 | |
| 只有 `fd2_save_current_state_to_slot` 寫出後再呼叫一次解回明文 | ghidra 0x30158-0x3016F fd2_save_current_state_to_slot；ghidra 0x1A10E-0x1A131 fd2_field_menu_status_save_load_quit_dispatch | 修改 | 原寫存檔時都會在寫出後再解回明文；戰場指令選單的存檔寫出後直接釋放緩衝區，沒有這一次呼叫 |
| 只讀緩衝區與兩個參數，不讀遊戲資料，快照不影響結果 | ghidra 0x4DBD8-0x4DBFB fd2_save_crypt_buffer | 修改 | 原寫「輸入只有緩衝區內容與長度」與「快照只提供程式本身，不影響結果」；兩句合成一句並寫出理由 |

## L5-5 1:cd71a28619e6

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 31 份真實存檔，每份 0x59CB bytes，是磁碟上的加密形式：30 份戰場起點存檔與 `fd2_game_files/FD2.SAV` | run 自寫腳本依 0x4DBE5-0x4DBF6 的運算解 31 個檔：長度都是 0x59CB，解密後檢查碼都正確，解密前都不正確，`chNN.sav` 的回合數都是 1、`chapter_id` 是章號減 1；data FD2.SAV+0x0-0x59CA | 保留 | |
| 每個案例連續呼叫兩次；第一次是讀檔的解密，第二次的輸入含檢查碼，與存檔時加密的輸入相同 | ghidra 0x30133-0x30147 fd2_save_current_state_to_slot；ghidra 0x1A0FA-0x1A10E fd2_field_menu_status_save_load_quit_dispatch；run 自寫腳本：31 份解出的明文，最後 4 bytes 都等於前面各 byte 的總和 | 修改 | 補上檢查碼也在明文中：原版先算好檢查碼寫進緩衝區才加密，所以兩者才會相同 |
| 兩次呼叫後回到檔案原來的內容；工具在每次呼叫後都比對緩衝區 | ghidra 0x4DBE5-0x4DBF6 fd2_save_crypt_buffer；repo tools/func_io/FuncIo.java:330；repo tools/func_io/func_io.py:624-642 | 修改 | 新增：兩次 XOR 會互相抵消，若只比最後的內容就看不出錯誤，所以寫明第一次的結果也有比對 |

## L7-7 1:d40e8a283e00

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 只有一個逐 byte 的迴圈，沒有其他分支，每個案例走完全部的路徑 | ghidra 0x4DBE9-0x4DBF6 fd2_save_crypt_buffer | 修改 | 新增：規格要寫明案例涵蓋哪些路徑，原來沒有寫 |
| 沒有回傳值，`returns` 寫 `void` | src src/include/save.h:142 fd2_save_crypt_buffer；src src/save/save.c:193-207 fd2_save_crypt_buffer；ghidra 0x19FBF, 0x1A113, 0x1009E, 0x25FEB, 0x1FDD5, 0x30065, 0x3014C, 0x30174, 0x30246 | 修改 | 原寫「函式就地改寫緩衝區，沒有回傳值」；就地改寫已寫在第一段，改成說明規格的寫法。九個呼叫點之後都沒有使用 EAX |

## L9-136 128:9de20451571e

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 規格區塊：第 2 章的顯示移動範圍快照、不比回傳值；31 個案例各把自己的存檔放進緩衝區 0，再以長度 0x59CB 呼叫兩次 | repo tools/func_io/func_io.py:121-255；run 自寫腳本逐行對照規格區塊：31 個案例的名稱、檔案與兩行呼叫都正確，檔案都存在且內容互不相同 | 保留 | |
