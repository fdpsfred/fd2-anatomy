# tools/timing/spec.md

判斷者：agent
commit：97fe92807

## L3-3 1:d280c3a518ec

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 內容的要求與樣板在 `tests/timing/_index.md`「手寫組語函式的規格」 | repo tests/timing/_index.md | 改成連結 | 原是反引號路徑 |

## L7-7 1:9f0fda8ea397

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 第一個 timing 區塊、圍欄在行首 | repo tools/timing/timing.py:313-316；run 以同一個正規式測縮排的圍欄，不符合 | 保留 | |
| 每行一項、`#` 之後是註解、空白分隔、運算式不能有空白 | repo tools/timing/timing.py:318-323；run `parse_spec` 解析 `call f buf0 +1`，被拒絕 | 保留 | |
| 哪些數字只能寫十進位 | repo tools/timing/timing.py:192-195,340-353,395-396；repo tools/emu/emu.py:141-149；run `parse_spec` 解析 `idle 0x1`、`maxsteps 0x10`、`load buf0x1`、`arg0x1:v`、`frame:x:0x1` 都被拒絕，`dat a 0x10 buf1` 與十進位的 `bda` 位址被接受 | 修改 | 原來只寫章與 `maxsteps`；緩衝區編號與參數序號也只接受十進位 |

## L9-9 1:f463324e882a

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 至少要有的三種項目 | repo tools/timing/timing.py:401-402 | 保留 | |

## L11-25 15:2bede42db50f

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| `snapshots` 的狀態、章的寫法、多行、不能重複 | repo tools/timing/timing.py:325-328,406-407；repo tools/emu/battlesnap.py:61-63；run `parse_spec` 解析 `2,5` 與 `1-3` 兩行得到 5 張，重複的一張被拒絕 | 保留 | |
| `snapshot` 是補拍規格，相對 repo 根目錄，可與 `snapshots` 並列 | repo tools/timing/timing.py:329-333；repo tools/state_snap/state_snap.py:93-109,165-171 | 保留 | |
| `call` 的參數是參數運算式 | repo tools/timing/timing.py:334-339,856-858 | 保留 | |
| `load` 把檔案寫進緩衝區 | repo tools/timing/timing.py:340-343,859-863 | 保留 | |
| `dat` 的內容等於 `fd2_load_dat_resource` 載入的那一塊 | repo tools/timing/timing.py:346-349,411-421；ghidra 0x111BA fd2_load_dat_resource；src src/rsrc/rsrc.c:48-68 fd2_load_dat_resource | 保留 | |
| 哪些檔案大於一個緩衝區 | run 列出 `fd2_game_files/*.DAT` 的大小，超過 0x100000 bytes 的正好這 5 個；repo tools/timing/timing.py:861-862 | 修改 | 原來只舉 FIGANI.DAT、FDOTHER.DAT，漏了 ANI.DAT、DATO.DAT、FDSHAP.DAT；並寫明這些檔放不進 `load` |
| `ani` 逐格寫入原始資料並以（區塊數, 緩衝區）呼叫，與遊戲的呼叫相同；編號從 0 起算 | repo tools/timing/timing.py:350-353,424-441,875-882；ghidra 0x20421 fd2_play_ani_file_animation_sequence | 修改 | 補上編號的起點；`ani_frames` 以「編號×4+6」取位移 |
| 沒有原始資料的畫格不寫入，照樣呼叫 | repo tools/timing/timing.py:878-881；run 以 `ani_frames` 讀 ANI.DAT 的 9 段，前 8 段都有原始資料長度為 0 的畫格 | 修改 | 原來沒寫這種畫格，而它在真實檔案中常見 |
| `bda` 的範圍、tick 的位址、每一邊位址相同 | repo tools/timing/timing.py:94-97,272-291,864-865；run `parse_spec` 接受 0x400 與 0x4FF，拒絕 0x3FF 與跨出 0x4FF 的兩個 byte；ghidra 0x19B19 fd2_dialog_yes_no_prompt_loop | 保留 | |
| `set` 只接受 `data_fd2_` 開頭，整段在該全域內 | repo tools/timing/timing.py:292-310；repo tools/emu/emu.py:92；run `parse_spec` 拒絕 `set foo 1`，`set_address` 拒絕超出 `data_fd2_shared_rng_seed` 的長度 | 保留 | |
| `marker` 不執行、切分畫格，用於等待時間的函式 | repo tools/timing/CallCount.java:27-30,284-293；ghidra 0x3DCFB；repo tests/timing/animate_money_increment.md:23 | 修改 | 原寫只有等 BIOS tick 的函式；以 DOS 時間等待的 CRT `delay` 也用它，現有規格就這樣寫 |
| `stub` 不執行 | repo tools/timing/CallCount.java:284-293 | 保留 | |
| `track` 一個函式一行，沒有指紋項時指紋相同 | repo tools/timing/timing.py:385-394；repo tools/timing/CallCount.java:258-283 | 保留 | |
| 三種例外紀錄各指名一個函式一行，那條指令照常執行但不計數 | repo tools/timing/timing.py:373-384,590-633,686-713,744-778；repo tools/timing/CallCount.java:304-311；run `parse_spec` 拒絕同一函式的第二行 `epilogue` | 保留 | |
| `maxsteps` 的預設與 REP 的算法 | repo tools/timing/timing.py:265,395-396；repo tools/timing/CallCount.java:12-15,295,304-311 | 保留 | |

