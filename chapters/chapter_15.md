# 第 15 章 — 拉卡湖的激戰

於拉卡湖支援豹人族，迎戰獸人首領薩卡所率的部隊；戰後揭露獸人正在收集的「光之眼」/「魔眼寶石」與獸人族陰謀的關連。Init 與 End 劇情依隊伍是否含凱麗切成兩條互斥對話線。

## 加入角色

| char_id | 角色 | 加入時機 | 條件 |
|---|---|---|---|
| 15 (0xF) | 塞可邦勒 | 章末 | End handler 加入 |

「塞可邦勒」為名表正名，對白 transcript 內作「賽可邦勒」，係遊戲內部變體，指同一角色。

## 敵人配置

本章 FDFIELD entry 43 共 62 個會生成的 spawn 記錄（另有 18 筆 race_id 0xFF 保留記錄不生成）。含初始佈署與各回合援軍波次（波次時序見 §FDFIELD event script）。

| enemy_data | 敵人 | 等級 | 數量 | AI |
|---|---|---|---|---|
| 51 | 薩卡 | LV10 | ×1 | hard_skip |
| 13 | 狂戰士 | LV5 | ×8 | hard_skip / aggressive_physical |
| 23 | 黑暗法師 | LV9 | ×4 | hard_skip / aggressive_physical |
| 26 | 黑暗僧侶 | LV9 | ×4 | hard_skip / aggressive_physical |
| 20 | 黑暗射手 | LV9 | ×4 | hard_skip / aggressive_physical |
| 34 | 獸人 | LV19 | ×26 | hard_skip / pass_turn / aggressive_physical / charge_dash |
| 35 | 獸人隊長 | LV20 | ×5 | pass_turn / aggressive_physical |

薩卡（enemy_data[51]）為本章 boss、獸人首領。

友軍 NPC（team 1，戰場自走）：

| enemy_data | 單位 | 等級 | 數量 |
|---|---|---|---|
| char 0x0F | 塞可邦勒 | LV23 | ×1 |
| 3 | 豹人 | LV16 | ×9 |

塞可邦勒（char 0x0F）戰後加入；豹人（enemy_data[3]）9 名為並肩作戰的豹人族援軍（見 §特殊機制）。

## 寶物

地圖寶物（走上寶物 tile 拾取，來源 FDFIELD tile_pickup 表）：

- 道具：精靈契印 (0x5A)、精靈披風 (0x82)、毒爪 (0x41)、再生藥 (0xC2)、魔力水晶 (0x5F)、霧之袍 (0xA9)、耐力藥水 (0xC7)
- 金錢：10000、8000

敵人掉落（擊殺帶有掉落的敵人可得）：

- 道具：聖者之戒 (0x58)、回復劑 (0xC1)、再生藥 (0xC2)、解毒劑 (0xC4)、退麻藥 (0xC5)、力量藥水 (0xC6)、速度藥水 (0xC8)、飛龍卵 (0xCD)

此外，獸人運送的「光之眼」/「魔眼寶石」可於對話中得知（page 11）。

## 商店

story 章，城鎮主選單提供武器店 / 道具店，另有以隱藏熱鍵（Alt+F5）開啟的神秘商店。品項（chapter_town_metadata entry 14）：

- **武器店**：巨魔劍 (0x06)、惡魔之矛 (0x19)、血之斧 (0x25)、精靈弓 (0x30)、忍者裝 (0x89)、合金鎖甲 (0x94)、霧之袍 (0xA9)
- **道具店**：回復劑 (0xC1)、再生藥 (0xC2)、解毒劑 (0xC4)、退麻藥 (0xC5)
- **神秘商店（Alt+F5）**：生命之實 (0x5E)、魔力水晶 (0x5F)、力量藥水 (0xC6)、耐力藥水 (0xC7)

## 特殊機制

