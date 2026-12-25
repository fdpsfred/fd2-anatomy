# 第 27 章 — 命運的交會點

抵達古代人遺跡的傳送站，悠妮被機甲的傳導衝擊喚醒了失去的記憶。本章是 GOOD / BAD ENDING 的分歧點：隊伍持有「天空之鑰」時全員一同傳送上黃金城、續往 ch28+；沒有天空之鑰則悠妮獨自傳送離去，遊戲在此結束。

## 加入角色

兩條 ending 路徑皆無角色加入。

## 敵人配置

本章 FDFIELD entry 79 共 80 個會生成的 spawn 記錄。含初始佈署與各回合援軍波次（波次時序見 §FDFIELD event script）。

| enemy_data | 敵人 | 等級 | 數量 | AI |
|---|---|---|---|---|
| 45 | 光束炮座 | LV15 | ×10 | aggressive_physical |
| 48 | 機甲隊長 | LV32 | ×3 | aggressive_physical |
| 47 | 機甲守衛 | LV23 | ×4 | targeted_approach / aggressive_physical |
| 46 | 機甲突擊兵 | LV23 | ×16 | aggressive_physical / default_attacker |
| 44 | 機甲射手 | LV23 | ×20 | aggressive_physical / default_attacker |
| 43 | 機甲兵 | LV23 | ×27 | aggressive_physical / default_attacker |

## 寶物

地圖寶物（走上寶物 tile 拾取，來源 FDFIELD tile_pickup 表）：

- 道具：力量藥水 (0xC6)、耐力藥水 (0xC7)、風精之羽 (0x60)、速度藥水 (0xC8)、生命之實 (0x5E)、魔力水晶 (0x5F)

## 商店

本章無 intro_metadata entry（該表僅 26 筆，對應第 1..26 章），不出 intro 商店；第 26 章為最後一個帶 intro 商店的章節。

## 特殊機制

- **Init 條件式對話**：init 以 `fd2_any_char_has_item(100)`（天空之鑰）判定，持有時在 page 0 之後額外插播 page 3（希爾法說明中央平台的傳送需要天空之鑰）。
- **Init 三段小範圍施法過場**：init 於三個不同游標位置各呼叫一次 `fd2_cast_screen_wide_spell_with_fade`，演出劇情中三方人物施放魔法／技能的小範圍光效。
- **GOOD / BAD ENDING 分歧**：end handler 用 `fd2_any_char_has_item(100)`（天空之鑰）判定：
  - **GOOD（持有天空之鑰）**：全員一同傳送上黃金城 → 正常 return 進入 ch28+。
  - **BAD（無天空之鑰）**：悠妮獨自傳送離去（`fd2_animate_warp_teleport_char(1, ...)`）→ `fd2_play_game_ending_cinematic` 後進入無限迴圈，遊戲鎖死於此、無法繼續。
- **跨章天空之鑰兌換鏈（ch21 → ch23 → ch27 → ch28+）**：ch21 結束可用集齊的 6 件物品兌換天空之鑰；ch23 持鑰則卡里斯加入；本章持鑰觸發 GOOD ENDING 進入 ch28+，無鑰則強制 BAD ENDING。
- **石碑階梯 tile-step 援軍**：踩到石碑下方階梯的 tile 時，FDFIELD tile-step handler 動態改寫 turn-event hook table，使下回合觸發 event 0x3F（援軍抵達的 portrait 過場）。詳見下方 FDFIELD event script 節。（注意：ch27 turn-event slot 1 的 code=0x41 是 turn=0xFF 永不被 arm 的 sentinel——ch27 無任何 handler 改寫 slot 1 的 turn byte，故 idx 0x41 在本章不觸發；0x41 實為 ch28 的 dyn_turn_event handler。）
- **勝負條件**：標準判定（全敵死＝勝、索爾死＝負）之外，chars[1]（悠妮）陣亡亦判負。

## Handler 流程

