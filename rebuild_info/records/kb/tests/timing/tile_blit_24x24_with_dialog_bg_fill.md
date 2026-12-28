# tests/timing/tile_blit_24x24_with_dialog_bg_fill.md

判斷者：agent
commit：aeafaf44a

## L3-3 1:48dc982c0d3a

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 函式的三個參數、所在檔案與位址；畫 24 × 24、透明處填 0x49 | ghidra 0x4DF4C-0x4DFBF fd2_tile_blit_24x24_with_dialog_bg_fill；ghidra 0x4DF60-0x4DF62, 0x4DFAD-0x4DFAF；src src/gfx/blittile.c:1290-1352 fd2_tile_blit_24x24_with_dialog_bg_fill | 保留 | |
| 五個呼叫點，畫的是城鎮清單面板的頭像格 | ghidra 0x2DC43 fd2_render_town_menu_panels；ghidra 0x2EBAF fd2_render_party_roster_grid；ghidra 0x2ECBE fd2_render_party_roster_with_item_stat_preview；ghidra 0x30BFA fd2_render_revive_members_grid；ghidra 0x311AC fd2_render_promote_candidates_grid | 保留 | |
| 傳入 `data_fd2_map_sprite_cache` 某一格的第 0～2 張圖像 | ghidra 0x2DA19-0x2DA28, 0x2DBE8-0x2DC25 fd2_render_town_menu_panels；ghidra 0x2EAA1-0x2EAAE, 0x2EB76-0x2EB8F fd2_render_party_roster_grid；ghidra 0x2EC86-0x2ECA0 fd2_render_party_roster_with_item_stat_preview；ghidra 0x30A58-0x30A66, 0x30BC1-0x30BDC fd2_render_revive_members_grid；ghidra 0x3102A-0x31038, 0x31174-0x3118E fd2_render_promote_candidates_grid | 修改 | 原寫「頭像快取」；放的是 FDICON.B24 的地圖小圖，不是對話頭像，改稱地圖小圖快取。畫格計數是 0～3，3 改用第 1 張 |
| 列距都是 `SCREEN_PITCH`（0x140） | ghidra 0x2DC27, 0x2EB91, 0x2ECA2, 0x30BDE, 0x31190；src src/include/gfx.h:12-16 | 保留 | |
| 執行的指令只取決於命令串流：依命令 byte 分派，以長度計數，以 BH 決定換列 | ghidra 0x4DF64-0x4DFB3 fd2_tile_blit_24x24_with_dialog_bg_fill | 保留 | |
| 列數固定 24；目的位址與列距只決定寫入的位址，不影響路徑 | ghidra 0x4DF55-0x4DF5B, 0x4DF60, 0x4DFB5, 0x4DFB7-0x4DFB9 fd2_tile_blit_24x24_with_dialog_bg_fill | 保留 | |

## L5-5 1:6b0b5b337729

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 函式不讀遊戲狀態，只用一張 CH01 待命快照直接呼叫 | ghidra 0x4DF4C-0x4DFBF fd2_tile_blit_24x24_with_dialog_bg_fill；repo tests/timing/tile_blit_24x24_with_dialog_bg_fill.md | 保留 | |
| FDICON.B24 以 `load` 整個讀進測試緩衝區，624010 bytes | data FDICON.B24+0x0-0x98589；repo tools/timing/timing.py:859-863 | 保留 | |
| 指到的圖像與 `fd2_load_map_sprites_to_cache` 讀進快取的 bytes 相同；位移表在檔案位移 6，第 i 張在 6 + 4 × i | ghidra 0x11033-0x1105E, 0x1106A-0x1107A, 0x110B5-0x110FD, 0x1113E-0x11196 fd2_load_map_sprites_to_cache；data FDICON.B24+0x6-0x1A49 | 保留 | 快取中的位移由表中的位移換算，圖像的 bytes 原樣讀入 |
| 測試緩衝區不在快照 RAM 內，運算式讀不到它，位移寫成字面值，數值見函式輸入輸出的規格 | repo tools/timing/timing.py:485-488；repo tools/emu/emu.py:89-90；repo tests/func_io/tile_blit_24x24_with_dialog_bg_fill.md | 修改 | 句子拆開，指向另一份規格的路徑改成連結；那份列出 9 張的位移，與本規格相同 |
| 目的緩衝區是另一個測試緩衝區 | repo tests/timing/tile_blit_24x24_with_dialog_bg_fill.md | 保留 | |

