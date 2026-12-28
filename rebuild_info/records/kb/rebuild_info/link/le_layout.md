# rebuild_info/link/le_layout.md

判斷者：agent
commit：b9c9cb667

## L3-5 3:21c35d3bf19a

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 原版 FD2.EXE 中的 LE 模組，346,650 byte | data FD2.LE+0x0；data FD2.EXE+0x28b8；run 比較兩個檔的長度與內容 | 修改 | 原寫「約 346,650」；實際就是這個數字 |
| 由 DOS/4GW 以保護模式執行 | data FD2.EXE+0x2512；run 讀原版的記憶體快照，0x52832 是 1 | 修改 | 原寫由 Watcom 9.5a 編譯；9.5a 對遊戲程式只是推論，刪去並連到編譯器的正本 |

## L7-8 2:e658f4e95c84

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 連結設定、啟動流程與編譯器的正本 | repo rebuild_info/link/wlink_settings.md；repo program_info/overview.md；repo rebuild_info/original_compiler.md | 改成連結 | 原來是純文字路徑 |

## L12-32 21:aa768f1a460d

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 各欄位的值 | data FD2.EXE+0x28b8；run 以自己的腳本解析 LE header、object table、page map 與 fixup section | 保留 |  |
| LE 格式與 stub 由 system dos4g 指定 | ext Watcom 9.5a BINB/WLSYSTEM.LNK 的 dos4g 段：format os2 le、stub=wstub.exe | 保留 |  |
| 重建版的 module_flags 也是 0x200 | run 以同一支腳本解析目前的重建版 FD2.EXE | 保留 |  |
| CRT 的 heap 在 DOS/4GW 下以 INT 31h AX=0501h 配置 | ghidra 0x3D461-0x3D465 crt_dpmi_alloc_memory；ghidra 0x3D574-0x3D57E | 修改 | 原寫「由 DOS/4GW DPMI 動態 alloc」，補上位置 |
| data_pages_off 是 0x10E00，單獨的 FD2.LE 中是 0xE548，兩檔只差這個欄位 | data FD2.EXE+0x2938；data FD2.LE+0x80；run 逐 byte 比較，只有這個欄位的 3 byte 不同 | 修改 | 新增；原文沒有說明兩個檔的這項差別 |
| 沒有 import、resource、export 與除錯資料 | data FD2.EXE+0x28b8；run 以自己的腳本解析 LE header、object table、page map 與 fixup section | 修改 | 刪去「全走 INT 21h／DPMI」與「事後 wstrip」等無法由檔案證明或與欄位無關的說明 |

## L34-36 3:debe3fe32b1c

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 模組名稱取自輸出檔的主檔名 | repo tools/fd2_build/build_fd2.py；run 解析重建版 FD2.EXE、FD2RP.EXE 與 FD2DIAG.EXE，模組名稱是 FD2、FD2RP、FD2DIAG，第一個目的檔都是 lifemain.obj | 修改 | 原寫來自主 .obj 的檔名；重建版的實測證明是輸出檔的名稱 |
| 原版的輸出檔原名 f2 | data FD2.EXE+0x2ae0；ext 95 初版的 FD2.EXE，模組名稱也是 f2；infer wlink 以輸出檔的主檔名當模組名稱，所以連結當時的檔名是 f2 | 修改 | 新增，正文標明是推論 |

## L40-44 5:d078e96d6562

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 三個 object 的位址、大小與旗標 | data FD2.EXE+0x297c；run 以自己的腳本解析 LE header、object table、page map 與 fixup section | 保留 |  |
| 各 object 的內容 | ghidra 0x10000；ghidra 0x50000；ghidra 0x60000 | 修改 | 刪去「wlink 對應」欄：object 3 由改區段名稱產生的說法沒有依據，見後面 object 3 的說明；DGROUP 補上原來漏列的區段 |

