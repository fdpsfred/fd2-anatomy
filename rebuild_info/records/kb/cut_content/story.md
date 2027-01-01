# cut_content/story.md

判斷者：agent
commit：3680d8476

## L3-3 1:07692a25de5c

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 本檔收的條目種類 | repo rebuild_info/records/cut_content/C017.md；repo rebuild_info/records/cut_content/C035.md；repo rebuild_info/records/cut_content/C024.md；repo rebuild_info/records/cut_content/C083.md；repo rebuild_info/records/cut_content/C057.md；run `python tools/cut_content/entries.py check` 對本檔 17 條核對名稱與分類 | 保留 | |

## L5-5 1:9deaeccbd1e9

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 正本的位置 | repo chapters/_index.md；repo resource_info/fdfield.md；repo resource_info/fdshap.md；repo resource_info/fdtxt.md | 保留 | |
| 編號從 0 起算 | data FDTXT.DAT[0]；data FDFIELD.DAT[0]；ghidra 0x10BCB-0x10BF6 fd2_place_spawn_group_and_dump_tmp | 保留 | |

## L7-7 1:c663dca365ef

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 依組別放置，載入時放第 0 組 | ghidra 0x10BCB-0x10BF6 fd2_place_spawn_group_and_dump_tmp；ghidra 0x10B3C-0x10B3E fd2_load_chapter_battle_data | 保留 | |
| 沒有指定的組不會出場 | ghidra 0x10BEE；run 在 Ghidra 查 0x10C50 的 xref，建立單位的函式只有放置函式這一個呼叫者 | 保留 | |

## L13-13 1:c188ef5222ab

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 位置 | data FDTXT.DAT+0x2F46-0x2F59；data FDTXT.DAT+0x62A8-0x62BB | 保留 | |

## L15-15 1:ef44e4a74c58

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 六頁都是下方對話框、角色編號 0（索爾）的一句話 | data FDTXT.DAT+0x2F46-0x2F59；data FDTXT.DAT+0x3634-0x3647；data FDTXT.DAT+0x467C-0x4699；data FDTXT.DAT+0x49DE-0x49FB；data FDTXT.DAT+0x55EC-0x5609；data FDTXT.DAT+0x62A8-0x62BB；repo rebuild_info/records/dialog_speakers/characters.tsv | 保留 | |
| 其他章與共用文字沒有 | run 用 python 解出 FDTXT.DAT 全部 34 筆 1,016 頁，搜尋「奈」「捏」「碗糕」，只有這六頁 | 保留 | |

## L17-20 4:f65fa593dcb3

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 各章的台詞 | data FDTXT.DAT+0x2F46-0x2F59；data FDTXT.DAT+0x3634-0x3647；data FDTXT.DAT+0x62A8-0x62BB；data FDTXT.DAT+0x467C-0x4699；data FDTXT.DAT+0x49DE-0x49FB；data FDTXT.DAT+0x55EC-0x5609 | 保留 | |

## L22-22 1:3d7d556ab490

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 各章顯示的頁不含這六頁 | ghidra 0x32866, 0x328E4, 0x3294A fd2_chapter_01_init；ghidra 0x32D5E, 0x32DB3, 0x32E1C, 0x32E85 fd2_chapter_02_init；ghidra 0x32ECB, 0x32F33, 0x32F6E, 0x32FAB fd2_chapter_03_init；ghidra 0x32FEE, 0x33042 fd2_chapter_04_init；ghidra 0x3306F, 0x330E4, 0x3312B fd2_chapter_05_init；ghidra 0x33464, 0x347D2, 0x34808, 0x3491D, 0x34873, 0x348C7；repo rebuild_info/records/cut_content/C017.md | 保留 | |
| 單位被擊倒的台詞也沒有指到 | ghidra 0x1AC26-0x1AC49 fd2_process_battle_drop_entries；data FDFIELD.DAT[1]+0x83；data FDFIELD.DAT[4]+0x83；data FDFIELD.DAT[7]+0x83；data FDFIELD.DAT[10]+0x83；data FDFIELD.DAT[13]+0x83；data FDFIELD.DAT[16]+0x83 | 保留 | |
| 寶箱與埋藏物用共用文字 | ghidra 0x19166, 0x19229, 0x192BE, 0x1939C, 0x193F3, 0x194BC, 0x19549 fd2_handle_tile_event_interaction | 保留 | |

## L23-23 1:974294b8ae96

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 與結尾對話相鄰 | ghidra 0x22F17, 0x22F8A, 0x230C7, 0x23150, 0x2319D, 0x231DD, 0x2326B, 0x232E1 | 保留 | |
| 比較像通用反應或測試台詞 | infer 六章各一頁、只有兩種內容、都不提劇情，位置都緊鄰結尾對話，沒有程式或資料可以證實 | 保留 | |

## L24-24 1:627dee68849b

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 筆號與頁碼 | data FDTXT.DAT[1]；data FDTXT.DAT[2]；data FDTXT.DAT[3]；data FDTXT.DAT[4]；data FDTXT.DAT[5]；data FDTXT.DAT[6]；run `python tools/decoders/fdtxt_dialog_decoder.py --idx 1`，第 10 頁是這一句 | 保留 | |

## L28-28 1:b53b32d86b27

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 位置 | data FDSHAP.DAT[0] | 保留 | |

## L30-30 1:4c423c41d1b9

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 每張地圖用自己的一組 | data FDFIELD.DAT[1]；run 以 python 讀出 33 張地圖的圖磚組編號，都等於地圖編號 | 保留 | |
| 1216 格、700 種 | data FDSHAP.DAT[0]；data FDFIELD.DAT[0]；run 以 python 將 33 組共 8256 格全部解碼成像素，逐點比對沒用到的格子與會顯示的格子 | 保留 | |
| 大部分是轉角、底色與排法 | run 把 33 組圖磚轉成圖逐組看過，各組的內容見 `rebuild_info/records/cut_content/C024.md` | 保留 | |

## L32-44 13:ae2c4f7caa50

commit：637bbae4a

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 各組的圖磚與內容 | data FDSHAP.DAT[16]；data FDSHAP.DAT[24]；data FDSHAP.DAT[34]；data FDSHAP.DAT[40]；data FDSHAP.DAT[44]；data FDSHAP.DAT[58]；data FDSHAP.DAT[64]；run 將這些圖磚轉成圖拼起來看過，紀錄在 `rebuild_info/records/cut_content/C024.md` | 保留 | |
| 附的十一張圖是各列的圖磚，內容與「畫的東西」一欄相符 | run `python tools/cut_content/media.py make`，逐張看過 media/story/c024a-*.png | 保留 | |
| 0x16 組的 0x135、0x137 是同一座石像的上下兩格 | run 把兩格上下拼起來看過，第 23 章的地圖把底座相同的 0x20、0x21 放在別的石像上半的正下方，以 python 列出每一處；data FDFIELD.DAT[66] | 修改 | 原把 0x137 單獨認作石碑 |
| 0xC8、0xD8、0x29、0x2D 有同樣的圖 | run 以 python 逐點比對 33 組 8256 格 | 保留 | |
| 第 18 章的吊橋是左右走向 | data FDFIELD.DAT[51]；run 把第 18 章的地圖拼成圖後看過 | 保留 | |

