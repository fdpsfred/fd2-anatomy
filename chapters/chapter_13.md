# 第 13 章 — 哈斯米爾之戰

精靈都城哈斯米爾遭獸人大軍襲擊；玩家保護倖存的精靈戰士並擊退獸人，戰後老戰士哈瓦特加入隊伍。

## 加入角色

| char_id | 角色 | 加入時機 | 條件 |
|---|---|---|---|
| 3 | 哈瓦特 | 章末 | End handler 加入；無條件加入（不檢查戰場出場 trigger） |

## 敵人配置

本章 FDFIELD entry 37 共 57 個會生成的 spawn 記錄（另有 13 筆 race_id 0xFF 保留記錄不生成）。含初始佈署與各回合援軍波次（波次時序見 §FDFIELD event script）。

| enemy_data | 敵人 | 等級 | 數量 | AI |
|---|---|---|---|---|
| 34 | 獸人 | LV16 | ×29 | item_pickup / default_attacker |
| 23 | 黑暗法師 | LV7 | ×5 | default_attacker |
| 20 | 黑暗射手 | LV7 | ×9 | default_attacker |
| 35 | 獸人隊長 | LV18 | ×1 | default_attacker |

友軍 NPC（team 1，戰場自走）：

| enemy_data | 單位 | 等級 | 數量 |
|---|---|---|---|
| 4 | 精靈 | LV5 | ×12 |
| char 0x03 | 哈瓦特 | LV23 | ×1 |

精靈（enemy_data[4]）12 名即需保護的精靈族倖存戰士（對應 post-action chars[0xF..0x1A]）；哈瓦特（char 0x03）為第 4 回合登場的條件援軍，戰後無條件加入（見 §特殊機制）。

## 寶物

地圖寶物（走上寶物 tile 拾取，來源 FDFIELD tile_pickup 表）：

- 道具：心眼之書 (0x5C)、金鋼手臂 (0x49)、回復劑 (0xC1)、飛龍卵 (0xCD)、突擊裝甲 (0xB3)、精靈弓 (0x30)、火之眼 (0xD6)、風精之羽 (0x60)
- 金錢：30000、20000

敵人掉落（擊殺帶有掉落的敵人可得）：

- 道具：回復劑 (0xC1)、速度藥水 (0xC8)、藍寶石 (0xCB)
- 金錢：10000

此外，對白線索（page 0）提及哈斯米爾鎮藏有「火焰之眼」寶石。

## 商店

story 章，城鎮主選單提供武器店 / 道具店，另有以隱藏熱鍵（Shift+F3）開啟的神秘商店。品項（chapter_town_metadata entry 12）：

- **武器店**：戰士劍 (0x05)、惡魔之矛 (0x19)、巨斧 (0x24)、巨弓 (0x2F)、忍者裝 (0x89)、合金鎖甲 (0x94)、聖者袍 (0xA8)、鬥士服 (0xAE)
- **道具店**：回復劑 (0xC1)、再生藥 (0xC2)、解毒劑 (0xC4)、退麻藥 (0xC5)
- **神秘商店（Shift+F3）**：再生藥 (0xC2)、飛龍卵 (0xCD)

## 特殊機制

- **失敗條件**：索爾死亡 ／ 精靈族全滅（chars[0xF..0x1A] 12 個 NPC 全死）／ 哈瓦特出場後戰死，皆由 `fd2_chapter_13_post_action` 判定。
- **哈瓦特 conditional 援軍**：第 4 回合己方回合結束時，哈瓦特在戰場下方登場前來幫忙（FDFIELD turn = 4、phase = 1 的 turn-event hook 觸發，載入 race=1 records 並播 dialog page 1）。唯有「哈瓦特出現後戰死」才會觸發 lose，因 post-action 條件 2 帶 `data_fd2_battle_turn_counter > 5` 閘（第 6 回合起才檢查其死亡）。哈瓦特在戰場出場與否不影響 End handler 加入。
- **哈瓦特名稱正名**：roster 正名為哈瓦特，對應 End handler `fd2_init_runtime_char_from_base_growth(3)` 的 char_id 3。對白（page 1 / 2 / 9）以暱稱「哈瓦那老爹」稱呼；攻略本作「哈瓦諾」係筆誤。三者為同一人；對白 transcript 維持原文「哈瓦那」不改。
- **Init／Post-action 工作量倒置**：init 僅 17 B，post_action 達 189 B；戰鬥判定邏輯全部寫在 turn-cycle 的 post-action 處理，而非 init。

