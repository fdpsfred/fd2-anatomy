# tests/timing/rle_blit_with_palette_remap.md

判斷者：agent
commit：99b915e66

## L3-3 1:c6f35dfc189d

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 函式的六個參數、所在檔案與位址；每個像素經換色表轉換後畫進緩衝區 | ghidra 0x4E583-0x4E63C fd2_rle_blit_with_palette_remap；src src/gfx/blitspr.c:1187-1244 fd2_rle_blit_with_palette_remap | 保留 |  |
| 只有兩個施法演出函式呼叫它，各兩個呼叫點 | ghidra 0x2B371, 0x2B39D fd2_play_spell_cast_sequence；ghidra 0x2B79D, 0x2B7BF fd2_play_figani_animation_loop | 修改 | 補上四個呼叫位址，並明說沒有別的呼叫者（以交叉參考查得） |
| 每次連續呼叫兩次：BG.DAT 背景 (0, 0x32)、TAI.DAT 地形底座 (0xA4, 0x9D)，列距 0x140，同一張換色表 | ghidra 0x2A90F-0x2A942, 0x2AB1A-0x2AB43, 0x2B352-0x2B39D fd2_play_spell_cast_sequence；ghidra 0x2B788-0x2B7BF fd2_play_figani_animation_loop；ghidra 0x28052-0x28084, 0x28175-0x28189 fd2_execute_summon_spell_cast；ghidra 0x52381, 0x52393 | 保留 |  |
| 指令只取決於標頭的寬度與列數和命令串流：讀標頭、分派、計數與換列的位址 | ghidra 0x4E58C-0x4E596, 0x4E5C1-0x4E636 fd2_rle_blit_with_palette_remap | 保留 |  |
| 座標、列距、目的緩衝區與換色表只決定讀寫的位址與寫入的值 | ghidra 0x4E59C-0x4E5B8, 0x4E5BC, 0x4E5DC, 0x4E5F4, 0x4E60F, 0x4E62D fd2_rle_blit_with_palette_remap | 修改 | 原把算起點與換列跳躍量的範圍寫成 0x4E59C-0x4E5BC；0x4E5BC 是載入換色表的基底，改成到 0x4E5B8，三處查表也逐一列出位址 |

## L5-5 1:25f3b422d2c9

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 兩種計時快照停在等玩家操作的地方，不在施法演出中，所以直接呼叫 | repo tools/timing/timing.py:11-20 | 修改 | 原寫「都不會進入施法演出」；快照是停住的狀態，改成說明它停在哪裡 |
| 函式不讀遊戲狀態，只用 CH02 待命快照；快照已載入換色表 | ghidra 0x4E583-0x4E63C fd2_rle_blit_with_palette_remap；src src/life/main.c:97-100 main；ghidra 0x25CB3, 0x25CC6 main | 保留 | 讀的只有參數、圖像、換色表與自己剛寫入的兩個全域；換色表由 `main` 在開始時載入 |
| `dat` 讀進的 bytes 與 `fd2_load_dat_resource` 載入的相同；目的緩衝區是另一個 | ghidra 0x111BA-0x112A4 fd2_load_dat_resource；repo tools/timing/timing.py:411-421；run 以 `parse_spec` 解析規格區塊：圖像在 buf0～buf9，目的地是 buf10 | 保留 | 兩邊都取位移表中相鄰兩個值之間的 bytes |
| 呼叫依序用第 0～9 張換色表；遊戲用第 0x0B～0x16 張；換色表不影響路徑 | ghidra 0x2A75E, 0x2A812, 0x2A82F, 0x2B30F, 0x2B33D-0x2B350, 0x2B409 fd2_play_spell_cast_sequence；ghidra 0x2B688, 0x2B69F, 0x2B6B3, 0x2B778-0x2B786 fd2_play_figani_animation_loop；ghidra 0x4E5BC, 0x4E5DC, 0x4E5F4, 0x4E60F fd2_rle_blit_with_palette_remap；data FDOTHER.DAT[3]+0x6-0x2D | 修改 | 新增：規格用的表不是遊戲用在這個函式的那幾張，要說清楚。兩個函式的起點是 0x0B、0x0F、0x13，施法演出再加 1～3 |