### Function 位址

| 角色 | 位址 | 大小 |
|---|---|---|
| Init | `fd2_chapter_27_init @ 0x00033AF1` | 428 B（大型 init；ch01 init 1626 B 最大、ch23 init 548 B 次之） |
| End | `fd2_chapter_27_end @ 0x000250CC` | 920 B |
| Post-action | `fd2_chapter_22_27_28_post_action_shared @ 0x00020A87` | default + lose if char[1] dead（與 ch22/28 共用） |
| BGM（player turn） | `data_fd2_audio_per_chapter_player_turn_bgm_track[26]` | |
| BGM（enemy turn） | `data_fd2_audio_per_chapter_enemy_turn_bgm_track[26]` | |

### Init handler

含 item-conditional dialog branching + 三次小範圍 spell cast cinematic：

1. `fd2_init_battle_state_for_chapter`
2. `fd2_pan_cursor_and_window(9, 0x31)` + `fd2_cutscene_event_trigger(0x4C)`
3. `fd2_display_dialog_scene(page=0)`
4. **Conditional**：`fd2_any_char_has_item(100)`（天空之鑰）
   - 找到 → `fd2_display_dialog_scene(page=3)` 額外對話
   - 沒找到 → 跳過
5. `fd2_display_dialog_scene(page=4)`
6. `fd2_pan_cursor_and_window(9, 0x31)` + `fd2_cast_screen_wide_spell_with_fade(cursor_x, cursor_y+3, 2, 2)`
7. palette restore + `fd2_display_dialog_scene(page=5)`
8. `fd2_cast_screen_wide_spell_with_fade(cursor_x, cursor_y, 2, 2)` + palette + `fd2_cutscene_event_trigger(0x51)` + `fd2_display_dialog_scene(page=6)`
9. `fd2_cast_screen_wide_spell_with_fade(cursor_x+2, cursor_y, 2, 2)` + palette + `fd2_display_dialog_scene(page=7)`
10. `fd2_pan_cursor_to_char(0)`

### Dialog page 引用

| 來源 | FDTXT entry | Pages 順序 |
|---|---|---|
| Init（固定） | 27 | 0, 4, 5, 6, 7 |
| Init（有天空之鑰） | 27 | 3（插在 page 0 與 page 4 之間） |
| End（固定） | 27 | 8 |
| End GOOD（有天空之鑰） | 27 | 9, 10, 0xB, 0xC |
| End BAD（無天空之鑰） | 27 | 0xD, 0xE, 0xF, 0x10 |

### char_id 初始化序列

無 `fd2_init_runtime_char_from_base_growth` 呼叫；本章不加入新角色，兩條 ending 路徑皆無加入。

### Cutscene events

- Init：`0x4C, 0x51`
- End GOOD：`0x52, 0x53, 0x54`
- End BAD：`0x52`（×2）, `0x54`

### Post-action handler

`fd2_chapter_22_27_28_post_action_shared @ 0x00020A87`（與 ch22/28 共用）：

- 標準 default 判定（全敵死＝勝、索爾死＝負）
- **額外 lose 條件**：if chars[1] dead → `game_event_flag = 1`

本章 chars[1] = 悠妮（編成畫面 pin 表：chapter_id > 0x19 → char 9）。

### End handler events

`fd2_chapter_27_end @ 0x000250CC`（920 B）— GOOD / BAD ENDING fork：

1. 從 `data_fd2_chapter_ch27_end_scene_char_pos_x_table` / `_char_pos_y_table`（各 byte[16] @ 0x52306/0x52316）讀位置（char 0..0xF）；另有一個元素的區域陣列，初值 1 在 0x52326（BAD 結局路徑用作 status-effect flicker 的角色索引，非 facing 表）
2. **Revive all**：`chars[0..0xF].bFlags = 0`（16 chars 復活）
3. `fd2_setup_chars_and_camera_for_intro(0xF, 0, 9, 8)`
4. `fd2_display_dialog_scene(page=8)` + `fd2_cutscene_event_trigger(0x52)`
5. **GOOD / BAD FORK**：`fd2_any_char_has_item(100)`（天空之鑰）

