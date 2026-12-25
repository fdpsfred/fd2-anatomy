# 39: 知識庫：資源資訊與素材

Status: resolved
Blocked by: 37, 38, 67

## What to build

知識庫翻新第 1 步：逐句核對資源格式與數值、名稱的文件（[規劃票 25](../../src-ghidra-refine/issues/25-kb-renewal-process.md) 第 2～5 節）。點名腳本與比對工具由[第 67 張](67-kb-rollcall-and-compare-tools.md)建立。

規模：`resource_info/` 19 份 2,107 行、`assets/` 27 份 10,036 行。`assets/` 的行數有 78% 在三份檔（`assets/text/global_text.md` 4,702 行、`glyph_table.md` 1,833 行、`endgame_text.md` 1,289 行），主體是文字全文與資料表，由比對工具核對；其餘文件都在 250 行以下，一份文件一個 agent。

共同規則：範圍以[第 67 張](67-kb-rollcall-and-compare-tools.md)的範圍清單為準；程式碼區塊中的對話與文字全文、大型資料表由該票的比對工具核對，agent 逐句核對的是人寫的敘述。agent 只回傳摘要，被推翻或刪除的說法寫在核對紀錄，由第 48 張彙整。本票改動別張票已核對的文件時，要重新核對點名列出的失效段落。

前置票：[37：完整案例集收尾與「只做靜態 review」清單](37-phase3-close-full-cases.md)、[38：7800 cycles 整局計時逐鍵歸因](38-phase3-timing-attribution.md)、[67：知識庫點名、資料表比對與對話全文比對工具](67-kb-rollcall-and-compare-tools.md)

## Acceptance criteria

- [x] 大型資料表與文字全文區塊由判斷者定對應，腳本比對，差異都已處理
- [x] 以文件為單位用 workflow 平行，預設 6 個 agent；一份文件完成就 commit，續跑跳過已 commit 者
- [x] 每份文件切段寫核對紀錄（說法、證據種類與位置、保留／修改／刪除），點名腳本確認每一行都被涵蓋、範圍與文件現況一致、正文引用全部存在而且對得上
- [x] 每一句都對照證據：對的保留、錯的改、過時的刪；找不到證據的刪除，或明確標成推論並附理由
- [x] 重複內容只留正本，其餘改成一句話加連結（正本的歸屬依 spec 故事 95；改成連結的段落在核對紀錄中結論寫「改成連結」，點名檢查連結存在）；專有名詞錯誤寫法與以 0 起算的章號逐處改正

依據：[spec](../spec.md)。

## Comments

