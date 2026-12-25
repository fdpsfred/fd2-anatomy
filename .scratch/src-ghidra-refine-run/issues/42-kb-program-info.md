# 42: 知識庫：程式資訊

Status: resolved
Blocked by: 39, 102

## What to build

知識庫翻新第 2 步：逐句核對機制文件（[規劃票 25](../../src-ghidra-refine/issues/25-kb-renewal-process.md) 第 2～5 節）。

前置票：[39：知識庫：資源資訊與素材](39-kb-resource-and-assets.md)

規模：18 份 3,567 行，最大的是 `program_info/field.md` 489 行；`program_info/known_bugs.md` 197 行。一份文件一個 agent。分派給本票的 33 則後續事項不以文件為單位，另成一批：每則一個 agent 依 asm 核對並把結論寫進對應文件（其中 17 則同時屬於第 36 張，先看改寫時的處理結果；5 則同時屬於第 43 張，本票只核對機制的敘述，是不是刪減與未用由第 68、43 張決定）。疑似原版 bug 要先以 runtime 確認的，以整局差分或補拍快照的工具重現；重現不出來的照實寫「未能以 runtime 確認」與已有的 asm 依據。

共同規則：範圍以[第 67 張](67-kb-rollcall-and-compare-tools.md)的範圍清單為準；程式碼區塊中的對話與文字全文、大型資料表由該票的比對工具核對，agent 逐句核對的是人寫的敘述。agent 只回傳摘要，被推翻或刪除的說法寫在核對紀錄，由第 48 張彙整。本票改動別張票已核對的文件時，要重新核對點名列出的失效段落。

## Acceptance criteria

- [x] 文件以文件為單位、後續事項以則為單位用 workflow 平行，預設 6 個 agent；一個單位完成就 commit，續跑跳過已 commit 者
- [x] 33 則後續事項每則都有結論與 asm 依據
- [x] 每份文件切段寫核對紀錄（說法、證據種類與位置、保留／修改／刪除），點名腳本確認每一行都被涵蓋、範圍與文件現況一致、正文引用全部存在而且對得上
- [x] 每一句都對照證據：對的保留、錯的改、過時的刪；找不到證據的刪除，或明確標成推論並附理由
- [x] 重複內容只留正本，其餘改成一句話加連結（正本的歸屬依 spec 故事 95；改成連結的段落在核對紀錄中結論寫「改成連結」，點名檢查連結存在）；專有名詞錯誤寫法與以 0 起算的章號逐處改正
- [x] 第 3 階段標明的原版 bug 都已寫進已知 bug 文件，與 src/ 註解一致

依據：[spec](../spec.md)。

## Comments

