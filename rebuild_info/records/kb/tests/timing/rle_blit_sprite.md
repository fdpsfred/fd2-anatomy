# tests/timing/rle_blit_sprite.md

判斷者：agent
commit：9101ac46b

## L3-3 1:7fc6eea4ce83

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 函式的六個參數、所在檔案與位址；以原色、剪影或疊色模式畫進緩衝區 | ghidra 0x4E63D-0x4E7F7 fd2_rle_blit_sprite；src src/gfx/blitspr.c:560-641 fd2_rle_blit_sprite | 保留 | |
| 指令只取決於標頭的寬度與列數、命令串流和模式：讀標頭、選迴圈、分派、計數與換列的位址 | ghidra 0x4E646, 0x4E64E, 0x4E679-0x4E68A, 0x4E68C-0x4E6F4, 0x4E6FB-0x4E76B, 0x4E772-0x4E7F1 fd2_rle_blit_sprite | 保留 | |
| 座標、列距與目的緩衝區只決定寫入的位址 | ghidra 0x4E656-0x4E672, 0x4E6EB, 0x4E762, 0x4E7E8 fd2_rle_blit_sprite | 修改 | 原寫「讀寫的位址」；函式不從目的緩衝區讀取 |
| 選定模式之後，`palette_op` 的位元組值只決定寫入的顏色 | ghidra 0x4E688, 0x4E716, 0x4E72D, 0x4E748, 0x4E772, 0x4E790-0x4E794, 0x4E7AB-0x4E7AF, 0x4E7C9-0x4E7CD fd2_rle_blit_sprite | 修改 | 補上「選定模式之後」；低 16 位元的值也決定選剪影還是疊色 |

## L5-5 1:c7813b6301fc

commit：61a35d758

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 畫戰場的規格中，呼叫這個函式的只有地形資訊面板，都是原色模式 | ghidra 0x11CAC fd2_composite_battle_frame；ghidra 0x1AD7D-0x1AD86 fd2_render_terrain_info_hud_panel；ghidra 0x1AEE9-0x1AEF8 fd2_render_signed_modifier_with_icon；ghidra 0x1689D-0x168AC fd2_blit_indexed_sprite_rle；ghidra 0x18822, 0x18879 fd2_render_decimal_number_to_buffer；repo tests/timing/composite_battle_frame.md | 修改 | 原來只寫「只走得到原色模式」；補上依據的呼叫位置 |
| 函式不讀遊戲狀態，只用一張能執行程式碼的快照 | ghidra 0x4E63D-0x4E7F7 fd2_rle_blit_sprite | 保留 | 讀的只有參數、圖像與自己剛寫入的兩個全域 |
| 圖像以 `dat` 從三個檔讀進測試緩衝區，目的緩衝區是另一個 | repo tools/timing/spec.md；run 以 `parse_spec` 解析規格區塊：圖像在 buf0～buf9 與 buf11，目的地是 buf10 | 修改 | 加上 FIGANI.DAT |
| 施法演出以這個函式畫 BG.DAT 的背景與 TAI.DAT 的地形底座；座標與列距照它的兩種呼叫 | ghidra 0x2A90F-0x2A942, 0x2A9A2-0x2A9AF, 0x2B436-0x2B476 fd2_play_spell_cast_sequence；ghidra 0x52381, 0x52393 | 修改 | 補上函式名稱，數值不變 |
| 單位畫格經 `fd2_blit_indexed_sprite` 畫，座標取自畫格表 | src src/anim/anicine.c:701-712 fd2_blit_indexed_sprite | 修改 | 新增；說明 FIGANI.DAT 的圖像在遊戲中怎麼畫 |

## L7-17 10:2f6abd1c4925

commit：61a35d758

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| BG.DAT 與 TAI.DAT 的 10 張圖像各自的寬度、列數、用到的命令與最大長度 | data BG.DAT[0]；data BG.DAT[5]；data BG.DAT[11]；data BG.DAT[34]；data BG.DAT[36]；data TAI.DAT[4]；run 自寫腳本逐命令解碼這兩個檔的全部圖像 | 保留 |  |
| 用到隔點填色的是 TAI.DAT 17、24、29、32，各 1、1、2、4 個 | data TAI.DAT[17]；data TAI.DAT[24]；data TAI.DAT[29]；data TAI.DAT[32]；run 自寫腳本逐命令解碼：TAI.DAT 有 14 張用到隔點填色，FIGANI.DAT 的 2118 個畫格也大量用到 | 修改 | 原寫「遊戲資料中只有 17、24、29 這三張」用到隔點填色，不對；選的 10 張中 32 也用到 |
| FIGANI.DAT 第 343 筆第 11 格是 150 × 118，位移 0xF883，座標 (0x16, 0x20)，隔點填色 23 個、長度 1～64，三處 `LOOP` 都跳回 | data FIGANI.DAT[343]；ghidra 0x4E6BE, 0x4E731, 0x4E7B3 fd2_rle_blit_sprite；run 以自寫的 Unicorn 腳本從原版 CH02 待命快照執行規格的 33 個驅動呼叫：三處 `LOOP` 的兩個方向都走到，加這張圖像之前，三處都不跳回；run 自寫腳本解碼這張圖像，共 5834 bytes | 修改 | 新增；補上長度大於 1 的隔點填色 |

