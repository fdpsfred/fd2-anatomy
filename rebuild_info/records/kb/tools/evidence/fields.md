# tools/evidence/fields.md

判斷者：agent
commit：90e028f01

## L3-3 1:309a55f0bca0

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 輸出檔與欄名在 _index.md，這份說明欄位意義 | repo tools/evidence/_index.md:94-113 | 修改 | 新檔。內容由 _index.md 的四節搬來，因為索引只寫用途與指引；以下「原寫」指搬移前的文字 |

## L9-18 8:a09518cfaad1

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 每筆至多一種，有封閉事實的沒有使用點 | repo tools/evidence/EvidenceFacts.java:277-298；repo tools/evidence/evidence.py:243-260 | 保留 | |
| fact_fixup 的條件 | repo tools/evidence/EvidenceFacts.java:300-317 | 保留 | |
| fact_stack_adj 是 ADD／SUB ESP,imm 的立即數 | repo tools/evidence/EvidenceFacts.java:319-334；repo tools/evidence/test_evidence.py:138-143 | 修改 | 原來描述 p-code 的判斷方式，換成對應的指令 |
| fact_chk_stack 的條件 | repo tools/evidence/EvidenceFacts.java:336-343 | 保留 | |
| fact_ret_n，目前遊戲函式中沒有 | repo tools/evidence/EvidenceFacts.java:293；run `python tools/evidence/evidence.py --out workspace/evidence_kb47`，fact_ret_n 0 筆，也沒有任何 RET 的立即數 | 保留 | |
| 0x34D68 的 PUSH 0x28 接 JMP 0x34BE7 不算緊接，使用點是 param:__CHK#0 | ghidra 0x34D68, 0x34D6D, 0x34BE7；run `python tools/evidence/evidence.py --out workspace/evidence_kb47`，I:00034d68:0 是 arg、param:__CHK#0 | 保留 | |

## L22-38 13:8fa7c8859863

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| push 與 push-branch 的方法 | repo tools/evidence/EvidenceFacts.java:667-677,698-765,769-796 | 保留 | |
| direct | repo tools/evidence/EvidenceFacts.java:345-361,522-593 | 保留 | |
| near：後面兩條指令之內，CMP 允許差 1 | repo tools/evidence/EvidenceFacts.java:595-624 | 保留 | |
| fallback | repo tools/evidence/EvidenceFacts.java:626-665 | 保留 | |
| reg 系列的追蹤方式 | repo tools/evidence/EvidenceFacts.java:798-834,868-938 | 修改 | 補上暫存器參數與返回時的 EAX 也算讀取，以及只記最先找到的讀取者（`regUse()` 找到一個就返回）；暫存器重疊的細節是內部步驟，已在程式註解 |
| none 多半是併成乘法或除法的位移量 | ghidra 0x1036F, 0x10374, 0x107A4；run `python tools/evidence/evidence.py --out workspace/evidence_kb47`，1042 筆 none 中 SHL 781、SAR 161、SHR 44 | 修改 | 原來只寫乘法；SAR 是有號除法的一部分，也占一成多 |
| 停在某條指令時 how 在冒號後寫原因 | repo tools/evidence/EvidenceFacts.java:716,721,727,732,761,764,885,929；run `python tools/evidence/evidence.py --out workspace/evidence_kb47`，17 筆 reg:read-by-… | 修改 | 新增；輸出有這種值，原來沒有說明 |
| 比對常數的規則 | repo tools/evidence/EvidenceFacts.java:363-382 | 保留 | |
| check 的各個值 | repo tools/evidence/EvidenceFacts.java:679-690,725,742-752；repo tools/evidence/evidence.py:486-489 | 保留 | |
| released 與 beyond 的條件 | repo tools/evidence/EvidenceFacts.java:735-755；ghidra 0x11205, 0x11207, 0x1120C, 0x1120E | 修改 | 原寫釋放的比「它上面的 dword」少才加註；程式在兩者相等時也加註，也就是釋放的不包含它自己。0x11205 的 PUSH 8 上方沒有 dword、釋放 0，照樣是 beyond |
| 加註 beyond 的原因 | ghidra 0x1054C, 0x10551, 0x10553, 0x1120C | 修改 | 原來只寫 Watcom 合併清除；很多筆只是 `CALL` 與 `ADD ESP` 之間隔了一條別的指令 |

## L42-54 13:0f2ae75ab03f

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| arg 到 ptr 各類運算 | repo tools/evidence/EvidenceFacts.java:522-573 | 修改 | 補上 div 包含取餘數、ptr 是指標加位移 |
| memaddr 與 memindex | repo tools/evidence/EvidenceFacts.java:838-866,915-917 | 保留 | |
| dead 與路徑的結束方式 | repo tools/evidence/EvidenceFacts.java:871-938 | 保留 | |
| op:<p-code>，例如 0x4E010 | repo tools/evidence/EvidenceFacts.java:572；ghidra 0x4E010, 0x4E016；run `python tools/evidence/evidence.py --out workspace/evidence_kb47`，I:0004e010:1 是 op:CALLOTHER、沒有主體 | 修改 | 新增；輸出有這種值，原來沒有列出 |
| unmatched | repo tools/evidence/EvidenceFacts.java:347,360 | 保留 | |

