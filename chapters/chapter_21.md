# 第 21 章 — 亞述森林

隊伍趕赴亞述森林，援救遭「死亡骷髏」傭兵集團圍攻的精靈族，與首領瑪爾決戰；章末祭司希爾法與神射手羅蘭無條件加入。若隊伍此時湊齊 6 件指定物品，會觸發隱藏的「天空之鑰」兌換儀式。

## 加入角色

| char_id | 角色 | 加入時機 | 條件 |
|---|---|---|---|
| 24 (0x18) | 祭司希爾法 | 章末 | 無條件 |
| 23 (0x17) | 神射手羅蘭 | 章末 | 無條件 |

## 敵人配置

本章 FDFIELD entry 61 共 75 個會生成的 spawn 記錄（另有 5 筆 race_id 0xFF 保留記錄不生成）。含初始佈署與各回合援軍波次（波次時序見 §FDFIELD event script）。

| enemy_data | 敵人 | 等級 | 數量 | AI |
|---|---|---|---|---|
| 52 | 瑪爾 | LV16 | ×1 | aggressive_physical |
| 32 | 武術家 | LV11 | ×6 | default_attacker / aggressive_physical |
| 27 | 大祭師 | LV11 | ×2 | default_attacker |
| 31 | 黑暗殺手 | LV11 | ×6 | default_attacker / aggressive_physical |
| 24 | 巫師 | LV11 | ×2 | aggressive_physical |
| 24 | 巫師 | LV12 | ×4 | aggressive_physical |
| 13 | 狂戰士 | LV10 | ×4 | aggressive_physical |
| 27 | 大祭師 | LV12 | ×2 | aggressive_physical |
| 21 | 狙擊手 | LV12 | ×2 | aggressive_physical |
| 17 | 黑暗騎士 | LV12 | ×16 | targeted_approach / aggressive_physical |
| 21 | 狙擊手 | LV11 | ×4 | targeted_approach |
| 40 | 魔鬼 | LV10 | ×16 | default_attacker |

boss 為「死亡骷髏」集團首領瑪爾 (enemy_data 52)。40 魔鬼 (LV10 ×16) 為第 2、4、6、8 回合地圖四個角落各 spawn 一隻的援軍波次（時序見 §FDFIELD event script）。

友軍 NPC（team 1，戰場自走）：

| enemy_data | 單位 | 等級 | 數量 |
|---|---|---|---|
| 4 | 精靈 | LV13 | ×8 |

戰場自走的精靈 (enemy_data 4 ×8) 即受圍困待援的精靈族人。

## 寶物

地圖寶物（走上寶物 tile 拾取，來源 FDFIELD tile_pickup 表）：

- 道具：生命之實 (0x5E)、風精之羽 (0x60)、耐力藥水 (0xC7)、再生藥 (0xC2)、光之斧 (0x28)
- 金錢：20000

敵人掉落（擊殺帶有掉落的敵人可得）：

- 道具：魔力水晶 (0x5F)、重鎧甲 (0x9F)、再生藥 (0xC2)、水晶粒 (0xCF)
- 金錢：10000

## 商店

story 章，城鎮主選單提供武器店 / 道具店，另有以隱藏熱鍵（Alt+F1）開啟的神秘商店。品項（chapter_town_metadata entry 20）：

- **武器店**：地獄刀 (0x13)、龍之槍 (0x1B)、狂暴之斧 (0x27)、水晶弓 (0x62)、封咒杖 (0x39)、金鋼指環 (0x44)、暗殺服 (0x8C)、金鋼鎖甲 (0x97)、地之袍 (0xBD)、魔法鎧甲 (0x9E)、鬥士護甲 (0xBC)
- **道具店**：回復劑 (0xC1)、再生藥 (0xC2)、神聖之水 (0xC3)、解毒劑 (0xC4)、退麻藥 (0xC5)
- **神秘商店（Alt+F1）**：神聖之水 (0xC3)、水晶粒 (0xCF)

## 特殊機制

### 6 件物品收集鏈與「天空之鑰」

