# tools/wgd/output.md

判斷者：agent
commit：631082835

## L5-15 10:e9ef32116633

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 三個子指令的參數 | repo tools/wgd/wgd.py；run `python tools/wgd/wgd.py run --help`、`diff --help`，參數與文件相同；run `python tools/wgd/wgd.py diff --case C --sav tests/saves/battle/ch01.sav --sched tests/wgd/end_turn/ch01.sched`、`run`、`compare --keep-snapshots` 各跑一次，都是 exit 0 | 保留 |  |
| `wgd.py` 用在案例表以外的排程，不使用原版結果快取 | repo tools/wgd/wgd.py；repo tools/wgd/origcache.py；run `python tools/wgd/wgd.py diff --case C --sav tests/saves/battle/ch01.sav --sched tests/wgd/end_turn/ch01.sched`，原版實際執行 64.6 秒，`cached` 是空的，沒有 cached.json | 修改 | 補上「原版每次都實際執行」，說明不用快取的後果 |
| 不給 `--exe` 時的行為；`--exe` 與 `--map` 一起給而且屬於同一次建置 | repo tools/wgd/wgd.py；repo tools/wgd/snapshot.py；run `python tools/wgd/wgd.py run --case x --tag y --sav a --sched b --exe c`，報錯說兩者要一起給；run `python tools/wgd/wgd.py diff --case C --sav tests/saves/battle/ch01.sav --sched tests/wgd/end_turn/ch01.sched`，先建置再跑兩邊，exit 0；run `python tools/wgd/wgd.py diff --case C --sav tests/saves/battle/ch01.sav --sched tests/wgd/end_turn/ch01.sched --exe FD2.EXE --map fd2.map`，直接使用指定的 EXE，exit 0；run `python tools/wgd/wgd.py run --case C --tag o2 --sav tests/saves/battle/ch01.sav --sched tests/wgd/end_turn/ch01.sched`，run.json 的 `side` 是 original | 保留 |  |
| `--cycles`、`--no-turbo`、`--timeout` 與預設值，排隊時間不算 | repo tools/wgd/wgd.py；repo tools/wgd/dosrun.py；run `python tools/wgd/wgd.py run --case C --tag o2 --sav tests/saves/battle/ch01.sav --sched tests/wgd/end_turn/ch01.sched`，run.json 的 `cycles` 是 `fixed 20000`、`turbo` 是 true；run 同一指令加 `--cycles max`，報錯說必須是 fixed | 修改 | 補上時限是每一邊各自計算 |
| `compare` 的兩邊排程必須相同 | repo tools/wgd/wgd.py | 修改 | 新增；排程不同時程式直接報錯，原文沒有寫 |
| `diff` 與 `compare` 的結束碼；不判定不算不一致 | repo tools/wgd/wgd.py；run `python tools/wgd/wgd.py compare --case 案例複本 --a orig --b cov`，7 個檢查點一致時 exit 0，改動其中一個狀態後 exit 1；run `python tools/wgd/wgd.py diff --case C --sav tests/saves/battle/ch01.sav --sched tests/wgd/end_turn/ch01.sched`，7 個檢查點都判定且一致，exit 0 | 保留 |  |
| `run` 逾時也以 0 結束 | repo tools/wgd/wgd.py | 修改 | 新增；只看結束碼會以為執行成功 |

