# rest_field_chtrans
判斷者：agent-design
審核者：agent-review
審核結果：通過

## 設計

本單位是 `src/field/chtrans.c` 各函式中沒有其他單位列為候選的 20 筆必要紀錄（17 筆立即數、2 筆 `LEA` 位移、1 筆沒有用途資訊的立即數），分屬三個函式：過場腳本直譯器 `fd2_cutscene_event_trigger`（0x1366A）的腳本版面、群組模式與行走相位，`fd2_chapter_transition_menu`（0x2CAD7）的對話結果、tick 門檻與除錯換曲，以及 `fd2_chapter_transition_with_intro`（0x2D093）的對話結果、招募畫面人數門檻與姿勢縮放的定點座標。本單位沒有全域、沒有 Ghidra 項目。

**1. 過場腳本的版面（新增 `enum cutscene_script_layout`，`src/include/field.h`）。** fd2_get_cutscene_event_script 回傳的腳本是一段 byte 串，直譯器以游標 EBP 逐 byte 讀：0x13687 讀第 0 byte（群組數），0x13692 `LEA EBP,[EAX+0x1]` 越過它；每個群組先在 0x13844、0x1384B 讀兩 byte 的群組標頭（模式 byte、對數），0x13857 `ADD EBP,0x2` 越過它；再對每一對在 0x1369A、0x136A1 讀角色索引與方向，0x136A7 `ADD EBP,0x2` 前進一對。三個長度都是腳本記錄的大小，具名：

```c
enum cutscene_script_layout {
    CUTSCENE_SCRIPT_HEADER_SIZE = 1,  /* group count byte */
    CUTSCENE_GROUP_HEADER_SIZE  = 2,  /* mode byte, pair count byte */
    CUTSCENE_PAIR_SIZE          = 2   /* runtime_char index byte, facing byte */
};
```

   不改成 struct：腳本是長度可變的 byte 串，每個欄位都以「游標 + 0／+1」逐 byte 讀（那些 `M:` 紀錄第 1 階段已歸 array_elem，不是本單位的候選），宣告記錄 struct 就得改寫這些讀取，超出本單位的候選；三個大小常數已足以說明游標的前進。

**2. 群組模式 byte（新增 `enum cutscene_group_mode`）。** 0x136BC `TEST byte ptr [ESP+0x54],0x80`／0x136C1 JZ：位元 7 為 0 時跳到 0x1385F 的步行模式，整個 byte 就是走格次數（0x1386F 當迴圈上限）；位元 7 為 1 時 0x136C7 `AND byte ptr [ESP+0x54],0x7f` 取出低 7 位元，0 走 0x136D9 起的「抬高重畫」（被點名的角色畫高、面向改成指定值），不為 0 走 0x137C7 起的「轉向停留」（只改面向，0x13825 以它當停留畫格數）。兩種特殊模式都不走格，所以位元 7 命名為「不走格」：

```c
enum cutscene_group_mode {
    CUTSCENE_GROUP_NO_WALK     = 0x80,  /* bit 7 set: no walking; the low bits pick lift (0) or face and hold */
    CUTSCENE_GROUP_FRAMES_MASK = 0x7F   /* low 7 bits: frames to hold after turning (0 = lifted redraw) */
};
```

   src/ 第 139 行的第二個 `& 0x7F`（停留迴圈的上限）在 asm 中沒有立即數（0x13825 讀的是 0x136C7 寫回的結果），一併改寫成同一個名稱，讓兩處一致；該處是 0x1382A `CMP EDX,EAX`／0x1382C JL 的有號比較，寫成 `step_iter < (int)(walk_count_or_flags & CUTSCENE_GROUP_FRAMES_MASK)`。

**3. 抬高重畫的位移（新增 `enum cutscene_lift`；沿用 `WORK_AREA_PITCH`）。** 0x1370B 存下工作區指標 [0x53A49] 的原值 EDI；成員是被點名的角色時 0x13730 `LEA EBX,[EDI-0x1560]`、0x13736 寫回 0x53A49，接著 0x1374B 呼叫 fd2_paint_char_sprite_at_world_pos（它以 0x53A49 為繪製基底），0x13753 還原。0x1560 = 12 × 0x1C8（`WORK_AREA_PITCH`），角色往上畫 12 列。新增常數表示列數，位移寫成 `CUTSCENE_LIFT_ROWS * WORK_AREA_PITCH`：

```c
enum cutscene_lift {
    CUTSCENE_LIFT_ROWS = 12  /* rows the named chars are painted higher in the lifted redraw */
};
```

   12 等於 `TILE_SIZE` 的一半，但 asm 沒有以格大小算出它的證據，不寫成 `TILE_SIZE / 2`。

**4. 行走相位的上界（沿用 `WALK_STEP_FRAME_COUNT`，`src/include/anim.h`）。** 0x13878 相位從 1 起，0x1389E-0x138A2 寫進 `runtime_char.walk_phase`，0x13913 `CMP EAX,0x7`／0x13916 JGE 到 7 結束並提交位置。fd2_paint_char_sprite_at_world_pos 以相位乘每相位 4 像素決定偏移（第 1 階段說明 0x12893-0x128E5），6 個相位 × 4 像素 = 一格；這就是 `enum walk_step` 的「一步分 `WALK_STEP_FRAME_COUNT` 格、每格 `WALK_STEP_PIXELS_PER_FRAME` 像素」。`src/anim/aniwalk.c` 的同類迴圈已寫成 `frame < (int)(WALK_STEP_FRAME_COUNT + 1)`，照寫。

**5. 方向值（沿用 `enum facing`，`src/include/common.h`）。** 方向陣列的元素在步行時 0x13897-0x1389A 原樣寫進 `runtime_char.facing`，所以它就是面向值；提交位置時 0x1397D-0x13983 為 0 則 0x13985 y 加 1，0x13937 `CMP EDX,0x1` 則 0x1393C x 減 1，0x13940 `CMP EDX,0x3` 則 0x13945 x 加 1，其餘 0x13949 y 減 1。與 `FACING_DOWN` 0、`FACING_LEFT` 1、`FACING_RIGHT` 3 一致，寫這三個名稱（0 的比較是 `TEST`，沒有立即數紀錄，只改 src/ 文字）。

