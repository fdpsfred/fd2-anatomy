# params_battle_btl_init
判斷者：agent-design
審核者：agent-review
審核結果：通過

## 設計

本單位是傳給 `fd2_init_runtime_char_from_base_growth`（0x112A5，src/battle/btl_init.c）第 1 個參數的常數，共 31 筆必要候選，分布在 fd2_chapter_01_init、19 個章節結尾函式與 4 個章節事件函式。每一筆都讀過 asm：都是 `PUSH imm8` 後 `CALL 0x112a5`（或 `JMP` 到另一個函式內共用的 `CALL 0x112a5`：0x235B7 → 0x2327D、0x238D7／0x23A05／0x24E7B → 0x237C8），呼叫後 `ADD ESP,4` 清除，是唯一的參數。

callee 對這個參數的使用（0x112A5 起）：0x112CE `PUSH dword ptr [ESP+0x34]`／0x112D2 `CALL 0x4e4e8`（fd2_get_char_base_entry），0x112DE 同一個參數／0x112E2 `CALL 0x4e4d1`（fd2_get_char_growth_entry），0x1133F `MOV AL,byte ptr [ESP+0x34]` 後 0x11343、0x11346 寫進新名冊紀錄的 +0x07 `form_id` 與 +0x08 `char_id`。所以參數是角色編號，31 個值都落在 0x00–0x1F 的角色段。

本單位不新增定義，全部沿用已審核通過的 consts_char_id 在 src/include/common.h 定義的 `enum char_id`：每個呼叫點的字面值換成對應的 `CHAR_` 常數。31 個值與常數的對應（值、常數、呼叫點）：

| 值 | 常數 | 呼叫點（PUSH 位址，函式） |
| --- | --- | --- |
| 0x00 | `CHAR_SOL` | 0x327F5 fd2_chapter_01_init |
| 0x01 | `CHAR_HANNO` | 0x341E6 fd2_chapter_event_handler_00__ch1_hanno_recruit |
| 0x02 | `CHAR_TINO` | 0x231AD fd2_chapter_03_end |
| 0x03 | `CHAR_HAWAT` | 0x238D5 fd2_chapter_13_end（JMP 0x237C8） |
| 0x04 | `CHAR_ARES` | 0x32809 fd2_chapter_01_init |
| 0x05 | `CHAR_LORNA` | 0x235B5 fd2_chapter_08_end（JMP 0x2327D） |
| 0x06 | `CHAR_LAITEN` | 0x23779 fd2_chapter_10_end |
| 0x07 | `CHAR_LANCELOT` | 0x23E23 fd2_chapter_18_end |
| 0x08 | `CHAR_CELIA` | 0x230D7 fd2_chapter_02_end |
| 0x09 | `CHAR_YUNI` | 0x327FF fd2_chapter_01_init |
| 0x0A | `CHAR_MARIN` | 0x2327B fd2_chapter_05_end |
| 0x0B | `CHAR_SOPHIA` | 0x2376F fd2_chapter_10_end |
| 0x0C | `CHAR_KELLY` | 0x23387 fd2_chapter_07_end |
| 0x0D | `CHAR_BECKWITH` | 0x232A0 fd2_chapter_06_end |
| 0x0E | `CHAR_SHAN` | 0x237C6 fd2_chapter_11_end |
| 0x0F | `CHAR_SECOBANLE` | 0x23A03 fd2_chapter_15_end（JMP 0x237C8） |
| 0x10 | `CHAR_KAILAS` | 0x23CBF fd2_chapter_17_end |
| 0x11 | `CHAR_MIASTOD` | 0x23890 fd2_chapter_12_end |
| 0x12 | `CHAR_MITTI` | 0x23B48 fd2_chapter_16_end |
| 0x13 | `CHAR_RODMAN` | 0x24929 fd2_chapter_23_end |
| 0x14 | `CHAR_SARA` | 0x3528B fd2_chapter_event_handler_32__ch22_sara_recruit |
| 0x15 | `CHAR_JONAH` | 0x23E19 fd2_chapter_18_end |
| 0x16 | `CHAR_KARIS` | 0x247F2 fd2_chapter_23_end |
| 0x17 | `CHAR_ROLAND` | 0x2431A fd2_chapter_21_end |
| 0x19 | `CHAR_SHEDO` | 0x23FEF fd2_chapter_20_end |
| 0x1A | `CHAR_SAINT_KOLAS` | 0x24E6A fd2_chapter_25_end |
| 0x1B | `CHAR_BANAROSIA` | 0x35107 fd2_chapter_event_handler_2e__ch19_banarosia_recruit |
| 0x1C | `CHAR_DAKSE` | 0x240BC fd2_chapter_20_end |
| 0x1D | `CHAR_AZIMEGI` | 0x24E79 fd2_chapter_25_end（JMP 0x237C8） |
| 0x1E | `CHAR_GAIA` | 0x32813 fd2_chapter_01_init |
| 0x1F | `CHAR_WARD` | 0x357EE fd2_chapter_event_handler_3d__ch26_ward_recruit |

