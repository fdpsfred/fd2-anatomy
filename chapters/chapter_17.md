# 第 17 章 — 血與冰之刃

冰島決戰冰魔神，並結識龍人族劍士凱拉斯加入隊伍；本章劇情依蜜蒂是否已入隊而分歧。若上一章未招募蜜蒂，她仍會以友軍 NPC 形式出戰，戰後告別離開。

## 加入角色

| char_id | 角色 | 加入時機 | 條件 |
|---|---|---|---|
| 16 (0x10) | 龍劍士凱拉斯 | 章末 | 無條件 |

註：若上一章未招募蜜蒂，本章蜜蒂仍會以友軍 NPC (char[0x34]) 出戰，但戰鬥結束後告別離開。

## 敵人配置

本章 FDFIELD entry 49 共 46 個會生成的 spawn 記錄（另有 14 筆 race_id 0xFF 保留記錄不生成）。含初始佈署與各回合援軍波次（波次時序見 §FDFIELD event script）。

| enemy_data | 敵人 | 等級 | 數量 | AI |
|---|---|---|---|---|
| 55 | 水魔神 | LV10 | ×1 | aggressive_physical |
| 17 | 黑暗騎士 | LV10 | ×3 | aggressive_physical |
| 12 | 黑暗戰士 | LV9 | ×15 | aggressive_physical / defensive_kiter |
| 23 | 黑暗法師 | LV9 | ×7 | aggressive_physical |
| 35 | 獸人隊長 | LV21 | ×10 | default_attacker |

單隻的 LV10 水魔神 (55) 為本章 boss，即劇情中的冰魔神。

友軍 NPC（team 1，戰場自走）：

| enemy_data | 單位 | 等級 | 數量 |
|---|---|---|---|
| 0 | 士兵 | LV25 | ×8 |
| char 0x10 | 凱拉斯 | LV3 | ×1 |

凱拉斯為被囚的龍人族劍士，戰場上以友軍 NPC 出現、章末入隊。若上一章未招募蜜蒂，她另以友軍 NPC (char[0x34]) 出戰（見 §特殊機制）。

## 寶物

地圖寶物（走上寶物 tile 拾取，來源 FDFIELD tile_pickup 表）：

- 道具：神聖之水 (0xC3)、控制中樞 (0xD0)、鑽石 (0xCC)、護手刀 (0x11)、神聖之水 (0xC3)、力量藥水 (0xC6)、生命之實 (0x5E)、再生藥 (0xC2)、風精之羽 (0x60)、心眼之書 (0x5C)
- 金錢：10000、10000

敵人掉落（擊殺帶有掉落的敵人可得）：

- 道具：再生藥 (0xC2)、神聖之水 (0xC3)、藍寶石 (0xCB)
- 金錢：18000

## 商店

story 章，城鎮主選單提供武器店 / 道具店，另有以隱藏熱鍵（Ctrl+F7）開啟的神秘商店。品項（chapter_town_metadata entry 16）：

- **武器店**：忍者刀 (0x12)、黃金之戟 (0x1A)、閃電鎚 (0x26)、狙擊弓 (0x31)、魔法杖 (0x38)、毒爪 (0x41)、潛行服 (0x8A)、魔法鱗甲 (0x95)、霧之袍 (0xA9)、鎧甲 (0x9C)、武者鎧甲 (0xAF)
- **道具店**：回復劑 (0xC1)、再生藥 (0xC2)、解毒劑 (0xC4)、退麻藥 (0xC5)
- **神秘商店（Ctrl+F7）**：力之杖 (0x3A)、水晶粒 (0xCF)

## 特殊機制

- **蜜蒂條件式出戰**：init handler 以 `fd2_check_party_has_char_id(0x12)` 檢查隊伍是否已含蜜蒂 (char_id 0x12)。若無，呼叫 `fd2_place_spawn_group_and_dump_tmp(1)` 讓出場群組 1 進場，使她以 NPC (char[0x34]) 形式出戰。
- **失敗條件**：索爾死亡（default lose）。若蜜蒂未在上一章招募成功，`fd2_chapter_17_post_action` 增加一條 lose 判定：NPC 蜜蒂 (char[0x34]) 死亡也算敗。
- **章末告別分支**：end handler 依 `fd2_check_party_has_char_id(0x12)` 分歧。若蜜蒂未入隊，走 page 7 + cutscene 0x32/0x33（蜜蒂告別）路徑；若蜜蒂已入隊，走 page 5（無告別）+ cutscene 0x34。兩路徑合流後（先觸發各自 event_id：無蜜蒂 0x33 / 有蜜蒂 0x34）共播 page 6 + cutscene 0x35 + page 8，並讓凱拉斯 (char_id 0x10) 加入。