**GOOD PATH（有天空之鑰）— 進 ch28+**

- `fd2_display_dialog_scene(page=9)` + `fd2_cutscene_event_trigger(0x53)`
- `fd2_display_dialog_scene(page=10)` + `pan` + `fd2_cutscene_event_trigger(0x54)`
- `fd2_display_dialog_scene(page=0xB)`
- `fd2_palette_overbright_settle_step_loop(0x50, 5)`（6 次 overbright 的第 1 次）
- `fd2_display_dialog_scene(page=0xC)`（穿插在第 1 次與第 2 次 overbright 之間）
- 其餘 5 次 `fd2_palette_overbright_settle_step_loop`：(0x50,4)+500ms / (0x50,3)+250ms / (0x50,2)+100ms / (0x50,2)+50ms / (0x50,2)（additive over-bright 白閃後 settle 回 base palette，非黑屏；真正黑屏在下一行的 memset 0）
- `fd2_cast_screen_wide_spell_with_fade`（大範圍）
- 500ms wait + `memset(0xA0000, 0xFF, 64000)`（整個畫面填成色盤第 0xFF 格）+ `fd2_play_palette_fade_to_black` + `memset(0xA0000, 0, 64000)`（黑屏）
- `fd2_save_runtime_char_to_template` + `current_chapter_id += 1`
- `fd2_restore_all_chars_full_hp_mp`
- `return` ← 正常 return 進入 chapter 28

**BAD PATH（無天空之鑰）— Bad ending**

- `fd2_display_dialog_scene(page=0xD)` + `fd2_cutscene_event_trigger(0x54)`
- `fd2_display_dialog_scene(page=0xE)` + `fd2_cutscene_event_trigger(0x52)`
- `fd2_display_dialog_scene(page=0xF)`
- `fd2_animate_status_effect_overlay_flicker(0, 0x13, 1)` — chars[1] 悠妮 status effect 閃爍
- `fd2_animate_warp_teleport_char(1, 0xFF, 0xFF, ...)` — char[1] 悠妮 teleport away
- `fd2_display_dialog_scene(page=0x10)`
- `fd2_restore_all_chars_full_hp_mp`
- `fd2_play_game_ending_cinematic`
- **infinite loop** — 程式鎖死於此

## FDFIELD event script

FDFIELD entry idx **79**（= chapter_id × 3 + 1，chapter_id=26），entry size 2211 bytes，party_member_count = 16，char_spawn_count = 80。header layout 見 `resource_info/fdfield.md`。

turn-event hook table：2 / 16 active hooks（其餘 14 為 sentinel）：

| turn | phase | event_code | handler 位址 | 語意 |
|---|---|---|---|---|
| 0xFF | 0（enemy_turn_intro） | 0x3F | `0x000358C7` | tile-step handler `0x3E` arm slot 0 → 下回合 fire event 0x3F（portrait 過場） |
| 0xFF | 0（enemy_turn_intro） | 0x41 | `0x0003599B` | dead：ch27 無 handler 改寫 slot 1 的 turn byte，本章永不 fire（0x41 實為 ch28 的 dyn_turn_event handler） |

`turn=0xFF` 不會等於回合計數，初始 hook table 不會 fire。實際觸發機制：tile-step-event handler 在某些劇本 tile 被踩到時，動態 rewrite 該 chapter turn-event hook table 的 turn byte（0xFF → `data_fd2_battle_turn_counter`（當前回合計數）或 +1），把原本 sentinel 的 entry 啟動為下一回合 fire 的 event，形成 cinematic chain（tile-step → handler 寫入 turn = N 或 N+1 → 該回合 turn-event 自動 fire → 連鎖播放劇情）。上方特殊機制的「石碑階梯下回合敵援軍」即屬此類 tile-step → turn-event 連鎖。（本章實際只有 slot 0 被 arm：tile-step handler `0x3E` 寫 slot 0 的 turn byte → event 0x3F fire；slot 1 的 code=0x41 無任何 ch27 handler 改寫，維持 dead sentinel，故 idx 0x41 在本章不觸發。）

