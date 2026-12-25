# 第 10 章 — 洞窟中的激戰

潛入瀑布後的洞窟救出被擄的卡納恩三世與索菲亞，並揭露黃金徽章其實是飛天戰車的鑰匙。

## 加入角色

| char_id | 角色 | 加入時機 | 條件 |
|---|---|---|---|
| 6 | 萊汀 | 章末 | End handler 加入 |
| 11 (0xB) | 索菲亞 | 章末 | End handler 加入 |

攻略提及加入「騎士萊汀、僧侶索菲亞」，對應 char 6 與 char 11，兩人都在 End handler 透過 `fd2_init_runtime_char_from_base_growth` 加入。

## 敵人配置

本章 FDFIELD entry 28 共 50 個會生成的 spawn 記錄（另有 10 筆 race_id 0xFF 保留記錄不生成）。含初始佈署與各回合援軍波次（波次時序見 §FDFIELD event script）。

| enemy_data | 敵人 | 等級 | 數量 | AI |
|---|---|---|---|---|
| 54 | 地魔神 | LV5 | ×1 | aggressive_physical |
| 12 | 黑暗戰士 | LV4 | ×16 | pass_turn / aggressive_physical |
| 20 | 黑暗射手 | LV4 | ×8 | aggressive_physical |
| 23 | 黑暗法師 | LV4 | ×8 | aggressive_physical |
| 26 | 黑暗僧侶 | LV4 | ×6 | aggressive_physical |

友軍 NPC（team 1，戰場自走）：

| enemy_data | 單位 | 等級 | 數量 |
|---|---|---|---|
| 67 | 村民類 NPC（enemy_data[67]，class_id 0x1B 村民） | LV5 | ×1 |
| char 0x0B | 索菲亞 | LV16 | ×1 |
| 1 | 王國正規軍 | LV14 | ×8 |

## 寶物

地圖寶物（走上寶物 tile 拾取，來源 FDFIELD tile_pickup 表）：

- 道具：黑暗劍 (0x04)、再生藥 (0xC2)、草藥 (0xC0)、紅寶石 (0xCA)、解毒劑 (0xC4)、回復劑 (0xC1)
- 金錢：10000、10000、10000

敵人掉落（擊殺帶有掉落的敵人可得）：

- 道具：槤枷 (0x37)、生命之實 (0x5E)、回復劑 (0xC1)、再生藥 (0xC2)、魔法水 (0xCE)
- 金錢：10000

索菲亞（NPC，char 0x0B）的 FDFIELD spawn record inventory 僅含其裝備（巨鎚 0x36、祭師袍 0xA7）。劇情關鍵道具「黃金徽章」(0xD1) 不由本章任何 FDFIELD spawn record 或 tile_pickup 給予（實測全 60 records inventory 與 16 tile_pickup 皆無 0xD1），而是在敵首戰敗對話（FDTXT entry 10 pages 2/3）中揭露其為飛天戰車之鑰；黃金徽章與 5 顆魔法寶石合成天空之鑰的機制見第 21 章。

## 商店

story 章，城鎮主選單提供武器店 / 道具店，另有以隱藏熱鍵（Shift+F10）開啟的神秘商店。品項（chapter_town_metadata entry 9）：

- **武器店**：巨劍 (0x03)、黑暗劍 (0x04)、先鋒矛 (0x17)、斬馬刀 (0x18)、皇帝指環 (0x40)、盜賊之衣 (0x88)、連環鋼甲 (0x93)、武鬥裝 (0xAD)
- **道具店**：草藥 (0xC0)、回復劑 (0xC1)
- **神秘商店（Shift+F10）**：再生藥 (0xC2)、魔法水 (0xCE)

## 特殊機制

