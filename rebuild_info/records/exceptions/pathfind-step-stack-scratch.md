# 路徑搜尋的 step stack 是純暫存

- 範圍：函式級模擬差分（`tools/emu/`）的全部函式與全部快照；只排除寫入的比對，live-in 照常檢查。
- 對象：`data_fd2_battle_pathfind_step_stack`（0x60079，256 byte）。
- 理由：
  - 原版只有 4 條指令取它的位址（`LEA` @ 0x4E0CC、0x4E252、0x4E3DA、0x4E42B），洪水填充（0x4E0DC，每層 7 byte）與方向 DFS（0x4E27C，每層 8 byte）都以 EDI 在表上手刻遞迴框架，其餘存取都經由這些暫存器。
  - 每次讀取的都是同一次頂層呼叫中先前已寫入的框架：遞迴體只讀回自己與上層的框架，`fd2_pathfind_count_unique_directions` 與 `fd2_pathfind_check_destination_save_path` 只走深度 0x60077 以內、本次尋路已寫入的框架。呼叫前的內容讀不到，返回後的內容沒有讀者。
  - 遞迴深度不超過步數預算 + 1（最多 29 層，最多寫到第 232 byte），不會越過表尾寫到 `data_fd2_battle_pathfind_mode_flags`；深度上限的完整依據見 `program_info/pathfind.md`「Step stack（0x60079，256 bytes）：純暫存與深度上限」。
  - 重建版的洪水填充與方向 DFS 都在這張表上寫與原版相同的框架（`floodfill_step_frame`、`pathfind_step_frame`，`src/util/pathfnd.c`）；框架中的格位址隨 tile map 的載入位址而異，是這張表在兩邊唯一可能不同的內容。
- 判斷者：agent

## 函式級模擬差分

| 全域 |
| --- |
| `data_fd2_battle_pathfind_step_stack` |