## 對話

對話文字 24 pages 來自 FDTXT.DAT entry 27。Init 引用 page 0 /（3 conditional）/ 4 / 5 / 6 / 7；End 依 ending 分歧引用 GOOD：8, 9, 10, 0xB, 0xC，或 BAD：8, 0xD, 0xE, 0xF, 0x10（合計 page 8-16）。Page 1 / 2 / 17-23 由 FDFIELD turn-event / tile-step handler 引用。

### Page 0

```text
[索爾]
『這裡就是遺跡了嗎？果然是
[LINE_ADVANCE]
　個很詭異的地方！』
[LINE_ADVANCE]
[亞雷斯]
『此地不僅詭異，還有大批敵
[LINE_ADVANCE]
　人呢！準備迎敵吧！』
[END]
```

### Page 1

```text
[機甲隊長]
『嗶！緊集狀況，請求支援！
[LINE_ADVANCE]
　』
[END]
```

### Page 2

```text
[機甲隊長]
『‥警告，任務中止‥ASR-07
[LINE_ADVANCE]
　出現異常現象，原因無法解
[LINE_ADVANCE]
　析‥‥』
[END]
```

### Page 3

```text
[希爾法]
『中央的平台似乎就是傳送的
[LINE_ADVANCE]
　地點，就看「天空之鑰」能
[LINE_ADVANCE]
　否發生作用了！』
[END]
```

### Page 4

```text
[機甲突擊兵]
『嗶！敵人及目標出現，準備
[LINE_ADVANCE]
　進行第6號戰鬥指令。』
[LINE_ADVANCE]
[機甲突擊兵]
『命令確認。目標位置標定，
[LINE_ADVANCE]
　系統作用功率全開。2秒後
[LINE_ADVANCE]
　動作開始。』
[END]
```

### Page 5

```text
[悠妮]
『呀------』
[END]
```

### Page 6

```text
[索爾]
『悠妮！可惡‥竟敢對她下手
[LINE_ADVANCE]
　！我饒不了你們！』
[LINE_ADVANCE]
[機甲突擊兵]
『制御及管理中樞ASR-07，完
[LINE_ADVANCE]
　成記憶庫連接。進行控制程
[LINE_ADVANCE]
　式更新及損壞資料排除。』
[LINE_ADVANCE]
[悠妮]
『啊！我的頭！‥我的頭好像
[LINE_ADVANCE]
　要炸開來了‥‥』
[LINE_ADVANCE]
[索爾]
『悠妮！』
[END]
```

### Page 7

```text
[機甲突擊兵]
『故障排除完成，初步檢查對
[LINE_ADVANCE]
　應﹕各系統完好無損。ASR-
[LINE_ADVANCE]
　07，繼續執行你的任務。完
[LINE_ADVANCE]
　畢。』
[LINE_ADVANCE]
[悠妮]
『我‥我‥為什麼‥‥』
[LINE_ADVANCE]
[索爾]
『悠妮！悠妮！妳還好吧！‥
[LINE_ADVANCE]
　‥咦，妳‥妳為什麼哭了？
[LINE_ADVANCE]
　』
[LINE_ADVANCE]
[悠妮]
『索爾，別管我，‥不管怎樣
[LINE_ADVANCE]
　，先打倒這些傢伙，別的以
[LINE_ADVANCE]
　後再說‥‥』
[LINE_ADVANCE]
[機甲突擊兵]
『ASR-07，你有敵對反應！你
[LINE_ADVANCE]
　是我們的中樞之一，不該對
[LINE_ADVANCE]
　我們有敵對意志！』
[LINE_ADVANCE]
[機甲突擊兵]
『緊急狀況，ASR-07出現預期
[LINE_ADVANCE]
　外現象，快通知最高控制中
[LINE_ADVANCE]
　樞‥‥』
[LINE_ADVANCE]
[悠妮]
『敵人就在眼前了，趕快發動
[LINE_ADVANCE]
　攻擊啊！』
[LINE_ADVANCE]
[索爾]
『對啊！我在發什麼呆，大家
[LINE_ADVANCE]
　上！』
[LINE_ADVANCE]
[亞雷斯]
『一切的謎底就在眼前了！』
[END]
```

