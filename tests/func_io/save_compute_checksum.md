# 存檔校驗

`fd2_save_compute_checksum(buf, size)`（`src/save/save.c`）把 `buf` 起的 `size` − 4 個 byte 逐一加總，回傳 32 位元的和；最後 4 bytes 是檢查碼欄位，不列入加總。四個呼叫者傳入的都是整個存檔緩衝區（0x59CB bytes）：兩個存檔的呼叫者在加密前把回傳值寫進檢查碼欄位，兩個讀檔的呼叫者在解密後拿回傳值與檢查碼欄位比較。函式只讀緩衝區與兩個參數，不讀遊戲資料，所以快照只提供要執行的程式，用哪一張都不影響結果。

輸入是 31 份真實存檔，每份正好 0x59CB bytes：30 份戰場起點存檔（`tests/saves/battle/`）與遊戲目錄的 `fd2_game_files/FD2.SAV`。案例直接使用檔案的內容，沒有先解密，所以算出的和不等於檔案的檢查碼；加總的運算不受內容是否加密影響，兩邊拿到相同的 bytes 就能比較。函式只有一個逐 byte 的迴圈，沒有其他分支，每個案例都走完全部的路徑。

回傳值是 32 位元的和，所以 `returns` 寫 `value`，比對整個 EAX。原版把和累加在 EBX，結束時不還原；`src/include/save.h` 的原型以 `modify [eax ebx ecx edx]` 宣告這件事，所以 C 版（`c` 邊）不比對 EBX，組語版（`rebuild` 邊）結束時的 EBX 要與原版相同。ESI、EDI、EBP 在兩邊都比對。

```funcio
snapshot range 2
returns fd2_save_compute_checksum value
case ch01
buf 0 file tests/saves/battle/ch01.sav
call fd2_save_compute_checksum buf0 0x59CB
case ch02
buf 0 file tests/saves/battle/ch02.sav
call fd2_save_compute_checksum buf0 0x59CB
case ch03
buf 0 file tests/saves/battle/ch03.sav
call fd2_save_compute_checksum buf0 0x59CB
case ch04
buf 0 file tests/saves/battle/ch04.sav
call fd2_save_compute_checksum buf0 0x59CB
case ch05
buf 0 file tests/saves/battle/ch05.sav
call fd2_save_compute_checksum buf0 0x59CB
case ch06
buf 0 file tests/saves/battle/ch06.sav
call fd2_save_compute_checksum buf0 0x59CB
case ch07
buf 0 file tests/saves/battle/ch07.sav
call fd2_save_compute_checksum buf0 0x59CB
case ch08
buf 0 file tests/saves/battle/ch08.sav
call fd2_save_compute_checksum buf0 0x59CB
case ch09
buf 0 file tests/saves/battle/ch09.sav
call fd2_save_compute_checksum buf0 0x59CB
case ch10
buf 0 file tests/saves/battle/ch10.sav
call fd2_save_compute_checksum buf0 0x59CB
case ch11
buf 0 file tests/saves/battle/ch11.sav
call fd2_save_compute_checksum buf0 0x59CB
case ch12
buf 0 file tests/saves/battle/ch12.sav
call fd2_save_compute_checksum buf0 0x59CB
case ch13
buf 0 file tests/saves/battle/ch13.sav
call fd2_save_compute_checksum buf0 0x59CB
case ch14
buf 0 file tests/saves/battle/ch14.sav
call fd2_save_compute_checksum buf0 0x59CB
case ch15
buf 0 file tests/saves/battle/ch15.sav
call fd2_save_compute_checksum buf0 0x59CB
case ch16
buf 0 file tests/saves/battle/ch16.sav
call fd2_save_compute_checksum buf0 0x59CB
case ch17
buf 0 file tests/saves/battle/ch17.sav
call fd2_save_compute_checksum buf0 0x59CB
case ch18
buf 0 file tests/saves/battle/ch18.sav
call fd2_save_compute_checksum buf0 0x59CB
case ch19
buf 0 file tests/saves/battle/ch19.sav
call fd2_save_compute_checksum buf0 0x59CB
case ch20
buf 0 file tests/saves/battle/ch20.sav
call fd2_save_compute_checksum buf0 0x59CB
case ch21
buf 0 file tests/saves/battle/ch21.sav
call fd2_save_compute_checksum buf0 0x59CB
case ch22
buf 0 file tests/saves/battle/ch22.sav
call fd2_save_compute_checksum buf0 0x59CB
case ch23
buf 0 file tests/saves/battle/ch23.sav
call fd2_save_compute_checksum buf0 0x59CB
case ch24
buf 0 file tests/saves/battle/ch24.sav
call fd2_save_compute_checksum buf0 0x59CB
case ch25
buf 0 file tests/saves/battle/ch25.sav
call fd2_save_compute_checksum buf0 0x59CB
case ch26
buf 0 file tests/saves/battle/ch26.sav
call fd2_save_compute_checksum buf0 0x59CB
case ch27
buf 0 file tests/saves/battle/ch27.sav
call fd2_save_compute_checksum buf0 0x59CB
case ch28
buf 0 file tests/saves/battle/ch28.sav
call fd2_save_compute_checksum buf0 0x59CB
case ch29
buf 0 file tests/saves/battle/ch29.sav
call fd2_save_compute_checksum buf0 0x59CB
case ch30
buf 0 file tests/saves/battle/ch30.sav
call fd2_save_compute_checksum buf0 0x59CB
case fd2
buf 0 file fd2_game_files/FD2.SAV
call fd2_save_compute_checksum buf0 0x59CB
```
