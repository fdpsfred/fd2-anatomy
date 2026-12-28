# tests/wgd/case_values.md

判斷者：agent
commit：392888303

## L3-3 1:35b1dfb550ee

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 排程的組成與產生指令、檢查點的判定規則在哪裡 | repo tools/wgd/schedules.md；repo tools/wgd/output.md | 保留 | 本文件的內容原來在 tests/wgd/_index.md，核對後搬來 |

## L7-11 4:3651e52c242f

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 以 probe 在原版跑 20 回合後決定；都用左上角 | repo tests/wgd/end_turn.tsv；repo tools/wgd/endturn.py | 保留 | |
| 每次結束回合都讓回合數加一 | run 用 python 讀 30 個 end_turn 案例最近一次完整案例集的原版檢查點，戰敗前每個檢查點的回合數依序是 1、2、3… | 保留 | |
| 14 章全滅，回合數取全滅的那一回合；16 章取上限 20 | run 同一批檢查點：14 章的回合數等於 `end_turn.tsv` 的值，之後的檢查點 RUNCHAR_ALLOC 是 0xA0，16 章的檢查點到第 21 回合仍是 0x1E00 | 保留 | |
| 標題主選單以 0xA0 的區塊認出；play-active 是 1，回合數與人數是舊值 | ghidra 0x1FA73-0x1FA80 fd2_title_attract_and_main_menu；run ch01_macro_1 在 k=1704 的原版狀態：RUNCHAR_ALLOC 0xA0、play-active 1、回合 3、人數 14；src src/life/main.c:145-151 main | 修改 | 原來把 play-active 旗標也說成戰敗前的舊值；它在戰敗時先清成 0，回標題前再設回 1 |

## L15-15 1:876bff975aa5

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 值在 `town.tsv`，依 `info` 與 `probe` 決定 | repo tests/wgd/town.tsv；repo tools/wgd/town.py | 保留 | |

## L17-20 3:2a955a502a87

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 沒有城鎮的六章問過存檔後直接進編成畫面 | ghidra 0x2CBF7-0x2CCE7 fd2_chapter_transition_menu；ghidra 0x526B9 data_fd2_chapter_no_town_flag_table | 修改 | 「戰鬥章」是舊稱，改成「沒有城鎮的章」；原寫「取消存檔後」，其實存不存檔都會進編成畫面 |
| 有城鎮的章超過 16 人才有編成畫面 | ghidra 0x2D13D-0x2D17C fd2_enter_town_facility | 修改 | 原來另寫「chapter_id 0x1B 起超過 0x14 人」；程式有這個分支，但 CH28 起都沒有城鎮，走不到，所以不寫 |
| CH02～CH15 是 5～16 人，CH16 起有城鎮的章都超過 16 人 | run `python tools/wgd/town.py info`：CH02 是 5 人、CH14 與 CH15 是 16 人、CH16 是 17 人、CH27 是 31 人 | 保留 | |

## L22-24 2:a5d90f16cf61

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 畫面列隊伍第 2 人起；Enter 勾選並右移，尾端繞回；勾滿 15 人（CH28 起 19 人）就確定 | ghidra 0x318BE-0x318E0, 0x31A3D-0x31AC4 fd2_run_recruitment_or_branch_screen | 修改 | 原來把人數寫成 0x0F 與「chapter_id 0x1A 之後 0x13」，改成十進位與章號 |

## L26-34 8:2eadbc491bed

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 必帶成員不在選中的人之中就拒絕 | ghidra 0x31DBE fd2_require_char_id_in_active_party；ghidra 0x31C40-0x31CD4 fd2_run_recruitment_or_branch_screen | 保留 | |
| 五章的必帶成員與檢查的條件 | ghidra 0x31C40-0x31CD2 fd2_run_recruitment_or_branch_screen | 修改 | 原來只寫 char_id；補上名稱，以及 CH17 只有隊伍中有蜜蒂時才檢查 |
| 所在的格子與右移次數 | run `python tools/wgd/town.py info`：CH17 的 0x12 在第 16 格、CH19 的 0x10 在 17、CH21 的 0x15 在 18、CH22 的 0x18 在 23、CH26 的 0x09 在 0 而 0x1D 在 28（共 29 格）；repo tests/wgd/town.tsv | 保留 | |