## L19-19 1:b1756a434372

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 輸出位置，開跑時清空；重建版的 EXE 與 map 留在 `<tag>_exe/` | repo tools/wgd/wgd.py；repo tools/wgd/dosrun.py；run `python tools/wgd/wgd.py diff --case C --sav tests/saves/battle/ch01.sav --sched tests/wgd/end_turn/ch01.sched`，寫出 orig、rebuild 兩個資料夾，EXE 與 map 在 rebuild_exe/ | 保留 |  |
| 各指令使用的 tag | repo tools/wgd/wgd.py；repo tools/wgd/cases.py；repo tools/wgd/blockcov.py；run `python tools/wgd/wgd.py diff --case C --sav tests/saves/battle/ch01.sav --sched tests/wgd/end_turn/ch01.sched`，tag 是 orig 與 rebuild；run `python tools/wgd/wgd.py run --case C --tag o2 --sav tests/saves/battle/ch01.sav --sched tests/wgd/end_turn/ch01.sched`，tag 是指定的 o2；repo tools/wgd/settle_check.py | 修改 | 補上 `run` 與 `settle_check.py run-original` 的 tag 由 `--tag` 指定，以及 `blockcov.py timing` 使用的兩個 tag，這些都不是固定的 `orig`、`rebuild` |

## L21-28 8:af5d71acf452

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| `run.json` 的內容 | repo tools/wgd/dosrun.py；repo tools/wgd/decode.py；run `python tools/wgd/wgd.py run --case C --tag o2 --sav tests/saves/battle/ch01.sav --sched tests/wgd/end_turn/ch01.sched`，`ended` 是 done，`done_tick` 是 6353，讀完全部鍵後又過了 533 tick | 修改 | `done` 原寫「讀完全部鍵」，實際還要再過至少 500 tick；補上 `done_tick` 只從讀完全部鍵之後的快照取得，沒有這種快照時是 `null` |
| `checkpoints.json` 的內容 | repo tools/wgd/decode.py；run `python tools/wgd/wgd.py run --case C --tag o2 --sav tests/saves/battle/ch01.sav --sched tests/wgd/end_turn/ch01.sched`，結尾檢查點 559 的 `window` 是 6353 與 null，其餘各有起點與送鍵的 tick | 修改 | 補上欄位名稱、代表快照、排程結尾的送鍵 tick 是 `null`，以及沒有快照的檢查點只有判定 |
| `cached.json` | repo tools/wgd/origcache.py | 修改 | 補上取自快取時也沒有 `keylog.bin` |
| `blocks.json` | repo tools/wgd/blockcov.py；repo tools/wgd/cases.py | 保留 |  |
| `keylog.bin` 以 `keyinj.deliveries` 解碼，只記前 6000 筆 | repo tools/wgd/keyinj.S；repo tools/wgd/keyinj.py；repo tools/wgd/decode.py | 保留 |  |
| `snap/` 中的檔案 | repo tools/wgd/decode.py；run `python tools/wgd/wgd.py run --case C --tag o2 --sav tests/saves/battle/ch01.sav --sched tests/wgd/end_turn/ch01.sched`，snap/ 有 7 個檢查點的 k00008.sav～k00559.sav 與 last.sav | 修改 | 補上檢查點 k 的意思是已讀 k 個鍵 |

## L30-30 1:25de4da545ac

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 比對結果的位置與 `excepted` | repo tools/wgd/wgd.py；run `python tools/wgd/wgd.py compare --case 案例複本 --a orig --b cov`，寫出 compare_orig_cov.json，`excepted` 依檢查點列出欄位與紀錄檔名；run `python tools/wgd/wgd.py diff --case C --sav tests/saves/battle/ch01.sav --sched tests/wgd/end_turn/ch01.sched`，寫出 compare_orig_rebuild.json | 保留 |  |