**6. 對話結果（沿用 `enum dialog_prompt_result` 的 `DIALOG_PROMPT_CANCELLED`，`src/include/dialog.h`；處理編排者轉交的 rest_dialog_dialog 交出事項）。** 0x2CC71 `CALL 0x19953`（fd2_text_dialog_typewriter_loop）、0x2CC76 `MOV EBX,EAX`，中間兩個呼叫不動 EBX，0x2CC8C `CMP EBX,-0x1`／0x2CC8F JZ 跳到 0x2CCCC 不存檔；0x2D118 `CALL 0x19953`、0x2D11D `MOV EBX,EAX`，0x2D12F `CMP EBX,-0x1`／0x2D132 JZ 跳到 0x2D189 回傳 0。兩筆比較的都是該函式的回傳值，−1 就是它的取消結果（rest_dialog_dialog 設計第 10 項：0x19DC1 回傳 −1）。寫 `DIALOG_PROMPT_CANCELLED`；該 enum 有負值成員，是有號 `int`，相等比較不影響號性。本單位只有與 −1 的比較，沒有與 1 的比較。

**7. 招募畫面的人數門檻（新增 `enum recruit_party_threshold`，`src/include/ui_menu.h`）。** 0x2D13D `CMP [0x53C03],0x1b`／JGE：章節 < `CH28` 時 0x2D146 `CMP dword ptr [0x53BFB],0x10`／0x2D14D JG，隊伍人數（`data_fd2_shared_menu_party_member_count`）有號大於 0x10 就跳到 0x2D161 進 fd2_run_recruitment_or_branch_screen；章節 >= `CH28` 時 0x2D158 `CMP ...,0x14`／0x2D15F JLE，不大於 0x14 就跳到 0x2D182 不進招募畫面。招募畫面本身也以同一個章節分界選人數：0x318BE `MOV EBP,0xf`，0x318D7 `CMP [0x53C03],0x1a`／JLE，否則 0x318E0 `MOV EBP,0x13`，0x31A68 `CMP EAX,EBP` 選滿這個數才結束（ui_menu.h 已有的 `RECRUIT_SELECT_COUNT` 0x0F、`RECRUIT_SELECT_COUNT_CH28` 0x13）。兩個門檻是同一個規則的另一半（隊伍超過它才要挑人）。門檻比必選人數多 1 的那一位是名冊第 0 人：fd2_count_selected_chars（0x320CE）在 0x320E4-0x320EB 只掃選取狀態第 0 格到「人數 − 2」格；fd2_reorder_party_by_selection（0x320FC）在 0x3210E `MOV ESI,0x1` 從名冊第 1 筆開始寫回，0x3214D-0x32170 把選取狀態第 i 格對應到暫存名冊第 i+1 人（`(i+1) × 0x50`），名冊第 0 筆不被覆寫。所以招募格子只列名冊第 1 人起的成員，名冊第 0 人不在格子上、一定出戰；隊伍人數大於「必選人數 + 1」時才需要挑人。門檻因此寫成 `RECRUIT_SELECT_COUNT + 1`／`RECRUIT_SELECT_COUNT_CH28 + 1`（值 0x10、0x14 與 asm 相同；兩個名稱是 HEAD 的 ui_menu.h 中、定義在 `/* ---- globals ---- */` 之前的 `enum recruit_select_count` 成員，rest_ui_menu_promote 只改它的註解、不改名），新增於同一個 header、緊接在全域段之前：

```c
/* Party size above which fd2_chapter_transition_with_intro sends the party
 * through the recruitment screen (fd2_run_recruitment_or_branch_screen)
 * before the battle; a party of at most this many skips it. The extra one
 * over the pick count is roster entry 0, which is not on the grid and
 * always stays in the party (fd2_reorder_party_by_selection). */
enum recruit_party_threshold {
    RECRUIT_PARTY_THRESHOLD      = RECRUIT_SELECT_COUNT + 1,      /* 16: up to CH27 */
    RECRUIT_PARTY_THRESHOLD_CH28 = RECRUIT_SELECT_COUNT_CH28 + 1  /* 20: from CH28 on */
};
```

**8. 姿勢縮放的定點座標（沿用 `enum scaled_blit_fixed_point` 的 `SCALED_BLIT_FP_PIXEL`，`src/include/gfx.h`，HEAD 已有；沿用 `SCREEN_WIDTH`、`SCREEN_HEIGHT`）。** callee fd2_blit_scaled_chapter_pose（0x2FB9F）的座標是 7 位小數的定點數：0x2FBB3-0x2FBC1 左上角 x = src_cx − 步長 × 0xA0，0x2FBC3-0x2FBCC y = src_cy − 步長 × 0x64，0x2FC19-0x2FC23 與 0x2FC67-0x2FC73 以有號除以 0x80 取回整數像素，0x2FC4E 每個輸出像素加一次步長；所以 0x80 是一個來源像素，也是 1:1 的步長。呼叫端 0x2D1CB-0x2D1D9 傳 0x80 − i × 9（i = 1～10，逐格放大），0x2D1FF、0x2D21F `SHL EAX,0x7` 把整數像素換成定點，0x2D202 `ADD EAX,0x3200`（100 × 0x80）、0x2D222 `ADD EAX,0x5000`（160 × 0x80）是 i = 0 時的來源中心，也就是畫面中心。這個 0x80 就是 rest_gfx_blittile（已審核通過、bbdfaa28 已套用）在 gfx.h 定義的 `SCALED_BLIT_FP_PIXEL`（「one source pixel」，同一個 callee 的同一組除法），rest_ui_menu_chintro（409fd934）的同一個公式也已改用它；依編排者定案沿用，本單位不另定義 enum。

   - 0x80 的步長（0x2D1D2）寫 `SCALED_BLIT_FP_PIXEL`；0x3200 寫 `(SCREEN_HEIGHT / 2) * SCALED_BLIT_FP_PIXEL`，0x5000 寫 `(SCREEN_WIDTH / 2) * SCALED_BLIT_FP_PIXEL`；src/ 中兩處 `SHL 7` 寫成的 `* 0x80`（沒有立即數紀錄的移位）一併寫 `* SCALED_BLIT_FP_PIXEL`。
   - y 的基準 0x64（0x2D1F2 `SUB EDX,0x64`）：表值減它乘 i/10 再加回中心，i = 10 時來源中心正好是表值；它就是畫面中心列，寫 `SCREEN_HEIGHT / 2`。
   - x 的基準 0x96（0x2D20F `SUB EDX,0x96`）保留字面：150 比畫面中心欄 160 少 10，i = 10 時來源中心 x 是表值 + 10。asm 沒有說明這 10 像素是什麼（姿勢在 fd2_render_chapter_intro_overlay 中以表值為工作區視窗內的欄位繪製，0x2D031-0x2D055，畫面上再位移 `BATTLE_VIEW_SCREEN_X`，兩者都不是 10），說不出意義，不取名。

