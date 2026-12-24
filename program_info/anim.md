# anim（動畫系統）

戰鬥、法術、必殺技、召喚與過場的所有動畫都由 `anim/` 這組模組驅動。核心是把
FIGANI / 精靈圖 byte-stream 逐格合成到工作緩衝區，再以 mode-13h blit 推到螢幕，並在
特定 frame 插入 SFX、MP 扣除與 VGA palette 特效。

## 驗證對象

**src**：`anim/anicine.c`、`anim/anidec.c`、`anim/aniend.c`、`anim/anispell.c`、
`anim/aniui.c`、`anim/aniwalk.c`、`anim/anicombt.c`、`anim/anisummn.c`

**主要 Ghidra 對象**（名稱@位址，即時核對）：

- `fd2_play_figani_animation_loop @ 0x2B659` — FIGANI pose-stream 主播放器
- `fd2_step_figani_pose_animation @ 0x2B9A1` — 單一 pose 的 sub-frame stepper
- `fd2_load_figani_sfx_bank @ 0x2BC9A` — 由 FIGANI header 取 FDOTHER.DAT SFX bank
- `fd2_play_char_intro_slide_in_anim @ 0x29164` — 角色登場滑入
- `fd2_flash_char_hit_sprite @ 0x2A289` — 施法／受擊閃光疊層
- `fd2_animate_spell_impact_per_target @ 0x1C4CC`、`fd2_animate_spell_full_screen_flash @ 0x1CAC7`、
  `fd2_animate_spell_overlay_blink @ 0x1CD17` — 法術視覺三段
- `fd2_execute_summon_spell_cast @ 0x27FC9`、`fd2_interpolate_palette_range_toward_color @ 0x286BD` — 召喚 palette FX
- `fd2_play_death_animation_and_mark_dead @ 0x1DB65` — 死亡／消散動畫
- `fd2_slide_panel_down_step @ 0x1974C`、`fd2_slide_panel_up_partial_step @ 0x1839B`、
  `fd2_render_status_screen_slide_frame @ 0x18409` — 面板滑動
- `fd2_ai_pass_turn_with_heal @ 0x13FD4` — 待機回復動畫

**主要資料表**：`data_fd2_animation_spell_impact_first_sprite_table @ 0x51F33`、
`data_fd2_animation_spell_frame_count_table @ 0x51F54`、
`data_fd2_animation_spell_sfx_id_table @ 0x51F75`、
`data_fd2_animation_spell_overlay_blink_color_base_table @ 0x52006`、
`data_fd2_animation_spell_palette_flash_r_table @ 0x51AAD`（`_g_table @ 0x51AD1`、`_b_table @ 0x51AF5`）、
`data_fd2_ui_anim_sprite_sheet_ptr @ 0x53A81`、`data_fd2_vga_palette_data_ptr @ 0x53A65`

**相關資源檔**：FIGANI.DAT（格式正典見 `resource_info/figani.md`）、TAI.DAT、BG.DAT、
FDOTHER.DAT、FDSHAP.DAT。

## FIGANI 必殺技／召喚 pose-stream 播放

`fd2_play_figani_animation_loop @ 0x2B659` 是所有特殊攻擊與召喚視覺的核心 pose 迭代器。
它讀 caster FIGANI byte-stream（迴圈上界 = caster_figani 的 header byte +2），逐 pose 播放，
target FIGANI 作為包覆的伴隨 pose：

- pose entry 三個關鍵欄位：`+4` type（1 = 施法幀）、`+5` sfx_hook_id（0 = 無）、`+6` sub-frame 數。
  完整 FIGANI header／pose byte layout、idx 公式（`portrait_id × 3 + {0 basic / 1 extended / 2 placeholder}`）
  與 entry 分布見 `resource_info/figani.md`。
- 當 spell_id 屬 `0x18`（必殺技）或 `0x1C..0x1E`（特殊技）且 pose 有 sfx hook 時，播放該 hook 音效。
- pose type == 1（施法幀）：扣施法者 MP（`fd2_deduct_caster_mp`）、`fd2_flash_char_hit_sprite`
  施法閃光；若 spell_id `< 10` 或 `> 0x1F`，以 remap 表（來源 `data_fd2_graphics_palette_remap_tables_base @ 0x53A6D`）
  對背景做兩次 palette-remap blit（座標 (0, 0x32) 與 (0xA4, 0x9D)），並把 `palette_write_countdown` 設 6。
- 每個 sub-frame：還原背景 → 依施法者 `bTeam` 決定 caster／target sprite 疊放順序合成 → flush 到 0xA0000。
  `palette_write_countdown > 0` 期間，由三張相鄰的表 `data_fd2_animation_spell_palette_flash_r_table @ 0x51AAD`、
  `_g_table @ 0x51AD1`、`_b_table @ 0x51AF5`（各 36 bytes）取該 spell_id 的 RGB 寫 VGA palette index 0
  作為施法高光，延遲後復原。