## L7-16 9:9b3e229bc825

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 10 張圖像各自的寬度、列數、用到的命令與最大長度 | data BG.DAT[0]；data BG.DAT[5]；data BG.DAT[11]；data BG.DAT[34]；data BG.DAT[36]；data TAI.DAT[4]；data TAI.DAT[32]；run 自寫腳本逐命令解碼 BG.DAT 與 TAI.DAT 的全部圖像 | 修改 | 原寫「涵蓋每一條路徑與每種圖像形狀」，不對：TAI.DAT 還有 155 × 41、154 × 39、153 × 42 沒有選，隔點填色也有沒走到的路徑；刪掉這句，並改成逐張列出 |
| 隔點填色：TAI.DAT 17、24、29 各 1、1、2 個，TAI.DAT 32 有 4 個 | data TAI.DAT[17]；data TAI.DAT[24]；data TAI.DAT[29]；data TAI.DAT[32]；run 自寫腳本逐命令解碼 BG.DAT 與 TAI.DAT 的全部圖像：TAI.DAT 有 14 張用到隔點填色（17、24、29～37、43、44、55） | 修改 | 原寫「遊戲資料中只有這三張用到」，不對：共有 14 張，選的 10 張中 32 也用到 |

## L18-22 4:317547b06ddb

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 連續填色、逐像素轉換與跳過之後，接著下一個命令與結束一列都有出現 | ghidra 0x4E5E1-0x4E5E6, 0x4E617-0x4E61C, 0x4E628-0x4E62B fd2_rle_blit_with_palette_remap；run 自寫腳本統計 10 張圖像每個命令之後接下一個命令／換列的次數：填色 11205／315、轉換 3900／132、跳過 176／164、隔點填色 8／0 | 修改 | 新增：說明實際涵蓋的分支 |
| 非空圖像共 112 張 | data BG.DAT+0x6-0xE9；data TAI.DAT+0x6-0xE9；run 自寫腳本解析位移表：兩個檔各 57 筆，最後一筆長度 0，其餘各 56 張 | 保留 |  |
| 隔點填色只在 TAI.DAT，長度都是 1，`LOOP` 不會跳回；也沒有一列以隔點填色結束 | ghidra 0x4E5E8-0x4E600 fd2_rle_blit_with_palette_remap；run 自寫腳本逐命令解碼 BG.DAT 與 TAI.DAT 的全部圖像：29 個隔點填色長度都是 1，之後都接下一個命令 | 修改 | 新增：原文漏列這兩個沒有走到的情形 |
| 沒有減過頭的列、寬度 0 與列數 0；每列剛好扣到 0 | ghidra 0x4E5D8, 0x4E5ED-0x4E5F0, 0x4E60B, 0x4E625, 0x4E62F fd2_rle_blit_with_palette_remap；run 自寫腳本逐命令解碼 BG.DAT 與 TAI.DAT 的全部圖像：每列都剛好扣到 0，寬度與列數最小是 3，用掉的長度等於資源長度 | 保留 |  |

## L24-28 4:697a681abff5

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 指紋取圖像 0x6580 bytes 的雜湊；最長的真實圖像是 BG.DAT 5 的 25979 bytes，雜湊長度不超過測試緩衝區 | ghidra 0x4E58C, 0x4E594, 0x4E5C8-0x4E636 fd2_rle_blit_with_palette_remap；data BG.DAT[5]；repo tools/timing/spec.md；run 自寫腳本逐命令解碼 BG.DAT 與 TAI.DAT 的全部圖像：112 張中最長的是 BG.DAT 5，25979 bytes | 保留 |  |
| 其餘五個參數不列入：四個只用來算位址，換色表只當查表的基底，沒有分支看它們 | ghidra 0x4E59C-0x4E5B8, 0x4E5BC, 0x4E5DC, 0x4E5F4, 0x4E60F fd2_rle_blit_with_palette_remap | 保留 |  |

## L30-53 24:788ceca2f51e

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 規格區塊：CH02 待命快照、10 張圖像、10 個呼叫與指紋項，都與正文相同 | repo tests/timing/rle_blit_with_palette_remap.md；repo tools/timing/spec.md；run 以 `parse_spec` 解析：1 張快照、10 個 `dat`、10 個 `call`、1 個 `track`，編號、座標、列距、換色表與指紋項都與正文相同 | 保留 |  |

## 刪除

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 寬度 0 與列數 0「會跑到指令上限，不放進規格」 | ghidra 0x4E5E1, 0x4E62F fd2_rle_blit_with_palette_remap | 刪除 | 寬度 0 會繞回 65536 欄、列數 0 會畫 65536 列，是否到達上限取決於之後讀到的內容，沒有證據；真實圖像沒有這種標頭就足以說明不涵蓋 |