值 0x18（希爾法，0x24310 fd2_chapter_21_end）已由 consts_char_id 認領並套用（src/field/chend2.c 已寫 `CHAR_SYLPHA`），不在本單位的候選中。這樣 32 個角色編號中，透過這個函式加入名冊的就是全部 32 人。

## 型別、長度、邊界與依據

- 不新增型別或常數。`fd2_init_runtime_char_from_base_growth` 的參數維持 `uint32 char_id`，不加 enum 註解：consts_char_id 已決定 `enum char_id` 在 Ghidra 是 1 byte，4 byte 的參數不套用它（consts_char_id.md「設計」）。
- 號性與摺疊：`enum char_id` 的成員都是 0x00–0x87 的非負值，當成引數傳給 `uint32` 參數時轉換結果與原字面值相同，Watcom 產生的仍是 `PUSH imm8`（0x327F5 `PUSH 0x0` 等），FD2.EXE 應逐 byte 不變。
- 依據：31 個呼叫點的 `PUSH`／`CALL 0x112a5`／`ADD ESP,4`（「設計」表的位址，以及共用尾段 0x2327D-0x23282、0x237C8-0x237CD、0x247F9 → 0x24833），callee 的 0x112CE-0x112E2、0x1133F-0x11346。

## 後續事項

followups.tsv 沒有第 1 階段留給本票的線索。其他紀錄交給本單位的事項：

1. rebuild_info/records/data/consts_char_id.md「交出的事項」給 params_battle_btl_init、params_util_misc 那一則（I:00024310:0，0x24310）：已由 consts_char_id 認領為 `CHAR_SYLPHA`；該 key 現在不在本單位的候選中，src/field/chend2.c 第 251 行已是 `CHAR_SYLPHA`，本單位不再處理。
2. 同一份「交出的事項」中「其他單位候選中的角色編號」一則的 fd2_chapter_21_end 0x2431A（PUSH 0x17 後 CALL 0x112A5，`CHAR_ROLAND`）：成立。0x2431A `PUSH 0x17`、0x2431C `CALL 0x112a5`、0x24321 `ADD ESP,4`，是角色編號 0x17 羅蘭，本單位以 `CHAR_ROLAND` 認領（I:0002431a:0）。
3. rebuild_info/records/data/base_work_area_geometry.md 的決定表中 param:fd2_init_runtime_char_from_base_growth#0 值 0x18（0x24310）以「→ consts_char_id」退回：與第 1 則同一筆，已由 consts_char_id 處理。
4. rebuild_info/records/data/consts_ch16_rule.md「交出的事項」提醒 0x23B48 `PUSH 0x12` 是角色編號 `CHAR_MITTI`、不要與同值的回合門檻共用名稱：成立。0x23B48 `PUSH 0x12`、0x23B4A `CALL 0x112a5`，本單位寫成 `CHAR_MITTI`（I:00023b48:0），與 0x23A9A 的回合門檻無關。

## 重大翻案

無。

## 交出的事項

- 給第 36 張（逐函式改寫）：src/field/chevt1.c fd2_chapter_event_handler_2e__ch19_banarosia_recruit 的函式標頭（第 2126 行）`fd2_init_runtime_char_from_base_growth(0x1B)` 可改寫成 `CHAR_BANAROSIA`（依據 0x35107）；本單位不動函式標頭，因為標頭要與 Ghidra plate 一起改。

## 套用

src/ 修改只把字面值換成 `enum char_id` 的常數名，不新增定義，FD2.EXE 應逐 byte 不變。`enum char_id` 已在 HEAD 的 src/include/common.h，五個檔都經由 `fd2.h` 取得（chend2.c、chevt1.c、chevt2.c、chend1.c 已在使用 `CHAR_` 常數）。行號是 HEAD 的行號，以引號中的原文定位。