- 第 28 張交接：第 1 階段判斷者回報的後續事項列在 [`phase1_followups.tsv`](../phase1_followups.tsv)（`n unit tickets text`），`tickets` 含 42 的 33 則由本票處理。每則都是判斷者讀 asm 時的線索，處理前要依 asm 核對。疑似原版 bug 或怪異行為要先以 runtime 確認再寫進機制文件；確認後若改寫也必須保留，與第 36 張的同一則一起看。
- 第 32 張交接（`runtime_char` 設計）：`program_info/overview.md` 的 runtime_char 版面要依 `rebuild_info/records/data/runtime_char.md` 重寫，包括 +0x07 目前形態編號、+0x1F 種族、+0x22 六項狀態剩餘回合、+0x31 掉落紀錄、+0x34 AI 類別、+0x3C 經驗值、+0x3D 格事件編號。
- 第 60 張第二批交接：下列設計紀錄（都在 `rebuild_info/records/data/`）的「## 重大翻案」與「## 交出的事項」中給 `program_info/` 的項目由本票處理，改寫時讀紀錄原文：`object2_00051ee5`（`program_info/anim.md` 的舊名 `data_fd2_animation_spell_overlay_blink_mask_table` 與「mask」說法、0x51F15 的表對畫面沒有作用）、`object2_00053a49`（`program_info/gfx.md`「像素常數」：0x53A49 是像素工作區的指標，改名 `data_fd2_graphics_work_area_ptr`）、`object2_0005202c`（`program_info/table.md` 第 31 行：0x5204E 是標題畫面捲動動畫的觸發列號，不是片尾配樂）、`object2_00050000`（0x50000 是 Watcom CRT 的 `__nullarea`）。
- 第 60 張第三批交接：下列設計紀錄（都在 `rebuild_info/records/data/`）給 `program_info/` 的項目由本票處理：`object2_000514ca`（`battle.md`、`field.md`、`ui_menu.md` 中七個改名全域的舊名與舊說法：游標疊圖模式、視窗寬高、攻擊力地形修正、全部章節事件的處理函式表）、`object2_000521b3`（`table.md` 的五個改名；把 0x523B9 的表與函式稱為召喚法術動畫、把暴擊率表寫成 27 項的段落）、`object2_00053a4d`（把出場紀錄 +0x15 稱為 race 的說法）、`object2_00052539`（每章分類表是「沒有開場選單的章節」）。
- 第 60 張第四批交接：`object3_00060000`（重看）：`program_info/pathfind.md` 第 97、210 行把 0x60060 寫成 primary「地形屬性→成本索引」查表、名稱是舊名；它其實是圖塊屬性表（`tile_attribute`，呼叫者傳 `data_fd2_tile_attribute_flags_buffer_ptr`），讀每筆的 `terrain_class` 當移動消耗列的索引，名稱改成 `data_fd2_battle_pathfind_tile_attribute_table_ptr`（依據 0x4E170-0x4E188、0x4E204-0x4E207、0x14191）。`param_fd2_render_decimal_number_to_buffer`：數字繪製的第 4 個參數是 UI 精靈表中數字精靈組的起始索引，不是顏色（0x18862-0x18879），`program_info/` 有這種說法時改正。`param_fd2_display_dialog_scene_7`：`fd2_display_dialog_scene` 第 8 個參數是行距（0x13 = 16 列字形加 3 列空白），不是字形高度。`object2_00053f42`：0x5412B 是城鎮畫面選設施的游標（0～5：酒店、武器店、出口、道具店、教會、神秘商店），0x5413F 是清單總項數。
- 第 60 張第六批交接（`object2_00053a81`，`8da88353`，紀錄「## 重大翻案」）：`program_info/battle.md`、`overview.md`、`field.md` 中的舊名 `data_fd2_battle_party_member_count`、`data_fd2_chapter_event_or_battle_end_code`、`data_fd2_resource_portrait_cache_total_size` 與它們的舊說法：0x53BEB 是戰場角色陣列已使用的角色總數（我方、友軍、敵方都算），0x53BE7 是該章我方出場角色槽數，0x53ECC 只存戰鬥結束碼 0、1、2；0x53AFB 是逐步變暗的亮度減量，章節環境調色盤動畫是 tick 差值大於 4 才前進。
- 第 60 張第八批交接（`rest_dialog_dialog`，`7d880b94`，紀錄「## 重大翻案」）：`program_info/dialog.md` 第 89、90 行說控制碼 −0x11／−0x12 載入敵方、−0x13／−0x14 載入友方的肖像，不對：前兩個以角色編號找說話的單位、用它的形態當肖像，後兩個直接取戰場角色陣列的第幾個單位，都不分敵我（0x16183-0x16433）；同一份文件的左側槽／右側槽說法見第 39 張同批的一則（pending verify）。`fd2_text_dialog_typewriter_loop` 實際是說話者肖像等鍵時的隨機眨眼，`program_info/` 有「打字機」說法時改正（0x1997C-0x19C07）。`rest_anim_aniend`：標題選單第 3 個選項出現的條件是存檔 +0x30C3 狀態區的章號不是 0xFF，不是「已通關」（0x1FDD8-0x1FE07）。`rest_input_input`：0x52、0x53 是 Insert、Delete 掃描碼（當 Enter、Esc 用），章節轉場選單輪替樂曲的是 G 鍵（0x22），不是 F8。
- 第 60 張第九批交接（紀錄「## 重大翻案」）：`rest_battle_btl_aitg`：`battle_tile.flags` 的 0x40 是「格上有被標出的角色」、0x80 是「與這種角色相鄰」，不是 AoE 十字標記（0x145CD-0x1461B、0x146A1、0x146CD、0x4E39A-0x4E3A6）。`rest_battle_btl_aisc`：AI 道具評分的使用效果 0x05／0x0D 是回復 HP，0x80 是優先回復的目標（0x158A7-0x15922）；物理攻擊評分的 `use_smaller_aoe` 其實是目標隊伍篩選值。`rest_gfx_blittile`：圖塊屬性 0x80 是蓋在角色上面的前景圖塊（只在角色畫完後重畫時看），每格 +3 是範圍剩餘步數（0xFF 不在範圍內）。`rest_rsrc_rsrc`：其他章節不載入背景。`rest_gfx_rndscene`：戰鬥者面板的座標是畫面座標，減 4 是換成戰場視窗座標。`rest_field_chevt2`：第 29 章格事件旗標第 0x10 項是出場群組值。`program_info/` 有相反說法時改正。
- 第 60 張第十批交接（紀錄「## 重大翻案」）：`consts_ui_sprite_index`：數字超過位數時畫的是問號「???」「??」，不是「MAX」「99+」；三組數字精靈在基本色盤下是白（0x1F）、綠（0x2A）、黃（0x77）；對話框外框精靈 5～8、0xE～0x11 是四條邊的第一格與最後一格；章節開場選單的捲動箭頭是上下；部隊總覽的 0x85～0x88 是「章與回合」標題列、勝敗條件面板、三隊存活數列與金錢欄；`fd2_animate_combat_speech_bubbles` 播的是戰鬥面板展開動畫。`consts_spell_id`：0x0A～0x0C 是碎岩術、地震術、裂地術三個攻擊法術，只有它們先查免疫；提升能力的道具借用法術的演出。`rest_util_pathfnd`：格旗標 0x40 是角色所在格、0x80 是角色的鄰格；`battle_tile.tile_word` 的 bit 10～15 存路徑的方向段數。`rest_util_dpmi`：DOS 記憶體配置回傳的是 real-mode far pointer。`consts_item_id`：轉職消耗的道具 0x5A 是精靈契印（悠妮轉職召喚師）。`program_info/` 有相反說法時改正。
- 第 36 張詞彙補充請求 1 交接（`rebuild_info/records/requests/1-fd2_check_char_is_flying.md`）：0x1F183 的函式改名 `fd2_check_char_is_flying`，判定的是飛行單位（龍騎士、龍人、魔族，達克塞除外；「飛行」是依用途與移動成本列的推論），不是狀態免疫；本體不讀任何狀態欄位，17 個呼叫點沒有一個在狀態效果的施加流程。`program_info/battle.md`（第 19、111-112、151、215、225、259、269-270 行）、`program_info/pathfind.md`（第 68-77、229 行）、`program_info/ui_menu.md`（第 92 行）的舊函式名與「狀態免疫」「免疫」說法依請求紀錄的呼叫點表改寫；`fd2_ai_score_physical_attack` 的地形加成只在判定成立時計入（0x143D7、0x14540），方向與實際傷害計算相反，是原版行為。
- 第 64 張詞彙補充請求 3 交接（`rebuild_info/records/requests/3-fd2_dialog_yes_no_prompt_loop.md`）：0x19953 的函式改名 `fd2_dialog_yes_no_prompt_loop`（上面各則中的 `fd2_text_dialog_typewriter_loop` 就是它），`program_info/dialog.md` 中的函式名已經換成新名；第 17、163 行起「打字動畫」「打字機式逐字動畫」的描述還沒改，依請求紀錄的本體表改寫：它是兩個選項框的是／否確認框（4 個畫格左右展開、被選中的框閃爍、左右鍵切換游標、確認回傳 1、取消回傳 −1），等待時說話者肖像隨機眨眼，本體不顯示任何文字。
- 第 64 張詞彙補充請求 5 交接（`rebuild_info/records/requests/5-glyph_bg_color_and_spell_anim_local_tables.md`）：0x51F33、0x51F54、0x51F75、0x5202C 四張表在原版是 `fd2_animate_spell_impact_per_target` 與 `fd2_animate_spell_projectile_paths` 的區域陣列初值（函式開頭整段複製到框架，之後只讀副本），src/ 的同名全域由單位 fd2_load_save_and_init_engine 的改寫刪除，Ghidra 的標籤保留。`program_info/anim.md` 第 27～29、75～77 行以這些名稱稱呼它們時，寫成「Ghidra 標籤所指的資料區初值；src/ 是區域陣列 `first_sprite`、`frame_count`、`frame0_sfx`、`hop_rows` 的初值」，不要寫成 src/ 的全域表；第 77 行「主 SFX 觸發 frame」不對，元素是第 0 畫格播放的法術音效庫樣本索引、0 表示不播（0x1C647-0x1C65C）。詞彙補充請求 4（`4-town_picture_resource.md`）同類：0x526D7 的 3 byte 是 `fd2_chapter_transition_menu` 區域陣列 `town_picture_resource` 的初值，`program_info/town_menu.md` 的措辭跟著改。
- 第 36 張交接：逐函式改寫時 agent 發現、屬於知識庫的過時或與 asm 不符的說法列在 [`phase3_kb_followups.tsv`](../phase3_kb_followups.tsv)（`n time unit role text`，由 `python tools/rewrite_run/problems.py kb` 在每次執行結束後接續寫入，說明見 `tools/rewrite_run/problems.md`「problems.py」）。每則所指的文件屬於本票範圍的由本票處理；每則都只是線索，處理前要依 asm 核對。
- 第 39 張交接：核對 `resource_info/` 與 `assets/` 時發現的不符，列在 [`kb39_followups.tsv`](../kb39_followups.tsv)（`n ticket doc text`），`ticket` 是 42 的由本票處理。每則都是線索，處理前要依 asm 核對。
- 第 39 張交接（傳送法杖的 MP 下溢，已在原版 runtime 重現，寫進 `program_info/known_bugs.md`）：未修改的原版 `FD2.EXE` 讀第 28 章戰場存檔，只把希爾法的 `mp_current` 改成 5（`mp_max` 276），使用傳送法杖後 `mp_current` 是 65521（5 − 20 取 16 位元；`fd2_deduct_caster_mp` 0x1CAB7-0x1CAC1 沒有下限檢查）。狀態畫面顯示 000／276，因為 `rndstat.c` 轉成有號數再畫；選法術時以無號值比較，下一回合照樣能施法，施放治療術（MP 3）後是 65518。玩家使用的條件只看使用者是希爾法與 `mp_max` 至少 20，不看目前的 MP（`fd2_item_command_menu_dispatch`，0x1BDAD-0x1BDDE）。
- 結論：19 份文件都有核對紀錄，`kb_rollcall.py check --ticket 42` 與 `--ticket 39` 全部通過。交接事項（含第 1 階段的 33 則）逐則的結論與 asm 依據在 [`kb42_handover.tsv`](../kb42_handover.tsv)。
- 原版 bug 的正本是 `program_info/known_bugs.md`（49 項，另有記憶體漏失與走不到的缺陷兩張表）。src/ 註解與它的逐條對照、不收的理由在 [`kb42_bug_map.tsv`](../kb42_bug_map.tsv)。runtime 確認的做法與觀察值在 `rebuild_info/records/runtime/`。能實測的都實測了，沒有實測的在該項寫明只有 asm 依據。
- 改名（src/ 與 Ghidra 同步）：`fd2_chapter_event_handler_1e__ch9_laiten_defeat`、`fd2_chapter_event_handler_25__ch12_orc_captain_defeat`。src/ 其餘只改註解，FD2.EXE 與 baseline 逐 byte 相同。
- 工具：`tools/wgd/snapshot.py` 的畫面起點、`run_original.py` 的 `--keep` 與逾時結束碼、`tools/english_check/` 對名稱頁空白的處理、`tools/chevt_audit/` 對沒放在地圖上的寶物與踩格事件的處理已修正。
- 整局差分的 DOSBox-X 設定沒有音效卡，不涵蓋音樂與音效的路徑（`rebuild_info/verification.md`）。