## L27-27 1:10c31b14ac22

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 依寫的順序執行，狀態延續 | repo tools/timing/timing.py:855-882；repo tools/timing/CallCount.java:18,220-224；run 以 CallCount.java 執行兩個驅動呼叫，第二個讀到第一個寫入的 byte | 保留 | |

## L28-28 1:afa9f4ae2d0c

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 什麼時候用 `bda` 與 `set`、值怎麼選 | repo tests/timing/_index.md | 改成連結 | 原寫只用在兩邊快照不會相同的狀態，而且值一定要是遊戲會出現的。這太窄：現有規格也用 `set` 選路徑（`paint_cursor_overlay_pattern.md` 逐一寫入游標疊圖模式），也有刻意取遊戲不會出現的值（`animate_money_increment.md`）。完整的規定在正本，這裡不重述 |

## L29-29 1:097a6bb674c1

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 緩衝區的位址、大小、初值，放不下的被拒絕 | repo tools/timing/timing.py:93,859-874；repo tools/wgd/snapshot.py:32；run 印出 RAM_SIZE 0x1000000、BUF_STRIDE 0x100000；run 以 CallCount.java 對沒寫過的緩衝區 3 取 0x100000 bytes 的雜湊，等於同長度全 0 的雜湊 | 保留 | |

## L30-30 1:95b0c6c5d71f

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 路徑相對 repo 根目錄，遊戲檔取自主工作目錄 | repo tools/shared_cache/shared_cache.py:99-118；repo tools/timing/timing.py:859-878 | 保留 | |
| `FD2_GAME_DIR` 改變遊戲檔的位置 | repo tools/shared_cache/shared_cache.py:104-108 | 修改 | 原來沒寫這個環境變數 |

## L34-34 1:0354b22d0bc3

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 在入口返回並依 `RET n` 彈出參數 | repo tools/timing/CallCount.java:284-294；repo tools/timing/timing.py:833-844 | 保留 | |
| 有間接跳躍或 `RET` 不一致時拒絕 | repo tools/emu/emu.py:573-607 | 保留 | |
| 只能列在三者之一 | repo tools/timing/timing.py:403-405 | 保留 | |

## L36-39 3:d6e30d410685

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 每次被呼叫時依寫的順序套用 | repo tools/timing/timing.py:836-843；repo tools/timing/CallCount.java:284-293 | 保留 | |
| `eax=` 最多一個，沒有寫時不變 | repo tools/timing/timing.py:363-366；repo tools/timing/CallCount.java:289 | 保留 | |
| `位址運算式=HEX` 的寫法 | repo tools/timing/timing.py:367-370；repo tests/timing/dialog_yes_no_prompt_loop.md | 修改 | 原來沒寫 HEX 的格式；它和 `bda`、`set` 的 byte 寫法不同，不加 `0x`、不以空白分開 |

## L41-41 1:dcedf97713a6

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 運算式在執行前從快照算出一次 | repo tools/timing/timing.py:836-843 | 修改 | 補上運算式的寫法見「參數運算式」 |
| 以 `int386` 與 `fd2_check_keyboard_buffer_nonempty` 的替身驅動等鍵的函式 | ghidra 0x19B07-0x19B0E fd2_dialog_yes_no_prompt_loop；ghidra 0x19D61-0x19DA8 fd2_dialog_yes_no_prompt_loop；ghidra 0x10620 fd2_check_keyboard_buffer_nonempty；repo tests/timing/dialog_yes_no_prompt_loop.md | 保留 | |