## L46-46 1:2b50c970e601

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 取圖的規則 | ghidra 0x12239-0x12261, 0x121CB-0x121F8 fd2_composite_battle_tile_map；ghidra 0x12B47-0x12B7E fd2_blit_animated_tile_at_pos | 保留 | |
| 只有寶箱會改圖磚編號 | ghidra 0x122A2-0x122CD fd2_tick_tile_event_animations；run 在 Ghidra 列出地圖指標 0x53A51 的全部引用，寫入圖磚編號的只有這一處 | 保留 | |
| 地圖用不到這些編號 | data FDFIELD.DAT[0]；run 以 python 逐張地圖、逐格計算 | 保留 | |

## L47-47 1:ce65881e8219

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 地圖沒有缺口 | run 把 33 張地圖都拼成圖看過 | 保留 | |
| 整套畫好再挑、另一種場景、暫定顏色 | infer 圖都依同樣的轉角順序成套排列，帳篷與房間的圖齊全，沒有文字或程式說明原本的用途 | 保留 | |

## L48-48 1:70707961a89c

commit：637bbae4a

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 圖磚圖的筆號 | ghidra 0x10955, 0x1096F fd2_load_chapter_battle_data；data FDSHAP.DAT[64] | 保留 | |
| 圖磚依編號由左到右、由上到下排列 | repo tools/media_convert/rules.md；repo cut_content/media/_index.md | 保留 | |
| 全部格號的位置 | repo rebuild_info/records/cut_content/C024.md | 保留 | |
| 火球與魔法陣不計在內 | run 沒用到的 4263 格＝單色或透明 1296＋別處看得到 1672＋別處看不到 1216＋火球與魔法陣 79 | 保留 | |

## L52-52 1:b20953c5162e

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 位置 | data FDFIELD.DAT+0x39EE2-0x3A0B5 | 保留 | |

## L54-54 1:27d58cee08c5

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 十八筆、武器與防具 | data FDFIELD.DAT[94]+0x2；data FDFIELD.DAT+0x39EE2-0x3A0B5；repo assets/proper_nouns.md | 保留 | |

## L56-60 5:649068b8e464

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 各筆的陣營、形態、等級與出場組 | data FDFIELD.DAT+0x39EE2-0x3A0B5；repo assets/proper_nouns.md；run 用 python 逐筆印出這十八筆的 26 byte | 保留 | |

## L62-62 1:8de709091457

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 只在序章使用 | ghidra 0x3252E, 0x327EB fd2_chapter_01_init；run 在 Ghidra 列出 0x53C03 的全部寫入點，設成 0x1F 的只有 0x3252E | 保留 | |
| 放置的組別 | ghidra 0x32553-0x32555, 0x3260E-0x32610, 0x3269A-0x3269C fd2_chapter_01_init；ghidra 0x10B3C-0x10B3E fd2_load_chapter_battle_data；run 用 tools/cut_content/ 的 story.py 列出地圖 31 的出場組是 0、1、3、5 | 保留 | |
| 放上場的五筆 | data FDFIELD.DAT+0x39E60-0x39EE1；repo rebuild_info/records/dialog_speakers/entry_32.tsv | 保留 | |
| 座標都是 (0,0) | data FDFIELD.DAT+0x3A188-0x3A23B | 保留 | |

## L63-63 1:5ac2d0b162b8

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 與第 1 章同號的紀錄相同之處 | data FDFIELD.DAT[1]；data FDFIELD.DAT[94]；run 用 python 逐 byte 比對兩份名單，不同的只有陣營、形態、武器、出場組與掉落 | 保留 | |
| 以第 1 章為底、士兵是留下來的、強敵像演員 | infer 兩份名單大部分相同、三名士兵只差出場組、敵人的等級很低，但沒有編輯過程的證據 | 保留 | |
| 對話與過場沒有他們 | data FDTXT.DAT[32]；ghidra 0x633A0-0x63492；run `python tools/decoders/fdtxt_dialog_decoder.py --idx 32`，全文讀過，九個過場腳本只動到索爾、亞雷斯、蓋亞與悠妮 | 保留 | |

## L64-64 1:fdb227313f90

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 形態編號 | data FDFIELD.DAT+0x39EE2-0x3A0B5；repo assets/proper_nouns.md | 保留 | |
| 在別章都看得到 | run 用 tools/cut_content/ 的 story.py 列出 33 張地圖會放置的紀錄，這十六種形態都在其中 | 保留 | |

## L66-66 1:e9dc0457e626

commit：637bbae4a

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 各列的單位：五名夥伴、十種敵人、士兵 | run `python tools/cut_content/media.py make story/c035-fdicon.png`，看圖，逐格看過；repo rebuild_info/records/cut_content/C035.md | 保留 | |

## L70-70 1:5f9c3a4523a7

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 位置 | data FDTXT.DAT+0x1CA36-0x1CAE9 | 保留 | |

## L72-72 1:dcf1ddc3276d

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 播出的最後一句與淡出 | data FDTXT.DAT[32]+0x5D4；ghidra 0x327AF-0x3281D fd2_chapter_01_init | 保留 | |
| 這一頁內容完整 | data FDTXT.DAT+0x1CA36-0x1CAE9 | 保留 | |

## L74-86 13:fd86502b5835

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 對話全文 | data FDTXT.DAT[32]+0x7E8；run `python tools/decoders/fdtxt_dialog_decoder.py --idx 32` 第 10 頁，由指令碼照錄，只略去換行與結束的控制碼，換頁寫成 ▼ | 保留 | |
| 說話者 | repo rebuild_info/records/dialog_speakers/entry_32.tsv | 保留 | |

## L88-88 1:296860267aa0

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 只顯示第 0～9 頁 | ghidra 0x3257E, 0x325B9, 0x325F4, 0x3263B, 0x32676, 0x326BB, 0x326F6, 0x32731, 0x3276C, 0x327A7 fd2_chapter_01_init | 保留 | |
| 接著停止音樂、播放過場、換成第 1 章 | ghidra 0x327AF-0x3281D fd2_chapter_01_init | 保留 | |
| 只在這一幕載入 | ghidra 0x108AB-0x108C4 fd2_load_chapter_battle_data；ghidra 0x3252E fd2_chapter_01_init | 保留 | |

## L89-89 1:614349533883

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 原本的位置 | infer 依第 9 頁的最後一句、這一頁的內容與過場的動作推測，沒有程式指到這一頁 | 保留 | |
| 第 9 頁的最後一句 | data FDTXT.DAT[32]+0x5D4 | 保留 | |
| 過場的動作 | ghidra 0x6343E-0x63492；repo rebuild_info/records/dialog_speakers/entry_32.tsv | 保留 | |

