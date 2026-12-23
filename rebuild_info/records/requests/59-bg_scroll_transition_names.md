# 59：fd2_animate_bg_zoom_transition_in／_out 改名 fd2_animate_bg_scroll_right_transition／fd2_animate_bg_scroll_left_transition

## 提議寫法

1. 函式（0x29DED，`src/anim/anispell.c`，原型在 `src/include/anim.h`）：fd2_animate_bg_zoom_transition_out 改名 `fd2_animate_bg_scroll_left_transition`。
2. 函式（0x29C90，同檔）：fd2_animate_bg_zoom_transition_in 改名 `fd2_animate_bg_scroll_right_transition`。left／right 指畫面內容移動的方向。
3. 兩個函式的參數名（型別與順序不變）：char_unit_id → char_idx；char_figani → char_sheet；clear_buf → backdrop；terrain_bg → background。workspace 不變；0x29DED 的 name_banner_sprite 依第 54 則改成 platform。
4. 標頭的「Despite the name nothing is scaled」改成直接說明是水平捲動；`src/anim/anispell.c` 檔頭與 `src/anim/anicine.c` 中 fd2_execute_combat_hit_cinematic 標頭的 zoom transition（兩處）改成 scroll transition；該函式 `emulation/` 紀錄的「縮放過場」改成「捲動過場」。
5. 備案：參數不改時只做第 1、2、4 項。

## 理由與 asm 位址（提出者）

- 沒有倍率：每畫格只把一張背景圖層以原尺寸解碼進工作區（0x29E06-0x29E27、0x29F11-0x29F35），再把 320 × 200 的視窗逐列複製到 0xA0000（0x29E2F-0x29E50、0x29F3D-0x29F5E）。視窗來源是工作區 + 計數 × 32（0x29E3E-0x29E43、0x29F4C-0x29F51）。
- 0x29DED：計數 1 到 9、1 到 10 都遞增，視窗往右移，畫面內容往左移。0x29C90：兩段計數都由 9 遞減到 0，畫面內容往右移。
- in／out 也不成立：兩者都是舊畫面離開、另一個單位的場景進來，差別只在方向。
- 參數：第 1 個是 `runtime_char` 陣列的索引（0x29EC3）；第 2 個是精靈表（0x29EFC-0x29F02）；第 4 個是列距 0x140 的背景緩衝區，函式結束後仍留著背景、底座與狀態面板（0x29E74-0x29EEC）；第 6 個是 BG.DAT 的場景背景圖（0x29E96）。
- 前例：第 54 則。

## 相關的 key

- 0x29DED：I:00029dff:1、I:00029e40:1、D:00029e59:1、I:00029e5f:1、I:00029f0a:1、I:00029f4e:1、I:00029f68:1、S:00029ec3:R、S:00029efe:R、S:00029e7b:R、S:00029e8e:R、S:00029ea9:R、S:00029ec7:R、S:00029ee2:R、S:00029e96:R。
- 0x29C90：I:00029ca1:1、I:00029ce2:1、I:00029d84:1、I:00029dcc:1、S:00029d3d:R、S:00029d78:R、S:00029d16:R、S:00029d29:R、S:00029d41:R、S:00029d5c:R、S:00029d31:R。

## 提出者

單位 fd2_animate_bg_zoom_transition_out 的改寫者（第 64 張），worktree HEAD b20e0032496e08ba5871d37f7a401fa08bd44338。

## 狀態

通過（第 1～4 項照案；第 5 項備案不需要）。審核者：詞彙補充請求審核 agent（Ghidra 對齊佇列）。兩個函式名在主線以 `rename.py` 轉錄；參數名與函式標頭由各單位在 worktree 做。意義被推翻（「縮放」改為「水平捲動」），要重看的單位見「受影響的函式」。

## 審核結果

審核者獨立讀了 0x29C90-0x29DEC、0x29DED-0x29F71 與呼叫者 0x2939D-0x29C8F 的全部指令：

