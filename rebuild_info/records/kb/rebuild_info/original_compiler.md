# rebuild_info/original_compiler.md

判斷者：agent
commit：54f0aa113

## L3-5 3:cfeb132f746b

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 數字由 tools/compiler_id/ 產生，含重建版的數字量自 c7ec6828 | repo tools/compiler_id/_index.md；run 以 c7ec6828 的 src/ 建置的目的檔重算，三節的數字全部重現 | 保留 |  |
| 比較各函式的寫法時用的是當時的 src/ | commit d7c35073e；commit fba2ca86b | 保留 |  |

## L9-21 13:ef18008d93a4

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 帶探測的函式由 WPP386 產生、沒有 WCC386 的特徵 | run 以 c7ec6828 的 src/ 建置的目的檔重算：迴圈排列 100／0／100、窄比較 0／209／0，原版的 189 個函式有 WPP386 的特徵、0 個有 WCC386 的 | 保留 |  |
| 版本：9.5 排除，a／b／c 分不出；CRT 是 9.5a | run 以 c7ec6828 的 src/ 建置的目的檔重算，四個版本的相同函式數與距離相符；repo rebuild_info/crt/fid_match.md | 改成連結 | 原來是純文字路徑，改成連到「版本是 9.5a」一節 |
| 編譯選項、記憶體模型、浮點選項 | run 以 c7ec6828 的 src/ 建置的目的檔重算，9 組附加選項的結果相符；run `python tools/compiler_id/memmodel.py orig`，60 個函式有字串指令、0 個載入 ES；run `python tools/compiler_id/fpmodel.py order`，exit 0 | 保留 |  |
| 原始碼語言是 C 風格 | run `python tools/compiler_id/traces.py`，沒有 C++ 執行期的痕跡 | 保留 |  |
| 91 個沒有探測的函式：68 個手寫組語、23 個片段 | repo tools/compiler_id/data/no_probe.tsv；run `python tools/compiler_id/noprobe.py rollcall`，相符 | 保留 |  |
| 43 個手寫組語函式的宣告；DLLLOAD.C 模組；CRT 與 AIL 不在範圍內 | repo tools/compiler_id/data/asm_decl.tsv；ghidra 0x36107-0x36AE6；run 逐函式比對目前建置的 DLLLOAD.OBJ，18 個函式距離 0 | 保留 |  |

## L23-25 3:37a74f3ba7f7

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 遊戲檔用 WPP386，dllload.c 用 WCC386 加 -4s | repo rebuild_info/link/wlink_settings.md | 改成連結 | 原來是純文字路徑 |
| 541 個中 170 個相同，距離總和 20680 | run 以 c7ec6828 的 src/ 建置的目的檔重算，相符 | 保留 |  |

## L27-29 3:079609c1103c

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| WCL386 依副檔名選編譯器，四個版本相同 | run 讀 driver.py 四個版本的編譯輸出：`.c` 是 WCC386，`.cpp`、`.cc`、`.cxx` 是 WPP386；repo tools/compiler_id/driver.py | 保留 |  |
| 執行檔中沒有原始檔名 | run 掃描 FD2.EXE 全部字串，沒有原始檔名的形狀 | 保留 |  |

## L33-36 4:53092ff5ae87

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 541 個帶探測、91 個不帶 | run 逐函式讀 FD2.LE 的開頭，541 與 91 | 保留 |  |
| 比較用的旗標與 -ms 的理由 | repo tools/compiler_id/compile.py；repo tools/compiler_id/omf.py；run WCC386 的 flat 目的檔有 16 個被 omf.functions 拒絕（例如 ANISPELL.OBJ） | 保留 |  |

## L38-40 3:c3a9eb720e9b

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| src/ 不用 C++ 不允許的寫法 | repo rebuild_info/src_conventions.md | 改成連結 | 原來是純文字路徑 |
| chend2.c 在區塊中間宣告變數，WCC386 不接受 | src src/field/chend2.c:1-1259；run 以 WCC386 編譯 64 個檔，只有 field/chend2.c 失敗 | 保留 |  |

## L44-45 2:67afc1c1f884

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| WCC386 只存一份、WPP386 每用一次存一份，36 組選項都是 | repo tools/compiler_id/micro/strings.c；run `python tools/compiler_id/micro.py strings --show --no-build`，相符 | 保留 |  |

## L47-53 7:ab10d05f8e01

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 五個字串在原版與兩個編譯器的份數 | run 數 FD2.LE 的字串；run 以 c7ec6828 的 src/ 建置的目的檔重算，五列全部相符 | 保留 |  |

## L55-57 3:0d91384c6fd9

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 四個檔的字串序列在原版連續出現，save.c 的在 0x5026C | ghidra 0x5026C；run 以 WPP386 目的檔的 CONST 段搜尋 FD2.LE | 保留 |  |
| LX 只有一份 | ghidra 0x502F0；run 數 FD2.LE 的字串，1 份 | 保留 |  |
| 1995 年初版的份數相同 | ext 1995 年初版的 FD2.EXE，五個字串與 LX 的份數相同 | 保留 |  |

## L61-61 1:f2944a081d5a

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| WPP386 有這種迴圈排列 | repo tools/compiler_id/micro/loops.c；run `python tools/compiler_id/micro.py loops --show --no-build`，for 迴圈有 continue 時出現 | 保留 |  |

## L63-70 8:ffd59f9239f0

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 排列的樣子 | ghidra 0x205BE fd2_check_battle_end_condition；run `python tools/compiler_id/micro.py loops --show --no-build`，順序相同 | 保留 |  |

## L72-75 4:ca1223a6c8e2

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 兩種形狀的處數與函式數 | run 以 c7ec6828 的 src/ 建置的目的檔重算，100／0／100 與 135／0／129，函式數相符 | 保留 |  |

## L77-77 1:4d7de82557aa

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 34 種寫法、36 組選項 | repo tools/compiler_id/micro/loops.c；repo tools/compiler_id/micro.py | 保留 |  |

## L79-83 5:2cdb7d1720ac

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 有最佳化時產生不出來 | run 讀 loops.c 的 36 組 WCC386 目的檔，都沒有 | 保留 |  |
| 關閉最佳化時只有原始碼寫成這個形狀才有 | run 同一次讀取：-od、-d2、-d3、-od -d2 有 `for (;;)` 與 goto 兩個函式，-d2 -ox 只有 goto 的函式 | 修改 | 原來沒有寫 `-d2 -ox` 併用時 goto 手寫的迴圈也會出現 |
| 整份以 -od、-d2 編譯的距離倍數；-ox 的 4 處 | run 以 c7ec6828 的 src/ 建置的目的檔重算，1.97、2.08、2.25、2.38 倍，-ox 有 4 處 | 保留 |  |

## L85-85 1:d4657f1297c3

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 整份 src/ 以 WCC386 編譯都是 0 處 | run 以 c7ec6828 的 src/ 建置的目的檔重算，四個版本與 9 組選項都是 0 | 保留 |  |

## L89-89 1:014d3387ff0f

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 比較的範圍 | repo tools/compiler_id/micro/compare.c | 保留 |  |

## L91-95 5:86d7e8f06b4d

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 窄 0／209／0、寬 190／7／167、零值 137／2／159 | run 以 c7ec6828 的 src/ 建置的目的檔重算，相符 | 保留 |  |

## L97-97 1:e4bc921be459

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 3 處窄比較在手寫組語函式 | run 掃描 91 個沒有探測的函式，3 處都在 no_probe.tsv 判為 asm 的函式 | 保留 |  |

## L99-99 1:0e57c89363ee

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 說明下列各點 | repo tools/compiler_id/micro/compare.c | 保留 |  |

## L101-105 5:d23f112b0279

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 兩個編譯器各在什麼寫法產生寬、窄 | repo tools/compiler_id/micro/compare.c；run `python tools/compiler_id/micro.py compare --show --no-build`，相符 | 保留 |  |
| 327 處 | run 190 加 137 | 保留 |  |

## L109-109 1:e364c49a4d61

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 距離的定義 | repo tools/compiler_id/cid.py | 保留 |  |

## L111-115 5:5f49719e59a4

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 145／168、24149／20690、60／230 | run 以 c7ec6828 的 src/ 建置的目的檔重算，相符 | 保留 |  |