- **兩 NPC 起始麻痹鎖定**：`fd2_chapter_10_init` 把 `runtime_char_array[0x32]`（卡納恩三世）與 `runtime_char_array[0x33]`（索菲亞）的 `bStatus_paralysis_flag`（+0x26）設為 100，兩人於戰鬥開場即處於麻痹（不可動）狀態，作為 cutscene 與失敗判定的鎖定機制，需保護到援軍抵達；`fd2_chapter_10_end` 才把兩人的 paralysis flag 清 0 解除。（FD2 無獨立睡眠狀態，+0x26 即麻痹。）
- **失敗條件**：由 `fd2_chapter_10_post_action` 判定，索爾死亡、`chars[0x32]`（卡納恩三世）死亡、或 `chars[0x33]`（索菲亞）死亡，任一發生即敗。
- **援軍出場**：「第五回合己方結束時援軍出現」對應 FDFIELD entry 28 的 turn = 5 / phase = 1（end_of_player_turn）dialog_only turn-event hook（handler `0x00034BE2`）。
- **End cutscene 大型轉場**：`fd2_chapter_10_end` 讓多名角色復活與重新定位，`chars[0..0xA]`（11 名）從 end-scene 位置表讀座標並面朝北，`chars[0x32]`／`chars[0x33]`／`chars[0x34]`／`chars[5]` 復活並重新放置（詳見 Handler 流程的 End handler events）。

## Handler 流程

### Function 位址

| 角色 | 位址 | 大小 |
|---|---|---|
| Init | `fd2_chapter_10_init @ 0x0003332B` | 60 B |
| End | `fd2_chapter_10_end @ 0x000235F9` | 407 B |
| Post-action | `fd2_chapter_10_post_action @ 0x00020707` | (custom) |
| BGM (player turn) | `data_fd2_audio_per_chapter_player_turn_bgm_track[9]` |  |
| BGM (enemy turn) | `data_fd2_audio_per_chapter_enemy_turn_bgm_track[9]` |  |

### Init handler

1. `fd2_init_battle_state_for_chapter`
2. `fd2_pan_cursor_and_window(10, 0)`
3. `runtime_char_array[0x32].bStatus_paralysis_flag = 100` — 卡納恩三世起始麻痹
4. `runtime_char_array[0x33].bStatus_paralysis_flag = 100` — 索菲亞起始麻痹
5. `fd2_display_dialog_scene(page=0)`
6. `fd2_pan_cursor_to_char(0)`

### Dialog page 引用

| 來源 | FDTXT entry | Pages |
|---|---|---|
| Init | 10 | 0 |
| End | 10 | 4, 5 |

### char_id 初始化序列

Init handler 內無 `fd2_init_runtime_char_from_base_growth` 呼叫。

End handler 中：

- `fd2_init_runtime_char_from_base_growth(0xB = 11)` — 索菲亞
- `fd2_init_runtime_char_from_base_growth(6)` — 萊汀

### Cutscene events

`0x25`（end）。Init 無 cutscene event。

### Post-action handler

`fd2_chapter_10_post_action @ 0x20707`：

- default 判定（全敵死 = win，索爾死 = lose）
- 額外 lose 條件：`chars[0x32]` 死亡 OR `chars[0x33]` 死亡

對應「失敗條件：索爾死亡、卡納恩三世死亡、索菲亞死亡」，其中 `chars[0x32]` = 卡納恩三世、`chars[0x33]` = 索菲亞（即起始麻痹的兩人）。

「第五回合己方結束時援軍出現」由 FDFIELD turn-event 處理（見下方 FDFIELD event script）。

### End handler events

`fd2_chapter_10_end @ 0x235F9`（大型轉場 + 多 char 復活）：

