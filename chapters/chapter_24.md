# 第 24 章 — 在天空的彼方

飛行岩穿越大陸西北部「惡魔之山」一帶天空，遭龍人族空中部隊攔截；擊退守軍後飛行岩高度急速下降、失控降落火焰之谷。

## 加入角色

無新加入角色。

## 敵人配置

本章 FDFIELD entry 70 共 60 個會生成的 spawn 記錄（另有 10 筆 race_id 0xFF 保留記錄不生成）。含初始佈署與各回合援軍波次（波次時序見 §FDFIELD event script）。

| enemy_data | 敵人 | 等級 | 數量 | AI |
|---|---|---|---|---|
| 41 | 惡魔 | LV11 | ×15 | default_attacker |
| 41 | 惡魔 | LV10 | ×1 | default_attacker |
| 38 | 龍人戰士 | LV23 | ×32 | default_attacker |
| 18 | 龍騎士 | LV21 | ×4 | default_attacker |
| 39 | 龍人法師 | LV22 | ×4 | default_attacker |
| 42 | 大惡魔 | LV12 | ×4 | default_attacker |

援軍於第 2、4、7、10 回合敵方 turn intro 從地圖四個角落出現（波次時序見 §FDFIELD event script；四個角落座標即 init 開場鏡頭巡場的四點，詳 §特殊機制）。

## 寶物

地圖寶物（走上寶物 tile 拾取，來源 FDFIELD tile_pickup 表）：

- 道具：風精之羽 (0x60)

敵人掉落（擊殺帶有掉落的敵人可得）：

- 道具：流水劍 (0x08)、龍之槍 (0x1B)、生命之實 (0x5E)、魔力水晶 (0x5F)、風精之羽 (0x60)、力量鎖甲 (0x99)、地獄鎧甲 (0xA0)、再生藥 (0xC2)、神聖之水 (0xC3)、力量藥水 (0xC6)、耐力藥水 (0xC7)、速度藥水 (0xC8)、水晶粒 (0xCF)
- 金錢：1000、2000、3000

## 商店

無章內商店（battle 章，不走 intro 商店選單）。

## 特殊機制

- **Init 四段鏡頭巡場**：開場後鏡頭依序 pan 過 (0,4)/(0,0x16)/(0x1A,0x18)/(0x1A,2) 四個地圖角落，每停 400ms（`fd2_pan_cursor_and_window`）。這四個座標即為 FDFIELD turn-event 援軍的四個 spawn 角落，init 先讓玩家看到將在何處遭遇援軍。
- **結尾背景加速捲動**：本章的戰場背景是一張 312 × 192 的森林圖（FDOTHER.DAT 0x2A），每個 BIOS tick 往下捲動一次，底部捲出的列從頂端繞回。結尾把每次捲動的列數從 2 逐步加到 14，後段再加上 palette fade-out，配合對話呈現飛行岩高度急速下降。捲動由 `fd2_scroll_map_bg_down_by_rows` 執行（另被 `fd2_composite_battle_tile_map` / `fd2_load_chapter_background_layers` 呼叫）；chapter handler 中只有 ch24_end 呼叫它來設定列數（end 內兩處呼叫）。
- **勝負條件**：走 default handler（`fd2_check_battle_end_default_handler`），全敵死 = 勝；索爾（chars[0]）死 = 負。

## Handler 流程

### Function 位址

| 角色 | 位址 | 大小 |
|---|---|---|
| Init | `fd2_chapter_24_init @ 0x000338C4` | 166 B |
| End | `fd2_chapter_24_end @ 0x00024C1E` | 260 B |
| Post-action | `fd2_check_battle_end_default_handler @ 0x000205B4` | (default) |
| BGM (player turn) | `data_fd2_audio_per_chapter_player_turn_bgm_track[23]` |  |
| BGM (enemy turn) | `data_fd2_audio_per_chapter_enemy_turn_bgm_track[23]` |  |

### Init handler

4-stage map preview camera tour：

1. `fd2_init_battle_state_for_chapter`
2. `fd2_display_dialog_scene(page=0)`
3. `fd2_place_spawn_group_and_dump_tmp(1)`
4. **4× pan + 400ms delay**：
   - `fd2_pan_cursor_and_window(0, 4)` + 400ms
   - `fd2_pan_cursor_and_window(0, 0x16)` + 400ms
   - `fd2_pan_cursor_and_window(0x1A, 0x18)` + 400ms
   - `fd2_pan_cursor_and_window(0x1A, 2)` + 400ms
