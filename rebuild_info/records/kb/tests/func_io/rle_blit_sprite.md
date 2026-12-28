# tests/func_io/rle_blit_sprite.md

判斷者：agent
commit：a5515c60d

## L3-3 1:dec7233a404a

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 函式的六個參數、所在檔案與位址；以原色、剪影或疊色三種模式畫進緩衝區 | ghidra 0x4E63D-0x4E7F7 fd2_rle_blit_sprite；src src/gfx/blitspr.c:560-641 fd2_rle_blit_sprite | 修改 | 補上原版位址 |
| 寬度與列數存進兩個遊戲全域；列數每列減 1，結束時是 0 | ghidra 0x4E646-0x4E650, 0x4E6ED, 0x4E764, 0x4E7EA；ghidra 0x627B4 data_fd2_graphics_blit_width；ghidra 0x627B6 data_fd2_graphics_blit_row_count | 修改 | 原寫只把列數「存進」全域；它同時是列計數器，呼叫結束時比對到的值是 0 |
| 施法演出以這個函式畫 BG.DAT 與 TAI.DAT 的圖像 | ghidra 0x2A90F-0x2A942, 0x2A9A2-0x2A9AF, 0x2B436-0x2B476 fd2_play_spell_cast_sequence；ghidra 0x52381, 0x52393 | 保留 | |
| 函式不讀遊戲狀態，快照只提供程式碼 | ghidra 0x4E63D-0x4E7F7 fd2_rle_blit_sprite | 保留 | 讀的只有參數、圖像與自己剛寫入的兩個全域 |

## L5-16 10:21021be1be3f

commit：b8245aa7a

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 10 張圖像與計數規格相同；案例名稱的數字是資源編號 | repo tests/timing/rle_blit_sprite.md；run 自寫腳本解析規格區塊並對照兩個檔的位移表：30 個案例的位移都等於名稱所寫編號的資源 | 修改 | 原把涵蓋的路徑寫成一句並說「同」計數規格；改成逐張列出編號，並加連結 |
| 各張的寬度、列數與用到的命令、最大長度 | data BG.DAT[0]；data BG.DAT[5]；data BG.DAT[11]；data BG.DAT[34]；data BG.DAT[36]；data TAI.DAT[4]；data TAI.DAT[32]；run 自寫腳本逐命令解碼這兩個檔的全部圖像 | 保留 | |
| 用到隔點填色的是 TAI.DAT 17、24、29、32，各 1、1、2、4 個 | data TAI.DAT[17]；data TAI.DAT[24]；data TAI.DAT[29]；data TAI.DAT[32]；run 自寫腳本逐命令解碼：TAI.DAT 17、24、29、32 的隔點填色數是 1、1、2、4 | 修改 | 原寫「用到隔點填色的三張、39 列的地形底座」；39 列的 TAI.DAT 32 也用到，是四張 |
| 隔點填色長度都是 1，迴圈只跑一圈；FIGANI.DAT 的單位畫格有長度 2～64 的，沒有涵蓋；檔案超過一個緩衝區，不能以 `file` 讀進來，快照中也沒有它的畫格 | ghidra 0x4E6BC-0x4E6BE, 0x4E72F-0x4E731, 0x4E7B1-0x4E7B3 fd2_rle_blit_sprite；repo tools/func_io/func_io.py:351-359；run 自寫腳本逐命令解碼 FIGANI.DAT 的 2118 個畫格：隔點填色長度 1～64 每一種都出現，TAI.DAT 的全部是 1，BG.DAT 沒有隔點填色；run 自寫腳本在原版快照的 RAM 中找 FIGANI.DAT 的內容（CH01～CH10 待命與三張補拍的快照），沒有載入的畫格 | 修改 | 原本沒有寫出真實資料中未涵蓋的情形與不能涵蓋的原因 |

