# fd2_load_and_fade_in_cinematic_image

判斷者：agent

## 參數
- 第 1 個堆疊參數（入口 ESP +4，堆疊呼叫，呼叫者以 ADD ESP 清除）：ANI.DAT 動畫編號，原樣傳給 fd2_play_ani_file_animation_sequence。依據：0001f876, 0001f87a
- 第 2 個堆疊參數（入口 ESP +8）：每畫格等待的毫秒數，原樣傳給 fd2_play_ani_file_animation_sequence。依據：0001f872, 0001f87a
- 第 3 個堆疊參數（入口 ESP +0xC）：FDOTHER.DAT 調色盤資源編號；不是 −1 時先清畫面再載入到 0x53A65，−1 時保留目前調色盤。依據：0001f828, 0001f82d, 0001f843, 0001f852, 0001f85a

## 手寫組語函式
- 否：入口是 `PUSH 0x10` 加 `CALL __CHK` 的編譯器序言，其餘是 cdecl 呼叫；本體結尾清完堆疊後落入 fd2_play_palette_fade_to_black 的入口，淡出迴圈 0x1F503～0x1F524 放在本函式本體內，是編譯器的尾段合併。依據：0001f81e, 0001f823, 0001f87f, 0001f882, 0001f503-0001f524

## 時序敏感
- 是：淡出迴圈（0x40 次寫整個 DAC 加等待 2 毫秒）在本函式本體內，執行時間決定淡出長度；動畫播放本身由 fd2_play_ani_file_animation_sequence 決定。依據：0001f503-0001f521, 0001f87a

## 計算類函式
- 否：只清畫面、載入調色盤、寫 DAC 並播放動畫，不計算遊戲數值。依據：0001f828-0001f87f

## 痕跡候選
- 無。依據：0001f81e

## 只以位址傳出的堆疊實體
- 無：沒有任何堆疊位址的複製。依據：0001f81e-0001f87f