- **Conditional dialog branch**：`fd2_chapter_15_init` 與 `fd2_chapter_15_end` 都呼叫 `fd2_check_party_has_char_id(0xC)`（凱麗，char_id 0xC，ch7 章末雙條件加入的武者，職業武者 job 0x08），依結果切兩組互斥對話：
  - 含凱麗 → Init pages 0/1/2、End page 12（凱麗認出師兄塞可邦勒的劇情線）
  - 不含凱麗 → Init pages 3/4/5、End page 13（塞可邦勒不識來者的劇情線）

  這是 30 章中第一個 conditional dialog branch。
- **失敗條件**：`fd2_chapter_15_post_action` 在預設判定（全敵陣亡＝勝、索爾陣亡＝敗）之外，追加「char[0x40] = 塞可邦勒 陣亡即敗」的自訂 lose 條件。
- **豹人 NPC AI**：攻略「前三回合豹人往左退，第四回合起攻擊敵軍」屬 NPC AI behavior；其精確驅動機制（AI class 切換或 turn 觸發）未經 Ghidra 核實。FDFIELD turn-4 end_of_player_turn hook（event_code 0x0D）本身是 dialog_with_state 對白事件，未必即此 AI 行為的觸發點。

## Handler 流程

### Function 位址

| 角色 | 位址 | 大小 |
|---|---|---|
| Init | `fd2_chapter_15_init @ 0x000334D9` | 199 B（首章帶 conditional dialog branch） |
| End | `fd2_chapter_15_end @ 0x000239BD` | 77 B |
| Post-action | `fd2_chapter_15_post_action @ 0x00020822` | (custom) |
| BGM (player turn) | `data_fd2_audio_per_chapter_player_turn_bgm_track[14]` |  |
| BGM (enemy turn) | `data_fd2_audio_per_chapter_enemy_turn_bgm_track[14]` |  |

### Init handler

dialog page 索引依 `fd2_check_party_has_char_id(0xC)`（凱麗）決定：

```c
uVar3 = fd2_check_party_has_char_id(0xC);  // 隊上是否有 char_id 12 (凱麗)?
bVar1 = (byte)uVar3 ^ 1;        // 反轉 (有 -> 0、無 -> 1)
page_idx = (ushort)bVar1 * 3;   // (有 -> 0、無 -> 3)
fd2_display_dialog_scene(page_idx);             // page 0 OR 3
fd2_pan_cursor_and_window(0x18, 0x11);
fd2_display_dialog_scene(page_idx + 1);         // page 1 OR 4
fd2_cutscene_event_trigger(0x30);
fd2_display_dialog_scene(page_idx + 2);         // page 2 OR 5
fd2_pan_cursor_to_char(0);
```

- 隊伍含凱麗 → dialog pages 0, 1, 2
- 隊伍不含凱麗 → dialog pages 3, 4, 5

`fd2_check_party_has_char_id` 檢查 `runtime_char[+0x8] = char_id_init`。

### Dialog page 引用

| 來源 | FDTXT entry | Pages |
|---|---|---|
| Init (含凱麗) | 15 | 0, 1, 2 |
| Init (不含凱麗) | 15 | 3, 4, 5 |
| End (含凱麗) | 15 | 12 |
| End (不含凱麗) | 15 | 13 |

### char_id 初始化序列

Init handler 內無 `fd2_init_runtime_char_from_base_growth` 呼叫。

End handler 中：
- `fd2_init_runtime_char_from_base_growth(0xF = 15)` — 塞可邦勒

### Cutscene events

`0x30`（init）。End 無 cutscene event。

### Post-action handler

`fd2_chapter_15_post_action @ 0x20822`：

- default 判定（全敵死＝win，索爾死＝lose）
- 額外 lose 條件：char[0x40 = 64] 死亡

對應「失敗條件：索爾死亡 / 塞可邦勒死亡」——char[0x40] = 塞可邦勒。

### End handler events

`fd2_chapter_15_end @ 0x239BD`（第二處 conditional dialog）：

```c
uVar1 = fd2_check_party_has_char_id(0xC);                 // 隊上有凱麗?
page_idx = ((byte)uVar1 ^ 1) + 0xC;                   // 0xC if 凱麗 present, 0xD if not
fd2_display_dialog_scene(page=page_idx);
fd2_save_runtime_char_to_template;
fd2_init_runtime_char_from_base_growth(0xF = 15);         // 塞可邦勒加入
current_chapter_id += 1;
```

