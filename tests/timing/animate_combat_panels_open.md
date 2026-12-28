# 戰鬥面板展開動畫的逐次呼叫計數

`fd2_animate_combat_panels_open(attacker_idx, defender_idx)`（`src/anim/anicombt.c`，原版 0x1EB05）是時序敏感的一般 C 函式：遊戲速度設為快速時，電腦單位（敵方與電腦控制的友軍）的物理攻擊開始前，在防守方旁邊（防守方能反擊時也在攻擊方旁邊）播 10 格戰鬥面板展開的動畫，每格直接畫在 VGA 畫面上並等 `delay(25)`（0x1EBBE-0x1EBC0）。本函式自己執行的指令只取決於 `fd2_check_can_counter_attack` 的結果（0x1EB34）：它決定第二塊面板是否計算位置、繪製、還原與釋放（0x1EB4C、0x1EB8E、0x1EBE0、0x1EC0E）；畫格數固定是 10（0x1EB5B），前 9 格等待之後還原畫面，最後一格留在畫面上（0x1EBC8）。

計數也包含照常執行的 `fd2_check_can_counter_attack` 與 `fd2_compute_combat_panel_screen_pos`。前者的路徑取決於防守方的麻痺回合數、兩個單位的位置與防守方裝備的武器（0x1F10F、0x1F120-0x1F14B、0x1F153-0x1F17D），後者取決於單位的面向與它在視窗內的位置（0x1EC70-0x1ECC2）。

驅動：第 1 章的待命快照，單位的位置、面向與裝備都是快照中的真實資料，視窗是從 (0, 13) 開始的 13×8 格，三個單位都在視窗內。

| 攻擊方、防守方 | 涵蓋的路徑 |
| --- | --- |
| 8 (3, 18)、10 (2, 18) | 相鄰而防守方能反擊：兩塊面板 |
| 10、8 | 同上，兩個角色對調 |
| 0 (7, 14)、10 (2, 18) | 不相鄰：只有防守方的面板，攻擊方面板的 `x` 寫成 `COMBAT_PANEL_POS_NONE` |

三個呼叫合起來，本函式的每條指令與每個條件跳躍的兩個方向都走到。兩個照常執行的函式只走到一部分：三個單位都面向下，面板都放在單位的右上方，所以沒有走到面向上或右、面板改放左側、靠近畫面上緣的情形（0x1EC83、0x1EC98、0x1ECA2-0x1ECC6）；防守方麻痺、沒有裝備武器、武器的最小射程不是 1 的情形也沒有走到。

8 號與 10 號同樣是敵方：30 章的待命快照中，視窗內都沒有相鄰的敵對單位。本函式、照常執行的兩個函式與它們呼叫的查詢函式都不讀 `team`（0x1EB05-0x1EC29、0x1EC2A-0x1ECC6、0x1F0DC-0x1F182、0x1B83D-0x1B8A5、0x1B722-0x1B74F、0x4E56C-0x4E582），所以不影響路徑。

替身與指紋：

| 函式 | 處理 | 理由 |
| --- | --- | --- |
| `delay` | `marker` | CRT 的 `delay` 以 INT 21h 讀 DOS 時間忙等，模擬器不能執行 INT；它只等待，不寫本函式讀的狀態 |
| `fd2_alloc_and_blit_indexed_sprite_chunk` | `stub`，回傳測試緩衝區 0 | 以 `malloc` 配置備份畫面的記憶體（0x15F4C），CRT 搜尋空閒區塊的次數取決於 heap 的狀態（0x3D2A5-0x3D2C0），與本函式無關；本函式只把回傳值原樣交給還原與釋放（0x1EB8C、0x1EBBC） |
| `fd2_cleanup_dialog_sprite_buffer`、`free` | `stub` | 還原並釋放上一列的備份（0x15E88、0x15E94）；測試緩衝區不是 heap 的區塊，不能交給它們。本函式不讀它們的回傳值 |
| `fd2_animate_combat_panels_open` | 指紋取兩個參數的值 | 兩邊的快照來自同一份存檔與同一串按鍵，單位陣列與視窗原點相同，所以兩個索引就決定能否反擊、兩個位置與查詢函式的路徑 |

```timing
snapshots idle 1
marker delay
stub fd2_alloc_and_blit_indexed_sprite_chunk eax=buf0
stub fd2_cleanup_dialog_sprite_buffer
stub free
call fd2_animate_combat_panels_open 8 10
call fd2_animate_combat_panels_open 10 8
call fd2_animate_combat_panels_open 0 10
track fd2_animate_combat_panels_open arg0:v arg1:v
```