## Handler 流程

### Function 位址

| 角色 | 位址 | 大小 |
|---|---|---|
| Init | `fd2_chapter_17_init @ 0x000335AA` | 48 B |
| End | `fd2_chapter_17_end @ 0x00023B5F` | 374 B |
| Post-action | `fd2_chapter_17_post_action @ 0x00020872` | default + 條件 lose |
| BGM (player turn) | `data_fd2_audio_per_chapter_player_turn_bgm_track[16]` |  |
| BGM (enemy turn) | `data_fd2_audio_per_chapter_enemy_turn_bgm_track[16]` |  |

### Init handler

Conditional：依隊上是否有蜜蒂 (char_id 0x12) 而分支載入其肖像。

```c
fd2_init_battle_state_for_chapter
iVar3 = fd2_check_party_has_char_id(0x12)   // 蜜蒂?
if (iVar3 == 0) {
    fd2_place_spawn_group_and_dump_tmp(1)   // 隊伍無蜜蒂 → 出場群組 1 進場 (她以 NPC 出戰)
}
fd2_display_dialog_scene(page=0)
fd2_pan_cursor_to_char(0)
```

### Dialog page 引用

| 來源 | FDTXT entry | Pages |
|---|---|---|
| Init | 17 | 0 |
| End (無蜜蒂) | 17 | 7 (告別) → 6 → 8 |
| End (有蜜蒂) | 17 | 5 → 6 → 8 |

### char_id 初始化序列

無 init handler 內 char init。凱拉斯 (char_id 0x10 = 16) 由 end handler 加入。

### Cutscene events

- Init：無
- End：`0x32`（僅無蜜蒂分支）, `0x33`（僅無蜜蒂分支）, `0x34`（僅有蜜蒂分支）, `0x35`（always）

### Post-action handler

`fd2_chapter_17_post_action @ 0x20872`：

- default
- 額外 lose：if `fd2_check_party_has_char_id(0x12) == 0`（蜜蒂未在隊伍）**AND** `char[0x34]` 死亡 → `fd2_display_dialog_scene(page=2)` + lose

`char[0x34]` = 蜜蒂 NPC slot — 蜜蒂上一章未招募時以 NPC 形式出戰，此 NPC 戰死即敗。

### End handler events

`fd2_chapter_17_end @ 0x23B5F` (374 B)：

1. 從 scene tables 讀位置
2. `fd2_save_runtime_char_to_template`
3. **Conditional**：`fd2_check_party_has_char_id(0x12)`
   - 若 **無蜜蒂** → `fd2_setup_chars_and_camera_for_intro(...,0,0xF,0x34,0x17,0x17,2,0x11,0x11)` + `fd2_display_dialog_scene(page=7)` + `fd2_cutscene_event_trigger(0x32)` + pan + `fd2_place_spawn_group_and_dump_tmp(3)` + `event_id = 0x33`（蜜蒂告別；於合流時觸發）
   - 若 **有蜜蒂** → `fd2_display_dialog_scene(page=5)` + pan + `fd2_place_spawn_group_and_dump_tmp(3)` + `event_id = 0x34`
4. （兩路徑合流）`fd2_cutscene_event_trigger(event_id)`（無蜜蒂 0x33 / 有蜜蒂 0x34）+ `fd2_display_dialog_scene(page=6)` + `fd2_cutscene_event_trigger(0x35)` + `fd2_display_dialog_scene(page=8)`
5. `fd2_init_runtime_char_from_base_growth(0x10=16)` — 凱拉斯加入
6. `current_chapter_id += 1`

## FDFIELD event script

FDFIELD entry idx **49**（= chapter_id × 3 + 1, chapter_id=16），entry size 1691 bytes；`party_member_count` = 16、`char_spawn_count` = 60。header layout 見 `resource_info/fdfield.md`。

**1/16 active turn-event hooks**：

| turn | phase | event_code | handler 位址 | 語意 |
|---|---|---|---|---|
| 4 | 1 (end_of_player_turn) | 0x28 | `0x00034FCB` | dialog_with_state |

## 對話

