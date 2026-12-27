# 標題畫面 attract 的 runtime_char 配置

- 範圍：整局差分（`tools/wgd/`）的全部案例，runtime_char 指標指向標題 attract 配置的區塊時的檢查點（例如戰敗後回到標題主選單）。
- 對象：`RUNCHAR` 區塊，也就是 `data_fd2_battle_runtime_char_array_ptr`（0x53A45）指向的堆積區塊，條件是該區塊的可用長度（`RUNCHAR_ALLOC`）為 0xA0。
- 理由：
  - `fd2_title_attract_and_main_menu` 在 0x1FA5C～0x1FA80 先 `free` 舊的陣列，再把 `malloc(0xA0)`（0x1FA73 `PUSH 0xA0`、0x1FA78 `CALL malloc`）寫進指標。寫入 0x53A45 的指令只有 10 處，這是唯一指向 0xA0 區塊的一處：戰場陣列由 `fd2_load_save_and_init_engine`（0x102C3）與 `fd2_load_chapter_battle_data`（0x109DB）以 0x1E00 配置；`fd2_chapter_transition_menu`（0x2CB1B、0x2CCD1、0x2CCDB）與 `fd2_enter_town_facility`（0x2D166、0x2D170、0x2D195、0x2D30A）把指標設為 0，或暫時設成隊伍 roster 緩衝區（`data_fd2_shared_menu_party_roster_buffer_ptr`，0x53BF7，由 `main` 唯一一次 `malloc(0xA00)` 配置）。
  - 這個函式對 0x53A45 只有上述三處存取，它遞移呼叫到的函式（ANI 播放、資源載入、調色盤、音效、繪圖與 CRT）都沒有存取 0x53A45，所以這塊配置之後沒有被寫入，內容是堆積上留下的舊資料。完整案例集在這個條件下有 30 個檢查點兩邊都判定得出，29 個不同；不同的位置都是堆積空閒串列的指標，其餘 byte 相同。指標有兩種：指向串列的頭，也就是 DGROUP 內 CRT 近堆積描述子的節點（原版 0x527CC，執行時 0x0019B7CC；重建版 `__nheapblk` +0x1C，執行時 0x0020964C），兩支執行檔中這個變數的位置不同；指向堆積內的空閒區塊（例如原版 0x00209ECC 對重建版 0x0019AECC），兩支執行檔的堆積頁位址不同。
  - 戰場人數（`data_fd2_battle_party_member_count`）不隨這次配置改變，所以比對工具讀這個區塊時以可用長度為上限（`tools/wgd/snapshot.py`）。
  - 離開標題後，讀檔與章節載入都先 `free` 這塊再重新配置 0x1E00；若之後有流程在重新配置前讀到這塊，差異會出現在後面的檢查點，這項例外不會把它遮掉。
- 判斷者：agent

## 整局差分

| 欄位 | 條件 |
| --- | --- |
| RUNCHAR | `RUNCHAR_ALLOC=0xA0` |
