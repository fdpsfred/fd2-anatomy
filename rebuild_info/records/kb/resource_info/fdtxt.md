# resource_info/fdtxt.md

判斷者：agent
commit：edfae90b5

## L3-4 2:0bd822553885

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 以中文字模顯示的文字都來自這個檔 | ghidra 0x53A75 data_fd2_chinese_font_sheet；run 查 0x53A75 與 0x4EA2A 的參照：字模只由 main 載入、只由 fd2_display_dialog_scene 使用，它的文字指標只有 0x53A7D 與 0x53A79 兩個；src src/dialog/dialog.c:95-301 fd2_display_dialog_scene | 修改 | 原寫「對話文字（中文角色字幕、選單訊息、結局文字）」；補上名稱表與序章 |
| 120,502 bytes、34 筆、1,016 頁、51,155 個字 | data FDTXT.DAT+0x0-0x91；run 以自己的腳本解開全部 34 筆，逐頁讀到 0xFFFF 並計數 | 保留 | |

## L6-6 1:bd645ba01029

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 95 初版與 98 合輯版的這個檔有差異 | repo resource_info/version_diff.md | 改成連結 | 原來重述「只有 5 個法術名不同，其餘約 20% 是字模重排」；正本在 version_diff.md |

## L10-17 6:a527f30075b1

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 外層是 LLLLLL archive | data FDTXT.DAT+0x0-0x91；repo resource_info/overview.md | 改成連結 | 原來重述檔頭、位移表與載入函式的讀法；格式的正本是 overview.md，載入函式的正本是 program_info/rsrc.md |
| 內容從 0x92 開始依序緊接 | data FDTXT.DAT+0x6-0x91；run 讀 35 個位移，第一個是 0x92、逐個遞增、最後一個等於檔案大小 | 保留 | |
| 每一筆開頭是各頁起點的 u16 表，從該筆開頭算起 | ghidra 0x15FB9-0x15FBD fd2_display_dialog_scene；src src/dialog/dialog.c:118 fd2_display_dialog_scene | 保留 | |
| 各頁依頁碼順序緊接，每頁以 0xFFFF 結束 | run 逐頁讀全部 1,016 頁：每頁的 0xFFFF 後面就是下一頁的起點，最後一頁結束在該筆的結尾 | 修改 | 原寫「page 之間偶有少量 padding byte」；全檔沒有任何空隙 |

## L19-23 3:310663407e81

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 頁數 = 第一個 u16 ÷ 2 | run 34 筆的位移表都恰好在第 0 頁的起點結束 | 保留 | |
| 第 1 筆開頭的 16 bytes，12 頁，第 1、2 頁在 0x13C、0x1CC | data FDTXT.DAT[1]+0x0-0xF；run 印出這 16 bytes 與 12 個位移 | 保留 | |

## L27-62 36:feb2407518de

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 各筆的 chapter_id、大小與頁數 | compare 各筆 | 保留 | |
| 第 0 筆是全遊戲共用文字 | src src/life/main.c:109-112 main；ghidra 0x25D0C main | 保留 | |
| 第 1 到 30 筆是第 1 到 30 章的對話 | src src/rsrc/rsrc.c:351-353 fd2_load_chapter_battle_data；ghidra 0x108B1-0x108C4 fd2_load_chapter_battle_data | 保留 | |
| 第 31 筆是結局文字 | src src/include/common.h:61；src src/field/chend2.c:1223-1252 fd2_chapter_30_end；src src/anim/aniend.c:766 fd2_play_final_chapter_30_ending | 保留 | |
| 第 32 筆是序章第二幕、第 33 筆是序章第一幕 | src src/include/common.h:62-63；ghidra 0x32326, 0x3252E fd2_chapter_01_init；data FDTXT.DAT[32]；data FDTXT.DAT[33] | 修改 | 原寫「endgame extras」；這兩筆是第 1 章開戰前播放的序章，不是結局 |

## L64-64 1:cf364d49034e

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 筆號 = chapter_id + 1 | ghidra 0x108B1-0x108BC, 0x101E3-0x101EE；src src/life/main.c:438-442 fd2_load_save_and_init_engine | 保留 | |
| chapter_id 30 是結局地圖，32 與 31 是依序播放的序章地圖 | src src/include/common.h:61-63；src src/field/chinit.c:57,102 fd2_chapter_01_init；ghidra 0x32326, 0x3252E fd2_chapter_01_init | 修改 | 原文沒有說明 30 以後的 chapter_id 是什麼，這是補充 |

