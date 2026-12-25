# 第 20 章 — 死亡般的沈寂

死之沼澤遭遇隱形怪物與「死亡骷髏」傭兵夾擊，救援精靈族並招募忍者謝多；15 回合內速戰結束還能額外收下惡魔族戰士達克塞。

## 加入角色

| char_id | 角色 | 加入時機 | 條件 |
|---|---|---|---|
| 25 (0x19) | 忍者謝多 | 章末 | 無條件 |
| 28 (0x1C) | 魔族達克塞 | 章末 | 15 回合內結束戰鬥 (data_fd2_battle_turn_counter < 16，即 TURN 1..15) |

## 敵人配置

本章 FDFIELD entry 58 共 68 個會生成的 spawn 記錄（另有 2 筆 race_id 0xFF 保留記錄不生成）。含初始佈署與各回合援軍波次（波次時序見 §FDFIELD event script）。

| enemy_data | 敵人 | 等級 | 數量 | AI |
|---|---|---|---|---|
| 53 | 沼澤怪物 | LV10 | ×20 | aggressive_physical |
| 31 | 黑暗殺手 | LV11 | ×12 | default_attacker / aggressive_physical |
| 32 | 武術家 | LV11 | ×12 | default_attacker / aggressive_physical |
| 17 | 黑暗騎士 | LV13 | ×4 | aggressive_physical |
| 13 | 狂戰士 | LV10 | ×4 | aggressive_physical |
| 21 | 狙擊手 | LV12 | ×2 | aggressive_physical |
| 24 | 巫師 | LV12 | ×2 | aggressive_physical |
| 27 | 大祭師 | LV12 | ×2 | aggressive_physical |
| char 0x1C | 達克塞（玩家職模板） | LV5 | ×1 | default_attacker |

隱形的沼澤怪物 (53) 為本章招牌威脅。下等魔族達克塞 (char 0x1C) 以玩家職模板作 team 0 單位登場，15 回合內速戰達成後於章末入隊。

友軍 NPC（team 1，戰場自走）：

| enemy_data | 單位 | 等級 | 數量 |
|---|---|---|---|
| 4 | 精靈 | LV13 | ×8 |

8 名精靈為守護聖靈之塔的亞述森林精靈族（runtime slots chars[0x35..0x3C]），戰場自走；忍者謝多 (char[0x34]) 亦以友軍 NPC 參戰（見 §特殊機制）。

## 寶物

地圖寶物（走上寶物 tile 拾取，來源 FDFIELD tile_pickup 表）：

- 道具：特殊裝甲 (0xB5)、雷神手臂 (0x4A)、水晶粒 (0xCF)、鑽石 (0xCC)、神聖之水 (0xC3)、速度藥水 (0xC8)、暗之眼 (0xD4)
- 金錢：30000

敵人掉落（擊殺帶有掉落的敵人可得）：

- 道具：大地之劍 (0x09)、神聖之水 (0xC3)、退麻藥 (0xC5)、力量藥水 (0xC6)、鑽石 (0xCC)
- 金錢：18000、25000

## 商店

story 章，城鎮主選單提供武器店 / 道具店，另有以隱藏熱鍵（Ctrl+F10）開啟的神秘商店。品項（chapter_town_metadata entry 19）：

- **武器店**：地獄刀 (0x13)、黃金之戟 (0x1A)、狂暴之斧 (0x27)、十字弓 (0x61)、封咒杖 (0x39)、金鋼指環 (0x44)、暗殺服 (0x8C)、金鋼鎖甲 (0x97)、黑暗之袍 (0xAA)、魔法鎧甲 (0x9E)、妖魔鬥服 (0xB0)
- **道具店**：回復劑 (0xC1)、再生藥 (0xC2)、神聖之水 (0xC3)、解毒劑 (0xC4)、退麻藥 (0xC5)
- **神秘商店（Ctrl+F10）**：封魔弓 (0x32)、裂刃爪 (0x45)

## 特殊機制

- **勝利條件**：擊敗沼澤怪物以外的全部敵人。由 `fd2_chapter_20_post_action` Stage C 判定：`chars[0x24..0x33]` 與 `chars[0x3D..0x52]` 兩組敵人全部死亡時 win。
- **失敗條件**（同 post-action 判定）：
  - 索爾 (`char[0]`) 死亡。
  - 忍者謝多 (`char[0x34]`，NPC) 死亡。
  - 精靈族 8 名 (`chars[0x35..0x3C]`，NPC) 全滅，會額外播 page 10「糟糕，精靈們被全滅了！」。