**9. 除錯換曲的曲數（新增 `enum town_debug_bgm`，`src/include/field.h`）。** 城鎮選單按 G 鍵時 0x2CE52 遞增框架上的曲號，0x2CE5B `CMP EAX,0xa`／0x2CE5E JNZ，等於 10 就 0x2CE60 清為 0，0x2CE6D 以它呼叫 fd2_set_bgm_track_with_fade；所以只輪替 FDMUS.DAT 樂曲 0～9。這個 10 與 `BGM_TRACK_CHAPTER_INTRO`（0x0A）同值不同義（它是曲數，不是曲號），另訂：

```c
enum town_debug_bgm {
    TOWN_DEBUG_BGM_TRACK_COUNT = 10  /* the town menu debug key G cycles FDMUS.DAT tracks 0..9 */
};
```

**10. 保留字面的一筆。** fd2_chapter_transition_menu 的開場選單動畫 tick 門檻：0x2CDDD `SUB EDX,EAX`（目前 tick − 基準 tick，兩者 0x2CDD7、0x2CDDA 以 `MOVSX` 有號擴展），0x2CDE1 `CMP EDX,0x4`／0x2CDE4 JGE 推進一格，0x2CDE6 `TEST EDX,EDX`／0x2CDE8 JGE 不足 4 而不為負時繼續輪詢。與 rest_dialog_dialog 對 fd2_text_dialog_typewriter_loop 步進門檻 2、rest_gfx_palette 對色盤動畫 tick 門檻的處理相同：只出現在這一個比較，運算式已說明意義，保留字面。src/ 寫成 `> 3`（與 `>= 4` 編出同一個 `CMP EDX,0x4`／JGE），不改。

## 型別、長度、邊界與依據

- 所有新增的 enum 都沒有負值成員，9.5a 把它們的常數當無號。用在有號比較的地方加轉型（`src_conventions.md`「enum 常數用在有號比較時要轉型」）：
  - 0x13913 `CMP EAX,0x7`／JGE（有號）：`frame_iter < (int)(WALK_STEP_FRAME_COUNT + 1)`（`frame_iter` 是 uint8，提升為 int）。
  - 0x2D146／0x2D14D JG 與 0x2D158／0x2D15F JLE（有號）：`(int)data_fd2_shared_menu_party_member_count > (int)RECRUIT_PARTY_THRESHOLD` 與 `> (int)RECRUIT_PARTY_THRESHOLD_CH28`。
  - 0x13820 `MOVZX EDX,[ESP+0x4c]`（step_iter）、0x13825 `MOVZX EAX,[ESP+0x54]`（0x136C7 寫回的低 7 位元）、0x1382A `CMP EDX,EAX`／0x1382C JL（有號）：`step_iter < (int)(walk_count_or_flags & CUTSCENE_GROUP_FRAMES_MASK)`。uint8 與無號 enum 常數做 `&` 的結果是 unsigned int，不轉型時 step_iter 提升成 int 後與它做無號比較，條件跳躍會變成 JB；值域非負不能保證 codegen 不變，所以必須轉型。
- 不需要轉型的：
  - 相等比較：`dir == FACING_DOWN`／`FACING_LEFT`／`FACING_RIGHT`（uint8，0x13981 TEST、0x13937、0x13940），`debug_bgm_idx == TOWN_DEBUG_BGM_TRACK_COUNT`（uint8，0x2CE5B），`== DIALOG_PROMPT_CANCELLED`、`!= DIALOG_PROMPT_CANCELLED`（有號 int 與有號 enum）。
  - 位元運算後與 0 的相等比較：`(walk_count_or_flags & CUTSCENE_GROUP_NO_WALK) == 0`（0x136BC TEST／0x136C1 JZ）、`(walk_count_or_flags & CUTSCENE_GROUP_FRAMES_MASK) == 0`（0x136C7 AND 後的零判斷），相等比較不受號性影響。
  - 位址與指標運算：`script_ptr + CUTSCENE_SCRIPT_HEADER_SIZE`、`pPair += CUTSCENE_GROUP_HEADER_SIZE`、`pPair += CUTSCENE_PAIR_SIZE`，`saved_buf - CUTSCENE_LIFT_ROWS * WORK_AREA_PITCH`（int 減無號常數 0x1560，結果轉成 `uint8 *`，位元與原本相同，0x13730 `LEA EBX,[EDI-0x1560]`）。
  - 姿勢座標：`(int)(table[table_off] - SCREEN_HEIGHT / 2)` 先以無號相減再整體轉 `(int)`，之後 `* iVar2 / 10` 仍是有號 IMUL／IDIV（0x2D1F5、0x2D1FD）；`* SCALED_BLIT_FP_PIXEL` 與 `+ (SCREEN_HEIGHT / 2) * SCALED_BLIT_FP_PIXEL` 在有號除法之後，無號乘 0x80 與加 0x3200 的位元與原本相同（0x2D1FF SHL、0x2D202 ADD），最後整體轉 `(uint32)`；x 同（0x2D21F、0x2D222）。`(uint32)(SCALED_BLIT_FP_PIXEL - iVar2 * 9)` 位元同原本（0x2D1D2-0x2D1D7）。
- 儲存註明：本單位沒有以新 enum 取值的欄位、全域、參數或回傳值，不加 `/* enum */` 註明；Ghidra 的新 enum 由 ghidra_apply.py 依 header 以放得下的最小大小建立在 /fd2/field、/fd2/ui_menu（`enum scaled_blit_fixed_point` 是 HEAD 已有的，不新建）。
- 邊界：腳本的群組數、對數都是 uint8，對數上限 32（框架上兩個 32 byte 陣列，第 1 階段紀錄 S:0001369d:W 指出寫入前不檢查）；步行模式走格次數 0～0x7F；行走相位 1～6；轉向停留 1～0x7F 格。招募門檻比較的人數是 int32。姿勢縮放 i = 1～10，步長 0x77～0x26。除錯曲號 0～9。
- 本單位沒有 src/ 全域、沒有 Ghidra 資料項目，「## 全域型別」一節省略。FD2.EXE 預期逐 byte 不變：全部改動都是把字面值換成同值的常數或常數運算式，比較的號性以轉型保持。