## L68-74 6:8e9695e354b6

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 只有三處載入，都呼叫 fd2_load_dat_resource | ghidra 0x51A43 data_fd2_string_resource_filename_fdtxt_dat；run 查 0x51A43 的參照，恰好 3 筆；ghidra 0x25D0C main；ghidra 0x108BC fd2_load_chapter_battle_data；ghidra 0x101EE fd2_load_save_and_init_engine | 修改 | 原來列的 0x25D07、0x108B7、0x101E9 是推入檔名的指令，改列呼叫指令的位址 |
| main 只在啟動時載入第 0 筆 | src src/life/main.c:109-112 main；ghidra 0x53A7D data_fd2_all_game_text_ptr | 保留 | |
| fd2_load_chapter_battle_data 載入戰場地圖時載入第 chapter_id + 1 筆，包括序章與結局 | src src/rsrc/rsrc.c:351-353 fd2_load_chapter_battle_data；src src/battle/btl_init.c:29 fd2_init_battle_state_for_chapter；src src/field/chend2.c:1226 fd2_chapter_30_end；src src/anim/aniend.c:766 fd2_play_final_chapter_30_ending；ghidra 0x53A79 data_fd2_current_chapter_text_ptr | 修改 | 原寫「每章開戰前」；序章與結局的地圖也經過這裡 |
| 讀取戰場存檔時載入同一種資料 | src src/life/main.c:438-442 fd2_load_save_and_init_engine | 保留 | |

## L78-91 13:59be04bd99f8

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 逐個讀 u16 直到 0xFFFF；10 個值是控制碼，其他都當字模編號 | ghidra 0x15F84-0x164E3 fd2_display_dialog_scene；src src/dialog/dialog.c:118-300 fd2_display_dialog_scene | 修改 | 原寫「小於 0xFFEC 的都是字模」；程式其實把 0xFFF0 到 0xFFF9 也送去當字模，只是檔案中沒有這些值 |
| END 有對話框開著時先等按鍵再收起 | ghidra 0x164AC-0x164E1；src src/dialog/dialog.c:294-299 fd2_display_dialog_scene | 修改 | 原寫「終止 page」；補上收起對話框前的等待 |
| LINE_ADVANCE 換行、不等按鍵 | ghidra 0x16322-0x16365；src src/dialog/dialog.c:121-130 fd2_display_dialog_scene | 保留 | |
| PAGE_BREAK 換行後等按鍵 | ghidra 0x15FCD-0x16044；src src/dialog/dialog.c:131-146 fd2_display_dialog_scene | 保留 | |
| 0xFFFC、0xFFFB 插入第 0 筆的一頁 | ghidra 0x16055-0x160A3；ghidra 0x53AD9 data_fd2_dialog_last_action_text_id_param；ghidra 0x53ADD data_fd2_dialog_drop_swap_text_id_param；src src/dialog/dialog.c:149-160 fd2_display_dialog_scene | 修改 | 名稱由 SUB_DIALOG_A、SUB_DIALOG_B 改成 dialog.h 的 EMBED_LAST_ACTION_TEXT、EMBED_DROP_SWAP_TEXT |
| 0xFFFA 以十進位顯示數值 | ghidra 0x160AE-0x1613E；ghidra 0x5014C；ghidra 0x53AE1 data_fd2_dialog_last_action_value_param；src src/dialog/dialog.c:161-174 fd2_display_dialog_scene | 修改 | 名稱由 NUMBER 改成 EMBED_NUMBER；原來列出的 sprintf 格式字串屬於實作細節，刪去 |
| 0xFFEF、0xFFEE 的運算元是角色編號，在上方、下方開對話框 | ghidra 0x16174-0x161AD, 0x1625E-0x16292；src src/dialog/dialog.c:175-232 fd2_display_dialog_scene；src src/battle/btl_turn.c:166-195 fd2_find_char_by_id_or_template | 修改 | 原寫運算元是 portrait_id、對話框在左側與右側；運算元其實是角色編號，對話框分上下，名稱改成 SPEAKER_TOP_BY_CHAR_ID、SPEAKER_BOTTOM_BY_CHAR_ID |
| 0xFFED、0xFFEC 的運算元是戰場單位陣列的位置，在上方、下方開對話框 | ghidra 0x16397-0x163B7, 0x16413-0x16433；src src/dialog/dialog.c:233-280 fd2_display_dialog_scene | 修改 | 原寫左側與右側，名稱改成 SPEAKER_TOP_BY_SLOT、SPEAKER_BOTTOM_BY_SLOT |
| 各控制碼出現次數 | run 以自己的腳本逐頁解開全部 34 筆並計數，10 個數字都相同 | 保留 | |

