# 存檔加解密的逐次呼叫計數

`fd2_save_crypt_buffer(buf, size)` 就地對整個存檔緩衝區（0x59CB bytes）做 XOR 加解密，讀檔時解密剛讀入的檔案內容，存檔時加密、寫出後再呼叫一次解回明文（`src/save/save.c`、`src/life/main.c`、`src/anim/aniend.c`、`src/ui_menu/menufld.c` 的呼叫端）。輸入只有緩衝區內容與長度，不讀遊戲狀態，所以只用一張快照。輸入是 30 份真實的戰場起點存檔（`tests/saves/battle/`，每份正好 0x59CB bytes，是磁碟上的加密形式）：逐份載入測試緩衝區後連續呼叫兩次，第一次是讀檔的解密，第二次的輸入是解出的明文，與存檔時加密的輸入相同。

指紋：呼叫時緩衝區 0x59CB bytes 的雜湊與長度。

```timing
snapshots idle 1
load buf0 tests/saves/battle/ch01.sav
call fd2_save_crypt_buffer buf0 0x59CB
call fd2_save_crypt_buffer buf0 0x59CB
load buf0 tests/saves/battle/ch02.sav
call fd2_save_crypt_buffer buf0 0x59CB
call fd2_save_crypt_buffer buf0 0x59CB
load buf0 tests/saves/battle/ch03.sav
call fd2_save_crypt_buffer buf0 0x59CB
call fd2_save_crypt_buffer buf0 0x59CB
load buf0 tests/saves/battle/ch04.sav
call fd2_save_crypt_buffer buf0 0x59CB
call fd2_save_crypt_buffer buf0 0x59CB
load buf0 tests/saves/battle/ch05.sav
call fd2_save_crypt_buffer buf0 0x59CB
call fd2_save_crypt_buffer buf0 0x59CB
load buf0 tests/saves/battle/ch06.sav
call fd2_save_crypt_buffer buf0 0x59CB
call fd2_save_crypt_buffer buf0 0x59CB
load buf0 tests/saves/battle/ch07.sav
call fd2_save_crypt_buffer buf0 0x59CB
call fd2_save_crypt_buffer buf0 0x59CB
load buf0 tests/saves/battle/ch08.sav
call fd2_save_crypt_buffer buf0 0x59CB
call fd2_save_crypt_buffer buf0 0x59CB
load buf0 tests/saves/battle/ch09.sav
call fd2_save_crypt_buffer buf0 0x59CB
call fd2_save_crypt_buffer buf0 0x59CB
load buf0 tests/saves/battle/ch10.sav
call fd2_save_crypt_buffer buf0 0x59CB
call fd2_save_crypt_buffer buf0 0x59CB
load buf0 tests/saves/battle/ch11.sav
call fd2_save_crypt_buffer buf0 0x59CB
call fd2_save_crypt_buffer buf0 0x59CB
load buf0 tests/saves/battle/ch12.sav
call fd2_save_crypt_buffer buf0 0x59CB
call fd2_save_crypt_buffer buf0 0x59CB
load buf0 tests/saves/battle/ch13.sav
call fd2_save_crypt_buffer buf0 0x59CB
call fd2_save_crypt_buffer buf0 0x59CB
load buf0 tests/saves/battle/ch14.sav
call fd2_save_crypt_buffer buf0 0x59CB
call fd2_save_crypt_buffer buf0 0x59CB
load buf0 tests/saves/battle/ch15.sav
call fd2_save_crypt_buffer buf0 0x59CB
call fd2_save_crypt_buffer buf0 0x59CB
load buf0 tests/saves/battle/ch16.sav
call fd2_save_crypt_buffer buf0 0x59CB
call fd2_save_crypt_buffer buf0 0x59CB
load buf0 tests/saves/battle/ch17.sav
call fd2_save_crypt_buffer buf0 0x59CB
call fd2_save_crypt_buffer buf0 0x59CB
load buf0 tests/saves/battle/ch18.sav
call fd2_save_crypt_buffer buf0 0x59CB
call fd2_save_crypt_buffer buf0 0x59CB
load buf0 tests/saves/battle/ch19.sav
call fd2_save_crypt_buffer buf0 0x59CB
call fd2_save_crypt_buffer buf0 0x59CB
load buf0 tests/saves/battle/ch20.sav
call fd2_save_crypt_buffer buf0 0x59CB
call fd2_save_crypt_buffer buf0 0x59CB
load buf0 tests/saves/battle/ch21.sav
call fd2_save_crypt_buffer buf0 0x59CB
call fd2_save_crypt_buffer buf0 0x59CB
load buf0 tests/saves/battle/ch22.sav
call fd2_save_crypt_buffer buf0 0x59CB
call fd2_save_crypt_buffer buf0 0x59CB
load buf0 tests/saves/battle/ch23.sav
call fd2_save_crypt_buffer buf0 0x59CB
call fd2_save_crypt_buffer buf0 0x59CB
load buf0 tests/saves/battle/ch24.sav
call fd2_save_crypt_buffer buf0 0x59CB
call fd2_save_crypt_buffer buf0 0x59CB
load buf0 tests/saves/battle/ch25.sav
call fd2_save_crypt_buffer buf0 0x59CB
call fd2_save_crypt_buffer buf0 0x59CB
load buf0 tests/saves/battle/ch26.sav
call fd2_save_crypt_buffer buf0 0x59CB
call fd2_save_crypt_buffer buf0 0x59CB
load buf0 tests/saves/battle/ch27.sav
call fd2_save_crypt_buffer buf0 0x59CB
call fd2_save_crypt_buffer buf0 0x59CB
load buf0 tests/saves/battle/ch28.sav
call fd2_save_crypt_buffer buf0 0x59CB
call fd2_save_crypt_buffer buf0 0x59CB
load buf0 tests/saves/battle/ch29.sav
call fd2_save_crypt_buffer buf0 0x59CB
call fd2_save_crypt_buffer buf0 0x59CB
load buf0 tests/saves/battle/ch30.sav
call fd2_save_crypt_buffer buf0 0x59CB
call fd2_save_crypt_buffer buf0 0x59CB
track fd2_save_crypt_buffer arg0:h0x59CB arg1:v
```