## L90-90 1:471f34222849

commit：637bbae4a

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 頁碼 | data FDTXT.DAT[32]+0x7E8；data FDTXT.DAT[32]+0x5D4 | 保留 | |
| 第 9 頁的全文在 endgame_text.md 的 Entry 32 Page 9 | repo assets/text/endgame_text.md；run `python tools/cut_content/media.py check`，把遊戲檔的這一頁與該檔逐字比對 | 保留 | |

## L94-94 1:7b8a1ad31b21

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 位置 | data FDTXT.DAT+0x5BC-0x605 | 保留 | |

## L96-96 1:0b80f12bc760

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 內容 | data FDTXT.DAT+0x5BC-0x605；data FDOTHER.DAT+0xB7F7-0xBC76 | 保留 | |
| 共用文字的用途 | ghidra 0x25CF9-0x25D14 main；src src/include/dialog.h:16-18 | 保留 | |

## L97-97 1:3b45c1440f23

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 寫死的頁碼最小是 0x19A | ghidra 0x15F84 fd2_display_dialog_scene；run 用 tools/cut_content/ 的 program.py 列出 90 個使用共用文字的呼叫點的頁碼 | 保留 | |
| 算出來的頁碼都大於 0 | src src/include/dialog.h:16-18；ghidra 0x526FA-0x52741；ghidra 0x5265F-0x5266A；ghidra 0x16067, 0x1609D fd2_display_dialog_scene；repo rebuild_info/records/cut_content/C060.md | 保留 | |
| 人物名稱是編號加 1 | ghidra 0x181CE-0x181DA fd2_render_full_char_stat_panel | 保留 | |

## L98-98 1:b4296633bc1a

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 字型的編號順序 | run 用 python 從第 0 筆第 0 頁依序讀到最後，字第一次出現的編號依序是 0～1,823，沒有例外 | 保留 | |
| 數值直接當格號 | ghidra 0x160E6-0x16119 fd2_display_dialog_scene | 保留 | |
| 用來固定位置 | infer 它排在文字檔最前面，內容依序是 0～9 與 A～Z，而數值的顯示方式需要數字正好在第 0～9 格 | 保留 | |

## L99-99 1:b37a37fd7d50

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 文字與字模的位置 | data FDTXT.DAT+0x5BC-0x605；data FDOTHER.DAT+0xB7F7-0xBC76；data FDOTHER.DAT[4] | 保留 | |

## L101-101 1:ab9edd682abb

commit：637bbae4a

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 0～9 與 A～Z 依格號排列 | run `python tools/cut_content/media.py make story/c060-fdother-0x04.png`，看圖 | 保留 | |

## L105-105 1:4f6cf700e015

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 位置 | data FDFIELD.DAT+0xD73-0xE28 | 保留 | |

## L107-107 1:673471c67849

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 七筆、LV1、敵方 | data FDFIELD.DAT+0xD73-0xE28 | 保留 | |
| 座標 | data FDFIELD.DAT+0xECF-0xEF8 | 保留 | |
| 名單的其他單位 | data FDFIELD.DAT+0xB1D-0xD72；data FDTXT.DAT[1] | 保留 | |

## L109-113 5:9e834bee52e7

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 單位、裝備與出場組 | data FDFIELD.DAT+0xD73-0xE28；repo assets/proper_nouns.md | 保留 | |

## L115-115 1:021533d81214

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 第 30 筆 | data FDFIELD.DAT[1]+0x1-0x2；data FDFIELD.DAT+0xE29-0xE42 | 保留 | |
| 地圖 31 的八筆 | data FDFIELD.DAT+0x3A0B6-0x3A185；data FDFIELD.DAT+0x3A212-0x3A23B；run 用 python 逐 byte 比對兩份名單 | 保留 | |

## L117-117 1:bebb4194757e

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 第 1 章的組別 | ghidra 0x10B3C-0x10B3E fd2_load_chapter_battle_data；ghidra 0x32899-0x3289B, 0x328B9-0x328BB fd2_chapter_01_init；ghidra 0x341F0-0x341F2, 0x3425A-0x3425C, 0x342CC-0x342CE, 0x34334-0x34336, 0x34395-0x34397；data FDFIELD.DAT+0xA9D-0xAEC；run 用 tools/cut_content/ 的 story.py 列出地圖 0 的出場組是 0～7 | 保留 | |
| 序章第二個場景的組別 | ghidra 0x32553-0x32555, 0x3260E-0x32610, 0x3269A-0x3269C fd2_chapter_01_init | 保留 | |
| 只看前 30 筆 | ghidra 0x10BCB-0x10BF6 fd2_place_spawn_group_and_dump_tmp | 保留 | |

## L118-118 1:11cf8fde5933

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 資料足以使用 | ghidra 0x10CC6-0x10D4C fd2_init_runtime_char_for_battle；data FDFIELD.DAT+0xD73-0xE28 | 保留 | |
| LV1 的敵方紀錄只有這一批 | run 用 python 逐筆列出 33 張地圖陣營 0、等級 1 的紀錄，只有第 1 章與地圖 31 的這 16 筆 | 保留 | |
| 對話與過場沒有他們 | data FDTXT.DAT[1]；ghidra 0x62980-0x62A3C；run `python tools/decoders/fdtxt_dialog_decoder.py --idx 1`，全文讀過，沒有提到獸人 | 保留 | |
| 八筆是複製過去的 | infer 兩份名單只差一個 byte，座標又全是 0，但沒有編輯過程的證據 | 保留 | |

## L119-119 1:b5c26fbf53fd

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 形態編號 | data FDFIELD.DAT+0xD73-0xE28；repo assets/proper_nouns.md | 保留 | |
| 在別章看得到 | run 用 tools/cut_content/ 的 story.py 列出會放置的紀錄：獸人隊長在第 11～17 章，敵方的士兵在第 3、6、7、9 章 | 保留 | |

## L121-121 1:617eeb11f80a

commit：637bbae4a

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 左是獸人隊長，右是士兵 | run `python tools/cut_content/media.py make story/c073-fdicon.png`，看圖 | 保留 | |

## L125-125 1:4f8a4e3485f0

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 位置 | data FDSHAP.DAT[18]；data FDSHAP.DAT+0x119A30 | 保留 | |

## L127-127 1:e63c09b278a5

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 火球的樣子與大小 | data FDSHAP.DAT+0x119A30；run 以 `python tools/media_convert/convert.py` 轉出 16 格，拼成 4×4 後看過 | 保留 | |
| 黑色相同 | data FDSHAP.DAT+0x119A30；data FDFIELD.DAT[27]；run 以 python 讀出像素，都是第 254 色 | 保留 | |
| 其他組沒有 | run 以 python 把 33 組共 8256 格全部解碼，逐點比對 | 保留 | |