1. `src/field/chinit.c` fd2_chapter_01_init：
   - 第 139 行 `fd2_init_runtime_char_from_base_growth(0);` → `fd2_init_runtime_char_from_base_growth(CHAR_SOL);`
   - 第 140 行 `fd2_init_runtime_char_from_base_growth(9);` → `fd2_init_runtime_char_from_base_growth(CHAR_YUNI);`
   - 第 141 行 `fd2_init_runtime_char_from_base_growth(4);` → `fd2_init_runtime_char_from_base_growth(CHAR_ARES);`
   - 第 142 行 `fd2_init_runtime_char_from_base_growth(0x1e);` → `fd2_init_runtime_char_from_base_growth(CHAR_GAIA);`
2. `src/field/chend1.c`：
   - fd2_chapter_02_end 第 92 行 `fd2_init_runtime_char_from_base_growth(8);` → `fd2_init_runtime_char_from_base_growth(CHAR_CELIA);`
   - fd2_chapter_03_end 第 144 行 `fd2_init_runtime_char_from_base_growth(2);` → `fd2_init_runtime_char_from_base_growth(CHAR_TINO);`
   - fd2_chapter_05_end 第 218 行 `fd2_init_runtime_char_from_base_growth(10);` → `fd2_init_runtime_char_from_base_growth(CHAR_MARIN);`
   - fd2_chapter_06_end 第 245 行 `fd2_init_runtime_char_from_base_growth(0xd);` → `fd2_init_runtime_char_from_base_growth(CHAR_BECKWITH);`
   - fd2_chapter_07_end 第 302 行 `fd2_init_runtime_char_from_base_growth(0xc);` → `fd2_init_runtime_char_from_base_growth(CHAR_KELLY);`
   - fd2_chapter_08_end 第 371 行 `fd2_init_runtime_char_from_base_growth(5);` → `fd2_init_runtime_char_from_base_growth(CHAR_LORNA);`
   - fd2_chapter_10_end 第 491 行 `fd2_init_runtime_char_from_base_growth(0xb);` → `fd2_init_runtime_char_from_base_growth(CHAR_SOPHIA);`
   - fd2_chapter_10_end 第 492 行 `fd2_init_runtime_char_from_base_growth(6);` → `fd2_init_runtime_char_from_base_growth(CHAR_LAITEN);`
   - fd2_chapter_11_end 第 521 行 `fd2_init_runtime_char_from_base_growth(0xe);` → `fd2_init_runtime_char_from_base_growth(CHAR_SHAN);`
   - fd2_chapter_12_end 第 573 行 `fd2_init_runtime_char_from_base_growth(0x11);` → `fd2_init_runtime_char_from_base_growth(CHAR_MIASTOD);`
   - fd2_chapter_13_end 第 606 行 `fd2_init_runtime_char_from_base_growth(3);` → `fd2_init_runtime_char_from_base_growth(CHAR_HAWAT);`
   - fd2_chapter_15_end 第 698 行 `fd2_init_runtime_char_from_base_growth(0xf);` → `fd2_init_runtime_char_from_base_growth(CHAR_SECOBANLE);`
   - fd2_chapter_17_end 第 776 行 `fd2_init_runtime_char_from_base_growth(0x10);` → `fd2_init_runtime_char_from_base_growth(CHAR_KAILAS);`
   - fd2_chapter_18_end 第 844 行 `fd2_init_runtime_char_from_base_growth(0x15);` → `fd2_init_runtime_char_from_base_growth(CHAR_JONAH);`
   - fd2_chapter_18_end 第 845 行 `fd2_init_runtime_char_from_base_growth(7);` → `fd2_init_runtime_char_from_base_growth(CHAR_LANCELOT);`
   - fd2_chapter_16_end 第 918 行 `fd2_init_runtime_char_from_base_growth(0x12);` → `fd2_init_runtime_char_from_base_growth(CHAR_MITTI);`
