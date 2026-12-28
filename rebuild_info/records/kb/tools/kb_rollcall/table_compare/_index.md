# tools/kb_rollcall/table_compare/_index.md

判斷者：agent
commit：bee356386

## L3-3 1:ed70060f11aa

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 判斷者寫欄位對應，腳本算出每一格再比對 | repo tools/kb_rollcall/table_compare/table_compare.py:238-343 | 保留 | |
| 執行檔資料的位址、筆數、位移與型別在執行時從 Ghidra 取得，規則只寫名稱 | repo tools/kb_rollcall/table_compare/table_compare.py:106-121,183-188；repo tools/kb_rollcall/facts.py:131-142 | 修改 | 原文說所有的表都是這樣；遊戲檔的起點、每筆大小與筆數其實由規則寫，所以限定為執行檔中的資料 |

## L5-7 3:3d65fffad8f3

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 資料夾只有 `table_compare.py`，點名的 `check` 也對每個規則執行它 | repo tools/kb_rollcall/table_compare/table_compare.py；repo tools/kb_rollcall/kb_rollcall.py:238；repo tools/kb_rollcall/compare_cli.py:18-31 | 保留 | |

## L9-15 5:9753f837408c

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 指令與 `--name` | run `table_compare.py assets/spells.md`：6 條規則零差異、exit 0；run 加上 `--name 攻擊`：只跑這一條，零差異、exit 0 | 保留 | |
| 文件路徑的起點、`--docs`、`--records` | repo tools/kb_rollcall/compare_cli.py:42-49；run `table_compare.py --help` 列出這些選項 | 修改 | 原文沒有提這兩個選項與路徑的起點 |
| 結束碼 | repo tools/kb_rollcall/compare_cli.py:50-67；repo tools/kb_rollcall/table_compare/table_compare.py:297-338；run 對沒有紀錄的 README.md 與不存在的比對名稱執行，都是 exit 1；run 多一列的表列出「不在 indexes 之內」 | 修改 | 原文漏了多出的列、沒有紀錄、沒有符合的規則這三種 exit 1 的情形 |
| 需要 Ghidra 開著 FD2.LE | repo tools/kb_rollcall/facts.py:28-29,50-59；repo tools/kb_rollcall/table_compare/table_compare.py:91-92 | 保留 | |
| 紀錄不合格式時 exit 1；還有規則可以執行時才列出「紀錄格式」 | repo tools/kb_rollcall/compare_cli.py:42-67；run tools/kb_rollcall/test_kb_rollcall.py 的 SpellTable.test_command_reports_a_rule_it_cannot_read，在紀錄複本加一個讀不出來的 toml 區塊：列出「紀錄格式」、exit 1；run 把紀錄複本中唯一的規則改成讀不出來：只印「沒有符合的「比對」」、exit 1 | 修改 | 原來會略過讀不出來的規則而 exit 0，工具已修正；程式先檢查有沒有可執行的規則才印格式錯誤，補上一條規則都沒有時的情形 |

## L19-39 18:a192dedb6ab3

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 規則寫在 `## 比對 <名稱>`，一個 `toml` 區塊，名稱不含空白也不重複 | repo tools/kb_rollcall/kb_doc.py:259-270 | 修改 | 補上名稱不能重複 |
| 範例規則（L21-39）是 `assets/spells.md` 攻擊法術表的規則 | repo rebuild_info/records/kb/assets/spells.md:131-151；run `table_compare.py assets/spells.md --name 攻擊`：14 筆 98 格零差異；ghidra 0x619FD data_fd2_battle_spell_effect_table；ghidra /fd2/table/spell_effect | 修改 | 命中率的樣式與 `basis` 改成和該文件紀錄中的規則相同 |
| 範例的 `basis`，包括實際傷害的算式 | ghidra 0x1C850-0x1C897 fd2_apply_damage_and_award_xp；src src/battle/battle.c:268-269 fd2_apply_damage_and_award_xp ；ghidra 0x1C947-0x1C986 fd2_apply_hp_heal_and_award_xp | 修改 | 原本只寫 struct 與名稱頁，沒有寫實際傷害的換算依據，與下表對 `basis` 的要求不符；asm 是基礎值乘 9 除以 10，再加亂數（0 到 99）乘基礎值除以 1000 |

## L41-56 14:97039a7fde33

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| `kind`、`basis`、`[columns]` 的意義 | repo tools/kb_rollcall/compare_cli.py:20-22；repo tools/kb_rollcall/table_compare/table_compare.py:25,242-244 | 保留 | |
| `heading`、`nth` | repo tools/kb_rollcall/kb_doc.py:112-122 | 修改 | 補上標題重複時一定要寫 `nth`、從 1 起；不寫會報錯 |
| `table` 與 `"all"` | repo tools/kb_rollcall/table_compare/table_compare.py:251-262；repo tools/kb_rollcall/kb_doc.py:91-92；run 表分在下層標題的試驗文件：`"all"` 零差異，加一張欄名不同的表就報錯 | 修改 | 原寫「把欄名相同的每張表接起來」，看起來會挑出欄名相同的表；其實只要有一張欄名不同就報錯，而且下層標題的表也算在內 |
| `index` 預設 `row` | repo tools/kb_rollcall/table_compare/table_compare.py:300-311；run 同一份試驗文件，列序跨表連續 | 修改 | 補上 `"all"` 時列序跨表連續 |
| `indexes` 預設全部 | repo tools/kb_rollcall/table_compare/table_compare.py:330-338；run 遊戲檔來源不寫 `count` 也不寫 `indexes`：報錯要求寫 `indexes` | 修改 | 補上沒有 `count` 可用時必須寫 |
| `[skip]` 的欄要另寫說法與證據 | repo tools/kb_rollcall/table_compare/table_compare.py:339-340；repo tools/kb_rollcall/kb_rollcall.py:180-181 | 保留 | |
| `[values]` 以 `v` 取用 | repo tools/kb_rollcall/table_compare/table_compare.py:247；run 以 `v[str(i)]` 取出 `[values]` 中鍵為 0 的文字，零差異 | 修改 | 補上取用的寫法；TOML 的鍵是文字，直接用整數查會找不到 |
| 每欄必寫、`"#欄序"` | repo tools/kb_rollcall/table_compare/table_compare.py:264-288 | 保留 | |
| 欄名加樣式 | repo tools/kb_rollcall/table_compare/table_compare.py:268-286,320-327,339-340；run 同一欄同時寫整格算法與樣式：報錯「寫了兩次」 | 修改 | 補上同一欄不能同時有整格的算法與樣式 |