## Handler 流程

### Function 位址

| 角色 | 位址 | 大小 |
|---|---|---|
| Init | `fd2_chapter_13_init @ 0x0003346B` | 17 B（最小 init） |
| End | `fd2_chapter_13_end @ 0x0002389F` | 61 B |
| Post-action | `fd2_chapter_13_post_action @ 0x00020765` | 189 B（最複雜 non-default） |
| BGM (player turn) | `data_fd2_audio_per_chapter_player_turn_bgm_track[12]` |  |
| BGM (enemy turn) | `data_fd2_audio_per_chapter_enemy_turn_bgm_track[12]` |  |

### Init handler

極簡三步：

1. `fd2_init_battle_state_for_chapter`
2. `fd2_display_dialog_scene(page=0)`
3. `fd2_pan_cursor_to_char(0)`

### Dialog page 引用

| 來源 | FDTXT entry | Pages |
|---|---|---|
| Init | 13 | 0 |
| Post-action | 13 | 2, 10 |
| End | 13 | 9 |

### char_id 初始化序列

Init handler 內無 `fd2_init_runtime_char_from_base_growth` 呼叫。

End handler 中呼叫 `fd2_init_runtime_char_from_base_growth(3)` — 哈瓦特。End handler **無條件**呼叫，不檢查 post-action 是否觸發過 char[0x3B]（哈瓦特戰場出場 trigger）；「有沒有出現都會加入」是因為加入邏輯獨立於戰場出場邏輯。

### Cutscene events

無 init／end cutscene event。

### Post-action handler

`fd2_chapter_13_post_action @ 0x20765`（最複雜 non-default handler）：

1. default 判定（敵全死 = 勝、索爾死 = 負）
2. 條件 1：if `chars[0xF..0x1A]`（12 個 NPC = 精靈族）全部死亡 → `fd2_display_dialog_scene(page=10)` + `game_event_flag = 1`（lose）
3. 條件 2：if `data_fd2_battle_turn_counter > 5`（回合計數 > 5）AND `char[0x3B]` 死亡 → `fd2_display_dialog_scene(page=2)` + `game_event_flag = 1`（lose）

對應：chars[0xF..0x1A] 12 個 = 精靈族；條件 2 的 char[0x3B] = 哈瓦特，`data_fd2_battle_turn_counter > 5` = 第 6 回合起，若哈瓦特出場後戰死則播 page 2 dialog 並判負。

### End handler events

`fd2_chapter_13_end @ 0x2389F`：

1. `fd2_display_dialog_scene(page=9)`
2. `fd2_save_runtime_char_to_template`
3. `fd2_init_runtime_char_from_base_growth(3)` — 哈瓦特加入
4. `current_chapter_id += 1`

## FDFIELD event script

FDFIELD entry idx **37**（= chapter_id × 3 + 1, chapter_id = 12），entry size 1951 bytes，party_member_count = 15，char_spawn_count = 70。header layout 見 `resource_info/fdfield.md`。

2 / 16 active turn-event hooks（其餘 14 為 sentinel）：

| turn | phase | event_code | handler 位址 | 語意 |
|---|---|---|---|---|
| 4 | 1 (end_of_player_turn) | 0x05 | `0x00034D68` | thunk → `fd2_spawn_group_1_and_show_dialog_page_1` @0x34BE7（出場群組 1 進場 + 對話第 1 頁） |
| 9 | 0 (enemy_turn_intro) | 0x07 | `0x00034D72` | dialog_with_state |

