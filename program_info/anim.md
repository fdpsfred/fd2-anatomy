# anim（動畫系統）

動畫大多在 `src/anim/`，分成兩種做法：

- **全螢幕演出**：戰鬥特寫、攻擊法術、劍技、召喚、轉職與結局。離開戰場地圖，用 FIGANI.DAT 的大張人物圖重組整個畫面。
- **地圖上的動畫**：走路、地圖上的法術效果、陣亡、傷害數字與面板滑動。直接在戰場或選單畫面上逐格重畫。

召喚、劍技與地震等演出在 `src/spell/spellcin.c`；劍技與地震的說明見 [spell.md](spell.md)。

## 程式檔案

| 檔案 | 內容 |
|---|---|
| `anicine.c` | 戰鬥特寫、人物滑入、姿勢動畫的播放、法術換目標的滑動、電腦操作的單位使用直線範圍道具的演出、片頭捲動時插入的圖片 |
| `anispell.c` | 攻擊法術的全螢幕演出、轉職演出、兩幕之間的背景捲動、ANI.DAT 的播放 |
| `anisummn.c` | 法術 0x00～0x09 的效果圖。只有烈炎術的 `fd2_tick_cast_anim_blaze` @ 0x262EF 在 `src/gfx/rndscene.c` |
| `anicombt.c` | 地圖上的法術動畫、快速模式的物理攻擊、傷害數字、陣亡動畫、回合橫幅 |
| `aniwalk.c` | 單位走路、面板滑動、把已取走的寶箱改成打開的圖 |
| `aniui.c` | 腳步聲、畫面震動與閃白、單位登場、城鎮選單與商店的動畫 |
| `aniend.c` | 標題畫面與主選單、戰敗畫面、第 21 章隱藏關的解鎖演出、結局 |
| `anidec.c` | ANI.DAT 的解碼，見 [ani.md](../resource_info/ani.md#chunk) |

## 全螢幕演出的共用部分

人物圖的格式、第一段與第二段的分法、每個姿勢的觸發效果，見 [figani.md](../resource_info/figani.md)。
背景與腳下平台怎麼選、怎麼畫，見 [bg.md](../resource_info/bg.md) 與 [tai.md](../resource_info/tai.md)。

| 函式 | 用途 |
|---|---|
| `fd2_play_char_intro_slide_in_anim` @ 0x29164 | 開場：單位用 9 格滑入，每格移動 10 像素，畫面同時由暗變亮。敵軍從左邊進來，其他單位從右邊進來。格與格之間沒有等待 |
| `fd2_play_figani_animation_loop` @ 0x2B659 | 播放施法者姿勢表的第一段，用於法術 0x00～0x09、劍技與召喚；戰鬥特寫不用它 |
| `fd2_step_figani_pose_animation` @ 0x2B9A1 | 循環播放一張姿勢表，每呼叫一次前進一格。進度存在兩個全域變數，由所有呼叫者共用 |
| `fd2_flash_char_hit_sprite` @ 0x2A289 | 名稱有 flash，但不會閃爍：它把單位的小狀態面板重畫到背景緩衝區，敵軍在左下，其他單位在右上。第 25 章戰場陣列第 0x11 格的單位固定畫在左下 |

`fd2_play_figani_animation_loop` 播到觸發效果的姿勢時，扣除施法者的 MP 並重畫他的小狀態面板。
法術 0x00～0x09 與召喚（0x20 以上）這時還會：

- 播放音效庫的第 0 個取樣。
- 把背景與平台染色：0x00～0x03 用紅色，聖光彈、熾天使與風妖精用白色，其他用藍色。
- 接下來 6 格，每格把調色盤第 0 色設成法術的顏色 30 毫秒，再改回黑色。顏色依法術編號查三張 36 bytes 的表：
  `data_fd2_animation_spell_palette_flash_r_table` @ 0x51AAD、`data_fd2_animation_spell_palette_flash_g_table` @ 0x51AD1、
  `data_fd2_animation_spell_palette_flash_b_table` @ 0x51AF5。

## 物理攻擊

玩家的物理攻擊一律播放戰鬥特寫。電腦操作的單位攻擊時看 `data_fd2_ui_game_speed_flag` @ 0x53AF9：0 播放戰鬥特寫，
不是 0 就用快速模式，留在地圖上演出。

**戰鬥特寫** `fd2_play_full_combat_cinematic` @ 0x28A6C：攻擊者滑入後，由 `fd2_execute_combat_hit_cinematic` @ 0x2939D 演出攻擊；
防守者還活著而且能反擊時，雙方對調再演一次。命中時的扣血、震動與閃光見 [figani.md](../resource_info/figani.md#姿勢資料塊)，
分成兩幕時的背景捲動見 [bg.md](../resource_info/bg.md#繪製)。結局的劇情對打也用它，但不計算命中與傷害。

**快速模式**由 `fd2_execute_ai_physical_attack` @ 0x1548E 依序呼叫：

1. `fd2_animate_combat_panels_open` @ 0x1EB05：戰鬥面板用 10 格由小變大，每格 25 毫秒。攻擊者的面板只在防守者能反擊時出現。
2. `fd2_animate_combat_hit_with_hp_drain` @ 0x1E856：演出一次或兩次攻擊，每次先播命中動畫，再逐段縮短 HP 條。
   命中動畫 `fd2_animate_attack_hit_sequence` @ 0x1E98C 依武器類型選圖與音效，每張停 80 毫秒。
   防守者還活著而且能反擊時，雙方對調再呼叫一次。

## 法術 0x00～0x09 的全螢幕演出

`fd2_play_spell_cast_sequence` @ 0x2A6BD 先把召喚與劍技轉給各自的函式，自己只處理火炎術到咒殺術（0x00～0x09）。
玩家施放這些法術一律走這裡；電腦操作的單位只有在 `data_fd2_ui_game_speed_flag` 是 0 時才走這裡，否則改用
[地圖上的法術動畫](#地圖上的法術動畫)。

1. 施法者滑入，播放施法姿勢表的第一段。
2. 開場段：畫面上是施法者與第一個目標，效果圖開始出現。
3. 命中段：每個目標各播一次。命中的目標變色、晃動，HP 分幾次減少；落空的目標照常站著。
   換下一個目標時，`fd2_animate_spell_hit_cinematic` @ 0x2BA22 用 4 格把目前的目標移開，再用 5 格把下一個目標移進來。
4. 收尾段。
5. 染色的背景用 3 格逐漸變淡，再恢復原色，然後回到戰場。

三段的每一格都等 1 個 BIOS tick。咒殺術在開場段之前讓施法者滑出畫面，收尾段之後再滑回來。

效果圖由各法術自己的處理函式畫，依法術編號查 `data_fd2_battle_spell_cast_cinematic_phase_handler_table` @ 0x523B9。
同一個函式在每段以三種階段呼叫：開始（回傳這一段有幾格）、畫在人物後方、畫在人物前方。命中段的前方階段回傳 1 時，
命中的目標扣一次 HP。各法術用哪一筆效果圖與音效庫，見 [fdother.md](../resource_info/fdother.md#法術)。

轟雷術（`fd2_tick_cast_anim_thunderclap` @ 0x26E39）的五顆雷球在開場段散開成圓環，收尾段收回。命中段中有一顆的位置偏高，
是原版的 bug，只影響外觀，見 [known_bugs.md](known_bugs.md)。

## 召喚

`fd2_execute_summon_spell_cast` @ 0x27FC9 的演出順序：

1. 施法者單獨滑入，播放攻擊姿勢表的第一段（不是施法姿勢表）。
2. 施法者用 8 格往右滑出，召喚獸用 9 格從右側滑入，每格等 1 個 BIOS tick。
3. 播放召喚獸的動畫，每格 2 個 BIOS tick。
4. 只有熾天使與暗邪鬼：最後兩張圖交替 11 格，整個畫面同時逐格往目標色靠近。
5. 畫面切回戰場，從目標色用 0x29 步淡回原色，每步 6 毫秒，接著執行法術的效果。

目標色由函式的三個區域陣列以「法術編號 − 0x20」索引，每個值是 0～0x3F：

| 法術 | `palette_r`（0x5254F） | `palette_g`（0x52553） | `palette_b`（0x52557） |
|---|---|---|---|
| 0x20 熾天使 | 0x3F | 0x3F | 0x3F |
| 0x21 風妖精 | 0x33 | 0x39 | 0x3F |
| 0x22 破壞神 | 0x35 | 0x00 | 0x00 |
| 0x23 暗邪鬼 | 0x35 | 0x3A | 0x09 |

括號內是初值在原版資料區的位址。召喚獸的圖與音效庫見 [fdother.md](../resource_info/fdother.md#法術)。

混色由 `fd2_interpolate_palette_range_toward_color` @ 0x286BD（`src/gfx/palette.c`）計算：每個顏色分量是
`(原色 − 目標色) × blend ÷ 0x28 + 目標色`，所以 `blend` 是 0x28 時為原色，0 時為目標色。它只改寫一次調色盤，漸變由呼叫者逐步改變
`blend` 產生。標題畫面 `fd2_title_attract_and_main_menu` @ 0x1F894 也用它在純紅與淡藍白兩種顏色之間轉場。

## 轉職演出

`fd2_play_class_promotion_cinematic` @ 0x2A2E8：舊造型從右側滑入並播放 16 格待機動畫，畫面分 20 步變亮，換成新造型播放 24 格，
再淡出、淡入回原本的畫面。角色後方輪流顯示三張橫條紋圖。

新造型的第一張圖畫在 x 位移 200 的地方（0x2A4FC），
整張圖都在畫面外，所以那一格只有背景；下一格起在位移 0 播放動畫。

## 電腦操作的單位使用直線範圍道具

`fd2_play_figani_char_intro_animation` @ 0x28784 讓單位滑入，播放攻擊姿勢表，再回到戰場。唯一的呼叫者是
`fd2_execute_ai_item_use` @ 0x15055。

程式沒有設定姿勢的起始編號（0x288FB、0x28960），用到的是呼叫者留在暫存器裡的目標數（0x1511C）。因此動畫不是從第 0 個姿勢開始，
有幾個目標就跳過前面幾個姿勢，見 [known_bugs.md](known_bugs.md)。

## 地圖上的法術動畫

輔助法術、恢復法術、道具，以及快速模式下的攻擊法術，都在地圖上演出。碎岩術、地震術、裂地術與傳送術另有自己的演出，
見 [spell.md](spell.md)；其餘由以下四個函式組成，每個都對所有目標同時作用：

| 函式 | 畫面 |
|---|---|
| `fd2_animate_spell_impact_per_target` @ 0x1C4CC | 在每個目標上播放效果圖，每格 1 個 BIOS tick |
| `fd2_animate_status_effect_overlay_flicker` @ 0x1C2DA | 目標在原圖與單色剪影之間閃 5 次，每張 1 個 BIOS tick |
| `fd2_animate_spell_overlay_blink` @ 0x1CD17 | 目標改用 8 色色帶的顏色畫，10 格中逐格輪替，每格 1 個 BIOS tick |
| `fd2_animate_spell_full_screen_flash` @ 0x1CAC7 | 目標在精靈 0x4A 與 0x4B 之間交替 4 輪，每張 90 毫秒，共 720 毫秒 |

先播效果圖，再接另外三種之一：

| 接著播放 | 用於 |
|---|---|
| 剪影 | 恢復、能力上升、解除狀態、附加狀態與行動術，以及效果相同的道具 |
| 色帶 | 火炎術、烈炎術、炎龍術、天火術、聖光彈，以及使用效果是 0x14、0x18 的道具 |
| 兩張精靈交替 | 電擊術、落雷術、轟雷術、神雷術、熾天使，以及使用效果是 0x15 的道具 |
| 沒有 | 咒殺術 |

使用效果的編號見 [item_effect.md](../assets/tables/item_effect.md)。

效果圖取自 `data_fd2_resource_effect_sheet_ptr` @ 0x53AD1。`fd2_animate_spell_impact_per_target` 有三個以法術編號
（0x00～0x20）索引的區域陣列：`first_sprite`（起始圖，初值在 0x51F33）、`frame_count`（格數，初值在 0x51F54）與
`frame0_sfx`（第 0 格播放的音效，0 表示不播，初值在 0x51F75）。部分法術在之後的格另外播放音效：

| 法術 | 格 | 音效 |
|---|---|---|
| 0x08 聖光彈 | 3、6 | 0x0A |
| 0x09 咒殺術 | 0x0F、0x13 | 0x0F |
| 0x12 魔鎧術 | 4 | 7 |
| 0x13 風行術 | 3、6 | 8 |
| 0x16 封咒術 | 7 | 3 |
| 0x19 行動術 | 3、6 | 5 |

色帶的起點色號取自 `fd2_animate_spell_overlay_blink` 的區域陣列 `color_base`（0x00～0x1D，初值在 0x52006）。

剪影永遠是顏色 0xC8。`fd2_animate_status_effect_overlay_flicker` 雖然有依法術編號選顏色的陣列 `color_template`（初值在 0x51F15），
但畫剪影的 `fd2_tile_blit_24x24_solid_color` @ 0x4DDD7 不讀這個參數，而是拿緩衝區列寬 0x1C8 的低位 byte 當顏色（0x4DDEB-0x4DDEE），
所以這個陣列對畫面沒有作用。

## 陣亡動畫

`fd2_play_death_animation_and_mark_dead` @ 0x1DB65：

- 先收集 HP 為 0、還沒標記陣亡，而且在戰場視窗附近的單位（左、右、上各多一格，下多兩格，0x1DBB0-0x1DBE5）。
  一個都沒有時，只把所有 HP 為 0 的單位標記陣亡就返回。
- 第一段 13 格：HP 為 0 的單位每格轉一個方向。結束後把所有 HP 為 0 的單位標記陣亡。標記是把整個 `flags` 寫成
  `CHARFLAG_DEAD`（0x1DC61、0x1DD4C），其他旗標一併清掉。
- 第二段 12 格：播放陣亡音效，在每個收集到的位置畫 `data_fd2_ui_anim_sprite_sheet_ptr` @ 0x53A81 的第 0x44 張起的 12 張圖。
  前 6 格疊在上一格上面，後 6 格先還原成沒有陣亡單位的畫面再畫。
- 兩段的每一格都等 1 個 BIOS tick。

## 面板滑動

這些滑動在格與格之間都沒有等待，速度由執行速度決定。

| 函式 | 用途 |
|---|---|
| `fd2_slide_panel_down_step` @ 0x1974C | 畫面下方對話面板滑動的一格，滑入與滑出共用：還原背景，把 310×86 的面板貼到指定的列，再送出整個畫面 |
| `fd2_render_status_screen_slide_frame` @ 0x18409 | 角色狀態畫面三個面板滑動的一格。畫格 0 是定位，數字越大離開越遠：左上面板從畫格 7 起往左移，右上面板從畫格 4 起往上移、畫格 9 起不畫，下方面板從畫格 1 起往下移、畫格 6 起不畫 |
| `fd2_slide_panel_up_partial_step` @ 0x1839B | 只把狀態畫面的下方面板貼到指定的列，超出畫面底部的列不畫；不還原背景，也不送出畫面 |

隊伍狀態總覽 `fd2_open_party_status_overview_screen` @ 0x1B1E7 以畫格 0～0xB 滑入、0xB～0 滑出，每格由四個函式各畫一個面板。
畫格數字越大越接近定位：

| 面板 | 函式 | 從哪一格起看得到 | 從哪一格起在定位 |
|---|---|---|---|
| 主面板，滑入 | `fd2_slide_panel_step_right_main` @ 0x1AF99 | 0 | 4 |
| 主面板，滑出 | `fd2_slide_panel_step_left_main` @ 0x1AF1E | 0 | 4 |
| 上方 | `fd2_slide_panel_step_top_small` @ 0x1B019 | 3 | 7 |
| 下方寬條 | `fd2_slide_panel_step_bottom_main` @ 0x1B0AD | 6 | 9 |
| 下方金錢窄條 | `fd2_slide_panel_step_bottom_small` @ 0x1B14B | 9 | 不會到達 |

金錢窄條滑到第 0xB0 列就結束，等待按鍵的畫面卻把它畫在第 0xAC 列，所以開關時會跳動 4 列；下方兩個面板也各少畫一格。
這是原版的 bug，只影響外觀，見 [known_bugs.md](known_bugs.md)。

## 結局的角色介紹

`fd2_play_final_chapter_30_ending` @ 0x2C405 從隊伍的最後一位往前逐一介紹，最後兩張固定是名單第 0 位與第 1 位的隊員。
每人先滑入並播放攻擊姿勢表的第一段，再進入文字畫面。文字畫面播 220 個 BIOS tick；最後一張播 440 個，後半換成結尾文字。

按任意鍵不會中斷目前這張，而是在它播完後直接跳到最後一張；在最後一張按鍵會讓它重播一次。這是原版的 bug，
見 [known_bugs.md](known_bugs.md)。

## 待機回復

`fd2_ai_pass_turn_with_heal` @ 0x13FD4（`src/battle/btl_aitg.c`）用在兩種情形：電腦操作的單位沒有行動也沒有移動，或玩家的單位沒有移動就選
「待機」。單位的 HP 未滿，而且沒有中毒也沒有麻痺時，鏡頭移到單位身上，播放回復音效，單位閃一次剪影，HP 回復最大值的五分之一，
不超過上限。電腦操作的單位何時會走到這裡，見 [battle.md](battle.md)。
