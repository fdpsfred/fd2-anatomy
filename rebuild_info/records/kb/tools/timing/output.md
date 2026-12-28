# tools/timing/output.md

判斷者：agent
commit：9f7671644

## L5-5 1:294a29fbe9c5

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 指令與旗標 | repo tools/timing/timing.py:1175-1201；run `python tools/timing/timing.py count tests/timing/advance_rng_state.md --sides orig,rebuild`，印出 OK、exit 0 | 保留 |  |

## L7-7 1:4ad6f4ca86f3

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 第一邊是基準，其他每邊與它比對 | repo tools/timing/timing.py:1057-1080,1177 | 保留 |  |
| `--sides` 只寫名稱 | repo tools/timing/timing.py:118-149,1196 | 保留 |  |

## L8-8 1:edb5922d00bf

commit：ff7ee21ca

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 只跑這些章的戰場快照，補拍快照一律會跑 | repo tools/timing/timing.py:1192-1195 | 保留 |  |
| 一張快照都不剩時報錯結束 | repo tools/timing/timing.py；run `test_timing.py CommandTest.test_count_on_chapters_of_the_spec`：`--chapters 9` 對只有第 2～4 章的規格以 SystemExit 結束，沒有執行 `count`，`--chapters 3,9` 只跑第 3 章 | 保留 | |

## L9-9 1:f56897e5e47d

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 原版取自共用快取，`--both` 不讀也不寫 | repo tools/timing/timing.py:983-990；repo tools/emu/origout.py:89-125 | 修改 | 補上快取沒有時才執行；路徑改成連結 |

## L10-10 1:0e07f1b5de06

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| `ins`、`rep` 的算法 | repo tools/timing/CallCount.java:9-14,301-311；run 以 CallCount.java 執行自製的小段機器碼：`REP STOSB`（ECX = 3）加其他 6 條，得到 ins 7、rep 3，ECX = 0 時 rep 0 | 保留 |  |
| 一次呼叫計入它呼叫的函式 | repo tools/timing/CallCount.java:253-283；run 以 CallCount.java 執行自製的小段機器碼，被呼叫函式的 2 條算在呼叫者的 7 條中 | 保留 |  |
| 替身與例外紀錄的指令不算 | repo tools/timing/CallCount.java:284-294,304 | 修改 | 原寫「所有指令」；替身沒有執行，例外紀錄指名的指令執行但不計數 |

## L14-14 1:3b1df80ddd46

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 全部成立才是 OK、結束碼 0 | repo tools/timing/timing.py:1061-1107,1133,1201 | 保留 |  |

## L16-16 1:86f77e69e60d

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 驅動呼叫都執行到、狀態 ok、沒有未返回的呼叫 | repo tools/timing/timing.py:1066-1076；repo tools/timing/CallCount.java:329 | 修改 | 補上未返回的呼叫記在 `report.json` 的 `open`，因為畫面上不印 |

## L17-17 1:6e30dde6bb3a

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 同一指紋兩邊各只有一組計數而且相同 | repo tools/timing/timing.py:995-1019,1077-1089 | 修改 | 補上比對是逐張快照分開做的 |

## L18-18 1:0c1e705b66a6

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 每個函式至少有一個共同的指紋 | repo tools/timing/timing.py:1082-1094 | 保留 |  |

## L19-19 1:caaea5cf6939

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 例外紀錄都有被執行到 | repo tools/timing/timing.py:1095-1105 | 修改 | 路徑改成連結 |

## L21-21 1:ea32024fbfe2

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 只在一邊出現的指紋不判定，列在 `only` | repo tools/timing/timing.py:1007-1018,1112-1133 | 修改 | 原寫「報告列在 `only`」；畫面上不印，只在 `report.json`，而且最多列 6 個，總數在 `only_count` |
| 動畫相位不同是原因，例子是 `fd2_composite_battle_tile_map` | ghidra 0x11EFF-0x11F1E, 0x1210F-0x12153, 0x12164-0x1217C, 0x121CF-0x12220, 0x12258-0x1225F fd2_composite_battle_tile_map；repo tests/timing/composite_battle_frame.md | 修改 | 原寫「通常」，沒有統計依據；並寫明指紋不同的是它呼叫的圖塊繪製函式 |