- 隊伍含凱麗 → dialog page 12 (0xC)
- 隊伍不含凱麗 → dialog page 13 (0xD)

整章 dialog 設計都依「隊伍是否含凱麗 (char 12)」分兩線。

## FDFIELD event script

- entry idx **43**（= chapter_id × 3 + 1, chapter_id = 14）
- entry size 2211 bytes
- party_member_count = 16
- char_spawn_count = 80

header layout 見 `resource_info/fdfield.md`。

turn-event hooks：3 / 16 active（其餘 13 為 sentinel）：

| turn | phase | event_code | handler 位址 | 語意 |
|---|---|---|---|---|
| 4 | 1 (end_of_player_turn) | 0x0D | `0x00034E90` | dialog_with_state |
| 9 | 0 (enemy_turn_intro) | 0x12 | `0x00034F02` | dialog_with_state |
| 7 | 0 (enemy_turn_intro) | 0x26 | `0x00034F42` | dialog_only |

## 對話

對話文字 14 pages 來自 FDTXT.DAT entry 15。Init 與 End 各依隊伍是否含凱麗引用兩組互斥的 page（含凱麗用 Init 0/1/2 與 End 12、不含用 Init 3/4/5 與 End 13）；其餘 pages 由 FDFIELD turn-event handler 於特定回合引用。對白 transcript 內的「賽可邦勒」與 roster/機制欄的名表正名「塞可邦勒」為同一角色的遊戲內部變體。

### Page 0 (Init 含凱麗)

```text
[亞雷斯]
『我看到獸人軍了，他們就位
[LINE_ADVANCE]
　在北方，更遠的地方好像是
[LINE_ADVANCE]
　豹人族的部隊。』
[LINE_ADVANCE]
[凱麗]
『談到豹人，我就想起我的師
[LINE_ADVANCE]
　兄賽可邦勒‥‥咦？
[LINE_ADVANCE]
　那不就是我師兄嗎？』
[LINE_ADVANCE]
[凱麗]
『賽可邦勒師兄！是你嗎？
[LINE_ADVANCE]
　我是凱麗啊！』
[END]
```

### Page 1 (Init 含凱麗)

```text
[塞可邦勒]
『誰在叫我？』
[END]
```

### Page 2 (Init 含凱麗)

```text
[塞可邦勒]
『咦！是凱麗啊！真是湊巧，
[LINE_ADVANCE]
　怎麼會在這時候遇上妳‥』
[LINE_ADVANCE]
[凱麗]
『我聽說獸人大軍攻打豹人族
[LINE_ADVANCE]
　就帶朋友們來幫忙，也沒預
[LINE_ADVANCE]
　想到會在這裡遇到師兄你‥
[PAGE_BREAK]
　』
[LINE_ADVANCE]
[塞可邦勒]
『既然如此，就先謝謝妳了！
[LINE_ADVANCE]
　還有，這批獸人是由其首領
[LINE_ADVANCE]
　薩卡所帶領，你們要特別小
[PAGE_BREAK]
　心！』
[LINE_ADVANCE]
[凱麗]
『知道了！』
[LINE_ADVANCE]
[凱麗]
『索爾，亞雷斯，大家幫我這
[LINE_ADVANCE]
　個忙好嗎？我一個人是打不
[LINE_ADVANCE]
　過這批獸人大軍的‥‥』
[LINE_ADVANCE]
[亞雷斯]
『放心吧，我們本來就是要來
[LINE_ADVANCE]
　幫豹人的，索爾，你說是不
[LINE_ADVANCE]
　是？』
[LINE_ADVANCE]
[索爾]
『是啊！來這裡不就是要打架
[LINE_ADVANCE]
　的嗎？眼前就有一大堆欠揍
[LINE_ADVANCE]
　的傢伙，還囉唆什麼？我們
[PAGE_BREAK]
　上吧！』
[LINE_ADVANCE]
[凱麗]
『謝謝大家！』
[LINE_ADVANCE]
[薩卡]
『哼，又有妨礙者了嗎？
[LINE_ADVANCE]
　通通都去死吧！
[LINE_ADVANCE]
　給我殺的一個都不剩！』
[END]
```