## L128-128 1:154731141714

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 地圖沒有用到 | data FDFIELD.DAT[27]；run 以 python 逐格取低 10 位元統計 | 保留 | |
| 動畫、遮蓋與寶箱換不到 | ghidra 0x12239-0x12261, 0x121CB-0x121F8 fd2_composite_battle_tile_map；ghidra 0x12B47-0x12B7E fd2_blit_animated_tile_at_pos；ghidra 0x122A2-0x122CD fd2_tick_tile_event_animations；data FDSHAP.DAT[19] | 保留 | |
| 開場、事件與結尾不改地圖 | ghidra 0x3332B-0x33362 fd2_chapter_10_init；ghidra 0x34BE7-0x34C1D；ghidra 0x34C1E-0x34C6B；ghidra 0x34C6C-0x34C71；ghidra 0x235F9-0x2378F fd2_chapter_10_end | 保留 | |

## L129-129 1:723a8eabe1b1

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 原本想放在這個洞窟 | infer 圖磚只在這一組，黑邊與洞窟外同色，但沒有程式、文字或地圖說明用途 | 保留 | |
| 對話沒有提到 | data FDTXT.DAT[10]；run `python tools/decoders/fdtxt_dialog_decoder.py --idx 10`，搜尋「火」「光」，沒有提到火球 | 保留 | |

## L130-130 1:fd185ea60c1d

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 排列 | data FDSHAP.DAT+0x119A30 | 保留 | |

## L132-132 1:fd9cf4c95617

commit：637bbae4a

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 16 格拼成一個大火球 | run `python tools/cut_content/media.py make story/c074-fdshap-0x09.png`，看圖 | 保留 | |

## L136-136 1:0fd5ded59944

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 位置 | data FDFIELD.DAT[40]；data FDFIELD.DAT+0x12FBC-0x1303D | 保留 | |

## L138-138 1:aae57295af09

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 五筆的內容 | data FDFIELD.DAT+0x12FBC-0x1303D；repo assets/proper_nouns.md | 保留 | |
| 與 23 名獸人相同 | data FDFIELD.DAT+0x1303E-0x13057；run 用 python 讀第 14 章的 70 筆紀錄，逐筆比對與計數 | 保留 | |
| 位置 | data FDFIELD.DAT+0x13662-0x1367F；data FDFIELD.DAT[39] | 保留 | |

## L139-139 1:7e134fa3f776

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 出場組 255 | data FDFIELD.DAT+0x12FBC-0x1303D | 保留 | |
| 只放第 0、1 組 | ghidra 0x10B3C-0x10B3E fd2_load_chapter_battle_data；ghidra 0x23919-0x2391B fd2_chapter_14_end；run 用 tools/cut_content/ 的 story.py 列出地圖 13 的出場組是 0、1 | 保留 | |

## L140-140 1:b9a3605edfd2

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 喚醒 56 個 | ghidra 0x34E52-0x34E57 fd2_chapter_event_handler_0a__ch14_ai_ctrl | 保留 | |
| 開場的敵人 51 個 | data FDFIELD.DAT[40]+0x83；run 用 python 數第 0 組的紀錄 | 保留 | |
| 後來才改成不出場 | infer 喚醒的 56 個與 51 + 5 剛好相等，且五筆夾在第 0 組的紀錄中間，但沒有修改過程的直接證據 | 保留 | |
| 改成第 0 組後的樣子 | run 只改 FDFIELD.DAT 複本的出場組，以未修改的原版執行檔實跑，起點、按鍵與觀察值在 `rebuild_info/records/cut_content/C075.md`「實跑」 | 保留 | |

## L141-141 1:cfcff94d5d3f

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 形態編號 | data FDFIELD.DAT+0x12FBC-0x1303D；data FDFIELD.DAT+0x1303E-0x13057 | 保留 | |

## L143-143 1:50814052a196

commit：637bbae4a

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 獸人的地圖小圖 | run `python tools/cut_content/media.py make story/c075-fdicon-0x66-0.png`，看圖 | 保留 | |

## L147-147 1:cb4b3937f2b3

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 位置 | data FDTXT.DAT+0x17A78-0x17C4B | 保留 | |

## L149-149 1:15d5f768d21a

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 開場的經過 | ghidra 0x33D59-0x33DB5 fd2_chapter_28_init；ghidra 0x33594-0x3359F | 保留 | |
| 六句與說話者 | data FDTXT.DAT+0x17A78-0x17C4B；repo rebuild_info/records/dialog_speakers/entry_28.tsv；repo rebuild_info/records/dialog_speakers/characters.tsv | 保留 | |

## L151-177 27:942117ee8c01

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 對話全文 | data FDTXT.DAT[28]+0x224；run `python tools/decoders/fdtxt_dialog_decoder.py --idx 28` 第 1 頁，由指令碼照錄，只略去換行與結束的控制碼，換頁寫成 ▼ | 保留 | |
| 說話者 | repo rebuild_info/records/dialog_speakers/entry_28.tsv；repo rebuild_info/records/dialog_speakers/characters.tsv | 保留 | |

## L179-179 1:f45c0f28ed82

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 開場只顯示第 0 頁 | ghidra 0x33D59-0x33DB5 fd2_chapter_28_init；ghidra 0x35822-0x35893 fd2_cinematic_place_spawn_group_with_white_flash | 保留 | |
| 事件顯示第 2～6 頁 | ghidra 0x359E9, 0x35A1E, 0x35A69, 0x35A9E, 0x35B34, 0x35B66, 0x35B97 | 保留 | |
| 結尾顯示第 7 頁 | ghidra 0x25485-0x25487 fd2_chapter_28_end | 保留 | |
| 擊倒的對話 | ghidra 0x1AC26-0x1AC49 fd2_process_battle_drop_entries；data FDFIELD.DAT[82]；run 用 tools/cut_content/ 的 story.py 逐筆列出地圖 27 的掉落，沒有對話 | 保留 | |

## L180-180 1:d224b48cc09b

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 接在兩批敵人之後 | infer 說話者的序號要放出第一批敵人後才有效，台詞是迎戰前的警報，但沒有製作過程的證據 | 保留 | |
| 序號 20 與 21 是兩名機甲隊長 | data FDFIELD.DAT+0x31C5B-0x31C5D；data FDFIELD.DAT+0x31CDE-0x31D11；ghidra 0x163A1-0x163B7 fd2_display_dialog_scene；ghidra 0x10987-0x1099A fd2_load_chapter_battle_data | 保留 | |
| 第 29 章的開場 | ghidra 0x33E10-0x33E37 fd2_chapter_29_init | 保留 | |

## L181-181 1:88ad4629fba1

commit：637bbae4a

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 文字與頭像 | data FDTXT.DAT[28]+0x224；data DATO.DAT[116]；repo rebuild_info/records/dialog_speakers/entry_28.tsv | 保留 | |

## L183-183 1:b19c8afcbd1c

commit：637bbae4a

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 機甲隊長的頭像 | run `python tools/cut_content/media.py make story/c081-dato-0x74-0.png`，看圖 | 保留 | |

