# 矩形複製的逐次呼叫計數

`fd2_blit_rectangle(dst, dst_pitch, src, src_pitch, row_bytes, row_count)`（`src/gfx/blitspr.c`，原版 0x11EB0）是時序敏感的一般 C 函式：戰場畫格合成的最後一步（`fd2_composite_battle_frame` 在 0x11D36 把工作區複製到戰場視窗）與法術、過場動畫每個畫格把整個畫面推到 VGA 都經過這裡，之後才等待 BIOS tick 或 `delay`，畫格長度含這次複製（`timing.py loops fd2_blit_rectangle` 列出 130 個畫格迴圈，其中 81 個直接呼叫）。

驅動：從 CH01 的待命計時快照直接呼叫。函式不讀任何全域，輸入只有 6 個堆疊參數，所以起始狀態只需要載入的程式；來源與目的都放在測試緩衝區。呼叫的形狀：

- 呼叫者實際傳的四種：戰場視窗（工作區列距 456 複製到畫面列距 320，每列 312 bytes、192 列，0x11D2C-0x11D36）、整個畫面從列距 640 的合成區推到畫面（每列 320 bytes、200 列）、畫面存回列距 640 的合成區、兩邊列距都是 320 的整個畫面。
- 列數 0 與 -1：0x11EE7 的 `JL` 是有號比較，兩者都不複製。
- 每列 0、1、2、3、5、7 bytes：`memmove` 的 `REP MOVSD` 與 `REP MOVSB` 次數隨長度的商與餘數改變。
- 來源與目的重疊：目的在來源之後 1 byte（`memmove` 倒著複製，每列 7 與 8 bytes）、目的在來源之前 1 byte（順向）、來源與目的相同（`memmove` 不複製）。

函式呼叫的 `memmove`（C 程式庫，原版 0x373C4）照常執行並計入，兩邊是同一份程式庫的程式碼。

指紋：

| 項目 | 取法 | 理由 |
| --- | --- | --- |
| `dst`、`src` | 位址記號 | 本函式沒有分支看它們（0x11ED2-0x11ED3 只推給 `memmove`，0x11EDC-0x11EDE 逐列加上列距）；`memmove` 依兩者的先後與是否重疊選路徑（0x373D2-0x373DD：相等時不複製，來源在前且 `src + n > dst` 時倒著複製，其餘順向），所以兩個位址都列入。測試緩衝區的記號是緩衝區編號加位移，兩邊相同 |
| `dst_pitch`、`src_pitch` | 值 | 每列加到目的與來源位址（0x11EDC、0x11EDE），沒有分支看它們；決定之後各列的兩個位址的相對位置 |
| `row_bytes` | 值 | `memmove` 的長度（0x11ECE）：順向是 `n / 4` 次 `MOVSD` 加 `n & 3` 次 `MOVSB`（0x37406-0x3740F），倒著是 `n / 2` 次 `MOVSW` 加 `n & 1` 次 `MOVSB`（0x373EE-0x373F7） |
| `row_count` | 值 | 本函式唯一的分支是列數迴圈（0x11EE3 的 `CMP EBX,[ESP+0x28]` 與 0x11EE7 的 `JL`） |

位址的對齊不列入也不需要另外安排：`memmove` 的兩條複製路徑都沒有看位址低位的分支。

函式中沒有等待 BIOS tick 的呼叫，所以不需要 `marker`。

```timing
snapshots idle 1
call fd2_blit_rectangle buf0 320 buf1 456 312 192
call fd2_blit_rectangle buf0 320 buf1 640 320 200
call fd2_blit_rectangle buf1 640 buf0 320 320 200
call fd2_blit_rectangle buf0 320 buf1 320 320 200
call fd2_blit_rectangle buf0 320 buf1 456 312 0
call fd2_blit_rectangle buf0 320 buf1 456 312 0xFFFFFFFF
call fd2_blit_rectangle buf0 320 buf1 456 0 3
call fd2_blit_rectangle buf0 320 buf1 456 1 3
call fd2_blit_rectangle buf0 320 buf1 456 2 3
call fd2_blit_rectangle buf0 320 buf1 456 3 3
call fd2_blit_rectangle buf0 320 buf1 456 5 3
call fd2_blit_rectangle buf0 320 buf1 456 7 3
call fd2_blit_rectangle buf0+1 320 buf0 320 7 4
call fd2_blit_rectangle buf0+1 320 buf0 320 8 4
call fd2_blit_rectangle buf0 320 buf0+1 320 7 4
call fd2_blit_rectangle buf0 320 buf0 320 7 4
track fd2_blit_rectangle arg0:a arg1:v arg2:a arg3:v arg4:v arg5:v
```

結果：兩邊各 16 次呼叫、16 種共同指紋，計數全部相等。戰場視窗一次 6749 條指令（含 `__CHK` 與 192 次 `memmove`）、字串重複 14976 次；整個畫面 7029 條、重複 16000 次，來源在目的之前時（畫面存回合成區）每列多走 0x373D8-0x373DD 的三條，共 7629 條；列數 0 與 -1 都是 29 條。
