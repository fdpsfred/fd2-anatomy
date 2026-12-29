# GLOSSARY.md

判斷者：agent
commit：0ebf56284

## L3-3 1:6c853c96a910

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 從原版執行檔還原可編譯的 C 原始碼 | repo README.md；repo rebuild_info/quickstart.md | 保留 |  |

## L7-9 3:2ade93244ec2

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 1998 合輯版附帶的 FD2.EXE，LE 本體就是 FD2.LE | data FD2.EXE+0x28B8；data FD2.LE+0x0；repo resource_info/version_diff.md | 保留 |  |

## L11-13 3:fcba54e5905c

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 由 src/ 編譯出 FD2.EXE，可取代原版 | repo tools/fd2_build/build_fd2.py；repo rebuild_info/quickstart.md | 保留 |  |

## L15-17 3:64fbae13e38b

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 沒有堆疊探測開頭，常見編譯器產不出的指令，但不一定有 | repo rebuild_info/original_compiler.md:338-370；repo tools/compiler_id/data/no_probe.tsv | 保留 |  |
| 暫存器間指令的兩種編碼，手寫組語用 8B、03、33 那一種 | repo rebuild_info/original_compiler.md:353-358；ghidra 0x4E80A | 保留 |  |
| 編譯器用後一種的只有三段固定的指令片段 | repo rebuild_info/original_compiler.md:353-356 | 保留 |  |
| 沒有堆疊探測的遊戲函式不都是手寫組語 | repo rebuild_info/original_compiler.md:338-346；repo tools/compiler_id/data/no_probe.tsv；ghidra 0x34D68 | 修改 | 原寫另一類是「關掉堆疊探測編譯的函式」；遊戲函式中沒有這種，其餘 23 個是合併相同結尾或相同本體留下的片段 |

## L19-21 3:3a04d97e5de6

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 定義，由判斷者逐個認定 | repo rebuild_info/equivalence/rules.md；repo rebuild_info/records/_index.md | 保留 |  |

## L25-27 3:57039130bc69

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 相同輸入下遊戲狀態與畫面相同，不要求位元組相同 | repo rebuild_info/equivalence/rules.md；repo rebuild_info/verification.md | 保留 |  |

## L29-31 3:23bbcb8c5c37

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 兩邊吃相同的起始狀態與輸入再比對，以原版為正解 | repo tools/fd2_diff/_index.md；repo rebuild_info/verification.md | 保留 |  |

## L33-35 3:a458baa6a6c4

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 與自己先前凍結的結果比對，不能證明行為一致 | repo rebuild_info/verification.md；repo tools/fd2_play/_index.md | 保留 |  |

## L39-41 3:b4d2ed50cf97

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 讀過證據後做決定的 agent 或使用者，紀錄在 rebuild_info/records/ | repo rebuild_info/records/_index.md | 修改 | 原寫證據與依據都是 asm；知識庫核對紀錄的證據也可以是 src/、遊戲檔、實跑結果與工具 |
| 腳本不是判斷者 | repo rebuild_info/records/_index.md；repo tools/rollcall/checks.md | 保留 |  |

## L43-45 3:ba7756963dad

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| fixup、堆疊調整、`__CHK` 堆疊大小、`RET n`、三個條件的直接位址 | repo tools/rollcall/checks.md:20-36；repo tools/evidence/fields.md:7-16 | 保留 |  |
| `fix_off32_` 標籤的三個條件 | repo tools/data_rollcall/checks.md:10 | 保留 |  |
| 每次即時算出，不寫進紀錄 | repo tools/rollcall/checks.md:20-22；repo tools/rollcall/rollcall.py | 保留 |  |

## L47-49 3:aefe4e558471

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 只檢查有沒有、格式與位址 | repo tools/rollcall/checks.md；repo tools/kb_rollcall/checks.md | 保留 |  |

## L51-53 3:565fb5a25ce7

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 詞彙定案前以位移與意義描述 | repo rebuild_info/records/_index.md；repo docs/adr/0003-classify-universe-before-vocabulary.md | 保留 |  |

## L57-59 3:6de7c551773d

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 七類名稱在 FDTXT.DAT entry 0 的名稱表 | data FDTXT.DAT[0]；repo tools/proper_noun_inventory/extract_names.py | 保留 |  |
| 地名與組織的出處 | repo assets/proper_nouns.md:5；data FDTXT.DAT[0]；data FDTXT.DAT[31] | 修改 | 原寫只以對白為準；有些取自結局文字與章節副標 |

## L61-63 3:d9d7f160ced4

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 意譯、西方原名與自訂拼寫的規則 | repo assets/proper_nouns.md；repo tools/proper_noun_inventory/data/proper_nouns.tsv | 保留 |  |
| 地名類別字意譯 | repo assets/proper_nouns.md | 修改 | 原來列出的類別字不完整，平原、沼澤、塔等也意譯，補上「等」 |

## L65-67 3:99d991d4048a

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| HANNO、SERA_VILLAGE 是自訂的拼寫 | repo assets/proper_nouns.md | 保留 |  |
| 本作沒有英文版 | ext https://lutris.net/games/flame-dragon-2-legend-of-golden-castle/ 的介紹寫本作只有中文版 | 保留 |  |

