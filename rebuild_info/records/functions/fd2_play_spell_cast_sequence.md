# fd2_play_spell_cast_sequence

判斷者：agent

## 參數
- 第 1 個堆疊參數（入口 ESP +4，cdecl 堆疊呼叫，4 個 PUSH 與 SUB ESP,0x130 後以 [ESP+0x144] 讀，本函式以不帶位元組數的 RET 返回、不清除參數）：施法者在 `data_fd2_battle_runtime_char_array_ptr` 指向的 `runtime_char` 陣列中的索引；乘 0x50 取施法者紀錄讀 `pos_x`、`pos_y`、`team`、`form_id`，傳給 fd2_check_char_is_flying、fd2_render_mini_char_status_panel_by_team，並原樣當 fd2_play_char_intro_slide_in_anim、fd2_play_figani_animation_loop、fd2_animate_spell_hit_cinematic 與 0x523B9 處理表函式的第 1 個參數，召喚與劍技分支原樣轉給 fd2_execute_summon_spell_cast、fd2_execute_special_attack_skill。依據：0002a7c7, 0002a87f, 0002a8a7, 0002a8ac, 0002a8c5, 0002a97e, 0002a9d6, 0002ab0b, 0002ab3c, 0002ac1e, 0002b052, 0002b5e0
- 第 2 個堆疊參數（入口 ESP +8）：法術編號，讀進 EBP；不小於 0x20 交給 fd2_execute_summon_spell_cast，等於 0x18 或大於 0x1B 交給 fd2_execute_special_attack_skill，其餘走本體；本體以它選疊色基底色號與收尾換色表起始項（3、8 為界）、索引框架上 5 張 9～10 項的區域表與 0x523B9 起 10 項的處理表（都沒有範圍檢查），等於 9 時加跑滑入與滑出段、不畫施法姿勢，等於 7、3、9 時背景每畫格交替上移，並以第 2 個參數傳給 fd2_play_figani_animation_loop、fd2_calc_magic_damage，第 8 個參數傳給 fd2_animate_spell_hit_cinematic。依據：0002a6d1, 0002a7b3, 0002a7db, 0002a7e0, 0002a802, 0002a81f, 0002aa28, 0002aac1, 0002aacb, 0002ab3b, 0002ab4b, 0002ac25, 0002aec9, 0002afd6-0002afeb, 0002b02c, 0002b112
- 第 3 個堆疊參數（入口 ESP +0xC）：目標數；以第 1 個參數傳給 fd2_resolve_terrain_for_aoe_targets，當載入、命中、釋放三個目標迴圈的有號上界，目標數 −1 選出最後一個目標的 FIGANI 精靈表（目標 FIGANI 指標陣列只有 30 項，沒有範圍檢查）。依據：0002a7bf, 0002a8eb, 0002aaa9, 0002b01b, 0002b096, 0002b18b, 0002b3ff, 0002b50c
- 第 4 個堆疊參數（入口 ESP +0x10）：目標單位索引 byte 陣列的位址，每項是 `runtime_char` 陣列索引；以第 2 個參數傳給 fd2_resolve_terrain_for_aoe_targets，逐項讀出目標索引來載入 FIGANI 姿勢精靈表、取目標紀錄改寫 HP，並傳給 fd2_render_mini_char_status_panel_by_team 與 fd2_calc_magic_damage。依據：0002a7b8, 0002a8e4, 0002a995, 0002aa73, 0002af1b, 0002b06f, 0002b0eb
- 沒有回傳值：本體最後呼叫 fd2_play_palette_fade_in，召喚與劍技分支在 callee 返回後也直接 JMP 到 0x2B5D6 收回框架，EAX 只剩 callee 留下的值。依據：0002a7d6, 0002b5d1, 0002b5d6-0002b5e0

## 手寫組語函式
- 否：入口是 `PUSH 0x164` 加 `CALL __CHK` 的編譯器序言，之後保存 4 個暫存器並 SUB ESP 配置框架，區域表以 REP MOVSD／MOVSD／MOVSW／MOVSB 初始化，其餘是一般的 cdecl 呼叫與 `ADD ESP` 清除。依據：0002a6bd-0002a6cb, 0002a72b, 0002a7d3, 0002b5d6

