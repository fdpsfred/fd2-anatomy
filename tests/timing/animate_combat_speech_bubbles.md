# 戰鬥面板展開動畫的逐次呼叫計數

`fd2_animate_combat_speech_bubbles(attacker_idx, defender_idx)`（`src/anim/anicombt.c`，原版 0x1EB05）是時序敏感的一般 C 函式：電腦單位的快速物理攻擊開始時，在防守方旁邊（防守方能反擊時也在攻擊方旁邊）播 10 格戰鬥面板展開的動畫，每格直接畫在 VGA 畫面上並等 `delay(25)`（0x1EBBE-0x1EBC0）。執行的指令只取決於 `fd2_check_can_counter_attack` 的結果（0x1EB34）：它決定第二塊面板是否計算位置、繪製、還原與釋放（0x1EB4C、0x1EB8E、0x1EBE0、0x1EC0E）；畫格數固定是 10。

驅動：第 1 章的待命快照，單位的位置、面向與裝備都是快照中的真實資料，視窗原點是 (0, 13)，三個單位都在視窗內。

| 攻擊方、防守方 | 涵蓋的路徑 |
| --- | --- |
| 8 (3, 18)、10 (2, 18) | 相鄰而防守方能反擊：兩塊面板 |
| 10、8 | 同上，兩個角色對調 |
| 0 (7, 14)、10 (2, 18) | 不相鄰：只有防守方的面板，`x` 寫成 `COMBAT_BUBBLE_POS_NONE` |

8 號與 10 號同一隊：30 章的待命快照中，視窗內都沒有相鄰的敵對單位。這個函式與它照常執行的兩個 callee 都不讀 `team`（0x1F0DC-0x1F182、0x1EC2A-0x1ECC6），所以不影響路徑。

替身與指紋：

| 函式 | 處理 | 理由 |
| --- | --- | --- |
| `delay` | `marker` | CRT 的 `delay` 以 INT 21h 讀 DOS 時間忙等，模擬器不能執行 INT；它只等待，不寫本函式讀的狀態 |
| `fd2_alloc_and_blit_indexed_sprite_chunk` | `stub`，回傳測試緩衝區 0 | 屬於別的單位，並以 `malloc` 配置記憶體；本函式只把回傳值原樣交給還原與釋放（0x1EB8C、0x1EBBC） |
| `fd2_cleanup_dialog_sprite_buffer`、`free` | `stub` | 與上一列成對，沒有回傳值 |
| `fd2_animate_combat_speech_bubbles` | 指紋取兩個參數的值 | 兩邊的快照來自同一份存檔與同一串按鍵，單位陣列與視窗原點相同，所以兩個索引就決定能否反擊與兩個位置 |

`fd2_check_can_counter_attack` 與 `fd2_compute_combat_bubble_screen_pos` 照常執行並計入。

```timing
snapshots idle 1
marker delay
stub fd2_alloc_and_blit_indexed_sprite_chunk eax=buf0
stub fd2_cleanup_dialog_sprite_buffer
stub free
call fd2_animate_combat_speech_bubbles 8 10
call fd2_animate_combat_speech_bubbles 10 8
call fd2_animate_combat_speech_bubbles 0 10
track fd2_animate_combat_speech_bubbles arg0:v arg1:v
```