End handler (`fd2_chapter_21_end`) 對隊伍雙重迴圈，計算持有 item 0xD1..0xD6 任一物品的 char 數 (`fd2_find_inventory_slot_with_item`)。若 6 件全齊：

1. 移除全部 6 件 item (`fd2_remove_inventory_slot_at`)
2. `fd2_give_item_to_first_player_char(100)` 發放 item 100 = **天空之鑰**
3. 走 dialog page 7/8/9 + cutscene 0x3F/0x40 + 特殊 cinematic (`fd2_play_chapter_21_hidden_stage_unlock_cinematic`) + dialog page 10

天空之鑰 (item 100) 由本章自動兌換，是 FD2 隱藏機制核心，劇情上由希爾法以法杖將黃金徽章與五顆魔法寶石合而為一。對後續章節的影響：

- **第 23 章**：持有天空之鑰則武聖卡里斯加入 (`fd2_chapter_23_end` 內 `fd2_any_char_has_item(100)` 觸發)。
- **第 27 章**：init 條件 dialog page 3、end handler GOOD/BAD path 分支均依 `fd2_any_char_has_item(100)` 判定：持有天空之鑰則續進第 28 章以後（GOOD path）；未持有則悠妮獨自回到黃金城、遊戲收在 BAD ending。

未收齊 6 件則走標準 dialog page 6，希爾法與羅蘭仍無條件加入，但不發給天空之鑰。

### 其他

- **失敗條件**：索爾、希爾法 (char[0x10])、羅蘭 (char[0x11]) 任一死亡 (`fd2_chapter_21_post_action`)。
- **共用 init handler**：本章 init 與第 19、20 章共用 (`fd2_chapter_19_20_21_init_shared`)。

## Handler 流程

### Function 位址

| 角色 | 位址 | 大小 |
|---|---|---|
| Init | `fd2_chapter_19_20_21_init_shared @ 0x00033674` | 10 B (與 ch19/20 共用) |
| End | `fd2_chapter_21_end @ 0x000240FA` | 572 B |
| Post-action | `fd2_chapter_21_post_action @ 0x00020A51` | default + 額外 lose if char[0x10] OR char[0x11] dead |
| BGM (player turn) | `data_fd2_audio_per_chapter_player_turn_bgm_track[20]` | |
| BGM (enemy turn) | `data_fd2_audio_per_chapter_enemy_turn_bgm_track[20]` | |

### Init handler

Shared minimal init (同 ch19/20)：

1. `fd2_init_battle_state_for_chapter`
2. `fd2_display_dialog_scene(page=0)`
3. `fd2_pan_cursor_to_char(0)`

### Dialog page 引用

| 來源 | FDTXT entry | Pages |
|---|---|---|
| Init | 21 | 0 |
| End (未收齊 6 件) | 21 | 5, 6 |
| End (收齊 6 件) | 21 | 5, 7, 8, 9, 10 |

### char_id 初始化序列

無 init handler 內 char init。希爾法 (char_id 0x18 = 24) 與羅蘭 (char_id 0x17 = 23) 由 end handler 無條件加入。

### Cutscene events

- Init：無
- End：`0x3F`、`0x40` (僅在 6-item 收齊路徑)

### Post-action handler

`fd2_chapter_21_post_action @ 0x20A51`：

- default
- 額外 lose：if `char[0x10]` OR `char[0x11]` 死亡 → game_event_flag = 1

`char[0x10]` = 希爾法 (NPC)，`char[0x11]` = 羅蘭 (NPC)。

### End handler events

`fd2_chapter_21_end @ 0x240FA` (572 B) — 6-item collection 換天空之鑰：

1. 從 scene tables (6 entries inc facing) 讀位置
2. `fd2_setup_chars_and_camera_for_intro(0x18, 0x19, 0x17, 0xE, 1, 0xE, 0xA)` 配 6 chars
3. `fd2_display_dialog_scene(page=5)`
4. 6 件物品 collection check — 雙重迴圈：
   ```c
   iVar5 = 0;
   for item_id in [0xD1..0xD6]:
     for char_idx in [0..0x10]:
       if fd2_find_inventory_slot_with_item(char, item_id) != -1:
         iVar5++;
   ```
