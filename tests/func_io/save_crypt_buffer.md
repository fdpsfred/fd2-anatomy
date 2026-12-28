# 存檔加解密

`fd2_save_crypt_buffer(buf, size)`（`src/save/save.c`）就地對 `buf` 起的 `size` bytes 做 XOR 加解密，加密與解密是同一個運算。每個呼叫者傳入的都是整個存檔緩衝區（0x59CB bytes）：讀檔後呼叫一次來解密，寫檔前呼叫一次來加密；存入存檔格的 `fd2_save_current_state_to_slot` 寫出後再呼叫一次，把緩衝區解回明文。函式只讀緩衝區與兩個參數，不讀遊戲資料，所以快照只提供要執行的程式，用哪一張都不影響結果。

輸入是 31 份真實存檔，每份正好 0x59CB bytes，都是磁碟上的加密形式：30 份戰場起點存檔（`tests/saves/battle/`）與遊戲目錄的 `fd2_game_files/FD2.SAV`。每個案例對同一緩衝區連續呼叫兩次：第一次是讀檔的解密；第二次的輸入是解出的明文，檢查碼也在其中，與存檔時加密的輸入相同。兩次呼叫後緩衝區會回到檔案原來的內容，但工具在每次呼叫後都比對緩衝區，所以第一次解出的明文也比對得到。

函式只有一個逐 byte 的迴圈，沒有其他分支，每個案例都走完全部的路徑。它沒有回傳值，所以 `returns` 寫 `void`。

```funcio
snapshot range 2
returns fd2_save_crypt_buffer void
case ch01
buf 0 file tests/saves/battle/ch01.sav
call fd2_save_crypt_buffer buf0 0x59CB
call fd2_save_crypt_buffer buf0 0x59CB
case ch02
buf 0 file tests/saves/battle/ch02.sav
call fd2_save_crypt_buffer buf0 0x59CB
call fd2_save_crypt_buffer buf0 0x59CB
case ch03
buf 0 file tests/saves/battle/ch03.sav
call fd2_save_crypt_buffer buf0 0x59CB
call fd2_save_crypt_buffer buf0 0x59CB
case ch04
buf 0 file tests/saves/battle/ch04.sav
call fd2_save_crypt_buffer buf0 0x59CB
call fd2_save_crypt_buffer buf0 0x59CB
case ch05
buf 0 file tests/saves/battle/ch05.sav
call fd2_save_crypt_buffer buf0 0x59CB
call fd2_save_crypt_buffer buf0 0x59CB
case ch06
buf 0 file tests/saves/battle/ch06.sav
call fd2_save_crypt_buffer buf0 0x59CB
call fd2_save_crypt_buffer buf0 0x59CB
case ch07
buf 0 file tests/saves/battle/ch07.sav
call fd2_save_crypt_buffer buf0 0x59CB
call fd2_save_crypt_buffer buf0 0x59CB
case ch08
buf 0 file tests/saves/battle/ch08.sav
call fd2_save_crypt_buffer buf0 0x59CB
call fd2_save_crypt_buffer buf0 0x59CB
case ch09
buf 0 file tests/saves/battle/ch09.sav
call fd2_save_crypt_buffer buf0 0x59CB
call fd2_save_crypt_buffer buf0 0x59CB
case ch10
buf 0 file tests/saves/battle/ch10.sav
call fd2_save_crypt_buffer buf0 0x59CB
call fd2_save_crypt_buffer buf0 0x59CB
case ch11
buf 0 file tests/saves/battle/ch11.sav
call fd2_save_crypt_buffer buf0 0x59CB
call fd2_save_crypt_buffer buf0 0x59CB
case ch12
buf 0 file tests/saves/battle/ch12.sav
call fd2_save_crypt_buffer buf0 0x59CB
call fd2_save_crypt_buffer buf0 0x59CB
case ch13
buf 0 file tests/saves/battle/ch13.sav
call fd2_save_crypt_buffer buf0 0x59CB
call fd2_save_crypt_buffer buf0 0x59CB
case ch14
buf 0 file tests/saves/battle/ch14.sav
call fd2_save_crypt_buffer buf0 0x59CB
call fd2_save_crypt_buffer buf0 0x59CB
case ch15
buf 0 file tests/saves/battle/ch15.sav
call fd2_save_crypt_buffer buf0 0x59CB
call fd2_save_crypt_buffer buf0 0x59CB
case ch16
buf 0 file tests/saves/battle/ch16.sav
call fd2_save_crypt_buffer buf0 0x59CB
call fd2_save_crypt_buffer buf0 0x59CB
case ch17
buf 0 file tests/saves/battle/ch17.sav
call fd2_save_crypt_buffer buf0 0x59CB
call fd2_save_crypt_buffer buf0 0x59CB
case ch18
buf 0 file tests/saves/battle/ch18.sav
call fd2_save_crypt_buffer buf0 0x59CB
call fd2_save_crypt_buffer buf0 0x59CB
case ch19
buf 0 file tests/saves/battle/ch19.sav
call fd2_save_crypt_buffer buf0 0x59CB
call fd2_save_crypt_buffer buf0 0x59CB
case ch20
buf 0 file tests/saves/battle/ch20.sav
call fd2_save_crypt_buffer buf0 0x59CB
call fd2_save_crypt_buffer buf0 0x59CB
case ch21
buf 0 file tests/saves/battle/ch21.sav
call fd2_save_crypt_buffer buf0 0x59CB
call fd2_save_crypt_buffer buf0 0x59CB
case ch22
buf 0 file tests/saves/battle/ch22.sav
call fd2_save_crypt_buffer buf0 0x59CB
call fd2_save_crypt_buffer buf0 0x59CB
case ch23
buf 0 file tests/saves/battle/ch23.sav
call fd2_save_crypt_buffer buf0 0x59CB
call fd2_save_crypt_buffer buf0 0x59CB
case ch24
buf 0 file tests/saves/battle/ch24.sav
call fd2_save_crypt_buffer buf0 0x59CB
call fd2_save_crypt_buffer buf0 0x59CB
case ch25
buf 0 file tests/saves/battle/ch25.sav
call fd2_save_crypt_buffer buf0 0x59CB
call fd2_save_crypt_buffer buf0 0x59CB
case ch26
buf 0 file tests/saves/battle/ch26.sav
call fd2_save_crypt_buffer buf0 0x59CB
call fd2_save_crypt_buffer buf0 0x59CB
case ch27
buf 0 file tests/saves/battle/ch27.sav
call fd2_save_crypt_buffer buf0 0x59CB
call fd2_save_crypt_buffer buf0 0x59CB
case ch28
buf 0 file tests/saves/battle/ch28.sav
call fd2_save_crypt_buffer buf0 0x59CB
call fd2_save_crypt_buffer buf0 0x59CB
case ch29
buf 0 file tests/saves/battle/ch29.sav
call fd2_save_crypt_buffer buf0 0x59CB
call fd2_save_crypt_buffer buf0 0x59CB
case ch30
buf 0 file tests/saves/battle/ch30.sav
call fd2_save_crypt_buffer buf0 0x59CB
call fd2_save_crypt_buffer buf0 0x59CB
case fd2
buf 0 file fd2_game_files/FD2.SAV
call fd2_save_crypt_buffer buf0 0x59CB
call fd2_save_crypt_buffer buf0 0x59CB
```
