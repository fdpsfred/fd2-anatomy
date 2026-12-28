# tests/timing/animate_money_decrement.md

判斷者：agent
commit：5be366136

## L3-3 1:11ef15f1c4c2

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 函式的位置與用途：扣掉 `delta`，把 8 位數字捲到新的金額 | src src/anim/aniui.c:255-311 fd2_animate_money_decrement；ghidra 0x2D516-0x2D61B fd2_animate_money_decrement | 保留 |  |
| 時序敏感的一般 C 函式：有堆疊探測開頭，畫完才等待，自己的指令加進畫格長度 | ghidra 0x2D516-0x2D51B, 0x2D5C4-0x2D611 fd2_animate_money_decrement；ghidra 0x3DCCD-0x3DD07；src src/anim/aniui.c:255-311 fd2_animate_money_decrement | 修改 | 原寫「只等 `delay(10)`，本函式自己的指令直接加進畫格長度」；補上原因（等待的長度不扣掉繪圖花的時間），繪圖的指令也一樣加進去；位址補到呼叫的 0x2D5C6 |
| 每一步所有還不對的位數同時往回捲一個數字，分 9 個畫格 | ghidra 0x2D57D-0x2D5BA, 0x2D5CF, 0x2D613-0x2D615 fd2_animate_money_decrement；run 以 x86 模擬器從原版的 town_shop_menu 補拍快照執行規格的 5 個呼叫（`delay` 直接返回）：19134 減 6789 等待 81 次，是 9 步各 9 個畫格 | 修改 | 下面的表用「步數」卻沒有定義，補上一步是什麼 |
| 每個畫格對每個捲動中的位數呼叫 `fd2_blit_money_digit_sprite`，直接寫 VGA | ghidra 0x2D5DE-0x2D605 fd2_animate_money_decrement；ghidra 0x2D62E-0x2D662 fd2_blit_money_digit_sprite | 保留 | 目的位址是 0xA7A90 加位數乘 6 |

## L5-5 1:f2cf8dd2bf3b

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 補拍快照停在武器店選單，金額已畫在畫面上，選單圖集已載入 | repo tests/timing/snap/town_shop_menu.md；ghidra 0x2E3E8-0x2E419 fd2_run_town_shop_menu；run 讀原版的 town_shop_menu 補拍快照：地點游標是 1，圖集指標不是 0，呼叫鏈上有 `fd2_run_town_shop_menu`（0x2E341） | 保留 |  |
| 金額的讀、減、再讀的位址 | ghidra 0x2D526, 0x2D551, 0x2D557 fd2_animate_money_decrement；ghidra 0x53BF3 data_fd2_shared_party_total_gold | 保留 |  |
| 只有兩個呼叫者，傳的是價格，先比較過金額，`delta` 不大於金額 | ghidra 0x2F22A-0x2F22E, 0x2F2C6-0x2F2D1, 0x2F4AB-0x2F4B1 fd2_run_buy_item_menu；ghidra 0x30EDD-0x30EF0, 0x30F39-0x30F44, 0x30F8E-0x30F94 fd2_run_revive_menu_main；run Ghidra 查 0x2D516 的引用：只有這兩處 CALL | 修改 | 說法正確；原來沒有寫比較的位址，補上 |

## L7-7 1:aab5ae8528b3

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 0、75、1、6789 都不是遊戲會傳入的價格；復活費用是等級乘以職業的單價，最低的單價是 100 | ghidra 0x2F22A-0x2F22E fd2_run_buy_item_menu；ghidra 0x30EDD-0x30EF0 fd2_run_revive_menu_main；ghidra 0x5266B data_fd2_ui_per_job_revive_cost_table；run 解原版的道具表（0x602AD）與城鎮資料表（0x6238D）的三種商店清單：賣的道具價格最低 2、最高 50000，沒有 0、1、75、6789，復活單價表的最小值是 100，這四個數字都不是它的正倍數 | 修改 | 原來沒有寫取的值遊戲會不會出現；`tests/timing/_index.md` 要求刻意取遊戲不會出現的值時寫明，補上 |
| 90000 是 30 級召喚師的復活費用 | ghidra 0x30EDD-0x30EF0 fd2_run_revive_menu_main；ghidra 0x5266B data_fd2_ui_per_job_revive_cost_table；src src/include/common.h:556 JOB_SUMMONER；run 讀單價表第 0x15 個職業（第 20 筆）：3000 | 修改 | 同上，補上 |

## L9-15 7:821f52adcbb4

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 1234 減 0：全部位數相同，不進畫格迴圈 | ghidra 0x2D5BC-0x2D5BE fd2_animate_money_decrement；run 以 x86 模擬器從原版的 town_shop_menu 補拍快照執行規格的 5 個呼叫（`delay` 直接返回）：等待 0 次、畫數字 0 次 | 保留 |  |
| 1000 減 75：步數 1、1、8、5 | run 以 x86 模擬器從原版的 town_shop_menu 補拍快照執行規格的 5 個呼叫（`delay` 直接返回）：扣款後 925，等待 72 次（8 步）、畫數字 135 次（15 步各 9 次）；ghidra 0x2D586-0x2D59C fd2_animate_money_decrement | 修改 | 數字都對；補上是由高位到低位的順序 |
| 100 減 1：百位後退一步，十位與個位繞回 9 | ghidra 0x2D5A5-0x2D5B5 fd2_animate_money_decrement；run 以 x86 模擬器從原版的 town_shop_menu 補拍快照執行規格的 5 個呼叫（`delay` 直接返回）：扣款後 99，等待 9 次、畫數字 27 次 | 修改 | 語意不變，寫明繞回 9 的是十位與個位 |
| 19134 減 6789：扣款後 12345，四個位數變動，步數 7、8、9、9，三個繞回 9 後繼續捲 | run 以 x86 模擬器從原版的 town_shop_menu 補拍快照執行規格的 5 個呼叫（`delay` 直接返回）：扣款後 12345，等待 81 次、畫數字 297 次（33 步各 9 次）；ghidra 0x2D5A5-0x2D5B5 fd2_animate_money_decrement | 修改 | 原寫「借位跨越多個位數」；這個函式的位數各自捲動、沒有借位，改成實際的步數與繞回的位數 |
| 90000 減 90000：金額到 0，一個位數後退 9 步 | run 以 x86 模擬器從原版的 town_shop_menu 補拍快照執行規格的 5 個呼叫（`delay` 直接返回）：扣款後 0，等待 81 次、畫數字 81 次；ghidra 0x2D57D-0x2D5BA fd2_animate_money_decrement | 修改 | 原寫這一組「步數最多」；19134 那一組也有 9 步，改成 9 步是一個位數最多的步數 |

