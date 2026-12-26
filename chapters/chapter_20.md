# 第 20 章 — 死亡般的沈寂

一行人穿越死之沼澤，遇見忍者謝多與亞述森林的精靈被「死亡骷髏」的殺手與看不見的沼澤怪物圍攻，於是出手相助。精靈是奉命向哈斯米爾求援的：
黑暗軍正準備進攻聖靈之塔。戰後謝多加入隊伍，眾人趕往亞述森林。夠快結束戰鬥時，還會遇到從敵軍手中逃出來的魔族戰士達克塞。

## 加入角色

| 角色 | 時機 | 條件 |
|---|---|---|
| 謝多 (0x19) | 開戰時就在戰場上，由玩家操作；結尾加入隊伍（0x23FF1） | 無條件；他陣亡就戰敗，所以過關時一定還活著 |
| 達克塞 (0x1C) | 結尾加入隊伍（0x240BE） | 在第 15 回合以內過關（0x23FFE） |

謝多先加入名單，再寫回戰場上的狀態，所以他在這一章得到的等級、經驗值與道具都會保留。達克塞的資料依角色基礎值新建：等級 10，裝備毒爪 (0x41) 與
妖魔鬥服 (0xB0)；下面出場紀錄中的等級 5 只屬於結尾演出用的單位，不會帶進隊伍。

## 敵人配置

出場紀錄在 FDFIELD.DAT 第 58 筆，共 70 筆。各出場群組的時機：

- 群組 0：載入戰場時。戰鬥中的單位全部在這一組，這一章沒有援軍。
- 群組 1：只有達克塞。第 15 回合以內過關時，由結尾函式放置（0x2400D），不參加戰鬥。

