# 存檔校驗

`fd2_save_compute_checksum(buf, size)` 在讀檔、存檔時對整個存檔緩衝區（0x59CB bytes，`src/save/save.c` 與四個呼叫端）計算校驗並回傳 32 位元的和，輸入只有緩衝區內容與長度。輸入是 31 份真實存檔，每份正好 0x59CB bytes：30 份戰場起點存檔（`tests/saves/battle/`）與遊戲目錄的 `fd2_game_files/FD2.SAV`。快照只提供程式本身，不影響結果。

原版改寫 EBX 不保存（ADR 0001：宣告的改寫集合是預設集合加上 EBX），所以 callee-saved 暫存器照樣逐一比對，C 版結束時的 EBX 也要與原版相同。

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