## L46-47 2:5adee826464e

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 與 Ghidra 的三個區塊範圍相同 | ghidra 0x10000-0x4EBD8；ghidra 0x50000-0x556AF；ghidra 0x60000-0x634D1 | 保留 |  |
| object 從 64 KB 邊界開始，中間空 0xA950 byte | data FD2.EXE+0x297c；run 解析重建版與區塊涵蓋率版的 object table，資料 object 分別在 0x50000 與 0x90000 | 保留 |  |

## L51-52 2:bc2e53178712

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 開頭 16 byte 是 BEGTEXT，其餘是 _TEXT | ghidra 0x10000-0x1000F；ext Watcom 9.5a SRC/STARTUP/386/CSTART3S.ASM；run 讀重建版的 wlink map，BEGTEXT 大小 0x10 | 修改 | 原寫 object 1 全是 _TEXT（CGROUP） |

## L54-60 7:992623064fff

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 各類函式的五段位置 | ghidra 0x10010；ghidra 0x360FF-0x36AE6；ghidra 0x36AE7-0x36CCE；ghidra 0x36CCF-0x4DB83；ghidra 0x4DB84-0x4EBD8；repo tools/compiler_id/data/no_probe.tsv；run 依位址列出 Ghidra 全部 1411 個函式的類別 | 修改 | 原寫三類函式散布在整個 object、沒有分區；實際上遊戲函式只在三段連續的範圍內，最後一段 56 個全部判定為手寫組語 |

## L62-63 2:39a1f334d332

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| CRT 與 AIL 互相交錯，不能用位址範圍分開 | ghidra 0x3783C；ghidra 0x3C6F8；ghidra 0x3C6FC；ghidra 0x3E721；ghidra 0x3E724 | 修改 | 原寫 0x37000..0x3C2E6 是 AIL 較密集的段落；改成實際的邊界 |

## L65-65 1:b1fb8bdb9668

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| object 1 另有常數表、跳躍表、字串與填充 | repo rebuild_info/link/code_coverage.md；ghidra 0x49A06；ghidra 0x3C796 | 改成連結 | 原寫「全部是 code」又列出三張表並重述涵蓋的結論；正本在 code_coverage.md |

## L69-89 20:8a5c9bb30876

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 各區段的邊界 | ghidra 0x50000-0x556AF；ext Watcom 9.5a SRC/STARTUP/386/CSTART3S.ASM 的 DGROUP 次序；run 讀重建版的 wlink map，_NULL 4、CONST2 0x208、XI 0x30、YI 0xC、STACK 0x1000 | 修改 | 原寫 XI／YI 常式表在 0x539A0..0x539EB；0x539A0 起的 16 byte 是 CRT 的三個變數，表從 0x539B0 開始 |
| CONST2 全部是 CRT 的資料 | ghidra 0x51804-0x51A0B；ext 9.5a CLIB3S.LIB 的 asctime（CONST2 0x39 byte）、istable（0x101）、timeutil（0x34）、hugeval（8）；run 比對程式庫模組與 0x51804、0x51840、0x51944 的內容相同 | 保留 |  |
| CONST 與 _DATA 內各來源的範圍 | ghidra 0x502E8；ghidra 0x502F0；ghidra 0x502F4；ghidra 0x516CC；ghidra 0x51A0C；ghidra 0x52754；ghidra 0x52760；ghidra 0x52794 | 修改 | 0x52754 起的三個變數原寫屬於 AIL，改成 DLLLOAD.C 模組；0x52760 起另列；刪去 iomode 等舊的舉例 |
| XI 有 8 筆，YI 有 2 筆 | ghidra 0x45D9E-0x45DBF；ghidra 0x539B0-0x539EB | 保留 |  |
| _cstart_ 清 _BSS | ghidra 0x3CB52-0x3CB6C | 保留 |  |

## L91-93 3:45a6845fbc12

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| WPP386 把 const 陣列放進 _DATA | repo rebuild_info/original_compiler.md；ghidra 0x52539-0x52752 | 修改 | 刪去「44 張小表」（Ghidra 中是 40 個項目）與推導 CONST2 範圍的過程 |
| 各範圍內容與常式表的正本 | repo rebuild_info/records/data/_index.md；repo rebuild_info/crt/symbol_inventory.md | 改成連結 | 常式表的內容正本在 symbol_inventory.md |