## L69-71 3:e63aa62005ff

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 與其他單位、種族或角色同名才加字尾 | run 解出 FDFIELD.DAT 33 個場景的出場紀錄：0x44～0x49 在 30 章只有友軍，0x4A 沒有出場，0x76 只有敵方；data FDTXT.DAT[0]；src src/include/common.h:455-505 | 修改 | 原寫「同名單位」；豹人、精靈、龍人沒有同名的單位，是與種族同名 |

## L73-75 3:9aded39ef22c

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| UNUSED_xx 是名稱頁空白、沒有其他用途的編號 | data FDTXT.DAT[0]；src src/include/common.h:227-241；src src/include/common.h:637 | 修改 | 原寫名稱頁空白就是空槽；漏了有用途的編號 |
| 0x7D、0x7E 是 PLACEHOLDER_xx | data FDTXT.DAT[0]；src src/include/common.h:244-245 | 保留 |  |
| 單位 0x4B、0x80～0x84 是說話者 | repo rebuild_info/records/dialog_speakers/characters.tsv；src src/include/common.h:462；src src/include/common.h:515-519 | 修改 | 新增；名稱頁空白但識別字依用途命名 |
| 職業 0x1B 有單位使用，叫 BLANK | ghidra 0x61D83-0x61DA0 data_fd2_battle_enemy_data_table；src src/include/common.h:562 | 修改 | 新增；女村民、男村民與卡納恩三世的職業是 0x1B |

## L77-79 3:ec5aae6cb8f2

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| CH01～CH30，chapter_id 從 0 起算 | repo assets/proper_nouns.md；src src/include/common.h:54-64 | 保留 |  |

## L83-85 3:15b20d423671

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 字模是衣字旁的袪 | data FDTXT.DAT[0]；src src/include/common.h:605-642 | 保留 |  |

## L87-89 3:e9e66be80e4e

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 字模是广字頭的庳 | data FDTXT.DAT[0]；src src/include/common.h:605-642 | 保留 |  |

## L91-93 3:e3de3f16fae3

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 水魔神的天生武器，道具名用炮、單位名用砲 | run 解出 FDFIELD.DAT 33 個場景的出場紀錄，只有第 17、30 章的水魔神（0x7B）帶著 0x54；data FDTXT.DAT[0] | 保留 |  |

## L95-97 3:4b6cac3bc97d

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 沒有單位攜帶，也沒有拾取點 | run 解出 FDFIELD.DAT 33 個場景的出場紀錄，沒有 0xB9；data FDFIELD.DAT+0x0-0x3B5E0 | 保留 |  |
| 勒是鞣的誤字 | infer 名稱排在硬皮、青色硬皮、龍鱗之後，「鞣皮」才說得通，但 FDTXT.DAT 沒有「鞣」字 | 修改 | 原寫推測，改寫成推論 |

## L99-101 3:fa33693521ae

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| ELF、SPIRIT 與 ELF_FOREST | repo assets/proper_nouns.md；src src/ui_menu/promote.c:384,431 | 保留 |  |
| 裝備名用 ELVEN | data FDTXT.DAT[0]；src src/include/common.h:167；src src/include/common.h:249 | 修改 | 新增；漏了精靈弓與精靈披風 |

## L103-105 3:99649f6ab62a

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 五魔神譯 FIEND，暗邪鬼譯 DARK_WRAITH | data FDTXT.DAT[0]；src src/include/common.h:509-513；src src/include/common.h:605-642 | 保留 |  |
| 魔神斧、魔神甲也用 FIEND | data FDTXT.DAT[0]；src src/include/common.h:162；src src/include/common.h:243 | 修改 | 原寫是五魔神專用；兩件道具的名稱也含「魔神」 |

## L107-109 3:5dbc41da3e49

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 職業 0x1A 與 0x1C 的名稱都是 ？？？ | data FDTXT.DAT[0]；src src/include/common.h:561-563；ghidra 0x61AF9-0x61DA0 data_fd2_battle_enemy_data_table；ghidra 0x62042 | 修改 | 原寫只有 0x1A，而且由龍、魔神、魔族 boss 共用；沼澤怪物與達克塞的職業是 0x1C，使用者改連到對照表 |

## L113-113 1:1ebd74f76b55

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 三類沒有上位總稱，不屬於任何一類的情形 | repo cut_content/_index.md | 保留 |  |
| 一代沒有可對照的資料 | repo cut_content/_index.md | 保留 |  |

## L115-117 3:262c3cc0c9bb

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 缺的是路徑 | repo cut_content/_index.md；repo rebuild_info/records/_index.md | 保留 |  |

## L119-121 3:8551aaefdffb

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 缺的是內容；空槽要另外查證 | repo cut_content/_index.md；repo rebuild_info/records/_index.md | 保留 |  |

## L123-125 3:3301d186f773

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 被原版的 bug 擋住，重建版照樣封住 | repo cut_content/_index.md；repo rebuild_info/records/_index.md | 保留 |  |

## L127-129 3:00c57a41e8ec

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 確定沒有某種痕跡的結論 | repo cut_content/_index.md；repo rebuild_info/records/_index.md | 保留 |  |