## L25-33 9:4840e38af762

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| `MISMATCH` 的格式與每邊各一組時的處理 | repo tools/timing/timing.py:1008-1018,1119-1123 | 修改 | 補上畫面上最多印 4 筆；路徑改成連結 |
| `drivers.<邊>.functions` 是每個函式本身的計數 | repo tools/timing/timing.py:896-899,1071-1076；repo tools/timing/CallCount.java:296-305 | 保留 |  |
| 一邊有好幾組是指紋沒有涵蓋輸入 | repo tools/timing/timing.py:1009-1012 | 保留 |  |
| `NOTHING COMPARED` 的原因 | repo tools/timing/timing.py:509-520,1091-1094,1127-1129 | 修改 | 補上 heap 位址用 `a` 仍會不同，否則照原文改了還是不通過 |
| `maxsteps@PC` | repo tools/timing/CallCount.java:295-315；run 以 CallCount.java 執行自製的小段機器碼：空迴圈停在 maxsteps，跳到沒有內容的位址也停在 maxsteps | 修改 | 補上執行跳出程式碼時也可能是這個狀態；工具不檢查那個位址有沒有內容 |
| `swi@PC` | repo tools/timing/CallCount.java:96-104,301,312；run 以 CallCount.java 執行自製的小段機器碼：`INT 21h` 停在 swi | 保留 |  |
| `fault@PC`、`error@PC` | repo tools/timing/CallCount.java:307-317；run 以 CallCount.java 執行自製的小段機器碼：UD2、FSIN、CPUID、除以 0 都是 fault 並附原因，讀寫 0xF0000000 狀態 ok，讀到 0 | 修改 | 原寫「做不到的指令或存取」；RAM 以外的存取不會報錯 |
| `NEVER RUN` | repo tools/timing/exceptions.md | 改成連結 | 原是反引號路徑 |

## L35-35 1:13519c23d2c2

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 指令算給最近的函式入口，別的函式的結尾會算在別的函式上 | repo tools/timing/CallCount.java:296-303；ghidra 0x12193 fd2_composite_battle_tile_map；repo tests/timing/shared_epilogue.tsv | 修改 | 原寫 `report.json` 的 `functions`，但最上層的 `functions` 是比對總計，要看的是 `drivers.<邊>.functions`；「在它之下」改成位址不大於它 |
| `PC` 是執行時的線性位址 | repo tools/timing/CallCount.java:251,295-315；repo tools/timing/timing.py:822-828 | 保留 |  |

## L37-37 1:7fb053a62003

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 輸出的位置、先清空、檔案 | repo tools/timing/timing.py:1027-1041,1108,1199；repo tools/timing/timing.py:152-157；repo tools/emu/origout.py:110-117；run `python tools/timing/timing.py count tests/timing/close_cross_menu_with_slide.md --sides orig,rebuild`，exit 0，輸出資料夾正好有這些檔 | 修改 | 原來漏了 `orig_symbols.tsv` 與兩個 `.canonical` 檔 |

## L41-41 1:426f98b5091c

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| `loops` 的用途與輸出位置 | repo tools/timing/timing.py:1138-1162,1202-1214；run `python tools/timing/timing.py loops fd2_wait_for_input_with_idle`，exit 0 | 修改 | 補上需要 Ghidra、輸出檔每次覆蓋 |

## L43-43 1:391b33f4ddec

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 畫格迴圈的定義 | repo tools/timing/FrameLoops.java:269-288；repo tools/wgd/snapshot.py:36 | 保留 |  |
| CRT 的 `delay` 以 DOS 時間等待 | ghidra 0x3DCFB-0x3DD02 | 保留 |  |
| 只讀一次時間不算等待 | repo tools/timing/FrameLoops.java:269-274 | 修改 | 改寫清楚：判斷的是函式有沒有在迴圈裡讀時間 |

## L44-44 1:c8f378903d34

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| `direct` 的意思 | repo tools/timing/FrameLoops.java:300-309,315-328 | 保留 |  |
| `nested` 的意思 | repo tools/timing/FrameLoops.java:312-328；ghidra 0x117F3 fd2_game_main_loop；run `python tools/timing/timing.py loops fd2_wait_for_input_with_idle`，只列出 main 的一筆 nested | 修改 | 原寫「只能從另一個畫格迴圈裡到達」；fd2_game_main_loop 有畫格迴圈，但它在 0x117F3 的呼叫在迴圈之外 |

## L45-45 1:200ebb7934d0

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 呼叫表展開成候選，以 `~>` 與 `@位址~` 標示 | repo tools/timing/FrameLoops.java:133-157,360-377；repo tools/timing/test_timing.py:1141-1151 | 保留 |  |

## L46-46 1:7c33424fcecb

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 其他間接呼叫不追，列出個數 | repo tools/timing/FrameLoops.java:255-264；repo tools/timing/timing.py:1209-1213 | 修改 | 補上 0 個不印，而且只算迴圈本身的 |
| 落入下一個函式、跳進別的函式中段的流程不追 | repo tools/timing/FrameLoops.java；ghidra 0x1F87F fd2_load_and_fade_in_cinematic_image；ghidra 0x1F882 fd2_play_palette_fade_to_black；ghidra 0x1061B fd2_load_save_and_init_engine；ghidra 0x22BBE fd2_composite_battle_frame_zero | 修改 | 原文沒有寫；`callees` 只取呼叫，以及跳到函式入口的跳躍 |
| 「in no frame loop」能不能據以判定 | repo tools/timing/FrameLoops.java:332-336；repo tools/timing/timing.py:1205-1208 | 修改 | 原來只說直接呼叫者為 0 時不能判定；不為 0 時呼叫者自己也可能只經由間接呼叫到達，同樣不能判定 |