1. 從 `data_fd2_chapter_ch10_end_scene_char_pos_x_table` 與 `data_fd2_chapter_ch10_end_scene_char_pos_y_table` 讀位置
2. `fd2_play_palette_fade_to_black` + `fd2_clear_all_chars_acted_flag`
3. Reposition `chars[0..0xA]`（11 chars）：每個 char 設 bPos_x/y from table、sprite_state[1] = 2（face north）
4. Special chars revival/repositioning：
   - `chars[0x32]`：bPos_x = 0xF、bPos_y = 0x23、`bStatus_paralysis_flag = 0`（解除卡納恩三世麻痹）
   - `chars[0x33]`：bPos_x = 0xE、bPos_y = 0x23、`bStatus_paralysis_flag = 0`（解除索菲亞麻痹）
   - `chars[0x34]`：bPos_x = 0x10、bPos_y = 0x23、`bFlags = 0`（revive）
   - `chars[5].bFlags = 0`（revive char[5]）
5. Reset battle camera：`battle_window_origin_x/y = 9, 0x22`；`cursor_world/screen_x/y = 9/0x22/0/0`
6. `fd2_composite_battle_frame` + `fd2_play_palette_fade_in` + 200ms wait
7. `fd2_display_dialog_scene(page=4)` + `fd2_cutscene_event_trigger(0x25)` + `fd2_display_dialog_scene(page=5)`
8. `fd2_save_runtime_char_to_template`
9. `fd2_init_runtime_char_from_base_growth(0xB = 11)` — 索菲亞
10. `fd2_init_runtime_char_from_base_growth(6)` — 萊汀
11. `current_chapter_id += 1`

## FDFIELD event script

FDFIELD entry idx **28**（= chapter_id × 3 + 1，chapter_id = 9），entry size 1691 bytes；party_member_count = 11、char_spawn_count = 60。header layout 見 `resource_info/fdfield.md`。

2 / 16 turn-event hooks active（其餘 14 為 sentinel）：

| turn | phase | event_code | handler 位址 | 語意 |
|---|---|---|---|---|
| 5 | 1 (end_of_player_turn) | 0x20 | `0x00034BE2` | dialog_only |
| 20 | 0 (enemy_turn_intro) | 0x21 | `0x00034C1E` | dialog_with_state |

## 對話

對話文字共 6 pages，來自 FDTXT.DAT entry 10（= chapter_id + 1，chapter_id = 9）。Init handler 引用 page 0（開場的洞窟對話與敵首挑釁），End handler 依序引用 page 4 與 page 5（救出國王後的收場對話）。戰鬥中的 page 1（第五回合援軍抵達）、page 2、page 3（敵首戰敗、吐露黃金徽章秘密）由 FDFIELD turn-event 與敵首戰敗事件觸發引用。

### Page 0

