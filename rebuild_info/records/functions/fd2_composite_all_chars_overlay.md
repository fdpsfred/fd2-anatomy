# fd2_composite_all_chars_overlay

判斷者：agent

## 參數
- 無：函式不讀入口 ESP 以上的堆疊槽，進入時只保存 EBX 後以 `XOR EBX,EBX` 重新賦值，EAX、ECX、EDX、ESI、EDI、EBP 進入後沒有被讀取；最後呼叫 fd2_redraw_terrain_tiles_under_chars 後直接 POP EBX、RET，沒有設定回傳值。依據：000127b3, 000127b4, 000127d9, 000127de, 000127df

## 手寫組語函式
- 否：入口是 `PUSH 0xc` 加 `CALL __CHK` 的編譯器序言，迴圈以 EBX 為計數器、與 0x53BEB 的隊伍成員數做有號比較，呼叫以 cdecl 推入參數後 `ADD ESP,0x4` 清除，都是編譯器產生的寫法。依據：000127a9, 000127ae, 000127b6-000127bf, 000127c1-000127c7, 000127ce-000127d4

## 時序敏感
- 是：在戰場畫面合成與行走、對話、動畫的逐畫格重繪中被呼叫，對 0..隊伍成員數−1 的每個角色先呼叫 fd2_check_char_is_dead，存活者再呼叫時序敏感的 fd2_paint_char_sprite_at_world_pos，最後呼叫時序敏感的 fd2_redraw_terrain_tiles_under_chars；本函式的指令數直接計入每個畫格的繪製時間。依據：000127b9, 000127c2, 000127cf, 000127d9

## 計算類函式
- 否：只走訪角色索引、跳過已死亡者並呼叫繪圖函式，不計算遊戲數值。依據：000127b4-000127d9

## 痕跡候選
- 無。依據：000127a9

## 只以位址傳出的堆疊實體
- 無：函式沒有配置區域框架，也沒有把堆疊位址複製到暫存器的指令，傳給 callee 的都是 EBX 中的角色索引值。依據：000127c1, 000127ce