### Page 3 (Init 不含凱麗)

```text
[亞雷斯]
『我看到獸人軍了，他們就位
[LINE_ADVANCE]
　在北方，更遠的地方好像是
[LINE_ADVANCE]
　豹人族的部隊。』
[LINE_ADVANCE]
[哈瓦特]
『看來豹人情勢不妙，我們趕
[LINE_ADVANCE]
　快去助他們一臂之力！』
[LINE_ADVANCE]
[索爾]
『喂！豹人的老兄們別怕，
[LINE_ADVANCE]
　我們來幫忙了！』
[END]
```

### Page 4 (Init 不含凱麗)

```text
[塞可邦勒]
『是誰來了？
[LINE_ADVANCE]
　是敵方援軍嗎？』
[END]
```

### Page 5 (Init 不含凱麗)

```text
[塞可邦勒]
『咦！是一群年輕小伙子‥‥
[LINE_ADVANCE]
　此地戰況險惡，你們來這裡
[LINE_ADVANCE]
　幹什麼？不想受傷就快走吧
[PAGE_BREAK]
　！』
[LINE_ADVANCE]
[索爾]
『老兄你心地不錯啊！放心，
[LINE_ADVANCE]
　我們是來幫你們的，這些雜
[LINE_ADVANCE]
　碎交給我們就沒錯啦！』
[LINE_ADVANCE]
[塞可邦勒]
『這樣嗎？看你們信心十足的
[LINE_ADVANCE]
　樣子‥好吧，我在此先謝謝
[LINE_ADVANCE]
　你們！此外，這批獸人是由
[PAGE_BREAK]
　其首領薩卡所帶領，你們要
[LINE_ADVANCE]
　特別小心！』
[LINE_ADVANCE]
[索爾]
『知道啦！各位，咱們上吧！
[LINE_ADVANCE]
　』
[LINE_ADVANCE]
[薩卡]
『哼，又有妨礙者了嗎？
[LINE_ADVANCE]
　通通都去死吧！
[LINE_ADVANCE]
　給我殺的一個都不剩！』
[END]
```

### Page 6

```text
[塞可邦勒]
『沒退路了，
[LINE_ADVANCE]
　大家跟他們拼了！』
[END]
```

### Page 7

```text
[塞可邦勒]
『師父，
[LINE_ADVANCE]
　我對不起您‥‥』
[END]
```

### Page 8

```text
[薩卡]
『就這幾個人還解決不了，
[LINE_ADVANCE]
　第二隊再上！』
[END]
```

### Page 9

```text
[薩卡]
『‥啊‥主人，救救我‥
[LINE_ADVANCE]
　你答應要給我‥
[LINE_ADVANCE]
　給我力量和‥
[PAGE_BREAK]
　永恆的‥生命的‥‥』
[LINE_ADVANCE]
[索爾]
『糟啦，這一下打得太重了些
[LINE_ADVANCE]
　等一下沒人可以問話了，
[LINE_ADVANCE]
　可惜可惜。』
[END]
```

### Page 10

```text
[獸人]
『哎呀，我們好像來遲啦！』
[LINE_ADVANCE]
[獸人]
『首領命令我們攜帶這批貴重
[LINE_ADVANCE]
　寶物，為了避免引起注意所
[LINE_ADVANCE]
　以繞道而行，遲到也是應該
[PAGE_BREAK]
　的。』
[LINE_ADVANCE]
[獸人]
『不知道現在戰況如何？』
[LINE_ADVANCE]
[獸人]
『喂！你們不是負責運送寶物
[LINE_ADVANCE]
　的嗎？來這裡幹什麼？』
[LINE_ADVANCE]
[獸人]
『首領吩咐我們帶著東西，
[LINE_ADVANCE]
　到這裡和他們會合‥‥』
[LINE_ADVANCE]
[獸人]
『笨蛋！你沒看到戰況不妙嗎
[LINE_ADVANCE]
　趕快離開這裡，把東西帶到
[LINE_ADVANCE]
　艾斯島去！』
[LINE_ADVANCE]
[獸人]
『‥知‥知道了！』
[LINE_ADVANCE]
[獸人]
『趕快逃啊！』
[END]
```