- **達克塞限時招募**：15 回合內結束戰鬥 (`data_fd2_battle_turn_counter < 0x10`，即 TURN 1..15) 時，`fd2_chapter_20_end` 走條件分支，播 cutscene 0x3C/0x3D/0x3E ＋ dialog page 0xE/0xF/0x10，並以 `fd2_init_runtime_char_from_base_growth(0x1C)` 讓惡魔族戰士達克塞加入；否則章末僅忍者謝多無條件加入。
- **共用 init handler**：本章 init 與第 19、21 章共用同一支 `fd2_chapter_19_20_21_init_shared`。

## Handler 流程

### Function 位址

| 角色 | 位址 | 大小 |
|---|---|---|
| Init | `fd2_chapter_19_20_21_init_shared @ 0x00033674` | 10 B (與 ch19/21 共用) |
| End | `fd2_chapter_20_end @ 0x00023E74` | 646 B |
| Post-action | `fd2_chapter_20_post_action @ 0x00020957` | 250 B (FD2 最大 non-default post_action) |
| BGM (player turn) | `data_fd2_audio_per_chapter_player_turn_bgm_track[19]` | |
| BGM (enemy turn) | `data_fd2_audio_per_chapter_enemy_turn_bgm_track[19]` | |

### Init handler

Shared minimal init (同 ch19)：

1. `fd2_init_battle_state_for_chapter`
2. `fd2_display_dialog_scene(page=0)`
3. `fd2_pan_cursor_to_char(0)`

### Dialog page 引用

| 來源 | FDTXT entry | Pages |
|---|---|---|
| Init | 20 | 0 |
| Post-action (精靈全滅) | 20 | 10 |
| End (always) | 20 | 0xB, 0xC, 0xD |
| End (達克塞分支) | 20 | 0xE, 0xF, 0x10 |

### char_id 初始化序列

無 init handler 內 char init。謝多 (char_id 0x19 = 25) 與達克塞 (char_id 0x1C = 28) 由 end handler 加入；達克塞為條件式。

### Cutscene events

- Init / Post-action：無 cutscene (post_action 內僅 trigger dialog page 10)
- End (always)：`0x3B`
- End (達克塞分支)：`0x3C`, `0x3D`, `0x3E`

### Post-action handler

`fd2_chapter_20_post_action @ 0x20957` (250 B) — 三段式邏輯：

1. **default 判定先跑**：敵全死=勝、索爾死=負
2. **Stage A — 精靈 group**：若 `chars[0x35..0x3C]` (8 個 NPC = 精靈) 全死 → `fd2_display_dialog_scene(page=10)` + `game_event_flag = 1` (lose)
3. **Stage B — 主角組**：if `char[0]` OR `char[0x34]` 死亡 → `game_event_flag = 1` (lose)
4. **Stage C — 兩 group win 判定**：if `chars[0x24..0x33]` + `chars[0x3D..0x52]` 兩組敵 chars 全部死亡 → `game_event_flag = 2` (win)。Stage C 為 ch20 真正的勝利條件 (對應「沼澤怪物之外的敵人全滅」)。

| char slot | 角色 |
|---|---|
| char[0] | 索爾 |
| char[0x34] | 忍者謝多 (NPC) |
| chars[0x35..0x3C] | 精靈族 8 名 (NPC) |
| chars[0x24..0x33] | 沼澤怪物 / 死亡骷髏 group A |
| chars[0x3D..0x52] | group B |

### End handler events

`fd2_chapter_20_end @ 0x23E74` (646 B)：

1. 從 `data_fd2_chapter_ch20_end_scene1_char_pos_x_table` / `_char_pos_y_table`（各 byte[16] @ 0x521F6/0x52206，chars 0..0xF）+ `data_fd2_chapter_ch20_end_scene2_char_pos_x_table` / `_char_pos_y_table`（各 byte[9] @ 0x52216/0x5221F，chars 0x34..0x3C）讀位置
2. `fd2_play_palette_fade_to_black` + `fd2_clear_all_chars_acted_flag`
3. **Reposition 25 chars**：
   - chars[0..0xF] (16 chars)：從 scene1 設 bPos + sprite facing = 1 (west)
   - chars[0x34..0x3C] (9 chars)：從 scene2 設 bPos + sprite facing = 3 (east)