| 位址 | 名稱 | 角色 |
|---|---|---|
| `0x2B659` | `fd2_play_figani_animation_loop` | pose 主迭代器 |
| `0x2B9A1` | `fd2_step_figani_pose_animation` | 單 pose 的 sub-frame stepper |
| `0x2BC9A` | `fd2_load_figani_sfx_bank` | FIGANI header +4 byte 經 6-byte lut 換 FDOTHER.DAT entry，載入 SFX bank |
| `0x29164` | `fd2_play_char_intro_slide_in_anim` | 9-frame 角色登場（每幀水平滑入 10px，palette 減亮量由 0x30 降到 0 而漸亮；隊伍非 0 由右往左滑、用合成工作區左半邊，隊伍 0 由左往右滑、用右半邊）|
| `0x2A289` | `fd2_flash_char_hit_sprite` | 依 team 選螢幕位置（enemy 0xC080／ally 0x5AB，ch24 char 0x11 例外）畫受擊高光 |

## 法術視覺三段管線

大型攻擊法術以三個 animator 疊出完整視覺，皆對 target 陣列逐目標作用：

| 位址 | 名稱 | 用途 |
|---|---|---|
| `0x1C4CC` | `fd2_animate_spell_impact_per_target` | 最常用的命中動畫：逐 frame、逐 target 貼精靈幀 |
| `0x1CAC7` | `fd2_animate_spell_full_screen_flash` | 先合成兩張戰場視窗畫面（目標改畫成精靈 0x4A 的一張在工作區、0x4B 的一張在 malloc 的緩衝區），再交替複製到畫面 4 輪，每張停 90 ms，總長約 720 ms |
| `0x1CD17` | `fd2_animate_spell_overlay_blink` | 10 個畫格，把視窗內每個目標的圖像改畫成 8 色色帶中的顏色並逐格輪替色帶（旋轉量依序為 7～0、7、6），最後還原畫面 |

`fd2_animate_spell_impact_per_target` 由三張平行 byte-table 驅動（spell_id 0..35 索引）：

- `data_fd2_animation_spell_impact_first_sprite_table @ 0x51F33` — sprite frame 起始偏移
- `data_fd2_animation_spell_frame_count_table @ 0x51F54` — 動畫 frame 數
- `data_fd2_animation_spell_sfx_id_table @ 0x51F75` — 主 SFX 觸發 frame（frame 0 觸發；值為 0 表無）

`fd2_animate_spell_overlay_blink` 的 8 色色帶起點色號依法術編號（0x00～0x1D）取自
`data_fd2_animation_spell_overlay_blink_color_base_table @ 0x52006`。

impact loop 另對特定法術在特定 frame 排額外 SFX：spell 0x16（frame 7 → SFX 3）、
0x19（frame 3/6 → 5）、0x12（frame 4 → 7）、0x13（frame 3/6 → 8）、0x08（frame 3/6 → 0xA）、
0x09（frame 0xF/0x13 → 0xF）。

## 召喚 palette-cycle FX

`fd2_execute_summon_spell_cast @ 0x27FC9` 處理召喚系法術
0x20（熾天使）／0x21（風妖精）／0x22（破壞神）／0x23（暗邪鬼），有多階段動畫、per-summon
SFX 掛勾與家族專屬結算。每個召喚的目標色由函式的三個區域陣列以 `spell_id - 0x20` 索引
（括號內是初值在原版資料區的位址）：

- `palette_r`（0x5254F）= `{3F, 33, 35, 35}`
- `palette_g`（0x52553）= `{3F, 39, 00, 3A}`
- `palette_b`（0x52557）= `{3F, 3F, 00, 09}`

第四個區域陣列 `sfx_bank_index`（0x5255B）= `{5B, 5C, 5D, 5E}`
不是 RGB 表，而是各召喚 SFX bank 的 FDOTHER.DAT entry index。

`fd2_interpolate_palette_range_toward_color @ 0x286BD` 是一個 palette-range 線性內插原語：
對 palette index 區間 `[start_idx, end_idx)`，把原始 palette（`data_fd2_vga_palette_data_ptr @ 0x53A65`）
朝目標色 (R, G, B) 混合，係數為 `blend / 0x28`（blend = 0x28 → 純原色，blend = 0 → 純目標色），
經 DAC port 0x3C8/0x3C9 寫入。它本身只做一趟寫入，動畫的「逐幀漸變」由呼叫端的迴圈負責：召喚的
strobe 段以 blend 由 0x28 每步 -4 呼叫它，收尾的淡入段以 blend 0..0x28（共 0x29 次、涵蓋整段
palette 範圍 [0, 0xFF)）逐幀呼叫產生召喚色淡入。標題／主選單畫面
`fd2_title_attract_and_main_menu @ 0x1F894`（標題吸引 cinematic + 主選單，重用結局／credit 美術，
main 每次回到頂層都會執行）也用它做紅／青 tint 漸變。