## L19-23 4:b8b5139e0a12

commit：61a35d758

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 每張以三種 `palette_op` 各呼叫一次；原色模式從 0x4E68C 起，是施法演出畫背景與地形底座傳的值 | ghidra 0x4E679-0x4E68C fd2_rle_blit_sprite；ghidra 0x2A9A2, 0x2B436, 0x2B457 fd2_play_spell_cast_sequence | 修改 | 補上這是施法演出畫這些圖像時傳的值 |
| 0x21 走剪影模式，用在戰鬥與特殊攻擊演出擊中時畫目標 | ghidra 0x4E67E-0x4E68A, 0x4E6FB fd2_rle_blit_sprite；ghidra 0x29789, 0x297F3-0x29831 fd2_execute_combat_hit_cinematic；ghidra 0x27D0A, 0x27DBF-0x27DEB fd2_execute_special_attack_skill；src src/include/anim.h:340 | 修改 | 原寫「戰鬥與施法演出」；施法演出命中時用的是疊色，用剪影的是特殊攻擊演出 |
| 0x820、0x2B0 走疊色模式；遊戲在法術命中時以這種值畫目標，低 byte 是兩個色階起點之一，bit 8～15 由 8 到 2 循環 | ghidra 0x4E772 fd2_rle_blit_sprite；ghidra 0x2A70F, 0x2A753, 0x2A807, 0x2A824, 0x2AE42-0x2AE84 fd2_play_spell_cast_sequence；ghidra 0x2B9C0-0x2B9D5 fd2_step_figani_pose_animation；src src/include/anim.h:298-299 | 修改 | 原寫 bit 8～15 是「震動量」；它是加在顏色上的色階位移，震動另由 0x2AE8E 的計數控制。「背景用前者、地形底座用後者」也改成明說是這份規格的分配 |

## L25-25 1:445048ade219

commit：61a35d758

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 連續填色、逐像素複製與跳過之後，接著下一個命令與結束一列都有出現 | ghidra 0x4E6AC, 0x4E6D8, 0x4E6E9 fd2_rle_blit_sprite；run 以自寫的 Unicorn 腳本從原版 CH02 待命快照執行規格的 33 個驅動呼叫：三份迴圈中這些判斷的兩個方向都走到 | 保留 |  |
| 以隔點填色結束一列、減過頭、寬度 0、列數 0 都沒有走到，三個檔的圖像也都沒有 | ghidra 0x4E6C0-0x4E6C5, 0x4E738, 0x4E7BA fd2_rle_blit_sprite；run 以自寫的 Unicorn 腳本從原版 CH02 待命快照執行規格的 33 個驅動呼叫：沒有執行到的只有 0x4E6C5、0x4E738、0x4E7BA 三條 `JMP`；run 自寫腳本逐命令解碼 BG.DAT 56 張、TAI.DAT 56 張、FIGANI.DAT 2118 個畫格：每列都剛好扣到 0，沒有一列以隔點填色結束，寬度與列數最小是 3 | 修改 | 長度大於 1 的隔點填色已由新增的圖像走到，從清單刪去；補上三條 `JMP` 的位址 |

## L27-31 4:0dbca3a97a69

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 指紋取圖像 0x6580 bytes 的雜湊與 `palette_op`；規格中最長的是 BG.DAT 5 的 25979 bytes | ghidra 0x4E646, 0x4E64E, 0x4E679, 0x4E67E, 0x4E693, 0x4E702, 0x4E77C fd2_rle_blit_sprite；data BG.DAT[5]；repo tools/timing/spec.md；run 自寫腳本解碼：BG.DAT 5 用掉 25979 bytes，等於資源長度 | 修改 | 原寫「最長的真實圖像」；只需要、也只查證了規格選的圖像，改成「規格中最長的圖像」 |
| 其餘四個參數只用來算位址，沒有分支看它們 | ghidra 0x4E656-0x4E672 fd2_rle_blit_sprite | 保留 | |

## L33-80 48:cd5b14a3e690

commit：61a35d758

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 規格區塊：CH02 待命快照、11 張圖像、33 個呼叫（11 張乘三種 `palette_op`）與指紋項，都與正文相同 | repo tests/timing/rle_blit_sprite.md；repo tools/timing/spec.md；run 以自寫的 Unicorn 腳本從原版 CH02 待命快照執行規格的 33 個驅動呼叫：全部返回，33 個指紋各不相同 | 修改 | 加上 FIGANI.DAT 的圖像與三個呼叫 |

## 刪除

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 寬度 0 與列數 0「會跑到指令上限，不放進規格」 | ghidra 0x4E6A9, 0x4E6ED fd2_rle_blit_sprite | 刪除 | 寬度 0 會繞回 65536 欄、列數 0 會畫 65536 列，是否到達上限取決於之後讀到的內容，沒有證據；真實圖像沒有這種標頭就足以說明不涵蓋 |
| 長度大於 1 的隔點填色沒有走到 | ghidra 0x4E6BE, 0x4E731, 0x4E7B3 fd2_rle_blit_sprite | 刪除 | FIGANI.DAT 的圖像已走到 |