## L95-96 2:ae46337dfd95

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 檔案中有 4 個 page，其餘填 0；檔案內的 _BSS 全是 0 | data FD2.EXE+0x297c；run 檢查 object 2 的 0x39EC-0x3FFF 全是 0 | 保留 |  |

## L100-103 4:a43f5d7eb4f3

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 命令列與程式路徑在 stack 最底端，之後的位址是 stack 下限 | ghidra 0x3CAD5-0x3CB46；ghidra 0x36CF2；run 讀原版的記憶體快照，0x546B0 是空的命令列與 C:\FD2.EXE，0x52814 指向其後 | 保留 |  |
| __Init_Argv 配置記憶體並拆成 argv | ghidra 0x46146-0x46189 | 修改 | 原寫 argv 陣列以 malloc 配置；同一塊記憶體也放命令列的複本 |
| 模組的連結條件 | repo rebuild_info/crt/symbol_inventory.md | 保留 |  |

## L105-106 2:c26f2187c438

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| stack 4 KB 是啟動模組的 STACK 區段大小，不需要 option stack | ext Watcom 9.5a SRC/STARTUP/386/CSTART3S.ASM 的 STACK_SIZE equ 1000h；repo tools/fd2_build/build_fd2.py；run 讀重建版的 wlink map，沒有 option stack 而 STACK 是 0x1000 | 修改 | 原寫預設是 8K、原版以 option stack=4K 縮小；重建版不下這個選項就是 4 KB |

## L110-131 21:293daf1bcbd2

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 各張表的範圍、筆數與大小 | ghidra 0x60000-0x634D1；run 逐項核對 Ghidra 的資料項目與大小 | 修改 | 0x627A3 那一列原寫到 0x627C4，漏了 0x627C5..0x627D7；第一列補上色盤顏色表 |
| 0x6017D 的 4 byte 沒有引用 | ghidra 0x6017D；run 在全部 fixup 中找指向 0x6017D-0x60180 的，0 筆 | 保留 |  |
| 密碼答案表的存取函式沒有呼叫者 | ghidra 0x4DB84 fd2_get_password_answer_entry | 保留 |  |
| 指標表第 0 筆指向 0x62980，106 筆依次序遞增 | ghidra 0x627D8；run 讀出 106 筆 fixup 的目標 | 保留 |  |

## L133-133 1:33407cc037fc

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 表與表之間沒有填充 | ghidra 0x60181-0x634D1 | 保留 |  |

## L135-138 4:efbc3276397a

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| object 3 是手寫組語原始檔的資料區段 | ghidra 0x4DB84-0x4EBD8；repo tools/compiler_id/data/no_probe.tsv；run 列出 139 筆 object 1 指向 object 3 的 fixup，來源函式全部判定為手寫組語；infer 只有手寫組語函式直接引用這個 object，而且引用者集中在連續的一段 | 修改 | 原寫工程師在 C 原始碼把區段改名成 FAR_DATA class；沒有依據，也與引用者不符 |
| 重建版的遊戲資料全部在 DGROUP | run 解析重建版的 object table，只有兩個 object | 保留 |  |

## L142-155 13:879b281f6db8

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 各區段的位置與大小 | data FD2.EXE+0x28b8；run 以自己的腳本解析 LE header、object table、page map 與 fixup section | 保留 |  |
| fixup section 結束在 0xE379，之後 462 byte 填充到 0x10E00 | data FD2.EXE+0x10c31-0x10dff；run 計算各表的結尾，重建版的 data page 從 0x10C00 開始，也是 512 的倍數 | 修改 | 原寫填充 463 byte；第一個 byte 屬於 import 的表 |

## L157-158 2:acf11227daa2

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 旗標全是 0，填 0 來自 virtual_size | data FD2.EXE+0x29c4；run 以自己的腳本解析 LE header、object table、page map 與 fixup section | 保留 |  |