## L34-36 2:59c310e770c2

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 狀態定義在 `SCALARS`、`DERIVED`、`BLOCKS` | repo tools/wgd/snapshot.py | 保留 |  |
| 種子、章節、結束碼、回合、play-active | repo tools/wgd/snapshot.py；ghidra 0x627B8 data_fd2_shared_rng_seed；ghidra 0x53C03 data_fd2_chapter_current_chapter_id；ghidra 0x53ECC data_fd2_battle_end_code；ghidra 0x53BEF data_fd2_battle_turn_counter；ghidra 0x51AAC data_fd2_ui_play_active_flag | 修改 | 補上 `chapter_id` 從 0 起算，比章號小 1 |
| 隊伍人數、金錢、四個設定旗標、戰場單位數 | repo tools/wgd/snapshot.py；ghidra 0x53BFB data_fd2_shared_menu_party_member_count；ghidra 0x53BF3 data_fd2_shared_party_total_gold；ghidra 0x51AAB data_fd2_ui_terrain_hud_user_enabled；ghidra 0x53AF9 data_fd2_ui_game_speed_flag；ghidra 0x51E61 data_fd2_audio_bgm_enabled_flag；ghidra 0x51E62 data_fd2_audio_sfx_enabled_flag；ghidra 0x53BEB data_fd2_battle_runtime_char_count | 修改 | 原寫「選單隊伍人數」與「戰場人數」；前者是整支隊伍的人數，後者包含敵我雙方的全部單位 |
| 游標、視窗原點、AI 三種最佳分數 | repo tools/wgd/snapshot.py；ghidra 0x53AB1 data_fd2_battle_cursor_world_x；ghidra 0x53AB9 data_fd2_battle_cursor_screen_x；ghidra 0x53AA9 data_fd2_battle_view_window_origin_x；ghidra 0x53C4F data_fd2_battle_ai_best_physical_score；ghidra 0x53C23 data_fd2_battle_ai_best_spell_score；ghidra 0x53C33 data_fd2_battle_ai_best_item_score | 保留 |  |

## L37-37 1:fc70176af5e1

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| `RUNCHAR_ALLOC` 是可用長度，指標為 0 時是 0 | repo tools/wgd/snapshot.py；ghidra 0x3D270 | 保留 |  |
| 標題畫面換掉指標而不改戰場單位數 | ghidra 0x1FA5C-0x1FA80 fd2_title_attract_and_main_menu；ghidra 0x53BEB data_fd2_battle_runtime_char_count | 修改 | 原寫只有戰敗後的標題；每次進標題畫面都會換，開機時也一樣。補上函式與位址。寫入戰場單位數的只有 0x1029A、0x1099A、0x1100B，都不在標題流程 |
| 詳細說明在 verification.md | repo rebuild_info/verification.md | 保留 |  |

## L38-40 2:5d4ee29dd9c3

commit：0fe6adac5

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| `RUNCHAR` 的長度、`ROSTER` 是隊伍名單、指標為 0 時是空的 | repo tools/wgd/snapshot.py；src src/life/main.c:120 | 保留 |  |
| `CONSUMED` 是章節事件狀態 | ghidra 0x190F1；ghidra 0x19246-0x1924B；src src/field/chevt2.c:768-782；ghidra 0x35DD6-0x35DE3 | 修改 | 原寫「事件已觸發旗標」；它也記錄拾取點是否已取，有些章節用它計數（事件進行到第幾步），第 29 章的事件把剛放置的三個單位中第一個的編號存進 +0x15 |
| `TILEEVT` 是章節戰場設定 | src src/include/field.h:115-118；src src/rsrc/rsrc.c:359-361；data FDFIELD.DAT[1] | 修改 | 原寫「地圖事件表」；這塊是 FDFIELD.DAT 每章的第 2 筆，除了地圖格事件還有回合事件、拾取物與出場單位 |
| `TILEMAP`，指標是 1 時也是空的 | repo tools/wgd/snapshot.py；repo src/include/battle.h；data FDFIELD.DAT[0] | 修改 | 補上開頭的地圖尺寸也在比對範圍，以及指標是 1 時不是位址；30 章的長度都是 4 + 寬 × 高 × 4 |
| 不比對畫面、聲音與執行速度 | repo tools/wgd/wgd.py；repo tools/wgd/snapshot.py | 保留 |  |