## 後續事項

followups.tsv 沒有任何一則。已 commit 的設計紀錄的「## 交出的事項」中與本單位有關的事項逐項核對如下：

1. rest_dialog_dialog（7d880b94，編排者轉交；「## 交出的事項」第 7 項列出 `src/field/chtrans.c` 第 427、507 行的 fd2_text_dialog_typewriter_loop 回傳值比較）：成立。本單位讀了 asm：0x2CC71-0x2CC76 呼叫後存入 EBX，0x2CC8C `CMP EBX,-0x1`／0x2CC8F JZ；0x2D118-0x2D11D 存入 EBX，0x2D12F `CMP EBX,-0x1`／0x2D132 JZ。比較的是該函式的取消結果 −1（0x19DC1），寫 `DIALOG_PROMPT_CANCELLED`（設計第 6 項；src/ 的比較在 HEAD 第 431、512 行，第 427、507 行是取回傳值的那一行）。本單位沒有與 1 的比較。依據：0002cc71, 0002cc76, 0002cc8c, 0002cc8f, 0002d118, 0002d11d, 0002d12f, 0002d132, 00019dc1
2. object2_00053a81（「## 決定」與「## 個別決定」把 I:0002d146:1、I:0002d158:1 退回本單位，理由是「進入招募畫面的人數門檻，遊戲規則」）：成立，兩筆認領，寫 `RECRUIT_PARTY_THRESHOLD`、`RECRUIT_PARTY_THRESHOLD_CH28`（設計第 7 項）；同一段的章節分界 I:0002d13d:1、I:0002d14f:1 已由該單位寫成 `CH28`，與本單位的成員名一致。依據：0002d13d, 0002d146, 0002d14d, 0002d14f, 0002d158, 0002d15f, 000318be, 000318d7, 000318e0, 00031a68
3. object2_00053a49（77960e6f；「## 交出的事項」第 4 項「給持有下列紀錄的單位」：`src/field/chtrans.c` 的 `saved_buf - 0x1560` = `12 * WORK_AREA_PITCH`，0x13730、0x13736、0x13753）：這是交給本單位候選 D:00013730:1 的事項。本單位讀了 asm：0x1370B `MOV EDI,[0x53A49]` 存下工作區指標原值，0x13730 `LEA EBX,[EDI+0xffffeaa0]`（−0x1560）、0x13736 把 EBX 寫回 0x53A49，0x1374B 呼叫 fd2_paint_char_sprite_at_world_pos（以 0x53A49 為繪製基底），0x13753 寫回 EDI 還原。0x1560 = 12 × 0x1C8，成立；改用 `CUTSCENE_LIFT_ROWS * WORK_AREA_PITCH` 表示往上 12 列（設計第 3 項、個別決定 D:00013730:1）。該單位寫的「12 列的拆法只有算術依據」：本單位以 0x13736 寫入的是繪製基底、角色畫在基底往上 0x1560 byte 處，確定它是 12 條工作區像素列；12 這個列數本身沒有由其他常數算出的證據，所以另立 `CUTSCENE_LIFT_ROWS`。該單位對本檔第 113、117-118、125 行的 `(uint8 *)` 轉型與改名已在 HEAD 套用，本單位第 118 行的替換只換 `0x1560`，不與它重疊。依據：0001370b, 00013730, 00013736, 0001374b, 00013753
4. base_work_area_geometry（已 commit；「## 交出的事項」「含有本單位常數的合成值由持有該紀錄的單位以本單位的名稱表示」：0x1560 = `12 * WORK_AREA_PITCH`（D:00013730:1））：同一筆 D:00013730:1，成立。依上一則的 asm（0x13730 `LEA EBX,[EDI+0xffffeaa0]`），沿用該單位的 `WORK_AREA_PITCH`（0x1C8），列數用本單位的 `CUTSCENE_LIFT_ROWS`，寫成 `CUTSCENE_LIFT_ROWS * WORK_AREA_PITCH`。依據：00013730, 00013736, 00013753
5. 其他已 commit 紀錄中與本檔有關的套用（consts_bgm_track、params_audio_audio、param_fd2_display_dialog_scene_1/2、param_fd2_load_dat_resource、param_fd2_play_sfx_with_handle、object2_00053a4d、object2_00053f42 等）都是對本檔其他行的改寫，HEAD 已套用，不是交給本單位的事項；本單位的套用以 HEAD 的文字定位，不與它們重疊。依據：0002d0ba, 0002d105, 0002d202
6. rest_gfx_blittile（bbdfaa28，已審核通過；設計第 2 項、「## 套用」第 4 項、「## 交出的事項」甲案）與 rest_ui_menu_chintro（409fd934；後續事項第 6 項、「## 交出的事項」）：同值同義的 0x80 改用 `SCALED_BLIT_FP_PIXEL`，成立，依編排者定案照做。本單位讀了 asm：0x2D1D2 `MOV EAX,0x80`／0x2D1D7 `SUB EAX,ECX` 是傳給 0x2D228 `CALL 0x2FB9F` 的步長，0x2D1FF／0x2D21F `SHL EAX,0x7` 後 0x2D202 `ADD EAX,0x3200`、0x2D222 `ADD EAX,0x5000`；callee 0x2FC19-0x2FC23、0x2FC67-0x2FC73 以有號除以 0x80 取回來源像素，與 gfx.h 的「one source pixel」同義。該 enum 已在 HEAD 的 gfx.h（第 399 行），本單位不再新增 enum（設計第 8 項）。依據：0002d1d2, 0002d1d7, 0002d1ff, 0002d202, 0002d21f, 0002d222, 0002d228, 0002fc19-0002fc23, 0002fc67-0002fc73
7. rest_ui_menu_chintro（409fd934）後續事項第 7 項與「## 交出的事項」：招募門檻與必選人數的關係，該單位指出 fd2_run_recruitment_or_branch_screen（0x318AD，本單位 fd2_chapter_transition_menu 在 0x2CCD6 呼叫它）在 src/ui_menu/promote.c，屬於 rest_ui_menu_promote。成立；該單位已讀 asm 回覆（下一則），本單位不再交出。依據：000318ad, 000318be, 000318e0
8. rest_ui_menu_promote（尚未 commit；「## 交出的事項」給本單位：門檻與必選人數差 1 的那一位是名冊第 0 人，`RECRUIT_PARTY_THRESHOLD` 可引用它或寫成 `RECRUIT_SELECT_COUNT + 1`）：本單位讀了 asm，成立。0x320E4-0x320EB fd2_count_selected_chars 的迴圈上限是 `[0x53BFB] − 1`，只掃選取狀態第 0 到人數 − 2 格；0x3210E `MOV ESI,0x1` 讓 fd2_reorder_party_by_selection 從名冊第 1 筆開始寫；0x3214D-0x32170 以 `(EBX+1) × 0x50` 取暫存名冊的來源，選取狀態第 i 格就是名冊第 i+1 人，名冊第 0 筆不被覆寫。所以門檻 = 必選人數 + 1，多的是名冊第 0 人；兩組門檻 0x10 = 0x0F + 1、0x14 = 0x13 + 1，章節分界相同（0x2D13D `CMP [0x53C03],0x1b`／JGE 與 0x318D7 `CMP [0x53C03],0x1a`／JLE）。設計第 7 項把成員寫成 `RECRUIT_SELECT_COUNT + 1`、`RECRUIT_SELECT_COUNT_CH28 + 1`，並在 enum 註解寫明名冊第 0 人；給 rest_ui_menu_promote 的交出事項已刪除。該單位改的是 `enum recruit_select_count` 前的註解第 77 行，本單位插在 `/* ---- globals ---- */` 之前，兩者不重疊、順序無關。依據：000320e4-000320eb, 0003210e, 0003214d-00032170, 0002d13d, 0002d146, 0002d158, 000318d7
9. rest_life_main（尚未 commit 的紀錄，「## 交出的事項」給本單位：fd2_chapter_transition_menu 回傳值 0／非 0 可與 life.h 的 `enum main_menu_result`／`play_loop_result` 對照）：本單位讀了 asm。回傳 1 是 0x2CF65 `MOV EAX,0x1`（0x2CF34 呼叫 fd2_chapter_transition_with_intro 回傳非 0、0x2CF58 城鎮游標不等於 2 時），回傳 0 是 0x2CCFD `XOR EAX,EAX`（戰鬥章節的招募／分歧畫面結束後，或游標為 2 時 0x2CF5F 跳來）。這兩個值都不是本單位的候選紀錄（records.tsv 沒有 0x2CF65；0 是 XOR），是 0／1 的旗標，呼叫端 main 只做零判斷；本單位不具名、不改 src/。要不要以 life.h 的列舉表示，屬於呼叫端的寫法，rest_life_main 已決定第 148、282 行的零判斷不動，不必再交出。依據：0002ccfd, 0002cf34, 0002cf58, 0002cf5f, 0002cf65

