# fd2_play_figani_animation_loop

判斷者：agent

## 參數
- 第 1 個堆疊參數（入口 ESP +4，cdecl 堆疊呼叫，本函式以不帶位元組數的 RET 返回、不清除參數）：施法者的角色索引，乘 0x50 加 `data_fd2_battle_runtime_char_array_ptr` 得施法者的 `runtime_char`（讀 +0x06 `team` 決定繪製順序），並以第 1 個參數傳給 fd2_deduct_caster_mp、以第 2 個參數傳給 fd2_render_mini_char_status_panel_by_team。依據：0002b6bb-0002b6d0, 0002b74a, 0002b756, 0002b953, 0002b9a0
- 第 2 個堆疊參數（入口 ESP +8）：法術編號，存入 ESI；決定色盤轉換表索引、姿勢音效的開關、背景圖與地形底座是否重畫、被包夾角色是否繪製，以第 2 個參數傳給 fd2_deduct_caster_mp，並索引三張閃光色表 `data_fd2_animation_spell_palette_flash_r_table`、`data_fd2_animation_spell_palette_flash_g_table`、`data_fd2_animation_spell_palette_flash_b_table`。依據：0002b66a, 0002b690-0002b6b3, 0002b70a-0002b717, 0002b749, 0002b766-0002b76e, 0002b7e0-0002b7e8, 0002b855, 0002b977-0002b97f
- 第 3 個堆疊參數（入口 ESP +0xC）：施法者的精靈表（FIGANI 資料）起點位址；+0x2 的 byte 是姿勢迴圈的姿勢數，+0x8 起是每項 4 byte 的姿勢精靈資料塊位移表，資料塊 +0x4 是姿勢種類（1 為施法畫格）、+0x5 是姿勢音效索引、+0x6 是停留的子畫格數；以第 1 個參數傳給 fd2_blit_indexed_sprite。依據：0002b6e2-0002b706, 0002b71d, 0002b73c, 0002b922, 0002b80d, 0002b96b
- 第 4 個堆疊參數（入口 ESP +0x10）：被包夾角色的精靈表（FIGANI 資料）起點位址，存入 EDI；+0x0 的 byte 是姿勢數（索引到它時繞回 0），+0x8 起的位移表與資料塊 +0x6 的子畫格數用來推進姿勢，以第 1 個參數傳給 fd2_blit_indexed_sprite。依據：0002b66e, 0002b7f8, 0002b8e3, 0002b8e7, 0002b907
- 第 5 個堆疊參數（入口 ESP +0x14）：列距 0x140 的合成工作區基底線性位址，存入 EBP；每子畫格先以背景緩衝區還原它（fd2_blit_rectangle 的目的），再當 fd2_blit_indexed_sprite 的目的，最後以第 3 個參數（來源）複製到 VGA 0xA0000。依據：0002b672, 0002b946, 0002b7f1, 0002b808, 0002b828
- 第 6 個堆疊參數（入口 ESP +0x18）：列距 0x140 的背景緩衝區基底線性位址；以第 1 個參數傳給 fd2_render_mini_char_status_panel_by_team、以第 4 個參數傳給兩次 fd2_rle_blit_with_palette_remap，並當每子畫格還原合成工作區的 fd2_blit_rectangle 來源（第 3 個參數）。依據：0002b75a, 0002b791, 0002b7ad, 0002b93d
- 第 7 個堆疊參數（入口 ESP +0x1C）：背景圖（BG.DAT）RLE 圖像的位址，以第 1 個參數傳給 fd2_rle_blit_with_palette_remap，畫在背景緩衝區 (0, 0x32)。依據：0002b799, 0002b79d
- 第 8 個堆疊參數（入口 ESP +0x20）：畫面右側單位腳下的地形底座（TAI.DAT）RLE 圖像的位址，以第 1 個參數傳給 fd2_rle_blit_with_palette_remap，畫在背景緩衝區 (0xA4, 0x9D)。依據：0002b7bb, 0002b7bf
- 沒有回傳值：返回前最後設定 EAX 的是 0x2B6E6 讀出的姿勢數，呼叫者不使用。依據：0002b6e6, 0002b6ee, 0002b999-0002b9a0

## 手寫組語函式
- 否：入口是 `PUSH 0x4c` 加 `CALL __CHK` 的編譯器序言，保存 EBX/ESI/EDI/EBP 後 `SUB ESP,0x20` 配置框架，呼叫都是 cdecl PUSH 加 `ADD ESP` 清除，×0x50 以 SHL/ADD 分解，都是編譯器從 C 產生的寫法。依據：0002b659-0002b667, 0002b6bf-0002b6c6, 0002b735, 0002b999-0002b9a0

## 時序敏感
- 否：每個子畫格本體只做固定的 PUSH/CALL、位址計算與兩個 byte 計數器的推進，畫面還原、精靈合成與推到 VGA 的耗時在另外認定的 fd2_blit_rectangle 與 fd2_blit_indexed_sprite 內，之後以 fd2_wait_n_bios_ticks(1) 等到下一個 tick；色盤閃光以 delay(30) 定時，本體自己沒有隨資料量增加的迴圈。依據：0002b92e-0002b947, 0002b7ea-0002b833, 0002b894, 0002b8de-0002b915

## 計算類函式
- 否：只依法術編號選色盤轉換表與繪製順序、推進姿勢與子畫格計數、呼叫繪圖與音效函式；扣 MP 在 callee fd2_deduct_caster_mp 內，本體不計算遊戲數值。依據：0002b688-0002b6b3, 0002b74e, 0002b8de-0002b90e

## 痕跡候選
- 0x2B6AE 的 `CMP ESI,0x23` 只在 0x2B6A9 的有號比較得到 ESI ≤ 3 時執行，ESI 不可能等於 0x23，這個條件恆假（法術 0x23 已由 ESI > 3 的分支取得索引 0xF）。依據：0002b6a9, 0002b6ac, 0002b6ae, 0002b6b1

## 只以位址傳出的堆疊實體
- 無：框架 −0x30～−0x14 都是純量區域變數，沒有任何堆疊位址被複製到 ESP 以外的暫存器或傳給 callee。依據：0002b667