4. Reset battle camera (battle_window_origin = 0x1A/0x1F, cursor reset)
5. composite + fade + 200ms
6. `fd2_display_dialog_scene(page=0xB)` + `fd2_cutscene_event_trigger(0x3B)` + `fd2_display_dialog_scene(page=0xC)`
7. `fd2_init_runtime_char_from_base_growth(0x19=25)` (謝多 — always)
8. `fd2_save_runtime_char_to_template`
9. **Conditional 達克塞招募**：if `data_fd2_battle_turn_counter < 0x10` (16 回合內，TURN 1..15)：
   - `fd2_place_spawn_group_and_dump_tmp(1)` + `fd2_cutscene_event_trigger(0x3C)` + `fd2_display_dialog_scene(page=0xE)`
   - `fd2_cutscene_event_trigger(0x3D)` + `fd2_display_dialog_scene(page=0xF)`
   - `fd2_cutscene_event_trigger(0x3E)` + `fd2_display_dialog_scene(page=0x10)`
   - `fd2_init_runtime_char_from_base_growth(0x1C=28)` (達克塞)
10. `fd2_display_dialog_scene(page=0xD)` (always)
11. `current_chapter_id += 1`

`data_fd2_battle_turn_counter` 是螢幕「TURN N」顯示值 (1 起算)；`< 16` = TURN 1..15 = 「15 回合內結束」。

## FDFIELD event script

FDFIELD entry idx **58** (= chapter_id × 3 + 1，chapter_id = 19)，entry size 1951 bytes；`party_member_count` = 16、`char_spawn_count` = 70。header layout 見 `resource_info/fdfield.md`。

**turn-event hooks：0/16 active** — 全 16 個 slot 皆為 sentinel `(turn=0xFF, event_code=0xFF, phase=0)`。本章 turn-based events 完全靜態，由 init handler、post-action handler 與 FDFIELD char_spawn_records 處理，無 turn-triggered hook。

## 對話

對話文字 17 pages 來自 FDTXT.DAT entry 20。Page 0 為 init 開場遭遇對白 (`fd2_display_dialog_scene(page=0)`)；pages 1..9 為戰場中各友軍與精靈 NPC 陣亡／敗退時觸發的台詞；page 10 為精靈族全滅時的失敗提示 (post-action 觸發)；pages 0xB/0xC/0xD (11/12/13) 為 end handler 必播的戰後對話與忍者謝多加入；pages 0xE/0xF/0x10 (14/15/16) 為 15 回合內速戰達成時，end handler 條件分支播出的達克塞登場與悠妮溝通對白。

### Page 0

```text
[約拿]
『咦！一陣子沒來這裡，沼澤
[LINE_ADVANCE]
　的面積好像又變大了‥這裡
[LINE_ADVANCE]
　本來應該還是森林的。』
[LINE_ADVANCE]
[亞雷斯]
『沼澤會吞食森林？這種事我
[LINE_ADVANCE]
　可沒聽過。』
[LINE_ADVANCE]
[索菲亞]
『這個死之沼澤是全大陸邪氣
[LINE_ADVANCE]
　最重的地方，什麼事情都有
[LINE_ADVANCE]
　可能發生，大家要特別小心
[PAGE_BREAK]
　‥‥』
[LINE_ADVANCE]
[哈瓦特]
『安靜！我聽到前面有打鬥聲
[LINE_ADVANCE]
　！』
[LINE_ADVANCE]
[謝多]
『可惡，看來傳聞果然是真的
[LINE_ADVANCE]
　‥‥』
[LINE_ADVANCE]
[精靈]
『我還是不能相信，這世界上
[LINE_ADVANCE]
　居然真有看不見的怪物！』
[LINE_ADVANCE]
[精靈]
『你才剛被咬了一口而已，接
[LINE_ADVANCE]
　受事實吧！』
[LINE_ADVANCE]
[黑暗殺手]
『嘿，認命吧！誰教你們誤入
[LINE_ADVANCE]
　這片沼澤！』
[LINE_ADVANCE]
[武術家]
『首領有命，凡是進入這片沼
[LINE_ADVANCE]
　澤的都得死！』
[LINE_ADVANCE]
[精靈]
『謝多，我們現在該怎麼辦？
[LINE_ADVANCE]
　』
[LINE_ADVANCE]
[謝多]
『‥‥跟他們拼了！』
[LINE_ADVANCE]
[黑暗殺手]
『那你們就受死吧！』
[LINE_ADVANCE]
[哈諾]
『從他們的話聽來，好像是遇
[LINE_ADVANCE]
　到了看不見的隱形怪物呢！
[LINE_ADVANCE]
　』
[LINE_ADVANCE]
[約拿]
『有這種事？這在我們度過此
[LINE_ADVANCE]
　地時可是一大威脅，嗯‥‥
[LINE_ADVANCE]
　』
[LINE_ADVANCE]
[亞雷斯]
『不如我們現在就出去和他們
[LINE_ADVANCE]
　攜手作戰，強行越過這沼澤
[LINE_ADVANCE]
　，同時也摸清楚這隱形怪物
[PAGE_BREAK]
　的底細。』
[LINE_ADVANCE]
[索爾]
『我贊成！坐視無辜旅人被敵
[LINE_ADVANCE]
　方攻擊，這可不是我們的一
[LINE_ADVANCE]
　貫作風！』
[LINE_ADVANCE]
[約拿]
『既然如此，我們就上陣吧！
[LINE_ADVANCE]
　不過對手中有看不見的傢伙
[LINE_ADVANCE]
　，大家要謹慎些！』
[END]
```

