# tests/func_io/rle_blit_with_palette_remap.md

判斷者：agent
commit：54b0bab85

## L3-3 1:67400e19f050

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 函式的六個參數、所在檔案與位址；每個像素經換色表轉換後畫進緩衝區 | ghidra 0x4E583-0x4E63C fd2_rle_blit_with_palette_remap；ghidra 0x4E5DC, 0x4E5F4, 0x4E60F；src src/gfx/blitspr.c:1187-1244 fd2_rle_blit_with_palette_remap | 修改 | 補上原版位址 |
| 寬度與列數存進兩個遊戲全域；列數每列減 1，結束時是 0 | ghidra 0x4E58C-0x4E596, 0x4E62F-0x4E636；ghidra 0x627B4 data_fd2_graphics_blit_width；ghidra 0x627B6 data_fd2_graphics_blit_row_count | 修改 | 原寫只把列數「存進」全域；它同時是列計數器，呼叫結束時比對到的值是 0 |
| 圖像是 BG.DAT、TAI.DAT 的真實資源；換色表取自 CH02 待命快照，是 FDOTHER.DAT 資源 3 | data FDOTHER.DAT[3]；ghidra 0x53A6D data_fd2_graphics_palette_remap_tables_base；src src/life/main.c:97-100；run 自寫腳本：原版 CH02 待命快照中這個全域指向的內容與 FDOTHER.DAT 資源 3 的 5990 bytes 完全相同 | 修改 | 補上換色表的來源資源 |

## L5-16 10:e39b3f2eebeb

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 10 張圖像與計數規格相同；案例名稱的數字是資源編號 | repo tests/timing/rle_blit_with_palette_remap.md；run 自寫腳本解析規格區塊並對照兩個檔的位移表：10 個案例的位移都等於名稱所寫編號的資源 | 修改 | 原把涵蓋的路徑擠在一句，讀者對不出哪張是哪條路徑；改成逐張列出編號，並加連結 |
| 各張的寬度、列數與用到的命令、最大長度 | data BG.DAT[0]；data BG.DAT[5]；data BG.DAT[11]；data BG.DAT[34]；data BG.DAT[36]；data TAI.DAT[4]；data TAI.DAT[32]；run 自寫腳本逐命令解碼這兩個檔的全部圖像 | 保留 | |
| 用到隔點填色的是 TAI.DAT 17、24、29、32，各 1、1、2、4 個 | data TAI.DAT[17]；data TAI.DAT[24]；data TAI.DAT[29]；data TAI.DAT[32]；run 自寫腳本逐命令解碼：TAI.DAT 17、24、29、32 的隔點填色數是 1、1、2、4 | 修改 | 原寫「用到隔點填色的三張、39 列的地形底座」；39 列的 TAI.DAT 32 也用到，是四張 |
| BG.DAT 沒有隔點填色，TAI.DAT 的長度都是 1，迴圈只跑一圈 | ghidra 0x4E5E8-0x4E5F9 fd2_rle_blit_with_palette_remap；run 自寫腳本逐命令解碼兩個檔的 112 張圖像：隔點填色只出現在 TAI.DAT，長度全部是 1 | 修改 | 新增：原本沒有寫出真實資料只走到長度 1 |
| 函式在遊戲中只畫 BG.DAT 與 TAI.DAT 的圖像 | ghidra 0x2B371, 0x2B39D, 0x2A90F-0x2A942, 0x2AB43 fd2_play_spell_cast_sequence；ghidra 0x2B79D, 0x2B7BF fd2_play_figani_animation_loop；ghidra 0x28055-0x28084, 0x28175-0x28189 fd2_execute_summon_spell_cast；ghidra 0x2B6A9-0x2B6B1, 0x2B766-0x2B76E；ghidra 0x52381, 0x52393 | 修改 | 新增：只有四個呼叫點；`fd2_play_figani_animation_loop` 的第三個呼叫者 `fd2_execute_special_attack_skill` 傳的法術編號落在 0x0A～0x1F，不會走到這兩個呼叫 |