```text
[索爾]
『哇塞，好大的洞窟！』
[LINE_ADVANCE]
[亞雷斯]
『若沒有人提供消息的話
[LINE_ADVANCE]
　還真想不到瀑布後面會有
[LINE_ADVANCE]
　這麼一個地方呢！』
[LINE_ADVANCE]
[萊汀]
『公主殿下，屬下已將事
[LINE_ADVANCE]
　情查清楚了，禁衛軍統領
[LINE_ADVANCE]
　葛雷和敵方勾結，他想謀
[PAGE_BREAK]
　害陛下然後自立為王。
[LINE_ADVANCE]
　事實上，陛下在那一晚遇
[LINE_ADVANCE]
　襲時就已經被擄走了，之
[PAGE_BREAK]
　後葛雷就偽稱陛下在寢宮
[LINE_ADVANCE]
　中養傷，然後假借陛下的
[LINE_ADVANCE]
　名義發號施令。』
[LINE_ADVANCE]
[希莉亞]
『他還想藉著我們惹上王
[LINE_ADVANCE]
　國軍的機會，利用你們把
[LINE_ADVANCE]
　我除掉，以後他就可以
[PAGE_BREAK]
　高枕無憂了。』
[LINE_ADVANCE]
[萊汀]
『都怪屬下愚昧。還好葛
[LINE_ADVANCE]
　雷的一名手下曾替他傳遞
[LINE_ADVANCE]
　信件到此地，我們才能找
[PAGE_BREAK]
　到這個所在，相信陛下可
[LINE_ADVANCE]
　能被監禁在此地。』
[LINE_ADVANCE]
[索爾]
『那還等什麼？我們快把
[LINE_ADVANCE]
　那個作怪的傢伙找出來痛
[LINE_ADVANCE]
　打一頓，這件事就可以做
[PAGE_BREAK]
　個了結了。』
[LINE_ADVANCE]
[地魔神]
『不知死活的傢伙們，
[LINE_ADVANCE]
　你們真是天真的可以！』
[LINE_ADVANCE]
[萊汀]
『你就是幕後主使者嗎？
[LINE_ADVANCE]
　快把陛下交還給我們，不
[LINE_ADVANCE]
　然王國禁衛軍是不會放過
[PAGE_BREAK]
　你的！』
[LINE_ADVANCE]
[地魔神]
『你是說卡納恩三世那個
[LINE_ADVANCE]
　老頭嗎？別擔心，等我把
[LINE_ADVANCE]
　你們送上西天，我會讓他
[PAGE_BREAK]
　和你們在天上相見的。
[LINE_ADVANCE]
　哈哈哈哈！』
[LINE_ADVANCE]
[亞雷斯]
『哼，難看的傢伙，先打
[LINE_ADVANCE]
　上一場再來說大話吧！』
[LINE_ADVANCE]
[萊汀]
『敵人數量不少，
[LINE_ADVANCE]
　大家小心應戰！
[LINE_ADVANCE]
　援軍很快就會到了，
[PAGE_BREAK]
　所以大家量力而為，
[LINE_ADVANCE]
　不要太勉強！』
[LINE_ADVANCE]
[地魔神]
『儘管放馬過來吧！今天
[LINE_ADVANCE]
　你們一個都別想活著出去
[LINE_ADVANCE]
　！哇哈哈哈！』
[END]
```

### Page 1

```text
[騎兵]
『萊汀大人！屬下來遲了
[LINE_ADVANCE]
　真是罪該萬死‥‥』
[LINE_ADVANCE]
[萊汀]
『沒關係！陛下確是被監
[LINE_ADVANCE]
　禁在此，憑著王國禁衛軍的
[LINE_ADVANCE]
　名譽，大家要努力作戰，
[PAGE_BREAK]
　將陛下平安救回！』
[LINE_ADVANCE]
[騎兵]
『遵命！』
[END]
```

### Page 2

```text
[地魔神]
『我不得不承認，你們比我預
[LINE_ADVANCE]
　想的還難纏，不過我沒有耐
[LINE_ADVANCE]
　性再和你們玩下去了，
[PAGE_BREAK]
　來人，殺了卡納恩三世。』
[END]
```

### Page 3

```text
[地魔神]
『‥怎‥怎麼可能‥我居然被
[LINE_ADVANCE]
　你們這些無名小卒給打敗了
[LINE_ADVANCE]
　‥主人‥救救我‥』
[LINE_ADVANCE]
[亞雷斯]
『少討饒了！快告訴我們，你
[LINE_ADVANCE]
　綁架國王﹑惹起這一切事端
[LINE_ADVANCE]
　究竟有何目的？』
[LINE_ADVANCE]
[地魔神]
『‥為了‥為了得到王家的至
[LINE_ADVANCE]
　寶「黃金徽章」‥那是‥』
[LINE_ADVANCE]
[索爾]
『怎樣！快說啊！』
[LINE_ADVANCE]
[地魔神]
『‥飛天的‥戰車‥鑰匙‥
[LINE_ADVANCE]
　啊‥‥』
[END]
```

### Page 4

