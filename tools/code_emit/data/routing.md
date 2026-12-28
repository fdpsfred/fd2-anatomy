# 函式與原始檔的對照（歷史紀錄）

`routing.json` 記錄從 Ghidra 把函式寫成 `src/` 的 C 程式時，每個函式預定放進哪個 `.c` 檔。寫出的流程已經結束，這份對照只當歷史紀錄保留，不隨 `src/` 更新：`src/` 改名或搬移函式時不會回頭改它，所以有些名稱是舊名。

要知道現況時：

- 函式在哪個檔：在 `src/` 搜尋函式名。
- 每個資料夾有哪些檔、對應哪份說明文件：[`src_map.md`](../../../rebuild_info/src_map.md)。
- 某個 `.c` 檔的內容：該檔開頭的註解與各函式前的說明。

## `routing.json` 的欄位

鍵是函式在 Ghidra 的位址，寫成 8 位小寫十六進位，例如 `000115b6`。

| 欄位 | 內容 |
| --- | --- |
| `name` | 函式名稱，可能是舊名。要對到現在的函式時用位址，不要用名稱 |
| `target` | 相對於 `src/` 的檔案路徑；不寫成 C 函式的有兩種特別值，見下一節 |
| `phase` | 規劃時分批寫出的批次編號，1 到 7 |
| `done`、`reviewed` | 已寫出、已檢查；全部都是 `true` |
| `asm` | 流程早期用來標記已對照組合語言的欄位，後來沒有逐筆更新，不能拿來判斷有沒有核對過，也不表示函式是手寫組語 |
| `skip`、`skip_reason` | 不寫出的項目與理由，只有一部分不寫出的項目有 |
| `review_note` | 當時退回重新檢查的理由；有這一欄的項目後來都已檢查完 |

查一個位址：

```
python -c "import json; print(json.load(open('tools/code_emit/data/routing.json', encoding='utf-8'))['000115b6'])"
```

## 與 `src/` 現況的差異

除了改名，`target` 與 `src/` 不同的只有下列幾種：

| 項目 | 現況 |
| --- | --- |
| `target` 是 `<fragment:inline-epilogue>` 的 8 筆 | 編譯器合併出來的共用結尾，不是可以呼叫的函式，`src/` 沒有它們 |
| 0x21190、0x22BB7、0x35318、0x35C15 | 也是共用結尾，但 `target` 仍寫著原來的 `.c` 檔；`src/` 已經沒有這四個函式 |
| `target` 是 `<vendor:crt>` 的 1 筆（0x4CBCE `crt_fpu_state_noop`） | Watcom 程式庫的函式，由連結取得，`src/` 沒有它 |
| 0x2935B `fd2_blit_indexed_sprite` | `target` 是 `gfx/blitspr.c`，實際在 `src/anim/anicine.c`。與 `fd2_blit_indexed_sprite_rle` 放在同一個檔時，編譯器會合併兩者的結尾，每次呼叫多執行一條原版沒有的 `JMP` |

共用結尾的清單、結構與進入者見 [`watcom_abi.md`](../../../rebuild_info/equivalence/watcom_abi.md#shared-epilogue--out-of-line-tail--不可獨立宣告的-function)。

`crt/crt.c` 的四個 `crt_equivalent_*` 其實也是程式庫模組的內容，見 [`symbol_inventory.md`](../../../rebuild_info/crt/symbol_inventory.md#crt_equivalent_-具名清單)。

## 從名稱看不出來的位置

下列函式所在的檔案與名稱給人的印象不同：

| 函式 | 所在檔案 | 函式的作用 |
| --- | --- | --- |
| `fd2_apply_use_effect_dispatch`（0x20C6F） | `src/spell/spelleff.c` | 依道具的使用效果代碼分派；多數效果交給 `src/spell/` 的其他函式處理 |
| `fd2_flash_char_hit_sprite`（0x2A289） | `src/battle/battle.c` | 依單位的隊伍與章節決定畫面位置，再呼叫 `fd2_render_mini_char_status_panel` 畫出小型狀態面板；不是閃爍效果 |
| `fd2_compute_equipped_stats_with_item_preview`（0x2EFB7） | `src/ui_menu/status.c` | 計算換上某件道具後的四項數值，不畫圖；唯一的呼叫者 `fd2_render_party_roster_with_item_stat_preview` 在 `src/gfx/rndmenu.c` |
| `fd2_battle_reset_tile_transient_state`（0x4DBFC） | `src/save/save.c` | 清除戰場每一格的暫時標記，呼叫者大多是戰鬥與選單的程式；原版的位址緊接在存檔的校驗與加密函式之後 |
| `fd2_play_palette_fade_in`（0x1F525）、`fd2_play_palette_fade_to_black`（0x1F882） | `src/gfx/palette.c` | 逐步改寫 VGA 調色盤的淡入與淡出，不播放動畫 |
| `fd2_mark_tile_unit_adjacent`（0x146A7） | `src/battle/btl_aitg.c` | 在一格地圖上設定標記；唯一的呼叫者 `fd2_mark_unit_and_adjacent_tiles` 在同一個檔 |
| `fd2_show_dialog_page_3`（0x34906）、`fd2_spawn_group_1_and_show_dialog_page_1`（0x34BE7） | `src/field/chevt1.c` | 章節事件函式共用的尾段；事件函式以 `JMP` 或順序落入的方式進入 |
| `fd2_cinematic_place_spawn_group_with_white_flash`（0x35822） | `src/field/chevt2.c` | 移動畫面、放上一組單位並閃白；由章節事件函式與第 28、29 章的開場函式呼叫 |