## L18-18 1:c9b9cb04c5ff

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 座標與列距照遊戲的兩種呼叫 | ghidra 0x2B359-0x2B39D fd2_play_spell_cast_sequence；ghidra 0x2B78B-0x2B7BF fd2_play_figani_animation_loop | 保留 | |
| 案例依序用第 0～9 張換色表 | data FDOTHER.DAT[3]+0x6-0x2D；run 自寫腳本：10 個案例的位移欄位 0x6～0x2A 依序是第 0～9 張表的位移 | 修改 | 新增：原本沒有寫案例用哪幾張表 |
| 遊戲呼叫時用第 0x0B～0x16 張，紅、藍、白三組各 4 張 | ghidra 0x2A75E, 0x2A812, 0x2A82F, 0x2B30F, 0x2B33D-0x2B350, 0x2B409 fd2_play_spell_cast_sequence；ghidra 0x2B688, 0x2B69F, 0x2B6B3, 0x2B778-0x2B786 fd2_play_figani_animation_loop；src src/include/gfx.h:269-273 | 修改 | 新增：案例用的表不是遊戲用在這個函式的那幾張，要說清楚，以免誤會是遊戲的組合。兩個函式的起點是 0x0B、0x0F、0x13，施法演出再加 1～3 |
| 換色表只決定寫入的值，不影響路徑 | ghidra 0x4E5BC, 0x4E5DC, 0x4E5F4, 0x4E60F fd2_rle_blit_with_palette_remap | 修改 | 新增：說明用哪幾張表都可以的理由；分支只看命令 byte、剩餘欄數與列數 |

## L20-24 4:9d42ced46318

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 緩衝區 0 是整個檔，傳資源在檔中的位移；函式只讀圖像本身 | repo tools/func_io/func_io.py:353-354；run 自寫腳本：各圖像解碼用掉的長度等於資源長度，每列都剛好扣到寬度 | 保留 | |
| 緩衝區 1 是從快照複製的 0x100 bytes，以來源像素值為索引 | ghidra 0x4E5BF, 0x4E5DB-0x4E5DC, 0x4E5F3-0x4E5F4, 0x4E60E-0x4E60F fd2_rle_blit_with_palette_remap | 保留 | 查表前 EAX 的高位都是 0，索引只有 0～0xFF |
| 緩衝區 2 清零，只寫不讀；寫入的像素都不是 0，雜湊看得出哪些像素沒有被寫 | ghidra 0x4E5DF, 0x4E5F7-0x4E5F8, 0x4E612, 0x4E623 fd2_rle_blit_with_palette_remap；repo tools/func_io/func_io.py:517-520；run 自寫腳本以各案例的換色表轉換全部像素：寫入的最小值是 7，空白圖像的案例沒有寫入 | 修改 | 補上「轉換後寫入的像素都不是 0」，這是雜湊看得出略過像素的前提 |

## L26-26 1:dda649bd17d8

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 沒有回傳值，EAX 最低 byte 留著最後一個像素或命令 byte，不比 EAX | ghidra 0x4E5BF, 0x4E5C8, 0x4E5DC, 0x4E60F, 0x4E61E-0x4E63C fd2_rle_blit_with_palette_remap；repo tools/func_io/func_io.py:624-641 | 修改 | 原寫「留著最後一個像素」；最後一個命令是跳過時，留著的是命令 byte |
| 寫入的兩個遊戲全域由工具依名稱比對 | repo tools/func_io/func_io.py:459-483,707-718 | 保留 | |

## L28-81 54:f94cec54db65

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 規格區塊：第 2 章待命快照、回傳值不比、10 個案例 | repo tools/func_io/func_io.py:121-255；run 自寫腳本解析規格區塊：10 個案例，資源位移、換色表、座標與列距都與正文相同 | 保留 | |

## 引用例外

| 引用 | 理由 |
| --- | --- |
| 0x59050 | BG.DAT 第 34 個資源在檔中的位移，不是 Ghidra 位址 |
| 0x5d384 | BG.DAT 第 36 個資源在檔中的位移，不是 Ghidra 位址 |