## L60-67 7:5b6ea59cfdfe

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| `symbol` 不寫其他欄位 | repo tools/kb_rollcall/table_compare/table_compare.py:106-121,187-190 | 保留 | |
| `file` 與 `entry`、`offset`、`stride`、`count` | repo tools/kb_rollcall/table_compare/table_compare.py:181-192,207-214；run 以 FDTXT.DAT 檔頭的 3 個起點試驗：`offset` 加 `stride`、只用 `offset` 的算式，都零差異，`count` 用到 `i` 時報錯 | 修改 | 原寫四個欄位都可以用到 `i`；`count` 在還沒有 `i` 的時候計算，會報錯。另補上預設值與每筆位置的算法 |
| `type`、`fields` | repo tools/kb_rollcall/table_compare/table_compare.py:29-37,66-85,193-198,215-221；run `fields` 與 `type = "u32"` 都零差異，兩者都不寫時以 `e.raw` 取值也零差異 | 修改 | 補上位移的寫法、兩者只寫一種（都寫時 `fields` 沒有作用）與都不寫的結果 |
| 不寫 `[source]` 時要寫 `indexes` | repo tools/kb_rollcall/table_compare/table_compare.py:330-331；run 不寫 `[source]`：有 `indexes` 時零差異，沒有就報錯 | 保留 | |

## L71-88 15:fc9c7c0bcf52

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 整數與文字的比較方式 | repo tools/kb_rollcall/table_compare/table_compare.py:224-235；run 結果是小數時報錯，格寫成反引號包住的 `0x` 數字與整數相同，反引號包住的文字與文字不同 | 修改 | 補上結果只能是整數或文字，以及反引號、星號的處理 |
| `i`、`row`、`cell`、`cells` | repo tools/kb_rollcall/table_compare/table_compare.py:304-316 | 修改 | 補上 `cells` 從 0 起、重複的欄名不在 `cell` 中 |
| `e` 與 `e.raw` | repo tools/kb_rollcall/table_compare/table_compare.py:81-85,200-219；run 法術表一筆的 `raw` 是 7 bytes，`fields` 來源的 `raw` 長度到檔尾 | 修改 | 原寫只有以 `file` 讀的才有 `e.raw`；`symbol` 的 struct 也有，而且 `file` 不寫 `type` 時它不只一筆 |
| `count`、`v`、`table` | repo tools/kb_rollcall/table_compare/table_compare.py:116-121,190-192,247-249 | 保留 | |
| `text` | repo tools/kb_rollcall/table_compare/table_compare.py:134-143；repo tools/kb_rollcall/text_compare/text_compare.py:23-44；run 第 0x1B9 頁是「火炎術」，寶箱金額的頁留有 `[EMBED_NUMBER]` | 修改 | 原寫「不含控制碼」；插入數字的控制碼會留下標記 |
| `enum` | repo tools/kb_rollcall/table_compare/table_compare.py:145-154；ghidra /fd2/table/item_type；run `enum("item_type", 4)` 是 ITEM_TYPE_AXE，值 0 沒有成員而報錯 | 修改 | 補上沒有成員或不只一個時報錯 |
| `dat`、`file`、`u8` 等、`read` | repo tools/kb_rollcall/table_compare/table_compare.py:99-104,123-132；repo tools/kb_rollcall/facts.py:219-227；run `dat("FDTXT.DAT", 0)`、`file`、`u32`、`read` 都取得值 | 修改 | 補上 `dat` 用於 LLLLLL 檔 |
| 可用的內建函式 | repo tools/kb_rollcall/table_compare/table_compare.py:94-99；run 算式用 `isinstance`：報錯找不到名稱 | 修改 | 原寫「一般的內建函式」；其實只開放一份固定的清單 |
| 每一欄與整條規則都要用到遊戲資料；由判斷者核對的欄 | repo tools/kb_rollcall/table_compare/table_compare.py:27-28,290-295,339-343；run 所有欄都只用 `i`：報錯「整條規則都沒有用到遊戲資料」 | 修改 | 補上整條規則的要求，以及略過的欄與樣式比對的欄也會列出 |
| 對不上時先確認規則，不把規則改成湊出文件的值 | repo rebuild_info/records/_index.md:371；repo tools/kb_rollcall/table_compare/table_compare.py:5-10,339-342 | 保留 | |
