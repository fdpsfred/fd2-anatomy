# tests/timing/blit_battle_view_mosaic.md

判斷者：agent
commit：d29688f46

## L3-3 1:5bef098d9973

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 函式所在的檔案；從 +0x504 起把 0xC0 列 × 0x138 欄畫成 block_size × block_size 的馬賽克，來源與目的都是 320 寬 | ghidra 0x4E809-0x4E85A fd2_blit_battle_view_mosaic；src src/gfx/blitspr.c:935-1019 fd2_blit_battle_view_mosaic | 保留 | |
| 執行的指令只取決於 block_size 的低 byte；列數與欄數是固定的常數 | ghidra 0x4E830, 0x4E835, 0x4E832, 0x4E839 fd2_blit_battle_view_mosaic | 修改 | 原寫取決於 block_size；計數器只取 BL，高位只影響來源前進的距離 |
| 分支只看 DL、DH 何時歸 0，兩者的初值與重設值都是 BL | ghidra 0x4E832, 0x4E839, 0x4E83E-0x4E842, 0x4E84C-0x4E850 fd2_blit_battle_view_mosaic | 修改 | 原寫「都由 BL 重設」；四個位址中 0x4E832、0x4E839 是設定初值，補上 |
| 像素值只被搬移，兩個位址只是游標的起點 | ghidra 0x4E810-0x4E81C, 0x4E83B-0x4E83D, 0x4E844, 0x4E849, 0x4E852 fd2_blit_battle_view_mosaic | 保留 | |

## L5-5 1:7203d0af3485

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 只有兩個呼叫者，呼叫點與 block_size 的範圍（1～0x10、0x11～1） | ghidra 0x1F1DA, 0x1F25D-0x1F26C, 0x1F2EC-0x1F2F1 fd2_animate_phase_banner_slide_in；ghidra 0x1F318, 0x1F33C-0x1F34E, 0x1F3CE-0x1F3D2 fd2_animate_phase_banner_slide_out；src src/anim/anicombt.c:1131-1165 fd2_animate_phase_banner_slide_in；src src/anim/anicombt.c:1202-1244 fd2_animate_phase_banner_slide_out | 保留 | |
| 目的是堆積上的畫格，來源是工作區，這時開頭存著 320 寬的畫面複本 | ghidra 0x1F1DF-0x1F1F9, 0x1F239-0x1F245, 0x1F264-0x1F26B fd2_animate_phase_banner_slide_in；ghidra 0x1F31D-0x1F32A, 0x1F346-0x1F34D fd2_animate_phase_banner_slide_out；ghidra 0x1A527-0x1A53B, 0x1A5D1-0x1A5E8 fd2_run_full_turn_cycle；src src/battle/btl_turn.c:712-714,738-740 fd2_run_full_turn_cycle | 修改 | 補上複製畫面的位址；兩個動畫之間只有 `delay`，所以滑出時複本還在 |
| 驅動以快照中的工作區當來源、測試緩衝區 1 當目的，涵蓋遊戲會傳的全部 17 個值；待命時工作區不是畫面複本 | repo tests/timing/blit_battle_view_mosaic.md；repo tools/timing/spec.md；ghidra 0x11CDD-0x11D36 fd2_composite_battle_frame | 修改 | 原寫驅動「照這個用法」，會讓人以為快照中的工作區也是畫面複本；待命時那裡是從 +0x8088 起、列距 0x1C8 的戰場畫面 |
| block_size 為 1 時兩個計數器每次都歸 0；2 以上時在列中與列間都有兩種情形 | ghidra 0x4E83E-0x4E856 fd2_blit_battle_view_mosaic；run 自寫腳本依 asm 模擬 DL、DH 遞減 0x138 次與 0xC0 次：1 時沒有不歸 0 的，2～0x11 每個值兩種都有 | 修改 | 句子寫清楚哪個計數器管列中、哪個管列間 |
| 寬或高不被整除時邊緣的方塊不完整，0x11 是最大的方塊，兩個方向都是這種情形 | ghidra 0x4E830, 0x4E835 fd2_blit_battle_view_mosaic；run 自寫腳本算 0x138 與 0xC0 除以 1～0x11 的餘數：0x11 是 6 與 5，5、7、9、0xA、0xB、0xE、0xF 兩個餘數也都不是 0，0xD 與 0x10 有一個不是 0 | 修改 | 原句會讀成只有 0x11 不被整除 |
| 函式不讀遊戲狀態，只用 CH02 待命一張快照 | ghidra 0x4E809-0x4E85A fd2_blit_battle_view_mosaic；repo tests/timing/blit_battle_view_mosaic.md | 保留 | |

## L7-7 1:611e37234c39

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 低 byte 為 0 時計數器遞減 256 次才歸 0，遊戲不會傳，不放進規格 | ghidra 0x4E83E, 0x4E84C fd2_blit_battle_view_mosaic；ghidra 0x1F1DA, 0x1F2EE fd2_animate_phase_banner_slide_in；ghidra 0x1F318, 0x1F3D0 fd2_animate_phase_banner_slide_out | 修改 | 意思不變，把「每塊 256 次」寫成完整的句子 |

## L9-13 4:cbc9fb7d31d8

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 指紋取第 1 個參數的值，路徑只取決於它 | ghidra 0x4E80D, 0x4E832, 0x4E839, 0x4E842, 0x4E850 fd2_blit_battle_view_mosaic；repo tools/timing/spec.md | 保留 | |
| 目的與來源指標不參與判斷，所以不列入 | ghidra 0x4E810-0x4E81C, 0x4E83B-0x4E83D, 0x4E844, 0x4E849, 0x4E852 fd2_blit_battle_view_mosaic | 修改 | 原寫「只在 0x4E80D-0x4E81C 載入並加 0x504」；0x4E80D 載入的是 block_size，指標之後也會前進，改成只當游標 |

## L15-35 21:6f03a1815bca

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 規格區塊：CH02 待命快照、17 個呼叫（1～0x11 各一次）、來源與目的、指紋項都與正文相同 | repo tools/timing/spec.md；run 以 `tools/timing/timing.py` 的 `parse_spec` 解析：1 張快照、17 個驅動呼叫、1 個追蹤 | 保留 | |
