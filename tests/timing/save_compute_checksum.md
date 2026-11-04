# 存檔校驗的逐次呼叫計數

`fd2_save_compute_checksum(buf, size)` 在讀檔、存檔時對整個存檔緩衝區（0x59CB bytes，`src/save/save.c` 與四個呼叫端）計算校驗，輸入只有緩衝區內容與長度，不讀遊戲狀態，所以只用一張快照。輸入是 30 份真實的戰場起點存檔（`tests/saves/battle/`，每份正好 0x59CB bytes），逐份載入測試緩衝區後呼叫一次。

指紋：緩衝區 0x59CB bytes 的雜湊與長度。

```timing
snapshots idle 1
load buf0 tests/saves/battle/ch01.sav
call fd2_save_compute_checksum buf0 0x59CB
load buf0 tests/saves/battle/ch02.sav
call fd2_save_compute_checksum buf0 0x59CB
load buf0 tests/saves/battle/ch03.sav
call fd2_save_compute_checksum buf0 0x59CB
load buf0 tests/saves/battle/ch04.sav
call fd2_save_compute_checksum buf0 0x59CB
load buf0 tests/saves/battle/ch05.sav
call fd2_save_compute_checksum buf0 0x59CB
load buf0 tests/saves/battle/ch06.sav
call fd2_save_compute_checksum buf0 0x59CB
load buf0 tests/saves/battle/ch07.sav
call fd2_save_compute_checksum buf0 0x59CB
load buf0 tests/saves/battle/ch08.sav
call fd2_save_compute_checksum buf0 0x59CB
load buf0 tests/saves/battle/ch09.sav
call fd2_save_compute_checksum buf0 0x59CB
load buf0 tests/saves/battle/ch10.sav
call fd2_save_compute_checksum buf0 0x59CB
load buf0 tests/saves/battle/ch11.sav
call fd2_save_compute_checksum buf0 0x59CB
load buf0 tests/saves/battle/ch12.sav
call fd2_save_compute_checksum buf0 0x59CB
load buf0 tests/saves/battle/ch13.sav
call fd2_save_compute_checksum buf0 0x59CB
load buf0 tests/saves/battle/ch14.sav
call fd2_save_compute_checksum buf0 0x59CB
load buf0 tests/saves/battle/ch15.sav
call fd2_save_compute_checksum buf0 0x59CB
load buf0 tests/saves/battle/ch16.sav
call fd2_save_compute_checksum buf0 0x59CB
load buf0 tests/saves/battle/ch17.sav
call fd2_save_compute_checksum buf0 0x59CB
load buf0 tests/saves/battle/ch18.sav
call fd2_save_compute_checksum buf0 0x59CB
load buf0 tests/saves/battle/ch19.sav
call fd2_save_compute_checksum buf0 0x59CB
load buf0 tests/saves/battle/ch20.sav
call fd2_save_compute_checksum buf0 0x59CB
load buf0 tests/saves/battle/ch21.sav
call fd2_save_compute_checksum buf0 0x59CB
load buf0 tests/saves/battle/ch22.sav
call fd2_save_compute_checksum buf0 0x59CB
load buf0 tests/saves/battle/ch23.sav
call fd2_save_compute_checksum buf0 0x59CB
load buf0 tests/saves/battle/ch24.sav
call fd2_save_compute_checksum buf0 0x59CB
load buf0 tests/saves/battle/ch25.sav
call fd2_save_compute_checksum buf0 0x59CB
load buf0 tests/saves/battle/ch26.sav
call fd2_save_compute_checksum buf0 0x59CB
load buf0 tests/saves/battle/ch27.sav
call fd2_save_compute_checksum buf0 0x59CB
load buf0 tests/saves/battle/ch28.sav
call fd2_save_compute_checksum buf0 0x59CB
load buf0 tests/saves/battle/ch29.sav
call fd2_save_compute_checksum buf0 0x59CB
load buf0 tests/saves/battle/ch30.sav
call fd2_save_compute_checksum buf0 0x59CB
track fd2_save_compute_checksum arg0:h0x59CB arg1:v
```