## L117-118 2:17d5b5e03052

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 251、139、300；flat 與 -ms 只有 5 個函式不同 | run 以 c7ec6828 的 src/ 建置的目的檔重算，相符 | 保留 |  |

## L120-120 1:728bacc57e35

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 迴圈與入口分開的規則，22 或 23 組選項 | repo tools/compiler_id/micro/runon.c；repo tools/compiler_id/micro/runlate.c；run 讀兩個小型測試的目的檔，23 與 22 組 | 保留 |  |
| 原版兩個這樣的函式 | ghidra 0x205BE；ghidra 0x2067D-0x206C4；ghidra 0x1F882；ghidra 0x1F503-0x1F524 | 保留 |  |

## L122-122 1:1269eb9e004c

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 改定義順序後排列與原版相同 | run 讀 btl_turn.c 副本兩種定義順序的目的檔：距離都是 0，後定義的排成包裝函式、入口、另一個函式、迴圈；ghidra 0x205B4 fd2_check_battle_end_default_handler；src src/battle/btl_turn.c:358-378 fd2_check_battle_end_condition | 保留 |  |
| 原始碼的定義順序 | infer 由上面的實驗推得，正文寫明是推論 | 保留 |  |

## L124-126 3:c901a0cb1794

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 60 個逐一讀過、前四類 22 個、後兩類 38 個 | repo tools/compiler_id/data/nearer_wcc.tsv；run 統計各類筆數 | 保留 |  |

## L128-135 8:a535541122d1

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 六種成因的函式數與說明 | repo tools/compiler_id/data/nearer_wcc.tsv；run 統計 15、4、1、2、11、27；run `python tools/compiler_id/micro.py enums --show --no-build`，遮罩與常數寬度的說法相符 | 保留 |  |
| enum 常數的規定 | repo rebuild_info/src_conventions.md | 改成連結 | enum 常數的規定改成連到 src_conventions.md 的「列舉、旗標與常數」 |

## L137-138 2:a88cb2d332c1

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 2128 段：881、356、15、876 | run 以 c7ec6828 的 src/ 建置的目的檔重算，相符 | 保留 |  |

## L140-159 20:53031ee0bd37

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 18 類的出現次數與差異段 | run 以 c7ec6828 的 src/ 建置的目的檔重算，逐列相符 | 保留 |  |

## L161-163 3:1ebae8af6310

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 三類的成因與各數字 | run 以 c7ec6828 的 src/ 建置的目的檔重算，相符；repo tools/compiler_id/micro/enums.c | 保留 |  |

## L167-169 3:7c21bf8cd873

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 189 個有 WPP386 的特徵、0 個有 WCC386 的；最長的一段 29 個 | run 以 c7ec6828 的 src/ 建置的目的檔重算，依位址排列後相符，範圍 0x34E90 起 2650 byte | 保留 |  |
| 這一段兩個編譯器的輸出大多相同 | ghidra 0x34E90 fd2_chapter_event_handler_0d__ch15_ai_ctrl；run 比較兩個編譯器的目的檔：不同的函式各差 3 到 9 條；run `python tools/compiler_id/survey.py --runs`，這一段沒有任何一邊的特徵 | 修改 | 原寫這些函式「都是只有函式呼叫」、兩個編譯器的輸出相同；其實也有比較與計算，而且有幾個函式兩邊差 3 到 9 條指令。無從分辨的理由是原版這一段沒有任何一個編譯器獨有的特徵 |

## L173-177 5:3ac3b9595bed

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 530、429、427、11、4、2 | run 以 c7ec6828 的 src/ 建置的目的檔重算，相符 | 保留 |  |
| const 區段不能拿來對照 | repo tools/compiler_id/micro/model.c；repo rebuild_info/src_conventions.md | 保留 |  |
| 只有含 main 的模組要求 plib3s，沒有取用它的模組 | run 讀目前的 64 個目的檔，只有 LIFEMAIN.OBJ 要求 clib3s 與 plib3s；run 讀 wlink map，沒有 PLIB3S 的模組 | 保留 |  |

## L181-181 1:3c00bbe93433

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 都加 -ms | repo tools/compiler_id/compile.py | 保留 |  |

## L183-188 6:73ac76b34142

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 四列的數字 | run 以 c7ec6828 的 src/ 建置的目的檔重算，相符 | 保留 |  |

## L190-194 5:10c2fb00c103

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 136、16、0、19、28、11 對 5、12 對 11 | run 以 c7ec6828 的 src/ 建置的目的檔重算，相符 | 保留 |  |
| CRT 只吻合 9.5a | repo rebuild_info/crt/fid_match.md | 改成連結 | 原來是純文字路徑 |
| 沒有驗證 10.0 以後 | infer 本機沒有這些版本，正文寫明沒有驗證 | 保留 |  |

## L196-206 11:7434ad7c7772

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 九列的相同數與距離 | run 以 c7ec6828 的 src/ 建置的目的檔重算，相符 | 保留 |  |

## L208-210 3:5f5130f8d217

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 432 個、490 處 | run 以 c7ec6828 的 src/ 建置的目的檔重算，相符 | 保留 |  |

## L214-215 2:0a5dbfcc6876

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| flat 是預設，不給 -m 與 -mf 逐 byte 相同 | repo tools/compiler_id/memmodel.py；run `python tools/compiler_id/memmodel.py micro --no-build`，兩個編譯器都相同 | 保留 |  |

## L217-217 1:f4613454d86e

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 38 個函式 | repo tools/compiler_id/micro/model.c；run `python tools/compiler_id/memmodel.py micro --no-build`，目的檔有 38 個函式 | 保留 |  |

## L219-228 10:b21cf8d57f6c

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 各列的差別 | repo tools/compiler_id/micro/model.c；run `python tools/compiler_id/memmodel.py micro --no-build`，逐列相符 | 保留 |  |

## L230-232 3:65329a3927f2

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 字串指令的來源 | repo tools/compiler_id/micro/model.c；run `python tools/compiler_id/memmodel.py micro --no-build`，strcpy 只有 WCC386 展開成字串指令 | 修改 | 原來把 strcpy 的展開寫成兩個編譯器都有，WPP386 沒有 |
| 36 組選項中只有 -mf 讓載入 ES 的函式數變成 0 | run 以 memmodel.py matrix 的讀取部分重讀 72 個目的檔：兩個編譯器都只有 -mf 是 0，WPP386 有 4 組不能讀、-zu 編不過 | 保留 |  |

## L234-234 1:52aee8d2921a

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 564 個：541 加 23 | repo tools/compiler_id/data/no_probe.tsv；run `python tools/compiler_id/memmodel.py orig`，564 個 | 保留 |  |

## L236-241 6:3133acb64ad6

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 60 個、67／90／27／37 條、0、0、0 | run `python tools/compiler_id/memmodel.py orig`，相符 | 保留 |  |

## L243-245 3:b48290b2faca

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 遊戲函式是 flat 模型 | run `python tools/compiler_id/memmodel.py orig`，0 個載入 ES | 保留 |  |
| 其他函式載入 ES 的處數與位置 | ghidra 0x3780F strlen；ghidra 0x3CBE7 memcpy；ghidra 0x4762A div；ghidra 0x3FCF4 _asctime；run `python tools/compiler_id/memmodel.py orig`，83 處、40 個函式，只有 CRT 與音效程式庫 | 修改 | 原寫 79 處、33 個函式，而且把手寫組語也列進去；手寫組語的遊戲函式沒有一個載入 ES |

## L247-247 1:164cc67dc845

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 標示下列兩項 | repo tools/compiler_id/memmodel.py | 保留 |  |

## L249-251 3:eae086ac4ce9

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 程式碼物件中的資料只有 DLLLOAD.C 的 8 byte | ghidra 0x360FF-0x36106；repo rebuild_info/link/code_coverage.md | 改成連結 | 原來是純文字路徑 |
| 預設程式庫與 FLAT 群組 | run `python tools/compiler_id/memmodel.py micro --no-build`，要求的程式庫相同 | 保留 |  |

## L253-253 1:3bf2d3827df8

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 同一個小型測試 | repo tools/compiler_id/micro/model.c | 保留 |  |