### Page 11

```text
[米亞斯多德]
『咦？這‥這不是「光之眼」
[LINE_ADVANCE]
　寶石嗎？為何獸人族也在收
[LINE_ADVANCE]
　集這些東西‥‥』
[LINE_ADVANCE]
[珊]
『傳說中的「魔眼寶石」嗎？
[LINE_ADVANCE]
　我聽老師說過，聽說它們有
[LINE_ADVANCE]
　強大的魔力，但這和獸人族
[PAGE_BREAK]
　有什麼關係？‥‥』
[LINE_ADVANCE]
[米亞斯多德]
『妳也知道嗎？據說它們的價
[LINE_ADVANCE]
　值並不只是魔力而已，而是
[LINE_ADVANCE]
　和一件古代的秘密有很大的
[PAGE_BREAK]
　關係‥‥』
[LINE_ADVANCE]
[索爾]
『你們在談些什麼？
[LINE_ADVANCE]
　好像很有趣的樣子！』
[LINE_ADVANCE]
[米亞斯多德]
『不聊了，
[LINE_ADVANCE]
　先把仗打完再說！』
[END]
```

### Page 12 (End 含凱麗)

```text
[塞可邦勒]
『感謝各位的協助，我們才能
[LINE_ADVANCE]
　夠抵擋獸人軍的攻勢，我們
[LINE_ADVANCE]
　代表豹人族向各位致上十二
[PAGE_BREAK]
　萬分的謝意。』
[LINE_ADVANCE]
[凱麗]
『師兄，不用客氣了啦，我這
[LINE_ADVANCE]
　些朋友們都是正義的熱血好
[LINE_ADVANCE]
　漢，他們一路上已經不知道
[PAGE_BREAK]
　幫了多少人呢。』
[LINE_ADVANCE]
[塞可邦勒]
『話雖然這麼說，我還是要謝
[LINE_ADVANCE]
　謝他們。對了，凱麗，妳可
[LINE_ADVANCE]
　有看到獸人的軍隊在其他地
[PAGE_BREAK]
　方出現？』
[LINE_ADVANCE]
[凱麗]
『有啊！他們先是攻打精靈族
[LINE_ADVANCE]
　的都城哈斯米爾，然後又和
[LINE_ADVANCE]
　我們在蘭迪平原打了一仗，
[PAGE_BREAK]
　最近獸人都看得都厭了。』
[LINE_ADVANCE]
[塞可邦勒]
『有這種事？看來陰謀之說果
[LINE_ADVANCE]
　然是真的。』
[LINE_ADVANCE]
[亞雷斯]
『什麼意思？』
[LINE_ADVANCE]
[塞可邦勒]
『最近我得到消息，說有人在
[LINE_ADVANCE]
　背後操縱黑森林一帶的獸人
[LINE_ADVANCE]
　族和狂戰士，準備要對精靈
[PAGE_BREAK]
　族和豹人族進行滅族的屠戮
[LINE_ADVANCE]
　行動，我起初還半信半疑，
[LINE_ADVANCE]
　兼程趕回家鄉看看，沒想到
[PAGE_BREAK]
　就遇上了。』
[LINE_ADVANCE]
[貝克威]
『我們精靈族也差點慘遭屠戮
[LINE_ADVANCE]
　到底是誰在背後操縱這一切
[LINE_ADVANCE]
　？』
[LINE_ADVANCE]
[塞可邦勒]
『這我也不清楚，不過據我那
[LINE_ADVANCE]
　朋友所言，有更大群的獸人
[LINE_ADVANCE]
　和黑暗戰士在北方的冰島一
[PAGE_BREAK]
　帶集結，她已經先前去調查
[LINE_ADVANCE]
　了，我預計在解決這裡的事
[LINE_ADVANCE]
　情之後，也會儘快趕去和她
[PAGE_BREAK]
　會合。』
[LINE_ADVANCE]
[索菲亞]
『嗯，約拿似乎也是往這個方
[LINE_ADVANCE]
　向而去，看來這些事情似乎
[LINE_ADVANCE]
　有所關連‥‥』
[LINE_ADVANCE]
[亞雷斯]
『既然順路的話，那我們就一
[LINE_ADVANCE]
　起去吧！』
[LINE_ADVANCE]
[索爾]
『就這麼辦吧，我倒想看看到
[LINE_ADVANCE]
　底是誰在搞鬼！走吧！』
[END]
```

