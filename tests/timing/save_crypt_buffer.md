# 存檔加解密的逐次呼叫計數

`fd2_save_crypt_buffer(buf, size)`（`src/save/save.c`）就地對 `buf` 起的 `size` bytes 做 XOR 加解密。每個呼叫者傳入的都是整個存檔緩衝區（0x59CB bytes）：讀檔後呼叫一次來解密，寫檔前呼叫一次來加密；存入存檔格的 `fd2_save_current_state_to_slot` 寫出後再呼叫一次，把緩衝區解回明文（0x3016F）。函式只讀緩衝區與兩個參數，不讀遊戲狀態，所以只用一張快照。

輸入是 30 份真實的戰場起點存檔（`tests/saves/battle/`），每份正好 0x59CB bytes，都是磁碟上的加密形式。逐份載入測試緩衝區後連續呼叫兩次：第一次是讀檔的解密；第二次的輸入是解出的明文，檢查碼也在其中，與存檔時加密的輸入相同。

函式只有一個逐 byte 的迴圈（0x4DBE9–0x4DBF6），沒有其他分支，也沒有 `REP` 字串指令，所以每次呼叫都走完全部的路徑，執行的指令數只取決於 `size`（0x4DBE2 載入 `ECX`）。

指紋：呼叫時緩衝區 0x59CB bytes 的雜湊與長度。長度決定迴圈次數；緩衝區內容不影響路徑，列入是為了分辨 60 次呼叫，讓兩邊只在輸入相同時互相比對。工具不會因為某個指紋只在一邊出現就判定不通過，所以兩邊共同的指紋要有 60 個，才表示每次呼叫都比對到了；加解密的結果是否正確由 [`tests/func_io/save_crypt_buffer.md`](../func_io/save_crypt_buffer.md) 比對。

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