## L255-261 7:d5c5aafa75cd

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 五列的指令與資料的位置 | repo tools/compiler_id/micro/model.c；run 反組譯兩個編譯器的 flat 目的檔中 m_kfold、m_gfold、m_init_byte4、m_init_byte3、m_init_byte1，相符 | 保留 |  |

## L263-264 2:f61b6e23493f

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 都不給 -m；src/ 不定義不是陣列的 const 全域 | repo rebuild_info/src_conventions.md | 改成連結 | 原來是純文字路徑 |

## L268-268 1:8136898f588a

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 差別只在符號與程式庫；原版有 387 模擬器 | repo tools/compiler_id/fpmodel.py；ghidra 0x45E67 crt_emu387_install；commit 160bcf878 | 保留 |  |

## L270-270 1:c61c932d849c

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 兩個編譯器結果相同 | run `python tools/compiler_id/fpmodel.py options`，exit 0：含浮點運算的目的檔，WCC386 與 WPP386 在四種選項下的引用與程式庫都相同；repo tools/compiler_id/fpmodel.py | 保留 |  |

## L272-277 6:9db2c48d8f0e

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 四列 | run `python tools/compiler_id/fpmodel.py options`，exit 0，逐列相符；run 讀它的目的檔，指令逐列相符；repo tools/compiler_id/fpmodel.py | 保留 |  |

## L279-280 2:0894ea3c9917

commit：0fe6adac5

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 63 個檔兩種選項的內容相同，6 個多引用 __init_387_emulator | repo tools/compiler_id/micro/fpdata.c；repo tools/compiler_id/micro/fpnone.c；run 逐檔比對 64 對目的檔，只有 ANISUMMN、BATTLE、BTLAISC、RNDSCENE、SPELLCIN、SPELLEFF 多這個引用，刪去的 `crt/crt.c` 不在這 6 個之內 | 修改 | 原寫 64 個檔；`crt/crt.c` 已從 `src/` 移除 |

## L282-283 2:7af2c4526386

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 連結次序的規則與模組數 | run `python tools/compiler_id/fpmodel.py order`，exit 0，147 個模組的順序與 map 相同；repo rebuild_info/link/wlink_settings.md | 修改 | 原寫 142 個模組；也沒有提到連結指令檔以 reference 指定的符號最先解析 |

## L285-290 6:1243fd3ab024

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 四列的位址與模組 | ghidra 0x3C964；ghidra 0x3CBCC；ghidra 0x3CBD6-0x3D095；ghidra 0x3D270；run `python tools/compiler_id/fpmodel.py order`，次序相符 | 保留 |  |

## L292-292 1:093987ae4f83

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| DLLLOAD.C 模組自 0x360FF 起，以目的檔連結 | ghidra 0x360FF-0x36106；ghidra 0x36107 DLL_read | 修改 | 原寫「DLLLOAD.C 的函式自 0x360FF 起」；那裡先是 8 byte 的資料，第一個函式在 0x36107 |

## L294-294 1:03a5e4fd6a0a

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 掃描方式 | run 掃描 FD2.LE 全部函式的 x87 指令 | 保留 |  |

## L296-303 8:d4ec62c599dc

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 遊戲有 8 個函式含 x87 | ghidra 0x26E39 fd2_tick_cast_anim_thunderclap；run 掃描全部遊戲函式，正是這 8 個 | 修改 | 刪去「一個編譯單位」：整個遊戲是否只有一個編譯單位只是推論，這一列用不到它 |
| DLLLOAD.C 與 AIL 沒有 x87 | run 掃描 FD2.LE，兩者都是 0 條 | 保留 |  |
| CRT 各模組的分類 | run 讀 9.5a CLIB3S.LIB 與 MATH387S.LIB 的 0x9B 紀錄與外部符號，逐一相符 | 保留 |  |

## L305-305 1:aefe4d244595

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 沒有模組引用 __init_387_emulator；模擬器沒有 x87 指令 | run 列出兩個程式庫全部模組的外部符號；run 掃描 FD2.LE 中 emu387 的指令 | 保留 |  |

## L307-307 1:cbd88201b35e

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 標示下列三項 | ghidra 0x45E67 crt_emu387_install | 保留 |  |

## L309-313 5:acb7cddf86d5

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 啟動與結束的流程 | ghidra 0x45E3A-0x45E3D, 0x45E41-0x45E49, 0x45E50-0x45E60；ghidra 0x3CB10-0x3CB26；ghidra 0x460EA；ghidra 0x4CBEF-0x4CBF3；ghidra 0x45FB6-0x45FBF | 保留 |  |
| 原版在三個戰場的記憶體；執行檔大 20200 byte；整局差分與 golden 不變 | commit 160bcf878；commit 57c44b3fd；run 比較兩種選項建置的 FD2.EXE：357295 與 337095 byte | 保留 |  |
| 沒有浮點硬體時裝成 7 號中斷 | ghidra 0x45E67 crt_emu387_install；infer 正文寫明由 asm 得出、沒有執行過 | 保留 |  |

## L317-317 1:af04ca919541

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 標示下表 | repo tools/compiler_id/traces.py | 保留 |  |

## L319-324 6:bf4b123d30ef

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 前三列的查法與結果 | run `python tools/compiler_id/traces.py`：初始化表 8 筆、結束表 2 筆、8 張函式指標表、寫入 0 條 | 修改 | 刪去快照的函式總數，它會隨快照變動 |
| 沒有原始檔名 | run `python tools/compiler_id/strings_scan.py` 掃描 FD2.EXE，沒有命中 | 保留 |  |

## L326-326 1:9c3c7d795ea0

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 哪些用法分不出來 | infer 這些寫法依語言規則不產生不同的程式碼 | 修改 | 原來沒有說明這是推論；沒有逐項編譯測試過，補上 |

## L328-332 5:7d617a3aa9e1

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 各項用法 | infer 依語言規則 | 保留 |  |
| 12 條指令的片段在 6 個函式重複 | run `python tools/compiler_id/traces.py`，相符 | 保留 |  |

## L334-336 3:b55f52cb3cdf

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 1995 年初版相同 | ext 1995 年初版 FD2.EXE 的版權字串與重複字串份數 | 保留 |  |
| FDPS.EXE | ext FDPS.EXE 的版權字串到 1994，掃描沒有檔名與符號 | 保留 |  |
| FD.EXE | ext FD.EXE 的檔頭是 MZ、`PKLITE Copr. 1990-92`，沒有 LE；infer 16 位元，所以不是這些 32 位元編譯器的產物 | 修改 | 原來只寫不是這個編譯器的產物、沒有任何一個帶符號；FD.EXE 經過 PKLITE 壓縮，從字串看不出有沒有符號 |

## L340-341 2:27ce9089fe8a

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 91 個逐一判定 | repo tools/compiler_id/data/no_probe.tsv；run `python tools/compiler_id/noprobe.py rollcall`，相符 | 保留 |  |

## L343-346 4:1618008469da

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 23 個片段與 68 個手寫組語 | repo tools/compiler_id/data/no_probe.tsv；ghidra 0x36AE7；ghidra 0x4DB84；run `python tools/compiler_id/noprobe.py list`，片段沒有 CALL 進入 | 保留 |  |

## L348-351 4:eabb99f76ce0

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 三個母體的內容 | repo tools/compiler_id/noprobe.py；repo tools/compiler_id/micro/noprobe.c；run 讀 32 次建置與 43 組選項的輸出，WPP386 有 4 組不能讀 | 保留 |  |

## L353-365 13:bd9f1976a321

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 3085 對 32、422 對 4、64 個、510 對 0 | run 以 c7ec6828 的 src/ 建置的目的檔重算：noprobe.py dir 與 micro，相符，32 條都是 SAR／SHL EDX 之後的 SUB、SBB | 保留 |  |
| 60 個函式有編譯器沒有的指令形式 | run 以 c7ec6828 的 src/ 建置的目的檔重算：noprobe.py forms，相符 | 保留 |  |
| 67 個、1948 條、3294；對照組 5 個相同、其餘差 2 到 108 | run 以 c7ec6828 的 src/ 建置的目的檔重算：noprobe.py dist 與 dllload.py，相符 | 保留 |  |
| 寫法：4 個 NOP 的三個函式、暫存器傳參數 | ghidra 0x36B21 fd2_ani_decoder_chunk_palette_load_rle；ghidra 0x36BE3 fd2_ani_decoder_chunk_pixels_decode_rle；ghidra 0x36CA9 fd2_ani_decoder_decode_frame_bytes；repo tools/compiler_id/data/no_probe.tsv | 保留 |  |

