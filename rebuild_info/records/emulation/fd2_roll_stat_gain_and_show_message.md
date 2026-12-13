# fd2_roll_stat_gain_and_show_message

判斷者：agent

## 輸入

- 第 1 個參數（能力值指標，0x1E5B1、0x1E5B5）：測試緩衝區 `buf0`，能力值放在 `buf0+0`，初值 0xFFF8。0x1E5B5 是 16 位元的 `ADD word ptr [EDX],AX`，初值靠近 0xFFFF，成長量 8 以上時檢查 16 位元進位被丟掉、不寫到 +2。
- 第 2 個參數（成長值配對指標，0x1E537、0x1E53F、0x1E542）：指向 `buf0` 內 0x10 起的 12 組 2 byte 配對（`buf0` 在 RAM 之後 0x1000000，所以位址是 0x1000010～0x1000026，每組 +0 是 `min`、+1 是 `max`）。兩個 byte 都以 `MOVZX` 零擴展，範圍 = `max` − `min`（0x1E546），範圍為 0 時不抽亂數（0x1E548），否則以有號 `IDIV` 取餘數（0x1E551-0x1E554），所以配對涵蓋：
  - 範圍 0：(0,0) 成長量 0、不顯示（0x1E560）；(1,1)、(0xFF,0xFF) 成長量固定、仍顯示；
  - 範圍 1：(0,1) 成長量必為 0；
  - 正的範圍：(0,2)、(1,4)、(2,6)、(0,0xFF)（最大的正除數）；
  - 負的範圍（`max` < `min`，有號除數）：(5,2) 範圍 −3、(0x80,0x7F) 範圍 −1、(0xFF,0) 範圍 −255、(0x20,8) 範圍 −24。
  兩個呼叫者傳的是 `character_growth` 記錄中五組 `stat_growth_range` 的位址（呼叫點 0x1E45F～0x1E4C7、0x31699～0x316F1），函式只以 +0、+1 讀它，所以以緩衝區代替不改變受測的計算。
- 第 3 個參數（訊息頁編號）：0x1EA。函式只原樣推給 fd2_display_dialog_scene（0x1E599），該呼叫換成替身。
- 第 4 個參數（行號，0x1E53B、0x1E562）：0～5。3 是唯一的特例（0x1E562 的相等比較，DEC 成 2 並捲動），其餘只乘 0x17C0 當替身的參數、加 1 後回傳（0x1E5B8）。
- 亂數：每次執行前把種子設成 0～63（範圍不為 0 時 0x1E54A 抽一次）。
- 替身（三個都是畫面與輸入的過場，不寫受測函式讀寫的任何位置）：
  - fd2_scroll_portrait_dialog_text_up_one_line（0x1E568）：把 VGA 畫面上的對話文字上移一行；
  - fd2_clear_keyboard_buffer（0x1E56D）：手寫組語，經 BIOS 清鍵盤緩衝區，模擬器做不到軟體中斷；
  - fd2_display_dialog_scene（0x1E5A3）：逐字畫出訊息並等待；src/ 中沒有寫 `data_fd2_dialog_last_action_value_param` 的地方，所以 0x1E5AB 讀回的成長量不受它影響。替身的呼叫順序兩邊要相同，所以「成長量為 0 時不顯示」與「行號 3 時先捲動」的分支都被比對。
- 起始快照：CH02 的戰場起點；所有輸入都在緩衝區與種子，快照只提供程式本身。
- 堆積擁有者與指標欄位：`data_fd2_all_game_text_ptr`（0x1E59D 推入當 fd2_display_dialog_scene 的第 1 個參數；指向載入的 FDTXT.DAT entry 0，兩邊的堆積位址不同，以記號比對）。
- 回傳值是下一則訊息的行號，呼叫者以整個 EAX 當下一次呼叫的第 4 個參數或之後的行號（例如 0x1E4CF `MOV EBP,EAX`），比 32 位元。比對的寫入是 `buf0+0` 的能力值與 `data_fd2_dialog_last_action_value_param`（0x1E55A）。

每章 12 × 6 × 64 = 4608 次執行。

```emu
function fd2_roll_stat_gain_and_show_message
returns value
snapshots 2
arg buf
arg 0x1000010,0x1000012,0x1000014,0x1000016,0x1000018,0x100001A,0x100001C,0x100001E,0x1000020,0x1000022,0x1000024,0x1000026
arg 0x1EA
arg 0-5
seed 0-63
patch buf0+0=f8ff                       # stat 0xFFF8: a gain of 8 or more wraps in 16 bits
patch buf0+0x10=0000                    # (0,0): range 0, gain 0, nothing shown
patch buf0+0x12=0101                    # (1,1): range 0, gain 1, no RNG draw
patch buf0+0x14=ffff                    # (0xFF,0xFF): range 0, gain 0xFF
patch buf0+0x16=0001                    # (0,1): range 1, gain always 0
patch buf0+0x18=0002                    # (0,2)
patch buf0+0x1a=0104                    # (1,4)
patch buf0+0x1c=0206                    # (2,6)
patch buf0+0x1e=00ff                    # (0,0xFF): largest positive range
patch buf0+0x20=0502                    # (5,2): range -3, signed IDIV
patch buf0+0x22=807f                    # (0x80,0x7F): range -1
patch buf0+0x24=ff00                    # (0xFF,0): range -255
patch buf0+0x26=2008                    # (0x20,8): range -24
owner data_fd2_all_game_text_ptr
pointer data_fd2_all_game_text_ptr+0
stub fd2_scroll_portrait_dialog_text_up_one_line
stub fd2_clear_keyboard_buffer
stub fd2_display_dialog_scene
```