## 死亡／消散動畫

`fd2_play_death_animation_and_mark_dead @ 0x1DB65`：

- 先掃描全部戰場單位，收集 HP 為 0、`flags` 的 `CHARFLAG_DEAD` 尚未設、而且在戰場視窗附近（左右各多一格、上多一格、下多兩格，
  0x1DBB0-0x1DBE5）的角色。一個都沒有時，把所有 HP 為 0 的單位標記死亡就返回，不演出。
- 第一段 13 個畫格：重畫圖塊與未標記死亡的單位，HP 為 0 的單位面向設成 `畫格 % 4`（0x1DD09-0x1DD17），每格轉一個方向；
  之後把所有 HP 為 0 的單位標記死亡。標記是把整個 `flags` 寫成 `CHARFLAG_DEAD`（0x1DC61、0x1DD4C），其他旗標一併清掉。
- 第二段 12 個畫格：先播死亡音效 `COMMON_SFX_DEATH`，再於每個收集到的位置畫死亡精靈，取自 `data_fd2_ui_anim_sprite_sheet_ptr @ 0x53A81`
  的第 `UI_SPRITE_DEATH_ANIM_FIRST`（0x44）+ 畫格 張。畫格 0～5 直接疊在前一格上；畫格 6～11 每格先還原成沒有陣亡單位的畫面。
- 兩段的每個畫格都等 1 個 BIOS tick。

## 面板／對話框滑動動畫

| 位址 | 名稱 | 用途 |
|---|---|---|
| `0x1974C` | `fd2_slide_panel_down_step` | 章節 portrait／對話面板的單幀滿版滑動：還原背景 snapshot、複製至多 0x56 列（每列 310 bytes）、把整張 320x200 workspace flush 到 VRAM；方向無關，caller 逐幀驅動 y_offset 做 slide-in／slide-out。城鎮選單、對話、商店、轉職、status 皆用它 |
| `0x1839B` | `fd2_slide_panel_up_partial_step` | 狀態畫面下方面板的一步：把至多 0x66 列（每列 310 bytes，超出畫面底的列裁掉）複製進 workspace 的指定列，不還原背景也不 flush；`fd2_render_status_screen_slide_frame` 與 `fd2_open_char_status_screen` 每格呼叫一次 |
| `0x18409` | `fd2_render_status_screen_slide_frame` | 狀態畫面三個面板 12-frame 滑動的一幀（frame 0..0xB）：隨 frame 增加，左上面板往左滑出（frame 7 起移動）、右上面板往上滑出（frame 4 起移動，frame ≥ 9 不畫）、下方面板往下滑出（frame < 6 才畫）；caller 驅動 intro 0xB→0 或 outro 0→0xB |

左／右面板的 layer painter（`fd2_paint_status_panel_layer_left @ 0x182AD`、
`fd2_paint_status_panel_layer_right @ 0x18312`）位於 `gfx/rndstat.c`，屬 gfx 模組，見 `gfx.md`。

## 其他動畫函數族

- `anidec.c`：ANI 檔的 chunk-based frame decoder（`fd2_ani_decoder_*`：palette／pixels（整個像素輸出區）／sparse 各類 chunk opcode）。
- `aniui.c`：城鎮／UI 動畫（金錢增減滾動、商店卷動、螢幕震動、入隊 appear 特效、白光 palette pulse）。
- `aniwalk.c`：角色四方向走一步（`fd2_walk_step_up/down/left/right`）與沿路徑走的
  `fd2_walk_path_animation_loop`，以及 tile 事件動畫 tick。
- `anisummn.c`：法術 0x00～0x09 的施法動畫 tick state machine（`fd2_tick_cast_anim_fire` 等，烈炎術的 `fd2_tick_cast_anim_blaze` 在 `gfx/`）。
- `aniend.c`：標題吸引畫面＋主選單、遊戲結束（戰敗）過場（`fd2_play_game_over_sequence`：主角索爾
  runtime_char[0] 死亡時播 2 幀 game-over sprite）、隱藏關解鎖過場、遊戲結局 cinematic。
- `anicine.c`：戰鬥 hit cinematic、必殺技／召喚前置 cinematic、章節登場 FIGANI 動畫。

## 待機回復動畫

`fd2_ai_pass_turn_with_heal @ 0x13FD4` 是「待機／休息」動作：AI 回合派遣在沒有評分動作可選時的
fall-through（case 1/3/5/7/11），以及玩家該回合未移動而選「待機」時共用。當條件成立
（HP 未滿、`pStatus_flags_block[4]` 中毒旗標為 0、`+0x26` 麻痹旗標為 0）時，鏡頭 pan 到該角色、
播放 glow 疊層與兩幀精靈、放回復音效（idx 4），並回復 `HP_max / 5`（20%，clamp 到上限）後回傳 1。
這是重甲 boss「拖不死」的程式根源。AI 回合派遣脈絡見 `battle.md`。
