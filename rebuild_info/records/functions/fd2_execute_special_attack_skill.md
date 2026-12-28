# fd2_execute_special_attack_skill

判斷者：agent

## 參數
- 第 1 個堆疊參數（入口 ESP +4，cdecl 堆疊呼叫，本函式以不帶位元組數的 RET 返回、不清除參數）：施法者的 `runtime_char` 陣列索引，讀進 EBP；乘 0x50 得施法者紀錄（讀 +0x48 `ap`、+0x00/+0x01 座標、+0x07 `form_id`），並以第 2 個參數傳給 fd2_render_mini_char_status_panel_by_team、以第 1 個參數傳給 fd2_play_char_intro_slide_in_anim 與 fd2_play_figani_animation_loop；之後 EBP 改當子畫格計數。依據：00027700, 00027805-00027817, 00027978, 000279cc-000279dc, 00027ad9, 00027b10, 00027d72
- 第 2 個堆疊參數（入口 ESP +8）：法術編號；0x18、0x1C、0x1D 與其他值選擇傷害倍率 0xF、0x14、0xC、0x12，0x1C 時改畫目標地形背景、不播 fd2_animate_bg_scroll_right_transition、傷害分 8 段，並原樣以第 2 個參數傳給 fd2_play_figani_animation_loop。依據：000277b5-000277fa, 00027982, 00027aa3, 00027b09, 00027b85, 00027c6d
- 第 3 個堆疊參數（入口 ESP +0xC）：目標單位數；以第 1 個參數傳給 fd2_resolve_terrain_for_aoe_targets，並當載入、命中動畫與釋放三個迴圈的有號上界（目標 FIGANI 指標陣列只有 30 項，沒有範圍檢查）。依據：0002786d, 00027874, 00027a9a, 00027b34, 00027e77
- 第 4 個堆疊參數（入口 ESP +0x10）：目標單位索引 byte 陣列的位址，每項是 `runtime_char` 陣列索引；以第 2 個參數傳給 fd2_resolve_terrain_for_aoe_targets，逐項用來讀頭像編號、HP、防禦力，並傳給 fd2_render_mini_char_status_panel_by_team、fd2_animate_bg_scroll_right_transition 與 fd2_apply_damage_and_award_xp。依據：00027866, 000279b8, 00027a43, 00027baf, 00027bea, 00027c34, 00027d51
- 沒有回傳值：返回前最後設定 EAX 的是 fd2_play_palette_fade_in，本函式沒有設定結果；src/ 宣告為 void。依據：00027fb9, 00027fbe-00027fc8

## 手寫組語函式
- 否：入口是 `PUSH 0x100` 加 `CALL __CHK` 的編譯器序言，接著保存 EBX/ESI/EDI/EBP 並 `SUB ESP,0xCC` 配置框架；6 byte 區域陣列初值以 MOVSD/MOVSW 複製是編譯器的初始化寫法，其餘是一般的 cdecl 呼叫與 `ADD ESP` 清除。依據：000276ec, 000276f1, 000276f6-000276fa, 0002773f, 00027740, 00027fbe-00027fc8

## 時序敏感
- 否：每個子畫格本體只做固定的 PUSH/CALL、位址計算與 byte 計數器的推進，畫面還原、精靈合成與推到 VGA 在另外認定的 fd2_blit_rectangle、fd2_step_figani_pose_animation、fd2_blit_indexed_sprite 內，之後以 fd2_wait_n_bios_ticks(1) 等到下一個 tick；本體沒有隨資料量增加的迴圈。依據：00027d8e-00027e4c, 00027e35

## 計算類函式
- 是：計算必殺技傷害並寫回目標 HP：基礎傷害 = 施法者 `ap`（int16）× 倍率（0xF／0x14／0xC／0x12）有號除以 10，減目標 `dp` 後交給 fd2_apply_damage_and_award_xp，回傳的實際傷害截到攻擊前 HP，HP 還原後在每個命中姿勢寫成 攻擊前 HP − 命中次數×實際傷害/分段數（8 或 1，有號除法、截成 uint16）；輸入是攻擊力、防禦力、HP、法術編號與姿勢資料中的命中姿勢數的組合。依據：000277b5-00027836, 00027c14-00027c69, 00027d15-00027d4d

## 痕跡候選
- 框架 −0x54 的施法者格 BG.DAT 緩衝區指標在收尾被推入 free 兩次（0x27E80 與 0x27EAD），期間這個槽沒有寫入。依據：00027e80, 00027e87, 00027ead, 00027eb4
- 0x27AB1 把「法術不是 0x1C」旗標寫進框架 −0x2C，呼叫使用的是 0x27AD8 推入的 EAX，這個值在 0x27B19 被覆寫前沒有讀取。依據：00027ab1, 00027ad8, 00027b19
- 0x27F65 把戰場圖塊組編號寫進框架 −0x2C，之後到返回都沒有讀取這個槽。依據：00027f65, 00027fbe
- 命中畫格中 HP 只依命中次數/分段數逐段扣除，最後的 HP 是否等於 攻擊前 HP − 實際傷害取決於姿勢資料中 +0x4 為 1 的姿勢個數是否等於分段數（0x1C 為 8、其他為 1）；沒有命中姿勢時 HP 維持攻擊前值。依據：00027c69, 00027cf9-00027d00, 00027d15-00027d4d
- fd2_play_sfx_with_handle 以索引 −1 停止音效的呼叫不檢查 `data_fd2_audio_figani_sfx_bank_buf_ptr` 是否為 0，釋放前才檢查。依據：00027f22-00027f2c, 00027f34

## 只以位址傳出的堆疊實體
- 框架 −0x64 起 8 byte（−0x64～−0x5D）的格屬性輸出區塊：0x2783D `LEA EAX,[ESP+0x78]`（ESP 為入口 −0xDC）取得位址，以第 3 個參數傳給 fd2_read_tile_attribute_at_pos，之後只讀 +6 byte（−0x5E）當施法者格的背景編號。依據：0002783d, 00027841, 00027859, 00027861