## L93-95 2:3b6343f36803

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 名稱來自 enum dialog_opcode | src src/include/dialog.h:225-236 | 修改 | 原文用的是解碼工具自訂的舊名稱，現在工具、全文與文件都用這一組 |
| 運算元是後面的一個 u16 | ghidra 0x1617E, 0x16268, 0x163A1, 0x1641D | 保留 | |
| 插入類控制碼只在第 0 筆，說話者控制碼只在其他筆 | run 逐筆計數：0xFFFA 到 0xFFFC 只出現在第 0 筆，0xFFEC 到 0xFFEF 在第 0 筆都是 0 | 修改 | 原文沒有提到，這是補充 |

## L99-99 1:d09458c52e3b

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 對話框顯示 4 行，在第 4 行換行時先往上捲一行 | ghidra 0x15FCD-0x16007, 0x16322-0x16360；src src/include/dialog.h:202；src src/dialog/dialog.c:671-705 fd2_scroll_portrait_dialog_text_up_one_line | 修改 | 原寫「portrait active 且 line_count==3 時觸發 cinematic scroll」；改成白話 |
| PAGE_BREAK 不清除已經顯示的文字 | src src/dialog/dialog.c:131-146 fd2_display_dialog_scene；ghidra 0x15FCD-0x16044 | 修改 | 原文沒有提到，這是補充；名稱容易讓人以為會換一頁空白 |

## L103-108 5:6555fb65a868

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 已有對話框開著時，先等按鍵、收起，再開新的 | ghidra 0x16149-0x16171, 0x16233-0x1625B, 0x1636C-0x16394, 0x163E8-0x16410 | 修改 | 原文沒有提到，這是補充 |
| 上方的頭像在右側，下方的在左側而且左右翻轉 | ghidra 0x16174, 0x16200, 0x1625E, 0x162E5；ghidra 0x4E8D4 fd2_dialog_sprite_blit_normal；ghidra 0x4E906-0x4E908 fd2_dialog_sprite_blit_mirrored；src src/include/dialog.h:209-212 | 修改 | 原寫 0x728 是左側、0x9017 是右側，正好相反；0x728 是第 5 列第 232 欄往右畫，0x9017 是第 115 列第 87 欄往左畫 |
| 頭像編號是說話者的 form_id | ghidra 0x161AD, 0x16292, 0x163B7, 0x16433 | 修改 | 原來稱為 bPortrait_id，而且說以編號指定時運算元就是頭像編號 |
| 先找戰場上的單位，沒有才找隊伍名單 | src src/battle/btl_turn.c:166-195 fd2_find_char_by_id_or_template；ghidra 0x12C60 fd2_find_char_by_id_or_template | 修改 | 原文沒有提到，這是補充 |
| 運算元 0x27 只在 SPEAKER_TOP_BY_CHAR_ID 直接當頭像編號，只有第 13 章第 11 頁用到 | ghidra 0x161A2-0x161A5, 0x1628C-0x16292；data FDTXT.DAT[13]；run 掃過全部 34 筆的說話者控制碼，運算元 0x27 只在第 13 筆第 11 頁 | 修改 | 原文沒有提到這個例外 |
| 說話者的記錄位置 | repo rebuild_info/records/_index.md | 修改 | 原文沒有提到，這是補充 |

