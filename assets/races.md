# 種族（race_id）

單位的種族編號是 `runtime_char` +0x1F 的 `race_id`，常數是 `src/include/common.h` 的 `enum race_id`。編號來自兩張
基礎資料表每筆的第一個 byte：角色取自 [`data_fd2_battle_character_base_table`](tables/character_base.md)（0x61DA1），
編號 0x44 以上的單位取自 [`data_fd2_battle_enemy_data_table`](tables/enemy_data.md)（0x61AF9）。

單位登上戰場時由 `fd2_init_runtime_char_for_battle @ 0x10C50` 複製，角色加入隊伍時由
`fd2_init_runtime_char_from_base_growth @ 0x112A5` 複製。轉職不會改變種族。

## 種族一覽

種族名稱是 FDTXT.DAT 第 0 筆的第 `race_id` + 0x8C 頁，顯示在狀態畫面（0x181FB）與教會的復活名單（0x30ADA）。

| 編號 | 種族 | 識別字 | 角色 | 其他單位 |
|---|---|---|---|---|
| 0x01 | 人類 | `RACE_HUMAN` | 索爾、哈諾、鐵諾、哈瓦特、亞雷斯、洛娜、萊汀、蘭斯洛特、希莉亞、悠妮、瑪琳、索菲亞、凱麗、蜜蒂、羅德曼、莎拉、約拿、卡里斯 | 士兵、騎兵、傭兵、惡魔、精英戰士、鎧甲武士、黑暗戰士、狂戰士、突擊騎兵、地獄騎士、黑暗騎士、龍騎士、弓箭手、黑暗射手、狙擊手、魔法師、黑暗法師、巫師、僧侶、黑暗僧侶、大祭師、盜賊、盜賊頭目、影之忍者、黑暗殺手、武術家、黑暗鬥士、卡特那、萊汀、薩卡、瑪爾、女村民、男村民、卡納恩三世 |
| 0x02 | 精靈 | `RACE_ELF` | 貝克威、珊、羅蘭、希爾法 | 精靈 |
| 0x03 | 豹人 | `RACE_LEOPARDFOLK` | 塞可邦勒、謝多 | 豹人 |
| 0x04 | 龍人 | `RACE_DRAGONKIN` | 凱拉斯、米亞斯多德、聖寇拉斯、巴拿羅西亞 | 龍人、龍人戰士、龍人法師 |
| 0x05 | 魔族 | `RACE_DEMON` | 達克塞、亞齊梅吉 | 魔鬼、惡魔、大惡魔 |
| 0x06 | 機械 | `RACE_MACHINE` | 蓋亞、渥德 | 機甲兵、機甲突擊兵、光束砲座、機甲射手、機甲守衛、機甲隊長 |
| 0x07 | 元素 | `RACE_ELEMENTAL` | （無） | 地魔神、水魔神、風魔神、火魔神 |
| 0x08 | 獸人 | `RACE_ORC` | （無） | 獸人、獸人隊長 |
| 0x09 | 其他 | `RACE_OTHER` | （無） | 沼澤怪物、空魔神 |
| 0x0A | 龍 | `RACE_DRAGON` | （無） | 火龍、雷龍、暗黑龍 |

「其他單位」是編號 0x44 以上的單位，包含友軍與敵人；同名的單位只列一次，名稱頁空白的單位不列。名稱頁空白的有六個：
0x4B、0x84 的種族是人類，0x80～0x83 是其他。

有兩處從名稱看不出來：

- 五個魔神的種族並不相同，地、水、風、火魔神是元素，空魔神是其他。
- 叫「惡魔」的單位有兩個，0x4A 的種族是人類，0x6D 才是魔族。0x4A 沒有出現在任何一章的出場紀錄中。

## 種族的影響

程式只對三個種族有特別處理。

**龍人與魔族會飛行**：這兩個種族的單位和職業是龍騎士的單位一樣，算是飛行單位，只有達克塞例外
（`fd2_check_char_is_flying @ 0x1F183`）。飛行對地形修正與法術的影響見
[`battle.md`](../program_info/battle.md)，對移動的影響見 [`pathfind.md`](../program_info/pathfind.md)，
對戰鬥動畫背景與地形底座的影響見 [`tai.md`](../resource_info/tai.md#選用哪一張)。

**龍不當成一般單位顯示**：下列各處都會略過種族是龍的單位。沼澤怪物的種族雖然不是龍，也在同樣的地方依單位編號略過。

| 函式 | 對龍的處理 |
|---|---|
| `fd2_game_main_loop @ 0x117E7` | 游標停在龍身上時，按空白鍵或 Enter 不會開啟行動選單或狀態畫面（0x11905），按 F2 或 Home 也不會開啟狀態畫面（0x11A09） |
| `fd2_count_active_chars_for_team_filter @ 0x1B5F1` | 戰況畫面的各隊人數不計入龍（0x1B634） |
| `fd2_open_tactical_overview_zoom @ 0x2000A` | 全地圖縮圖不標出龍的位置（0x20246） |
| `fd2_render_terrain_info_hud_panel @ 0x1ACF3` | 地形資訊面板不顯示友軍的龍的圖像與 HP（0x1AE37）；敵方的龍照常顯示，沼澤怪物則不分隊伍都不顯示 |
