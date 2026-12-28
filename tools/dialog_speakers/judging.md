# 判斷說話者的步驟

紀錄的檔案與欄位見 [`rebuild_info/records/_index.md` 的「dialog_speakers/」一節](../../rebuild_info/records/_index.md#dialog_speakers對話說話者)。說話者由讀過證據的人逐處決定；不可由腳本產生 `name`、`basis` 或整組套用，也不可只看台詞的語氣就下結論。

## 標記怎麼變成一張臉

`fd2_display_dialog_scene`（0x15F84，`src/dialog/dialog.c`）：

- `*_BY_CHAR_ID` 的運算元是角色編號，由 `fd2_find_char_by_id_or_template`（0x12C60）找出那個人的紀錄，畫的是紀錄中的 `form_id`。它先找戰場單位：取第一個活著的；同編號的都已陣亡時，取最後一個陣亡的。戰場單位中完全沒有這個編號，才找隊伍名冊。例外是 `TOP_BY_CHAR_ID` 的 0x27：直接當 DATO.DAT 的編號（在 0x161A2 比較）；`BOTTOM_BY_CHAR_ID` 沒有這個例外。
- `*_BY_SLOT` 的運算元是戰場單位陣列（`data_fd2_battle_runtime_char_array_ptr`）的索引，程式當場讀那一格的 `form_id`，不檢查那一格是否陣亡。

`fd2_load_chapter_battle_data`（0x1088D，`src/rsrc/rsrc.c`）每次載入一章都重建戰場單位陣列，內容依序是：

- 前 `party_slot_count` 格是我方，依隊伍名冊的順序放。第 4～13 章的格 6 保留給鐵諾（第 1～3 章的我方不到 7 格）：輪到這一格的隊員不是他時，這一格空著，那名隊員放到下一格。空著的格與隊伍不滿的格整格填 0，只設陣亡旗標。玩家在出戰編成（`fd2_run_recruitment_or_branch_screen`）選人時，選上的人會移到名冊中索爾之後的位置，所以這些格是誰會隨玩家而不同。
- 之後由 `fd2_place_spawn_group_and_dump_tmp`（0x10B4E）依呼叫順序接上：群組 0 在載入時放，其他群組由章節的 init、end 與事件處理函式放，有的經過共用的演出函式；同一群組依出場紀錄的順序。單位陣亡後仍佔著它的格，`form_id` 也不變。
- 有兩個處理函式會直接改寫某一格的 `form_id` 與 `char_id`：`fd2_chapter_event_handler_1e__ch9_laiten_defeat`（0x34A7A）把格 0x0B 的敵方萊汀（0x76）換成友軍萊汀（0x06）；`fd2_chapter_29_end`（0x2548C）讓格 0x14 起的單位全部陣亡，再把格 0x14 改成空魔神。

## 每一筆要做的事

第 1～30 筆是同號的章，第 31 筆是結局，第 32、33 筆是序章。

1. `python tools/dialog_speakers/evidence.py <筆號> --out workspace/dialog_speakers/entry_NN.txt`，讀全部輸出。第 31～33 筆沒有戰場存檔。
2. 每個 `*_BY_SLOT` 標記都要在 `entry_NN.tsv` 寫一列。先查出哪些程式顯示這一頁：章節的 init、end、post 函式，`src/field/chevt1.c`、`src/field/chevt2.c` 的事件函式，以及 `fd2_process_battle_drop_entries`（0x1AA1D）處理的對話掉落（掉落的參數就是頁碼）。再看顯示時哪些群組已經放好、依什麼順序，算出那一格是誰，並以戰場存檔與台詞內容核對；戰場存檔是第 1 回合的狀態，之後才放的群組不在裡面。同一頁由不同路徑顯示、或群組的順序不固定時，每一種情形都要看。
3. 讀整筆的 `*_BY_CHAR_ID` 標記：台詞與這個角色編號是否相符。說話者與對照表 `characters.tsv` 不同（例如共用編號的單位在劇情中有名字）時，在 `entry_NN.tsv` 寫一列；對照表沒有的編號要先加進對照表。
4. 有把握的寫 `確定`；證據不夠的寫 `待確認`，並在 `note` 寫明原因與缺什麼。
5. 讀完整筆後，在 `entries.tsv` 登記這一筆與兩種標記的數量。
6. `python tools/dialog_speakers/speakers.py --entry <筆號>` 以 exit 0 結束。`--entry` 只限定檢查哪幾筆有沒有缺漏；所有紀錄檔的格式問題都會列出，也會使它以 exit 1 結束。