## 對話

對話文字共 12 pages，取自 FDTXT.DAT entry 13。Init handler 引用 page 0；`fd2_chapter_13_post_action` 引用 page 2（哈瓦特陣亡）與 page 10（精靈族全滅）；End handler 引用 page 9；page 1 由第 4 回合的 FDFIELD turn-event handler 引用。對白內哈瓦特以暱稱「哈瓦那老爹」出現，係遊戲內部變體，transcript 維持原文不改。

### Page 0

```text
[貝克威]
『糟了！
[LINE_ADVANCE]
　我們果然來遲了一步！』
[LINE_ADVANCE]
[珊]
『不要緊，村中的居民好像
[LINE_ADVANCE]
　都已經先撤走了，只剩下一
[LINE_ADVANCE]
　些戰士還在抵擋獸人的攻勢
[PAGE_BREAK]
　‥‥』
[LINE_ADVANCE]
[米亞斯多德]
『好極了，寶箱好像都還安
[LINE_ADVANCE]
　然無恙，不知道
[LINE_ADVANCE]
　「火焰之眼」是否‥‥』
[LINE_ADVANCE]
[亞雷斯]
『你說什麼？』
[LINE_ADVANCE]
[米亞斯多德]
『‥沒事！沒事！
[LINE_ADVANCE]
　我們趕快去幫忙吧！』
[LINE_ADVANCE]
[索爾]
『沒錯！把那些獸人殺個落
[LINE_ADVANCE]
　花流水！我們上吧！』
[END]
```

### Page 1

```text
[哈瓦特]
『我的天啊！
[LINE_ADVANCE]
　這是怎麼一回事？』
[LINE_ADVANCE]
[哈諾]
『老‥老爹！
[LINE_ADVANCE]
　您怎麼來了？』
[LINE_ADVANCE]
[哈瓦特]
『怎麼？我不能來嗎？
[LINE_ADVANCE]
　我只是來看個老朋友而已‥
[LINE_ADVANCE]
　怎麼會變成這樣子？』
[LINE_ADVANCE]
[哈諾]
『獸人大軍來攻，
[LINE_ADVANCE]
　村內的居民好像都逃光了，
[LINE_ADVANCE]
　我們正在迎戰敵軍‥‥』
[LINE_ADVANCE]
[哈瓦特]
『獸人？
[LINE_ADVANCE]
　這些傢伙是活的不耐煩了？
[LINE_ADVANCE]
　我先來給牠們幾斧頭再說！
[PAGE_BREAK]
　小子啊，你也要好好幹！』
[LINE_ADVANCE]
[哈諾]
『是的，老爹！』
[LINE_ADVANCE]
[索爾]
『哈瓦那老爹，歡迎加入！』
[END]
```

### Page 2

```text
[哈瓦特]
『‥啊，我年紀畢竟是老了，
[LINE_ADVANCE]
　不能太逞強‥‥哈諾，
[LINE_ADVANCE]
　以後你要自己照顧自己了，
[PAGE_BREAK]
　老爹‥不行了‥‥』
[END]
```

### Page 3

```text
[精靈]
『啊‥‥』
[END]
```

### Page 4

```text
[精靈]
『你們消滅不了精靈族的‥‥
[LINE_ADVANCE]
　啊‥‥』
[END]
```

### Page 5

```text
[精靈]
『哇啊‥‥』
[END]
```

### Page 6

```text
[精靈]
『啊‥‥』
[END]
```

### Page 7

```text
[精靈]
『哇啊‥‥』
[END]
```

### Page 8

```text
[獸人隊長]
『吼嗚！宰了這些傢伙‥‥』
[END]
```

### Page 9

