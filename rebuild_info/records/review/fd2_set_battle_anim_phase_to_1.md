# fd2_set_battle_anim_phase_to_1

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 00035c15-00035c22 | src/field/chevt1.c:979-982、1596-1600；src/field/chevt2.c:1064-1066、1494-1500 | 行為相同 | 原版沒有序言，沒有 CALL 呼叫這個片段：handler_48 在 0x35C10 的 CALL 返回後落入 0x35C15，handler_52 在 0x36073、0x36083 以 `JMP` 進入 0x35C15，進入時 ESP 上還有最後一次呼叫的三個參數，`ADD ESP,0xc` 清掉它們；handler_17 在 0x348F7、handler_25 在 0x34D63 以 `JMP` 進入 0x35C18（ESP 已在入口）；handler_17 另在 0x3488A 以 `JGE` 只進入 0x35C22 的 `RET`。`MOV dword ptr [0x51A83],1` 以 32 位元把 data_fd2_battle_cursor_overlay_mode 寫成 1（`CURSOR_OVERLAY_CURSOR_ONLY`），`RET` 回到進入者的呼叫者，沒有設定 EAX。這是四個沒有框架的 handler 共用的結尾，進入時沿用進入者的堆疊，不是可以獨立呼叫的函式（`rebuild_info/equivalence/watcom_abi.md`「Shared epilogue / out-of-line tail」），src/ 沒有定義；四個進入者各自在結尾寫 `data_fd2_battle_cursor_overlay_mode = CURSOR_OVERLAY_CURSOR_ONLY` 後返回（handler_17 只在回合條件成立的區塊內寫），參數清除由一般的 cdecl 呼叫處理，寫入的位置、寬度、值與返回後的狀態都相同；沒有迴圈與亂數抽取 |
