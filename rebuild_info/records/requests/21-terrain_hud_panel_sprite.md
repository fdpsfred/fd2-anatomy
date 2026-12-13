# 21：enum ui_sprite 新增地形資訊面板底圖成員 UI_SPRITE_TERRAIN_HUD_PANEL（0x82）

## 提議寫法

`src/include/gfx.h` 的 `enum ui_sprite` 在 `UI_SPRITE_DIGITS_YELLOW = 0x77` 與 `UI_SPRITE_SIGN_PLUS = 0x83` 之間新增：

```c
UI_SPRITE_TERRAIN_HUD_PANEL         = 0x82, /* backdrop of the terrain info panel (fd2_render_terrain_info_hud_panel) */
```

改寫後的 src/gfx/rndstat.c 中 `fd2_render_terrain_info_hud_panel` 的 `data_fd2_ui_anim_sprite_sheet_ptr + 6 + 0x82 * 4` 改寫成 `data_fd2_ui_anim_sprite_sheet_ptr + 6 + UI_SPRITE_TERRAIN_HUD_PANEL * 4`，機器碼不變。

## 理由與 asm 位址（提出者）

- `fd2_render_terrain_info_hud_panel` 在 0x1AD72 `MOV EAX,[0x53A81]`（`data_fd2_ui_anim_sprite_sheet_ptr`）之後，0x1AD77 `ADD EAX,[EAX+0x20E]`。0x20E = 6 + 0x82 × 4，是 UI 精靈表位移表的第 0x82 項。取得的圖像位址在 0x1AD85 `PUSH EAX` 成為 `fd2_rle_blit_sprite`（0x1AD86）的第 1 個參數，畫在面板左上角 (0, 0)，是地形資訊面板的底圖。
- 同一張位移表的 0x83、0x84 已命名為 `UI_SPRITE_SIGN_PLUS`、`UI_SPRITE_SIGN_MINUS`（`fd2_render_signed_modifier_with_icon` 在 0x1AEDD-0x1AEE5 以 `[表+EAX*4+6]` 讀取）。0x82 是 0x77 與 0x83 之間唯一沒有命名、但程式有使用的索引（0x81 是黃色數字組的「???」）。
- 第 1 階段後續事項第 53 則點出兩處寫法不一致；`rebuild_info/records/data/consts_ui_sprite_index.md` 的「交出的事項」寫明 +0x20E（0x82）要命名時加進這個 enum。

## 相關的 key

- M:0001ad77:R：`classify/fd2_render_terrain_info_hud_panel.tsv` 歸類為 `array_elem`，target「第 0x82 項」，認領它的資料物件紀錄是 `object2_00053a81`。歸類不必改成 `named_const`。

## 提出者

單位 fd2_render_terrain_info_hud_panel 的改寫者（第 36 張）。

## 狀態

通過。審核者：詞彙補充請求審核 agent（Ghidra 對齊佇列）。

## 審核結果

審核者獨立讀了 asm，並以真實遊戲檔解出 0x81～0x84 四個精靈。

- 全程式只有 0x1AD77 一條指令的運算元是 `[...+0x20e]`（`search_instructions`），在本函式。前後指令：0x1AD64-0x1AD6C 算出面板左上角 EBP = buf + stride × 0x9D + [0x51A0C]；0x1AD72 `MOV EAX,[0x53A81]`、0x1AD77 `ADD EAX,[EAX+0x20E]`：表的基底加上位移表第 (0x20E − 6) / 4 = 0x82 項；0x1AD7D-0x1AD85 依序推入 −1（`RLE_PALETTE_OP_PASSTHROUGH`）、EDI（stride）、EBP（面板左上角）、0、0、EAX，0x1AD86 呼叫 0x4E63D（`fd2_rle_blit_sprite`），0x1AD8B `ADD ESP,0x18`。所以第 0x82 項是畫在面板左上角 (0, 0) 的精靈，索引屬於 `enum ui_sprite` 的定義域（FDOTHER.DAT[5]，`data_fd2_ui_anim_sprite_sheet_ptr`）。
- 以 `tools/decoders/dat_header_parser.py` 讀 `fd2_game_files/FDOTHER.DAT` 第 5 項、`rle_decoder.py` 的 `rle_decode_sized` 解出：0x81 是 17×8、0x82 是 69×34（2346 個不透明像素）、0x83 是 6×7、0x84 是 6×5。0x82 的大小涵蓋面板上其他的內容：+stride×5+6 的 24×24 地形圖示（到第 29 行、第 30 列）、+stride×8+0x2B 與 +stride×0x13+0x2B 的地形修正值（符號 6 寬加 8 像素後兩位數字）、+stride×0x15+9 的 HP 三位數字，都在 69×34 之內；面板左上角的兩個位置 1 與 0xF2（`TERRAIN_HUD_PANEL_X_LEFT`／`_RIGHT`）加上寬 69 都在 320 之內。所以 0x82 確實是地形資訊面板的底圖。
- 名稱：與同一 enum 以畫面用途命名的底圖（`UI_SPRITE_OVERVIEW_CONDITIONS`、`UI_SPRITE_RECRUIT_LEFT_PANEL`）一致，`TERRAIN_HUD` 與 gfx.h 中這個面板的位置常數 `TERRAIN_HUD_PANEL_X_LEFT` 等相同。新名稱在 src/、Ghidra 中都還沒出現。值 0x82 在現有值域 0～0x89 之內，Ghidra 的 enum 大小維持 1 byte。
- 逐筆歸類 M:0001ad77:R 維持 `array_elem`（類別不必被認領的紀錄，被認領時寫法是它引用的名稱），不改成 `named_const`；`object2_00053a81` 不必改。

套用：

- 審核者在主線做完的：`src/include/gfx.h` 的 `enum ui_sprite` 新增 `UI_SPRITE_TERRAIN_HUD_PANEL`（0x82）；Ghidra 的 `/fd2/gfx/ui_sprite` 新增同名同值的成員並匯出快照。建置零警告，`eqcheck.py` 與 `hash_check.py` 顯示 FD2.EXE 與 baseline 逐 byte 相同，baseline 不必更新；`rollcall.py --overlap --transcribed` 與 `data_rollcall.py --complete` 都是 failures 0；Ghidra 沒有 error bookmark，快照只有 `data_types.txt` 的 `ui_sprite` 多一個成員。沒有改名，`rename.py` 沒有執行。
- 由單位 fd2_render_terrain_info_hud_panel 在改寫中做的：src/gfx/rndstat.c 的位移表取用改成 `data_fd2_ui_anim_sprite_sheet_ptr + 6 + UI_SPRITE_TERRAIN_HUD_PANEL * 4`，函式標頭註解中「sheet + 0x20E」的說法跟著改。

## 意義被推翻而受影響的函式

無。只是替原本以字面值取用的索引新增名稱，意義沒有變。
