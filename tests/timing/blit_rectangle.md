# 矩形複製的逐次呼叫計數

`fd2_blit_rectangle(dst, dst_pitch, src, src_pitch, row_bytes, row_count)`（`src/gfx/blitspr.c`，原版 0x11EB0）逐列以 `memmove` 複製一塊矩形，是時序敏感的一般 C 函式：戰場畫格合成的最後一步（`fd2_composite_battle_frame` 在 0x11D36 把工作區複製到戰場視窗），以及法術與過場動畫把合成好的整個畫面推到 VGA，都經過這裡。這些畫格迴圈還會等待 BIOS tick 或 `delay`，所以複製的時間會影響畫格長度。`python tools/timing/timing.py loops fd2_blit_rectangle` 列出 130 個走得到它的畫格迴圈，其中 81 個不必經過另一個有畫格迴圈的函式就走得到。

驅動：從 CH01 的待命計時快照直接呼叫。函式本身不讀任何全域（`__CHK` 只讀堆疊檢查用的兩個），輸入只有 6 個堆疊參數，所以一張快照就夠；來源與目的都放在測試緩衝區。呼叫的形狀：

- 遊戲中最常見的四種，原版 116 個呼叫點中有 112 個屬於它們：
  - 工作區到戰場視窗：列距 456 複製到 320，每列 312 bytes、192 列（例如 0x11D12-0x11D36）。
  - 合成區到畫面：列距 640 複製到 320，每列 320 bytes、200 列（例如 0x2ACB2）。
  - 整個畫面大小的圖像放進合成區：列距 320 複製到 640，尺寸同上（例如 0x27B7D）。
  - 兩邊列距都是 320 的整個畫面（例如 0x1FABB）。

  其餘 4 個呼叫點（0x120FE、0x21701、0x2987A、0x29A91）的尺寸也是 312 × 192 或 320 × 200，只有列距不同；它們的來源與目的是不同的緩衝區，不會重疊，列距不影響執行路徑，所以不另外安排。
- 列數 0 與 -1：0x11EE7 的 `JL` 是有號比較，兩者都不複製。遊戲不會傳這兩個值，這裡用來涵蓋邊界。
- 每列 0、1、2、3、5、7 bytes：`memmove` 的 `REP MOVSD` 與 `REP MOVSB` 次數隨長度除以 4 的商與餘數改變，0 時兩者都不搬。
- 來源與目的重疊或相同，走到 `memmove` 的其餘路徑：目的在來源之後 1 byte（`memmove` 倒著複製，每列 7 與 8 bytes）、目的在來源之前 1 byte（順向）、來源與目的相同（`memmove` 不複製）。

這 16 次呼叫走到本函式與 `memmove` 的每一條指令，以及每個條件跳躍的兩個方向。

函式呼叫的 `memmove`（C 程式庫，原版 0x373C4）照常執行並計入，兩邊的程式碼逐 byte 相同。

指紋：

| 項目 | 取法 | 理由 |
| --- | --- | --- |
| `dst`、`src` | 位址記號 | 本函式沒有分支看它們（0x11ED2-0x11ED3 只推給 `memmove`，0x11EDC-0x11EDE 逐列加上列距）；`memmove` 依兩者的先後與是否重疊選路徑（0x373D2-0x373DD：相等時不複製，來源在前且 `src + n > dst` 時倒著複製，其餘順向），所以兩個位址都列入。測試緩衝區的記號是緩衝區編號加位移，兩邊相同 |
| `dst_pitch`、`src_pitch` | 值 | 每列加到目的與來源位址（0x11EDC、0x11EDE），沒有分支看它們；它們決定第二列起兩個位址的相對位置，也就決定 `memmove` 走哪條路徑 |
| `row_bytes` | 值 | `memmove` 的長度（0x11ECE）：順向是 `n / 4` 次 `MOVSD` 加 `n & 3` 次 `MOVSB`（0x37406-0x3740F），倒著是 `n / 2` 次 `MOVSW` 加 `n & 1` 次 `MOVSB`（0x373EE-0x373F7）。它也影響重疊的判斷（0x373D8-0x373DD） |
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

結果：兩邊各 16 次呼叫、16 種共同指紋，計數全部相等。戰場視窗一次 6749 條指令（含 `__CHK` 與 192 次 `memmove`）、字串重複 14976 次；整個畫面 7029 條、重複 16000 次；來源的位址比目的低而且不重疊時（規格中放進合成區的那一次）每列多走 0x373D8-0x373DD 的三條，整個畫面共 7629 條；列數 0 與 -1 都是 29 條。