```text
[希莉亞]
『父王，您沒事吧！
[LINE_ADVANCE]
　我好擔心‥‥』
[LINE_ADVANCE]
[卡納恩三世]
『乖女兒放心，我平安無事。
[LINE_ADVANCE]
　這可要多謝妳的朋友們，
[PAGE_BREAK]
　不然這回我真的是難逃劫數
[LINE_ADVANCE]
　了。』
[LINE_ADVANCE]
[貝克威]
『國王陛下，令我們納悶的是
[LINE_ADVANCE]
　敵方為何要對您下手？
[LINE_ADVANCE]
　您可知道其中的原因？』
[LINE_ADVANCE]
[卡納恩三世]
『簡單來說，他們是為了王家
[LINE_ADVANCE]
　至寶「黃金徽章」。』
[LINE_ADVANCE]
[索爾]
『黃金徽章？那是什麼？』
[LINE_ADVANCE]
[索菲亞]
『這個就讓我來回答吧。
[LINE_ADVANCE]
　黃金徽章是亞克斯王家的祖
[LINE_ADVANCE]
　傳之寶，據說它有著莫大的
[PAGE_BREAK]
　神秘力量，所以幾代以來都
[LINE_ADVANCE]
　一直小心的收藏著，但是它
[LINE_ADVANCE]
　究竟有什麼功用，也一直都
[PAGE_BREAK]
　沒有人知道。』
[LINE_ADVANCE]
[卡納恩三世]
『他們把我綁到這裡來，
[LINE_ADVANCE]
　就是要逼我交出黃金徽章。
[LINE_ADVANCE]
　後來我被拷問得受不了了，
[PAGE_BREAK]
　終於告訴他們黃金徽章的所
[LINE_ADVANCE]
　在，還連累了執掌神殿的索
[LINE_ADVANCE]
　菲亞‥‥』
[LINE_ADVANCE]
[貝克威]
『原來如此。約拿果然料得沒
[LINE_ADVANCE]
　錯‥‥』
[LINE_ADVANCE]
[索菲亞]
『賢者約拿？你認識他嗎？』
[LINE_ADVANCE]
[貝克威]
『我和他算是舊識了，這回就
[LINE_ADVANCE]
　是他要我到王城和他碰面，
[LINE_ADVANCE]
　才會遇上這些事情的。』
[LINE_ADVANCE]
[索菲亞]
『前幾天他也曾經來找我，他
[LINE_ADVANCE]
　說幾天後會有一個朋友來王
[LINE_ADVANCE]
　城找他，希望我能把黃金徽
[PAGE_BREAK]
　章借給他，看來他說的就是
[LINE_ADVANCE]
　你了。』
[LINE_ADVANCE]
[貝克威]
『妳果然見過約拿！那麼‥
[LINE_ADVANCE]
　黃金徽章的事，
[LINE_ADVANCE]
　妳能夠答應嗎？』
[LINE_ADVANCE]
[索菲亞]
『這要看陛下的決定‥‥』
[LINE_ADVANCE]
[卡納恩三世]
『沒關係，我早已聽說過賢者
[LINE_ADVANCE]
　約拿的大名，他要借用黃金
[LINE_ADVANCE]
　徽章，一定是有重要的用途
[PAGE_BREAK]
　索菲亞，等我們回城後，
[LINE_ADVANCE]
　便把黃金之徽交給他。』
[LINE_ADVANCE]
[索菲亞]
『陛下，我有一個請求，
[LINE_ADVANCE]
　希望您也能一併答應‥‥』
[LINE_ADVANCE]
[卡納恩三世]
『什麼請求？』
[LINE_ADVANCE]
[索菲亞]
『據約拿所言，最近有邪惡之
[LINE_ADVANCE]
　徒正在進行一樁陰謀，他自
[LINE_ADVANCE]
　己先動身去調查此事，但希
[LINE_ADVANCE]
　望我也能前去幫忙，貢獻我
[PAGE_BREAK]
　自己對神的虔誠與神聖的力
[LINE_ADVANCE]
　量，來阻止邪徒的惡行。
[PAGE_BREAK]
　所以我可能不能再擔任神殿
[LINE_ADVANCE]
　司祭一職，請陛下您答應‥‥』
[LINE_ADVANCE]
[卡納恩三世]
『這樣嗎？好吧，我也不
[LINE_ADVANCE]
　能勉強妳‥‥妳就去吧！
[LINE_ADVANCE]
　要好好保重！』
[LINE_ADVANCE]
[索菲亞]
『感激不盡！願聖靈與陛
[LINE_ADVANCE]
　下同在！』
[END]
```