### Page 13 (End 不含凱麗)

```text
[塞可邦勒]
『感謝各位的協助，我們才能
[LINE_ADVANCE]
　夠抵擋獸人軍的攻勢，我們
[LINE_ADVANCE]
　代表豹人族向各位致上十二
[PAGE_BREAK]
　萬分的謝意。』
[LINE_ADVANCE]
[索爾]
『小事一樁！正好也可讓我們
[LINE_ADVANCE]
　活動活動筋骨。』
[LINE_ADVANCE]
[塞可邦勒]
『話雖然這麼說，我還是要謝
[LINE_ADVANCE]
　謝你們。對了，各位可有看
[LINE_ADVANCE]
　到獸人的軍隊在其他地方出
[PAGE_BREAK]
　現？』
[LINE_ADVANCE]
[貝克威]
『有啊！他們先是攻打我們精
[LINE_ADVANCE]
　靈族族的都城哈斯米爾，然
[LINE_ADVANCE]
　後又和我們在蘭迪平原打了
[PAGE_BREAK]
　一仗，最近獸人真是囂張得
[LINE_ADVANCE]
　不得了。』
[LINE_ADVANCE]
[塞可邦勒]
『有這種事？看來陰謀之說果
[LINE_ADVANCE]
　然是真的。』
[LINE_ADVANCE]
[亞雷斯]
『什麼意思？』
[LINE_ADVANCE]
[塞可邦勒]
『最近我得到消息，說有人在
[LINE_ADVANCE]
　背後操縱黑森林一帶的獸人
[LINE_ADVANCE]
　族和狂戰士，準備要對精靈
[PAGE_BREAK]
　族和豹人族進行滅族的屠戮
[LINE_ADVANCE]
　行動，我起初還半信半疑，
[LINE_ADVANCE]
　兼程趕回家鄉看看，沒想到
[PAGE_BREAK]
　就遇上了。』
[LINE_ADVANCE]
[貝克威]
『我們精靈族也差點慘遭屠戮
[LINE_ADVANCE]
　到底是誰在背後操縱這一切
[LINE_ADVANCE]
　？』
[LINE_ADVANCE]
[塞可邦勒]
『這我也不清楚，不過據我那
[LINE_ADVANCE]
　朋友所言，有更大群的獸人
[LINE_ADVANCE]
　和黑暗戰士在北方的冰島一
[PAGE_BREAK]
　帶集結，她已經先前去調查
[LINE_ADVANCE]
　了，我預計在解決這裡的事
[LINE_ADVANCE]
　情之後，也會儘快趕去和她
[PAGE_BREAK]
　會合。』
[LINE_ADVANCE]
[索菲亞]
『嗯，約拿似乎也是往這個方
[LINE_ADVANCE]
　向而去，看來這些事情似乎
[LINE_ADVANCE]
　有所關連‥‥』
[LINE_ADVANCE]
[亞雷斯]
『既然順路的話，那我們就一
[LINE_ADVANCE]
　起去吧！』
[LINE_ADVANCE]
[索爾]
『就這麼辦吧，我倒想看看到
[LINE_ADVANCE]
　底是誰在搞鬼！走吧！』
[END]
```