## L112-114 2:fe51403f7806

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 字模編號直接指向 FDOTHER.DAT 第 4 筆，不是標準編碼 | ghidra 0x25CD8-0x25CE0 main；ghidra 0x16470-0x16477；data FDOTHER.DAT[4] | 保留 | |
| 用到的編號最大是 0x71F | run 掃過全部 51,155 個字，最大值 0x71F | 修改 | 原文只給出控制碼的界線，這是補充 |
| 數字的字模編號就是 0 到 9 | ghidra 0x1610A-0x16119；src src/dialog/dialog.c:164-167 fd2_display_dialog_scene | 保留 | |
| 編碼、字模格式與中文對照 | repo resource_info/chinese_glyph_encoding.md | 改成連結 | 原文大意相同，改成 Markdown 連結 |
| 對話框動畫、頭像、等待按鍵與字模繪製 | repo program_info/dialog.md | 改成連結 | 原來有一節列出 6 個下游函式；正本是 dialog.md 的函式表 |

## L118-122 4:a59bc55aff37

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 三處全文的位置 | repo assets/text/global_text.md；repo assets/text/endgame_text.md；repo chapters/chapter_01.md；repo tools/decoders/fdtxt_dialog_decoder.py | 保留 | |
| 說話者寫成人名，其他控制碼寫成上表的名稱 | run `python tools/decoders/fdtxt_dialog_decoder.py --check --all`，相同；repo tools/decoders/fdtxt_dialog_decoder.py | 修改 | 原寫「中文已 substitute」，沒有提到說話者現在是人名 |

## L126-137 11:f6ff555130f0

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 第 1 到 6 筆各有一頁不會顯示，頁碼與台詞如表 | data FDTXT.DAT[1]；data FDTXT.DAT[2]；data FDTXT.DAT[3]；data FDTXT.DAT[4]；data FDTXT.DAT[5]；data FDTXT.DAT[6]；run 逐章列出 init、end、post action 與 FDFIELD.DAT 指定的事件處理函式、DROP_DIALOG 會顯示的頁，與每筆的頁碼相減 | 保留 | |
| 第 28 筆第 1 頁不會顯示 | data FDTXT.DAT[28]；data FDFIELD.DAT[82]；ghidra 0x33C9D-0x33DB5 fd2_chapter_28_init；src src/field/chevt2.c:810-1045；run 同上：第 28 章只用到第 0、2 到 7 頁 | 修改 | 原來只列前 6 章，漏了這一頁；內容是戰鬥開始前的警告對話 |
| 第 32 筆第 10 頁不會顯示 | data FDTXT.DAT[32]；ghidra 0x32538-0x327EB fd2_chapter_01_init；src src/field/chinit.c:102-155 fd2_chapter_01_init | 修改 | 原來漏了這一頁；序章第二幕只顯示第 0 到 9 頁就切到第 1 章 |

## L139-139 1:466a4c2c0dd1

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 前 6 頁只有索爾一句台語口語，與劇情無關 | data FDTXT.DAT[1]；run 列出這 6 筆的每一頁，讀過這 6 頁的全文與其他頁的開頭 | 保留 | |
| 推論是測試或佔位台詞 | infer 只有內容可以判斷：同樣兩句話輪流出現在六章，都與劇情無關 | 修改 | 原來把「測渲染路徑後留下的佔位字串」寫成結論；沒有證據，改成推論 |
| 後 2 頁接得上前一頁，程式顯示前一頁之後就往下進行 | data FDTXT.DAT[28]；data FDTXT.DAT[32]；ghidra 0x33D7D-0x33DB5 fd2_chapter_28_init；ghidra 0x327AF-0x327EB fd2_chapter_01_init | 修改 | 原文沒有提到這兩頁，這是補充 |

