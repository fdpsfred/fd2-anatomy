# 過場事件腳本查表

`fd2_get_cutscene_event_script(event_id)`（`src/table/table.c`）以過場事件編號為索引（從 0 起算），回傳 `data_fd2_chapter_cutscene_event_script_ptr_table_106` 中那個元素的值（0x4E7FB `MOV EAX,[EBP+8]`、0x4E7FE `SHL EAX,2`、0x4E801 `MOV EAX,[EAX+0x627D8]`），也就是 0x62980 起的過場腳本中，第 `event_id` 段的位址。除了參數，函式只讀這張唯讀的表，遊戲狀態不影響結果，所以只用一張 CH01 待命快照。

沒有緩衝區。唯一呼叫者 `fd2_cutscene_event_trigger` 在 0x1367B 推入它自己的參數，而它的呼叫者推入的都是 0～0x69 的常數；表的 106 個元素對應事件 0～105。案例是下列五個事件：

- 0：第一段。
- 10：中間的一般腳本。
- 24：宣告的「角色、方向」配對比實際內容多一對，解讀時會讀到下一段的開頭。
- 84：內容有兩組動作，但開頭的組數是 1，第二組不會執行。
- 105：最後一段。

這些腳本由呼叫者解讀，本函式只回傳位址。本體沒有分支，五個案例都走同一條路徑。

表的 106 個元素是指標，兩邊各自指向自己的腳本資料，所以以 `pointer` 宣告，讀到時比「名稱加位移」的記號。回傳值同樣是指標，以 `returns ... pointer` 比記號。腳本資料在原版由 Ghidra 逐段標成 `data_fd2_chapter_cutscene_event_script_000`～`105`（0x62980 起），在 src/ 是 `src/table/chtab3.c` 的檔案層級 static `cutscene_event_script_data[2898]`，兩邊沒有共同的名稱，所以以 `same` 宣告從原版第一段開頭起的 2898 bytes（src/ 宣告的大小）與重建版整個陣列是同一份資料，指進去的指標兩邊都換成 `&same:script+位移`。

```funcio
snapshot idle 1
returns fd2_get_cutscene_event_script pointer
pointer data_fd2_chapter_cutscene_event_script_ptr_table_106+0 106
same script 2898 data_fd2_chapter_cutscene_event_script_000 cutscene_event_script_data
case event_0
call fd2_get_cutscene_event_script 0
case event_10
call fd2_get_cutscene_event_script 10
case event_24
call fd2_get_cutscene_event_script 24
case event_84
call fd2_get_cutscene_event_script 84
case event_105
call fd2_get_cutscene_event_script 105
```