## 時序敏感
- 是：法術 9 的滑入段（11 個畫格）與滑出段（8 個畫格）每畫格把 320×200 背景複製進工作區、畫兩個精靈、把 320×200 推到 VGA 0xA0000，畫格之間沒有任何計時等待，這兩段的長度完全由指令的執行時間決定（其餘各段每畫格以 fd2_wait_n_bios_ticks(1) 定步）。依據：0002ab54-0002abf8, 0002b27a-0002b309, 0002acbc, 0002afc4, 0002b1e4, 0002b3f6

## 計算類函式
- 是：每個目標先記下攻擊前 HP，呼叫 fd2_calc_magic_damage 套用傷害後讀出攻擊後 HP、再把 HP 還原，之後每當處理表階段 5 回傳 1 且命中次數不超過該法術的分段數時，把 HP 寫成 攻擊前 HP −（攻擊前 HP − 攻擊後 HP）× 命中次數 / 分段數（int32 有號除法、截成 uint16），並抽一次亂數算晃動方向 1 − 亂數 % 3；目標最後的 HP 與亂數抽取次數取決於 HP、傷害、法術編號與處理表回傳 1 的次數。依據：0002aec0-0002af58, 0002b107-0002b13e

## 痕跡候選
- 框架 −0x84 起的非敵方施法者資源編號表只複製 9 byte，法術 9 由非敵方施法時 0x2AACB 讀到框架 −0x7B 這個沒有寫入的 byte；另外 5 張區域表與 0x523B9 處理表都只有 10 項，本體接受的法術編號 0x0A～0x17、0x19～0x1B 會讀出表外的值（本函式內沒有範圍檢查，呼叫者是否會傳這些值未查）。依據：0002a784-0002a792, 0002aacb, 0002aa28, 0002aec9, 0002ac25
- 框架 −0x18 只在 0x2AC4A 寫入一次固定值 0x4BA0，之後只讀；src/ 是區域變數 `view_offset`，初值 `SPELL_CAST_VIEW_OFFSET`。依據：0002ac4a, 0002ac5e
- 框架 −0x6C 與框架 −0x44 存的是同一個施法者 `runtime_char` 指標，−0x6C 只在 0x2AAB2 再讀一次 `team`。依據：0002a898, 0002a9cf, 0002aab2
- 收尾的 fd2_play_sfx_with_handle 以音效索引 −1 呼叫，依 callee 紀錄只停止樣本 0、不啟動新樣本。依據：0002b4cd-0002b4d7
- 處理表在階段 1、2、4、7、8 與未命中路徑階段 5 的回傳值不讀，0x2AC25 階段 0 的回傳值是施法前段的畫格數（法術 0x523B9 第 0、1 項的處理函式對階段 0 回傳 0，施法前段不跑）。依據：0002ac2f, 0002ac95, 0002ad1a, 0002adc9, 0002af94, 0002b1bd, 0002b242
- fd2_read_tile_attribute_at_pos 寫出的 8 byte 輸出區塊只讀 +6 byte。依據：0002a89f, 0002a8dc

## 只以位址傳出的堆疊實體
- 框架 −0x78 起 8 byte（−0x78～−0x71）的格屬性輸出區塊：位址以第 3 個參數傳給 fd2_read_tile_attribute_at_pos（0x2A89F `LEA EAX,[ESP+0xC8]`，此時 ESP 為入口 −0x140），callee 寫入 +0 圖塊編號、+2 格事件編號、+4～+7 圖塊屬性項，本函式之後只讀 +6 byte 的背景編號。依據：0002a89f, 0002a8a6, 0002a8b0, 0002a8dc
- 其餘 6 條堆疊位址複製（0x2A71F、0x2A732、0x2A774、0x2A784、0x2A793、0x2A7A3）是區域表初始化的 MOVS 寫入端，位址沒有傳出。依據：0002a71f, 0002a732, 0002a774, 0002a784, 0002a793, 0002a7a3
