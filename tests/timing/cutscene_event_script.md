# 過場事件腳本查表的逐次呼叫計數

`fd2_get_cutscene_event_script(event_id)`（`src/table/table.c`）以過場事件編號為索引（從 0 起算），從 `data_fd2_chapter_cutscene_event_script_ptr_table_106` 讀出那段過場腳本的指標。本體是沒有分支的直線碼（0x4E7F8-0x4E808：`PUSH EBP`、`MOV EBP,ESP`、`MOV EAX,[EBP+8]`、`SHL EAX,2`、`MOV EAX,[EAX+0x627D8]`、`POP EBP`、`RET`），不論參數與記憶體內容是什麼，執行的指令都相同。

函式只讀堆疊上的參數與這張唯讀的表，不讀會隨遊戲狀態改變的資料，所以只用一張快照。表有 106 個元素，對應事件 0～105；驅動以第一個事件 0、最後一個事件 105 與中間的 10、24、84 各直接呼叫一次。這些都是遊戲會傳入的值：唯一呼叫者 `fd2_cutscene_event_trigger` 在 0x1367B 推入它自己的參數，而它的呼叫者推入的都是常數，涵蓋 0～105 的每個編號，沒有範圍外的值。只有一條路徑，全部涵蓋。

指紋：

| 函式 | 指紋 | 理由 |
| --- | --- | --- |
| `fd2_get_cutscene_event_script` | `arg0:x` | 參數只在 0x4E7FB 讀入 EAX、0x4E7FE 左移 2 位（乘以 4）、0x4E801 當位址的一部分，沒有比較或條件跳躍，不影響執行的指令 |

```timing
snapshots idle 1
call fd2_get_cutscene_event_script 0
call fd2_get_cutscene_event_script 10
call fd2_get_cutscene_event_script 24
call fd2_get_cutscene_event_script 84
call fd2_get_cutscene_event_script 105
track fd2_get_cutscene_event_script arg0:x
```