## L7-15 8:784d775c0bca

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 以形態分組，一個形態 12 張，第 p 個形態的第 f 張是第 12 × p + f 張；快取的一格放一個形態 | ghidra 0x1106A-0x1107A, 0x110A3, 0x110E5-0x110FD, 0x11172-0x11196 fd2_load_map_sprites_to_cache；data FDICON.B24+0x6-0x1A49 | 修改 | 原寫「140 個頭像」；檔案的分組是形態，不是頭像編號，全文改稱形態，並註明從 0 起算 |
| 420 張每列都剛好扣到 24 欄；四種命令各 10182、209、14845、16850 個；最長 504 bytes | data FDICON.B24+0x0-0x98589；run 自寫腳本逐張解碼 140 個形態的第 0～2 張，數字都相符，每張用掉的 bytes 也等於位移表的長度 | 保留 | |
| 隔點填色的長度都是 1，都不在列尾 | data FDICON.B24+0x0-0x98589；run 自寫腳本：209 個隔點填色的長度全是 1，沒有一個使剩餘欄數變成 0 | 修改 | 新增 |
| 選的 9 張涵蓋這些圖像走得到的每一條分支 | ghidra 0x4DF69, 0x4DF6D, 0x4DF7B, 0x4DF8F, 0x4DF95, 0x4DFA2, 0x4DFB3, 0x4DFB9 fd2_tile_blit_24x24_with_dialog_bg_fill；run 自寫腳本統計每種命令在列中與列尾的情形：420 張共出現 7 種，9 張都有 | 修改 | 原寫「涵蓋每一條路徑與每種圖像形狀」；長度大於 1 的隔點填色與以隔點填色結束的列沒有走到，「每種圖像形狀」沒有定義 |
| 形態 85 第 2 張的連續填色（51）與逐像素複製（61）最多 | data FDICON.B24+0x0-0x98589；run 自寫腳本：都是唯一的最大值 | 保留 | |
| 形態 6 第 0 張的隔點填色最多（8 個），四種命令都有 | data FDICON.B24+0x0-0x98589；run 自寫腳本：30、8、44、44 個命令，形態 6、38、118 的第 0～2 張與形態 56 第 2 張同為 8 個 | 修改 | 補上共有 10 張同數 |
| 形態 13 第 0 張的填底色最多（54 個） | data FDICON.B24+0x0-0x98589；run 自寫腳本：形態 13、45、63 的第 0 張同為 54 個 | 修改 | 補上共有 3 張同數 |
| 形態 18 第 2 張最長，504 bytes | data FDICON.B24+0x0-0x98589；run 自寫腳本：唯一的最大值 | 保留 | |
| 形態 39 第 0 張最短，24 bytes，每列一個 24 像素的填底色，整張空白 | data FDICON.B24+0x0-0x98589；run 自寫腳本：24 個填底色命令、長度都是 24，共 45 張是 24 bytes | 修改 | 補上共有 45 張同長、整張空白 |
| 形態 0 第 0、1、2 張是第一個形態的三張動畫畫格 | data FDICON.B24+0x6-0x11；ghidra 0x2DBE8-0x2DC22 fd2_render_town_menu_panels | 保留 | |
| 形態 139 第 2 張是最後一個形態的第 2 張，也是空白的 | data FDICON.B24+0x0-0x98589；run 自寫腳本：檔案共 1680 張即 140 個形態，這張只有 24 個填底色命令 | 修改 | 補上這張是空白的 |

## L17-17 1:3061587f674a

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 沒有走到減過頭的列、長度大於 1 的隔點填色、以隔點填色結束的列 | ghidra 0x4DF84-0x4DF91 fd2_tile_blit_24x24_with_dialog_bg_fill；data FDICON.B24+0x0-0x98589；run 自寫腳本解碼 420 張，三種情形都沒有 | 修改 | 原來只寫第一種，補上後兩種與位址 |

## L19-23 4:3bffd0e0b3ce

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 指紋只取 `rle_stream` 指向的 0x1F8 bytes，涵蓋最長的真實圖像 | ghidra 0x4DF64-0x4DFB3 fd2_tile_blit_24x24_with_dialog_bg_fill；data FDICON.B24+0x0-0x98589；run 自寫腳本：9 張的 0x1F8 bytes 都不同 | 保留 | |
| 形態 139 第 2 張之後不足 0x1F8 bytes 就到檔尾，緩衝區在檔案之後是 0，兩邊的雜湊仍相同 | data FDICON.B24+0x9849A-0x98589；repo tools/emu/emu.py:90；run 自寫腳本：9 張中只有這張超過檔尾，超過 264 bytes | 修改 | 原寫「最後幾張圖像」；選的圖像中只有這一張 |
| `dst_buf`、`stride` 只用來算位址，沒有分支看它們 | ghidra 0x4DF55-0x4DF5B, 0x4DFB5 fd2_tile_blit_24x24_with_dialog_bg_fill | 保留 | |

## L25-38 14:f2b0a5fc854a

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 規格區塊：CH01 待命快照、讀入 FDICON.B24、9 個呼叫的位移與列距、指紋 | repo tools/timing/spec.md；data FDICON.B24+0x6-0x1A49；run `tools/timing/timing.py` 的 `parse_spec` 讀得出全部內容，9 個位移都等於位移表第 12 × 形態 + 張 項，順序與正文相同 | 保留 | |

## 引用例外

| 引用 | 理由 |
| --- | --- |
| 0x6419d | 形態 85 第 2 張圖像在 FDICON.B24 中的位移，不是 Ghidra 位址 |