## L45-53 8:009fc33657d1

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 以 `+` 相加，值從快照讀出 | repo tools/timing/timing.py:199-252,855-858 | 修改 | 補上後果：所有運算式都在執行前算好，看不到規格自己寫入的內容 |
| 數字、`bufN`、`&名稱`、`*名稱`、巢狀的 `[運算式]` | repo tools/timing/timing.py:192-252,479-488；repo tools/timing/test_timing.py:336-347 | 保留 | |
| `frame:` 取最內層一次呼叫的參數，不在鏈上就拒絕 | repo tools/timing/timing.py:493-507；repo tools/state_snap/frames.py:100-121；run 以 CH01 待命快照取不在鏈上的函式，被拒絕 | 保留 | |
| 限制見「呼叫鏈」 | repo tools/state_snap/spec.md:35-42 | 保留 | |

## L57-65 9:06c058b73cf9

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| `argI:v`、`argI:hLEN`、`argI:x` | repo tools/timing/timing.py:194-195,784-798；repo tools/timing/CallCount.java:89-94,266-277；repo tools/timing/test_timing.py:263-277 | 保留 | |
| `argI:a` 換成的記號 | repo tools/timing/timing.py:509-520；run 以 CH01 待命快照逐種印出：5 → `5`、全域加 1 → `&data_fd2_shared_rng_seed+1`、函式加 4 → `&fd2_load_dat_resource+4`、緩衝區 → `&buf1+3`、heap 指標 → `lin:20ff18` | 修改 | 原寫一律與佈局無關；`lin:` 後面是原本的位址，兩邊不同時指紋不會相同。也補上小於 0x1000 的值照原樣 |
| `reg:` 的三種與八個暫存器 | repo tools/timing/timing.py:194-196,799-806；run `parse_spec` 拒絕小寫的 `reg:eax:v` | 保留 | |
| `mem:` 的位移不能省略 | repo tools/timing/timing.py:195,807-809；run `parse_spec` 拒絕 `mem:x:4`，接受 `mem:x+0:4` | 保留 | |
| `seq` 與 `drv` 的意思 | repo tools/timing/CallCount.java:264-269；repo tools/timing/test_timing.py:191-206 | 修改 | 補上兩者都從 0 起算 |

## L69-69 1:2e8d20e27036

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 驅動呼叫的 `ESP`、參數與暫存器 | repo tools/timing/timing.py:816-821；repo tools/emu/emu.py:95-97；repo tools/timing/CallCount.java:225-237；run 以 CallCount.java 印出入口的 8 個暫存器與兩個參數，除 `ESP` 外都是 0 | 修改 | 補上對齊到 16 的倍數；原寫暫存器都是 0，`ESP` 不是 |

## L70-70 1:6c6ce7903dbd

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| tick 不前進，自己讀 tick 的迴圈會空轉到上限 | repo tools/timing/CallCount.java:191-213,295；ghidra 0x19B07-0x19B2E fd2_dialog_yes_no_prompt_loop | 保留 | |

## L71-71 1:03cd9d45dec5

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| `in` 讀回 0，`out` 不做事 | repo tools/timing/CallCount.java:199-209；run 以 CallCount.java 執行 `MOV EAX,-1`、`IN AL,DX`、`OUT DX,AL` 後存下 AL，得到 0 | 保留 | |
| `INT` 無法模擬，停在那裡 | repo tools/timing/CallCount.java:16-17,303,312；run 以 CallCount.java 執行 `INT 21h`，狀態是 `swi` | 保留 | |
| `delay` 也是以 `INT` 讀時間 | ghidra 0x3DCFB-0x3DD02 | 修改 | 原來的例子沒有它；畫格之間以它等待的函式要把它列為 `marker` |

## L72-72 1:ad995fd8a8ce

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 沒有正常返回時，之後的不執行、規格不通過 | repo tools/timing/CallCount.java:330；repo tools/timing/timing.py:1066-1070；run 以 CallCount.java 執行，第一個驅動呼叫停在 `INT` 後第二個沒有輸出 | 修改 | 原來沒寫停下之後的結果 |
| 各種停下情形的處理 | repo tools/timing/output.md | 改成連結 | 補上連結，不在這裡重述 |