## L36-36 1:e41a57e6473c

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 其他章的必帶成員都在第 0 或第 1 格；CH16、CH24、CH25 沒有 | ghidra 0x31C5E-0x31CAB fd2_run_recruitment_or_branch_screen；run `python tools/wgd/town.py info`：0x09 在 CH18、CH20、CH28～CH30 是第 0 格、CH27 是第 1 格，0x18 在 CH23 是第 0 格 | 修改 | 原寫「成員本來就在前 15 格內」，改成列出章與格子 |

## L38-40 2:8f2ddcf9a05c

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 抵達的條件，K 是抵達時的已讀鍵數減前段鍵數 | repo tools/wgd/town.py；run 用 python 讀 29 個 chNN_town 案例的原版檢查點，前段加 K 個鍵之後都是 play-active 1、回合 1、RUNCHAR_ALLOC 0x1E00 | 修改 | 刪去 probe 當時的觀察（沒有讀不出的快照等） |
| K 包含編成畫面的 Enter 與確認框 | repo tools/wgd/town.py；ghidra 0x31D3C-0x31DB2 fd2_run_recruitment_or_branch_screen | 修改 | 新增，原來沒說明 |

## L44-44 1:ae7568287fbc

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| K = 117，前段 7 鍵，讀完 124 鍵時抵達 | repo tests/wgd/ch01_new_game.sched；repo tools/wgd/newgame.py；run ch01_new_game 的原版檢查點 k=124 是 play-active 1、回合 1、人數 12 | 保留 | |
| 標題的 play-active 也是 1，序章期間已配置戰場陣列 | run ch01_new_game 的檢查點 k=6 是 play-active 1、RUNCHAR_ALLOC 0xA0，ch01_macro_1 在序章中（k=1757）是 play-active 0、RUNCHAR_ALLOC 0x1E00 | 修改 | 刪去 probe 當時的鍵數、種子與章節號 |

## L48-50 3:183acd124d6c

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 18 種「地點 × 服務」各走一次，種子只改變順序與隨機鍵 | repo tools/wgd/townmenu.py；run `python tools/wgd/townmenu.py list`，23 章都是 18 個動作 | 保留 | |
| CH06～CH17 有符合轉職條件的成員，其餘 11 章沒有 | ghidra 0x317DE-0x317F3 fd2_build_promotion_candidates_with_targets；run 用 python 解 `tests/saves/town/` 23 個欄位的名單，只有 CH06～CH17 有候選人；run 用 grep 查名單，23 個 town_menu 案例中只有這 12 個進入 fd2_execute_class_promotion_with_dialog | 保留 | |
| 23 章的存檔都沒有陣亡者，CH07 讓第 3、8 位陣亡 | run 用 python 解 23 個欄位，旗標 +0x05 bit 0 都是 0，CH07 第 3、8 位的 char_id 是 0x1E、0x0D；repo tests/wgd/cases.tsv | 保留 | |
| 只有 ch07_town_menu 執行到復活，兩人復活、第 0～2 位轉職 | run 用 grep 查名單，143 個案例中只有它進入 fd2_revive_member_select_loop；run 用 python 讀它的原版檢查點：最後兩人的旗標是 0、HP 395/395 與 88/88，第 0、1、2 位的 form_id 由 0、9、4 變成 32、59、36，等級變成 1 | 修改 | 刪去金錢與等級的前後數值，那是執行結果 |

## L54-61 6:ceac4f5024ad

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 三個檢查點在原版上就判定不出來，其餘都判定得出 | run 用 python 彙整最近一次完整案例集的比對結果：3533 個檢查點判定 3530 個，缺的是這三個，原版與重建版都是 unsettled；commit ad964e037 | 保留 | |
| ch01_macro_1 的兩個在 CH01 的序章與開場 | run 用 python 讀 ch01_macro_1 原版的快照：k=1704 是標題，k=1757 章節是 32（序章借用的編號）、k=1809 章節是 0，都是回合 1、play-active 0、種子每張不同，k=1826 起 play-active 1 | 修改 | 原寫「從標題重新進入戰場的過程」與「從標題重新讀檔」；實際選的是 START，走的是新遊戲 |
| ch05_macro_2 的一個在第 2 回合結束後 | run 用 python 讀 ch05_macro_2 原版的快照：k=1539 回合 2、play-active 0、種子每張不同，k=1587 是回合 3 | 修改 | 新增，原來只寫數量 |