## 重大翻案

無

## 交出的事項

下列其他單位的位址，除了註明讀過 asm 的以外，都是本單位讀 callee 或呼叫端時看到的，寫法由各該單位讀 asm 後決定。

- 給編排者（共用定義的衝突，已依定案結案）：同值同義的 0x80 已依審核通過、已 commit 的 rest_gfx_blittile（bbdfaa28）定案為 gfx.h 的 `SCALED_BLIT_FP_PIXEL`，本單位改用它、不定義 `enum chapter_pose_fixed_point`（設計第 8 項）；rest_ui_menu_chintro（409fd934）已跟著改名並重看，套用後 src/ 中不會有 `CHAPTER_POSE_FP_ONE`。編排者不必再處理。依據：0002fc19-0002fc23, 0002fc4e, 0002fc67-0002fc73, 0002d1d2, 0002d1d7, 0002d202, 0002d222
- 給第 36 張（逐函式改寫）：`fd2_cutscene_event_trigger` 標頭第 20～28 行的 `walk_count_or_flags`／`bit7 = special mode`、`dir: 0 = south ...`、「sprite-refresh blit pass」可改用本單位的名稱與實際行為（位元 7 = `CUTSCENE_GROUP_NO_WALK`，低 7 位元為 0 時是把被點名的角色抬高 `CUTSCENE_LIFT_ROWS` 列重畫，方向值是 `enum facing`）；`fd2_chapter_transition_with_intro` 標頭第 479～481 行「*0x80, +screen_base」可改成 `SCALED_BLIT_FP_PIXEL` 與畫面中心。本單位不動函式標頭。依據：000136bc, 000136c7, 00013730, 0001389a, 0002d202, 0002d222

## 套用

src/ 的修改只新增 enum、把字面值換成同值的常數或常數運算式（加轉型）；FD2.EXE 預期逐 byte 不變，以關卡判定。前置單位：rest_gfx_blittile（`enum scaled_blit_fixed_point` 的 `SCALED_BLIT_FP_PIXEL`，已在 bbdfaa28 commit，HEAD 的 `src/include/gfx.h` 已有，所以不會 blocked）；其餘沿用的名稱（`DIALOG_PROMPT_CANCELLED`、`WALK_STEP_FRAME_COUNT`、`FACING_*`、`WORK_AREA_PITCH`、`SCREEN_WIDTH`、`SCREEN_HEIGHT`、`CH28`）在 HEAD 也已有。本單位不改 `src/include/gfx.h`。行號以 HEAD 為準，每一項都以寫出的原文定位；原文找不到（或處數與這裡寫的不同）就停下回報 blocked。函式標頭註解不動。