5. if `iVar5 == 6` (全 6 件物品都被某個 char 持有)：
   - 內層迴圈移除全部 6 件 item (`fd2_remove_inventory_slot_at`)
   - `fd2_give_item_to_first_player_char(100)` — 發放 item 100 = 天空之鑰
   - `fd2_display_dialog_scene(page=7)` + `fd2_cutscene_event_trigger(0x3F)` + `fd2_display_dialog_scene(page=8)` + `fd2_cutscene_event_trigger(0x40)` + `fd2_display_dialog_scene(page=9)` + `fd2_play_chapter_21_hidden_stage_unlock_cinematic(...)`
   - 後續 dialog 設 typewriter_mode=0x4A、page=10 (與 std page 6 不同的 dialog 渲染)
6. else (沒收齊 6 件)：`fd2_display_dialog_scene(page=6)` (標準分支)
7. (兩路徑合流) `fd2_display_dialog_scene` 用條件決定的 page (10 若收齊 / 6 若未收齊)
8. `fd2_init_runtime_char_from_base_growth(0x18=24)` (希爾法) + `fd2_init_runtime_char_from_base_growth(0x17=23)` (羅蘭)
9. `fd2_save_runtime_char_to_template` + `current_chapter_id += 1`

## FDFIELD event script

FDFIELD entry idx **61** (= chapter_id × 3 + 1, chapter_id = 20)，entry size 2211 bytes，party_member_count = 16，char_spawn_count = 80。header layout 見 `resource_info/fdfield.md`。

5/16 active turn-event hooks：

| turn | phase | event_code | handler 位址 | 語意 |
|---|---|---|---|---|
| 2 | 0 (enemy_turn_intro) | 0x2F | `0x00035112` | 4 角魔鬼 spawn (t2/4/6/8 phase 0 重複 reinforcement) |
| 3 | 0 (enemy_turn_intro) | 0x30 | `0x000351C6` | ai_setup |
| 4 | 0 (enemy_turn_intro) | 0x2F | `0x00035112` | 4 角魔鬼 spawn |
| 6 | 0 (enemy_turn_intro) | 0x2F | `0x00035112` | 4 角魔鬼 spawn |
| 8 | 0 (enemy_turn_intro) | 0x2F | `0x00035112` | 4 角魔鬼 spawn |

## 對話

對話文字共 11 pages (0-10)，來自 FDTXT.DAT entry 21。Init 用 page 0；end handler 未收齊 6 件走 page 5、6，收齊 6 件走 page 5、7、8、9、10 (page 7/8/9/10 僅在 6 件物品收齊路徑播放)。

### Page 0

