# 第 11 章 — 幻之森林

精靈族歷代長老藏寶之地「迷霧森林」的千年結界因天地異變失效，獸人趁機前來搶奪寶物。貝克威童年舊識、大法師穆勒的高徒魔法師珊在此現身，戰後加入隊伍。

## 加入角色

| char_id | 角色 | 加入時機 | 條件 |
|---|---|---|---|
| 14 (0xE) | 珊 | 章末 | End handler 加入 |

## 敵人配置

本章 FDFIELD entry 31 共 26 個會生成的 spawn 記錄（另有 14 筆 race_id 0xFF 保留記錄不生成）。含初始佈署與各回合援軍波次（波次時序見 §FDFIELD event script）。

| enemy_data | 敵人 | 等級 | 數量 | AI |
|---|---|---|---|---|
| 34 | 獸人 | LV14 | ×20 | item_pickup |
| 35 | 獸人隊長 | LV14 | ×5 | item_pickup |

友軍 NPC（team 1，戰場自走）：

| enemy_data | 單位 | 等級 | 數量 |
|---|---|---|---|
| char 0x0E | 珊 | LV15 | ×1 |

珊（char 0x0E）以友軍身分自走跟隨貝克威，戰後加入隊伍（見 §加入角色 / §特殊機制）。

## 寶物

地圖寶物（走上寶物 tile 拾取，來源 FDFIELD tile_pickup 表）：

- 道具：星之眼 (0xD2)、飛龍卵 (0xCD)、精靈弓 (0x30)、金鋼手臂 (0x49)、突擊裝甲 (0xB3)、力量藥水 (0xC6)、藍寶石 (0xCB)、聖之槍 (0x1E)
- 金錢：15000、10000、5000、3000

## 商店

story 章，城鎮主選單提供武器店 / 道具店，另有以隱藏熱鍵（Ctrl+F1）開啟的神秘商店。品項（chapter_town_metadata entry 10）：

- **武器店**：黑暗劍 (0x04)、斬馬刀 (0x18)、巨斧 (0x24)、槤枷 (0x37)、皇帝指環 (0x40)、盜賊之衣 (0x88)、連環鋼甲 (0x93)、武鬥裝 (0xAD)
- **道具店**：草藥 (0xC0)、回復劑 (0xC1)
- **神秘商店（Ctrl+F1）**：再生藥 (0xC2)、魔法水 (0xCE)

## 特殊機制

- **珊跟隨貝克威（NPC follow AI）**：攻略「珊會跟著貝克威走」屬 NPC follow AI behavior（珊 char 0x0E 的 char_spawn record[0] ai_class = 3 = targeted_approach，令其接近/跟隨貝克威），由戰鬥 AI 分派，不在 post-action handler 內處理。
- **勝負條件**：走 default 判定 `fd2_check_battle_end_default_handler` — 全敵死 = 勝、索爾（char_id 0）死 = 負。

## Handler 流程

### Function 位址

| 角色 | 位址 | 大小 |
|---|---|---|
| Init | `fd2_chapter_11_init @ 0x00033367` | 142 B |
| End | `fd2_chapter_11_end @ 0x00023790` | 69 B |
| Post-action | `fd2_check_battle_end_default_handler @ 0x000205B4` | (default) |
| BGM (player turn) | `data_fd2_audio_per_chapter_player_turn_bgm_track[10]` |  |
| BGM (enemy turn) | `data_fd2_audio_per_chapter_enemy_turn_bgm_track[10]` |  |

### Init handler

1. `fd2_init_battle_state_for_chapter`
2. `fd2_display_dialog_scene(page=0)`
3. `fd2_pan_cursor_and_window(10, 7)` + `fd2_place_spawn_group_and_dump_tmp(1)`
4. `fd2_cutscene_event_trigger(0x26)` + `fd2_display_dialog_scene(page=1)`
5. `fd2_cutscene_event_trigger(0x27)` + `fd2_display_dialog_scene(page=2)`
6. `fd2_clear_all_chars_facing` + `fd2_pan_cursor_to_char(0)`

### Dialog page 引用

| 來源 | FDTXT entry | Pages |
|---|---|---|
| Init | 11 | 0, 1, 2 |
| End | 11 | 3 |

### char_id 初始化序列

Init handler 內無 `fd2_init_runtime_char_from_base_growth` 呼叫。

End handler 中：
- `fd2_init_runtime_char_from_base_growth(0xE = 14)` — 珊