對話文字 9 頁（page 0-8）來自 FDTXT.DAT entry 17。page 0 為 init handler 開場對話；戰鬥結束後 end handler 依蜜蒂是否在隊伍分支引用（有蜜蒂走 page 5，無蜜蒂走 page 7 含告別），兩路徑合流後共播 page 6 與 page 8；post-action 若 NPC 蜜蒂戰死則顯示 page 2。

### Page 0

```text
[蜜蒂]
『我所料果然不差，瞧，一大
[LINE_ADVANCE]
　堆敵人集結在這小小的冰島
[LINE_ADVANCE]
　上，一定有什麼圖謀‥‥』
[LINE_ADVANCE]
[哈瓦特]
『讓我看看‥哎呀！有獸人
[LINE_ADVANCE]
　黑暗戰士和沒見過的傢伙呢
[LINE_ADVANCE]
　聲勢似乎頗為浩大的樣子！
[PAGE_BREAK]
　』
[LINE_ADVANCE]
[亞雷斯]
『密蒂前輩，我們‥我們現在
[LINE_ADVANCE]
　該怎麼辦呢？』
[LINE_ADVANCE]
[索爾]
『那還用說！把他們全宰了，
[LINE_ADVANCE]
　事情就可以告一段落了！』
[LINE_ADVANCE]
[蜜蒂]
『這樣嗎？我也同意索爾的看
[LINE_ADVANCE]
　法‥總勝於站在這裡發呆吧
[LINE_ADVANCE]
　！』
[LINE_ADVANCE]
[亞雷斯]
『是啊！我們千里迢迢的趕來
[LINE_ADVANCE]
　這裡，不就是要把事情弄清
[LINE_ADVANCE]
　楚嗎？』
[LINE_ADVANCE]
[哈諾]
『小心！敵人已經注意到我們
[LINE_ADVANCE]
　了！』
[LINE_ADVANCE]
[水魔神]
『劍聖密蒂嗎？妳總算來了，
[LINE_ADVANCE]
　我知道這幾天來妳一直在調
[LINE_ADVANCE]
　查此地的事‥唔，看來妳還
[PAGE_BREAK]
　帶了不少陪葬的傢伙，這一
[LINE_ADVANCE]
　來這冰島上可有得熱鬧了‥
[LINE_ADVANCE]
　‥』
[LINE_ADVANCE]
[貝克威]
『密蒂前輩，這奇怪的傢伙就
[LINE_ADVANCE]
　是事件的元兇首惡嗎？』
[LINE_ADVANCE]
[蜜蒂]
『我想應該是。別小看他這奇
[LINE_ADVANCE]
　形怪狀的模樣，我感覺得到
[LINE_ADVANCE]
　他身上有強大的魔力‥‥總
[PAGE_BREAK]
　之，這是個棘手的強敵，索
[LINE_ADVANCE]
　爾你要特別小心！』
[LINE_ADVANCE]
[索爾]
『哼，我才不怕這傢伙呢！
[LINE_ADVANCE]
　大家上啊！』
[LINE_ADVANCE]
[水魔神]
『真沒格調的傢伙，本來還想
[LINE_ADVANCE]
　和你們聊聊的，只好早點送
[LINE_ADVANCE]
　你們下地獄了‥給我殺個片
[PAGE_BREAK]
　甲不留！』
[END]
```

### Page 1

```text
[士兵]
『密蒂閣下，我們沒有來遲吧
[LINE_ADVANCE]
　！』
[LINE_ADVANCE]
[蜜蒂]
『各位來的正好！敵人兵力強
[LINE_ADVANCE]
　大，請各位盡力作戰，我們
[LINE_ADVANCE]
　務必取得勝利！』
[LINE_ADVANCE]
[士兵]
『是！我們一定不會讓閣下您
[LINE_ADVANCE]
　失望的！』
[END]
```

### Page 2

```text
[蜜蒂]
『啊‥黑暗的力量果真強大，
[LINE_ADVANCE]
　我的修練還是不夠‥剩下的
[LINE_ADVANCE]
　只好拜託你們了‥‥』
[END]
```

### Page 3

```text
[水魔神]
『為什麼‥為什麼這些下賤的
[LINE_ADVANCE]
　人類居然能打倒我？‥‥
[LINE_ADVANCE]
　主人，救救我‥‥』
[END]
```

### Page 4

