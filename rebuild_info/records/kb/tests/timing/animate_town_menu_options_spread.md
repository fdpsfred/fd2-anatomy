# tests/timing/animate_town_menu_options_spread.md

判斷者：agent
commit：f5dbb7afd

## L3-3 1:66aeaf3dc65d

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 快照停在 CH02 武器店，四個選項排成一列，在等鍵 | repo tests/timing/snap/town_shop_menu.md；ghidra 0x2D7D4-0x2D853 fd2_town_facility_menu_input_loop；ghidra 0x2E50D-0x2E543 fd2_run_town_shop_menu；ghidra 0x526DA data_fd2_ui_town_menu_option_x_offset_table_a；run 讀原版的 town_shop_menu 補拍快照：地點游標 1、章節 1，呼叫鏈上有 0x2E341 與 0x2D7BD | 修改 | 原寫「四向選單開著」；四個選項排成一列，只用左右鍵（掃描碼 0x4B、0x4D）選 |
| 先後以參數 1 與 0 呼叫，函式所在的檔案與位址 | src src/anim/aniui.c:347-399 fd2_animate_town_menu_options_spread；ghidra 0x2D669 fd2_animate_town_menu_options_spread | 修改 | 補上位址 |
| 參數 1 是選單結束後的下一步，選了選項或取消都執行；作用是把四個選項收回中央 | ghidra 0x2E4C5-0x2E4DE fd2_run_town_shop_menu；ghidra 0x2D784-0x2D78A fd2_animate_town_menu_options_spread；run 以 x86 模擬器從原版的 town_shop_menu 補拍快照依序執行規格的兩個呼叫：參數 1 的水平位移依序是 ±39/±13、±19/±6、±13/±4、±9/±3 | 修改 | 原寫「把四角收起」與「在 0x2E4C5 返回後」；畫的是四個選項圖，不是對話框的四角；0x2E4C5 是呼叫指令的位址，返回的位址是 0x2E4CA |
| 參數 0 是進選單迴圈之前的呼叫，由中央向左右展開，走另一條除數路徑，結束時不再拷畫面 | ghidra 0x2E4BB-0x2E4C5 fd2_run_town_shop_menu；ghidra 0x2D75F-0x2D76A, 0x2D78C-0x2D791 fd2_animate_town_menu_options_spread；run 以 x86 模擬器從原版的 town_shop_menu 補拍快照依序執行規格的兩個呼叫：參數 0 的水平位移依序是 ±9/±3、±13/±4、±19/±6、±39/±13 | 修改 | 補上展開的方向與 CALL、分支的位址 |
| 畫面的內容不影響執行的指令，所以可以接在收回之後呼叫 | ghidra 0x373D2-0x37411 memmove；ghidra 0x3DD10-0x3DD40 __STOSB；ghidra 0x4E9FF-0x4EA29 fd2_blit_sprite_with_stride_loop；run 以 x86 模擬器從原版的 town_shop_menu 補拍快照依序執行規格的兩個呼叫，再把畫面改成全黑重做：兩次的指令數與字串重複次數都相同 | 保留 |  |
| 取決於參數的兩個分支兩個方向都走到 | ghidra 0x2D758-0x2D75D, 0x2D78C-0x2D791 fd2_animate_town_menu_options_spread | 修改 | 原來沒有寫涵蓋是否完整，補上 |