### Page 8

```text
[悠妮]
『就是這個了，轉送站‥好久
[LINE_ADVANCE]
　沒看到這種東西了‥‥』
[LINE_ADVANCE]
[索爾]
『悠妮？妳還好吧？』
[END]
```

### Page 9

```text
[悠妮]
『索爾，所有過去的事，我都
[LINE_ADVANCE]
　想起來了。請原諒我騙了你
[LINE_ADVANCE]
　，可是那時我真的不知道‥
[PAGE_BREAK]
　‥』
[LINE_ADVANCE]
[索爾]
『悠妮，不管是為了什麼事，
[LINE_ADVANCE]
　我都不會怪妳。我只是想送
[LINE_ADVANCE]
　妳回家‥就這樣而已，相信
[PAGE_BREAK]
　我吧！』
[LINE_ADVANCE]
[悠妮]
『好，那麼‥我的家就在這上
[LINE_ADVANCE]
　面，你願意‥送我回家嗎？
[LINE_ADVANCE]
　』
[LINE_ADVANCE]
[索爾]
『當然！這不是我們的約定嗎
[LINE_ADVANCE]
　？』
[LINE_ADVANCE]
[希爾法]
『索爾，你要小心！這女孩變
[LINE_ADVANCE]
　得很奇怪，說不定她原本是
[LINE_ADVANCE]
　敵方的人‥‥』
[LINE_ADVANCE]
[悠妮]
『約拿先生，希爾法大師，你
[LINE_ADVANCE]
　們所謂的敵人就在這轉送站
[LINE_ADVANCE]
　之後，被你們稱為「黃金城
[PAGE_BREAK]
　」的第一空中要塞上‥‥如
[LINE_ADVANCE]
　果你們想打倒他，就跟著我
[LINE_ADVANCE]
　來，不然的話，就我和索爾
[PAGE_BREAK]
　上去也可以‥‥你們意下如
[LINE_ADVANCE]
　何呢？』
[LINE_ADVANCE]
[約拿]
『‥‥悠妮小姐，妳的記憶全
[LINE_ADVANCE]
　部甦醒了嗎？』
[LINE_ADVANCE]
[悠妮]
『是的。我在受到剛才那個機
[LINE_ADVANCE]
　兵的傳導衝擊之後，受損的
[LINE_ADVANCE]
　記憶部份強制還原了，它們
[PAGE_BREAK]
　認為我會回到它們那一方，
[LINE_ADVANCE]
　可惜的是，我這段日子以來
[LINE_ADVANCE]
　的記憶並沒有因此消失‥‥
[PAGE_BREAK]
　我已經不是以前的我了。』
[LINE_ADVANCE]
[約拿]
『為什麼？‥我知道妳並不是
[LINE_ADVANCE]
　這個世界的人，但為何妳會
[LINE_ADVANCE]
　為了我們‥‥』
[LINE_ADVANCE]
[悠妮]
『‥自私一點來說，我並不是
[LINE_ADVANCE]
　為了你們，我是為了一個一
[LINE_ADVANCE]
　直保護我、照顧我的人‥‥
[PAGE_BREAK]
　像我這樣的人是很悲哀的，
[LINE_ADVANCE]
　我們擁有人的一切，卻不能
[LINE_ADVANCE]
　做任何平凡人所能做的事情
[PAGE_BREAK]
　，所以，我很珍惜這次的經
[LINE_ADVANCE]
　歷‥‥我不容許那個無視這
[LINE_ADVANCE]
　一切的傢伙傷害他和他所愛
[PAGE_BREAK]
　的這個世界。』
[LINE_ADVANCE]
[約拿]
『‥我明白了。悠妮小姐，我
[LINE_ADVANCE]
　很高興妳自始至終都會是我
[LINE_ADVANCE]
　們的伙伴‥要對付那個傢伙
[PAGE_BREAK]
　，光妳和索爾是不行的，就
[LINE_ADVANCE]
　讓我們大家一起來吧！』
[LINE_ADVANCE]
[悠妮]
『約拿先生，謝謝你‥‥』
[LINE_ADVANCE]
[索爾]
『悠妮，你們在說些什麼啊！
[LINE_ADVANCE]
　我怎麼聽不太懂‥』
[LINE_ADVANCE]
[悠妮]
『‥索爾，等到上了黃金之城
[LINE_ADVANCE]
　，我會讓你知道所有你想知
[LINE_ADVANCE]
　道的，在此之前就不要再問
[PAGE_BREAK]
　起這些事情了‥答應我好嗎
[LINE_ADVANCE]
　？』
[LINE_ADVANCE]
[索爾]
『當‥當然！我也只是隨口問
[LINE_ADVANCE]
　問而已，就當我沒說好啦！
[LINE_ADVANCE]
　』
[LINE_ADVANCE]
[約拿]
『好啦！大家可以整裝待發了
[LINE_ADVANCE]
　，準備迎向最後的敵人！悠
[LINE_ADVANCE]
　妮小姐，請妳啟動轉送裝置
[PAGE_BREAK]
　吧！』
[LINE_ADVANCE]
[悠妮]
『好的，請大家在這平台上站
[LINE_ADVANCE]
　好，索爾，請把「天空之鑰
[LINE_ADVANCE]
　」給我。』
[END]
```

