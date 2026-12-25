# 判斷說話者的步驟

紀錄的欄位見 `rebuild_info/records/_index.md` 的 `dialog_speakers/` 一節。說話者由讀過證據的人逐處決定；不可由腳本產生 `name`、`basis` 或整組套用，也不可只看台詞的語氣就下結論。

## 標記怎麼變成一張臉

`fd2_display_dialog_scene`（0x15F84，`src/dialog/dialog.c`）：

- `*_BY_CHAR_ID` 的運算元是角色編號，經 `fd2_find_char_by_id_or_template`（0x12C60）找戰場單位，再找隊伍名冊，畫的是那筆紀錄的 `form_id`。例外是 `TOP_BY_CHAR_ID` 的 0x27：直接當 DATO.DAT 的編號（0x161A2）。
- `*_BY_SLOT` 的運算元是戰場單位陣列（`data_fd2_battle_runtime_char_array_ptr`）的索引，程式當場讀那一格的 `form_id`。

戰場單位陣列的內容（`fd2_load_chapter_battle_data`，`src/rsrc/rsrc.c`）：

- 前 `party_slot_count` 格是我方，依隊伍名冊的順序放。第 14 章以前，格 6 保留給鐵諾。隊伍不滿的格填 0。玩家可以在出戰編成時選人的章，這些格是誰會隨玩家而不同。
- 之後由 `fd2_place_spawn_group_and_dump_tmp` 依呼叫順序接上：群組 0 在載入時放，其他群組由章節的 init／end／事件處理函式放；同一群組依出場紀錄的順序。單位陣亡後仍佔著它的格。
- 少數處理函式會直接改寫陣列（換人、清空、重用格），要讀那一章的函式才知道。

## 每一章要做的事

1. `python tools/dialog_speakers/evidence.py <筆號> --out workspace/dialog_speakers/entry_NN.txt`，讀全部輸出。
2. 對每個 `*_BY_SLOT` 標記：查出哪些函式顯示這一頁（章節的 init／end／post 函式、`src/field/chevt1.c`、`chevt2.c` 的事件函式、掉落物事件），顯示時哪些群組已經放好、依什麼順序，算出那一格是誰；再以戰場存檔與台詞內容核對。同一頁由不同路徑顯示、或群組的順序不固定時，每一種情形都要看。
3. 讀整章的 `*_BY_CHAR_ID` 標記：台詞與這個角色編號是否相符。說話者與名稱表不同（例如共用編號的單位在劇情中有名字）時寫一列。
4. 有把握的寫 `確定`；證據不夠的寫 `待確認`，並寫明原因與缺什麼。
5. `python tools/dialog_speakers/speakers.py --entry <筆號>` 沒有這一筆的問題。