## L5-5 1:c8a567c170e6

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 存下目前的畫面，在備份上把 104 × 20 的長條塗成單色，蓋掉原有的選項 | ghidra 0x2D688-0x2D6DA fd2_animate_town_menu_options_spread；run 以 x86 模擬器從原版的 town_shop_menu 補拍快照依序執行規格的兩個呼叫：參數 1 結束後長條的 2080 個像素全部是 0x4A，畫面只有這個範圍改變 | 修改 | 原寫「畫上對話框帶」；寫明塗的是備份、範圍多大、作用是蓋掉選項 |
| 4 格，每格從備份開始，從選單圖集畫四個選項再整塊拷到畫面 | ghidra 0x2D6FF-0x2D782 fd2_animate_town_menu_options_spread；src src/anim/aniui.c:347-399 fd2_animate_town_menu_options_spread；run 讀原版的 town_shop_menu 補拍快照：圖集第 3、5、7、9 張都是 24 × 20 | 修改 | 原寫「畫四角」；畫的是買、賣、裝備、贈送的選項圖 |
| 只改水平位移：表 -39、-13、13、39，除以 4、3、2、1 或 1、2、3、4 | ghidra 0x526DA data_fd2_ui_town_menu_option_x_offset_table_a；ghidra 0x2D73E, 0x2D765-0x2D779 fd2_animate_town_menu_options_spread；run 以 x86 模擬器從原版的 town_shop_menu 補拍快照依序執行規格的兩個呼叫：16 次畫圖的位移與這個算法相同，垂直位置不變 | 修改 | 原寫「四角往外或往內的位移」；補上位移的來源與除數 |
| 收回時最後把備份拷到畫面，備份沒有選項 | ghidra 0x2D78C-0x2D7A6 fd2_animate_town_menu_options_spread | 修改 | 原寫「把存下的畫面拷回」，會誤以為恢復成呼叫前的畫面；備份的長條已塗成單色 |
| 沒有任何等待，動畫長度就是執行時間，不需要 `marker` | ghidra 0x2D669-0x2D7BC fd2_animate_town_menu_options_spread；run 以 x86 模擬器從原版的 town_shop_menu 補拍快照依序執行規格的兩個呼叫：沒有進入 `delay`，也沒有中斷；repo tools/timing/spec.md | 修改 | 原來只寫沒有等待 BIOS tick；補上格與格之間也沒有 `delay`，說明為什麼要計數 |

## L7-9 3:96441600ca52

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 參數決定除數與最後是否再拷一次畫面 | ghidra 0x2D758-0x2D76A, 0x2D784-0x2D78A, 0x2D78C-0x2D7A1 fd2_animate_town_menu_options_spread | 修改 | 補上位址；「四角位移」改成水平位移 |
| 畫選項的指令數取決於圖的尺寸與透明像素，兩邊的圖集都是 FDOTHER.DAT 第 12 筆 | ghidra 0x4EA15-0x4EA27 fd2_blit_sprite_with_stride_loop；ghidra 0x2E35C, 0x2E393-0x2E3A7 fd2_run_town_shop_menu；data FDOTHER.DAT[12]；src src/ui_menu/chintro.c:109-237 fd2_run_town_shop_menu；run 比對原版的 town_shop_menu 補拍快照中的圖集與 FDOTHER.DAT 第 12 筆：51759 bytes 相同 | 修改 | 原寫「圖集、畫面兩邊快照相同」；改寫成圖集為什麼相同。畫面不影響指令數，前面已經說明，不必相同 |
| `malloc` 的路徑取決於空閒區塊；推論兩邊相同 | ghidra 0x36D16 malloc；ghidra 0x3D291-0x3D2C0；repo tests/timing/snap/town_shop_menu.md；run 以 x86 模擬器從原版的 town_shop_menu 補拍快照依序執行規格的兩個呼叫：兩次都一次就配置成功，沒有擴充堆積 | 修改 | 原來漏了這個輸入，補上；兩邊堆積的狀態沒有直接比對，所以標明是推論並附理由 |

## L11-16 6:7ca8bc17031c

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 規格區塊：起始快照、先 1 後 0 的兩個呼叫、追蹤的函式與指紋項 | repo tools/timing/spec.md；repo tests/timing/snap/town_shop_menu.md；run `tools/timing/timing.py` 的 `parse_spec` 讀出 1 張補拍快照、參數 1 與 0 的兩個呼叫、指紋項 `arg0:v`，沒有替身 | 保留 |  |