```text
[精靈]
『你們不是貝克威和珊嗎？
[LINE_ADVANCE]
　還有好久不見的哈瓦那老爹
[LINE_ADVANCE]
　幸好你們帶了幫手來，要不
[PAGE_BREAK]
　然我們真會抵擋不住了。』
[LINE_ADVANCE]
[精靈]
『不過，你們又怎麼會知道
[LINE_ADVANCE]
　獸人大軍前來攻擊呢？』
[LINE_ADVANCE]
[珊]
『湊巧啦！
[LINE_ADVANCE]
　還好這些朋友願意幫忙。
[LINE_ADVANCE]
　城中的居民呢？』
[LINE_ADVANCE]
[精靈]
『我們事先收到警告，
[LINE_ADVANCE]
　居民都連夜撤到安全的地方
[LINE_ADVANCE]
　去了。
[PAGE_BREAK]
　不過聽說獸人大軍還在離哈
[LINE_ADVANCE]
　斯米爾不遠的蘭迪平原駐囤
[LINE_ADVANCE]
　眼前情勢仍然很險惡‥‥』
[LINE_ADVANCE]
[貝克威]
『對了，獸人大軍為何要攻打
[LINE_ADVANCE]
　哈斯米爾？我到現在還是不
[LINE_ADVANCE]
　明白。』
[LINE_ADVANCE]
[精靈]
『這一點我們也不清楚，不過
[LINE_ADVANCE]
　牠們在開戰前曾大聲宣言，
[LINE_ADVANCE]
　要把精靈族殺戮殆盡，為何
[PAGE_BREAK]
　如此我們並不清楚‥‥』
[LINE_ADVANCE]
[索爾]
『還不簡單！獸人大軍現在不
[LINE_ADVANCE]
　是駐囤在那個什麼平原嗎？
[LINE_ADVANCE]
　我們去把他們殺個人仰馬翻
[PAGE_BREAK]
　，再抓幾個來問問不就好了
[LINE_ADVANCE]
　？』
[LINE_ADVANCE]
[亞雷斯]
『典型的索爾作風‥‥不過
[LINE_ADVANCE]
　也不失為一個好方法。』
[LINE_ADVANCE]
[希莉亞]
『是啊，讓那些獸人繼續待在
[LINE_ADVANCE]
　那裡太危險了，先把牠們在
[LINE_ADVANCE]
　野外殲滅，免得牠們又來進
[PAGE_BREAK]
　攻。』
[LINE_ADVANCE]
[悠妮]
『正好老爹也來了，
[LINE_ADVANCE]
　我們的戰力大增，要對付
[LINE_ADVANCE]
　那些獸人相信不是難事。
[PAGE_BREAK]
　老爹，你會和我們一起去吧
[LINE_ADVANCE]
　！』
[LINE_ADVANCE]
[哈瓦特]
『當然！就這幾隻獸人，
[LINE_ADVANCE]
　那能讓我過癮呢！再說，
[LINE_ADVANCE]
　我也想看看這些日子以來，
[PAGE_BREAK]
　小子長進了多少。
[LINE_ADVANCE]
　哈哈哈！』
[LINE_ADVANCE]
[索爾]
『既然如此，那我們稍事休息
[LINE_ADVANCE]
　之後就出發吧！』
[END]
```

### Page 10

```text
[索爾]
『糟糕，精靈們全被消滅了
[LINE_ADVANCE]
　！』
[END]
```

### Page 11

```text
[老人]
『年輕人，你們年紀輕輕就有
[LINE_ADVANCE]
　這種武藝，真是了不起！
[PAGE_BREAK]
　這件重要的寶物絕不能讓它
[LINE_ADVANCE]
　落入獸人的手中，
[LINE_ADVANCE]
　就先拜託你保管了‥‥』
[LINE_ADVANCE]
[索爾]
『好的！這是‥‥』
[LINE_ADVANCE]
[老人]
『你會發現它的功用的，
[LINE_ADVANCE]
　代替我好好的使用它吧！』
[END]
```