```text
[米亞斯多德]
『咦！這可不是‥「冰之眼」
[LINE_ADVANCE]
　寶石？原來是在冰魔神的
[LINE_ADVANCE]
　身上‥‥』
[LINE_ADVANCE]
[蜜蒂]
『你也知道「魔眼寶石」的事
[LINE_ADVANCE]
　？』
[LINE_ADVANCE]
[米亞斯多德]
『嗯，自從我知道某個古老的
[LINE_ADVANCE]
　傳說以來，就一直在追尋
[LINE_ADVANCE]
　其中的秘密。但為什麼這
[PAGE_BREAK]
　些傢伙會擁有其中之一？
[LINE_ADVANCE]
　‥‥』
[LINE_ADVANCE]
[蜜蒂]
『我們也正在調查這一點，目
[LINE_ADVANCE]
　前唯一可以肯定的是，這
[LINE_ADVANCE]
　絕對不會是什麼好事‥嗯
[PAGE_BREAK]
　這件事還是等打完仗再來
[LINE_ADVANCE]
　談好了‥‥』
[LINE_ADVANCE]
[米亞斯多德]
『也好，反正這場仗已是勝利
[LINE_ADVANCE]
　在望了！』
[END]
```

### Page 5

```text
[蜜蒂]
『原來我們打倒的傢伙叫做冰
[LINE_ADVANCE]
　魔神，看來和你們上次救出
[LINE_ADVANCE]
　國王時遇到的地魔神是一夥
[PAGE_BREAK]
　的。他們真正的目的究竟為
[LINE_ADVANCE]
　何，現在仍然是一個謎，看
[LINE_ADVANCE]
　來我們還有好長一段路要走
[PAGE_BREAK]
　‥‥各位可願意和我繼續一
[LINE_ADVANCE]
　起追索這批邪惡之徒？』
[LINE_ADVANCE]
[索爾]
『可是‥我們原先是要找到賢
[LINE_ADVANCE]
　者約拿，請他醫治悠妮小姐
[LINE_ADVANCE]
　的失憶症的‥‥』
[LINE_ADVANCE]
[蜜蒂]
『約拿？他就是這次調查行動
[LINE_ADVANCE]
　的發起人啊！他以各種方法
[LINE_ADVANCE]
　召集了馬拉大陸各地的勇士
[PAGE_BREAK]
　能人，一起向這個未知的陰
[LINE_ADVANCE]
　謀和其計畫者挑戰，難道你
[LINE_ADVANCE]
　們不知道此事？』
[LINE_ADVANCE]
[索菲亞]
『約拿確是有請我前往北方的
[LINE_ADVANCE]
　黑森林與他會合，但他並沒
[LINE_ADVANCE]
　有說明原因‥‥現在我總算
[PAGE_BREAK]
　明白了！』
[END]
```

### Page 6

```text
[凱拉斯]
『小伙子們！是你們一行打敗
[LINE_ADVANCE]
　冰魔神的嗎？』
[END]
```

### Page 7

```text
[蜜蒂]
『原來我們打倒的傢伙叫做冰
[LINE_ADVANCE]
　魔神，看來和你們上次救出
[LINE_ADVANCE]
　國王時遇到的地魔神是一夥
[PAGE_BREAK]
　的。他們真正的目的究竟為
[LINE_ADVANCE]
　何，現在仍然是一個謎‥』
[LINE_ADVANCE]
[塞可邦勒]
『密蒂閣下，那您往後有什麼
[LINE_ADVANCE]
　打算？』
[LINE_ADVANCE]
[蜜蒂]
『繼續追查敵人的底細。此行
[LINE_ADVANCE]
　有多麼危險，你們現在應該
[LINE_ADVANCE]
　很清楚了，如果愛惜性命的
[PAGE_BREAK]
　話，就到此為止比較好。
[LINE_ADVANCE]
　賽可邦德，他們就交給你了
[LINE_ADVANCE]
　時間緊迫，我得先走一步
[PAGE_BREAK]
　‥‥』
[END]
```

### Page 8