## L367-370 4:3ce3fa9ad28b

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 四個函式的判定依據 | ghidra 0x5276E；ghidra 0x4E390；repo tools/compiler_id/data/no_probe.tsv；run 反組譯這四個函式與它們的前後 | 保留 |  |

## L374-375 2:2bd5c7e76418

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 18 個函式是 DLLLOAD.C 模組，src/ 用原廠名稱 | ghidra 0x36107-0x36AE6；src src/ail/dllload.c:1-750；repo program_info/ail.md | 改成連結 | 函式作用的正本原來是純文字路徑 |

## L377-377 1:f9f7da35cb11

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 標示下列依據 | ext 下列各網址 | 保留 |  |

## L379-397 19:51178fe18c05

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| ReMoM 文件的 18 個函式 | ext github.com/jbalcomb/ReMoM 的 0307-dllload.c.md，順序、參數個數與 DLL_read static 相符；ghidra 0x36107-0x36AE6 | 保留 |  |
| DLL.H 的原型 | ext thief2_src 與 mig_src 的 DLL.H；run 逐一比對 | 修改 | 原寫兩份的這一段相同；第二份的兩個參數型別寫成 typedef，其餘相同 |
| AIL/32 1.05 的寫法與三處不同 | ext FoxAhead/IDA-Projects 的 DLLLOAD.C；ghidra 0x36344 DLL_size；ghidra 0x3647B DLL_load | 保留 |  |
| MEMFILE.C 的修訂紀錄 | ext sigmaco/milesss-v6.5c 的 dos/MEMFILE.C，1994 年 6 月與 9 月兩筆相符 | 保留 |  |
| 參數個數與行為逐一讀過 | ghidra 0x36107-0x36AE6；src src/ail/dllload.c:1-750 | 保留 |  |

## L399-401 3:866e78f02e69

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 18 個函式距離全部是 0 | src src/ail/dllload.c:1-750；run 比對目前建置的 DLLLOAD.OBJ，18 個都是 0 | 保留 |  |

## L403-422 20:172bb3cf6265

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 18 列的位址、byte 數與 -3s 的距離 | ghidra 0x36107-0x36AE6；run 以 c7ec6828 的 src/ 建置的目的檔重算：dllload.py，逐列相符 | 保留 |  |

## L424-424 1:ebda6f80178d

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 標示下表 | repo tools/compiler_id/dllload.py | 保留 |  |

## L426-431 6:824c862e9a1b

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 四列 | commit 4bd278733；commit 81ce67a8d；repo tools/compiler_id/dllload.py | 保留 |  |

## L433-442 10:3df18281a06b

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 486 的指令選法 | ghidra 0x3631F-0x36323 VMM_lock；ghidra 0x362E5-0x362E8 VMM_lock_range；ghidra 0x36217-0x3622A MEM_alloc_DOS；commit 81ce67a8d | 保留 |  |
| 版本分不出來；WPP386 的結果；宣告順序 | commit 4bd278733；commit 81ce67a8d；infer C 編譯器是推論，正文寫明 | 保留 |  |
| 17 個公開原型都有 modify，DLL_read 在檔內宣告；只對這個檔加 -4s | src src/include/ail.h:1-240；repo tools/fd2_build/build_fd2.py；run 搜尋 17 個 #pragma aux，全部都有 | 保留 |  |

## L444-446 3:23c0042e37ed

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 兩份 cword 初值與 LX 的位置 | ghidra 0x360FF-0x36106；ghidra 0x502F0；run 讀 DLLLOAD.OBJ，_TEXT 開頭是 20 20 00 00 兩份 | 保留 |  |

## L448-449 2:12cccfdbf0e2

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 兩種模型的區段大小 | run 讀兩種模型的 DLLLOAD.OBJ：flat 時 _DATA 12、CONST 3，-ms 時 _DATA 20 | 保留 |  |

## L451-452 2:a27be4a29af1

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 其他選項的結果 | commit 160bcf878；commit 4bd278733 | 保留 |  |

## L454-457 4:14e3ef1c972a

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 8 byte 在程式碼段，三個工具依引用方式判定為資料 | repo tools/wgd/blockcov.py；repo tools/code_compare/code_compare.py；repo tools/compiler_id/omf.py；run 讀三者的判定條件，都要求記憶體運算元的位移、LEA 除外 | 保留 |  |

## L461-461 1:35678d3cbf5e

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 43 個被 C 呼叫 | run `python tools/compiler_id/noprobe.py live`，43 個；repo tools/compiler_id/data/asm_decl.tsv | 保留 |  |

## L463-463 1:7df7cd480cc1

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 數法 | repo tools/compiler_id/noprobe.py | 保留 |  |

## L465-469 5:56e7d7b28412

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 三列的數字 | run `python tools/compiler_id/noprobe.py live`，相符；repo tools/compiler_id/data/asm_decl.tsv | 保留 |  |

## L471-474 4:1c44311a5e81

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 0x21D0D 不是留值 | ghidra 0x21D0D | 保留 |  |
| 541、25、1 處；80 個以上 | run `python tools/compiler_id/noprobe.py live`，相符；run 382 乘 22% 是 84 | 保留 |  |
| 讓編譯器把 EBX 當成會改動 | infer 由 382 處都沒有留值推得 | 保留 |  |

## L476-476 1:65b7642fc499

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 做法與 src/ 的版本 | repo tools/compiler_id/asmdecl.py；repo tools/compiler_id/data/asm_decl.tsv；commit 2f15fd0ba | 保留 |  |

## L478-485 8:f9e37c67835a

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 33／32、9／10、1／1 與距離總和 | run 加總 asm_decl.tsv 的四欄，相符 | 保留 |  |
| 148／116／10、146／114／14、0 → 10、0 → 13 | commit 2f15fd0ba | 保留 |  |

## L487-488 2:14877e981a41

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 各種宣告的結果 | commit 2f15fd0ba；run 讀兩個函式的實驗輸出：cdecl 與 modify 相同，extern "C" 與不加相同 | 保留 |  |

## L490-497 8:fe3c5988ec74

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 六個函式的呼叫點數；不變的 9 個；變遠的 1 個 | run 讀 asm_decl.tsv，相符 | 保留 |  |
| fd2_get_attack_anim_pattern_for_weapon 改寫 EBX 而不保存 | run 反組譯：`MOV EBX,[EBP+8]`，沒有保存 EBX | 保留 |  |
| header 對 43 個都寫 modify；距離總和少 2626 | run 搜尋 src/include，43 個都有；commit 2f15fd0ba | 保留 |  |

## L499-502 4:09068b677b71

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 拿掉宣告的結果 | commit 2f15fd0ba；run 以 c7ec6828 的 src/ 建置的目的檔重算，不變、變近、變遠的函式數相符 | 保留 |  |

## L506-507 2:5eade0d2bd6d

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 各段都出自同一個編譯單位，全部是一個只是推論 | run 用腳本重算，跳到帶堆疊探測的函式入口的跳躍不計；infer 八段之間沒有證據 | 修改 | 原寫整個遊戲是當成一個編譯單位編譯的、由共用結尾推得；那個推論把尾端呼叫也算成共用結尾，去掉之後連不成一段 |

## L509-509 1:b0bcda69d42c

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 標示下列依據 | repo tools/compiler_id/units.py | 保留 |  |

## L511-514 4:e13b481d3bcc

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 共用結尾證明同一個編譯單位，兩個例子 | ghidra 0x25EB6 main；ghidra 0x219A8 fd2_play_rising_pre_cast_effect；ghidra 0x16F04；ghidra 0x10B43 | 修改 | 原來的例子中 0x33AA9 與 0x35D03 跳到的是函式入口，不是共用結尾，換掉 |
| 尾端呼叫不算依據，原版有 5 處 | ghidra 0x33AA9 fd2_chapter_25_init；ghidra 0x1D4F6 fd2_stop_and_free_spell_sfx_bank；run 用腳本列出，另外四處是 0x22AEF、0x34CAE、0x354D8、0x35D03 | 修改 | 原來把這 5 處也當成依據 |
| 228 個函式、304 處 | run 用腳本重算：270 處進入函式本體、32 處進入編譯器留下的片段、2 處順序落入 | 修改 | 原寫 233 個函式、303 處串成沒有斷點的一段 |