- 第 24 張交接：`occurrences.tsv` 不在版控，要 Ghidra 開著重跑 `tools/proper_noun_occurrences/` 才有。核對每份文件時，從 `tools/proper_noun_occurrences/` 的 `occurrences.tsv` 篩出 `side` 為 kb、位置在該文件的列，逐處決定改或不改並寫進核對紀錄（同一個字串可能是另一列的正確中文名，例如互換的單位名；`ident` 列是對照表的正確識別字；kind 為 `adr` 的是 ADR，歷史不改）。
- 第 28 張交接：第 1 階段判斷者回報的後續事項列在 [`phase1_followups.tsv`](../phase1_followups.tsv)（`n unit tickets text`），`tickets` 含 39 的 8 則由本票處理。每則都是判斷者讀 asm 時的線索，處理前要依 asm 核對。
- 第 32 張交接（`runtime_char` 設計）：`resource_info/fdfield.md` 出場紀錄 +0x12／+0x13 的 AI 參數說法與 asm 不符：AI 類別 3／9 是目標角色編號（0x13B7D、0x13DA5），類別 4／7／10 是目的格（0x13BF6、0x13D43）。
- 第 32 張交接（`param_fd2_play_sfx_with_handle` 設計）：FDOTHER.DAT 第 0x1F 項（`main` 0x25C63-0x25C78 載入到 0x53EEC）是整個執行期間共用的音效庫，`audio.h` 的 `enum common_sfx` 是它的樣本索引表；知識庫描述音效時引用這組名稱。
- 第 60 張第一批交接：下列設計紀錄（都在 `rebuild_info/records/data/`）的「## 重大翻案」與「## 交出的事項」中標明「第 39 張」或「知識庫翻新」的項目由知識庫翻新處理，改寫時讀紀錄原文（含 asm 依據）：`base_work_area_geometry`（`program_info/gfx.md`：0x8088 是戰場視窗左上角在工作區裡的位置，[0x53A49] 指向的整塊 0x25680 byte 都是像素工作區）、`base_composite_area`、`base_save_file`、`consts_char_id`（0x79 是沼澤怪物；成長表索引就是形態編號）、`consts_job_id`（行動選單的職業加成沒有上限）、`consts_race_id`（種族值的四個用途）、`consts_fdtxt_page`、`consts_exp_level_rule`（`known_bugs.md` 第 2 項：蓋亞與渥德升到 30 級也歸零，0x1E／0x1F 不是「主角索爾系」）、`consts_promotion`（轉職目標是形態編號，0x34 是悠妮召喚師、0x5A 是精靈契印）、`consts_item_use_effect`（20 個使用效果代碼）、`consts_target_candidate_buffer`（`fd2_compute_aoe_targets` 不檢查緩衝區大小）、`consts_ch16_rule`（第 16 章招募的三個條件）、`consts_spell_data`（傳送法杖：目前 MP 不足 20 而 MP 上限夠時仍可使用並讓 MP 下溢，是讀 asm 的結論，列入 `known_bugs.md` 前要先以原版 runtime 驗證）。
- 第 60 張第二批交接：下列設計紀錄（都在 `rebuild_info/records/data/`）的「## 重大翻案」與「## 交出的事項」中給知識庫的項目，屬於 `assets/` 與 `resource_info/` 的由本票處理：`enemy_data`（`assets/tables/enemy_data.md`、`_index.md` 的新欄位名與 `enemy_data[68]`；職業編號另有 0x1B、0x1C）、`inventory_slot`（`assets/items.md`：武器類與防具類各一件、巨岩鎧／魔神甲／魔岩鎧的例外）、`item_effect`（`assets/tables/item_effect.md` 與 `_index.md`：+2～+8 有號、+15／+16 合併、+17／+18／+19／+22 的欄名與意義）、`consts_figani_resource`（`resource_info/figani.md` 的檔頭三個 byte、第 3 筆資源的用途、呼叫者表、姿勢資料塊開頭是 x、y 位移）、`character_growth`（`assets/tables/character_growth.md`、`_index.md`：五個 `stat_growth_range`、索引是形態編號）、`character_base`（`assets/tables/character_base.md`、`_index.md`：+8 是法術位元圖、+0x0C 前 2 個是已裝備道具）。同樣的欄位名對照在 `tools/src_refine/data/src_info.json` 的描述文字中，第 74 張一併處理。
- 第 60 張第三批交接：下列設計紀錄（都在 `rebuild_info/records/data/`）給知識庫的項目屬於 `assets/`、`resource_info/` 與專有名詞對照的由本票處理：`consts_fdtxt_page`（`assets/text/global_text.md` 的種族列與頁 0x96）、`consts_job_id`（職業編號共 29 個：`tools/proper_noun_inventory/` 的職業表與 `assets/proper_nouns.md` 重新產生、`assets/jobs.md`、`assets/enemies.md`、角色資料中達克塞的職業、fd2-knowledge skill 的「job IDs (00h-1Ah)」；`GLOSSARY.md` 的「空槽」「？？？」兩條屬於第 48 張）、`object2_00053a4d`（`resource_info/fdfield.md` 的出場位置表格式、出場紀錄 +0x02 與 +0x15）、`object2_00053a6d`（`resource_info/fdother.md` 第 0x03 項是 23 張色盤轉換表）。
- 第 60 張第五批交接：`rebuild_info/records/data/params_battle_battle.md`「## 重大翻案」與「## 交出的事項」第 39 張一項：解除狀態的法術與道具成功時的回復量、附加狀態成功時的傷害量，公式量都恆為 9（基礎量 10，回復後不超過 HP 上限、傷害後不低於 0），知識庫寫成 10 或沒有寫的依此修正；`fd2_find_equipped_item_by_kind` 的第 2 個參數 0 是武器類、非 0 是防具類。
- 第 60 張第六批交接（`object2_00053a81`，`8da88353`）：`resource_info/save_format.md` 中引用的舊名改成 `data_fd2_battle_runtime_char_count`、`data_fd2_battle_end_code`、`data_fd2_battle_party_slot_count`，並依紀錄「## 重大翻案」核對對應欄位的說法。
- 第 60 張第六批 B 交接（`param_fd2_load_dat_resource`，`537b7750`，紀錄「## 重大翻案」與「## 交出的事項」）：`resource_info/tai.md` 第 3 筆不是角色登場名牌或結局 backdrop，是 7 byte 的空白佔位資源（三個載入處 0x28833、0x28C3C、0x2C584）；`resource_info/fdother.md`「其他 (default) 0x10」一列不對（其他章節在 0x1085A 直接返回、不載入背景，0x10 只是 CH18 的上半層），0x07／0x0D 的用途描述依該紀錄的表更正。
- 第 60 張第七批交接（`params_rsrc_rsrc`，`23874f7e`，紀錄「## 交出的事項」第 1 項）：`assets/proper_nouns.md` 角色編號 0x4B 與 0x80～0x84 的識別字是 `UNUSED_4B`、`UNUSED_80`～`UNUSED_84`（名稱頁空白、未出場），但它們的 DATO.DAT 肖像實際被使用：0x4B 是 9 個系統對話框的說話者，0x80～0x84 是章節開頭選單說話者表（0x52659）的五個值（位址見紀錄）。核對專有名詞對照表時，依 `GLOSSARY.md` 的命名規則決定是否改成依用途取的識別字，並在對照表寫出用途；改識別字時，src/ 的 `UNIT_UNUSED_*`（`enum char_id`）與 Ghidra 的同名 enum 成員要跟著改，這是改 src/ 的工作，要過 `rebuild_info/verification.md` 的關卡。
- 第 60 張第八批交接（`rest_dialog_dialog`，`7d880b94`，紀錄「## 重大翻案」第 2 則與「## 交出的事項」）：`resource_info/fdtxt.md` 第 105～108 行說控制碼 −0x11／−0x12 的運算元是肖像編號，實際是角色編號，只有運算元 0x27（只在 −0x11）直接當肖像編號用（0x1617E-0x161B1、0x12C91）；同一份文件把 0x728 稱為「左側槽」、0x9017 稱為「右側槽」，依 dialog.h 的 `DIALOG_PORTRAIT_POS_TOP`／`_BOTTOM` 推論是上方肖像在右、下方在左（pending verify：要讀 0x4E8AF／0x4E8E1 的貼圖函式）。DATO.DAT 第 0x27 張肖像是誰要看圖辨認，辨認後依 `GLOSSARY.md` 的規則在專有名詞對照表與 `enum char_id`（或另立肖像編號的 enum）取名，`src/dialog/dialog.c` 0x161A2 的 `portrait_target != 0x27` 改用該名稱（改 src/ 要過關卡）。
- 第 60 張第九批交接（`rest_gfx_blitspr`，`8fd1e201`，紀錄「## 重大翻案」與「## 交出的事項」）：`resource_info/chinese_glyph_encoding.md` 與說明字形繪製的文件：字形編號 10 不是空白字形，字模表第 10 筆是「A」的點陣，`fd2_blit_glyph_1bpp_with_outline` 遇到 10 只填背景、不畫字形（0x4EA70-0x4EA9E）；FDTXT.DAT 的一般文字頁沒有用到代碼 10。金錢數字圖跳過的 4 byte 是一般圖像的寬、高（0x2D63C-0x2D647）。
- 第 60 張第十二次執行交接（`rest_life_main`，`53996cea`，紀錄「## 交出的事項」最後一則）：`resource_info/save_format.md` 的兩張版面表可加註 `save_battle_state`／`save_battle_scalars`、`save_slot_record` 與欄位名；+0x30C4 寫的全域名 `data_fd2_battle_party_member_count` 在 src/ 是 `data_fd2_battle_runtime_char_count`（0x53BEB）。主選單第 3 個選項讀回場上選單存的戰場存檔，只有戰場存檔的章號不是 0xFF 時才出現（0x1FDD8、0x25F3F-0x26130）。
- 第 64 張詞彙補充請求 5 交接（`rebuild_info/records/requests/5-glyph_bg_color_and_spell_anim_local_tables.md`）：`resource_info/figani.md` 第 88～90 行的 0x51F33、0x51F54、0x51F75 三張表在 src/ 不再是全域，是 `fd2_animate_spell_impact_per_target` 的區域陣列初值（Ghidra 的標籤保留）；第 90 行「SFX 觸發 frame index」不對，元素是第 0 畫格播放的法術音效庫樣本索引、0 表示不播（0x1C647-0x1C65C）。詞彙補充請求 4（`4-town_picture_resource.md`）同類：`assets/tables/chapter_intro_metadata.md` 與 `resource_info/fdother.md` 以 `data_fd2_chapter_intro_panel_resource_idx_per_metadata_category_table` 稱呼的 0x526D7 是 `fd2_chapter_transition_menu` 區域陣列 `town_picture_resource` 的初值。
- 第 36 張交接：逐函式改寫時 agent 發現、屬於知識庫的過時或與 asm 不符的說法列在 [`phase3_kb_followups.tsv`](../phase3_kb_followups.tsv)（`n time unit role text`，由 `python tools/rewrite_run/problems.py kb` 在每次執行結束後接續寫入，說明見 `tools/rewrite_run/problems.md`「problems.py」）。每則所指的文件屬於本票範圍的由本票處理；每則都只是線索，處理前要依 asm 核對。
- 第 45 張交接（頭像與說話者的結論，依據都在 [`characters.tsv`](../../../rebuild_info/records/dialog_speakers/characters.tsv)）：0x27 不是蘭斯洛特，是第 13 章格子 (24,5) 給勇者徽章的無名老人（第 13 筆第 11 頁，0x34DCD）；蘭斯洛特的轉職形態編號也是 0x27，但 0x317F0 不讓他轉職，所以不會出現；0x27 直接當頭像編號的例外只在上方對話框（0x161A2）。頭像 0x4B 是系統詢問的少女（9 個呼叫點列在該列的 note）；編號 0x4B 當出場單位時只有序章一筆（FDFIELD.DAT chapter_id 0x1F 紀錄 2），地圖圖示是躺在地上的紅髮人，推論是昏倒的悠妮。頭像 0x80～0x84 依序是武器店、酒店、道具店、教會、隱藏商店（表 0x52659 = `81 80 00 82 83 84`；0x1956B 把它們畫在固定位置 0x195FC～0x1965E）。
- 第 45 張交接（控制碼 −0x11～−0x14）：全檔 1,450 個說話者標記中 BY_ID 1,177 個、用到 61 個不同的角色編號；BY_CHAR 273 個，運算元是戰場單位陣列的索引。`fdtxt_parser.py` 的控制碼名稱仍是 `PORTRAIT_LEFT/RIGHT_BY_ID/BY_CHAR`，`dialog.h` 是 `TOP/BOTTOM_BY_CHAR_ID/BY_SLOT`；`resource_info/fdtxt.md` 要改用哪一組由本票決定，改名時 `tools/dialog_speakers/speakers.py` 的 `OPS` 一起改。該文件也沒寫章節對話現在輸出人名（紀錄在 `rebuild_info/records/dialog_speakers/`），而且把 0xFFFE、0xFFFD 稱為 `LINE_ADVANCE`、`PAGE_BREAK`，和對話全文用的 `PAGE_BREAK`、`PARAGRAPH` 不同。
- 第 45 張交接（src/ 註解與命名）：`src/include/dialog.h` 的 `DIALOG_OP_SPEAKER_TOP_BY_CHAR_ID` 註解沒有提 0x27 的例外；`src/anim/aniend.c` 顯示第 31 筆第 5 頁時以 `UNIT_THUNDER_DRAGON` 表示頭像 0x69，實際畫面是空白的藍底、說話的是悠妮，名稱容易誤導。
- 結論：46 份文件都有核對紀錄，`kb_rollcall.py check --ticket 39` 全部通過。交接的 90 則逐則結論在 [`kb39_handover.tsv`](../kb39_handover.tsv)，交給第 42、46、47、48 張的事項在 [`kb39_followups.tsv`](../kb39_followups.tsv)，給第 40 張的寫在該票 Comments。
- 改了的識別字（src/ 與 Ghidra 同步）：`UNIT_UNUSED_4B` 是 `UNIT_SYSTEM_SPEAKER`，`UNIT_UNUSED_80`～`84` 依序是 `UNIT_WEAPON_SHOP_SPEAKER`、`UNIT_TAVERN_SPEAKER`、`UNIT_ITEM_SHOP_SPEAKER`、`UNIT_CHURCH_SPEAKER`、`UNIT_MYSTERY_SHOP_SPEAKER`；新增 `enum fixed_portrait`（`PORTRAIT_HERO_BADGE_GIVER` 0x27、`PORTRAIT_BLANK` 0x69）。都依用途命名；人名待使用者在第 71 張過目。
- 對話全文的控制碼名稱與 `dialog.h` 的 `enum dialog_opcode` 相同（去掉 `DIALOG_OP_`），工具與文件都用這一組。
- 專有名詞對照表補上 5 個地名與組織（`LANDI_PLAIN`、`SWITT_PLAIN`、`DARK_SWAMP`、`DEATH_SWAMP`、`DEATH_SKULL`），`HASMIR_TOWN` 改成 `HASMIR`；「既有寫法」欄只列還要改的寫法。