### Page 1

```text
[謝多]
『‥‥我不甘心‥我不該輸給
[LINE_ADVANCE]
　這些傢伙的‥‥』
[END]
```

### Page 2

```text
[精靈]
『哇‥‥啊‥‥』
[END]
```

### Page 3

```text
[精靈]
『聖靈之塔‥‥絕不能讓敵人
[LINE_ADVANCE]
　侵入‥‥』
[END]
```

### Page 4

```text
[精靈]
『保‥護‥‥聖靈之塔‥‥』
[END]
```

### Page 5

```text
[精靈]
『哇‥‥啊‥‥』
[END]
```

### Page 6

```text
[精靈]
『聖靈之塔‥‥絕不能讓敵人
[LINE_ADVANCE]
　侵入‥‥』
[END]
```

### Page 7

```text
[精靈]
『哇‥‥啊‥‥』
[END]
```

### Page 8

```text
[精靈]
『保‥護‥‥聖靈之塔‥‥』
[END]
```

### Page 9

```text
[精靈]
『啊‥‥』
[END]
```

### Page 10

```text
[索爾]
『糟糕，精靈們被全滅了！』
[END]
```

### Page 11

```text
[約拿]
『這雖是一場苦戰，但感謝神
[LINE_ADVANCE]
　庇佑我們獲得最後的勝利。
[LINE_ADVANCE]
　對了，你們是怎麼碰上這件
[PAGE_BREAK]
　怪事的？』
[LINE_ADVANCE]
[謝多]
『我們在行經此地時，忽然就
[LINE_ADVANCE]
　遭到這些傢伙和隱形的沼澤
[LINE_ADVANCE]
　怪物攻擊，幸好各位趕來援
[PAGE_BREAK]
　助，不然我們大概已經不明
[LINE_ADVANCE]
　不白的死在這裡了。』
[LINE_ADVANCE]
[巴拿羅西亞]
『為何那些傢伙要封鎖死之沼
[LINE_ADVANCE]
　澤？想要阻止我們前往北方
[LINE_ADVANCE]
　嗎？』
[LINE_ADVANCE]
[精靈]
『可能和來路不明的黑暗軍進
[LINE_ADVANCE]
　攻「聖靈之塔」一事有關‥
[LINE_ADVANCE]
　‥』
[LINE_ADVANCE]
[貝克威]
『什麼？真有此事？』
[LINE_ADVANCE]
[精靈]
『是的，我們這一支精靈族住
[LINE_ADVANCE]
　在亞述森林，世代負責守護
[LINE_ADVANCE]
　聖地。最近集結的黑暗軍似
[PAGE_BREAK]
　想進攻聖靈之塔，長老深恐
[LINE_ADVANCE]
　我們的兵力抵敵不住，所以
[LINE_ADVANCE]
　派遣我們向哈斯米爾求救，
[PAGE_BREAK]
　沒想到敵方已在此布下陷阱
[LINE_ADVANCE]
　‥』
[LINE_ADVANCE]
[珊]
『聖靈之塔究竟有什麼秘密，
[LINE_ADVANCE]
　值得那些傢伙拼命進攻？』
[LINE_ADVANCE]
[精靈]
『我們也不知道，因為那裡已
[LINE_ADVANCE]
　有數百年沒人進去過了‥‥
[LINE_ADVANCE]
　不過長老深信黑暗軍一旦攻
[PAGE_BREAK]
　佔聖靈之塔，後果一定不堪
[LINE_ADVANCE]
　設想，所以嚴令我們務必死
[LINE_ADVANCE]
　守。』
[LINE_ADVANCE]
[貝克威]
『原來如此。哈斯米爾也遭到
[LINE_ADVANCE]
　敵方攻擊而死傷慘重，救兵
[LINE_ADVANCE]
　可以不必去求了，我們這就
[PAGE_BREAK]
　去亞述森林增援。』
[LINE_ADVANCE]
[精靈]
『謝謝你們！這樣我們就可以
[LINE_ADVANCE]
　放心的回去覆命了！』
[END]
```