## L516-527 12:3ff9ee9abafd

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 十段的範圍與處數 | run 用腳本重算，總和 304；ghidra 0x10056；ghidra 0x360D3；ghidra 0x360DD-0x360FD；ghidra 0x4E1A4-0x4E39C | 修改 | 原來只有 0x10056～0x360D3 一段與後面兩小段 |

## L529-531 3:282b48f33157

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 上表由 `units.py clusters` 列出 | run `python tools/compiler_id/units.py clusters`，各段的範圍與處數、228 個函式、時序敏感 35 個都與本文相同；repo tools/compiler_id/units.py | 保留 |  |
| 沒有填充 byte 不能當依據 | run 檢查 0x10010～0x360FE，每個 byte 都屬於某個函式；run 讀 64 個目的檔，_TEXT 都是 byte 對齊 | 修改 | 原來把沒有填充列為依據；分開編譯的重建版同樣沒有填充 |
| 合成一個編譯單位的實測 | run `python tools/compiler_id/units.py probe rsrc/rsrc.c spell/spellcin.c fd2_play_rising_pre_cast_effect`，exit 0：單獨 85 條、合併 79 條、原版 79 條，合併與原版都以 JMP 結束；ghidra 0x219A8 fd2_play_rising_pre_cast_effect | 保留 |  |

## L533-533 1:cc344641b3cd

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 標示下列影響 | repo tools/compiler_id/units.py | 保留 |  |

## L535-536 2:25688d271388

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 走步函式照樣合併；35 個時序敏感函式 | src src/anim/aniwalk.c:79-149 fd2_walk_step_down；run `python tools/compiler_id/units.py clusters`，35 個；repo rebuild_info/records/functions/fd2_blit_scaled_tile_map_view.md | 修改 | 原寫 34 個；fd2_blit_scaled_tile_map_view 判定為時序敏感函式，加上它是 35 個 |
| 以紀錄排除那一條 JMP | repo tools/timing/exceptions.md | 改成連結 | 原來是純文字路徑 |

## L540-540 1:af60aa2f454a

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 兩種編法 | ghidra 0x1634A-0x16360 fd2_display_dialog_scene；ghidra 0x168F5-0x16904 fd2_assemble_dialog_frame_layered | 保留 |  |

## L542-543 2:f722791e09da

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 兩種編法的指令 | ghidra 0x15FF5-0x1600B fd2_display_dialog_scene；run 反組譯重建版的同一句 | 保留 |  |

## L545-545 1:c53d3b8eec0c

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 兩處的條數 | ghidra 0x1634A-0x16360, 0x15FF5-0x1600B fd2_display_dialog_scene；ghidra 0x168F5-0x16904 fd2_assemble_dialog_frame_layered；run 反組譯重建版：5、6、4 條 | 保留 |  |

## L547-547 1:3daffdbebfab

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 次數 | commit 37f860eb3 | 保留 |  |

## L549-552 4:3cd6e5697882

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 實測的結果 | commit 37f860eb3；repo tests/timing/register_move.tsv | 保留 |  |
| -oa 時由 173 個降為 160 個 | run 以 37f860eb3 的 src/ 的兩次建置重算，相符 | 保留 |  |

## L554-554 1:5dd4a11b2aa6

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 配置次序的成因 | infer 正文寫明未驗證 | 保留 |  |

## L556-556 1:53acb2913123

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 0x1C5C1 的 MOV EAX,EDX | ghidra 0x1C5C1 fd2_animate_spell_impact_per_target；repo tests/timing/register_move.tsv | 保留 |  |

## L558-558 1:de5711e980c4

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 以紀錄排除 | repo tools/timing/exceptions.md | 改成連結 | 原來是純文字路徑 |

## L562-564 3:89c01b78b997

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 照原版的 asm 選寫法 | repo rebuild_info/src_conventions.md | 改成連結 | enum 常數規定的正本原來是純文字路徑 |

## L568-569 2:c94a97068dc3

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 五個小型測試與指令 | run `python tools/compiler_id/micro.py compare --show --no-build`，印出每個函式的指令；repo tools/compiler_id/micro.py | 保留 |  |

## L571-588 18:8eb85635aec7

commit：b47fb8975

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 第 573 行：`MOVZX r32, byte [mem]`／`CMP r32, imm`（imm 不是 0） | repo tools/compiler_id/micro/enums.c；run `python tools/compiler_id/micro.py enums --show --no-build`，指令相符 | 保留 |  |
| 第 574 行：`MOVZX r32, byte [mem]`／`TEST r32, r32` | repo tools/compiler_id/micro/compare.c；run `python tools/compiler_id/micro.py compare --show --no-build`，指令相符 | 保留 |  |
| 第 575 行：`CMP byte [mem], 0` | repo tools/compiler_id/micro/compare.c；run `python tools/compiler_id/micro.py compare --show --no-build`，指令相符 | 保留 |  |
| 第 576 行：`CMP word [mem], 0` | repo tools/compiler_id/micro/compare.c；run `python tools/compiler_id/micro.py compare --show --no-build`，指令相符 | 保留 |  |
| 第 577 行：`MOV AL, [mem]`／`MOVZX EAX, AL`／`CMP EAX, imm` | repo tools/compiler_id/micro/compare.c；run `python tools/compiler_id/micro.py compare --show --no-build`，指令相符 | 保留 |  |
| 第 578 行：`MOV AL, [mem]`／`CMP AL, imm`（連續幾個值） | repo tools/compiler_id/micro/compare.c；run `python tools/compiler_id/micro.py compare --show --no-build`，指令相符 | 保留 |  |
| 第 579 行：`CALL`／`TEST AL, AL` | repo tools/compiler_id/micro/compare.c；run `python tools/compiler_id/micro.py compare --show --no-build`，指令相符 | 保留 |  |
| 第 580 行：`TEST byte [mem], imm` | repo tools/compiler_id/micro/enums.c；run `python tools/compiler_id/micro.py enums --show --no-build`，指令相符 | 保留 |  |
| 第 581 行：`MOV AL, [mem]`／`AND AL, imm`／`CMP AL, imm` | repo tools/compiler_id/micro/compare.c；run `python tools/compiler_id/micro.py compare --show --no-build`，指令相符 | 保留 |  |
| 第 582 行：`MOV AL, [mem]`／`AND AL, imm`（之後才擴展） | repo tools/compiler_id/micro/compare.c；run `python tools/compiler_id/micro.py compare --show --no-build`，指令相符 | 保留 |  |
| 第 583 行：`MOV EAX, imm`（兩個值擇一） | repo tools/compiler_id/micro/enums.c；run `python tools/compiler_id/micro.py enums --show --no-build`：val_enum 是 MOV AL、CBW、CWDE，val_word 是 MOV EAX、CWDE，val_wide 與字面常數相同 | 修改 | 原寫 enum 常數不轉型就會多出擴展的指令；佔四個位元組的 enum 與字面常數編出的指令相同 |
| 第 584 行：`CMP r/m32, imm` 後接無號的條件跳躍（`JA`、`JAE`、`JB`、`JBE`） | repo tools/compiler_id/micro/enums.c；run `python tools/compiler_id/micro.py enums --show --no-build`，指令相符 | 保留 |  |
| 第 585 行：`CMP r/m32, N`／`JGE`（或 `JL`） | repo tools/compiler_id/micro/arith.c；run `python tools/compiler_id/micro.py arith --show --no-build`，指令相符 | 保留 |  |
| 第 586 行：迴圈先跳到測試、遞增排在測試之前、本體之後無條件跳回遞增（「證據」第二項的排列） | repo tools/compiler_id/micro/loops.c；run `python tools/compiler_id/micro.py loops --show --no-build`，指令相符 | 保留 |  |
| 第 587 行：一個函式只有 `PUSH n`，接著 `JMP` 到前一個函式的 `CALL __CHK` | src src/field/chevt2.c:1620-1623 fd2_chapter_event_handler_56__unused_event；run 讀目前建置的目的檔：第 0x56～0x59 號的四個函式都是 PUSH 4 加 JMP | 修改 | 原來列在小型測試的結果中，小型測試沒有這個情形；補上正式建置中的例子 |
| 第 588 行：同一個字串在資料段連續出現好幾份 | repo tools/compiler_id/micro/strings.c；run `python tools/compiler_id/micro.py strings --show --no-build`，指令相符 | 保留 |  |