## L17-17 1:3f1c2f8ad578

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 五次呼叫合起來，每個條件跳躍的兩個方向都走到 | run 以 x86 模擬器從原版的 town_shop_menu 補拍快照執行規格的 5 個呼叫（`delay` 直接返回）並記錄每個條件跳躍的去向：0x2D54B、0x2D57B、0x2D58F、0x2D59C、0x2D5B3、0x2D5BE、0x2D5D2、0x2D5DC、0x2D5E5、0x2D615 兩個方向都有；ghidra 0x2D54B, 0x2D57B, 0x2D58F, 0x2D59C, 0x2D5B3, 0x2D5BE, 0x2D5D2, 0x2D5DC, 0x2D5E5, 0x2D615 fd2_animate_money_decrement | 修改 | 原來沒有寫涵蓋是否完整，補上 |

## L19-24 5:62d21f2b2b78

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| `delay` 以 INT 21h 反覆讀 DOS 時間，只等待，不寫本函式讀的狀態，所以設成 `marker` | ghidra 0x375B2 delay；ghidra 0x3DCCD-0x3DD07；repo tools/timing/spec.md | 修改 | 說法正確；補上讀時間的迴圈的位址 |
| `delta` 與入口時的金額決定兩組 8 位數字 | ghidra 0x2D526-0x2D57B fd2_animate_money_decrement | 保留 |  |
| 除了次數固定的迴圈，分支只看這些數字與由它們得出的旗標和剩餘畫格數 | ghidra 0x2D54B, 0x2D57B, 0x2D58F, 0x2D59C, 0x2D5B3, 0x2D5BE, 0x2D5D2, 0x2D5DC, 0x2D5E5, 0x2D615 fd2_animate_money_decrement | 修改 | 原寫「所有分支」只看數字與剩餘畫格數；漏了看旗標的兩處（0x2D5BE、0x2D615）與次數固定的迴圈 |

## L26-26 1:5d2bd1380702

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| `sprintf`、`fd2_blit_money_digit_sprite` 與 `memmove` 照常執行並計入 | repo tests/timing/animate_money_decrement.md；repo tools/timing/spec.md；repo tools/timing/CallCount.java；ghidra 0x2D536, 0x2D567, 0x2D605 fd2_animate_money_decrement；ghidra 0x2D651 fd2_blit_money_digit_sprite | 保留 | 替身只有 `delay` |
| 原版以 0x2D61B 的 `JMP` 共用 `fd2_animate_money_increment` 的結尾 0x2D50F | ghidra 0x2D61B fd2_animate_money_decrement；ghidra 0x2D50F-0x2D515 fd2_animate_money_increment | 保留 |  |
| 兩個函式在同一個檔，重建版由編譯器合併成同樣的形式，不需要 `epilogue` | src src/anim/aniui.c:160-219 fd2_animate_money_increment；src src/anim/aniui.c:255-311 fd2_animate_money_decrement；run 反組譯目前建置的 FD2.EXE：`fd2_animate_money_decrement` 的最後一條是 `JMP`，跳到 `fd2_animate_money_increment` 結尾的 `ADD ESP,0x3C`、`POP EDI`、`POP ESI`、`POP EBX`、`RET` | 修改 | 說法正確；補上兩邊都執行這條 `JMP`，所以規格沒有 `epilogue` |

## L28-42 15:6d87f64ccd8a

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| L29-30：起始快照與替身 | repo tests/timing/snap/town_shop_menu.md；repo tools/timing/spec.md；run `tools/timing/timing.py` 的 `parse_spec` 讀出 1 張補拍快照、替身 `delay` | 保留 |  |
| L31-40：五組金額與 `delta` 與正文的表相同 | run `parse_spec` 讀出 5 組寫入與呼叫，寫入的 bytes 是 1234、1000、100、19134、90000，`delta` 是 0、75、1、6789、90000 | 保留 |  |
| L41：追蹤的函式與指紋項和正文的表相同 | run `parse_spec` 讀出 `arg0:v` 與 `mem:data_fd2_shared_party_total_gold+0:4`；ghidra 0x53BF3 data_fd2_shared_party_total_gold | 保留 |  |

## 刪除

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 結果段：兩邊各 5 次呼叫、5 種共同指紋、計數全部相等，合計 219957 條指令、字串重複 14580 次 | repo tools/timing/output.md；run 以 x86 模擬器從原版的 town_shop_menu 補拍快照執行規格的 5 個呼叫（`delay` 直接返回）並計數：不計 `delay` 的入口，合計 219957 條指令、字串重複 14580 次 | 刪除 | 數字正確，但比對結果由 `timing.py count` 每次執行時判定，寫在文件中只是某一次的紀錄 |