```text
[索爾]
『呼！一路都沒休息的趕來，
[LINE_ADVANCE]
　真是累死人了‥‥』
[LINE_ADVANCE]
[貝克威]
『希望我們還來得及。』
[LINE_ADVANCE]
[珊]
『這裡好像是平日的聚會場所
[LINE_ADVANCE]
　，不過為何充滿了血腥味‥
[LINE_ADVANCE]
　‥』
[LINE_ADVANCE]
[哈瓦特]
『啊！前面好像是敵方的大軍
[LINE_ADVANCE]
　，精靈族人被圍在中間！‥
[LINE_ADVANCE]
　‥』
[LINE_ADVANCE]
[希爾法]
『不要做白日夢了！我寧可葬
[LINE_ADVANCE]
　身於此，也不願作你們的俘
[LINE_ADVANCE]
　虜！』
[LINE_ADVANCE]
[瑪爾]
『老頭子，識時務者為俊傑，
[LINE_ADVANCE]
　我的雇主很需要像你這樣法
[LINE_ADVANCE]
　力高強又見識廣博的大法師
[PAGE_BREAK]
　，如果你願意投降，我保證
[LINE_ADVANCE]
　他不會虧待你的。呵呵呵‥
[LINE_ADVANCE]
　‥』
[LINE_ADVANCE]
[希爾法]
『少囉唆了！精靈族可不是貪
[LINE_ADVANCE]
　生怕死的種族，來一決勝負
[LINE_ADVANCE]
　吧！』
[LINE_ADVANCE]
[羅蘭]
『有我在此，你們休想碰長老
[LINE_ADVANCE]
　一根汗毛！』
[LINE_ADVANCE]
[瑪爾]
『既然你們不肯跟我走，我就
[LINE_ADVANCE]
　只好把你們的屍體帶回去了
[LINE_ADVANCE]
　‥給我殺！』
[LINE_ADVANCE]
[亞雷斯]
『可惡！又是「死亡骷髏」！
[LINE_ADVANCE]
　‥‥』
[LINE_ADVANCE]
[約拿]
『看來聖靈之塔已經落入敵手
[LINE_ADVANCE]
　，剩下的精靈族人正在做最
[LINE_ADVANCE]
　後的頑抗‥沒辦法，我們先
[PAGE_BREAK]
　保住他們的性命，再作其他
[LINE_ADVANCE]
　的打算！』
[LINE_ADVANCE]
[瑪爾]
『又有其他的傻瓜來了嗎？好
[LINE_ADVANCE]
　極了，我正嫌這些精靈太少
[LINE_ADVANCE]
　，殺起來不過癮呢！』
[LINE_ADVANCE]
[萊汀]
『瑪‥瑪爾！原來是妳！沒想
[LINE_ADVANCE]
　到妳還活著‥』
[LINE_ADVANCE]
[瑪爾]
『哦，是禁衛軍的隊長大人啊
[LINE_ADVANCE]
　！遺憾的很，「死亡骷髏」
[LINE_ADVANCE]
　當年是被你們剿滅了，但我
[PAGE_BREAK]
　花了好幾年的時間又把它重
[LINE_ADVANCE]
　建起來，現在的「死亡骷髏
[LINE_ADVANCE]
　」已非昔日所能比了‥』
[LINE_ADVANCE]
[萊汀]
『早知如此，當時就不該好心
[LINE_ADVANCE]
　放妳逃走的‥‥』
[LINE_ADVANCE]
[瑪爾]
『是嗎？那時沒有追殺到底是
[LINE_ADVANCE]
　你自己的疏忽，也好，我們
[LINE_ADVANCE]
　順便清算一下當年的帳‥‥
[PAGE_BREAK]
　你們都別想活著離開這裡！
[LINE_ADVANCE]
　』
[LINE_ADVANCE]
[索爾]
『這種為錢賣命的惡棍，何必
[LINE_ADVANCE]
　和他們囉唆！我們上！』
[END]
```

### Page 1

```text
[希爾法]
『唔‥我還不能倒下‥還沒‥
[LINE_ADVANCE]
　奪回‥聖靈之塔‥‥』
[END]
```

### Page 2

```text
[羅蘭]
『‥神啊‥請保佑我們精靈族
[LINE_ADVANCE]
　‥戰勝黑暗之力‥‥』
[END]
```

### Page 3

```text
[瑪爾]
『終於來了嗎！
[LINE_ADVANCE]
　宰了這些傢伙！』
[END]
```

### Page 4

```text
[瑪爾]
『‥哼，小伙子們還真有一手
[LINE_ADVANCE]
　啊‥‥敗在你們手裏，我沒
[LINE_ADVANCE]
　什麼話好說了‥』
[LINE_ADVANCE]
[萊汀]
『瑪爾！‥如果那時妳改過向
[LINE_ADVANCE]
　善，就不會有今天的結果！
[LINE_ADVANCE]
　‥為什麼‥‥』
[LINE_ADVANCE]
[瑪爾]
『‥萊汀，我對你說過，我的
[LINE_ADVANCE]
　身上流著罪犯的血液，我們
[LINE_ADVANCE]
　是注定不能並肩作戰的‥你
[PAGE_BREAK]
　以後可以放心了‥‥唔‥‥
[LINE_ADVANCE]
　』
[LINE_ADVANCE]
[萊汀]
『瑪爾‥‥』
[END]
```