## L162-164 3:673b6bac80d4

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 7944 筆都是 0x07，全部是內部參照 | data FD2.EXE+0x2c07；run 以自己的腳本解析 LE header、object table、page map 與 fixup section | 保留 |  |
| 4 筆跨 page，不同位址 7940 個 | data FD2.EXE+0x2c07；run 找出 source offset 為負的紀錄：0x10FFF、0x38FFD、0x3AFFD、0x48FFE | 修改 | 新增 |

## L166-173 8:246091420fb1

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 六種來源與目標的筆數與內容 | data FD2.EXE+0x2c07；ghidra 0x3634D DLL_size；ghidra 0x3648B DLL_load；run 依來源與目標所在的函式與資料統計 | 修改 | 筆數不變；object 1 指向自己的原寫「嵌在 code 的 const 指標」，改成跳躍表與取函式位址，並分出 `DLLLOAD.C` 模組的 2 筆 |

## L175-176 2:d844e3ea2c4e

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| Ghidra 的 relocation 表有 7944 筆，可判定立即數是不是位址 | run 以唯讀的 Ghidra 腳本列出 relocation 表，共 7944 筆：7532、285、127 | 修改 | 刪去「這樣的立即數共 371 筆」：重算得不到同一個數字，也沒有寫明計法 |
| VGA 與 BIOS 位址沒有 fixup | run 在 object 1 中找 0xA0000、0x41A、0x46C 的每一處，都沒有 fixup | 保留 |  |

## L180-186 6:020b964bd2d2

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| _cstart_ 的步驟 | ghidra 0x3C964；ghidra 0x3C9E2-0x3CB8C；ghidra 0x45D7B-0x45D8C | 修改 | 刪去 loader 載入步驟的重述 |

## L188-188 1:8167a57b3455

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 之後的流程 | repo program_info/overview.md | 改成連結 | 原來重述 main 之後的流程 |

## L190-197 7:de143cded0da

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 判斷 extender 的條件與結果 | ghidra 0x3C9FA-0x3CAB3；ext Watcom 9.5a SRC/STARTUP/386/CSTART3S.ASM 的 X_RATIONAL、X_INTEL、X_ERGO | 修改 | 原來只列出三種 extender 的名稱 |

## L199-199 1:694c8a52e1ef

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 原版走 DOS/4G 的路徑 | run 讀原版在 DOSBox-X 中的記憶體快照：0x52832 是 1；ghidra 0x3CA88 | 修改 | 原寫為推論；已在執行中的原版確認 |

## L203-203 1:4fd125ad3708

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| EXE 由 10,424 byte 的 stub 與 LE 模組組成 | data FD2.EXE+0x3c；run 比較 FD2.EXE 從 0x28B8 起的內容與 FD2.LE | 保留 |  |

## L205-211 7:02f5e94f81a1

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| stub 是 WSTUB.EXE，本體相同，補 6 個 0；重建版的 stub 相同 | data FD2.EXE+0x0-0x28b7；ext Watcom 9.5a BINB/WSTUB.EXE；run 比對本體 10322 byte 相同；run 計算原版與重建版 stub 的 SHA-1，兩者相同 | 修改 | 原寫是 wlink 預設的 stub，沒有指出是哪個檔 |
| stub 的行為 | ext Watcom 9.5a SRC/WSTUB.C；data FD2.EXE+0x2512 | 修改 | 補上查找的次序與命令列 |
| DOS4GW.EXE 是獨立檔案 | data DOS4GW.EXE+0x394c0 | 保留 |  |
| MZ header 的值與 SHA-1 | data FD2.EXE+0x0；run 解析 MZ header | 保留 |  |

## L213-213 1:ec12b9f385e2

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 兩個檔放在同一目錄即可執行 | ext Watcom 9.5a SRC/WSTUB.C | 保留 |  |