- 視窗：兩個函式推給 fd2_blit_rectangle 的寬與高都是 0x140、0xC8，來源與目的的列距是 0x280、0x140，十格相同；只有來源位址隨計數變（SHL 5）。沒有任何隨計數變的大小或倍率。
- 0x29DED 的方向：第一段 ESI 由 1 遞增，小於 10 時繼續（0x29E58-0x29E62），視窗在第 32～288 欄；第二段 ESI 由 1 到 10（0x29F66-0x29F6B），視窗在第 32～320 欄。圖層第一段畫在右半邊（0x29E0D 的 EDI = 工作區 + 0x140），第二段畫在左半邊（0x29F18）；單位的場景在右半邊（0x29EEB、0x29EFB）。所以舊畫面從左邊離開，單位的場景從右邊進來。
- 0x29C90 的方向：兩段 ESI 都是 9 遞減到 0（0x29CFA-0x29CFD、0x29DE4-0x29DE7），視窗由第 288 欄移到第 0 欄，圖層與場景的左右與 0x29DED 相反。
- 0x29DED 的參數位置（四次 PUSH 後第 1 個在 [ESP+0x14]，逐處扣掉已推入的 dword）：0x29EC3 第 1 個、0x29EFE 第 2 個、0x29EB7 第 3 個、0x29E7B／0x29E8E／0x29EA9／0x29EC7／0x29EE2 第 4 個、0x29DFB 第 5 個、0x29E96 第 6 個。0x29C90（三次 PUSH，第 1 個在 [ESP+0x10]）：0x29D3D 第 1 個、0x29D78 第 2 個、0x29D16／0x29D29／0x29D41／0x29D5C 第 3 個、0x29C9D 第 4 個、0x29D31 第 5 個。與提出者相符。
- 呼叫者：0x29536-0x2953C 讀攻擊方的 `team`，不是 0 走 0x2961A（0x29C90），是 0 走 0x296FD（0x29DED）；0x29B8D-0x29B93 之後相反，不是 0 走 0x29C01（0x29DED），是 0 走 0x29C74（0x29C90）。同一個函式既用來帶入防守方，也用來回到攻擊方，所以 in／out 不成立。第 1 個參數是單位索引，第 2 個是同一個單位的 FIGANI 姿勢表，背景緩衝區是呼叫者的 `backdrop`（F+0xB4），背景圖是 [0x54107] 或 [0x54103]。

判斷：

- 兩個函式名：通過。方向以畫面內容為準，標頭要寫明視窗移動的方向與它相反。
- char_idx、char_sheet、backdrop：通過，與第 54 則同名同義。
- background：通過。它是 BG.DAT 的圖，與底座（platform，TAI.DAT）和合成後的緩衝區（backdrop）是三樣東西；標頭的 Args 要把 background 與 backdrop 的分別寫出來。

**通過。**

## 套用的分工

審核者在主線做的（同一個 commit）：