3. `src/field/chend2.c`：
   - fd2_chapter_20_end 第 120 行 `fd2_init_runtime_char_from_base_growth(0x19);` → `fd2_init_runtime_char_from_base_growth(CHAR_SHEDO);`
   - fd2_chapter_20_end 第 136 行 `fd2_init_runtime_char_from_base_growth(0x1C);` → `fd2_init_runtime_char_from_base_growth(CHAR_DAKSE);`
   - fd2_chapter_21_end 第 252 行 `fd2_init_runtime_char_from_base_growth(0x17);` → `fd2_init_runtime_char_from_base_growth(CHAR_ROLAND);`（第 251 行的 `CHAR_SYLPHA` 不動）
   - fd2_chapter_23_end 第 414 行 `fd2_init_runtime_char_from_base_growth(0x16);` → `fd2_init_runtime_char_from_base_growth(CHAR_KARIS);`
   - fd2_chapter_23_end 第 428 行 `fd2_init_runtime_char_from_base_growth(0x13);` → `fd2_init_runtime_char_from_base_growth(CHAR_RODMAN);`
   - fd2_chapter_25_end 第 559 行 `fd2_init_runtime_char_from_base_growth(0x1A);` → `fd2_init_runtime_char_from_base_growth(CHAR_SAINT_KOLAS);`
   - fd2_chapter_25_end 第 564 行 `fd2_init_runtime_char_from_base_growth(0x1D);` → `fd2_init_runtime_char_from_base_growth(CHAR_AZIMEGI);`
4. `src/field/chevt1.c`：
   - fd2_chapter_event_handler_00__ch1_hanno_recruit 第 164 行 `fd2_init_runtime_char_from_base_growth(1);` → `fd2_init_runtime_char_from_base_growth(CHAR_HANNO);`
   - fd2_chapter_event_handler_2e__ch19_banarosia_recruit 第 2143 行 `fd2_init_runtime_char_from_base_growth(0x1B);` → `fd2_init_runtime_char_from_base_growth(CHAR_BANAROSIA);`（第 2126 行函式標頭中的同一段文字不動，見「交出的事項」）
5. `src/field/chevt2.c`：
   - fd2_chapter_event_handler_32__ch22_sara_recruit 第 148 行 `fd2_init_runtime_char_from_base_growth(0x14);` → `fd2_init_runtime_char_from_base_growth(CHAR_SARA);`
   - fd2_chapter_event_handler_3d__ch26_ward_recruit 第 698 行 `fd2_init_runtime_char_from_base_growth(0x1F);` → `fd2_init_runtime_char_from_base_growth(CHAR_WARD);`
6. 不改的地方：src/battle/btl_init.c 與 src/include/battle.h 的函式宣告（參數維持 `uint32 char_id`）；src/field/chevt1.c 第 2126 行的函式標頭。
7. tests/ 沒有呼叫這個函式，不需要改。FD2.EXE 預期逐 byte 不變，以 `apply.py gate` 判定（應為 identical）；任何一項使 FD2.EXE 改變時，還原那一項並回報，不自行改寫。

### 手動

- 無。

## Ghidra 標籤

| 位址 | 標籤 | 處置 | src/ 寫法 | 依據 |
| --- | --- | --- | --- | --- |

## 決定