紀錄 68～69 是盜賊 (0x60)，群組是 0xFF，沒有任何函式放置，只是填滿名單的空位，見 [cut_content 的排除清單](../cut_content/_index.md#排除清單)。

表中的 AI 類別 0 會主動找對手攻擊；2 移動後打得到對手才出擊，否則留在原地；3 打不到對手時走向指定的角色，見
[battle.md](../program_info/battle.md#ai-類別)。單位的數值見 [enemies.md](../assets/enemies.md)。

敵方：

| 出場群組 | 紀錄 | 單位 | 等級 | 數量 | AI 類別 |
|---|---|---|---|---|---|
| 0 | 0～19 | 沼澤怪物 (0x79) | 10 | 20 | 2 |
| 0 | 20～27 | 黑暗殺手 (0x63) | 11 | 8 | 0 |
| 0 | 28～35 | 武術家 (0x64) | 11 | 8 | 0 |
| 0 | 45～48 | 黑暗騎士 (0x55) | 13 | 4 | 2 |
| 0 | 49～52 | 狂戰士 (0x51) | 10 | 4 | 2 |
| 0 | 53～54 | 狙擊手 (0x59) | 12 | 2 | 2 |
| 0 | 55～56 | 巫師 (0x5C) | 12 | 2 | 2 |
| 0 | 57～58 | 大祭師 (0x5F) | 12 | 2 | 2 |
| 0 | 59～62 | 黑暗殺手 (0x63) | 11 | 4 | 2 |
| 0 | 63～66 | 武術家 (0x64) | 11 | 4 | 2 |
| 1 | 67 | 達克塞 (0x1C)，只在結尾登場 | 5 | 1 | 0 |

友軍（由電腦操作）：

| 出場群組 | 紀錄 | 單位 | 等級 | 數量 | AI 類別 |
|---|---|---|---|---|---|
| 0 | 37～44 | 精靈 (0x48) | 13 | 8 | 3，走向謝多 |

我方（由玩家操作）：

| 出場群組 | 紀錄 | 單位 | 等級 | 數量 |
|---|---|---|---|---|
| 0 | 36 | 謝多 (0x19) | 7 | 1 |

戰場上的單位編號：0～0xF 是我方隊員（隊伍不足 16 人時，最後面的編號空著，0x10AF6），之後依紀錄的順序，0x10～0x23 是沼澤怪物，0x24～0x33 是主動進攻的
黑暗殺手與武術家，0x34 是謝多，0x35～0x3C 是精靈，0x3D～0x52 是其餘敵人，0x53 是達克塞。

## 寶物

| 寶物 | 位置 | 種類 | 內容 |
|---|---|---|---|
| 0 | (18,13) | 寶箱 | 特殊裝甲 (0xB5) |
| 1 | (15,18) | 寶箱 | 雷神手臂 (0x4A) |
| 2 | (9,29) | 寶箱 | 水晶粒 (0xCF) |
| 3 | (10,29) | 寶箱 | 鑽石 (0xCC) |
| 4 | (0,27) | 寶箱 | 神聖之水 (0xC3) |
| 5 | (2,3) | 寶箱 | 30000 元 |
| 6 | (31,17) | 寶箱 | 速度藥水 (0xC8) |
| 7 | (30,7) | 埋藏 | 暗之眼 (0xD4) |

暗之眼是第 21 章換取天空之鑰的六件材料之一，見[第 21 章](chapter_21.md)。它埋在地下，地圖上看不出來；開戰時有一名狂戰士（紀錄 49）站在那一格。

擊倒單位：

| 紀錄 | 單位 | 掉落 |
|---|---|---|
| 36 | 謝多 (0x19) | 對話第 1 頁 |
| 37～44 | 精靈 (0x48) | 依序是對話第 2～9 頁，每人一頁 |
| 46 | 黑暗騎士 (0x55) | 鑽石 (0xCC) |
| 49 | 狂戰士 (0x51) | 大地之劍 (0x09) |
| 50 | 狂戰士 (0x51) | 神聖之水 (0xC3) |
| 53 | 狙擊手 (0x59) | 18000 元 |
| 57 | 大祭師 (0x5F) | 退麻劑 (0xC5) |
| 60 | 黑暗殺手 (0x63) | 力量藥水 (0xC6) |
| 63 | 武術家 (0x64) | 神聖之水 (0xC3) |
| 66 | 武術家 (0x64) | 25000 元 |

## 商店

出戰前的城鎮（`data_fd2_chapter_town_metadata_table` 第 18 筆）：

- **武器店**：忍者刀 (0x12)、黃金之戟 (0x1A)、閃電鎚 (0x26)、十字弓 (0x61)、封咒杖 (0x39)、碎岩爪 (0x43)、神祕裝 (0x8B)、血環甲 (0x96)、黑暗之袍 (0xAA)、銀鎧甲 (0x9D)、妖魔鬥服 (0xB0)
- **道具店**：回復劑 (0xC1)、再生藥 (0xC2)、神聖之水 (0xC3)、解毒劑 (0xC4)、退麻劑 (0xC5)
- **神秘商店**（游標停在道具店時按 Shift+F9）：神聖之水 (0xC3)、水晶粒 (0xCF)

## 特殊機制

- **勝敗條件**：打倒沼澤怪物以外的 38 名敵人就過關。索爾或謝多陣亡，或 8 名精靈全部陣亡，就戰敗。見 [field.md](../program_info/field.md#各章的條件)。
- **達克塞的期限**：最後一名敵人要在第 15 回合結束之前倒下，友軍與敵方行動時倒下的也算；回合數要到敵方行動完才加 1（0x1A5B9）。
- **看不見的沼澤怪物**：牠們的地圖小圖是空白的，地形資訊、狀態畫面、全地圖縮圖與戰況的敵方人數也都不顯示牠們，選擇攻擊目標時游標不會自動移過去，見
  [races.md](../assets/races.md)。
- **沼澤怪物離不開沼澤**：牠們的職業只能走進地形類別 4，也就是只出現在這一章的沼澤，移動力是 4，武器毒爪只打得到相鄰的格子。站在離沼澤兩格以上的地方就不會被攻擊。
  各職業的移動成本見 [movement_cost.md](../assets/tables/movement_cost.md)。
- **悠妮必須出場**：隊伍超過 16 人時要選擇出戰的隊員，沒有選悠妮就不能出戰（0x31C79）。她會排在單位 1，結尾走向達克塞的就是她，見
  [util.md](../program_info/util.md#出戰編成畫面的工具)。
- **原版 bug**：沼澤怪物的毒爪沒有打中時，也可能讓對方中毒，見 [known_bugs.md](../program_info/known_bugs.md#8-沒有打中也會中毒)。
- **原版 bug**：敵人被精靈打倒，或死於中毒時，身上的道具與金錢拿不到，見 known_bugs.md 的
  [第 7 項](../program_info/known_bugs.md#7-友軍打倒敵人時道具與金錢消失)與[第 5 項](../program_info/known_bugs.md#5-敵人死於中毒時不處理掉落)。
- **原版 bug**：精靈攻擊敵人時，偶爾會讓那個敵人連升數級，見 [known_bugs.md](../program_info/known_bugs.md#13-友軍攻擊使敵人升級)。
- **原版 bug**：巫師可能整回合站著不動，見 [known_bugs.md](../program_info/known_bugs.md#25-電腦的三種行動同分時什麼都不做)。
- **原版 bug**：哈諾或巴拿羅西亞沒有加入隊伍時，他們的台詞（哈諾在第 0 頁，巴拿羅西亞在第 11、14、16 頁）會顯示索爾的頭像，見
  [known_bugs.md](../program_info/known_bugs.md#33-說話者不在隊伍中時頭像變成索爾)。

## 程式流程

### 函式

| 用途 | 函式 | 大小 |
|---|---|---|
| 開場 | `fd2_chapter_19_20_21_init_shared` @ 0x33674 | 10 bytes |
| 結尾 | `fd2_chapter_20_end` @ 0x23E74 | 646 bytes |

開場函式由第 19、20、21 章共用。編譯器把各函式相同的指令合併，所以它只有兩個指令，接著跳進第 13 章的開場函式（0x33470）；共用的部分不算在上面的大小內。

### 開場函式

1. `fd2_init_battle_state_for_chapter` 載入戰場，放好我方隊員與群組 0。
2. 顯示第 0 頁：眾人聽到打鬥聲，發現謝多與精靈被圍攻，決定上前相助。
3. `fd2_pan_cursor_to_char(0)` 把游標移到索爾身上。

### 結尾函式

1. `fd2_play_palette_fade_to_black` 讓畫面變暗，`fd2_clear_all_chars_acted_flag` 清除所有單位的「已行動」旗標。
2. 把單位 0～0xF（我方隊員）排到右邊，面向左方；單位 0x34～0x3C（謝多與精靈）排到左邊，面向右方。位置取自
   `data_fd2_chapter_ch20_end_scene1_char_pos_x_table` @ 0x521F6、`data_fd2_chapter_ch20_end_scene1_char_pos_y_table` @ 0x52206（各 16 bytes）與
   `data_fd2_chapter_ch20_end_scene2_char_pos_x_table` @ 0x52216、`data_fd2_chapter_ch20_end_scene2_char_pos_y_table` @ 0x5221F（各 9 bytes）。
3. 視窗左上角與游標移到 (26,31)，重畫戰場，`fd2_play_palette_fade_in` 恢復亮度，再停 200 毫秒。
4. 顯示第 11 頁：精靈說明黑暗軍要進攻聖靈之塔，眾人答應前往亞述森林增援。
5. `fd2_cutscene_event_trigger(0x3B)`：還活著的精靈都走到最下面的精靈所在的那一列，再往左走出畫面。
6. 顯示第 12 頁：謝多決定同行。
7. `fd2_init_runtime_char_from_base_growth(0x19)` 把謝多加入隊伍名單，`fd2_save_runtime_char_to_template` 再把戰場上的狀態寫回名單。
8. 回合數不超過 15 時（0x23FFE）演出達克塞加入：
   - `fd2_place_spawn_group_and_dump_tmp(1)` 把達克塞放在 (25,36)，`fd2_cutscene_event_trigger(0x3C)` 讓他往右走 5 格進入畫面。
   - 顯示第 14 頁，`fd2_cutscene_event_trigger(0x3D)`：悠妮（單位 1）往左走 1 格，靠近達克塞。
   - 顯示第 15 頁，`fd2_cutscene_event_trigger(0x3E)`：悠妮轉身朝右，面向同伴。
   - 顯示第 16 頁：悠妮轉述達克塞的來歷，索爾答應讓他加入。`fd2_init_runtime_char_from_base_growth(0x1C)` 把達克塞加入隊伍名單。
9. 顯示第 13 頁：眾人動身趕往亞述森林。這一頁不論達克塞有沒有加入都會顯示。
10. `data_fd2_chapter_current_chapter_id` 加 1，進入第 21 章。

### 對話頁的來源

本章的對話是 FDTXT.DAT 第 20 筆，共 17 頁，每一頁都有機會顯示。「位址」是傳入頁碼的指令：

| 頁 | 顯示的時機 | 位址 |
|---|---|---|
| 0 | 開場函式 | 0x33464 |
| 1 | 謝多被打倒，之後戰敗 | 0x1AC42 |
| 2～9 | 精靈（單位 0x35～0x3C）被打倒，每人一頁 | 0x1AC42 |
| 10 | 8 名精靈全部陣亡，勝敗判定函式顯示後戰敗 | 0x209BA |
| 11、12 | 結尾函式 | 0x23F9A、0x23FD5 |
| 13 | 結尾函式，最後一頁 | 0x240DD |
| 14、15、16 | 結尾函式，第 15 回合以內過關才有 | 0x24036、0x24071、0x240AC |

第 1～9 頁由掉落物直接顯示，不經過事件函式；死於中毒時不顯示（0x1A941）。

## 事件

戰場設定是 FDFIELD.DAT 第 58 筆，沒有回合、踩格、調查寶物格與擊倒單位的事件。觸發的方式見
[field.md](../program_info/field.md#劇情事件怎麼觸發)。

## 對話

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
