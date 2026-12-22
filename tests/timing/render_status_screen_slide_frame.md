# 狀態畫面滑動一格的逐次呼叫計數

`fd2_render_status_screen_slide_frame(frame_idx, 工作緩衝區, 面板來源, 背景快照)`（`src/anim/aniwalk.c`，原版 0x18409）合成狀態畫面三個面板滑動中的一格並複製到 VGA，是時序敏感的一般 C 函式：8 個呼叫點都在逐畫格的迴圈內（例如 0x17D05、0x17EBD、0x1B981），格與格之間沒有等待。

從 CH01 待命計時快照直接呼叫，三個緩衝區是三塊測試緩衝區。函式與它的 callee 不讀任何全域，起始快照不影響路徑。畫格索引走遍呼叫者會傳的全部 12 個值 0～0xB（0x17EA3 起遞減、0x1C0D9 起遞增）：左上面板在畫格 6 起改走滑出的路徑（0x1842F）；右上面板在 0～2 停住、3～8 滑出、9 起不畫（0x1845A、0x1845F、0x1847B）；下方面板在 0～5 才畫（0x1848F）。

沒有不執行的函式：三個面板函式 `fd2_paint_status_panel_layer_left`、`fd2_paint_status_panel_layer_right`、`fd2_slide_panel_up_partial_step` 與 `memmove` 照常執行並計入。

指紋：

| 函式 | 指紋 | 理由 |
| --- | --- | --- |
| `fd2_render_status_screen_slide_frame` | `frame_idx` 的值；三個緩衝區換成與佈局無關的位址 | 路徑與三個面板的位移（因而複製的列數與每列長度）只由畫格索引決定；`memmove` 依來源與目的的先後與重疊選擇複製方向（0x373D2-0x373DD），兩邊的測試緩衝區在同一個位址；像素內容不影響指令數 |

```timing
snapshots idle 1
call fd2_render_status_screen_slide_frame 0 buf1 buf2 buf3
call fd2_render_status_screen_slide_frame 1 buf1 buf2 buf3
call fd2_render_status_screen_slide_frame 2 buf1 buf2 buf3
call fd2_render_status_screen_slide_frame 3 buf1 buf2 buf3
call fd2_render_status_screen_slide_frame 4 buf1 buf2 buf3
call fd2_render_status_screen_slide_frame 5 buf1 buf2 buf3
call fd2_render_status_screen_slide_frame 6 buf1 buf2 buf3
call fd2_render_status_screen_slide_frame 7 buf1 buf2 buf3
call fd2_render_status_screen_slide_frame 8 buf1 buf2 buf3
call fd2_render_status_screen_slide_frame 9 buf1 buf2 buf3
call fd2_render_status_screen_slide_frame 10 buf1 buf2 buf3
call fd2_render_status_screen_slide_frame 11 buf1 buf2 buf3
track fd2_render_status_screen_slide_frame arg0:v arg1:a arg2:a arg3:a
```

結果：兩邊各 12 次呼叫、12 種共同指紋，計數全部相等。
