# 第 19 章 — 黑暗中的狙擊

進入黑森林後遭「死亡骷髏」殘部突襲，龍劍士巴拿羅西亞奉聖寇拉斯王之命前來支援。

## 加入角色

| char_id | 角色 | 加入時機 | 條件 |
|---|---|---|---|
| 0x1B | 龍劍士巴拿羅西亞 | 章中 (FDFIELD turn 6 reinforcement) | roster char_id 0x1B（戰場 runtime slot 0x40 = party base 0x10 + FDFIELD spawn record #48）。巴拿羅西亞在第 6 回合以援軍登場後，須再消滅完全部敵人才會加入；若在他登場前就打完所有敵人，巴拿羅西亞不會加入。 |

## 敵人配置

本章敵軍為死亡骷髏傭兵團殘部。FDFIELD entry 55 共 49 個會生成的 spawn 記錄（另有 21 筆 race_id 0xFF 保留記錄不生成）。含初始佈署與各回合援軍波次（波次時序見 §FDFIELD event script）。

| enemy_data | 敵人 | 等級 | 數量 | AI |
|---|---|---|---|---|
| 13 | 狂戰士 | LV11 | ×1 | aggressive_physical |
| 15 | 突擊騎兵 | LV21 | ×6 | aggressive_physical |
| 21 | 狙擊手 | LV9 | ×4 | aggressive_physical |
| 11 | 傭兵 | LV11 | ×14 | aggressive_physical |
| 24 | 巫師 | LV10 | ×6 | hard_skip / aggressive_physical |
| 27 | 大祭師 | LV10 | ×6 | hard_skip / aggressive_physical |
| 32 | 武術家 | LV12 | ×8 | aggressive_physical |
| 30 | 影之忍者 | LV8 | ×3 | item_pickup |

## 寶物

地圖寶物（走上寶物 tile 拾取，來源 FDFIELD tile_pickup 表）：

- 道具：力量藥水 (0xC6)、生命之實 (0x5E)、再生藥 (0xC2)、魔力水晶 (0x5F)
- 金錢：10000、5000

敵人掉落（擊殺帶有掉落的敵人可得）：

- 道具：生命之實 (0x5E)、再生藥 (0xC2)、耐力藥水 (0xC7)、速度藥水 (0xC8)、鑽石 (0xCC)
- 金錢：10000

## 商店

story 章，城鎮主選單提供武器店 / 道具店，另有以隱藏熱鍵（Shift+F9）開啟的神秘商店。品項（chapter_town_metadata entry 18）：

- **武器店**：忍者刀 (0x12)、黃金之戟 (0x1A)、閃電鎚 (0x26)、十字弓 (0x61)、封咒杖 (0x39)、碎岩爪 (0x43)、神祕裝 (0x8B)、血環甲 (0x96)、黑暗之袍 (0xAA)、銀鎧甲 (0x9D)、妖魔鬥服 (0xB0)
- **道具店**：回復劑 (0xC1)、再生藥 (0xC2)、神聖之水 (0xC3)、解毒劑 (0xC4)、退麻藥 (0xC5)
- **神秘商店（Shift+F9）**：神聖之水 (0xC3)、水晶粒 (0xCF)

## 特殊機制

- **失敗條件**：索爾死亡；或巴拿羅西亞 (char[0x40]) 在加入後死亡。後者由 `fd2_chapter_19_post_action` 以 `data_fd2_battle_turn_counter > 6` 作時序 gate（代表巴拿羅西亞已登場），在他尚未出現之前，char[0x40] 戰死不算敗。
- **共用 init handler**：本章 init 走 `fd2_chapter_19_20_21_init_shared`，與第 20、21 章共用，三章開場流程完全相同；這是 30 章中唯一的共用 init 例子。
- **回合事件**：FDFIELD turn-event hooks 在第 4、6、10 回合觸發。第 4、10 回合為 AI setup，第 6 回合觸發巴拿羅西亞的 reinforcement spawn（見 FDFIELD event script）。

## Handler 流程

### Function 位址