## L187-187 1:3f3160e56b80

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 位置 | data FDFIELD.DAT[22]；data FDFIELD.DAT+0x8564-0x8597；data FDFIELD.DAT+0x86D0-0x876B | 保留 | |

## L189-189 1:767539d59653

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 第 2～7 回合每回合兩名 | data FDFIELD.DAT+0x82F6-0x8325；data FDFIELD.DAT+0x8598-0x86CF | 保留 | |
| 四批八名的內容 | data FDFIELD.DAT+0x8564-0x8597；data FDFIELD.DAT+0x86D0-0x876B；repo assets/proper_nouns.md | 保留 | |
| 位置 | data FDFIELD.DAT+0x8A02-0x8A79 | 保留 | |
| 只差兩名帶錢 | data FDFIELD.DAT+0x8598-0x86CF；run 用 python 逐筆印出紀錄 19～38，只有紀錄 23 與 27 有掉落，種類是金錢 | 保留 | |

## L190-190 1:fc484e9ed2fb

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 以回合數當出場組 | ghidra 0x349F9-0x349FF fd2_chapter_event_handler_1b__ch8_reinforcement | 保留 | |
| 只排了第 2～7 回合，還有九個空位 | data FDFIELD.DAT+0x82F6-0x8325 | 保留 | |
| 其他地方不放 | ghidra 0x33219-0x33278 fd2_chapter_08_init；ghidra 0x234BB-0x235B7 fd2_chapter_08_end；run 用 tools/cut_content/ 的 story.py 列出地圖 7 的出場組是 0 與 2～7 | 保留 | |

## L191-191 1:696ae4df7407

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 打算從第 1 來到第 10 回合 | infer 出場組 1～10 每組兩名、格式一致，而組別就是回合數，沒有直接證據說明編輯過程 | 保留 | |
| 補上事件後正常進場 | run 只改存檔的回合事件表，以未修改的原版執行檔實跑，起點、欄位與觀察值在 `rebuild_info/records/cut_content/C082.md`「實跑」 | 保留 | |

## L192-192 1:8f5a49ac2b8f

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 形態編號 | data FDFIELD.DAT+0x8564-0x8597；data FDFIELD.DAT+0x8598-0x86CF | 保留 | |

## L194-194 1:ae2e61979b11

commit：637bbae4a

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 騎兵的地圖小圖 | run `python tools/cut_content/media.py make story/c082a-fdicon-0x52-0.png`，看圖 | 保留 | |

## L198-198 1:c2e1afc01609

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 位置 | ghidra 0x6321C-0x63225；src src/table/chtab3.c:101-280 cutscene_event_script_data | 保留 | |

## L200-200 1:e6958c96994c

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 第一組是單位 1 往上走 2 格，第二組是面向上停 8 | ghidra 0x6321C-0x63225；ghidra 0x136BC-0x136D3, 0x137C7-0x1382C, 0x1385F-0x13988 fd2_cutscene_event_trigger | 保留 | |
| 單位 1 是悠妮 | ghidra 0x318AD fd2_run_recruitment_or_branch_screen；repo rebuild_info/records/cut_content/C083.md | 保留 | |
| 接著就說話 | ghidra 0x25211-0x25238, 0x2537B-0x253A2 fd2_chapter_27_end | 保留 | |

## L201-201 1:694864ca50e1

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 開頭是組數，演完就結束 | ghidra 0x13687-0x13692, 0x1382E-0x1383E fd2_cutscene_event_trigger；ghidra 0x6321C | 保留 | |
| 兩條路線都播放 | ghidra 0x2518E-0x25191, 0x2520F-0x25211, 0x25379-0x2537B fd2_chapter_27_end | 保留 | |
| 格式的正本 | repo program_info/field.md | 保留 | |

## L202-202 1:7a915db25d8a

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 組數是 2 時的樣子 | infer 依播放程式的指令推出：第二組的單位與面向都和第一組走完時相同，只多停留，沒有實跑 | 保留 | |
| 第 0x53 號的寫法 | ghidra 0x63213-0x6321B | 保留 | |
| 原本寫給這一段 | infer 第二組接在第一組後面、格式完整、指定同一個單位與面向，但沒有開發者的說明 | 保留 | |

## L206-206 1:604f46175c67

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 位置 | data FDTXT.DAT+0x1878-0x187D | 保留 | |

## L208-208 1:268297b9db55

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 30 個副標題 | data FDTXT.DAT+0x1878-0x187D；data FDTXT.DAT+0x187E；data FDTXT.DAT+0x19CC-0x19D9 | 保留 | |
| 只在列表上與章號一起顯示 | ghidra 0x30495-0x304C0, 0x30503-0x3054B fd2_render_save_slot_grid；run 在 Ghidra 搜尋以 0x226 為運算元的指令，只有 0x30545 | 保留 | |
| 最早的一筆是第二章 | data FDTXT.DAT+0x1722；ghidra 0x22F2C fd2_chapter_01_end | 保留 | |

## L209-209 1:306800da518b

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 寫入的兩處 | ghidra 0x2CCB6 fd2_chapter_transition_menu；ghidra 0x2FD93 fd2_run_town_tavern_menu；ghidra 0x300AA-0x300E7 fd2_save_current_state_to_slot | 保留 | |
| 打完一章或讀取記錄才到得了 | ghidra 0x25E1E-0x25E2A main；ghidra 0x26067-0x260E5 fd2_main_menu_dispatcher | 保留 | |
| 先改成第 2 章 | ghidra 0x22F2C fd2_chapter_01_end | 保留 | |
| 戰場存檔在另一個位置 | ghidra 0x19FE9-0x1A071 fd2_field_menu_status_save_load_quit_dispatch；ghidra 0x300C0；repo program_info/save.md | 保留 | |

## L210-210 1:ab1a81f8e900

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 章號沒有第一章 | data FDTXT.DAT+0x170E；data FDTXT.DAT+0x1722；ghidra 0x30495-0x304C0 fd2_render_save_slot_grid | 保留 | |
| 已經知道不會出現 | infer 章號缺第一章，它的位置改放空格子的文字，但沒有開發者的說明可以證實 | 保留 | |

## L211-211 1:2a993a136563

commit：637bbae4a

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 頁碼與內容 | data FDTXT.DAT+0x1878-0x187D；data FDTXT.DAT+0x170E；data FDTXT.DAT+0x1722；data FDTXT.DAT+0x187E | 保留 | |
| 供對照的三頁全文在 global_text.md | repo assets/text/global_text.md；run `python tools/cut_content/media.py check`，把遊戲檔的這三頁與該檔逐字比對 | 保留 | |

## L215-215 1:a61a2f401b86

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 位置 | data FDSHAP.DAT+0x19ED6；data FDSHAP.DAT+0x51EF3 | 保留 | |

## L217-217 1:f8b9b01de56f