### Page 10

```text
[索爾]
『是這個吧！』
[LINE_ADVANCE]
[悠妮]
『謝謝。大家站好了‥』
[END]
```

### Page 11

```text
[悠妮]
『‥01327--344621073。識別
[LINE_ADVANCE]
　碼辨識完成‥第一空中要塞
[LINE_ADVANCE]
　，請解除出入區防護障壁，
[PAGE_BREAK]
　預定五秒後啟動轉送程序。
[LINE_ADVANCE]
　』
[END]
```

### Page 12

```text
[索爾]
『唔哇啊啊啊！‥‥』
[END]
```

### Page 13

```text
[悠妮]
『索爾，所有過去的事，我都
[LINE_ADVANCE]
　想起來了。請原諒我騙了你
[LINE_ADVANCE]
　，可是那時我真的不知道‥
[PAGE_BREAK]
　‥』
[LINE_ADVANCE]
[索爾]
『悠妮，不管是為了什麼事，
[LINE_ADVANCE]
　我都不會怪妳，我只是想送
[LINE_ADVANCE]
　妳回家‥相信我吧！』
[LINE_ADVANCE]
[悠妮]
『‥索爾，謝謝你‥一路從羅
[LINE_ADVANCE]
　特帝亞到這裡，你一直都那
[LINE_ADVANCE]
　麼照顧我、保護我‥‥』
[LINE_ADVANCE]
[索爾]
『這是我該做的，你知道‥我
[LINE_ADVANCE]
　一直對妳‥對妳‥‥』
[LINE_ADVANCE]
[悠妮]
『我明白。索爾，但現在是我
[LINE_ADVANCE]
　們分離的時刻了，如果我現
[LINE_ADVANCE]
　在不走，就會太遲了‥‥』
[LINE_ADVANCE]
[索爾]
『為什麼？不是約好要我送你
[LINE_ADVANCE]
　回家的嗎？』
[LINE_ADVANCE]
[悠妮]
『沒有天空之鑰，只有我能直
[LINE_ADVANCE]
　接從此地前往黃金城。索爾
[LINE_ADVANCE]
　，請忘了我吧，我並不是一
[PAGE_BREAK]
　般的人類，既不能也沒有資
[LINE_ADVANCE]
　格接受你的感情，這是命運
[LINE_ADVANCE]
　的安排吧‥‥』
[END]
```

