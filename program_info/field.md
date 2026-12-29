# field

章節的生命週期（開場、每次行動後的勝敗判定、結尾）與戰鬥中劇情事件的觸發。每章的開場與結尾是寫死在程式中的函式，
戰鬥中的事件則由 FDFIELD.DAT 的資料決定何時呼叫哪個函式。各章的劇情、加入條件與結局分歧見
[`chapters/`](../chapters/_index.md)。

本文的「單位編號」是戰場單位陣列（`data_fd2_battle_runtime_char_array_ptr` @ 0x53A45）的索引，不是 `char_id`；
同一個編號在不同章節是不同的角色。

| 檔案 | 內容 |
|---|---|
| `field/chinit.c` | 各章的開場函式 |
| `field/chend1.c`、`field/chend2.c` | 第 1～19 章、第 20～30 章的結尾函式 |
| `field/chpost.c` | 各章的勝敗判定函式 |
| `field/chevt1.c`、`field/chevt2.c` | 劇情事件函式 |
| `field/chtrans.c` | 過場走位與章節之間的選單 |
| `battle/btl_turn.c`、`battle/btl_ai.c`、`ui_menu/menu.c`、`ui_menu/menufld.c` | 觸發事件與判定勝敗的地方 |

## 四張函式表

| 位址 | 名稱 | 筆數 | 索引 | 用途 |
|---|---|---|---|---|
| 0x51D71 | `data_fd2_chapter_init_handler_table` | 30 | chapter_id | 章節開場 |
| 0x51DE9 | `data_fd2_chapter_end_handler_table` | 30 | chapter_id | 章節結尾 |
| 0x51B19 | `data_fd2_chapter_post_action_handler_table` | 30 | chapter_id | 勝敗判定 |
| 0x51B91 | `data_fd2_chapter_event_handler_table` | 90 | 事件編號 | 劇情事件 |