## L217-219 3:08acb028ec5b

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| DOS/4GW 是 Rational Systems 的產品，與 9.5a 附的檔案相同 | data DOS4GW.EXE+0x394e0；run 比較 SHA-1，與 Watcom 9.5a 的 BIN/DOS4GW.EXE 相同 | 修改 | 原寫 Tenberry Software；檔案中的版權是 Rational Systems，沒有出現 Tenberry |
| 遊戲直接讀寫 0x41A | ghidra 0x1062F fd2_check_keyboard_buffer_nonempty；ghidra 0x4E032 fd2_clear_keyboard_buffer | 修改 | 補上位置 |

## L223-231 8:b1b105146a02

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 程式碼 object 在表的複本之後的第一個分頁，原版是 0x1C526A 與 0x1C6000 | run 讀原版的記憶體快照：fixup 紀錄表的複本唯一，結束在 0x1C526A，程式碼 object 在 0x1C6000；repo tools/wgd/blockcov.py | 修改 | 補上原版的實測 |
| 兩份建置的例子 | commit a22a72d09；commit 538bf2ee5；run 讀參考建置的位置快取，有一筆是結束在 0x1C3FFA、程式碼在 0x1C4000 | 保留 |  |
| 資料 object 的位置 | run 讀原版與目前重建版的記憶體快照：0x199000 與 0x205000，重建版（9 個分頁）是 0x199000；commit 160bcf878 | 保留 |  |
| 放得下就放下方 | infer 6、9 個分頁的 object 都在下方，10 個分頁的與原版第二個資料 object 在程式碼之後 | 保留 |  |

## L233-234 2:4161f08c4fed

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 檢查的做法 | repo tools/wgd/blockcov.md | 改成連結 | 原來是純文字路徑 |

## L238-246 8:91a74c385b8e

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 五段的差 | ext 95 初版的 FD2.EXE（509,158 byte）；run 重建兩版的 object 2 與 object 3 並逐 byte 比對：各段套用這個差之後相同，object 3 的 13,522 byte 全部相同 | 修改 | 原寫另一發行版、未複核，只給大略的範圍；已用 95 初版逐 byte 核對，object 2 的差不是固定的 |

## L248-249 2:494623e641c9

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 差不同的原因與不能套用的範圍 | ext 95 初版的 FD2.EXE；run 解析它的 object table：object 2 從檔案 0x75014、object 3 從 0x79014 開始，CONST 只有 0x5022B-0x502C3 之間不同 | 修改 | 原寫因為 Watcom 把大型 struct 放進 object 3、簡單陣列留在 object 2；差來自檔案中的起點與兩段資料的次序 |

## L251-251 1:96bd5d8919cb

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 本版的換算 | repo assets/tables/_index.md | 改成連結 | 新增連結；正本在 assets |

## 引用例外

| 引用 | 理由 |
| --- | --- |
| CSTART3S.ASM | Watcom 9.5a 工具組的檔案，不在 repo |
| WSTUB.EXE | Watcom 9.5a 工具組的檔案，不在 repo |
| WSTUB.C | Watcom 9.5a 工具組的檔案，不在 repo |
| dos4g.exe | stub 會找的另一個執行檔名稱，遊戲沒有附 |

## 刪除

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 與 LE 規範的對齊驗證（整節） | data FD2.EXE+0x28b8 | 刪除 | 逐項重述前面表格的數字，沒有新的內容 |
| LE loader 的載入步驟 | ghidra 0x3C964 | 刪除 | 與 header 表、檔案排列與載入位置兩節重複 |
| object 3 不能用大小門檻解釋，最合理的是改區段名稱 | repo tools/compiler_id/data/no_probe.tsv | 刪除 | 推論不成立：引用者全部是手寫組語函式 |
| 以連結鍵列出的其他文件（整節） | repo rebuild_info/link/_index.md | 刪除 | 相關文件已在正文用到的地方連結，索引由 _index.md 提供 |
| __hook387 在 0x49955 引用 RATIONAL DOS/4G 字串並掛上中斷 | repo rebuild_info/original_compiler.md；ghidra 0x498D6 __hook387 | 刪除 | 與檔案結構無關；模擬器的作用正本在 original_compiler.md「浮點選項」 |