| 角色 | 位址 | 大小 |
|---|---|---|
| Init | `fd2_chapter_19_20_21_init_shared @ 0x00033674` | 10 B (與 ch20/21 共用) |
| End | `fd2_chapter_19_end @ 0x00023E39` | 59 B (trivial) |
| Post-action | `fd2_chapter_19_post_action @ 0x00020926` | default + gated lose |
| BGM (player turn) | `data_fd2_audio_per_chapter_player_turn_bgm_track[18]` |  |
| BGM (enemy turn) | `data_fd2_audio_per_chapter_enemy_turn_bgm_track[18]` |  |

### Init handler

Shared minimal init (10 B)：

1. `fd2_init_battle_state_for_chapter`
2. `fd2_display_dialog_scene(page=0)` (取自 ch19 的 FDTXT entry)
3. `fd2_pan_cursor_to_char(0)`

ch19/20/21 三章共用同一 init handler，三章間沒有 init 時序差異，所有差異都在 post-action handler 與 FDFIELD.DAT entry。

### Dialog page 引用

| 來源 | FDTXT entry | Pages |
|---|---|---|
| Init | 19 | 0 |
| End | 19 | 3 |

### char_id 初始化序列

無 init handler 內 char init。巴拿羅西亞由 FDFIELD turn 6 reinforcement spawn 加入。

### Cutscene events

無 init / end cutscene。

### Post-action handler

`fd2_chapter_19_post_action @ 0x20926`：

- default 判定（敵全死 = 勝、索爾死 = 負）。
- **gated lose**：若 `data_fd2_battle_turn_counter > 6` 且 `char[0x40]` 死亡 → game_event_flag = 1。`data_fd2_battle_turn_counter > 6` 對應「巴拿羅西亞已登場之後」的時序 gate；在他尚未出現之前，char[0x40] 戰死不算敗。

### End handler events

`fd2_chapter_19_end @ 0x23E39` (59 B) — trivial：

1. `fd2_save_runtime_char_to_template`
2. `fd2_display_dialog_scene(page=3)`
3. `current_chapter_id += 1`

無 cutscene、無加入。

## FDFIELD event script

FDFIELD entry idx **55**（= chapter_id × 3 + 1，chapter_id = 18），entry size 1951 bytes，party_member_count = 16，char_spawn_count = 70。header layout 見 `resource_info/fdfield.md`。

**3/16 active turn-event hooks**：

| turn | phase | event_code | handler 位址 | 語意 |
|---|---|---|---|---|
| 4 | 2 (new_player_turn_intro) | 0x2C | `0x000350A4` | ai_setup |
| 6 | 1 (end_of_player_turn) | 0x2E | `0x000350CC` | reinforcement_spawner (巴拿羅西亞登場) |
| 10 | 2 (new_player_turn_intro) | 0x2D | `0x000350B9` | ai_setup |

## 對話

對話文字 4 pages 來自 FDTXT.DAT entry 19。page 0 為開場（init handler 引用），page 1、2 為戰鬥中巴拿羅西亞率援軍登場與敵將陣亡的插話，page 3 為戰後對話（end handler 引用）。

### Page 0

```text
[索爾]
『真令人不舒服的森林！這裡
[LINE_ADVANCE]
　是什麼地方？』
[LINE_ADVANCE]
[約拿]
『這是大陸北方山脈之麓的黑
[LINE_ADVANCE]
　森林，由於山脈和濃密的森
[LINE_ADVANCE]
　林阻擋陽光，這一帶看起來
[PAGE_BREAK]
　總是陰森森的，一般旅人都
[LINE_ADVANCE]
　不敢行經此處。』
[LINE_ADVANCE]
[希莉亞]
『過了此地，也就快到死之沼
[LINE_ADVANCE]
　澤了，聽說曾有人在這一帶
[LINE_ADVANCE]
　遭怪物攻擊‥‥』
[LINE_ADVANCE]
[哈瓦特]
『我有不好的預感，大家要多
[LINE_ADVANCE]
　小心！』
[LINE_ADVANCE]
[哈諾]
『哎呀！老爹你說對啦，前面
[LINE_ADVANCE]
　果然有人來了！』
[LINE_ADVANCE]
[狂戰士]
『約拿老頭，上次在你手裡折
[LINE_ADVANCE]
　損了不少弟兄，今天這筆帳
[LINE_ADVANCE]
　要一併討回來！準備受死吧
[PAGE_BREAK]
　！』
[LINE_ADVANCE]
[亞雷斯]
『可惡，又是陰魂不散的死亡
[LINE_ADVANCE]
　骷髏！』
[LINE_ADVANCE]
[索爾]
『不知死活的傢伙，你們的罪
[LINE_ADVANCE]
　業就到此為止了！我今天絕
[LINE_ADVANCE]
　不放過你們！』
[END]
```

