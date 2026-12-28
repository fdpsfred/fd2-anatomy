# 存檔校驗的逐次呼叫計數

`fd2_save_compute_checksum(buf, size)`（`src/save/save.c`）把 `buf` 起的前 `size` − 4 個 byte 逐一加總，最後 4 bytes 是檢查碼欄位，不列入加總。四個呼叫者傳入的都是整個存檔緩衝區（0x59CB bytes）：兩個在存檔時計算檢查碼，兩個在讀檔後核對檢查碼。函式只讀緩衝區與兩個參數，不讀遊戲狀態，所以只用一張快照。

輸入是 30 份真實的戰場起點存檔（`tests/saves/battle/`），每份正好 0x59CB bytes，逐份載入測試緩衝區後呼叫一次。檔案是磁碟上的加密形式，規格沒有先解密；遊戲呼叫這個函式時緩衝區是明文，但內容不影響執行的指令數，所以不影響計數。

函式只有一個逐 byte 的迴圈（0x4DBCD–0x4DBD0），沒有其他分支，也沒有 `REP` 字串指令，所以每次呼叫都走完全部的路徑，執行的指令數只取決於 `size`（0x4DBC3 載入 `ECX`，0x4DBC6 減 4）。

指紋：呼叫時緩衝區 0x59CB bytes 的雜湊與長度。長度決定迴圈次數；緩衝區內容不影響路徑，列入是為了分辨 30 次呼叫，讓兩邊只在輸入相同時互相比對。加總的結果是否正確由 [`tests/func_io/save_compute_checksum.md`](../func_io/save_compute_checksum.md) 比對。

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
