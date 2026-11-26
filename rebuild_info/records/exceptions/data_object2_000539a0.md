# object2_000539a0 的資料定義缺陷例外

- 範圍：資料點名（`tools/data_rollcall/`）檢查 7，資料物件 `object2_000539a0`。
- 對象：`data_fd2_graphics_char_sprite_shake_jitter_bit`（0x53A04，Ghidra 與 src/ 都定義成 1 byte）被 fd2_paint_char_sprite_at_world_pos 在 0x128EF 以 dword 讀取，範圍 0x53A04～0x53A07 超出資料項目結尾 3 byte。
- 理由：
  - 這個全域在原版是 4 byte 的整數：0x128EF 是 `ADD EBX,dword ptr [0x53A04]`；唯一的寫入 0x12801 `XOR byte ptr [0x53A04],0x1` 是編譯器把整數的 `^= 1` 縮成 byte 運算（同一種寫法的 0x53A40 在 0x11F0F 以 byte XOR、在 0x121E6 以 dword 讀取，src/ 宣告成 `uint32`）。
  - src/ 目前把它宣告成 `uint8`。改成 `uint32` 會改變 0x128EF 對應的指令，屬於 fd2_paint_char_sprite_at_world_pos 的逐函式改寫，不在資料物件設計的範圍內；Ghidra 的資料型別跟隨 src/ 的宣告，所以改寫之前資料項目維持 1 byte，這筆讀取就超出項目結尾。
  - 行為一致：0x53A05～0x53A07 沒有任何寫入（唯一的寫入只動 0x53A04 的最低 bit），啟動時被 `_cstart_` 清成 0（0x3CB57-0x3CB65），dword 讀到的值等於那個 byte，也就是 0 或 1；重建版讀 1 byte 後零擴展，得到同一個值。
  - 逐函式改寫把全域改成 `uint32`、Ghidra 的資料項目改成 4 byte 之後，這項缺陷消失，本例外刪除（`rebuild_info/records/data/object2_000539a0.md`「交出的事項」第 1 項）。
- 判斷者：agent-design

## 資料定義缺陷

| 缺陷 | 依據 |
| --- | --- |
| long:M:000128ef:R | 00012801, 000128ef |