### Page 14

```text
[悠妮]
『系統權限強制插入，A1型分
[LINE_ADVANCE]
　解傳送啟動待命，座標1-1-
[LINE_ADVANCE]
　72‥』
[LINE_ADVANCE]
[索爾]
『悠妮！不要做傻事！』
[END]
```

### Page 15

```text
[悠妮]
『索爾，不要過來！為了你，
[LINE_ADVANCE]
　也為了這個世界‥‥讓我為
[LINE_ADVANCE]
　你做這最後的一件事吧！』
[LINE_ADVANCE]
[約拿]
『悠妮小姐！有關這一切事件
[LINE_ADVANCE]
　的來龍去脈，我們還需要向
[LINE_ADVANCE]
　妳請教‥‥』
[LINE_ADVANCE]
[悠妮]
『沒有必要了，我會帶走這代
[LINE_ADVANCE]
　表災厄的黃金之城，就像很
[LINE_ADVANCE]
　久很久以前一般，讓它沈睡
[PAGE_BREAK]
　在一個誰也找不到的地方‥
[LINE_ADVANCE]
　時間的洪流會把它的痕跡從
[LINE_ADVANCE]
　人們的記憶中抹去，我想，
[PAGE_BREAK]
　這會是最好的結果吧‥‥』
[LINE_ADVANCE]
[約拿]
『這樣嗎？‥也許妳的決定是
[LINE_ADVANCE]
　對的，但沒有其他方法了嗎
[LINE_ADVANCE]
　？』
[LINE_ADVANCE]
[悠妮]
『沒有，我必須自己去面對最
[LINE_ADVANCE]
　後的一戰‥各位，再見了，
[LINE_ADVANCE]
　和大家這段日子的相處，讓
[PAGE_BREAK]
　我永難忘懷‥』
[LINE_ADVANCE]
[索爾]
『悠妮！不要！不要走！讓我
[LINE_ADVANCE]
　幫妳‥‥』
[LINE_ADVANCE]
[悠妮]
『索爾，永別了，我永遠永遠
[LINE_ADVANCE]
　也不會忘記你的，希望你以
[LINE_ADVANCE]
　後幸福快樂‥‥』
[END]
```

### Page 16

```text
[索爾]
『悠妮！悠妮！‥‥』
[END]
```

### Page 17

```text
『看！是‥是黃金城！』
[END]
```

### Page 18

```text
『啊！又‥又消失了！』
[END]
```

### Page 19

```text
『這次‥是永遠的消失了吧！
[LINE_ADVANCE]
　』
[END]
```

### Page 20

```text
『是的！就像她所承諾的，到
[LINE_ADVANCE]
　一個沒有人找得到的地方去
[LINE_ADVANCE]
　了‥』
[END]
```

### Page 21

```text
『黃金城傳說‥看來永遠都會
[LINE_ADVANCE]
　是個解不開的謎了‥‥』
[END]
```

### Page 22

```text
『索爾‥‥』
[END]
```

### Page 23

```text
『‥再見了，悠妮！雖然妳的
[LINE_ADVANCE]
　離去只留下了更多的謎題，
[LINE_ADVANCE]
　但在未來的歲月中，我仍會
[LINE_ADVANCE]
　永遠記得妳‥和這段非凡的
[LINE_ADVANCE]
　冒險‥‥』
[END]
```