## L18-24 5:9339685a2108

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 座標與列距照施法演出的兩種呼叫；原色是那兩種呼叫傳的值 | ghidra 0x2A9A2-0x2A9AF, 0x2B436-0x2B44F, 0x2B457-0x2B476 fd2_play_spell_cast_sequence | 保留 | |
| 0x21 是剪影，戰鬥與特殊攻擊演出擊中時畫目標 | ghidra 0x4E67E-0x4E68A fd2_rle_blit_sprite；ghidra 0x29789, 0x297F3-0x29831 fd2_execute_combat_hit_cinematic；ghidra 0x27D0A, 0x27DBF-0x27DEB fd2_execute_special_attack_skill；src src/include/anim.h:340 | 修改 | 補上用在哪些演出 |
| 0x820、0x2B0 是法術命中目標時的疊色，由 8～2 的步數與 0x20／0xB0 組成 | ghidra 0x2A70F, 0x2A753, 0x2A807, 0x2A824, 0x2AE42-0x2AE84 fd2_play_spell_cast_sequence；ghidra 0x2B9C0-0x2B9D5 fd2_step_figani_pose_animation；ghidra 0x29381-0x29393 fd2_blit_indexed_sprite | 修改 | 原寫「施法演出受擊時的疊色，背景用前者、地形底座用後者」，會讀成遊戲這樣畫背景；那是案例的分配 |
| 疊色的算式；0x820 加 8 後色階不變，0x2B0 加 2 | ghidra 0x4E772, 0x4E790-0x4E794, 0x4E7AB-0x4E7AF, 0x4E7C9-0x4E7CD fd2_rle_blit_sprite | 修改 | 原寫「旋轉量的加法也有兩種」；加 8 再 AND 7 等於沒有移動，改成寫出算式與各自的效果 |
| 這些演出以剪影與疊色畫的是 FIGANI.DAT 的單位畫格 | src src/anim/anicine.c:444-467；src src/spell/spellcin.c:1119-1122；ghidra 0x2AA6C-0x2AAA5 fd2_play_spell_cast_sequence；ghidra 0x52388 | 修改 | 新增：說明案例的圖像與模式的組合不是遊戲中的組合 |

## L26-29 3:465a1710e160

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 緩衝區 0 是整個檔，傳資源在檔中的位移；函式只讀圖像本身 | repo tools/func_io/func_io.py:353-354；run 自寫腳本：各圖像解碼用掉的長度等於資源長度，每列都剛好扣到寬度 | 保留 | |
| 緩衝區 1 清零，只寫不讀；寫入的像素都不是 0，雜湊看得出哪些像素沒有被寫 | ghidra 0x4E6A7, 0x4E6BC-0x4E6BE, 0x4E6D3, 0x4E6E1 fd2_rle_blit_sprite；repo tools/func_io/func_io.py:517-520；run 自寫腳本模擬 30 個案例：寫入的最小值，原色 21、剪影 0x21、疊色 0x20 與 0xB0，空白圖像的三個案例沒有寫入 | 修改 | 補上「寫入的像素都不是 0」，這是雜湊看得出略過像素的前提 |

## L31-31 1:dda649bd17d8

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 沒有回傳值，EAX 最低 byte 留著最後一個像素或命令 byte，不比 EAX | ghidra 0x4E693-0x4E6FA, 0x4E702-0x4E771, 0x4E77C-0x4E7F7 fd2_rle_blit_sprite；repo tools/func_io/func_io.py:624-641 | 修改 | 原寫「EAX 留著」；迴圈只改 AL，其餘位元還是 `palette_op` 的值 |
| 寫入的兩個遊戲全域由工具依名稱比對 | repo tools/func_io/func_io.py:459-483,707-718 | 保留 | |

## L33-156 124:a1f89161b051

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 規格區塊：第 2 章待命快照、回傳值不比；30 個案例是 10 張圖像乘三種 `palette_op` | repo tools/func_io/func_io.py:121-255；run 自寫腳本解析規格區塊：30 個案例，資源位移、座標、列距與 `palette_op` 都與正文相同 | 保留 | |

## 引用例外

| 引用 | 理由 |
| --- | --- |
| 0x59050 | BG.DAT 第 34 個資源在檔中的位移，不是 Ghidra 位址 |
| 0x5d384 | BG.DAT 第 36 個資源在檔中的位移，不是 Ghidra 位址 |