1. `src/include/field.h`：在 HEAD 中已有的 `/* ---- globals ---- */` 這一行之前插入下面這一段（段前段後各留一個空行；別的單位若已在同一行之前插入其他段落，插在那些段落與這一行之間即可）：

   ```c
   /* Byte stream of a cutscene script (fd2_get_cutscene_event_script), read by
    * fd2_cutscene_event_trigger: a group count byte, then per group a header of
    * a mode byte (enum cutscene_group_mode) and a pair count byte, followed by
    * that many pairs of a runtime_char index and a facing (enum facing). */
   enum cutscene_script_layout {
       CUTSCENE_SCRIPT_HEADER_SIZE = 1,  /* group count byte */
       CUTSCENE_GROUP_HEADER_SIZE  = 2,  /* mode byte, pair count byte */
       CUTSCENE_PAIR_SIZE          = 2   /* runtime_char index byte, facing byte */
   };

   /* Mode byte of a cutscene script group. Bit 7 clear: the whole byte is the
    * number of tiles the chars of the group walk. Bit 7 set: no walking; the
    * low 7 bits are 0 for one redraw with the chars lifted and turned, or else
    * the number of frames to hold after turning them. */
   enum cutscene_group_mode {
       CUTSCENE_GROUP_NO_WALK     = 0x80,  /* bit 7 set: no walking; the low bits pick lift (0) or face and hold */
       CUTSCENE_GROUP_FRAMES_MASK = 0x7F   /* low 7 bits: frames to hold after turning (0 = lifted redraw) */
   };

   /* Lifted redraw of fd2_cutscene_event_trigger: the chars of the group are
    * painted this many rows higher in the work area. */
   enum cutscene_lift {
       CUTSCENE_LIFT_ROWS = 12  /* rows the named chars are painted higher in the lifted redraw */
   };

   /* Debug key G of the town menu (fd2_chapter_transition_menu) plays the next
    * FDMUS.DAT track, wrapping after this many. */
   enum town_debug_bgm {
       TOWN_DEBUG_BGM_TRACK_COUNT = 10  /* the town menu debug key G cycles FDMUS.DAT tracks 0..9 */
   };
   ```

2. `src/include/ui_menu.h`：在 HEAD 中已有的 `/* ---- globals ---- */` 這一行之前插入下面這一段（段前段後各留一個空行；同上，與別的單位插在同一行之前的段落順序無關）：

   ```c
   /* Party size above which fd2_chapter_transition_with_intro sends the party
    * through the recruitment screen (fd2_run_recruitment_or_branch_screen)
    * before the battle; a party of at most this many skips it. The extra one
    * over the pick count is roster entry 0, which is not on the grid and
    * always stays in the party (fd2_reorder_party_by_selection). */
   enum recruit_party_threshold {
       RECRUIT_PARTY_THRESHOLD      = RECRUIT_SELECT_COUNT + 1,      /* 16: up to CH27 */
       RECRUIT_PARTY_THRESHOLD_CH28 = RECRUIT_SELECT_COUNT_CH28 + 1  /* 20: from CH28 on */
   };
   ```

   `RECRUIT_SELECT_COUNT`、`RECRUIT_SELECT_COUNT_CH28` 是 HEAD 中已在這一行之前定義的 `enum recruit_select_count` 成員；找不到這兩個名稱（或值不是 0x0F、0x13）就停下回報 blocked。

3. `src/field/chtrans.c` fd2_cutscene_event_trigger：
   - 第 50 行 `    pPair = script_ptr + 1;` → `    pPair = script_ptr + CUTSCENE_SCRIPT_HEADER_SIZE;`（0x13692）。
   - 第 55 行 `        pPair += 2;`（8 個空白縮排）→ `        pPair += CUTSCENE_GROUP_HEADER_SIZE;`（0x13857）。
   - 第 60 行 `            pPair += 2;`（12 個空白縮排）→ `            pPair += CUTSCENE_PAIR_SIZE;`（0x136A7）。
   - 第 63 行 `        if ((walk_count_or_flags & 0x80) == 0) {` → `        if ((walk_count_or_flags & CUTSCENE_GROUP_NO_WALK) == 0) {`（0x136BC）。
   - 第 66 行 `                for (frame_iter = 1; frame_iter < 7; frame_iter++) {` → `                for (frame_iter = 1; frame_iter < (int)(WALK_STEP_FRAME_COUNT + 1); frame_iter++) {`（0x13913）。
   - 第 90 行 `                    if (dir == 0) {` → `                    if (dir == FACING_DOWN) {`（0x13981，沒有立即數紀錄）。
   - 第 92 行 `                    } else if (dir == 1) {` → `                    } else if (dir == FACING_LEFT) {`（0x13937）。
   - 第 94 行 `                    } else if (dir == 3) {` → `                    } else if (dir == FACING_RIGHT) {`（0x13940）。
   - 第 102 行 `        } else if ((walk_count_or_flags & 0x7F) == 0) {` → `        } else if ((walk_count_or_flags & CUTSCENE_GROUP_FRAMES_MASK) == 0) {`（0x136C7）。
   - 第 118 行 `                            (uint8 *)(saved_buf - 0x1560);` → `                            (uint8 *)(saved_buf - CUTSCENE_LIFT_ROWS * WORK_AREA_PITCH);`（0x13730）。
   - 第 139 行 `            for (step_iter = 0; step_iter < (walk_count_or_flags & 0x7F);` → `            for (step_iter = 0; step_iter < (int)(walk_count_or_flags & CUTSCENE_GROUP_FRAMES_MASK);`（0x13825，沒有立即數紀錄；0x1382A `CMP EDX,EAX`／0x1382C JL 是有號比較，要加 `(int)`，否則 uint8 與無號 enum 常數 `&` 的結果是 unsigned int，比較會變成 JB）。
4. `src/field/chtrans.c` fd2_chapter_transition_menu：
   - 第 379 行 `                if (debug_bgm_idx == 10) {` → `                if (debug_bgm_idx == TOWN_DEBUG_BGM_TRACK_COUNT) {`（0x2CE5B）。
   - 第 431 行 `        if (dialog_result != -1 && data_fd2_ui_menu_cursor_idx == DIALOG_CHOICE_YES) {` → `        if (dialog_result != DIALOG_PROMPT_CANCELLED && data_fd2_ui_menu_cursor_idx == DIALOG_CHOICE_YES) {`（0x2CC8C）。
   - 第 361 行（`> 3`）不動。