前三張以 `data_fd2_chapter_current_chapter_id` @ 0x53C03（章號減 1）索引；事件表的索引來自 FDFIELD.DAT。每章使用哪個
開場與結尾函式見 [`chapters/_index.md`](../chapters/_index.md#各章的開場與結尾函式)。各章的回合音樂見
[`audio.md`](audio.md#各章的回合音樂)。

## 章節的流程

1. **開場**：開始新遊戲（0x25F10）、讀取進度並離開章節之間的選單（0x260F5），或過關後離開同一個選單（0x25E3A）時，
   呼叫這一章的開場函式。
2. **戰鬥**：`main` 重複呼叫 `fd2_game_main_loop`，每次返回後檢查戰鬥結束碼 `data_fd2_battle_end_code` @ 0x53ECC：

   | 值 | 意義 | `main` 的處理 |
   |---|---|---|
   | 0 | 戰鬥繼續 | 不處理 |
   | 1 | 戰敗 | 播放戰敗畫面 `fd2_play_game_over_sequence`，回到標題畫面 |
   | 2 | 勝利 | 停止音樂，呼叫這一章的結尾函式，再開啟章節之間的選單 `fd2_chapter_transition_menu` |

   處理後結束碼設回 0。
3. **結尾**：結尾函式演出劇情、讓新角色加入隊伍，用 `fd2_save_runtime_char_to_template` 把戰場上的成長寫回隊伍名單，
   並把 `data_fd2_chapter_current_chapter_id` 改成下一章，所以接下來的選單與開場都已經是下一章。第 27 章沒有天空之鑰的結局與第 30 章
   播完結局後停在無窮迴圈，不會返回（`fd2_chapter_27_end`、`fd2_chapter_30_end`）。

章節之間的選單見 [`town_menu.md`](town_menu.md)；條件加入、隱藏獎勵與結局分歧見
[`chapters/_index.md`](../chapters/_index.md#跨章節隱藏機制鏈)。

### 開場函式

除了第 1 章，每個開場函式都先呼叫 `fd2_init_battle_state_for_chapter` @ 0x205DA，再移動鏡頭、播放過場與對話、放置增援；
做哪些依章節而定。第 19、20、21 章共用 `fd2_chapter_19_20_21_init_shared` @ 0x33674，它與第 13、16 章的函式做的事一樣，只顯示第 0 頁對話，
再把游標移到主角身上。

`fd2_init_battle_state_for_chapter` 依序做這些事：

- 把戰鬥結束碼設成 0。
- 以 `fd2_load_chapter_battle_data` 載入這一章的地圖、戰場設定與文字，放好我方隊員與出場群組 0（見 [`rsrc.md`](rsrc.md)）。
- 清除章節事件狀態。
- 把視窗與游標移到左上角，畫面淡入。
- 把回合數設成 1，清除鍵盤緩衝區。

第 1 章的 `fd2_chapter_01_init` @ 0x3231B 多了序章。它把 `data_fd2_chapter_current_chapter_id` 依序設成 0x20（0x32326）、
0x1F（0x3252E）與 0（0x327EB），每次都呼叫 `fd2_init_battle_state_for_chapter`；前兩次是只演過場的地圖，第三次才是第 1 章的戰場。
設成 0 之後，它先讓索爾、悠妮、亞雷斯、蓋亞加入隊伍名單，再初始化戰場。逐段內容見 [`chapter_01.md`](../chapters/chapter_01.md)。

### 常用的函式

| 函式 | 位址 | 用途 |
|---|---|---|
| `fd2_place_spawn_group_and_dump_tmp` | 0x10B4E | 把指定的出場群組放上戰場，再把地圖小圖快取寫到 `FD2.TMP` |
| `fd2_init_runtime_char_for_battle` | 0x10C50 | 由一筆出場紀錄建立一個戰場單位，只由上一個函式呼叫 |
| `fd2_init_runtime_char_from_base_growth` | 0x112A5 | 由角色基礎值與成長表建立一名隊員，加到隊伍名單（不是戰場）的最後 |
| `fd2_mark_char_as_dead` | 0x32975 | 把戰場單位的旗標改成只有陣亡，用來讓單位離場 |
| `fd2_pan_cursor_and_window` | 0x135DD | 把視窗捲到指定位置 |
| `fd2_cutscene_event_trigger` | 0x1366A | 播放一段過場走位（見下一節） |

出場群組與放置位置的規則見 [`fdfield.md`](../resource_info/fdfield.md#出場紀錄-char_spawn_record0x1a-bytes)。單位通常放在離指定位置最近的空格；
第 2、7、12 章的開場，以及編號 0x03、0x06、0x07、0x0F、0x19、0x23、0x25 的事件函式，會暫時設定
`data_fd2_chapter_spawn_exact_position_flag` @ 0x53AFA，直接放在指定位置，不檢查那一格有沒有人。

### 過場走位腳本

`fd2_cutscene_event_trigger` 依編號播放一段走位腳本。指標表在 0x627D8，共 106 段（編號 0～0x69），資料從 0x62980 開始，
在 `src/table/chtab3.c`。

每段的第一個 byte 是組數。每一組是一個模式 byte、一個對數 byte，接著是這個數量的「單位編號、方向」，各 1 byte。方向是
0 下、1 左、2 上、3 右。各組依序播放。

| 模式 | 動作 |
|---|---|
| 0x01～0x7F | 這一組的單位一起往各自的方向走，模式值就是格數；每格分 6 步，每步 1 個 tick |
| 0x80 | 這一組的單位轉向，並抬高 12 列畫一次，看起來像跳一下 |
| 0x81～0xFF | 這一組的單位轉向後停住，低 7 位元是停住的 tick 數 |

- 走路時如果 `data_fd2_chapter_cutscene_fade_level` @ 0x53AFB 不是 0，也還沒到 64，每一步就加 1，畫面隨著走路逐漸變暗。
- 程式把每一組抄進 32 格的陣列，不檢查對數（0x1369A-0x136BA）。現有腳本一組最多 29 對（編號 0x59，第 30 章結尾），不會超過；
  自己修改腳本時，一組不要超過 32 對。
- 腳本 0x18 的對數寫錯，造成第 5 章的一個畫面錯誤，見 [`known_bugs.md`](known_bugs.md)。腳本 0x54 的組數寫 1，後面還有一組永遠不會播放。

## 回合的順序與回合數

`data_fd2_battle_turn_counter` @ 0x53BEF 是從 1 起算的回合數，也就是畫面上「TURN」後面的數字。它只在章節初始化時設成 1、
在敵方行動結束後加 1（0x1A5B9），以及讀取戰場進度時還原（0x103DF）。所以同一回合依序是我方、友軍、敵方行動，
勝敗判定、事件與結尾函式讀到的都是目前這一回合。

玩家的單位都行動完，或選擇結束回合之後，`fd2_run_full_turn_cycle` @ 0x1A30B 依序執行：

| 順序 | 動作 | 觸發的回合事件 | 回合數 |
|---|---|---|---|
| 1 | 我方休息：還沒行動的我方單位回復 HP，並標記為已行動 | — | N |
| 2 | 結算友軍的異常狀態，再由 `fd2_npc_turn_phase_team1` @ 0x1D80B 讓友軍行動 | `phase` 1，在結算之前（0x1A4C7） | N |
| 3 | 顯示敵方回合的橫幅，清除所有單位的「已行動」旗標，結算敵方的異常狀態，再由 `fd2_enemy_turn_phase_team0` @ 0x1D8BA 讓敵方行動 | `phase` 0，在清除旗標之後、結算之前（0x1A554） | N |
| 4 | 回合數加 1，顯示我方回合的橫幅，再清除一次「已行動」旗標，顯示「TURN n」，結算我方的異常狀態，最後把游標移到第 0 號單位 | `phase` 2，在顯示「TURN n」之後、結算之前（0x1A78D） | N + 1 |

休息與結算異常狀態的規則見 [`battle.md`](battle.md#回合循環)。

第 2、3 步的結算與行動之後各檢查一次戰鬥結束碼，共四次，不是 0 就立刻返回。第 4 步的結算之後不檢查，由 `main` 處理。

第 1 回合會觸發 `phase` 1 與 0 的事件，不會觸發 `phase` 2：章節初始化不觸發回合事件，`phase` 2 最早在第 2 回合開始時觸發。
實際的例子是第 12 章，它有一項事件在第 1 回合敵方行動前觸發。

## 勝敗判定

`data_fd2_chapter_post_action_handler_table` 的函式決定戰鬥結束碼。它不是每回合判定一次，而是在這些時候呼叫：

- 玩家對一個我方單位操作完之後（`fd2_game_main_loop`，0x1197B）。
- 友軍與敵方行動時，對每一個單位編號各呼叫一次，不論那個單位有沒有行動（0x1D8A0、0x1D96C、0x1D9FC）。敵方行動分成兩輪，所以每個編號兩次。
- 每一方結算中毒傷害之後、扣減異常狀態的回合數之前（0x1A94D）。

呼叫時傳入單位編號（中毒結算傳 0），但所有判定函式都不使用它。

### 一般判定

`fd2_check_battle_end_condition` @ 0x205BE 先假設勝利；只要還有一個敵方單位活著，就改成戰鬥繼續；最後，單位 0（主角索爾）
陣亡就改成戰敗。所以主角與最後一個敵人都倒下時算戰敗。

第 1、3～9、11、14、24 章只用這個判定，表中填的是 `fd2_check_battle_end_default_handler` @ 0x205B4，它只有堆疊檢查，接著直接落入上面的函式。

### 各章的條件

其餘 19 章有自己的函式。下表的戰敗條件是「一般判定」之外多出來的；沒有做一般判定的章節，列出全部條件，敵人全滅也不算勝利。
括號內是單位編號。

| 章 | 函式 | 一般判定 | 戰敗 | 勝利 |
|---|---|---|---|---|
| 2 | `fd2_chapter_02_post_action` @ 0x206C5 | 有 | 6 名村民（5～0xA）全部陣亡 | — |
| 10 | `fd2_chapter_10_post_action` @ 0x20707 | 有 | 卡納恩三世（0x32）或索菲亞（0x33）陣亡 | — |
| 12 | `fd2_chapter_12_post_action` @ 0x2073D | 有 | 米亞斯多德（0xE）陣亡 | — |
| 13 | `fd2_chapter_13_post_action` @ 0x20765 | 有 | 12 名精靈（0xF～0x1A）全部陣亡；第 6 回合起，哈瓦特（0x3B）陣亡 | — |
| 15 | `fd2_chapter_15_post_action` @ 0x20822 | 有 | 塞可邦勒（0x40）陣亡 | — |
| 16 | `fd2_chapter_16_post_action` @ 0x2084A | 有 | 蜜蒂（0x41）陣亡 | — |
| 17 | `fd2_chapter_17_post_action` @ 0x20872 | 有 | 隊伍名單中沒有蜜蒂時，另外登場的蜜蒂（0x34）陣亡 | — |
| 18 | `fd2_chapter_18_post_action` @ 0x208CF | 沒有 | 索爾（0）、約拿（0x10）或蘭斯洛特（0x11）陣亡 | 黑暗騎士（0x34）陣亡 |
| 19 | `fd2_chapter_19_post_action` @ 0x20926 | 有 | 第 7 回合起，巴拿羅西亞（0x40）陣亡 | — |
| 20 | `fd2_chapter_20_post_action` @ 0x20957 | 有 | 8 名精靈（0x35～0x3C）全部陣亡；謝多（0x34）陣亡 | 0x24～0x33 與 0x3D～0x52 的敵人全部陣亡 |
| 21 | `fd2_chapter_21_post_action` @ 0x20A51 | 有 | 希爾法（0x10）或羅蘭（0x11）陣亡 | — |
| 22、27、28 | `fd2_chapter_22_27_28_post_action_shared` @ 0x20A87 | 有 | 單位 1 陣亡（第 22 章是希爾法，第 27、28 章是悠妮） | — |
| 23 | `fd2_chapter_23_post_action` @ 0x20AAF | 沒有 | 索爾（0）、希爾法（1）、卡里斯（0x10）或羅德曼（0x11）陣亡 | 機甲隊長（0x12）陣亡 |
| 25 | `fd2_chapter_25_post_action` @ 0x20B14 | 有 | 聖寇拉斯（0x10）陣亡 | — |
| 26 | `fd2_chapter_26_post_action` @ 0x20B3C | 有 | 亞齊梅吉（1）或悠妮（2）陣亡 | — |
| 29 | `fd2_chapter_29_post_action` @ 0x20B72 | 沒有 | 索爾（0）或悠妮（1）陣亡 | 火龍、雷龍、暗黑龍都被擊倒 |
| 30 | `fd2_chapter_30_post_action` @ 0x20BF5 | 沒有 | 索爾（0）或悠妮（1）陣亡 | 空魔神（0x14）陣亡 |

- 單位 1、2 是哪位隊員，由出戰編成決定，見 [`util.md`](util.md#出戰編成畫面的工具)。
- 判定戰敗時，第 13 章（精靈第 10 頁、哈瓦特第 2 頁）、第 17 章（第 2 頁）、第 20 章（精靈，第 10 頁）、第 29 章（悠妮，第 9 頁）與
  第 30 章（悠妮，第 7 頁）會先顯示一頁對話。
- 第 20 章不必打倒編號 0x10～0x23 的敵人就能過關。
- 第 29 章不看單位是否陣亡，而是看三隻龍的掉落物事件（編號 0x49、0x4D、0x4E）設定的旗標。中毒致死不會觸發掉落物事件，
  可能因此無法過關，這是原版的 bug，見 [`known_bugs.md`](known_bugs.md#5-敵人死於中毒時不處理掉落)。

**勝敗條件同時成立時**，由後寫入的結果決定：大多數章節最後才判戰敗，所以算戰敗；第 18、20、23 章最後才判勝利，
所以算勝利，這是原版的缺陷，不過正常遊玩不會同時成立，見 [`known_bugs.md`](known_bugs.md#沒有可見後果或正常遊玩走不到的缺陷)。

## 章節事件狀態

`data_fd2_chapter_event_state_ptr` @ 0x53AD5 指向 32 個 byte，`fd2_init_battle_state_for_chapter` 全部清成 0，也會存進戰場進度。

- 以寶物編號（0～12）為索引的項目表示寶物已經取走：玩家調查（`fd2_handle_tile_event_interaction`）或 AI 取寶
  （`fd2_enemy_turn_action_dispatcher`，0x13A9F）後設成 1，寶箱也據此換成打開的圖。
- 其餘由各章的事件函式自己使用：

| 章 | 項目 | 用途 |
|---|---|---|
| 4、13、14 | 0x10 | 事件只發生一次的旗標 |
| 7 | 0x10、0x11 | 0x10：有我方或友軍單位踏上指定的格子。0x11：凱麗已登場，結尾據此與她是否存活決定她加不加入 |
| 9 | 0x10 | 下一批增援的出場群組 |
| 25 | 0 | 索爾與火龍（0x11）的戰鬥已結束、火龍已倒下；這時得到炎龍劍，事件不再發生。這也是寶物 0 的已取走標記，所以 (10,0) 插著劍的圖會換成沒有劍的圖（0x35455、0x35458） |
| 26 | 0xC | 渥德已加入，結尾據此選擇對話。這也是寶物 12 的已取走標記，所以渥德的殘骸 (1,44)、(1,45) 會換成地面 |
| 27 | 0x10、0x11 | 0x10：擊倒的機甲隊長數。0x11：增援已排定 |
| 28 | 0x10～0x13 | 0x10、0x11：兩個踩格事件各只發生一次。0x12：第二批增援已登場。0x13：擊倒的機甲隊長數 |
| 29 | 0x10～0x15 | 0x10：下一個出場群組。0x11：悠妮行動後的進度（1～4）。0x12～0x14：三隻龍被擊倒。0x15：第一隻龍的單位編號 |
| 30 | 0x10 | 已擊倒的魔神數，決定下一隻行動的魔神 |

## 劇情事件怎麼觸發

戰鬥中的劇情沒有腳本直譯器。FDFIELD.DAT 的戰場設定（格式見 [`fdfield.md`](../resource_info/fdfield.md#戰場設定chapter_id--3--1)）
只記錄觸發條件與事件編號，程式以編號查 `data_fd2_chapter_event_handler_table`，呼叫已編譯的函式。執行時的戰場設定由
`data_fd2_chapter_battle_setup_ptr` @ 0x53A55 指向。

有四種觸發方式。事件函式都只有一個參數：

| 觸發方式 | 資料 | 呼叫處 | 參數 |
|---|---|---|---|
| 回合 | `turn_events` | `fd2_fire_chapter_turn_events_for_phase`（0x1A85A） | 0 |
| 踩格 | `step_events` | 行動之後，見「踩格事件」 | 行動的單位編號 |
| 調查寶物格 | `pickups` 中不是道具也不是金錢的項目 | `fd2_handle_tile_event_interaction`（0x19511） | 調查的單位編號 |
| 擊倒單位 | 出場紀錄 `drop` 的種類是 `DROP_EVENT` | `fd2_process_battle_drop_entries`（0x1AC1A） | 得到掉落物的單位編號 |

程式不檢查事件編號有沒有超出 90 筆。

### 回合事件

`fd2_fire_chapter_turn_events_for_phase` @ 0x1A813 從頭掃過 16 項，凡是 `turn` 等於目前回合數而且 `phase` 等於參數的，就呼叫它的函式，
同一次可以觸發多項。空項的 `turn` 與 `handler_idx` 都是 0xFF，沒有特別處理，只是平常不會等於回合數；
打到第 255 回合時空項全部符合，遊戲會停住，這是原版的 bug，見 [`known_bugs.md`](known_bugs.md)。

### 踩格事件

`fd2_check_tile_event_post_action` @ 0x13A44 的參數是格子座標與觸發方式：0 是走到格子上，單位每走一格就檢查一次；1 是在格子上完成行動。
它讀格子的事件編號（地圖格子 `flags` 的低 5 位元，不是地形類別）。寶物格與編號 0 不處理；否則取 `step_events[編號 − 1]`，
`handler_idx` 不是 0xFF 而且觸發方式相符，就把 `handler_idx` 記到 `data_fd2_chapter_pending_event_handler_idx` @ 0x51A8F，等這個單位行動完再呼叫。

呼叫的時機依行動者而定：

- 友軍與敵方：每個單位行動前清成 0xFF，行動後立刻呼叫（0x1D890、0x1D95C、0x1D9EC），再做勝敗判定。敵方單位也會觸發踩格事件，不要敵方觸發的事件函式自己檢查陣營。
- 「行軍」（命令我方全體移動）：每個單位走完就呼叫（0x1712D）。走路的函式固定以觸發方式 0 檢查（0x13175），所以觸發方式 1 的事件不會發生；
  觸發方式 1 只在玩家確認行動後（0x18AEF、0x18B0C、0x18B66）與電腦單位行動後（0x13E77）檢查。
- 玩家逐一操作單位：先做勝敗判定，再檢查我方是不是都行動完；都行動完就先跑完整個 `fd2_run_full_turn_cycle`，之後才呼叫（0x1197B-0x1199C）。
  友軍與敵方行動時會把記下的編號清掉，所以由當回合最後一個能行動的單位觸發的踩格事件會遺失，這是原版的 bug，見 [`known_bugs.md`](known_bugs.md)。

### 調查寶物格

玩家調查寶物格時，`fd2_handle_tile_event_interaction` @ 0x190AC 依 `pickups` 的種類處理：道具、金錢，其他種類都當成事件。事件的寶物不由它標記為已取走，
由事件函式自己處理。遊戲中這種寶物只有第 26 章的五個寶箱，都指向編號 0x3A：取得其中一把武器後，五個寶箱都標記為已取走。

金錢寶物的金額是 0 時，會把上一次的數字加進隊伍金錢。這是原版的缺陷，正常遊玩不會發生，見
[`known_bugs.md`](known_bugs.md#沒有可見後果或正常遊玩走不到的缺陷)。

### 擊倒單位

掉落物在單位 HP 歸零、還沒標記為陣亡時收集，由 `fd2_collect_pending_death_drops` @ 0x1B6B7 收集全部種類；敵方與友軍 AI 施法時改用
`fd2_collect_dead_char_drops` @ 0x1B653，只收集對話，不觸發事件。中毒致死則完全不收集（0x1A941）。

### 執行中排定的回合事件

第 9、27～30 章有些回合事件在檔案中的 `turn` 是 0xFF，由事件函式在戰鬥中寫入回合數才會觸發。下表的項目從 0 起算：

| 章 | 項目 | 寫入回合數的函式與時機 | 寫入的回合 | 觸發的函式 |
|---|---|---|---|---|
| 9 | 0、1 | 0x1E，擊倒萊汀 | 下一回合、再下一回合 | 0x1F，兩批增援 |
| 27 | 0 | 0x3E，第一次踏上指定的格子 | 下一回合 | 0x3F，增援 |
| 28 | 0 | 0x41，第一次踏上指定的格子 | 這一回合 | 0x42，第一批增援 |
| 28 | 1 | 0x43，擊倒第一批增援中指定的敵人 | 這一回合 | 0x44，第二批增援 |
| 28 | 2 | 0x45，第二批增援登場後，非敵方單位踏上指定的格子 | 這一回合 | 0x46，其餘增援 |
| 29 | 0 | 0x4B，悠妮在指定的格子上完成行動；之後由 0x4A 自己寫入 | 這一回合；之後每回合一次，直到放完群組 7 | 0x4A，每次放一個出場群組 |
| 29 | 1 | 0x4B；之後由 0x4C 自己寫入 | 下一回合；共重複三次 | 0x4C，前三次讓悠妮這一回合不能行動，第四次讓三隻龍登場 |
| 29 | 2 | 0x4C 讓三隻龍登場時；之後由 0x4F 自己寫入 | 這一回合；之後每回合一次 | 0x4F，隨機讓三隻龍中的兩隻這一回合不行動 |
| 30 | 0 | 0x51，擊倒地、水、火、風魔神中的一隻 | 下一回合 | 0x52，下一隻魔神開始行動 |

第 29 章項目 1 的 `phase` 是 2（我方行動前），其餘都是 0（敵方行動前）。第 27 章的項目 1（編號 0x41）沒有函式寫入它的回合，所以不會觸發。

回合數沒有寫入而仍是 0xFF 的項目，只有打到第 255 回合時才會符合。這時空的項目也一起符合，遊戲會停住，見
[`known_bugs.md`](known_bugs.md#2-第-255-回合輪到敵方時遊戲停住)。

### 事件函式對照表

函式在 `field/chevt1.c`（編號 0x00～0x2E）與 `field/chevt2.c`（編號 0x2F～0x59）。名稱中的兩位十六進位數字是編號，`chN` 是使用它的章，
後面的用途只是簡稱，內容見各章的文件。「章」與「觸發方式」是 30 章的戰場設定中指向這個編號的項目，數字是項數。

| 編號 | 函式 | 章 | 觸發方式 |
|---|---|---|---|
| 0x00 | `fd2_chapter_event_handler_00__ch1_hanno_recruit` @ 0x341DB | 1 | 回合 1 |
| 0x01 | `fd2_chapter_event_handler_01__ch1_reinforcement` @ 0x342B5 | 1 | 回合 1 |
| 0x02 | `fd2_chapter_event_handler_02__ch1_reinforcement` @ 0x3431D | 1 | 回合 1 |
| 0x03 | `fd2_chapter_event_handler_03__ch1_reinforcement` @ 0x34377 | 1 | 回合 1 |
| 0x04 | `fd2_chapter_event_handler_04__ch1_hawat_berserk` @ 0x343E2 | 1 | 擊倒 1 |
| 0x05 | `fd2_chapter_event_handler_05__ch13_reinforcement` @ 0x34D68 | 13 | 回合 1 |
| 0x06 | `fd2_chapter_event_handler_06__ch2_reinforcement` @ 0x34422 | 2 | 回合 1 |
| 0x07 | `fd2_chapter_event_handler_07__ch13_reinforcement` @ 0x34D72 | 13 | 回合 1 |
| 0x08 | `fd2_chapter_event_handler_08__ch13_hero_badge_pickup` @ 0x34DCD | 13 | 踩格 1 |
| 0x09 | `fd2_chapter_event_handler_09__ch3_reinforcement` @ 0x344C2 | 3 | 回合 1 |
| 0x0A | `fd2_chapter_event_handler_0a__ch14_ai_ctrl` @ 0x34E3B | 14 | 踩格 1 |
| 0x0B | `fd2_chapter_event_handler_0b__ch4_reinforcement` @ 0x34565 | 4 | 回合 1 |
| 0x0C | `fd2_chapter_event_handler_0c__ch4_orc_flee` @ 0x34594 | 4 | 擊倒 4 |
| 0x0D | `fd2_chapter_event_handler_0d__ch15_ai_ctrl` @ 0x34E90 | 15 | 回合 1 |
| 0x0E | `fd2_chapter_event_handler_0e__ch5_ai_ctrl` @ 0x345EA | 5 | 回合 1 |
| 0x0F | `fd2_chapter_event_handler_0f__ch5_reinforcement_ai_ctrl` @ 0x3462E | 5 | 回合 1 |
| 0x10 | `fd2_chapter_event_handler_10__ch5_reinforcement` @ 0x34696 | 5 | 回合 1 |
| 0x11 | `fd2_chapter_event_handler_11__ch5_orc_flee` @ 0x346C8 | 5 | 回合 1 |
| 0x12 | `fd2_chapter_event_handler_12__ch15_ai_ctrl` @ 0x34F02 | 15 | 回合 1 |
| 0x13 | `fd2_chapter_event_handler_13__ch5_boss_defeat` @ 0x34716 | 5 | 擊倒 1 |
| 0x14 | `fd2_chapter_event_handler_14__ch6_dialog` @ 0x347B1 | 6 | 回合 1 |
| 0x15 | `fd2_chapter_event_handler_15__ch6_dialog` @ 0x347D9 | 6 | 回合 1 |
| 0x16 | `fd2_chapter_event_handler_16__ch6_reinforcement` @ 0x34819 | 6 | 回合 1 |
| 0x17 | `fd2_chapter_event_handler_17__ch6_captain_defeat` @ 0x34844 | 6 | 擊倒 1 |
| 0x18 | `fd2_chapter_event_handler_18__ch7_captain_defeat` @ 0x348FC | 7 | 擊倒 1 |
| 0x19 | `fd2_chapter_event_handler_19__ch7_spawn_cutscene` @ 0x34924 | 7 | 回合 1 |
| 0x1A | `fd2_chapter_event_handler_1a__ch7_ai_ctrl` @ 0x3499B | 7 | 踩格 1 |
| 0x1B | `fd2_chapter_event_handler_1b__ch8_reinforcement` @ 0x349D9 | 8 | 回合 6 |
| 0x1C | `fd2_chapter_event_handler_1c__ch8_ai_ctrl` @ 0x34A0E | 8 | 回合 1 |
| 0x1D | `fd2_chapter_event_handler_1d__ch8_captain_defeat` @ 0x34A3C | 8 | 擊倒 1 |
| 0x1E | `fd2_chapter_event_handler_1e__ch9_laiten_defeat` @ 0x34A7A | 9 | 擊倒 1 |
| 0x1F | `fd2_chapter_event_handler_1f__ch9_reinforcement` @ 0x34B5D | 9 | 回合 2 |
| 0x20 | `fd2_chapter_event_handler_20__ch10_ally_spawn` @ 0x34BE2 | 10 | 回合 1 |
| 0x21 | `fd2_chapter_event_handler_21__ch10_ai_ctrl` @ 0x34C1E | 10 | 回合 1 |
| 0x22 | `fd2_chapter_event_handler_22__ch10_boss_defeat` @ 0x34C6C | 10 | 擊倒 1 |
| 0x23 | `fd2_chapter_event_handler_23__ch12_reinforcement` @ 0x34C76 | 12 | 回合 1 |
| 0x24 | `fd2_chapter_event_handler_24__ch12_ai_ctrl` @ 0x34CB3 | 12 | 回合 1 |
| 0x25 | `fd2_chapter_event_handler_25__ch12_orc_captain_defeat` @ 0x34CCC | 12 | 擊倒 1 |
| 0x26 | `fd2_chapter_event_handler_26__ch15_reinforcement` @ 0x34F42 | 15 | 回合 1 |
| 0x27 | `fd2_chapter_event_handler_27__ch15_light_eye_drop` @ 0x34F74 | 15 | 擊倒 1 |
| 0x28 | `fd2_chapter_event_handler_28__ch17_reinforcement` @ 0x34FCB | 17 | 回合 1 |
| 0x29 | `fd2_chapter_event_handler_29__ch17_ice_eye_drop` @ 0x34FF0 | 17 | 擊倒 1 |
| 0x2A | `fd2_chapter_event_handler_2a__ch18_reinforcement` @ 0x3505F | 18 | 回合 1 |
| 0x2B | `fd2_chapter_event_handler_2b__ch18_ai_ctrl` @ 0x35091 | 18 | 回合 1 |
| 0x2C | `fd2_chapter_event_handler_2c__ch19_ai_ctrl` @ 0x350A4 | 19 | 回合 1 |
| 0x2D | `fd2_chapter_event_handler_2d__ch19_ai_ctrl` @ 0x350B9 | 19 | 回合 1 |
| 0x2E | `fd2_chapter_event_handler_2e__ch19_banarosia_recruit` @ 0x350CC | 19 | 回合 1 |
| 0x2F | `fd2_chapter_event_handler_2f__ch21_reinforcement` @ 0x35112 | 21 | 回合 4 |
| 0x30 | `fd2_chapter_event_handler_30__ch21_ai_ctrl` @ 0x351C6 | 21 | 回合 1 |
| 0x31 | `fd2_chapter_event_handler_31__ch22_reinforcement` @ 0x351E9 | 22 | 回合 2 |
| 0x32 | `fd2_chapter_event_handler_32__ch22_sara_recruit` @ 0x35261 | 22 | 回合 1 |
| 0x33 | `fd2_chapter_event_handler_33__ch22_teleport_staff_drop` @ 0x3529A | 22 | 擊倒 1 |
| 0x34 | `fd2_chapter_event_handler_34__ch23_spawn_cutscene` @ 0x352E2 | 23 | 回合 4 |
| 0x35 | `fd2_chapter_event_handler_35__ch23_mech_captain_defeat` @ 0x35321 | 23 | 擊倒 1 |
| 0x36 | `fd2_chapter_event_handler_36__ch24_reinforcement` @ 0x3535D | 24 | 回合 4 |
| 0x37 | `fd2_chapter_event_handler_37__ch25_flame_dragon_sword_drop` @ 0x353DA | 25 | 踩格 1 |
| 0x38 | `fd2_chapter_event_handler_38__ch25_reinforcement` @ 0x35487 | 25 | 回合 1 |
| 0x39 | `fd2_chapter_event_handler_39__ch26_reinforcement` @ 0x354DD | 26 | 回合 9 |
| 0x3A | `fd2_chapter_event_handler_3a__ch26_pickup` @ 0x354FE | 26 | 調查 5 |
| 0x3B | `fd2_chapter_event_handler_3b__ch26_ai_ctrl` @ 0x35641 | 26 | 踩格 1 |
| 0x3C | `fd2_chapter_event_handler_3c__ch26_ai_ctrl` @ 0x35675 | 26 | 踩格 1 |
| 0x3D | `fd2_chapter_event_handler_3d__ch26_ward_recruit` @ 0x356B7 | 26 | 踩格 1 |
| 0x3E | `fd2_chapter_event_handler_3e__ch27_arm_turn_event` @ 0x35898 | 27 | 踩格 1 |
| 0x3F | `fd2_chapter_event_handler_3f__ch27_spawn_cutscene` @ 0x358C7 | 27 | 回合 1 |
| 0x40 | `fd2_chapter_event_handler_40__ch27_mech_captain_defeat` @ 0x358EA | 27 | 擊倒 3 |
| 0x41 | `fd2_chapter_event_handler_41__ch28_arm_turn_event` @ 0x3599B | 27、28 | 回合 1、踩格 1 |
| 0x42 | `fd2_chapter_event_handler_42__ch28_spawn_cutscene` @ 0x359C8 | 28 | 回合 1 |
| 0x43 | `fd2_chapter_event_handler_43__ch28_arm_turn_event` @ 0x35A2F | 28 | 擊倒 1 |
| 0x44 | `fd2_chapter_event_handler_44__ch28_spawn_cutscene` @ 0x35A48 | 28 | 回合 1 |
| 0x45 | `fd2_chapter_event_handler_45__ch28_arm_turn_event` @ 0x35AB8 | 28 | 踩格 1 |
| 0x46 | `fd2_chapter_event_handler_46__ch28_spawn_cutscene` @ 0x35B05 | 28 | 回合 1 |
| 0x47 | `fd2_chapter_event_handler_47__ch28_mech_captain_defeat` @ 0x35B6B | 28 | 擊倒 2 |
| 0x48 | `fd2_chapter_event_handler_48__ch29_spawn_cutscene` @ 0x35BF2 | 29 | 擊倒 1 |
| 0x49 | `fd2_chapter_event_handler_49__ch29_dragon_down_1` @ 0x35C23 | 29 | 擊倒 1 |
| 0x4A | `fd2_chapter_event_handler_4a__ch29_spawn_cutscene` @ 0x35C32 | 29 | 回合 1 |
| 0x4B | `fd2_chapter_event_handler_4b__ch29_yuni_endgame_trigger` @ 0x35C79 | 29 | 踩格 1 |
| 0x4C | `fd2_chapter_event_handler_4c__ch29_dragon_spawn_cutscene` @ 0x35D60 | 29 | 回合 1 |
| 0x4D | `fd2_chapter_event_handler_4d__ch29_dragon_down_2` @ 0x35EBE | 29 | 擊倒 1 |
| 0x4E | `fd2_chapter_event_handler_4e__ch29_dragon_down_3` @ 0x35ED2 | 29 | 擊倒 1 |
| 0x4F | `fd2_chapter_event_handler_4f__ch29_dragon_random_act` @ 0x35EE6 | 29 | 回合 1 |
| 0x50 | `fd2_chapter_event_handler_50__ch30_ai_ctrl` @ 0x35F5A | 30 | 踩格 1 |
| 0x51 | `fd2_chapter_event_handler_51__ch30_boss_defeat_pump` @ 0x35F6F | 30 | 擊倒 4 |
| 0x52 | `fd2_chapter_event_handler_52__ch30_fiend_warp` @ 0x35F92 | 30 | 回合 1 |
| 0x53 | `fd2_chapter_event_handler_53__ch30_final_boss_defeat` @ 0x36088 | 30 | 擊倒 1 |
| 0x54 | `fd2_chapter_event_handler_54__ch27_ai_ctrl` @ 0x360C0 | 27 | 踩格 1 |
| 0x55 | `fd2_chapter_event_handler_55__unused_event` @ 0x360D8 | 無 | 無 |
| 0x56 | `fd2_chapter_event_handler_56__unused_event` @ 0x360E3 | 無 | 無 |
| 0x57 | `fd2_chapter_event_handler_57__unused_event` @ 0x360EA | 無 | 無 |
| 0x58 | `fd2_chapter_event_handler_58__unused_event` @ 0x360F1 | 無 | 無 |
| 0x59 | `fd2_chapter_event_handler_59__unused_event` @ 0x360F8 | 無 | 無 |

- 編號 0x00 在第 1、2 章的寶物表第 12 項也各出現一次，但兩章的地圖都沒有寶物格指到那一項，不會觸發，所以沒有列入。
- 編號 0x55～0x59 沒有任何一章使用，見 [cut_content/story.md 的 C057](../cut_content/story.md#c057-最後五個沒有內容的戰場事件)。
- 編號 0x05 只推入堆疊檢查的大小，就跳到 `fd2_spawn_group_1_and_show_dialog_page_1` @ 0x34BE7；編號 0x20 的函式則直接落入同一段程式。
  這一段放置出場群組 1，再顯示第 1 頁對話。
- 事件函式顯示的對話都是目前這一章的文字（`data_fd2_current_chapter_text_ptr`）；只有編號 0x3A 自己顯示共用文字
  （`data_fd2_all_game_text_ptr`）的「道具欄已滿」與「得到道具」。
