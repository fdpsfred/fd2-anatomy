# tools/stkdiag/_index.md

判斷者：agent
commit：11365b0c2

## L3-9

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 工具的用途 | repo tools/stkdiag/gen_stkdiag.py；ghidra 0x36CEA __STK | 修改 | 原寫「堆疊探測診斷模組產生器」，看不出什麼時候要用。工具保留：以後改動 src/ 時仍可能出現探測誤判 |
| gen_stkdiag.py 寫出 STKDIAG.OBJ 的位置 | repo tools/stkdiag/gen_stkdiag.py | 保留 | |
| 取代 CLIB3S.LIB 的 stk 模組，檢查條件相同，先印 PROBE 與 ESP 再印 Stack Overflow! 後結束 | repo tools/stkdiag/gen_stkdiag.py；ghidra 0x36CD7 __CHK；ghidra 0x36CE7 __GRO；ghidra 0x36CEA __STK；ghidra 0x36D07 __STKOVERFLOW；run 把產生的機器碼反組譯，與原版四個函式逐條對照：比較 ESP 與 _STACKLOW 的指令相同 | 修改 | 原來把手工機器碼、omf_writer.py 與省略 SS 檢查等內部做法寫在表中；這些改寫在程式開頭的說明 |
| 探測誤判的實例與原因 | repo rebuild_info/build_test/playtest_bugs.md；ghidra 0x3E77E；ghidra 0x3F22A；ghidra 0x4019A；ghidra 0x37F86 | 改成連結 | 原來的「背景」一節與 playtest_bugs.md 的 G 條重複 |

## L11-16

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 先建置再產生；建置會清空目的檔的資料夾 | repo tools/fd2_build/build_fd2.py；repo tools/stkdiag/gen_stkdiag.py | 修改 | 原來沒有說順序：build() 會刪掉資料夾中所有 .obj，先產生再建置就沒有 STKDIAG.OBJ |
| diag.lnk 的 name、option map= 與 file 行 | repo tools/fd2_build/build_fd2.py | 修改 | 原來沒有提到 option map= 也要改名，照做會覆蓋正式建置的 map |
| 訊息寫到標準錯誤輸出 | repo tools/stkdiag/gen_stkdiag.py；run 反組譯：MOV EBX,2 後 INT 21h AH=40h | 修改 | 新增：用轉向存不到訊息 |

## L18-23

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| PROBE 減 10 是函式的開頭 | ghidra 0x36CD7 __CHK；run 掃描原版與重建版 FD2.EXE 中呼叫 __CHK 的每一處（541 與 543 處），前面都是 5 byte 的 PUSH imm32，加上 5 byte 的 CALL 是 10 | 保留 | |
| PROBE 與 ESP 是執行時的位址，與 map 差物件載入的位置 | repo rebuild_info/link/le_layout.md；repo tools/wgd/snapshot.py | 修改 | 原寫用 PROBE−10 直接查 map；DOS/4GW 把程式碼物件載入到別的位置，直接查會查到錯的函式 |
| 最後三個十六進位數字相同；用載入位置分辨多個候選 | repo rebuild_info/link/le_layout.md | 修改 | 新增：由執行時位址找到函式的方法 |
| ESP 落在 STACK 區段是主堆疊，略低於 data_ail_isr_private_stack_gap_8b 結尾是 AIL 計時器中斷的堆疊 | ghidra 0x3E77E；ghidra 0x3CB46；ghidra 0x36CF2；run 查重建版的 map：STACK 在 0002:7B40，data_ail_isr_private_stack_gap_8b 在 0002:66FC | 修改 | 原來只寫「ESP 判斷所在堆疊」，沒有說怎麼判斷 |

## 引用例外

| 引用 | 理由 |
| --- | --- |
| diag.lnk | 使用者照步驟自己建立的檔名，不是 repo 中的檔案 |
| FD2DIAG.EXE | 使用者照步驟連結出來的檔名，不是 repo 中的檔案 |
| fd2diag.map | 使用者照步驟連結出來的檔名，不是 repo 中的檔案 |