### Page 1

```text
[巴拿羅西亞]
『咦！這是惡名昭彰的「死亡
[LINE_ADVANCE]
　骷髏」傭兵團啊！他們竟然
[LINE_ADVANCE]
　在這裡出現，難道果真是有
[PAGE_BREAK]
　人在暗中‥‥』
[LINE_ADVANCE]
[凱拉斯]
『嘿！那可不是巴拿羅西亞閣
[LINE_ADVANCE]
　下嗎？真巧啊！』
[LINE_ADVANCE]
[巴拿羅西亞]
『啊！你是凱拉斯嘛！好一陣
[LINE_ADVANCE]
　子沒碰面了，想不到會在這
[LINE_ADVANCE]
　裡遇見你‥‥』
[LINE_ADVANCE]
[凱拉斯]
『巴拿羅西亞閣下，現在可能
[LINE_ADVANCE]
　不是敘舊的好時候，先讓我
[LINE_ADVANCE]
　們解決了這幫想謀害約拿先
[PAGE_BREAK]
　生的惡徒再說。』
[LINE_ADVANCE]
[巴拿羅西亞]
『約拿先生也在這裡？好極了
[LINE_ADVANCE]
　，這場仗也算上我一份！』
[END]
```

### Page 2

```text
[狂戰士]
『‥為什麼‥為什麼這些小鬼
[LINE_ADVANCE]
　竟然如此厲害‥‥』
[END]
```

### Page 3

```text
[巴拿羅西亞]
『這場仗打的真是漂亮！對於
[LINE_ADVANCE]
　各位的表現，我個人真是非
[LINE_ADVANCE]
　常佩服。』
[LINE_ADVANCE]
[凱拉斯]
『巴拿羅西亞閣下，陛下不是
[LINE_ADVANCE]
　和您在一起的嗎？』
[LINE_ADVANCE]
[巴拿羅西亞]
『啊，我早該想到的，原來你
[LINE_ADVANCE]
　是聖寇拉斯的部下‥‥』
[LINE_ADVANCE]
[凱拉斯]
『是的，我們在行經死亡沼澤
[LINE_ADVANCE]
　的途中發現「死亡骷髏」在
[LINE_ADVANCE]
　此出沒，陛下擔心他們的目
[PAGE_BREAK]
　標可能是你們，所以命令我
[LINE_ADVANCE]
　先來查看一番。』
[LINE_ADVANCE]
[約拿]
『原來如此‥‥那他往哪裡去
[LINE_ADVANCE]
　了？』
[LINE_ADVANCE]
[巴拿羅西亞]
『陛下說他已經發現了一些蛛
[LINE_ADVANCE]
　絲馬跡，要趕往西方高塔一
[LINE_ADVANCE]
　趟，我想現在應該還在路上
[PAGE_BREAK]
　吧。』
[LINE_ADVANCE]
[貝克威]
『西方高塔‥‥那不就是「聖
[LINE_ADVANCE]
　靈之塔」嗎？那裡是我們精
[LINE_ADVANCE]
　靈族的發源聖地，想不到敵
[PAGE_BREAK]
　人也看上了那裡，不知道他
[LINE_ADVANCE]
　們有何意圖？』
[LINE_ADVANCE]
[約拿]
『總之，我們要儘快和聖寇拉
[LINE_ADVANCE]
　斯會合，看來他已發現了重
[LINE_ADVANCE]
　要的線索，往後的幾天可能
[PAGE_BREAK]
　得趕一下路，大家忍耐一點
[LINE_ADVANCE]
　。』
[LINE_ADVANCE]
[索爾]
『這有什麼問題！倒是約拿先
[LINE_ADVANCE]
　生您年事已大，可不要太勉
[LINE_ADVANCE]
　強喔！』
[LINE_ADVANCE]
[約拿]
『呵呵‥索爾，謝謝你的關心
[LINE_ADVANCE]
　，我會注意的。我們這就上
[LINE_ADVANCE]
　路吧！』
[END]
```