### Page 5

```text
[希爾法]
『我本來以為這回死定了，還
[LINE_ADVANCE]
　好你們前來支援，我們才能
[LINE_ADVANCE]
　戰勝這個殺手集團，真是非
[PAGE_BREAK]
　常感激。』
[LINE_ADVANCE]
[約拿]
『幸好我們還趕得及，想必這
[LINE_ADVANCE]
　是神的旨意。聖靈之塔的情
[LINE_ADVANCE]
　形如何？』
[LINE_ADVANCE]
[希爾法]
『三天前就已經被敵人攻入了
[LINE_ADVANCE]
　，為了減少無謂的死傷，我
[LINE_ADVANCE]
　就命令所有守軍撤退，所以
[PAGE_BREAK]
　那裡的情形現在我也不很清
[LINE_ADVANCE]
　楚。』
[LINE_ADVANCE]
[約拿]
『我明白了。此外，我先前請
[LINE_ADVANCE]
　你進行的調查可有結果？』
[LINE_ADVANCE]
[希爾法]
『我在王城的大圖書館中花了
[LINE_ADVANCE]
　三個月研究古代典籍，還在
[LINE_ADVANCE]
　各地的遺跡中進行挖掘，結
[PAGE_BREAK]
　果只得到了這支法杖和一點
[LINE_ADVANCE]
　結論。』
[LINE_ADVANCE]
[約拿]
『嗯，真是支很奇異的法杖‥
[LINE_ADVANCE]
　‥結論怎麼說呢？』
[LINE_ADVANCE]
[希爾法]
『根據古典籍的記載，有關你
[LINE_ADVANCE]
　所說的「天空之鑰」，事實
[LINE_ADVANCE]
　上是由一個黃金徽章和五顆
[PAGE_BREAK]
　魔法寶石所構成的，這六樣
[LINE_ADVANCE]
　東西必須經由這法杖的魔力
[LINE_ADVANCE]
　才能結合在一起，從而發出
[PAGE_BREAK]
　及強大的力量，據說這力量
[LINE_ADVANCE]
　可以克服時間和空間的限制
[LINE_ADVANCE]
　，將使用者移動到遙遠的未
[PAGE_BREAK]
　知地方去。』
[LINE_ADVANCE]
[約拿]
『很有趣的說法！你的結論呢
[LINE_ADVANCE]
　？』
[LINE_ADVANCE]
[希爾法]
『那有什麼結論！這六件東西
[LINE_ADVANCE]
　，早在八百年前就不知道都
[LINE_ADVANCE]
　失落到哪裡去了，而當我開
[PAGE_BREAK]
　始試圖要尋找它們的蹤跡時
[LINE_ADVANCE]
　，黑暗軍就對亞述森林發動
[LINE_ADVANCE]
　了攻擊，我只好先中斷了這
[PAGE_BREAK]
　段研究。』
[LINE_ADVANCE]
[約拿]
『我一直相信天空之鑰和這一
[LINE_ADVANCE]
　連串事端有關，既然你暫時
[LINE_ADVANCE]
　無法完成研究，這個揣測也
[PAGE_BREAK]
　就只好作罷，我們得換一個
[LINE_ADVANCE]
　新的調查方向‥‥』
[END]
```

### Page 6

```text
[希爾法]
『為了避免敵人在塔中玩出什
[LINE_ADVANCE]
　麼花樣，我們還是先消滅掉
[LINE_ADVANCE]
　塔中的敵人再說，以免夜長
[PAGE_BREAK]
　夢多。羅蘭，為了增強戰力
[LINE_ADVANCE]
　起見，妳也和我一起去吧！
[LINE_ADVANCE]
　』
[LINE_ADVANCE]
[羅蘭]
『是的，長老！善後工作交給
[LINE_ADVANCE]
　其他人就可以了。』
[LINE_ADVANCE]
[約拿]
『好，那我們即刻前往巨塔！
[LINE_ADVANCE]
　事關緊要，大家稍事休息就
[LINE_ADVANCE]
　馬上出發！』
[LINE_ADVANCE]
[索爾]
『沒問題！
[LINE_ADVANCE]
　我們這就上路吧！』
[END]
```