| 位置 | 值 | 筆數 | src/ 寫法 | 依據 | 說明 |
| --- | --- | --- | --- | --- | --- |
| param:fd2_init_runtime_char_from_base_growth#0 | 0x0 | 1 | CHAR_SOL | 000327f5, 000327f7, 0001133f-00011346 | 角色編號 0 索爾 |
| param:fd2_init_runtime_char_from_base_growth#0 | 0x1 | 1 | CHAR_HANNO | 000341e6, 000341e8, 0001133f-00011346 | 角色編號 1 哈諾 |
| param:fd2_init_runtime_char_from_base_growth#0 | 0x2 | 1 | CHAR_TINO | 000231ad, 000231af, 0001133f-00011346 | 角色編號 2 鐵諾 |
| param:fd2_init_runtime_char_from_base_growth#0 | 0x3 | 1 | CHAR_HAWAT | 000238d5, 000238d7, 000237c8 | 角色編號 3 哈瓦特（JMP 進共用的 CALL） |
| param:fd2_init_runtime_char_from_base_growth#0 | 0x4 | 1 | CHAR_ARES | 00032809, 0003280b, 0001133f-00011346 | 角色編號 4 亞雷斯 |
| param:fd2_init_runtime_char_from_base_growth#0 | 0x5 | 1 | CHAR_LORNA | 000235b5, 000235b7, 0002327d | 角色編號 5 洛娜（JMP 進共用的 CALL） |
| param:fd2_init_runtime_char_from_base_growth#0 | 0x6 | 1 | CHAR_LAITEN | 00023779, 0002377b, 0001133f-00011346 | 角色編號 6 萊汀 |
| param:fd2_init_runtime_char_from_base_growth#0 | 0x7 | 1 | CHAR_LANCELOT | 00023e23, 00023e25, 0001133f-00011346 | 角色編號 7 蘭斯洛特 |
| param:fd2_init_runtime_char_from_base_growth#0 | 0x8 | 1 | CHAR_CELIA | 000230d7, 000230d9, 0001133f-00011346 | 角色編號 8 希莉亞 |
| param:fd2_init_runtime_char_from_base_growth#0 | 0x9 | 1 | CHAR_YUNI | 000327ff, 00032801, 0001133f-00011346 | 角色編號 9 悠妮 |
| param:fd2_init_runtime_char_from_base_growth#0 | 0xa | 1 | CHAR_MARIN | 0002327b, 0002327d, 0001133f-00011346 | 角色編號 0xA 瑪琳 |
| param:fd2_init_runtime_char_from_base_growth#0 | 0xb | 1 | CHAR_SOPHIA | 0002376f, 00023771, 0001133f-00011346 | 角色編號 0xB 索菲亞 |
| param:fd2_init_runtime_char_from_base_growth#0 | 0xc | 1 | CHAR_KELLY | 00023387, 00023389, 0001133f-00011346 | 角色編號 0xC 凱麗 |
| param:fd2_init_runtime_char_from_base_growth#0 | 0xd | 1 | CHAR_BECKWITH | 000232a0, 000232a2, 0001133f-00011346 | 角色編號 0xD 貝克威 |
| param:fd2_init_runtime_char_from_base_growth#0 | 0xe | 1 | CHAR_SHAN | 000237c6, 000237c8, 0001133f-00011346 | 角色編號 0xE 珊 |
| param:fd2_init_runtime_char_from_base_growth#0 | 0xf | 1 | CHAR_SECOBANLE | 00023a03, 00023a05, 000237c8 | 角色編號 0xF 塞可邦勒（JMP 進共用的 CALL） |
| param:fd2_init_runtime_char_from_base_growth#0 | 0x10 | 1 | CHAR_KAILAS | 00023cbf, 00023cc1, 0001133f-00011346 | 角色編號 0x10 凱拉斯 |
| param:fd2_init_runtime_char_from_base_growth#0 | 0x11 | 1 | CHAR_MIASTOD | 00023890, 00023892, 0001133f-00011346 | 角色編號 0x11 米亞斯多德 |
| param:fd2_init_runtime_char_from_base_growth#0 | 0x12 | 1 | CHAR_MITTI | 00023b48, 00023b4a, 0001133f-00011346 | 角色編號 0x12 蜜蒂 |
| param:fd2_init_runtime_char_from_base_growth#0 | 0x13 | 1 | CHAR_RODMAN | 00024929, 0002492b, 0001133f-00011346 | 角色編號 0x13 羅德曼 |
| param:fd2_init_runtime_char_from_base_growth#0 | 0x14 | 1 | CHAR_SARA | 0003528b, 0003528d, 0001133f-00011346 | 角色編號 0x14 莎拉 |
| param:fd2_init_runtime_char_from_base_growth#0 | 0x15 | 1 | CHAR_JONAH | 00023e19, 00023e1b, 0001133f-00011346 | 角色編號 0x15 約拿 |
| param:fd2_init_runtime_char_from_base_growth#0 | 0x16 | 1 | CHAR_KARIS | 000247f2, 000247f4, 0001133f-00011346 | 角色編號 0x16 卡里斯 |
| param:fd2_init_runtime_char_from_base_growth#0 | 0x17 | 1 | CHAR_ROLAND | 0002431a, 0002431c, 0001133f-00011346 | 角色編號 0x17 羅蘭 |
| param:fd2_init_runtime_char_from_base_growth#0 | 0x19 | 1 | CHAR_SHEDO | 00023fef, 00023ff1, 0001133f-00011346 | 角色編號 0x19 謝多 |
| param:fd2_init_runtime_char_from_base_growth#0 | 0x1a | 1 | CHAR_SAINT_KOLAS | 00024e6a, 00024e6c, 0001133f-00011346 | 角色編號 0x1A 聖寇拉斯 |
| param:fd2_init_runtime_char_from_base_growth#0 | 0x1b | 1 | CHAR_BANAROSIA | 00035107, 00035109, 0001133f-00011346 | 角色編號 0x1B 巴拿羅西亞 |
| param:fd2_init_runtime_char_from_base_growth#0 | 0x1c | 1 | CHAR_DAKSE | 000240bc, 000240be, 0001133f-00011346 | 角色編號 0x1C 達克塞 |
| param:fd2_init_runtime_char_from_base_growth#0 | 0x1d | 1 | CHAR_AZIMEGI | 00024e79, 00024e7b, 000237c8 | 角色編號 0x1D 亞齊梅吉（JMP 進共用的 CALL） |
| param:fd2_init_runtime_char_from_base_growth#0 | 0x1e | 1 | CHAR_GAIA | 00032813, 00032815, 0001133f-00011346 | 角色編號 0x1E 蓋亞 |
| param:fd2_init_runtime_char_from_base_growth#0 | 0x1f | 1 | CHAR_WARD | 000357ee, 000357f0, 0001133f-00011346 | 角色編號 0x1F 渥德 |