## L590-590 1:d68c23d5a57e

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 實例的正本 | ghidra 0x34BE2 fd2_chapter_event_handler_20__ch10_ally_spawn；repo rebuild_info/equivalence/rules.md；infer 成因沒有以小型測試重現，正文寫明是推論 | 改成連結 | 原來是純文字路徑 |

## L592-592 1:47cc7e007228

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 除 15、23、28 章外指令與落點都相同 | src src/field/chinit.c:1-1409；ghidra 0x32FAD fd2_chapter_03_init；ghidra 0x3312D fd2_chapter_05_init；run 比對 CHINIT.OBJ 的 27 個函式：24 個距離 0，跳躍落點逐條相同 | 修改 | 原來列出 12 個；其餘的函式改寫後也與原版相同，只剩第 15、23、28 章不同 |

## L594-594 1:241820dee8fa

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| WPP386 刪掉沒用到的陣列、初值留下 | commit 20354fa0a；ghidra 0x51EC5-0x51ED4；run 搜尋 fixup，沒有指向這 16 byte 的；infer 原版這 16 byte 的來源，正文寫明是推論 | 保留 |  |

## L596-596 1:2d3277ca6f40

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 正本 | repo rebuild_info/src_conventions.md | 改成連結 | 原來是純文字路徑 |

## L600-600 1:20422df9f7f5

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 實測方式與「相同」的範圍 | run 逐列反組譯 FD2.LE 並比對目前建置：大多數函式距離 0，其餘在所列位址內只差堆疊位移或暫存器 | 修改 | 原來沒有說明「相同」只指所列的那一段；有幾個函式的這一段仍用不同的堆疊位移或暫存器 |

