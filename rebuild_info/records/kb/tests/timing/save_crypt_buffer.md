# tests/timing/save_crypt_buffer.md

判斷者：agent
commit：90211c479

## L3-3 1:693d7efcd8dd

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 函式在 `src/save/save.c`，就地對 `buf` 起的 `size` bytes 做 XOR 加解密 | ghidra 0x4DBD8-0x4DBFB fd2_save_crypt_buffer；src src/save/save.c:193-207 fd2_save_crypt_buffer | 修改 | 原寫「對整個存檔緩衝區」；長度由參數決定，改成先寫函式本身的作用，並寫出它所在的檔案 |
| 每個呼叫者傳入的都是整個存檔緩衝區，0x59CB bytes | ghidra 0x10093-0x10099, 0x19FB4-0x19FBA, 0x1A108-0x1A10E, 0x1FDCA-0x1FDD0, 0x25FE0-0x25FE6, 0x3005A-0x30060, 0x30141-0x30147, 0x30169-0x3016F, 0x3023B-0x30241；src src/include/save.h:15 | 修改 | 原來在括號中列出四個呼叫端的檔案；那份清單與計數無關，刪掉，改成直接寫九個呼叫點共同的長度 |
| 讀檔後呼叫一次來解密，寫檔前呼叫一次來加密 | ghidra 0x10082-0x10099, 0x19FAC-0x19FBA, 0x1FDB9-0x1FDD0, 0x25FD8-0x25FE6, 0x30052-0x30060, 0x30233-0x30241；ghidra 0x1A102-0x1A11F, 0x3013B-0x30158 | 保留 | |
| 只有 `fd2_save_current_state_to_slot` 寫出後再呼叫一次解回明文 | ghidra 0x30158-0x3016F fd2_save_current_state_to_slot；ghidra 0x1A10E-0x1A131 fd2_field_menu_status_save_load_quit_dispatch | 修改 | 原寫存檔時都會在寫出後再呼叫一次解回明文；戰場指令選單的存檔寫出後直接釋放緩衝區，沒有這一次呼叫 |
| 只讀緩衝區與兩個參數，不讀遊戲狀態，所以只用一張快照 | ghidra 0x4DBD8-0x4DBFB fd2_save_crypt_buffer | 保留 | |

## L5-5 1:d5715e374a5f

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 30 份戰場起點存檔，每份 0x59CB bytes，是磁碟上的加密形式 | run 自寫腳本依 0x4DBE5-0x4DBF6 的運算解 30 個檔：長度都是 0x59CB，解密後檢查碼都正確，解密前都不正確，`chNN.sav` 的回合數都是 1、`chapter_id` 是章號減 1 | 保留 | |
| 每份連續呼叫兩次；第一次是讀檔的解密，第二次的輸入是含檢查碼的明文，與存檔時加密的輸入相同 | ghidra 0x30133-0x30147 fd2_save_current_state_to_slot；ghidra 0x1A0FA-0x1A10E fd2_field_menu_status_save_load_quit_dispatch；run 自寫腳本：30 份解出的明文，最後 4 bytes 都等於前面各 byte 的總和；repo tools/timing/spec.md | 修改 | 補上檢查碼也在明文中：原版先算好檢查碼寫進緩衝區才加密，所以兩者才會相同 |

## L7-7 1:9be98e46e401

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 只有一個逐 byte 的迴圈，沒有其他分支與 REP 指令，每次呼叫走完全部的路徑，指令數只取決於 `size` | ghidra 0x4DBE2-0x4DBF6 fd2_save_crypt_buffer | 修改 | 新增：計數規格要寫明涵蓋的路徑與決定指令數的輸入，原來沒有寫 |

## L9-9 1:9ad6eb849b95

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 指紋是緩衝區 0x59CB bytes 的雜湊與長度，長度決定迴圈次數 | ghidra 0x4DBE2, 0x4DBF6 fd2_save_crypt_buffer；repo tools/timing/spec.md | 修改 | 原來只列出指紋項；補上規格要求的理由 |
| 內容不影響路徑，用來分辨 60 次呼叫，只在輸入相同時比對 | ghidra 0x4DBE9-0x4DBF6 fd2_save_crypt_buffer；run 自寫腳本：30 份密文與 30 份明文共 60 份內容互不相同；repo tools/timing/timing.py:995-1019 | 修改 | 新增：內容不影響指令數卻列入指紋，要說明用途 |
| 指紋只在一邊出現時工具不判定不通過，共同的指紋要有 60 個才是全部比對到 | repo tools/timing/timing.py:1078-1094 | 修改 | 新增：第一次解出的明文若兩邊不同，第二次的指紋就對不上，那次呼叫不會被比對，也不會使結果變成 FAIL；讀結果時要看共同指紋數 |
| 加解密的結果由 `tests/func_io/save_crypt_buffer.md` 比對 | repo tests/func_io/save_crypt_buffer.md；repo tools/func_io/func_io.py:624-642 | 修改 | 新增：計數不檢查寫出的內容，指出由哪一份規格檢查 |

## L11-104 94:9710449a9312

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 規格區塊：CH01 待命快照；30 份存檔各載入緩衝區 0，再以長度 0x59CB 呼叫兩次；追蹤一個函式，指紋是參數 0 所指 0x59CB bytes 的雜湊與參數 1 的值 | repo tools/timing/spec.md；repo tools/timing/timing.py:313-407；run 自寫腳本逐行對照規格區塊：92 行都符合，30 個存檔都存在 | 保留 | |