### Page 7

```text
[索爾]
『等等！希爾法大師，你所說
[LINE_ADVANCE]
　的徽章和寶石，是不是這些
[LINE_ADVANCE]
　？‥‥』
[END]
```

### Page 8

```text
[希爾法]
『啊！蘊含光﹑闇、火焰﹑冰
[LINE_ADVANCE]
　和星星之力的五顆寶石‥‥
[LINE_ADVANCE]
　就是這個沒錯！你們怎麼找
[PAGE_BREAK]
　到這些東西的？』
[LINE_ADVANCE]
[索爾]
『路上逐一得來的，敵人似乎
[LINE_ADVANCE]
　也對它們感興趣，所以其中
[LINE_ADVANCE]
　幾個費了好大勁才到手。』
[LINE_ADVANCE]
[希爾法]
『好極了，我現在就試試這支
[LINE_ADVANCE]
　法杖管不管用。大家讓開一
[LINE_ADVANCE]
　些，這可能會有些危險‥‥
[PAGE_BREAK]
　』
[END]
```

### Page 9

```text
[希爾法]
『未知的遠古神祇啊，履行契
[LINE_ADVANCE]
　約的時刻到了，請給予這法
[LINE_ADVANCE]
　杖以失落的力量，讓被遺忘
[PAGE_BREAK]
　的道路再次開啟‥‥』
[LINE_ADVANCE]
[希爾法]
『馬那德拉、亞布利加﹑艾米
[LINE_ADVANCE]
　西德拉、伊多卡那瓦！‥‥
[LINE_ADVANCE]
　』
[END]
```

### Page 10

```text
[希爾法]
『瞧，完成了！相信這就是
[LINE_ADVANCE]
　你一直在找的「天空之鑰
[LINE_ADVANCE]
　」！』
[LINE_ADVANCE]
[約拿]
『真令人不敢相信，我花了十
[LINE_ADVANCE]
　幾年尋找的東西，竟然就這
[LINE_ADVANCE]
　樣到手了，這是命運的安排
[PAGE_BREAK]
　吧‥‥』
[LINE_ADVANCE]
[亞雷斯]
『約拿先生，這個「天空之鑰
[LINE_ADVANCE]
　」有什麼特別的用途？』
[LINE_ADVANCE]
[約拿]
『我只知道它與古代人的傳說
[LINE_ADVANCE]
　有關，據說它可以打開往天
[LINE_ADVANCE]
　空的道路，至於是用怎樣的
[PAGE_BREAK]
　方式，就沒有人知道了。』
[LINE_ADVANCE]
[索爾]
『哎，好失望，我還以為這下
[LINE_ADVANCE]
　子可以飛上天空了呢！』
[LINE_ADVANCE]
[約拿]
『索爾，別急，我相信我們真
[LINE_ADVANCE]
　正的敵人必定與這天空之鑰
[LINE_ADVANCE]
　有關，我們遲早可以解開這
[PAGE_BREAK]
　個秘密‥以及悠妮小姐的來
[LINE_ADVANCE]
　歷之謎。』
[LINE_ADVANCE]
[索爾]
『真的嗎？‥那我就放心了。
[LINE_ADVANCE]
　』
[LINE_ADVANCE]
[希爾法]
『雖然如此，為了避免敵人在
[LINE_ADVANCE]
　塔中玩出什麼花樣，我們還
[LINE_ADVANCE]
　是馬上動身前往巨塔，其他
[PAGE_BREAK]
　的事以後再說！羅蘭，為了
[LINE_ADVANCE]
　增強戰力起見，妳也和我一
[LINE_ADVANCE]
　起去吧！』
[LINE_ADVANCE]
[羅蘭]
『是的，長老！善後工作交給
[LINE_ADVANCE]
　其他人就可以了。』
[LINE_ADVANCE]
[索爾]
『好！我們這就出發囉！』
[END]
```
