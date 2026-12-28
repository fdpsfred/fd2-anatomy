# fd2_advance_rng_state

判斷者：agent

## 輸入

- 參數：沒有（本體不讀堆疊，0x4E893-0x4E8AE）。
- 亂數種子：唯一的輸入是 `data_fd2_shared_rng_seed`（0x4E895 以 16 位元讀取），每次執行前設成 0～0xFFFF 的每一個值。加法在 0x4E89B 以 16 位元自然溢位、0x4E89F-0x4E8A5 左旋 3 位，65536 個種子涵蓋每一種溢位與旋轉的結果。
- 輸出：0x4E8A8 寫回的種子（遊戲資料的寫入，工具依名稱比對）與 EAX。0x4E893 先清 EAX，回傳值是零擴展的 32 位元，多數呼叫者以整個 EAX 做有號除法（例如 0x2D894-0x2D89E），所以比全部 32 位元。
- 起始快照：CH02 戰場起點；函式不讀其他遊戲狀態，一章就夠。沒有堆積擁有者與指標欄位，沒有 callee，不需要替身。

共 65536 次執行。

```emu
function fd2_advance_rng_state
returns value
snapshots 2
seed 0-0xFFFF
```