```text
[索爾]
『這還需要懷疑嗎？對了，你
[LINE_ADVANCE]
　是從哪裡跑出來的？和冰魔
[LINE_ADVANCE]
　神是一夥的嗎？』
[LINE_ADVANCE]
[凱拉斯]
『別誤會，我是龍人族的劍士
[LINE_ADVANCE]
　凱拉斯，奉命前來冰島調查
[LINE_ADVANCE]
　時不小心中了這些雜碎的奸
[PAGE_BREAK]
　計，一直被關在地下的冰穴
[LINE_ADVANCE]
　中；不久前我才設法掙脫繩
[LINE_ADVANCE]
　結跑出來。』
[LINE_ADVANCE]
[亞雷斯]
『冰魔神和其部下確實已被我
[LINE_ADVANCE]
　們打倒了，我想你可以放心
[LINE_ADVANCE]
　了。』
[LINE_ADVANCE]
[凱拉斯]
『這樣嗎？能夠打倒冰魔神，
[LINE_ADVANCE]
　真是一件了不起的成就‥‥
[LINE_ADVANCE]
　不過你們為何要與他們作對
[PAGE_BREAK]
　呢？』
[LINE_ADVANCE]
[索爾]
『這哪需要理由！那些傢伙在
[LINE_ADVANCE]
　大陸各地胡作非為，我們的
[LINE_ADVANCE]
　目的雖然是尋找賢者約拿，
[PAGE_BREAK]
　但是看到他們的種種惡行，
[LINE_ADVANCE]
　怎麼可以置之不理？』
[LINE_ADVANCE]
[亞雷斯]
『我們一路上與敵人交戰，不
[LINE_ADVANCE]
　但因此交了不少朋友，戰技
[LINE_ADVANCE]
　也大為提昇，而約拿恰巧也
[PAGE_BREAK]
　在調查此事，我們的方向正
[LINE_ADVANCE]
　好與他不謀而合。』
[LINE_ADVANCE]
[凱拉斯]
『原來如此‥我族之王聖寇拉
[LINE_ADVANCE]
　斯也受到約拿之邀出面調查
[LINE_ADVANCE]
　此事，因此他與我分頭前往
[PAGE_BREAK]
　冰島和西方的沙漠，想查明
[LINE_ADVANCE]
　敵人的底細，結果我沒料到
[LINE_ADVANCE]
　敵人大軍聚集於此，一下子
[PAGE_BREAK]
　就被抓了‥』
[LINE_ADVANCE]
[米亞斯多德]
『聖寇拉斯陛下竟然也親自出
[LINE_ADVANCE]
　馬了，看來事態一定非同小
[LINE_ADVANCE]
　可。』
[LINE_ADVANCE]
[凱拉斯]
『是啊！只是我有負陛下使命
[LINE_ADVANCE]
　被關了這麼多天，約定的日
[LINE_ADVANCE]
　期早過了，也不知道接下來
[PAGE_BREAK]
　該怎麼辦‥‥』
[LINE_ADVANCE]
[米亞斯多德]
『那你乾脆加入我們一行好了
[LINE_ADVANCE]
　反正陛下遲早也會和賢者約
[LINE_ADVANCE]
　拿會合，和我們一起去找約
[PAGE_BREAK]
　拿，不是也一樣可以找到陛
[LINE_ADVANCE]
　下嗎？』
[LINE_ADVANCE]
[凱拉斯]
『你說的有理，不過不知道這
[LINE_ADVANCE]
　些朋友們‥‥』
[LINE_ADVANCE]
[亞雷斯]
『龍人戰士是尊貴的武士，既
[LINE_ADVANCE]
　然目的一致，我們當然歡迎
[LINE_ADVANCE]
　你加入！』
[LINE_ADVANCE]
[索爾]
『是啊！被抓並不可恥，這筆
[LINE_ADVANCE]
　帳以後再和敵人清算就好了
[LINE_ADVANCE]
　。』
[LINE_ADVANCE]
[凱拉斯]
『多謝各位！劍士凱拉斯，以
[LINE_ADVANCE]
　後請多多指教。』
[LINE_ADVANCE]
[索爾]
『好極了，又多了一個新伙伴
[LINE_ADVANCE]
　不過，我可不想繼續待在這
[LINE_ADVANCE]
　個光禿禿的冰島上，索菲亞
[PAGE_BREAK]
　我們下一步該怎麼走？』
[LINE_ADVANCE]
[索菲亞]
『應該是再往北經過山道，前
[LINE_ADVANCE]
　往史威特平原‥‥』
[LINE_ADVANCE]
[哈瓦特]
『那是條滿偏僻的山道，知道
[LINE_ADVANCE]
　的人不多，想必往後的旅程
[LINE_ADVANCE]
　應該會比較平靜了。
[PAGE_BREAK]
　哈哈哈！』
[LINE_ADVANCE]
[索爾]
『但願如此。我們這就上路吧
[LINE_ADVANCE]
　！』
[END]
```
