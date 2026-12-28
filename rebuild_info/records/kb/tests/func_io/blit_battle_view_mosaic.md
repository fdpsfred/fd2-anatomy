# tests/func_io/blit_battle_view_mosaic.md

判斷者：agent
commit：775cd6a37

## L3-3 1:210a5d3194c8

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 函式的位址、所在檔案與參數順序 | ghidra 0x4E809-0x4E85A fd2_blit_battle_view_mosaic；src src/gfx/blitspr.c:935-973 fd2_blit_battle_view_mosaic | 修改 | 補上原版位址與參數 |
| 兩張圖都是 320 寬，視窗從 +0x504 起 0xC0 列 × 0x138 欄，視窗以外不寫 | ghidra 0x4E816-0x4E81C, 0x4E824, 0x4E830, 0x4E835, 0x4E849 fd2_blit_battle_view_mosaic；src src/include/gfx.h:43-46 | 保留 | |
| 每一塊都填來源中該塊左上角的像素 | ghidra 0x4E83B-0x4E846, 0x4E84C-0x4E852 fd2_blit_battle_view_mosaic | 修改 | 原寫「每個來源像素水平與垂直各重複 block_size 次」；來源游標每次前進 block_size 個像素（列）再重複，中間的像素不會被讀，不是每個來源像素都重複 |

## L5-5 1:660383b3a7e0

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 輸入與計數規格相同 | repo tests/timing/blit_battle_view_mosaic.md；repo tests/func_io/blit_battle_view_mosaic.md:11-82 | 修改 | 內容不變，路徑改成連結 |
| 兩個呼叫者傳 1～0x10 與 0x11～1，合起來是 17 個值 | ghidra 0x1F1DA, 0x1F26B-0x1F26C, 0x1F2EC-0x1F2F1 fd2_animate_phase_banner_slide_in；ghidra 0x1F318, 0x1F33C, 0x1F34D-0x1F34E, 0x1F3CE-0x1F3D2 fd2_animate_phase_banner_slide_out | 修改 | 補上兩個呼叫者各傳哪些值與呼叫點 |
| 來源是兩個呼叫者傳的工作區 | ghidra 0x1F264 fd2_animate_phase_banner_slide_in；ghidra 0x1F346 fd2_animate_phase_banner_slide_out | 保留 | |
| 遊戲呼叫時工作區開頭是畫面複本，待命快照中是列距 0x1C8 的戰場畫面 | ghidra 0x1F1EE-0x1F1F9, 0x1F239-0x1F245 fd2_animate_phase_banner_slide_in；src src/include/gfx.h:47-49；run 自寫腳本把 CH02 待命的原版快照的工作區以列距 0x1C8 畫成圖：是戰場畫面，改以列距 0x140 畫時圖案錯開 | 修改 | 新增：原寫會讀成快照中的內容也是畫面複本 |
| 像素值只被搬移、不影響路徑 | ghidra 0x4E83B-0x4E83D fd2_blit_battle_view_mosaic | 修改 | 新增：說明內容不同為什麼仍可用 |

## L7-7 1:c8d194263007

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 複製 0xFA00 bytes，是畫面複本的大小；函式只讀來源 | ghidra 0x1F239-0x1F245 fd2_animate_phase_banner_slide_in；ghidra 0x4E83B fd2_blit_battle_view_mosaic；src src/include/gfx.h:22-25 | 保留 | |
| 讀得最遠的是 block_size 1，到 0xF4FB | ghidra 0x4E816, 0x4E830-0x4E856 fd2_blit_battle_view_mosaic；run 自寫腳本算出 17 個 block_size 各自讀到的最大位移：block_size 1 是 0xF4FB，其餘最大是 0xF3BA | 保留 | 補上其餘的都比它小 |

## L8-8 1:03ca2fac1c54

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 目的只寫不讀，寫入只有 STOSB，邊框維持 0 | ghidra 0x4E80D-0x4E858 fd2_blit_battle_view_mosaic | 保留 | |
| 呼叫者先把畫格清零再畫第一格，之後各格重複使用 | ghidra 0x1F24D-0x1F255, 0x1F26A, 0x1F2EE-0x1F2F1 fd2_animate_phase_banner_slide_in；ghidra 0x1F32C-0x1F334, 0x1F34C, 0x1F3D0-0x1F3D2 fd2_animate_phase_banner_slide_out | 修改 | 原寫兩個呼叫者把清零的畫格交給它；memset 在迴圈之前只做一次，第二格起畫格中是上一格的內容 |

## L9-9 1:dae193fc586a

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| block_size 1 逐像素複製；2 以上兩個計數器都有歸 0 與不歸 0 | ghidra 0x4E832, 0x4E839, 0x4E83E-0x4E844, 0x4E84C-0x4E852 fd2_blit_battle_view_mosaic | 修改 | 原寫「2～0x10」，0x11 其實也兩條都走，改成「2 以上」 |
| 不被整除時最右或最下的方塊不完整，0x11 兩個方向都是 | ghidra 0x4E830, 0x4E835 fd2_blit_battle_view_mosaic；run 計算 312 與 192 除以 1～17 的餘數：寬不整除的有 5、7、9、10、11、14～17，高不整除的有 5、7、9、10、11、13、14、15、17 | 修改 | 原寫只提 0x11，會讀成只有它不整除 |

## L10-10 1:741f78794cfc

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 約六到七成的像素是 0，漏寫看不出；最右一欄與最下一列都有不是 0 的像素 | repo tools/func_io/FuncIo.java:117-144；run 自寫腳本以原版快照算出 17 個案例的結果：值為 0 的占 58.0%～68.6%，每個案例的最右一欄至少有 48 個、最下一列至少有 158 個不是 0 的像素 | 修改 | 新增：寫明清零的底看不出的情形 |

## L12-12 1:e56ddae54643

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| PUSHAD／POPAD 包住本體、沒有回傳值，原版的 EAX 保留呼叫前的值 | ghidra 0x4E80C, 0x4E858-0x4E85A fd2_blit_battle_view_mosaic；src src/include/gfx.h:690-691 | 修改 | 補上原版的 EAX 是什麼 |
| C 版結束時 EAX 留下什麼由編譯器決定，所以不比 EAX | src src/gfx/blitspr.c:935-973 fd2_blit_battle_view_mosaic；repo tools/func_io/func_io.py:624-641 | 修改 | 原寫「C 版結束時留在 EAX 的值不同」；值取決於編譯結果，不比的理由是函式沒有回傳值 |

## L14-85 72:2491c5930016

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 規格區塊：CH02 待命快照、不比回傳值；17 個案例依序是 block_size 1～0x11，來源 0xFA00 bytes，目的清零，參數順序是 block_size、目的、來源 | repo tools/func_io/func_io.py:121-255；ghidra 0x4E80D-0x4E813 fd2_blit_battle_view_mosaic；run 自寫腳本產生預期的全部行與規格區塊比對：相同 | 保留 | |