commit：637bbae4a

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 看得到的石板地版 | data FDSHAP.DAT+0x26D5D4；data FDSHAP.DAT+0x28A132；data FDFIELD.DAT[60]；data FDFIELD.DAT[63]；data FDFIELD.DAT[66]；run 以 python 找出三張地圖上的位置，並逐點比對三組的圖磚 | 修改 | 原漏了第 21 章 |
| 第 22 章的傳送 | data FDTXT.DAT[22]；ghidra 0x245BB-0x245CE fd2_chapter_22_end | 保留 | |
| 兩種各 3×3 格 | data FDSHAP.DAT+0x19ED6；data FDSHAP.DAT+0x51EF3；run 以 `python tools/media_convert/convert.py` 轉出七組各 9 格，拼起來看過 | 保留 | |
| 各份相同 | data FDSHAP.DAT+0x150FF8；data FDSHAP.DAT+0x20D16D；data FDSHAP.DAT+0x16AC1C；data FDSHAP.DAT+0x19005A；data FDSHAP.DAT+0x1B2D52；run 以 python 逐點比對 | 保留 | |

## L218-218 1:5d7169b4db59

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 地圖沒有用到 | data FDFIELD.DAT[0]；data FDFIELD.DAT[6]；data FDFIELD.DAT[33]；data FDFIELD.DAT[36]；data FDFIELD.DAT[39]；data FDFIELD.DAT[42]；data FDFIELD.DAT[51]；run 以 python 逐格統計，63 格圖磚的使用次數都是 0 | 保留 | |
| 動畫、遮蓋與寶箱換不到 | ghidra 0x12239-0x12261, 0x121CB-0x121F8 fd2_composite_battle_tile_map；ghidra 0x12B47-0x12B7E fd2_blit_animated_tile_at_pos；ghidra 0x122A2-0x122CD fd2_tick_tile_event_animations | 保留 | |
| 事件不改寫、不直接畫 | ghidra 0x24A5A-0x24A6D fd2_chapter_23_end；run 在 Ghidra 列出地圖指標 0x53A51 與圖磚圖指標 0x53A5D 的全部引用，章節事件中只有第 23 章結尾用到，做的是換成第 24 章的地圖 | 保留 | |

## L219-219 1:41c335179751

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 用途相近、共用素材 | infer 圖案與第 21～23 章的魔法陣同一樣式，七組中的圖逐點相同，沒有程式、文字或地圖說明原本的用途 | 保留 | |
| 第 22、23 章的用途 | data FDTXT.DAT[22]；data FDTXT.DAT[23] | 保留 | |
| 七章的對話沒有提到 | run 以 `python tools/decoders/fdtxt_dialog_decoder.py` 解出這七章的對話，去掉換行後搜尋「魔法陣」「傳送」「召喚」，都沒有 | 保留 | |

## L220-229 9:f9b5d49e899b

commit：637bbae4a

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 圖磚編號與排列 | data FDSHAP.DAT+0x19ED6；data FDSHAP.DAT+0x150FF8；data FDSHAP.DAT+0x154689；data FDSHAP.DAT+0x20D16D；data FDSHAP.DAT+0x2107FE；data FDSHAP.DAT+0x51EF3；data FDSHAP.DAT+0x16AC1C；data FDSHAP.DAT+0x26D5D4；data FDSHAP.DAT[40]；run 轉成圖拼起來看過 | 保留 | |
| 圖磚圖的筆號 | ghidra 0x10955, 0x1096F fd2_load_chapter_battle_data | 保留 | |

## L231-231 1:b36b04348198

commit：637bbae4a

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 草地、岩地與石板地三種版本的魔法陣 | run `python tools/cut_content/media.py make story/c089-fdshap-0x00.png`，看圖，同樣看過 c089-fdshap-0x02.png 與 c089-fdshap-0x15.png；repo rebuild_info/records/cut_content/C089.md | 保留 | |

## L237-237 1:e1d77f6c4545

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 位置 | data FDSHAP.DAT[1] | 保留 | |

## L239-239 1:e2346e82d10e

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 四格設定 | ghidra 0x12E7D-0x12EA2 fd2_read_tile_attribute_at_pos；repo resource_info/fdshap.md | 保留 | |
| 第四格全部是 0 | data FDSHAP.DAT[1]；data FDSHAP.DAT[65]；run 用 python 讀 33 份屬性表共 9366 筆，第 4 個 byte 非 0 的有 0 筆 | 保留 | |
| 抄出第四格 | ghidra 0x12E9F-0x12EA2 fd2_read_tile_attribute_at_pos | 保留 | |

## L240-240 1:72f19c747234

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 22 個呼叫點都不讀 | run 在 Ghidra 查 0x12E38 的 xref 得 22 筆，逐一檢查 18 個函式存取輸出區塊的指令 | 保留 | |
| 繪圖與尋路只讀第 1、2 格 | ghidra 0x12247-0x12250 fd2_composite_battle_tile_map；ghidra 0x12B52-0x12B6B fd2_blit_animated_tile_at_pos；ghidra 0x4E17B-0x4E188 fd2_flood_fill_neighbor_step；ghidra 0x4E33D-0x4E34A fd2_pathfind_neighbor_step_with_tiebreak | 保留 | |

## L241-241 1:37e0cde9c050

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 單獨抄寫 | ghidra 0x12E7D-0x12EA2 fd2_read_tile_attribute_at_pos | 保留 | |
| 多留的一格設定 | infer 程式把它當成單獨的值抄寫，但沒有編輯工具或格式說明可以對照 | 保留 | |

## L245-245 1:0e77c97f4b02

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 位置 | ghidra 0x51CE5-0x51CF8 data_fd2_chapter_event_handler_table | 保留 | |

## L247-247 1:44bec03c933f

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 90 格 | ghidra 0x51B91-0x51CF8 data_fd2_chapter_event_handler_table | 保留 | |
| 前 85 個都有章節使用 | run 用 tools/cut_content/ 的 story.py 逐章求出會觸發的編號，30 章的聯集正好是 0x00～0x54 | 保留 | |
| 五個空的函式 | ghidra 0x360D8-0x360E2, 0x360E3-0x360E8, 0x360EA-0x360EF, 0x360F1-0x360F6, 0x360F8-0x360FD | 保留 | |

## L248-248 1:bcd9d2f57519

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 沒有人觸發 | run 用 python 讀 FDFIELD.DAT 33 張地圖的全部回合、踩踏、寶物與出場紀錄，最大的事件編號是 0x54；ghidra 0x1199C, 0x1712D, 0x19511, 0x1A85A, 0x1AC1A, 0x1D890, 0x1D95C, 0x1D9EC | 保留 | |
| 觸發了也沒有效果 | ghidra 0x360D8-0x360E2, 0x360E3-0x360E8, 0x360EA-0x360EF, 0x360F1-0x360F6, 0x360F8-0x360FD | 保留 | |