5. `fd2_display_dialog_scene(page=1)` + `fd2_pan_cursor_to_char(0)`

四個 pan 座標即為 FDFIELD turn-event 援軍的四個 spawn 角落，init 階段預先讓玩家看到。

### Dialog page 引用

| 來源 | FDTXT entry | Pages 順序 |
|---|---|---|
| Init | 24 | 0, 1 |
| End | 24 | 2, 3 |

### char_id 初始化序列

無 `fd2_init_runtime_char_from_base_growth` 呼叫；本章不在 init 或 end 加入新角色。

### Cutscene events

無 `fd2_cutscene_event_trigger`；init 用 4× pan + 400ms delay 取代 cutscene event walk-animation。

### Post-action handler

`data_fd2_chapter_post_action_handler_table[23]` 指向 `fd2_check_battle_end_default_handler`，無自訂勝負條件：

- 全敵死 → win
- 索爾 (chars[0]) 死 → lose

### End handler events

`fd2_chapter_24_end @ 0x00024C1E` (260 B) — 背景加速往下捲動的結尾（FD2 唯一）：

1. `fd2_display_dialog_scene(page=2)`
2. **Phase 1 背景加速**：迴圈 `for rows=2..9`：
   - `fd2_scroll_map_bg_down_by_rows(rows)`
   - 內層 30 frames：`fd2_composite_battle_frame(1)` + `fd2_wait_n_bios_ticks(1)`
3. `fd2_display_dialog_scene(page=3)`
4. **Phase 2 背景加速 + palette fade**：迴圈 `for rows=10..14`（EDI 承 Phase 1 結束值 10，未重設）：
   - `fd2_scroll_map_bg_down_by_rows(rows)`
   - 內層 12 frames：`fd2_set_vga_palette_range(0, 0xFF, brightness_sub)` 漸暗 + `fd2_composite_battle_frame(0)` + `wait` + `brightness_sub++`
   - 共 12 × 5 = 60 次，最後一次傳入的 brightness_sub 是 59（色盤分量上限 63），畫面由下一步清成全黑
5. `memset(0xA0000, 0, 64000)` — 黑屏
6. `fd2_save_runtime_char_to_template` + `current_chapter_id += 1`

`fd2_scroll_map_bg_down_by_rows` 的參數非 0 時只設定每次捲動的列數，參數 0 才實際捲動；內層每個 frame 的捲動由 `fd2_composite_battle_frame` 經 `fd2_composite_battle_tile_map` 以參數 0 呼叫。`fd2_load_chapter_background_layers` 載入背景後也以參數 0 呼叫一次。

## FDFIELD event script

FDFIELD entry idx **70**（= chapter_id × 3 + 1，chapter_id = 23），entry size 1951 bytes。party_member_count = 16，char_spawn_count = 70。header layout 見 `resource_info/fdfield.md`。

4 / 16 active turn-event hooks（其餘 12 為 sentinel）：

| turn | phase | event_code | handler 位址 | 語意 |
|---|---|---|---|---|
| 2 | 0 (enemy_turn_intro) | 0x36 | `0x0003535D` | cinematic 4-角落 establishing pan（以當回合數為出場群組呼叫 `fd2_place_spawn_group_and_dump_tmp`，讓出場群組等於回合數的出場紀錄進場，鏡頭掃過 4 角落各停 400ms，無對白；見 §敵人配置） |
| 4 | 0 (enemy_turn_intro) | 0x36 | `0x0003535D` | cinematic 4-角落 establishing pan（同上，不生成單位） |
| 7 | 0 (enemy_turn_intro) | 0x36 | `0x0003535D` | cinematic 4-角落 establishing pan（同上，不生成單位） |
| 10 | 0 (enemy_turn_intro) | 0x36 | `0x0003535D` | cinematic 4-角落 establishing pan（同上，不生成單位） |

## 對話

對話文字 4 pages 來自 FDTXT.DAT entry 24。Init handler 引用 page 0、1；End handler 引用 page 2、3。

### Page 0