## L141-147 5:4000b7cb45e8

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 頁碼的來源只有章節與結局函式、事件處理函式、DROP_DIALOG | ghidra 0x53A79 data_fd2_current_chapter_text_ptr；run 列出 0x53A79 的全部讀取處，逐函式與 src/ 的顯示呼叫比對：asm 有的 src/ 都有，src/ 較多的函式是原版跳進共用結尾的（例如 0x34C0F）；src src/field/chevt1.c:182-1925；src src/field/chevt2.c:46-1537；src src/anim/aniend.c:541-607,771-906 | 修改 | 原來列的「四種派遣面」漏了序章與結局 |
| 事件處理函式由回合事件、踏格事件、寶物格與 DROP_EVENT 指定 | src src/include/field.h:110-118；src src/battle/btl_turn.c:828-841 fd2_fire_chapter_turn_events_for_phase；src src/battle/btl_turn.c:287-293；src src/ui_menu/menufld.c:182 fd2_handle_tile_event_interaction；src src/battle/btl_turn.c:1003-1005 fd2_process_battle_drop_entries | 保留 | |
| DROP_DIALOG 的頁碼寫在出場紀錄裡 | src src/battle/btl_turn.c:1006-1010 fd2_process_battle_drop_entries；ghidra 0x1AC43-0x1AC49 fd2_process_battle_drop_entries；src src/include/common.h:383；src src/battle/btl_init.c:239-240 fd2_init_runtime_char_for_battle | 修改 | 原來稱為「type-3 kill-drop、pickup_kind=3」，改用現在的名稱 |
| 第 1 到 6 章用到 DROP_DIALOG 的頁 | data FDFIELD.DAT[1]；data FDFIELD.DAT[4]；data FDFIELD.DAT[7]；data FDFIELD.DAT[10]；data FDFIELD.DAT[13]；data FDFIELD.DAT[16]；run 解開各章出場紀錄的死亡掉落 | 修改 | 原來多寫了第 5 章第 8 頁；那一頁是死亡掉落指定的事件處理函式（編號 0x13）顯示的，不是 DROP_DIALOG |
| 其他來源的頁碼多數固定，少數由隊伍成員、事件進度或角色編號算出 | src src/field/chinit.c:762-782 fd2_chapter_15_init；src src/field/chend1.c:743-753 fd2_chapter_15_end；src src/field/chend2.c:810-825 fd2_chapter_26_end；src src/field/chevt2.c:1486-1489 fd2_chapter_event_handler_52__ch30_major_cinematic；src src/anim/aniend.c:902 fd2_play_final_chapter_30_ending | 修改 | 原寫「唯一以執行期資料當頁碼的是 DIALOG 掉落」；還有這幾處也是執行時才算出頁碼 |

## L151-152 2:dc09fe5bfa8c

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| fdtxt_parser.py 列出各筆與各頁、拆解一頁 | repo tools/decoders/fdtxt_parser.py:1-46；run `python tools/decoders/fdtxt_parser.py --info`、`--pages 1`，正常輸出 | 保留 | |
| fdtxt_dialog_decoder.py 輸出全文，檢查或更新文件中的全文 | repo tools/decoders/fdtxt_dialog_decoder.py:1-21；run `--list` 與 `--check --all`，正常 | 修改 | 原來只寫輸出全文，補上檢查與更新 |

## 刪除

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 唯一的隱藏熱鍵 Shift+F1 只開神秘商店，不顯示對話 | ghidra 0x6238D data_fd2_chapter_town_metadata_table；src src/table/chtab3.c:52-60；src src/field/chtrans.c:483-489 fd2_chapter_transition_menu | 刪除 | 原在「未使用頁」一節；熱鍵每章不同（第 1 章後的城鎮是 Shift+F1，第 4 章後是 Shift+F4），也與這個檔無關 |
| 頁碼各章不同，排除湊頁數的可能 | infer 頁碼不同只是事實，不能證明製作者的用意 | 刪除 | 原在「未使用頁」一節的最後 |

## 比對 各筆

```toml
kind = "table"
basis = "筆號是 fd2_load_dat_resource 的 index；chapter_id = 筆號 - 1（0x108B1-0x108BC）；大小是該筆的 bytes 數；頁數是第一個 u16 除以 2（0x15FB9 以頁碼乘 2 查位移表，表後就是第 0 頁）；用途由判斷者讀各筆內容與載入的函式決定"
heading = "各筆的用途"
index = "row"
indexes = "range(34)"

[columns]
"筆" = "i"
"chapter_id" = "i - 1 if i else '—'"
"用途" = "f'第 {i} 章對話' if 1 <= i <= 30 else v[str(i)]"
"大小（bytes）" = "len(dat('FDTXT.DAT', i))"
"頁數" = "u16(dat('FDTXT.DAT', i), 0) // 2"

[values]
"0" = "全遊戲共用文字"
"31" = "結局文字"
"32" = "序章第二幕對話"
"33" = "序章第一幕對話"
```