## L58-70 12:166949303eb7

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| param 的位置從 0 起算，暫存器參數在前 | repo tools/evidence/EvidenceFacts.java:692-696,742,754 | 保留 | |
| 0x25485 的例子是 #1 | ghidra 0x25485, 0x25487, 0x231DF, 0x231E5；run `python tools/evidence/evidence.py --out workspace/evidence_kb47`，I:00025485:0 是 param:fd2_display_dialog_scene#1 | 保留 | |
| m:g、m:f、m:b、ret、local 的寫法 | repo tools/evidence/EvidenceFacts.java:386-417,434-463,465-506 | 保留 | |
| ptr: 主體 | repo tools/evidence/EvidenceFacts.java:507；run `python tools/evidence/evidence.py --out workspace/evidence_kb47`，有 ptr:b、ptr:f、ptr:g 三種 | 修改 | 新增；輸出有將近四百筆，原來沒有說明 |
| 沒有身分的主體 | repo tools/evidence/evidence.py:68-71；repo tools/evidence/EvidenceFacts.java:444,468,490,657 | 修改 | 原寫 stack；實際寫法是 stack:<函式> 與 m:stack，另有 const |
| [] 是陣列元素或前進了整數個元素的指標，不寫索引；多個來源以直線分隔 | repo tools/evidence/EvidenceFacts.java:449-453,498-506；ghidra 0x134EE, 0x134FB, 0x134FF；run `python tools/evidence/evidence.py`，I:000134fb:1 的主體含 ptr:f:runtime_char[] | 修改 | 補上 [] 的意思；程式對每個指標加索引的運算都加 []，不看索引是變數或常數 |
| 參數、欄位與型別只是待驗證的說法；函式以參數接收欄位位移時會標錯，例 0x210D8 | ghidra 0x210C8, 0x210CE, 0x210D0, 0x210D8；run `python tools/evidence/evidence.py --out workspace/evidence_kb47`，edges.tsv 在 0x210D8 的主體是 m:f:runtime_char.pos_x[] | 修改 | 原來只寫「已知在欄位選擇器處會錯」，沒有說明欄位選擇器是什麼，補上實例 |

## L74-74 1:a4bc6e874a78

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| via 的四個值 | repo tools/evidence/evidence.py:377-385 | 保留 | |

## L78-91 12:d93dd7236710

commit：916776a2c

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 在函式本體內抽象解譯，不進入呼叫；多個形式的寫法 | repo tools/evidence/EvidenceFacts.java；repo tools/evidence/evidence.py:386-392 | 保留 | |
| 各種項的意思與拆解欄 | repo tools/evidence/EvidenceFacts.java；repo tools/evidence/evidence.py:149-164 | 修改 | 補上 O:entry: 的意思，並標出每種項在哪一欄；J 項的寫法加上暫存器，同一處會合的兩個暫存器各有自己的未知整數 |
| terms 是 G／A 項的描述 | repo tools/evidence/EvidenceFacts.java | 保留 | |
| 追蹤的指令與產生新 O 項的情形 | repo tools/evidence/EvidenceFacts.java | 保留 | |
| TOP 與 UNREACHED | repo tools/evidence/EvidenceFacts.java | 修改 | 補上 UNREACHED，並提醒 TOP 不等於沒有來源 |
| J 項的意思與限制，例 0x134F7 | ghidra 0x134EE, 0x134F5, 0x134F7, 0x134FB, 0x134FF, 0x13505；run `python tools/evidence/test_evidence.py Collection InjectedErrors Guards`，47 項中 46 項通過、1 項略過，其中 test_a_pointer_stepped_in_a_loop_keeps_its_source 核對這個形式；run 另寫的解譯器以隨機資料與隨機分支執行遊戲檔的指令，170 筆由 TOP 變成有形式的存取，每一筆算出的位址都符合形式 | 修改 | 原寫會產生 J 項，但 EvidenceFacts.java 把新狀態與同一指令先前的狀態合併，J 項一產生就變成 TOP，輸出一筆都沒有。已修正程式，文件補上 J 項不說明起點、方向與次數 |
| 分支選出的 3、0xF、0x17 寫成 4*J 與常數 3 | ghidra 0x2D3B3, 0x2D3C3, 0x2D3CA, 0x2D3CF, 0x2D3E0, 0x2D3E4, 0x2D3E9, 0x2D3EB, 0x2D3ED；run `python tools/evidence/test_evidence.py Collection InjectedErrors Guards`，test_a_choice_of_constants_and_a_counter_both_stay_in_the_form 通過 | 修改 | 新增；說明常數為什麼與指令中的不同 |

## L95-102 6:25117e848bd7

commit：873455cd0

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| addr、labels、inner、dynamic、item 的內容，只有直接位址才有 | repo tools/evidence/EvidenceFacts.java:1220-1242,1292-1303 | 保留 | |
| 封閉事實的條件見點名腳本的文件；經暫存器的形式不是封閉事實 | repo tools/rollcall/checks.md | 改成連結 | 原來重複寫了三個條件，並附上已經不成立的筆數；正本是 tools/rollcall/checks.md |

## L106-106 1:0a74aef7550e

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 位址描述的三種寫法 | repo tools/evidence/EvidenceFacts.java:261-272 | 保留 | |

## L110-111 2:c564bebd37c2

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 分組的依據、類別與不分組的 op | repo tools/evidence/evidence.py:62-67,338-366 | 修改 | 原寫「找到使用點的立即數」都分組；memaddr、memindex、dead 與 op:<p-code> 其實不分組 |
| values_seen 不是值域 | repo tools/evidence/evidence.py:346-351 | 保留 | |
| 延伸路徑最多 4 步、方向、終點與限制 | repo tools/evidence/evidence.py:68-72,403-451 | 保留 | |

## L115-121 7:8955e773e071

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 五項檢查 | repo tools/evidence/evidence.py:210-335；run `python tools/evidence/evidence.py --out workspace/evidence_kb47`，all checks passed | 修改 | 內容相同，把比對欄位的內部做法縮短 |

## 刪除

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 報告中值落在 0xA0000–0xAFFFF 的筆數是粗估 | repo tools/evidence/evidence.py:490-491 | 刪除 | 報告自己已經寫明只是值的範圍，不是種類 |