## L249-249 1:92b80af18171

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 0x54 屬於第 27 章，0x50～0x53 屬於第 30 章 | ghidra 0x36088, 0x360C0；run 用 tools/cut_content/ 的 story.py 逐章求出會觸發的編號 | 保留 | |
| 較像預留 | infer 依使用中的編號沒有空號、五個空的編號連續排在表尾，以及 0x54 的章次順序推測，沒有製作時的資料可以確認 | 保留 | |

## L253-253 1:06b7780cbb20

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 位置 | ghidra 0x62618-0x62674 data_fd2_chapter_town_metadata_table | 保留 | |

## L255-255 1:1dfac14b91d6

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 26 筆，第 2～27 章 | ghidra 0x6238D-0x626B2 data_fd2_chapter_town_metadata_table；ghidra 0x4E4BC-0x4E4CD fd2_get_chapter_town_metadata_entry；src src/table/chtab3.c:52-79 data_fd2_chapter_town_metadata_table | 保留 | |
| 三筆全部是 0 | ghidra 0x62618-0x62674 data_fd2_chapter_town_metadata_table；run 以 python 從 FD2.LE 讀出 26 筆逐筆檢查，全 0 的只有這三筆 | 保留 | |

## L256-256 1:a5231dd49730

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 標明沒有城鎮 | ghidra 0x526B9-0x526D6 data_fd2_chapter_no_town_flag_table；src src/table/chtab3.c:34-37 data_fd2_chapter_no_town_flag_table | 保留 | |
| 沒有城鎮的流程 | ghidra 0x2CBF2-0x2CCFF fd2_chapter_transition_menu；repo program_info/town_menu.md | 保留 | |
| 酒店拒絕讀取 | ghidra 0x302AD-0x302F4 fd2_load_state_from_selected_slot | 保留 | |
| 沒有別的路 | ghidra 0x4E4C7 fd2_get_chapter_town_metadata_entry；ghidra 0x2CD1C, 0x2CF85, 0x2D0AC, 0x2E367, 0x2FC9F, 0x303BC, 0x30749；run 在 Ghidra 查這張表與取資料函式的引用 | 保留 | |

## L257-257 1:7134b1f33c6b

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 刻意不設城鎮 | infer 標示、空白資料與專用的詢問流程彼此一致，尾端沒有城鎮的三章也沒有留空白，但沒有開發者的說明 | 保留 | |
| 第 28～30 章沒有留空白 | ghidra 0x526B9-0x526D6 data_fd2_chapter_no_town_flag_table；ghidra 0x6238D-0x626B2 data_fd2_chapter_town_metadata_table | 保留 | |
| 劇情的銜接 | data FDTXT.DAT[22]；data FDTXT.DAT[23]；data FDTXT.DAT[24]；data FDTXT.DAT[25] | 保留 | |
| 第 26 章出戰前有城鎮 | data FDTXT.DAT[25]；ghidra 0x526D2 data_fd2_chapter_no_town_flag_table | 保留 | |

## L263-263 1:797935fdb882

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 位置 | data FDFIELD.DAT[67]；data FDFIELD.DAT+0x27CE5-0x27F54 | 保留 | |

## L265-265 1:754e5a46cce1

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 八批、成對、越來越強 | data FDFIELD.DAT+0x27BAD-0x28024；data FDFIELD.DAT+0x2810B-0x2819A；ghidra 0x352EC-0x352FD, 0x35305-0x35316 fd2_chapter_event_handler_34__ch23_spawn_cutscene | 保留 | |
| 第 4～7 組的內容 | data FDFIELD.DAT+0x27CE5-0x27F54；repo assets/proper_nouns.md | 保留 | |

## L266-273 7:04d77096022d

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 成因的正本 | repo program_info/known_bugs.md | 保留 | |
| 回合與組別 | data FDFIELD.DAT+0x27889-0x278B8；ghidra 0x352EC-0x352FD, 0x35305-0x35316 fd2_chapter_event_handler_34__ch23_spawn_cutscene | 保留 | |
| 各組的單位 | data FDFIELD.DAT+0x27BAD-0x28024 | 保留 | |
| 四個回合的實際情形 | run 以未修改的原版執行檔實跑，單位數在第 13、22 回合不變，第 15 回合多 12 名，第 18 回合多 8 名，起點與欄位在 `rebuild_info/records/cut_content/C077.md`「實跑」 | 保留 | |
| 沒有人出場時照樣移鏡頭與閃白 | ghidra 0x3582C-0x35893 fd2_cinematic_place_spawn_group_with_white_flash | 保留 | |

## L275-275 1:c2593663a1ce

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 改成 15～18 回合後全部出場 | run 只改存檔的事件回合，以未修改的原版執行檔實跑，見 `rebuild_info/records/cut_content/C077.md`「實跑」第三次 | 保留 | |
| 原本的設計 | infer 算式配第 15～18 回合剛好用完第 2～9 組且等級逐次加 2，兩次沒有人的演出仍然留著，沒有直接證據分辨是哪一邊錯 | 保留 | |

## L279-286 6:61a1505c32ab

commit：d3449b5bf

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 兩句對話各有一行超過 13 個字 | data FDTXT.DAT[10]；data FDTXT.DAT[23]；repo rebuild_info/records/cut_content/C107.md | 修改 | 新增條目 |
| 看不到的是「』」與第二個「‥」的右半邊，以及「行」的右半邊 | run 以未修改的原版播放這兩頁並擷取畫面；repo rebuild_info/records/cut_content/C107.md | 修改 | 新增 |
| 第 23 章那一頁的條件 | src src/field/chend2.c:557-558 fd2_chapter_23_end；ghidra 0x248B5-0x248FB fd2_chapter_23_end | 修改 | 新增 |

## L288-288 1:ebbf75670407

commit：d3449b5bf

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 多出來的字被重畫的頭像蓋掉 | repo program_info/known_bugs.md；ghidra 0x16559-0x165AB fd2_paint_portrait_to_dialog_area | 改成連結 | 新增；成因的正本在 known_bugs.md |

## L289-290 2:50d0bad4376c

commit：d3449b5bf

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 超過 13 個字的對話只有這兩頁 | run 逐頁計算全部 34 筆中說話者對話框每一行的字數；repo rebuild_info/records/kb/program_info/dialog.md | 修改 | 新增 |
| 排字時漏了換行（推論） | infer 其他對話都在 13 個字以內換行，沒有直接證據 | 修改 | 新增 |
| 兩頁的全文在章節文件 | repo chapters/chapter_10.md；repo chapters/chapter_23.md | 改成連結 | 新增 |

## L296-296 1:3b1d932355e9

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 分類 | repo GLOSSARY.md | 保留 | |

## L298-298 1:37ce59c1e161

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 99 筆、33 張 | data FDFIELD.DAT[98]；run 用 tools/cut_content/ 的 game_data.py 讀出筆數 99、地圖 33 | 保留 | |
| 都會載入 | ghidra 0x205F9-0x205FF fd2_init_battle_state_for_chapter；ghidra 0x51D71-0x51DE8 data_fd2_chapter_init_handler_table；run `python tools/cut_content/survey.py refs 地圖`，33 張都有引用 | 保留 | |