### Cutscene events

`0x26, 0x27`（init）。End 無 cutscene event。

### Post-action handler

`data_fd2_chapter_post_action_handler_table[10]` 指向 `fd2_check_battle_end_default_handler` — 全敵死 = win，索爾（char_id 0）死 = lose。珊跟隨貝克威為戰鬥 AI 行為（見「特殊機制」），不在此 handler。

### End handler events

`fd2_chapter_11_end @ 0x23790`：

1. `fd2_display_dialog_scene(page=3)`
2. `fd2_save_runtime_char_to_template`
3. `fd2_init_runtime_char_from_base_growth(0xE = 14)` — 珊加入
4. `current_chapter_id += 1`

## FDFIELD event script

FDFIELD entry idx **31**（= chapter_id × 3 + 1, chapter_id = 10），entry size 1171 bytes，party_member_count = 13，char_spawn_count = 40。header layout 見 `resource_info/fdfield.md`。

**No active turn-event hooks** — 全 16 個 turn-event slot 皆為 sentinel `(turn = 0xFF, event_code = 0xFF, phase = 0)`。本章 turn-based events 完全靜態，由 init handler / post-action handler / FDFIELD char spawn records 處理。

## 對話

對話文字 4 pages 來自 FDTXT.DAT entry 11。Init handler 引用 page 0/1/2，End handler 引用 page 3。

### Page 0

```text
[貝克威]
『索菲亞，妳確定約拿是往
[LINE_ADVANCE]
　這裡走的嗎？』
[LINE_ADVANCE]
[索菲亞]
『他說他會一路往北，經由
[LINE_ADVANCE]
　冰海的冰原到黑森林去，
[LINE_ADVANCE]
　走這段行程的話，我想這條
[PAGE_BREAK]
　路應該不會錯‥』
[LINE_ADVANCE]
[哈諾]
『不知怎的，
[LINE_ADVANCE]
　我總覺得氣氛不大對‥
[LINE_ADVANCE]
　會不會是走錯路了？』
[LINE_ADVANCE]
[索菲亞]
『嗯‥這附近的景色看起來
[LINE_ADVANCE]
　是頗為陌生。早知道不該抄
[LINE_ADVANCE]
　近路的‥‥』
[LINE_ADVANCE]
[洛娜]
『小心！附近有人！』
[LINE_ADVANCE]
[獸人隊長]
『吼嗚！
[LINE_ADVANCE]
　‥我看到前面有人類！
[LINE_ADVANCE]
　怎麼辦？』
[LINE_ADVANCE]
[獸人隊長]
『呼‥知道這裡有寶物的應
[LINE_ADVANCE]
　該只有我們啊！』
[LINE_ADVANCE]
[獸人]
『吼‥管他的，
[LINE_ADVANCE]
　妨礙我們的都得死！』
[LINE_ADVANCE]
[獸人]
『對！先宰了他們再說！』
[LINE_ADVANCE]
[貝克威]
『麻煩了，這種獸人低智商
[LINE_ADVANCE]
　又不講理，我們準備應戰吧
[LINE_ADVANCE]
　！』
[LINE_ADVANCE]
[亞雷斯]
『不過，他們提到的寶物是
[LINE_ADVANCE]
　什麼？』
[LINE_ADVANCE]
[貝克威]
『不知道。此地應該離艾爾
[LINE_ADVANCE]
　夫森林不遠，可是這裡的景
[LINE_ADVANCE]
　色我卻從未看過‥‥』
[END]
```

### Page 1

```text
[珊]
『咦？你不是貝克威嗎？
[LINE_ADVANCE]
　你怎麼會跑到這裡來了？』
[END]
```

### Page 2

