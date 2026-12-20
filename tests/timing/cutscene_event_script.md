# 過場事件腳本查表的逐次呼叫計數

`fd2_get_cutscene_event_script(event_id)`（`src/table/table.c`）以過場事件編號為索引，從 `data_fd2_chapter_cutscene_event_script_ptr_table_106` 讀出那段過場腳本的指標。本體是沒有分支的直線碼（0x4E7F8-0x4E808：`PUSH EBP`、`MOV EBP,ESP`、`MOV EAX,[EBP+8]`、`SHL EAX,2`、`MOV EAX,[EAX+0x627D8]`、`POP EBP`、`RET`），執行的指令與參數的值、記憶體內容都無關。

不讀會隨遊戲狀態改變的資料（表是唯讀的），所以只用一張快照。驅動以事件 0、10、24、84、105 各直接呼叫一次（唯一呼叫者 `fd2_cutscene_event_trigger` 在 0x1367B 推入它自己的參數，它的呼叫者推入的都是 0～0x69 的常數）。只有一條路徑，全部涵蓋。

指紋：

| 函式 | 指紋 | 理由 |
| --- | --- | --- |
| `fd2_get_cutscene_event_script` | `arg0:x` | 參數只在 0x4E7FB 讀入 EAX、0x4E7FE 左移、0x4E801 當位址的一部分，沒有比較或條件跳躍，不影響執行的指令 |

```timing
snapshots idle 1
call fd2_get_cutscene_event_script 0
call fd2_get_cutscene_event_script 10
call fd2_get_cutscene_event_script 24
call fd2_get_cutscene_event_script 84
call fd2_get_cutscene_event_script 105
track fd2_get_cutscene_event_script arg0:x
```