5. `src/field/chtrans.c` fd2_chapter_transition_with_intro：
   - 第 512 行 `        if (typewriter_result == -1 || data_fd2_ui_menu_cursor_idx != DIALOG_CHOICE_YES) {` → `        if (typewriter_result == DIALOG_PROMPT_CANCELLED || data_fd2_ui_menu_cursor_idx != DIALOG_CHOICE_YES) {`（0x2D12F）。
   - 第 517 行 `             && (int)data_fd2_shared_menu_party_member_count > 0x10)` → `             && (int)data_fd2_shared_menu_party_member_count > (int)RECRUIT_PARTY_THRESHOLD)`（0x2D146）。
   - 第 519 行 `                && (int)data_fd2_shared_menu_party_member_count > 0x14)) {` → `                && (int)data_fd2_shared_menu_party_member_count > (int)RECRUIT_PARTY_THRESHOLD_CH28)) {`（0x2D158）。
   - 第 541 行 `                                table_off] - 0x96) * iVar2 / 10) * 0x80` → `                                table_off] - 0x96) * iVar2 / 10) * SCALED_BLIT_FP_PIXEL`（0x2D21F；0x96 不動）。
   - 第 542 行 `                     + 0x5000),` → `                     + (SCREEN_WIDTH / 2) * SCALED_BLIT_FP_PIXEL),`（0x2D222）。
   - 第 544 行 `                                table_off] - 0x64) * iVar2 / 10) * 0x80` → `                                table_off] - SCREEN_HEIGHT / 2) * iVar2 / 10) * SCALED_BLIT_FP_PIXEL`（0x2D1F2、0x2D1FF）。
   - 第 545 行 `                     + 0x3200),` → `                     + (SCREEN_HEIGHT / 2) * SCALED_BLIT_FP_PIXEL),`（0x2D202）。
   - 第 547 行 `            (uint32)(0x80 - iVar2 * 9));` → `            (uint32)(SCALED_BLIT_FP_PIXEL - iVar2 * 9));`（0x2D1D2）。
6. tests/ 與其他 .c 沒有要改的地方（沒有改名；新常數只用在上列各行）。

### 手動

- 無（新增的 enum 由腳本依 header 建立；沒有全域、標籤、參數名、欄位或以 enum 註明的儲存位置的修改）。

## Ghidra 標籤

| 位址 | 標籤 | 處置 | src/ 寫法 | 依據 |
| --- | --- | --- | --- | --- |

## 決定

| 位置 | 值 | 筆數 | src/ 寫法 | 依據 | 說明 |
| --- | --- | --- | --- | --- | --- |
| ret:fd2_text_dialog_typewriter_loop | 0xffffffff | 2 | DIALOG_PROMPT_CANCELLED | 0002cc71, 0002cc76, 0002cc8c, 0002d118, 0002d11d, 0002d12f, 00019dc1 | fd2_text_dialog_typewriter_loop 的取消結果 −1，沿用 rest_dialog_dialog 的 enum dialog_prompt_result |
| expr:INT_MULT | 0x3200 | 1 | (SCREEN_HEIGHT / 2) * SCALED_BLIT_FP_PIXEL | 0002d1ff, 0002d202, 0002fbc3-0002fbcc | 畫面中心列（100）的定點座標，i = 0 時的來源中心 y |
| expr:INT_MULT | 0x5000 | 1 | (SCREEN_WIDTH / 2) * SCALED_BLIT_FP_PIXEL | 0002d21f, 0002d222, 0002fbb3-0002fbc1 | 畫面中心欄（160）的定點座標，i = 0 時的來源中心 x |
| expr:INT_SUB | 0x4 | 1 | 3 | 0002cddd-0002cde8 | 開場選單動畫的 tick 門檻，只在這一個比較出現，保留字面；src/ 寫成 `> 3`，與 `>= 4` 編出同一個 CMP 4／JGE |
| local:fd2_chapter_transition_menu:debug_bgm_idx | 0xa | 1 | TOWN_DEBUG_BGM_TRACK_COUNT | 0002ce52, 0002ce5b, 0002ce60, 0002ce6d | 除錯鍵 G 輪替的 FDMUS.DAT 曲數（曲號 0～9），與 BGM_TRACK_CHAPTER_INTRO 同值不同義 |
| local:fd2_chapter_transition_with_intro:iVar2 | 0x80 | 1 | SCALED_BLIT_FP_PIXEL | 0002d1cb-0002d1d9, 0002fc19-0002fc23, 0002fc4e | fd2_blit_scaled_chapter_pose 的 1:1 定點步長（一個來源像素），沿用 rest_gfx_blittile 在 gfx.h 定義的 enum scaled_blit_fixed_point |
| local:fd2_cutscene_event_trigger:frame_iter | 0x7 | 1 | WALK_STEP_FRAME_COUNT + 1 | 00013878, 0001389e-000138a2, 00013913, 00013916 | 行走相位 1～6 的上界（不含），有號比較，src/ 寫成 (int)(WALK_STEP_FRAME_COUNT + 1) |
| m:b:local:fd2_cutscene_event_trigger:step_ptr\|ret:fd2_get_cutscene_event_script+0x0 | 0x7f | 1 | CUTSCENE_GROUP_FRAMES_MASK | 000136c7, 000136d1, 000136d3, 00013825 | 群組模式 byte 的低 7 位元：0 是抬高重畫，否則是轉向後的停留畫格數 |
| m:b:local:fd2_cutscene_event_trigger:step_ptr\|ret:fd2_get_cutscene_event_script+0x0 | 0x80 | 1 | CUTSCENE_GROUP_NO_WALK | 000136bc, 000136c1, 0001386f | 群組模式 byte 的位元 7：成立時不走格 |
| m:g:data_fd2_chapter_intro_portrait_pose_x_column_table[] | 0x96 | 1 | 0x96 | 0002d208-0002d222 | 姿勢 x 的基準 150（畫面中心欄減 10），那 10 像素的意義 asm 沒有證據，保留字面 |
| m:g:data_fd2_chapter_intro_portrait_pose_y_row_table[] | 0x64 | 1 | SCREEN_HEIGHT / 2 | 0002d1eb-0002d202 | 姿勢 y 的基準：畫面中心列，i = 10 時來源中心正好是表值 |
| m:g:data_fd2_shared_menu_party_member_count | 0x10 | 1 | RECRUIT_PARTY_THRESHOLD | 0002d13d, 0002d146, 0002d14d, 000320e4-000320eb, 0003210e, 0003214d-00032170 | CH27 以前隊伍有號大於 16 人（必選 15 人加名冊第 0 人）時進招募畫面；src/ 寫成 (int)RECRUIT_PARTY_THRESHOLD |
| m:g:data_fd2_shared_menu_party_member_count | 0x14 | 1 | RECRUIT_PARTY_THRESHOLD_CH28 | 0002d14f, 0002d158, 0002d15f, 000320e4-000320eb, 0003210e, 0003214d-00032170 | CH28 起隊伍有號大於 20 人（必選 19 人加名冊第 0 人）時進招募畫面；src/ 寫成 (int)RECRUIT_PARTY_THRESHOLD_CH28 |
| m:stack[] | 0x1 | 1 | FACING_LEFT | 0001389a, 0001397d-00013983, 00013937, 0001393c | 方向陣列的元素是面向值；1 時 x 減 1 |
| m:stack[] | 0x3 | 1 | FACING_RIGHT | 0001389a, 00013940, 00013945 | 方向陣列的元素是面向值；3 時 x 加 1 |
| ret:fd2_get_cutscene_event_script | 0x2 | 1 | CUTSCENE_GROUP_HEADER_SIZE | 00013844, 0001384b, 00013857 | 群組標頭（模式 byte、對數）的長度 |