```text
[貝克威]
『妳是以前住在我家隔壁的
[LINE_ADVANCE]
　珊嘛！好久不見啦，聽說妳
[LINE_ADVANCE]
　後來跟著大法師穆勒學法術
[PAGE_BREAK]
　去了‥對了，妳在這裡幹什
[LINE_ADVANCE]
　麼？』
[LINE_ADVANCE]
[珊]
『這裡就是我們精靈族歷代
[LINE_ADVANCE]
　長老的藏寶之處，以前叫做
[LINE_ADVANCE]
　「迷霧森林」的地方‥』
[LINE_ADVANCE]
[貝克威]
『對，我想起來了‥這裡一
[LINE_ADVANCE]
　向有大霧籠罩，我們從小就
[LINE_ADVANCE]
　被告誡不準接近‥‥這又怎
[PAGE_BREAK]
　麼了？』
[LINE_ADVANCE]
[珊]
『最近天地異變，千年來保
[LINE_ADVANCE]
　護此地的結界不知怎的失效
[LINE_ADVANCE]
　了，這些獸人得知此地有寶
[PAGE_BREAK]
　物，就伺機前來搶奪。』
[LINE_ADVANCE]
[貝克威]
『有這種事！』
[LINE_ADVANCE]
[獸人隊長]
『吼‥‥原來這些人都是妳
[LINE_ADVANCE]
　帶來的！都給我一起殺了
[LINE_ADVANCE]
　！』
[LINE_ADVANCE]
[珊]
『貝克威，和我一起保護這
[LINE_ADVANCE]
　些寶物吧！至少不要讓它們
[LINE_ADVANCE]
　落入獸人的手中‥‥』
[LINE_ADVANCE]
[貝克威]
『可是我們還要趕路‥‥』
[LINE_ADVANCE]
[索爾]
『沒關係，趁此機會活動活
[LINE_ADVANCE]
　動筋骨，也沒什麼不好啊！
[LINE_ADVANCE]
　』
[LINE_ADVANCE]
[貝克威]
『謝了，索爾！珊，妳要多
[LINE_ADVANCE]
　小心點！』
[LINE_ADVANCE]
[珊]
『不要緊，我躲在你後面就
[LINE_ADVANCE]
　可以了，我知道你會保護我
[LINE_ADVANCE]
　的！』
[LINE_ADVANCE]
[貝克威]
『說不過妳‥‥好，
[LINE_ADVANCE]
　大家上吧！』
[END]
```

### Page 3

```text
[珊]
『有賴各位的幫助，終於把
[LINE_ADVANCE]
　這些獸人驅離此地‥‥
[LINE_ADVANCE]
　我代表精靈族謝謝各位。』
[LINE_ADVANCE]
[亞雷斯]
『小事一樁！
[LINE_ADVANCE]
　對了，貝克威先生，
[LINE_ADVANCE]
　你難得遇見一個童年舊友，
[PAGE_BREAK]
　不留下來和她‥‥
[LINE_ADVANCE]
　好好聚聚嗎？』
[LINE_ADVANCE]
[貝克威]
『約拿囑咐的事情非常緊急
[LINE_ADVANCE]
　雖然這愛爾夫森林是我的家
[LINE_ADVANCE]
　鄉，我想我沒時間在此停留
[PAGE_BREAK]
　‥』
[LINE_ADVANCE]
[珊]
『非常緊急的事？
[LINE_ADVANCE]
　快告訴我！
[LINE_ADVANCE]
　一定很有趣吧！』
[LINE_ADVANCE]
[貝克威]
『珊！這是很正經的事，
[LINE_ADVANCE]
　可不是小孩時代的玩意‥』
[LINE_ADVANCE]
[珊]
『什麼！你以為我在開玩笑！
[LINE_ADVANCE]
　好，我就和你一起去一趟，
[LINE_ADVANCE]
　看看到底是什麼大事！』
[LINE_ADVANCE]
[貝克威]
『別亂來！
[LINE_ADVANCE]
　這趟旅程相當危險，
[LINE_ADVANCE]
　妳還是乖乖待在這裡‥』
[LINE_ADVANCE]
[珊]
『既然旅程危險，我就不會擔
[LINE_ADVANCE]
　心你嗎？至少我也是大法師
[LINE_ADVANCE]
　穆勒的高徒耶！』
[LINE_ADVANCE]
[貝克威]
『唉！說不過妳‥‥反正妳在
[LINE_ADVANCE]
　家鄉八成也一樣不安分，
[LINE_ADVANCE]
　就跟著我去好啦！』
[LINE_ADVANCE]
[珊]
『太棒了，謝謝你！
[LINE_ADVANCE]
　我叫做珊，
[LINE_ADVANCE]
　請大家以後多多指教！』
[LINE_ADVANCE]
[索爾]
『歡迎加入！那麼，
[LINE_ADVANCE]
　現在請妳當嚮導帶我們走過
[LINE_ADVANCE]
　這片森林吧！』
[LINE_ADVANCE]
[珊]
『沒問題！大家跟我來吧！』
[END]
```