## 個別決定

| key | src/ 寫法 | 說明 |
| --- | --- | --- |

## 紀錄對應

| key | src/ 寫法 | 說明 |
| --- | --- | --- |
| I:000230d7:0 | CHAR_CELIA | 角色編號 8 希莉亞 |
| I:000231ad:0 | CHAR_TINO | 角色編號 2 鐵諾 |
| I:0002327b:0 | CHAR_MARIN | 角色編號 0xA 瑪琳 |
| I:000232a0:0 | CHAR_BECKWITH | 角色編號 0xD 貝克威 |
| I:00023387:0 | CHAR_KELLY | 角色編號 0xC 凱麗 |
| I:000235b5:0 | CHAR_LORNA | 角色編號 5 洛娜（JMP 進共用的 CALL） |
| I:0002376f:0 | CHAR_SOPHIA | 角色編號 0xB 索菲亞 |
| I:00023779:0 | CHAR_LAITEN | 角色編號 6 萊汀 |
| I:000237c6:0 | CHAR_SHAN | 角色編號 0xE 珊 |
| I:00023890:0 | CHAR_MIASTOD | 角色編號 0x11 米亞斯多德 |
| I:000238d5:0 | CHAR_HAWAT | 角色編號 3 哈瓦特（JMP 進共用的 CALL） |
| I:00023a03:0 | CHAR_SECOBANLE | 角色編號 0xF 塞可邦勒（JMP 進共用的 CALL） |
| I:00023b48:0 | CHAR_MITTI | 角色編號 0x12 蜜蒂 |
| I:00023cbf:0 | CHAR_KAILAS | 角色編號 0x10 凱拉斯 |
| I:00023e19:0 | CHAR_JONAH | 角色編號 0x15 約拿 |
| I:00023e23:0 | CHAR_LANCELOT | 角色編號 7 蘭斯洛特 |
| I:00023fef:0 | CHAR_SHEDO | 角色編號 0x19 謝多 |
| I:000240bc:0 | CHAR_DAKSE | 角色編號 0x1C 達克塞 |
| I:0002431a:0 | CHAR_ROLAND | 角色編號 0x17 羅蘭 |
| I:000247f2:0 | CHAR_KARIS | 角色編號 0x16 卡里斯 |
| I:00024929:0 | CHAR_RODMAN | 角色編號 0x13 羅德曼 |
| I:00024e6a:0 | CHAR_SAINT_KOLAS | 角色編號 0x1A 聖寇拉斯 |
| I:00024e79:0 | CHAR_AZIMEGI | 角色編號 0x1D 亞齊梅吉（JMP 進共用的 CALL） |
| I:000327f5:0 | CHAR_SOL | 角色編號 0 索爾 |
| I:000327ff:0 | CHAR_YUNI | 角色編號 9 悠妮 |
| I:00032809:0 | CHAR_ARES | 角色編號 4 亞雷斯 |
| I:00032813:0 | CHAR_GAIA | 角色編號 0x1E 蓋亞 |
| I:000341e6:0 | CHAR_HANNO | 角色編號 1 哈諾 |
| I:00035107:0 | CHAR_BANAROSIA | 角色編號 0x1B 巴拿羅西亞 |
| I:0003528b:0 | CHAR_SARA | 角色編號 0x14 莎拉 |
| I:000357ee:0 | CHAR_WARD | 角色編號 0x1F 渥德 |