## 個別決定

| key | src/ 寫法 | 說明 |
| --- | --- | --- |
| D:00013692:1 | CUTSCENE_SCRIPT_HEADER_SIZE | 0x13692 LEA EBP,[EAX+0x1]：越過腳本開頭的群組數 byte（0x13687 讀它） |
| D:00013730:1 | CUTSCENE_LIFT_ROWS * WORK_AREA_PITCH | 0x13730 LEA EBX,[EDI-0x1560]：抬高重畫時被點名的角色往上畫 12 列（12 × 0x1C8），0x13736 寫回工作區指標、0x13753 還原；處理 object2_00053a49 與 base_work_area_geometry 交來的事項 |
| I:000136a7:1 | CUTSCENE_PAIR_SIZE | 0x136A7 ADD EBP,0x2：讀過一對的角色索引（0x1369A）與方向（0x136A1）後前進一對 |

## 紀錄對應

| key | src/ 寫法 | 說明 |
| --- | --- | --- |
| D:00013692:1 | CUTSCENE_SCRIPT_HEADER_SIZE | 0x13692 LEA EBP,[EAX+0x1]：越過腳本開頭的群組數 byte（0x13687 讀它） |
| I:000136a7:1 | CUTSCENE_PAIR_SIZE | 0x136A7 ADD EBP,0x2：讀過一對的角色索引（0x1369A）與方向（0x136A1）後前進一對 |
| I:000136bc:1 | CUTSCENE_GROUP_NO_WALK | 群組模式 byte 的位元 7：成立時不走格 |
| I:000136c7:1 | CUTSCENE_GROUP_FRAMES_MASK | 群組模式 byte 的低 7 位元：0 是抬高重畫，否則是轉向後的停留畫格數 |
| D:00013730:1 | CUTSCENE_LIFT_ROWS * WORK_AREA_PITCH | 0x13730 LEA EBX,[EDI-0x1560]：抬高重畫時被點名的角色往上畫 12 列（12 × 0x1C8），0x13736 寫回工作區指標、0x13753 還原；處理 object2_00053a49 與 base_work_area_geometry 交來的事項 |
| I:00013857:1 | CUTSCENE_GROUP_HEADER_SIZE | 群組標頭（模式 byte、對數）的長度 |
| I:00013913:1 | WALK_STEP_FRAME_COUNT + 1 | 行走相位 1～6 的上界（不含），有號比較，src/ 寫成 (int)(WALK_STEP_FRAME_COUNT + 1) |
| I:00013937:1 | FACING_LEFT | 方向陣列的元素是面向值；1 時 x 減 1 |
| I:00013940:1 | FACING_RIGHT | 方向陣列的元素是面向值；3 時 x 加 1 |
| I:0002cc8c:1 | DIALOG_PROMPT_CANCELLED | fd2_text_dialog_typewriter_loop 的取消結果 −1，沿用 rest_dialog_dialog 的 enum dialog_prompt_result |
| I:0002cde1:1 | 3 | 開場選單動畫的 tick 門檻，只在這一個比較出現，保留字面；src/ 寫成 `> 3`，與 `>= 4` 編出同一個 CMP 4／JGE |
| I:0002ce5b:1 | TOWN_DEBUG_BGM_TRACK_COUNT | 除錯鍵 G 輪替的 FDMUS.DAT 曲數（曲號 0～9），與 BGM_TRACK_CHAPTER_INTRO 同值不同義 |
| I:0002d12f:1 | DIALOG_PROMPT_CANCELLED | fd2_text_dialog_typewriter_loop 的取消結果 −1，沿用 rest_dialog_dialog 的 enum dialog_prompt_result |
| I:0002d146:1 | RECRUIT_PARTY_THRESHOLD | CH27 以前隊伍有號大於 16 人（必選 15 人加名冊第 0 人）時進招募畫面；src/ 寫成 (int)RECRUIT_PARTY_THRESHOLD |
| I:0002d158:1 | RECRUIT_PARTY_THRESHOLD_CH28 | CH28 起隊伍有號大於 20 人（必選 19 人加名冊第 0 人）時進招募畫面；src/ 寫成 (int)RECRUIT_PARTY_THRESHOLD_CH28 |
| I:0002d1d2:1 | SCALED_BLIT_FP_PIXEL | fd2_blit_scaled_chapter_pose 的 1:1 定點步長（一個來源像素），沿用 rest_gfx_blittile 在 gfx.h 定義的 enum scaled_blit_fixed_point |
| I:0002d1f2:1 | SCREEN_HEIGHT / 2 | 姿勢 y 的基準：畫面中心列，i = 10 時來源中心正好是表值 |
| I:0002d202:1 | (SCREEN_HEIGHT / 2) * SCALED_BLIT_FP_PIXEL | 畫面中心列（100）的定點座標，i = 0 時的來源中心 y |
| I:0002d20f:1 | 0x96 | 姿勢 x 的基準 150（畫面中心欄減 10），那 10 像素的意義 asm 沒有證據，保留字面 |
| I:0002d222:1 | (SCREEN_WIDTH / 2) * SCALED_BLIT_FP_PIXEL | 畫面中心欄（160）的定點座標，i = 0 時的來源中心 x |