## L42-50 8:3467f7453236

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| `settled` 的條件 | repo tools/wgd/decode.py | 保留 |  |
| `unsettled` | repo tools/wgd/decode.py | 修改 | 「快照太少」改成「算得上的快照太少」；送鍵之後的快照不算 |
| `unsampled` 與 `undecoded` | repo tools/wgd/decode.py | 修改 | 寫明差別：前者沒有可讀的快照，後者有快照但讀不出遊戲狀態 |
| `missing` | repo tools/wgd/decode.py；repo tools/wgd/dosrun.py | 保留 |  |

## L52-53 2:1b20bfbb9a5c

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 靜置窗口的起訖，結尾 500 tick | repo tools/wgd/decode.py；repo tools/wgd/dosrun.py；repo tools/wgd/keyinj.S；run `python tools/wgd/wgd.py run --case C --tag o2 --sav tests/saves/battle/ch01.sav --sched tests/wgd/end_turn/ch01.sched`，各檢查點的窗口與排程的間隔相符，結尾檢查點的送鍵是 null | 修改 | 補上第一個鍵之前的窗口從送鍵 TSR 安裝時開始，以及同一個 tick 的快照只算一張 |
| 送鍵那一 tick 或之後的快照不算 | repo tools/wgd/decode.py；repo tools/wgd/keyinj.S | 保留 |  |
| 負載太重或靜置太短會使判定不出來 | commit f5e4a905b；repo rebuild_info/verification.md | 保留 |  |

## L55-55 1:2cb7f74d28ca

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 比對的順序、不判定、不一致與停止的時機 | repo tools/wgd/wgd.py；run `python tools/wgd/wgd.py compare --case 案例複本 --a orig --b cov`，把一邊改成 `unsettled` 時列為 not judged，改成 `missing` 時算不一致並停止 | 保留 |  |
| 列出的內容 | repo tools/wgd/wgd.py；run `python tools/wgd/wgd.py compare --case 案例複本 --a orig --b cov`，改動回合數與 RUNCHAR 的一個 byte 後列出 `2 / 3` 與 `first at +0x55 (unit 1 +0x05)` | 修改 | 寫明列的是兩邊的長度 |

## L57-57 1:c60a6451cc02

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 例外由判斷者決定，寫在 `exceptions/` | repo rebuild_info/records/_index.md；repo tools/wgd/wgd.py | 保留 |  |
| 條件成立時不比對的範圍 | repo tools/wgd/wgd.py；repo rebuild_info/records/exceptions/new-game-roster-position-bytes.md | 修改 | 原寫只有整個欄位；也可以只排除區塊中每筆的幾個 byte，條件也可以限定案例 |

## L61-61 1:03ae21cfa586

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 執行後與比對後留下的快照 | repo tools/wgd/decode.py；repo tools/wgd/wgd.py；run `python tools/wgd/wgd.py compare --case 案例複本 --a orig --b cov`，一致時全部刪除，不一致時留下最後一致與第一個不一致的兩張，一邊沒有快照時那一邊還有 last.sav；run `python tools/wgd/wgd.py run --case C --tag o2 --sav tests/saves/battle/ch01.sav --sched tests/wgd/end_turn/ch01.sched`，留下 7 張代表快照與 last.sav；run `python tools/wgd/wgd.py diff --case C --sav tests/saves/battle/ch01.sav --sched tests/wgd/end_turn/ch01.sched`，全部一致，兩邊的 snap/ 都是空的 | 修改 | 「改留 last.sav」改成「另外留下」；最後一個一致的檢查點的快照仍然保留 |
| `compare --keep-snapshots` 不刪；刪掉後仍可再比對 | repo tools/wgd/wgd.py；run `python tools/wgd/wgd.py compare --case 案例複本 --a orig --b cov --keep-snapshots`，快照全部還在；run 接著 `python tools/wgd/wgd.py compare --case C --a orig --b o2 --keep-snapshots`，exit 0，o2 的 8 個快照檔都還在，而 orig 的快照先前已刪除，仍能比對 | 修改 | 補上 `diff` 沒有這個選項 |