1. `rename.py` 兩次：src/、tests/、紀錄（兩個函式的 classify／functions／review 紀錄改檔名）、`tests/wgd/blocks` 名單、改名紀錄與 Ghidra 的函式名；定義與 `src/spell/spellcin.c` 呼叫點的續行縮排對齊新名；`src/anim/anicine.c` 第 775 行原本以「or _out」省略寫的名稱改成新名的寫法。
2. 不屬於函式的註解：`src/anim/anispell.c` 檔頭、`src/anim/anicine.c` 的 0x54103、0x54107、0x5410B 三個全域的說明、`src/include/anim.h` 的圖層陣列說明，zoom 改成 scroll。
3. `tests/testglob.c`：兩個替身的說明、參數 name_banner 與記錄用的變數名。
4. `tests/timing/animate_bg_zoom_transition_in.md` 改檔名為 `animate_bg_scroll_right_transition.md`，`tests/timing/_index.md` 同步。
5. `consts_figani_resource.md` 中 `FIGANI_SHEET_IDLE` 的「拉近鏡頭的固定圖層」改成登場滑入的單位（第 54 則翻案時漏掉的一處）。
6. Ghidra：0x54103、0x54107、0x5410B、0x5410F、0x54113 的註解；0x276EC、0x2939D、0x29C90、0x29DED 的 plate 中的函式名。
7. `rename.py` 列出的 `left`：`rebuild_info/src_map.md` 第 24 行、`rebuild_info/equivalence/rules.md` 第 214 行、`rebuild_info/build_test/playtest_bugs.md` 第 68 行改成新名。不改的是 `tools/code_emit/data/emit_issues.json`、`tools/code_emit/data/routing.json`、`tools/src_refine/data/src_info.json`、`tools/src_refine/data/src_info_by_name.json`（先前階段的產出紀錄）與 `tools/src_refine/data/baseline_hash.txt` 第 3 行（引述合併當時的單位名稱，用來找 commit 的 trailer）。`tools/code_emit/data/routing.md` 第 86 行省略了 fd2_ 前綴，`rename.py` 沒有列出，也是先前階段的產出紀錄，不改。
8. 關卡：建置通過；`hash_check.py` 的 sha256 等於 baseline，`eqcheck.py` 為 STRICT 相同，baseline 不必更新；`rollcall.py --overlap --transcribed`、`transcribe.py --complete --settled`、`renames.py`、`data_rollcall.py --complete` 沒有失敗；沒有 error bookmark。

由單位 fd2_animate_bg_zoom_transition_out 的改寫者在 worktree 做的（先接上主線；預期不影響行為）：

1. `src/include/anim.h` 的原型與 `src/anim/anispell.c` 的定義：`void fd2_animate_bg_scroll_left_transition(uint32 char_idx, uint32 char_sheet, uint32 platform, uint32 backdrop, uint32 workspace, uint32 background);`，以及本體與標頭（刪掉「Despite the name」，直接說明水平捲動與方向）。
2. 自己的 `review/`、`functions/` 紀錄改用新名；`tests/timing/animate_bg_zoom_transition_out.md` 改檔名為 `animate_bg_scroll_left_transition.md` 並同步規格與 `tests/timing/_index.md`。

由單位 fd2_animate_bg_zoom_transition_in 在重看中做、不必再提請求的：原型與定義改成 `void fd2_animate_bg_scroll_right_transition(uint32 char_idx, uint32 char_sheet, uint32 backdrop, uint32 workspace, uint32 background);`，以及本體、標頭、`review/` 紀錄與 `tests/timing/animate_bg_scroll_right_transition.md` 的參數名。

由這個單位合併後的 Ghidra 對齊做的：0x29DED 的參數名與型別、區域變數與 plate。0x29C90 與 0x2939D 的隨各自單位的對齊改寫。

## 受影響的函式

- fd2_animate_bg_scroll_right_transition（單位 fd2_animate_bg_zoom_transition_in）：`src/anim/anispell.c` 標頭第 107 行「Despite the name nothing is scaled」；參數名。
- fd2_execute_combat_hit_cinematic：`src/anim/anicine.c` 標頭第 774、802 行的 zoom transition；`emulation/` 紀錄第 11、15、34、35 行「縮放過場」。
- fd2_rle_blit_sprite：`functions/` 紀錄第 18 行「背景縮放轉場」。

讀過而不必重看的：

- fd2_execute_special_attack_skill：標頭寫 scrolls to the target，紀錄只有函式名（已轉錄）與「過場動畫」。
- 供給姿勢表、背景與圖層的 fd2_play_full_combat_cinematic、fd2_play_class_promotion_cinematic、fd2_cycle_sprite_anim_with_bg_frames：沒有把這個過場說成縮放。
- 被呼叫的 fd2_blit_rectangle、fd2_flash_char_hit_sprite、fd2_blit_indexed_sprite：同上。
