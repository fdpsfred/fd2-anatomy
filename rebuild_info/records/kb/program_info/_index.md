# program_info/_index.md

判斷者：agent
commit：e79c944bf

## L3-6 3:86d746f49af2

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 每份文件說明一個系統，檔名大多與 `src/` 的資料夾相同，「程式」欄列出原始碼 | run 列出 program_info/ 與 src/ 的全部檔案並逐份讀過；repo rebuild_info/src_map.md | 修改 | 原寫每檔開頭都有「驗證對象」節；核對後的文件已經沒有這一節 |
| 資源檔的格式、名稱與數值、各章內容分別在 resource_info/、assets/、chapters/ | repo resource_info/_index.md；repo assets/_index.md；repo chapters/_index.md | 修改 | 原把 chapters/ 寫成本資料夾的子資料夾，並重述它的內容；它在 repo 的最上層，改成連結。原在文末的兩個指引併到這裡 |

## L10-13 4:dfc69cf78ca4

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| overview.md：記憶體配置、啟動、主流程、`runtime_char` 的欄位 | repo program_info/overview.md；src src/life/main.c:55 main | 修改 | 原列「子系統地圖」，現在的文件沒有這一節 |
| known_bugs.md：每一項 bug 的現象、成因與迴避方法 | repo program_info/known_bugs.md | 修改 | 原寫「目前收錄」三項；現在的文件有清單，索引不重複列舉 |

## L17-22 6:dffea8411234

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| battle.md 的程式與內容 | repo program_info/battle.md；run 列出 src/battle/ 的檔案，與文件開頭的表相同 | 修改 | 原寫「三層評分」「RNG 暖機」等內容細節，改列主題並補上掉落物 |
| spell.md 的程式與內容 | repo program_info/spell.md；run 列出 src/spell/ 的檔案，與文件開頭的表相同 | 修改 | 原寫「28-slot dispatch」「必殺技」「移動 XOR 施法」；改用劍技一詞與白話，補上經驗值與道具的使用效果 |
| pathfind.md 的程式與內容 | repo program_info/pathfind.md；repo src/util/pathfnd.c | 修改 | 原寫「per-job 移動成本表」；那張表的正本在 assets/tables/movement_cost.md，這份寫的是各函式選用哪一列 |
| field.md 的程式與內容 | repo program_info/field.md；run 列出 src/field/ 的檔案，與文件開頭的表相同 | 修改 | 原寫「30 章 handler、chapter jump table」等；改列現在的主題，補上過場走位腳本 |

## L26-31 6:326f159598a5

commit：ea8993bc5

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| input.md 的程式與內容 | repo program_info/input.md；repo src/input/input.c | 修改 | 補上選擇目標格，用語改成白話 |
| ui_menu.md 的程式與內容 | repo program_info/ui_menu.md；src src/ui_menu/menu.c:199 fd2_game_main_loop；src src/ui_menu/cursor.c:36 fd2_cursor_move_up；src src/ui_menu/menufld.c:44 fd2_handle_tile_event_interaction；src src/ui_menu/menucfg.c:33 fd2_game_options_menu_loop；src src/ui_menu/status.c:444 fd2_open_party_status_overview_screen | 修改 | 原漏列 `status.c`，也沒有提道具選單、寶箱與俯瞰圖 |
| town_menu.md 的程式與內容 | repo program_info/town_menu.md；src src/ui_menu/chintro.c:292 fd2_run_town_tavern_menu；src src/ui_menu/shop.c:262 fd2_run_buy_item_menu；src src/ui_menu/promote.c:890 fd2_run_revive_menu_main；src src/ui_menu/status.c:273 fd2_open_char_status_screen；repo src/field/chtrans.c | 修改 | 原漏列 `chtrans.c`，也沒有提酒店、教會、復活、出戰編成與背包 |
| save.md 的程式與內容 | repo program_info/save.md；src src/save/save.c:34 fd2_save_runtime_char_to_template | 修改 | 原寫「FD2.TMP portrait roundtrip」；FD2.TMP 存的是地圖小圖快取，不是頭像，說明在 rsrc.md。加擾與 checksum 的正本是 resource_info/save_format.md |

## L35-41 7:d6d2c17a28da

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| gfx.md 的程式與內容 | repo program_info/gfx.md；run 列出 src/gfx/ 的檔案，與文件開頭的表相同 | 修改 | 原寫「七步 finalizer」「tile_attribute」；改列主題 |
| anim.md 的程式與內容 | repo program_info/anim.md；run 列出 src/anim/ 的檔案，與文件開頭的表相同 | 修改 | 原寫「pose-stream 播放、法術視覺三段」；補上戰鬥特寫、轉職與結局 |
| dialog.md 的程式與內容 | repo program_info/dialog.md；repo src/dialog/dialog.c | 修改 | 原列「地圖小圖快取」，正本在 rsrc.md；補上等待按鍵與是／否確認框 |
| audio.md 的程式與內容 | repo program_info/audio.md；src src/audio/audio.c:34 fd2_set_bgm_track_with_fade；src src/table/audtab.c:19 data_fd2_audio_per_chapter_player_turn_bgm_track | 修改 | 補上 `audtab.c` 與驅動程式清單；程式庫本體的指引在 audio.md 開頭，不重複 |
| ail.md 的程式與內容 | repo program_info/ail.md；repo src/ail/dllload.c | 修改 | 「LX 驅動程式載入器」改成「LX 模組載入器」：遊戲的音效驅動程式不是 LX 模組，也不經過它 |

## L45-49 5:028ec3f68bf5

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| rsrc.md 的程式與內容 | repo program_info/rsrc.md；src src/rsrc/rsrc.c:33 fd2_load_dat_resource | 修改 | 補上戰場背景與地圖小圖快取 |
| table.md 的程式與內容 | repo program_info/table.md；run 列出 src/table/，14 個檔 | 修改 | 原寫「10 個 accessor」，實際是 13 個；數量寫在 table.md，索引不寫 |
| util.md 的程式與內容 | repo program_info/util.md；src src/util/misc.c:411 fd2_delay_400ms；repo src/util/noop.c | 修改 | 補上必帶角色，用語改成白話 |

## L51-52 2:5d4825e612f0

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| `src/crt/` 是以 C 重寫的執行期程式庫函式，見 rebuild_info/crt/ | src src/crt/crt.c:1-15；repo rebuild_info/crt/_index.md | 修改 | 原寫「`crt` 模組歸 `rebuild_info/crt/`」，補上它是什麼 |
| 各模組與 Ghidra 名稱的對照見 src_map.md | repo rebuild_info/src_map.md | 修改 | 新增的指引，取代原本的「模組拆分例外」一段；怎麼拆分看「程式」欄就知道 |

## 刪除

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 模組拆分例外：util、ui_menu、crt、life 各歸哪一份 | repo rebuild_info/src_map.md | 刪除 | 原在表格之後；「程式」欄已直接寫出每份文件對應的檔案 |
| CRT layer、pool 分類、call graph、Watcom ABI、等價鐵則詳 rebuild_info/ | repo rebuild_info/_index.md；repo rebuild_info/equivalence/_index.md | 刪除 | 原在「相關文件」；與遊戲系統無關，索引在 rebuild_info/_index.md，而且 equivalence/ 沒有 call graph 的文件 |
