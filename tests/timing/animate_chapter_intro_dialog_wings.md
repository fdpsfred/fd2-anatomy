# 城鎮商店對話框四角收起與打開的逐次呼叫計數

從補拍快照 `snap/town_shop_menu.md`（CH02 城鎮武器店，四向選單開著，遊戲在 `fd2_chapter_intro_menu_input_loop` 等鍵）先後呼叫 `fd2_animate_chapter_intro_dialog_wings(1)` 與 `(0)`（`src/anim/aniui.c`）。參數 1 是選單選定後 `fd2_run_chapter_intro_menu_main` 的下一步，把四角收起：`fd2_chapter_intro_menu_input_loop` 在 0x2E4C5 返回後，不論選了什麼都執行 0x2E4DC 的 `PUSH 0x1`、`CALL 0x2D669`。參數 0 是原版進選單迴圈之前的呼叫（0x2E4BB 的 `PUSH 0x0`、`CALL 0x2D669`），走另一條除數路徑（0x2D75F-0x2D76A），結束時不拷回畫面；它畫的底圖取自目前畫面，畫面內容不影響執行的指令，所以接在收起之後呼叫。

函式把目前畫面存進一塊新配置的緩衝區、畫上對話框帶，然後 4 格依參數決定四角往外或往內的位移，從選單圖集（`data_fd2_ui_menu_screen_sprite_atlas_buf_ptr`）畫四角、整塊拷到畫面；收起時最後再把存下的畫面拷回。函式中沒有等待 BIOS tick 的呼叫，所以不需要 `marker`。

| 函式 | 指紋 | 理由 |
| --- | --- | --- |
| `fd2_animate_chapter_intro_dialog_wings(open_or_close)` | 參數值 | 參數決定每格四角位移的除數與最後是否拷回畫面；其他輸入（圖集、畫面）兩邊快照相同 |

```timing
snapshot tests/timing/snap/town_shop_menu.md
call fd2_animate_chapter_intro_dialog_wings 1
call fd2_animate_chapter_intro_dialog_wings 0
track fd2_animate_chapter_intro_dialog_wings arg0:v
```