```text
[索爾]
『啊，無聊得要命‥到底還要
[LINE_ADVANCE]
　飛多久啊！』
[LINE_ADVANCE]
[約拿]
『真神奇，我們一天內就飛過
[LINE_ADVANCE]
　了大陸西北部‥從方向看來
[LINE_ADVANCE]
　，現在應該是在前往邊界的
[PAGE_BREAK]
　山脈吧！』
[LINE_ADVANCE]
[希爾法]
『你是說「惡魔之山」嗎？那
[LINE_ADVANCE]
　一帶全是未熄滅的火山啊！
[LINE_ADVANCE]
　聽說那裡也是惡魔族的根據
[PAGE_BREAK]
　地‥難道惡魔族也和這件事
[LINE_ADVANCE]
　有關？』
[LINE_ADVANCE]
[凱拉斯]
『那倒不奇怪，惡魔族本來就
[LINE_ADVANCE]
　棲息在黑暗和地獄般的炎熱
[LINE_ADVANCE]
　中，和其他種族向不往來，
[PAGE_BREAK]
　誰曉得它們暗地裡會搞出些
[LINE_ADVANCE]
　什麼！』
[LINE_ADVANCE]
[哈瓦特]
『瞧，有人來迎接我們了！』
[END]
```

### Page 1

```text
[大惡魔]
『那‥那是什麼？飛行的大岩
[LINE_ADVANCE]
　石，上面有人？』
[LINE_ADVANCE]
[大惡魔]
『笨！那是魔法驅動的飛行裝
[LINE_ADVANCE]
　置，那些人是乘坐在上面的
[LINE_ADVANCE]
　乘客！』
[LINE_ADVANCE]
[大惡魔]
『他們想幹什麼？想突破這裡
[LINE_ADVANCE]
　的空域前往火焰之谷嗎？』
[LINE_ADVANCE]
[大惡魔]
『陛下吩咐過我們，絕不可讓
[LINE_ADVANCE]
　任何人從空中或地下經過此
[LINE_ADVANCE]
　地的！』
[LINE_ADVANCE]
[大惡魔]
『所以現在我們要宰了那些傢
[LINE_ADVANCE]
　伙！上吧！』
[LINE_ADVANCE]
[凱拉斯]
『哇！對方來意不善呢！好像
[LINE_ADVANCE]
　想要動手了！』
[LINE_ADVANCE]
[亞雷斯]
『要在這種地方打嗎？好像對
[LINE_ADVANCE]
　我們很不利吧！』
[LINE_ADVANCE]
[莎拉]
『我們的伙伴中還有幾個會飛
[LINE_ADVANCE]
　的，勉強可以牽制敵方的攻
[LINE_ADVANCE]
　勢，你們只要在地上確實消
[PAGE_BREAK]
　滅敵人就可以了！』
[LINE_ADVANCE]
[索爾]
『對方不過是會飛而已，有什
[LINE_ADVANCE]
　麼好怕的！我們先打了再說
[LINE_ADVANCE]
　！』
[END]
```

### Page 2

```text
[約拿]
『敵軍似乎是負責鎮守這一帶
[LINE_ADVANCE]
　的空域，以防止他人侵入‥
[LINE_ADVANCE]
　看來在惡魔之山一定有什麼
[LINE_ADVANCE]
　事發生，大家要有心理準備
[LINE_ADVANCE]
　，準備面對非常的狀況‥』
[LINE_ADVANCE]
[希爾法]
『約拿老頭，我們的高度好像
[LINE_ADVANCE]
　開始下降了耶！』
[LINE_ADVANCE]
[莎拉]
『的確，而且越來越快了‥‥
[LINE_ADVANCE]
　』
[END]
```

### Page 3

```text
[希莉亞]
『哇啊啊啊！索爾，我好怕！
[LINE_ADVANCE]
　』
[LINE_ADVANCE]
[索爾]
『希莉亞，抓緊我！悠妮，妳
[LINE_ADVANCE]
　也過來！』
[LINE_ADVANCE]
[悠妮]
『‥好！』
[LINE_ADVANCE]
[洛娜]
『‥‥‥！啊，亞雷斯，
[LINE_ADVANCE]
　我頭好昏，‥‥』
[LINE_ADVANCE]
[亞雷斯]
『不要緊吧？來，抓緊我！』
[LINE_ADVANCE]
[洛娜]
『謝謝‥，亞雷斯，你真好‥
[LINE_ADVANCE]
　‥』
[LINE_ADVANCE]
[希爾法]
『約拿老頭啊，我就說嘛，現
[LINE_ADVANCE]
　在的女孩子要比以前大膽多
[LINE_ADVANCE]
　了，連現在這種狀況都可以
[PAGE_BREAK]
　拿來作調情的機會，看來我
[LINE_ADVANCE]
　們都落伍嘍！』
[LINE_ADVANCE]
[約拿]
『希爾法，如果你不想被她們
[LINE_ADVANCE]
　一腳踹下這飛行岩的話，我
[LINE_ADVANCE]
　建議你在我們著陸前最好保
[PAGE_BREAK]
　持安靜‥‥』
[END]
```