## L602-663 62:da924806feaa

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 第 604 行：fd2_scatter_sprite_around_origin_with_random_offset 的寫法與指令 | ghidra 0x21DD0, 0x21DDC, 0x21DF2 fd2_scatter_sprite_around_origin_with_random_offset；src src/spell/spellcin.c:313-344 fd2_scatter_sprite_around_origin_with_random_offset；commit d7c35073e | 保留 |  |
| 第 605 行：fd2_score_spell_candidate、fd2_recalculate_combat_stats、fd2_render_filled_circle_band_anim 的寫法與指令 | ghidra 0x15BBF fd2_score_spell_candidate；src src/battle/btl_aisc.c:44-140 fd2_score_spell_candidate；ghidra 0x1B7EF-0x1B819 fd2_recalculate_combat_stats；src src/battle/battle.c:912-958 fd2_recalculate_combat_stats；ghidra 0x2209F-0x220AE fd2_render_filled_circle_band_anim；src src/gfx/rndscene.c:1098-1142 fd2_render_filled_circle_band_anim；commit 32254f68c | 保留 |  |
| 第 606 行：fd2_render_circle_anim_row 的寫法與指令 | ghidra 0x21A6B-0x21A83 fd2_render_circle_anim_row；src src/gfx/rndscene.c:1018-1060 fd2_render_circle_anim_row；commit 408bbbb77 | 保留 |  |
| 第 607 行：fd2_render_circle_anim_row 的寫法與指令 | ghidra 0x219EB-0x21A0C fd2_render_circle_anim_row；src src/gfx/rndscene.c:1018-1060 fd2_render_circle_anim_row；commit 408bbbb77 | 修改 | 補上目前的寫法仍有兩個堆疊槽與原版對調 |
| 第 608 行：fd2_blit_animated_tile_at_pos 的寫法與指令 | ghidra 0x12B3C-0x12B44 fd2_blit_animated_tile_at_pos；src src/gfx/blittile.c:92-148 fd2_blit_animated_tile_at_pos；commit d7c35073e | 保留 |  |
| 第 609 行：fd2_find_template_char_by_id、fd2_check_party_has_char_id 的寫法與指令 | ghidra 0x24BFA-0x24C0A fd2_find_template_char_by_id；src src/util/misc.c:82-96 fd2_find_template_char_by_id；ghidra 0x334B5-0x334C5 fd2_check_party_has_char_id；src src/util/misc.c:125-139 fd2_check_party_has_char_id；commit 76dc88607 | 保留 |  |
| 第 610 行：fd2_save_runtime_char_to_template 的寫法與指令 | ghidra 0x1154E-0x11561 fd2_save_runtime_char_to_template；src src/save/save.c:34-70 fd2_save_runtime_char_to_template；commit a04066a02 | 保留 |  |
| 第 611 行：fd2_blit_money_digit_sprite 的寫法與指令 | ghidra 0x2D63F-0x2D647 fd2_blit_money_digit_sprite；src src/gfx/blitspr.c:341-357 fd2_blit_money_digit_sprite；commit d7c35073e | 保留 |  |
| 第 612 行：fd2_animate_screen_shake 的寫法與指令 | ghidra 0x24BA2-0x24BB9 fd2_animate_screen_shake；src src/anim/aniui.c:107-128 fd2_animate_screen_shake；commit 9a22b5b5e | 保留 |  |
| 第 613 行：fd2_read_tile_attribute_at_pos 的寫法與指令 | ghidra 0x12E6D-0x12E72 fd2_read_tile_attribute_at_pos；src src/battle/battle.c:815-834 fd2_read_tile_attribute_at_pos；commit d7c35073e | 保留 |  |
| 第 614 行：fd2_ai_score_item_use 的寫法與指令 | ghidra 0x15849-0x15865 fd2_ai_score_item_use；src src/battle/btl_aisc.c:407-504 fd2_ai_score_item_use；commit d7c35073e | 保留 |  |
| 第 615 行：fd2_play_dialog_open_animation 的寫法與指令 | ghidra 0x166E9-0x166FF, 0x16745 fd2_play_dialog_open_animation；src src/dialog/dialog.c:366-441 fd2_play_dialog_open_animation；commit 485015c9a | 保留 |  |
| 第 616 行：fd2_display_dialog_scene 的寫法與指令 | ghidra 0x15F95, 0x15FB9-0x15FBD fd2_display_dialog_scene；src src/dialog/dialog.c:95-301 fd2_display_dialog_scene；commit 485015c9a | 保留 |  |
| 第 617 行：fd2_slide_panel_step_left_main 的寫法與指令 | ghidra 0x1AF3A, 0x1AF4F-0x1AF53, 0x1AF68, 0x1AF88 fd2_slide_panel_step_left_main；src src/anim/aniwalk.c:492-526 fd2_slide_panel_step_left_main；commit 4919c7e42 | 保留 |  |
| 第 618 行：fd2_render_status_screen_slide_frame 的寫法與指令 | ghidra 0x18432-0x18452, 0x18464-0x18487, 0x18499-0x184A1 fd2_render_status_screen_slide_frame；src src/anim/aniwalk.c:915-945 fd2_render_status_screen_slide_frame；commit e84fe57b0 | 保留 |  |
| 第 619 行：fd2_animate_town_menu_options_spread 的寫法與指令 | ghidra 0x2D6AC, 0x2D6D6, 0x2D739 fd2_animate_town_menu_options_spread；src src/anim/aniui.c:347-399 fd2_animate_town_menu_options_spread；commit fba2ca86b | 保留 |  |
| 第 620 行：fd2_render_town_menu_panels 的寫法與指令 | ghidra 0x2DA32-0x2DA38 fd2_render_town_menu_panels；src src/gfx/rndmenu.c:52-168 fd2_render_town_menu_panels；commit fba2ca86b | 保留 |  |
| 第 621 行：fd2_render_town_menu_panels 的寫法與指令 | ghidra 0x2DA4D-0x2DA58 fd2_render_town_menu_panels；src src/gfx/rndmenu.c:52-168 fd2_render_town_menu_panels；commit fba2ca86b | 保留 |  |
| 第 622 行：fd2_render_town_menu_panels 的寫法與指令 | ghidra 0x2DC01-0x2DC03, 0x2DC2C-0x2DC2F fd2_render_town_menu_panels；src src/gfx/rndmenu.c:52-168 fd2_render_town_menu_panels；commit fba2ca86b | 保留 |  |
| 第 623 行：fd2_slide_panel_step_top_small 的寫法與指令 | ghidra 0x1B02B, 0x1B047-0x1B051 fd2_slide_panel_step_top_small；src src/anim/aniwalk.c:609-649 fd2_slide_panel_step_top_small；commit f8829ad61 | 保留 |  |
| 第 624 行：fd2_slide_panel_step_bottom_main 的寫法與指令 | ghidra 0x1B0BF, 0x1B0DD, 0x1B12A-0x1B142 fd2_slide_panel_step_bottom_main；src src/anim/aniwalk.c:675-712 fd2_slide_panel_step_bottom_main；commit 12c7cdb96 | 保留 |  |
| 第 625 行：fd2_animate_floating_damage_queue 的寫法與指令 | ghidra 0x1E054-0x1E059, 0x1DFBD-0x1DFC2 fd2_animate_floating_damage_queue；src src/anim/anicombt.c:610-664 fd2_animate_floating_damage_queue；commit fba2ca86b | 保留 |  |
| 第 626 行：fd2_load_map_sprites_to_cache 的寫法與指令 | ghidra 0x1102E, 0x110D6, 0x110EB, 0x11109 fd2_load_map_sprites_to_cache；src src/rsrc/rsrc.c:226-296 fd2_load_map_sprites_to_cache；commit fba2ca86b | 保留 |  |
| 第 627 行：fd2_load_map_sprites_to_cache 的寫法與指令 | ghidra 0x111A2-0x111AB fd2_load_map_sprites_to_cache；src src/rsrc/rsrc.c:226-296 fd2_load_map_sprites_to_cache；commit fba2ca86b | 保留 |  |
| 第 628 行：fd2_check_tile_event_post_action 的寫法與指令 | ghidra 0x13A74-0x13A83 fd2_check_tile_event_post_action；src src/battle/btl_turn.c:268-295 fd2_check_tile_event_post_action；commit 8fb6ced3a | 保留 |  |
| 第 629 行：fd2_get_inventory_slot_item_id 的寫法與指令 | ghidra 0x1B735-0x1B74C fd2_get_inventory_slot_item_id；src src/battle/battle.c:792-803 fd2_get_inventory_slot_item_id；commit 85edcb11c | 保留 |  |
| 第 630 行：fd2_chapter_event_handler_13__ch5_boss_defeat 的寫法與指令 | ghidra 0x3477D-0x34786 fd2_chapter_event_handler_13__ch5_boss_defeat；src src/field/chevt1.c:848-868 fd2_chapter_event_handler_13__ch5_boss_defeat；commit 3e450615f | 保留 |  |
| 第 631 行：fd2_tick_sprite_animation_step 的寫法與指令 | ghidra 0x2674B-0x26785 fd2_tick_sprite_animation_step；src src/anim/anisummn.c:36-58 fd2_tick_sprite_animation_step；commit 472ec270b | 保留 |  |
| 第 632 行：fd2_execute_combat_hit_cinematic 的寫法與指令 | ghidra 0x297FC-0x2981E fd2_execute_combat_hit_cinematic；src src/anim/anicine.c:803-1059 fd2_execute_combat_hit_cinematic；commit e33fba903 | 保留 |  |
| 第 633 行：fd2_execute_combat_hit_cinematic 的寫法與指令 | ghidra 0x299C1-0x299F0 fd2_execute_combat_hit_cinematic；src src/anim/anicine.c:803-1059 fd2_execute_combat_hit_cinematic；commit e33fba903 | 保留 |  |
| 第 634 行：fd2_step_figani_pose_animation 的寫法與指令 | ghidra 0x2B9DD-0x2BA17 fd2_step_figani_pose_animation；src src/anim/anicine.c:1290-1315 fd2_step_figani_pose_animation；commit aedead0f9 | 保留 |  |
| 第 635 行：fd2_composite_battle_tile_map 的寫法與指令 | ghidra 0x12242-0x12250, 0x121CB, 0x121E2 fd2_composite_battle_tile_map；src src/gfx/rndscene.c:1392-1540 fd2_composite_battle_tile_map；commit c5d442db8 | 保留 |  |
| 第 636 行：fd2_composite_battle_tile_map 的寫法與指令 | ghidra 0x121B6-0x121C5 fd2_composite_battle_tile_map；src src/gfx/rndscene.c:1392-1540 fd2_composite_battle_tile_map；commit c5d442db8 | 保留 |  |
| 第 637 行：fd2_animate_warp_portal_open_at 的寫法與指令 | ghidra 0x22489-0x22492 fd2_animate_warp_portal_open_at；src src/spell/spellcin.c:667-698 fd2_animate_warp_portal_open_at；commit 606be9f39 | 保留 |  |
| 第 638 行：fd2_animate_warp_portal_open_at 的寫法與指令 | ghidra 0x224AF-0x224C6 fd2_animate_warp_portal_open_at；src src/spell/spellcin.c:667-698 fd2_animate_warp_portal_open_at；commit 606be9f39 | 保留 |  |
| 第 639 行：fd2_animate_warp_light_rise 的寫法與指令 | ghidra 0x225D7-0x225EE fd2_animate_warp_light_rise；src src/spell/spellcin.c:742-779 fd2_animate_warp_light_rise；commit eedd30292 | 保留 |  |
| 第 640 行：fd2_scroll_map_bg_down_by_rows 的寫法與指令 | ghidra 0x24D74-0x24D7A, 0x24D98-0x24DA9 fd2_scroll_map_bg_down_by_rows；src src/dialog/dialog.c:1122-1152 fd2_scroll_map_bg_down_by_rows；commit fba2ca86b | 保留 |  |
| 第 641 行：fd2_paint_status_panel_layer_right 的寫法與指令 | ghidra 0x1834C-0x1835F, 0x18373-0x18384 fd2_paint_status_panel_layer_right；src src/gfx/rndstat.c:321-342 fd2_paint_status_panel_layer_right；commit c5fd0760e | 保留 |  |
| 第 642 行：fd2_slide_panel_step_right_main 的寫法與指令 | ghidra 0x1AFCA, 0x1AFE8, 0x1B008-0x1B00E fd2_slide_panel_step_right_main；src src/anim/aniwalk.c:557-588 fd2_slide_panel_step_right_main；commit 91174e47b | 保留 |  |
| 第 643 行：fd2_animate_party_addition_with_appear_effect 的寫法與指令 | ghidra 0x32A6E-0x32AA9 fd2_animate_party_addition_with_appear_effect；src src/anim/aniui.c:647-760 fd2_animate_party_addition_with_appear_effect；commit 5695608bf | 保留 |  |
| 第 644 行：fd2_blit_24x24_at_window_relative_pos 的寫法與指令 | ghidra 0x12747-0x12783 fd2_blit_24x24_at_window_relative_pos；src src/gfx/blittile.c:33-63 fd2_blit_24x24_at_window_relative_pos；commit b70d1fc1e | 保留 |  |
| 第 645 行：fd2_paint_status_panel_layer_left 的寫法與指令 | ghidra 0x182D7-0x182FE fd2_paint_status_panel_layer_left；src src/gfx/rndstat.c:278-299 fd2_paint_status_panel_layer_left；commit 28023f662 | 保留 |  |
| 第 646 行：fd2_animate_money_increment、fd2_animate_money_decrement 的寫法與指令 | ghidra 0x2D427, 0x2D458, 0x2D46B, 0x2D498, 0x2D466, 0x2D48C, 0x2D490 fd2_animate_money_increment；src src/anim/aniui.c:160-219 fd2_animate_money_increment；ghidra 0x2D53E, 0x2D56F, 0x2D582, 0x2D5C0, 0x2D57D, 0x2D5A3, 0x2D5BC fd2_animate_money_decrement；src src/anim/aniui.c:255-311 fd2_animate_money_decrement；commit fe316195f | 保留 |  |
| 第 647 行：fd2_paint_char_sprite_at_world_with_mode 的寫法與指令 | ghidra 0x1DA3D-0x1DA50, 0x1DADF-0x1DB27 fd2_paint_char_sprite_at_world_with_mode；src src/gfx/rndscene.c:613-687 fd2_paint_char_sprite_at_world_with_mode；commit 89d992f04 | 保留 |  |
| 第 648 行：fd2_animate_radial_scatter_rising_sprites 的寫法與指令 | ghidra 0x21D54-0x21D7F fd2_animate_radial_scatter_rising_sprites；src src/spell/spellcin.c:386-447 fd2_animate_radial_scatter_rising_sprites；commit fba2ca86b | 保留 |  |
| 第 649 行：fd2_close_cross_menu_with_slide、fd2_open_cross_menu_with_slide 的寫法與指令 | ghidra 0x1775B-0x17764 fd2_close_cross_menu_with_slide；src src/ui_menu/menucfg.c:226-284 fd2_close_cross_menu_with_slide；ghidra 0x17513-0x1751C fd2_open_cross_menu_with_slide；src src/ui_menu/menucfg.c:125-192 fd2_open_cross_menu_with_slide；commit fba2ca86b | 保留 |  |
| 第 650 行：fd2_blit_indexed_sprite_rle 的寫法與指令 | ghidra 0x16891-0x16899 fd2_blit_indexed_sprite_rle；src src/gfx/blitspr.c:279-287 fd2_blit_indexed_sprite_rle；commit 43ed93c91 | 保留 |  |
| 第 651 行：fd2_play_class_promotion_cinematic 的寫法與指令 | ghidra 0x2A46A-0x2A475 fd2_play_class_promotion_cinematic；src src/anim/anispell.c:313-406 fd2_play_class_promotion_cinematic；commit 09bc48c60 | 保留 |  |
| 第 652 行：fd2_render_number_white_when_full 的寫法與指令 | ghidra 0x18767-0x18776 fd2_render_number_white_when_full；src src/gfx/rndstat.c:475-485 fd2_render_number_white_when_full；commit 43ed93c91 | 保留 |  |
| 第 653 行：fd2_find_char_at_cursor_pos 的寫法與指令 | ghidra 0x12C23-0x12C44 fd2_find_char_at_cursor_pos；src src/battle/btl_turn.c:122-143 fd2_find_char_at_cursor_pos；commit bc9552670 | 保留 |  |
| 第 654 行：fd2_render_filled_circle_band_anim、fd2_animate_combat_hit_with_hp_drain 的寫法與指令 | ghidra 0x2209B, 0x220FB-0x2211A fd2_render_filled_circle_band_anim；src src/gfx/rndscene.c:1098-1142 fd2_render_filled_circle_band_anim；ghidra 0x1E93E-0x1E976 fd2_animate_combat_hit_with_hp_drain；src src/anim/anicombt.c:871-925 fd2_animate_combat_hit_with_hp_drain；commit d4c790117 | 保留 |  |
| 第 655 行：fd2_animate_warp_light_fade_out 的寫法與指令 | ghidra 0x22664, 0x22668, 0x2269D fd2_animate_warp_light_fade_out；src src/spell/spellcin.c:806-830 fd2_animate_warp_light_fade_out；commit 3ad0aba6a | 保留 |  |
| 第 656 行：fd2_cast_screen_wide_spell_with_fade 的寫法與指令 | ghidra 0x2463A, 0x24646 fd2_cast_screen_wide_spell_with_fade；src src/spell/spellcin.c:879-930 fd2_cast_screen_wide_spell_with_fade；commit f14faada6 | 保留 |  |
| 第 657 行：fd2_animate_combat_hit_with_hp_drain 的寫法與指令 | ghidra 0x1E8EC-0x1E8FB, 0x1E91C fd2_animate_combat_hit_with_hp_drain；src src/anim/anicombt.c:871-925 fd2_animate_combat_hit_with_hp_drain；commit d4c790117 | 保留 |  |
| 第 658 行：fd2_play_death_animation_and_mark_dead 的寫法與指令 | ghidra 0x1DDB6-0x1DDBF, 0x1DE23-0x1DE2C fd2_play_death_animation_and_mark_dead；src src/anim/anicombt.c:463-589 fd2_play_death_animation_and_mark_dead；commit 89bb751fc | 保留 |  |
| 第 659 行：fd2_render_party_roster_grid 的寫法與指令 | ghidra 0x2EB37-0x2EB72 fd2_render_party_roster_grid；src src/gfx/rndmenu.c:405-464 fd2_render_party_roster_grid；commit 0d0b184ce | 保留 |  |
| 第 660 行：fd2_play_figani_animation_loop 的寫法與指令 | ghidra 0x2B902-0x2B90A fd2_play_figani_animation_loop；src src/anim/anicine.c:1125-1241 fd2_play_figani_animation_loop；commit d84038d9b | 保留 |  |
| 第 661 行：fd2_animate_bg_scroll_left_transition 的寫法與指令 | ghidra 0x29E20, 0x29F4C-0x29F53 fd2_animate_bg_scroll_left_transition；src src/anim/anispell.c:229-273 fd2_animate_bg_scroll_left_transition；commit f1cdfac55 | 保留 |  |
| 第 662 行：fd2_render_party_roster_grid 的寫法與指令 | ghidra 0x2EB76-0x2EB8F fd2_render_party_roster_grid；src src/gfx/rndmenu.c:405-464 fd2_render_party_roster_grid；commit 0d0b184ce | 保留 |  |
| 第 663 行：fd2_spell_selection_menu_main 的寫法與指令 | ghidra 0x1D2C7-0x1D2D3, 0x1D332 fd2_spell_selection_menu_main；src src/spell/spellsel.c:332-496 fd2_spell_selection_menu_main；commit 3684a19e7 | 保留 |  |