### Page 5

```text
[希莉亞]
『父王，我也有一個請求‥‥
[LINE_ADVANCE]
　』
[LINE_ADVANCE]
[卡納恩三世]
『希莉亞，難道妳也‥‥』
[LINE_ADVANCE]
[希莉亞]
『父王，這些天來，我都和這
[LINE_ADVANCE]
　些朋友們一起冒險，覺得自
[LINE_ADVANCE]
　己長大了不少。如今邪徒的
[PAGE_BREAK]
　陰謀已經威脅到我們亞克斯
[LINE_ADVANCE]
　王國，我身為王國第一公主
[LINE_ADVANCE]
　跟著他們去冒險，多少也可
[PAGE_BREAK]
　以盡一點責任‥‥』
[LINE_ADVANCE]
[卡納恩三世]
『‥希莉亞，妳瘦了不少，
[LINE_ADVANCE]
　這些天來吃了不少苦吧？』
[LINE_ADVANCE]
[希莉亞]
『不會啊，大家都對我很好，
[LINE_ADVANCE]
　和敵人戰鬥時，索爾和亞雷
[LINE_ADVANCE]
　斯也總是擋在我前面，
[PAGE_BREAK]
　不讓我受到傷害。』
[LINE_ADVANCE]
[卡納恩三世]
『這樣嗎？索爾，亞雷斯，
[LINE_ADVANCE]
　多謝你們照顧我的女兒，
[LINE_ADVANCE]
　如果時間充裕的話，
[PAGE_BREAK]
　希望能有機會好好謝謝你們
[LINE_ADVANCE]
　。』
[LINE_ADVANCE]
[亞雷斯]
『多謝陛下，我們不敢當。』
[LINE_ADVANCE]
[索爾]
『是呀！想當初我們就沒料到
[LINE_ADVANCE]
　希莉亞會是公主‥‥』
[LINE_ADVANCE]
[卡納恩三世]
『哈哈哈！希莉亞，妳的保密
[LINE_ADVANCE]
　功夫還真到家。我答應妳的
[LINE_ADVANCE]
　請求，不過為了妳的安全起
[PAGE_BREAK]
　見，由禁衛隊長萊汀與妳隨
[LINE_ADVANCE]
　行，妳沒有異議吧？』
[LINE_ADVANCE]
[希莉亞]
『沒有，沒有！謝謝父王！』
[LINE_ADVANCE]
[萊汀]
『屬下必以生命保護公主，
[LINE_ADVANCE]
　請陛下放心。』
[LINE_ADVANCE]
[卡納恩三世]
『好！其他的事，等我們回到
[LINE_ADVANCE]
　城中再說，我們趕快離開這
[LINE_ADVANCE]
　個陰森的洞窟。』
[LINE_ADVANCE]
[萊汀]
『屬下這就安排禁衛軍前來迎
[LINE_ADVANCE]
　接。諸位，我們走吧！』
[LINE_ADVANCE]
[亞雷斯]
『看來事情越鬧越大了。
[LINE_ADVANCE]
　索爾，這場熱鬧我們還要繼
[LINE_ADVANCE]
　續湊下去嗎？』
[LINE_ADVANCE]
[索爾]
『不管怎樣，先找到賢者約拿
[LINE_ADVANCE]
　治好悠妮的失憶症再說。
[LINE_ADVANCE]
　亞雷斯，你會幫我吧！』
[LINE_ADVANCE]
[亞雷斯]
『那還用說！我們走吧！』
[END]
```