### Page 12

```text
[約拿]
『嗯，看來你似乎是個忍者，
[LINE_ADVANCE]
　這個職業現在已經不多見了
[LINE_ADVANCE]
　‥‥你往後有何打算？』
[LINE_ADVANCE]
[謝多]
『我在這森林中隱居多年，這
[LINE_ADVANCE]
　些年來的和平生活，讓我以
[LINE_ADVANCE]
　為這一身技藝已經沒有用了
[PAGE_BREAK]
　，現在我發現這種想法好像
[LINE_ADVANCE]
　是錯了‥如果你們不介意的
[LINE_ADVANCE]
　話，我願意加入你們，與黑
[PAGE_BREAK]
　暗軍周旋到底！』
[LINE_ADVANCE]
[亞雷斯]
『要與黑暗軍對陣，人手再多
[LINE_ADVANCE]
　也不會嫌夠的。歡迎加入！
[LINE_ADVANCE]
　』
[END]
```

### Page 13

```text
[約拿]
『遺憾的是，現在沒時間歡迎
[LINE_ADVANCE]
　新人了，事態緊急，我們得
[LINE_ADVANCE]
　立刻趕往亞述森林。』
[LINE_ADVANCE]
[索爾]
『沒問題！我們上路囉！』
[END]
```

### Page 14

```text
[達克塞]
『嘎呼吱！希哩呼喀嚕‥‥
[LINE_ADVANCE]
　』
[LINE_ADVANCE]
[巴拿羅西亞]
『這不是下等魔族嗎？怎麼會
[LINE_ADVANCE]
　在此出現？』
[LINE_ADVANCE]
[約拿]
『看起來好像沒有敵意的樣子
[LINE_ADVANCE]
　，只可惜我不懂魔族的語言
[LINE_ADVANCE]
　‥‥』
[LINE_ADVANCE]
[悠妮]
『你說什麼？我聽不清楚，稍
[LINE_ADVANCE]
　等一下。』
[END]
```

### Page 15

```text
[達克塞]
『嘎呼吱！希哩呼喀嚕‥‥
[LINE_ADVANCE]
　』
[LINE_ADVANCE]
[悠妮]
『嗯，嗯‥‥我明白了，我會
[LINE_ADVANCE]
　向他們替你求情的。』
[LINE_ADVANCE]
[索爾]
『悠妮，妳懂得它們的話？』
[END]
```

### Page 16

```text
[悠妮]
『是的，我聽得懂牠在說些什
[LINE_ADVANCE]
　麼，不過我不知道為何我聽
[LINE_ADVANCE]
　得懂‥‥』
[LINE_ADVANCE]
[約拿]
『沒關係，悠妮小姐，牠和你
[LINE_ADVANCE]
　說了些什麼？』
[LINE_ADVANCE]
[悠妮]
『他說他叫達克塞，是下等的
[LINE_ADVANCE]
　魔族戰士，因為對首領的命
[LINE_ADVANCE]
　令產生了懷疑，而被處以監
[PAGE_BREAK]
　禁的刑罰，原先是由「死亡
[LINE_ADVANCE]
　骷髏」所看管，後來我們打
[LINE_ADVANCE]
　倒了負責防守死之沼澤的敵
[PAGE_BREAK]
　軍，他才乘亂逃了出來。』
[LINE_ADVANCE]
[約拿]
『惡魔族也牽涉其中嗎？這比
[LINE_ADVANCE]
　我想像的還麻煩‥‥那麼，
[LINE_ADVANCE]
　這位達克塞先生對我們有何
[PAGE_BREAK]
　指教呢？』
[LINE_ADVANCE]
[悠妮]
『他說魔族已遭人以某種方式
[LINE_ADVANCE]
　操縱，他希望能加入我們一
[LINE_ADVANCE]
　行，拯救惡魔族免於毀滅的
[PAGE_BREAK]
　命運。』
[LINE_ADVANCE]
[巴拿羅西亞]
『惡魔族能夠信任嗎？何況又
[LINE_ADVANCE]
　是下等的惡魔‥‥』
[LINE_ADVANCE]
[索爾]
『沒關係！只要有心對抗黑暗
[LINE_ADVANCE]
　軍者，都可以加入我們一行
[LINE_ADVANCE]
　！我們要先能相信別人，才
[PAGE_BREAK]
　能得到別人的信任。不是嗎
[LINE_ADVANCE]
　？』
[END]
```