## L299-302 4:3242abb5f688

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 章節編號的全部寫入點 | ghidra 0x25ED6, 0x26067 fd2_main_menu_dispatcher；ghidra 0x32326, 0x3252E, 0x327EB fd2_chapter_01_init；ghidra 0x10147 fd2_load_save_and_init_engine；ghidra 0x30316 fd2_load_state_from_selected_slot；run 在 Ghidra 查 0x53C03 的全部寫入引用，其餘都是章節結尾設成下一章 | 保留 | |
| 載入函式的呼叫點 | ghidra 0x205FF fd2_init_battle_state_for_chapter；ghidra 0x25870 fd2_chapter_30_end；ghidra 0x2C437 fd2_play_final_chapter_30_ending；run 在 Ghidra 查 0x1088D 的 xref，只有這三筆 | 保留 | |
| 30 格開場函式都會載入 | ghidra 0x51D71-0x51DE8 data_fd2_chapter_init_handler_table；ghidra 0x335A5 fd2_chapter_16_init；ghidra 0x33679 fd2_chapter_19_20_21_init_shared；ghidra 0x33475 fd2_chapter_13_init；run 在 Ghidra 查 0x205DA 的 28 個呼叫點與開場函式表的 30 格，第 16 章與第 19～21 章的函式跳到第 13 章的同一個呼叫 | 保留 | |
| 結尾改成下一章 | ghidra 0x22F2C fd2_chapter_01_end；ghidra 0x230E6 fd2_chapter_02_end；ghidra 0x51DE9-0x51E60 data_fd2_chapter_end_handler_table；run 用 grep 列出 src/field/ 寫入章節編號的敘述，30 個結尾函式各有一處，都是設成下一章 | 保留 | |
| 序章的兩個場景 | ghidra 0x32326, 0x32330, 0x3252E, 0x32538 fd2_chapter_01_init | 保留 | |
| 結局 | ghidra 0x25855, 0x25870 fd2_chapter_30_end；ghidra 0x2C437 fd2_play_final_chapter_30_ending | 保留 | |

## L304-304 1:ac0a9aaa480e

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 沒有天空之鑰就在第 27 章結束 | ghidra 0x25462 fd2_chapter_27_end；src src/field/chend2.c:930-990 fd2_chapter_27_end | 保留 | |
| 看不到的圖磚與單位 | repo rebuild_info/records/cut_content/C024.md；repo rebuild_info/records/cut_content/C074.md；repo rebuild_info/records/cut_content/C089.md；repo rebuild_info/records/cut_content/C035.md；repo rebuild_info/records/cut_content/C073.md；repo rebuild_info/records/cut_content/C075.md；repo rebuild_info/records/cut_content/C077.md；repo rebuild_info/records/cut_content/C082.md | 保留 | |

## L308-308 1:3b1d932355e9

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 分類 | repo GLOSSARY.md | 保留 | |

## L310-310 1:70bb3027bb32

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 106 段 | ghidra 0x627D8-0x6297F data_fd2_chapter_cutscene_event_script_ptr_table_106 | 保留 | |
| 都會播放 | run `python tools/cut_content/survey.py refs 過場腳本`，106 段都有引用，引用的條件見下一段 | 保留 | |

## L311-311 1:b9dc7967ced7

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 只由這個函式播放 | ghidra 0x4E801 fd2_get_cutscene_event_script；ghidra 0x1367F fd2_cutscene_event_trigger；run 在 Ghidra 查 0x627D8 與 0x4E7F8 的 xref，各只有一筆 | 保留 | |
| 114 處、都是固定值、涵蓋 106 段 | ghidra 0x1366A fd2_cutscene_event_trigger；ghidra 0x333F0 fd2_chapter_11_init；ghidra 0x3366F fd2_chapter_18_init；ghidra 0x3369B fd2_chapter_22_init；ghidra 0x23BE8 fd2_chapter_17_end；run 在 Ghidra 列出 110 個 CALL 與它們前一個 PUSH 的值，加上跳進既有 CALL 的 4 處，共 114 處，再以 python 列出 src/ 的 114 處呼叫，兩邊都涵蓋 0～0x69 | 保留 | |
| 13 個事件都會觸發 | data FDFIELD.DAT[1]+0x3；data FDFIELD.DAT[4]+0x3；data FDFIELD.DAT[13]+0x3；data FDFIELD.DAT[19]+0x3；data FDFIELD.DAT[34]+0x3；data FDFIELD.DAT[37]+0x3；data FDFIELD.DAT[73]+0x3；data FDFIELD.DAT[16]+0x83；run 用 tools/cut_content/ 的 story.py 列出事件 0x00～0x03、0x06、0x07、0x0F、0x11、0x17、0x19、0x23、0x25、0x38 的觸發來源 | 保留 | |

## L312-324 12:5a63bde26658

commit：0fe6adac5

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 回合相等才觸發 | ghidra 0x1A840-0x1A861 fd2_fire_chapter_turn_events_for_phase | 保留 | |
| 第 6 章 | src src/field/chevt1.c:995-1016 fd2_chapter_event_handler_17__ch6_captain_defeat | 保留 | |
| 第 7 章 | src src/field/chevt1.c:1123-1136 fd2_chapter_event_handler_19__ch7_spawn_cutscene；data FDFIELD.DAT[19]+0x3 | 保留 | |
| 第 16 章 | ghidra 0x23AA1, 0x23ABB, 0x23AEE fd2_chapter_16_end | 保留 | |
| 第 17 章 | ghidra 0x23B9D, 0x23BE6, 0x23C3D, 0x23C5D fd2_chapter_17_end | 保留 | |
| 第 20 章 | ghidra 0x23FFE, 0x24015, 0x24050, 0x2408B fd2_chapter_20_end | 保留 | |
| 第 21 章 | ghidra 0x2425D, 0x24298 fd2_chapter_21_end；src src/field/chend2.c:253-310 fd2_chapter_21_end | 保留 | |
| 第 23 章 | ghidra 0x247C9, 0x2482C, 0x24875, 0x248BC, 0x248EF fd2_chapter_23_end | 保留 | |
| 第 27 章 | ghidra 0x251C8 fd2_chapter_27_end；src src/field/chend2.c:930-965 fd2_chapter_27_end | 保留 | |
| 二選一，同一次遊玩不會全部看到 | ghidra 0x23B9D fd2_chapter_17_end | 保留 | |

## L326-326 1:03c4e29f487b

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 只有第 0x54 號有剩 | ghidra 0x6321C-0x63225；run 在 Ghidra 依格式逐段拆解，每段用掉的長度與下一段的起點相比，不合的只有第 0x18 號（多讀 2 byte）與第 0x54 號（剩 4 byte），最後一段第 0x69 號用到 0x634D1，正好是資料的結尾 | 保留 | |
| 第 0x18 號 | ghidra 0x62BD0-0x62BDC；repo program_info/known_bugs.md | 保留 | |