## L665-665 1:0d798369bc23

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 126 條中只剩 3 條不同 | ghidra 0x110E5-0x110EE fd2_load_map_sprites_to_cache；src src/rsrc/rsrc.c:226-296 fd2_load_map_sprites_to_cache；run 比對目前建置，差 3 條 | 保留 |  |
| 各種寫法的影響 | commit fba2ca86b | 保留 |  |

## L667-667 1:6510949bcf4a

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 四個走步函式的三個位移 | ghidra 0x12EAA-0x1345B；src src/anim/aniwalk.c:79-149 fd2_walk_step_down；run 比對目前建置，只有這三個變數的位移不同 | 保留 |  |
| 兩個合計函式的位移與落點 | ghidra 0x1B838 fd2_recalculate_combat_stats；ghidra 0x114FB；run 比對目前建置 | 保留 |  |
| 不改變順序的寫法 | commit f14faada6；infer 原因尚未找到，正文寫明是推論 | 保留 |  |

## L671-671 1:e01a3f1901a7

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 上面的對照表不適用 | repo tools/fd2_build/build_fd2.py | 保留 |  |

## L673-684 12:8afd22441a9f

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 比較、遮罩、enum、字串 | run `python tools/compiler_id/micro.py compare --show --no-build` 與 enums、strings，相符 | 保留 |  |
| for 迴圈的排列 | repo tools/compiler_id/micro/loops.c；run `python tools/compiler_id/micro.py loops --show --no-build`：WCC386 的 for_no_cond 是頂端測試、以 JMP 跳回，其餘寫了條件的 for 是底部測試 | 修改 | 原寫 for 迴圈一律底部測試；沒有寫條件、本體以 break 開頭的不是 |
| const 與初值的位置 | run 讀 flat 模型的 model.c 目的檔與 DLLLOAD.OBJ，在 _TEXT | 保留 |  |
| sqrt、sin、cos 呼叫 IF@D* | repo tools/compiler_id/micro/mathi.c；repo rebuild_info/equivalence/rules.md | 保留 |  |
| 未初始化全域的順序與區塊中間的宣告 | repo rebuild_info/equivalence/rules.md；repo rebuild_info/build_test/toolchain_quirks.md | 改成連結 | 原來是純文字路徑 |

## 引用例外

| 引用 | 理由 |
| --- | --- |
| FDPS.EXE | repo 外的另一個執行檔，正文寫明在 repo 外 |
| FD.EXE | 一代的執行檔，正文寫明在 repo 外 |
| MEMFILE.C | 較新版 AIL 的原始檔，正文附出處網址 |
